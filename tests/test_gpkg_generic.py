import pytest

from core import gpkg, gpkg_cmd, gpkg_generic as G, gpkg_generic_cmd as C
from model.cad_model_topo import CADModelTopo


def pt(x, y):
    return {"type": "Point", "coordinates": (float(x), float(y))}


@pytest.fixture
def gp(tmp_path):
    g = gpkg_cmd.create_project(str(tmp_path / "obra.gpkg"), 31983)
    g.create_layer("obra__vc_vertices", "POINT", 31983,
                   {"nome": "TEXT", "cota": "REAL", "codigo": "TEXT", "sx": "REAL", "sy": "REAL", "metodo": "TEXT"})
    g.add_features("obra__vc_vertices", [
        (pt(100, 200), {"nome": "P1", "cota": 10.5, "codigo": "MARCO", "sx": 0.012, "sy": 0.015, "metodo": "RTK"}),
        (pt(110, 205), {"nome": "P2", "cota": 11.0, "codigo": "", "sx": 0.02, "sy": 0.03, "metodo": "RTK"}),
        (pt(120, 210), {"nome": "P3", "cota": 12.25, "codigo": "CERCA", "sx": None, "sy": 0.01, "metodo": None}),
    ])
    yield g
    g.close()


def plan(model, gp, table="obra__vc_vertices", opts=None):
    return G.plan_layer(model, gp, table, opts or {}, "obra.gpkg")


def test_guess_mapping_accents_and_attrs():
    m = G.guess_mapping([("fid", "INTEGER"), ("Nome", "TEXT"), ("Cota", "REAL"), ("Código", "TEXT"), ("Descrição", "TEXT"),
                         ("sigma_n", "REAL"), ("sigma_e", "REAL"), ("PDOP", "REAL"), ("uid", "TEXT")])
    assert (m["name"], m["z"], m["code"], m["desc"]) == ("Nome", "Cota", "Código", "Descrição")
    assert m["attrs"] == ["sigma_n", "sigma_e", "PDOP"]
    m2 = G.guess_mapping(["id", "elev", "x"])
    assert (m2["name"], m2["z"], m2["attrs"]) == ("id", "elev", ["x"])


def test_layers_listing_and_lines(gp):
    info = {ly["table"]: ly for ly in G.list_layers(gp)}
    assert info["obra__vc_vertices"]["count"] == 3 and not info["obra__vc_vertices"]["std"] and info["vc_vertices"]["std"]
    g = info["obra__vc_vertices"]["guess"]
    assert (g["name"], g["z"], g["code"], g["attrs"]) == ("nome", "cota", "codigo", ["sx", "sy", "metodo"])
    txt = "\n".join(G.layer_lines(gp))
    assert "obra__vc_vertices  POINT  EPSG 31983  3 feicao(oes)" in txt and "atributos=sx,sy,metodo" in txt and "[padrao VitaCAD]" in txt


def test_import_points_with_attrs_then_idempotent_and_update(gp):
    m = CADModelTopo()
    pl, rep = plan(m, gp)
    assert [i["action"] for i in pl["items"]] == ["new"] * 3 and "3 novos" in "\n".join(rep.lines())
    assert not m.survey_points                                         # a previa nao altera
    res = G.apply_plan(m, pl)
    assert res == {"created": 3, "updated": 0}
    p1 = m.survey_points["P1"]
    assert (p1.x, p1.y, p1.z, p1.code) == (100.0, 200.0, 10.5, "MARCO") and p1.attrs == {"sx": 0.012, "sy": 0.015, "metodo": "RTK"}
    assert m.survey_points["P3"].attrs == {"sy": 0.01} and p1.ids and all(i in m.entities for i in p1.ids)
    pl2, _ = plan(m, gp)
    assert [i["action"] for i in pl2["items"]] == ["unchanged"] * 3
    gp.conn.execute("UPDATE obra__vc_vertices SET sx=0.5 WHERE nome='P1'")
    gp.conn.execute("UPDATE obra__vc_vertices SET cota=99 WHERE nome='P2'")
    pl3, _ = plan(m, gp)
    assert [(i["name"], i["action"], i.get("redraw")) for i in pl3["items"]] == [("P1", "update", False), ("P2", "update", True), ("P3", "unchanged", False)]
    ids_before = list(m.survey_points["P1"].ids)
    assert G.apply_plan(m, pl3) == {"created": 0, "updated": 2}
    assert m.survey_points["P1"].attrs["sx"] == 0.5 and m.survey_points["P1"].ids == ids_before   # so atributos: sem redesenhar
    assert m.survey_points["P2"].z == 99.0 and len(m.survey_points) == 3


def test_modes_prefix_and_duplicates(gp):
    m = CADModelTopo()
    G.apply_plan(m, plan(m, gp)[0])
    m.survey_points["P1"].attrs = {"x": 1}
    gp.conn.execute("UPDATE obra__vc_vertices SET cota=50 WHERE nome='P1'")
    pl, rep = plan(m, gp, opts={"mode": "pular"})
    assert [i["action"] for i in pl["items"]] == ["skip"] * 3 and "3 pulados" in "\n".join(rep.lines())
    pl, rep = plan(m, gp, opts={"mode": "novo"})
    assert [i["name"] for i in pl["items"]] == ["P1_2", "P2_2", "P3_2"] and "ja existe no desenho" in "\n".join(rep.lines())
    G.apply_plan(m, pl)
    assert len(m.survey_points) == 6
    m2 = CADModelTopo()
    pl, _ = plan(m2, gp, opts={"prefix": "L1-"})
    assert [i["name"] for i in pl["items"]] == ["L1-P1", "L1-P2", "L1-P3"]
    gp.conn.execute("UPDATE obra__vc_vertices SET nome='P1' WHERE nome='P3'")
    pl, rep = plan(CADModelTopo(), gp)
    assert [i["name"] for i in pl["items"]] == ["P1", "P2", "P1_2"] and "nome repetido" in "\n".join(rep.lines())


def test_auto_names_and_explicit_mapping(gp):
    m = CADModelTopo()
    pl, rep = plan(m, gp, opts=G.parse_options(["nome=-", "z=-", "attrs=sx"], gp.columns("obra__vc_vertices")))
    assert all(i["name"] == "" and i["z"] == 0.0 and list(i["attrs"]) in (["sx"], []) for i in pl["items"])
    G.apply_plan(m, pl)
    assert sorted(m.survey_points) == ["P1", "P2", "P3"]               # nomes automaticos
    assert "nome=(auto)" in "\n".join(rep.lines())


def test_bad_values_warn_and_skip_geometry_less(gp):
    gp.add_features("obra__vc_vertices", [(pt(1, 2), {"nome": "Q1", "cota": None}), (None, {"nome": "Q2"})])
    gp.conn.execute("UPDATE obra__vc_vertices SET codigo='x' WHERE nome='Q1'")
    pl, rep = plan(CADModelTopo(), gp)
    txt = "\n".join(rep.lines())
    assert len(pl["items"]) == 4 and "sem geometria" in txt and any(i["name"] == "Q1" and i["z"] == 0.0 for i in pl["items"])


def test_options_parsing_and_errors(gp):
    cols = gp.columns("obra__vc_vertices")
    o = G.parse_options(["NOME=nome", "z=Cota", "attrs=sx,SY", "modo=PULAR", "layer=minha camada", "prefixo=A-"], cols)
    assert o == {"name": "nome", "z": "cota", "attrs": ["sx", "sy"], "mode": "pular", "layer": "minha camada", "prefix": "A-"}
    assert G.parse_options(["attrs=auto"]) == {"attrs": "auto"} and G.parse_options(["attrs=-"]) == {"attrs": []}
    for bad, frag in ((["foo=1"], "desconhecida"), (["z=nada"], "nao existe"), (["modo=x"], "modo invalido"), (["z"], "chave=valor"), (["tipo=xx"], "tipo invalido")):
        with pytest.raises(G.GenericError, match=frag):
            G.parse_options(bad, cols)
    with pytest.raises(G.GenericError, match="nao existe no arquivo"):
        plan(CADModelTopo(), gp, "inexistente")


def test_lines_and_polygons_import_reimport_update(tmp_path):
    g = gpkg_cmd.create_project(str(tmp_path / "g.gpkg"), 31983)
    g.create_layer("ruas", "LINESTRING", 31983, {"nome": "TEXT"})
    g.create_layer("quadras", "POLYGON", 31983, {"nome": "TEXT"})
    g.add_features("ruas", [({"type": "LineString", "coordinates": [(0.0, 0.0), (10.0, 0.0), (10.0, 5.0)]}, {"nome": "R1"})])
    sq = [(0.0, 0.0), (4.0, 0.0), (4.0, 4.0), (0.0, 4.0), (0.0, 0.0)]
    hole = [(1.0, 1.0), (2.0, 1.0), (2.0, 2.0), (1.0, 2.0), (1.0, 1.0)]
    g.add_features("quadras", [({"type": "Polygon", "coordinates": [sq, hole]}, {"nome": "Q"})])
    m = CADModelTopo()
    pl, rep = G.plan_layer(m, g, "ruas", {}, "g.gpkg")
    assert pl["layer"] == "GPKG_RUAS" and "1 novos" in "\n".join(rep.lines())
    G.apply_plan(m, pl)
    e = next(e for e in m.entities.values() if getattr(e, "src_key", "") == "g.gpkg/ruas:1")
    assert e.kind == "polyline" and not e.closed and e.layer == "GPKG_RUAS" and e.points == [(0.0, 0.0), (10.0, 0.0), (10.0, 5.0)]
    pl, rep = G.plan_layer(m, g, "quadras", {"layer": "Quadras Fiscais"}, "g.gpkg")
    assert pl["layer"] == "QUADRAS_FISCAIS" and "furo" in "\n".join(rep.lines())
    G.apply_plan(m, pl)
    q = next(e for e in m.entities.values() if getattr(e, "src_key", "") == "g.gpkg/quadras:1")
    assert q.closed and len(q.points) == 4 and q.layer == "QUADRAS_FISCAIS" and "QUADRAS_FISCAIS" in m.layers
    assert [i["action"] for i in G.plan_layer(m, g, "ruas", {}, "g.gpkg")[0]["items"]] == ["unchanged"]
    g.update_feature("ruas", 1, geom={"type": "LineString", "coordinates": [(0.0, 0.0), (20.0, 0.0)]})
    pl, _ = G.plan_layer(m, g, "ruas", {}, "g.gpkg")
    assert [i["action"] for i in pl["items"]] == ["update"]
    n = len(m.entities)
    G.apply_plan(m, pl)
    assert len(m.entities) == n and m.entities[e.id].points == [(0.0, 0.0), (20.0, 0.0)]
    pl, rep = G.plan_layer(m, g, "ruas", {"tipo": "poligonos"}, "g.gpkg")
    assert not pl["items"] and "tipo diferente" in "\n".join(rep.lines())
    g.close()


def test_explode_geometry_multi_and_z():
    assert G.explode_geometry({"type": "MultiPoint", "coordinates": [(1.0, 2.0, 3.0), (4.0, 5.0)]}) == [
        ("point", [(1.0, 2.0)], 3.0), ("point", [(4.0, 5.0)], None)]
    mp = {"type": "MultiPolygon", "coordinates": [[[(0, 0), (1, 0), (1, 1), (0, 0)]], [[(5, 5), (6, 5), (6, 6), (5, 5)]]]}
    assert [k for k, _p, _z in G.explode_geometry(mp)] == ["polygon", "polygon"]
    assert len(G.explode_geometry({"type": "MultiLineString", "coordinates": [[(0, 0), (1, 1)], [(2, 2), (3, 3)]]})) == 2
    r = G.Report()
    assert G.explode_geometry({"type": "GeometryCollection", "coordinates": []}, r, "x") == [] and "nao suportada" in r.warnings[0]
    assert G.explode_geometry(None) == []


def test_snapshot_keeps_attrs_for_undo(gp):
    m = CADModelTopo()
    G.apply_plan(m, plan(m, gp)[0])
    snap = m.snapshot()
    m.survey_points["P1"].attrs["sx"] = 9
    m.restore(snap)
    assert m.survey_points["P1"].attrs["sx"] == 0.012


def test_export_points_roundtrip_and_update(gp):
    m = CADModelTopo()
    G.apply_plan(m, plan(m, gp)[0])
    m.add_survey_point("EXTRA", 5.0, 6.0, 7.0, "X", "d")
    m.survey_points["EXTRA"].attrs = {"sigma h": 3, "sx": "n/d"}
    rep, colmap = G.export_points(m, gp)
    assert colmap == {"sx": "sx", "sy": "sy", "metodo": "metodo", "sigma h": "sigma_h"} and "tabela pontos_topograficos criada" in "\n".join(rep.lines())
    cols = dict(gp.columns("pontos_topograficos"))
    assert cols["cota"].upper() == "REAL" and cols["sigma_h"].upper() == "INTEGER" and cols["sx"].upper() == "TEXT"
    rows = {f["props"]["nome"]: f for f in gp.iter_features("pontos_topograficos")}
    assert len(rows) == 4 and rows["EXTRA"]["geom"]["coordinates"] == (5.0, 6.0) and rows["EXTRA"]["props"]["cota"] == 7.0
    assert rows["P1"]["props"]["metodo"] == "RTK" and rows["P1"]["props"]["sigma_h"] is None
    m.survey_points["P1"].attrs["metodo"] = "FIXO"
    rep2, _ = G.export_points(m, gp)
    assert "4 atualizados" in "\n".join(rep2.lines()) and gp.count("pontos_topograficos") == 4
    m3 = CADModelTopo()
    pl, _ = G.plan_layer(m3, gp, "pontos_topograficos", {}, "obra.gpkg")
    G.apply_plan(m3, pl)
    assert m3.survey_points["P1"].attrs["metodo"] == "FIXO" and m3.survey_points["EXTRA"].z == 7.0 and m3.survey_points["EXTRA"].desc == "d"


def test_export_errors(gp):
    with pytest.raises(G.GenericError, match="nao ha pontos"):
        G.export_points(CADModelTopo(), gp)
    m = CADModelTopo()
    m.add_survey_point("A", 1.0, 2.0, 3.0)
    m.survey_points["A"].attrs = {"novo": 1}
    G.export_points(m, gp)
    m.survey_points["A"].attrs = {"outra": 2}
    with pytest.raises(G.GenericError, match="sem as colunas outra"):
        G.export_points(m, gp)


class _Cli:
    def __init__(self):
        self.out = []

    def log(self, s):
        self.out.append(s)


class _Adapter:
    synced = 0

    def sync(self):
        _Adapter.synced += 1


class _CM:
    def __init__(self):
        self.started, self.undos, self.cancels = [], 0, 0

    def start(self, token):
        self.started.append(token)

    def cancel(self, silent=False):
        self.cancels += 1

    def push_undo(self):
        self.undos += 1


class _Win:
    def __init__(self, model):
        self.model, self.cli, self.adapter, self.commands = model, _Cli(), _Adapter(), _CM()


def test_command_wrapper_end_to_end(gp, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    w = _Win(CADModelTopo())
    C.install(w)
    w.commands.start("GPKG IMPORT obra")                                    # nao e da 1E: passa adiante
    assert w.commands.started == ["GPKG IMPORT obra"]
    w.commands.start("gpkg layers obra")
    assert any("obra__vc_vertices  POINT" in s for s in w.cli.out)
    w.cli.out.clear()
    w.commands.start("GPKG GPREVIA obra")                                   # unica camada fora do padrao e assumida
    assert w.cli.out[0].startswith("PREVIA de obra.gpkg: 3 item") and not w.model.survey_points and w.commands.undos == 0
    w.cli.out.clear()
    w.commands.start("GPKG GIMPORT obra obra__vc_vertices z=cota")
    assert w.cli.out[0].startswith("Importado de obra.gpkg: 3 criado(s), 0 atualizado(s)") and w.commands.undos == 1 and len(w.model.survey_points) == 3
    w.cli.out.clear()
    w.commands.start("GPKG GIMPORT obra obra__vc_vertices")
    assert w.cli.out[0].startswith("Nada a importar") and w.commands.undos == 1
    w.cli.out.clear()
    w.commands.start("PTINFO p1")
    assert w.cli.out[0].startswith("P1  E=100.0000") and "   sx = 0.012" in w.cli.out
    w.cli.out.clear()
    w.commands.start("PTINFO")
    assert "3 ponto(s)" in w.cli.out[0] and "metodo, sx, sy" in w.cli.out[0]
    w.cli.out.clear()
    w.commands.start("GPKG GEXPORT obra")
    assert w.cli.out[0] == "Pontos gravados em obra.gpkg/pontos_topograficos"
    for bad, frag in (("GPKG GIMPORT", "Uso:"), ("GPKG LAYERS nada", "arquivo nao encontrado"),
                      ("GPKG GIMPORT obra inexistente", "nao existe no arquivo"), ("GPKG GIMPORT obra obra__vc_vertices foo=1", "desconhecida")):
        w.cli.out.clear()
        w.commands.start(bad)
        assert frag in w.cli.out[0]
    w.cli.out.clear()
    w.commands.start("GPKG GIMPORT obra")                                   # varias camadas fora do padrao: pede a tabela
    assert "informe a tabela" in w.cli.out[0]


def test_command_without_topo_model_is_clear(gp, tmp_path, monkeypatch):
    from model.cad_model_ext import CADModelEx
    monkeypatch.chdir(tmp_path)
    w = _Win(CADModelEx())
    C.install(w)
    w.commands.start("GPKG GPREVIA obra obra__vc_vertices")
    assert "nao tem pontos topograficos" in w.cli.out[0]
    w.cli.out.clear()
    w.commands.start("PTINFO")
    assert "nao tem pontos topograficos" in w.cli.out[0]
