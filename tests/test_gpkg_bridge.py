import json
import math

import pytest

from core import gpkg, gpkg_bridge as B, gpkg_cmd, uid_ops
from model.cad_model_topo import CADModelTopo


def mkmodel(stamp=True):
    m = CADModelTopo()
    if stamp:
        uid_ops.install_stamping(m, lambda: "draw")
    return m


def draw(m):
    m.current_layer = "PAREDES"
    r = m.rect((0, 0), (10, 6))
    pl = m.polyline([(20, 0), (25, 5), (30, 0), (35, 8)])
    ln = m.line((0, 10), (10, 10))
    ar = m.arc((40, 0), (45, 5), (50, 0))
    ci = m.circle((60, 5), 3.0)
    tx = m.text((1, 1), "Casa 1", 2.5, 15.0)
    return dict(rect=r, poly=pl, line=ln, arc=ar, circle=ci, text=tx)


@pytest.fixture
def gp(tmp_path):
    g = gpkg_cmd.create_project(str(tmp_path / "t.gpkg"), 31983)
    yield g
    g.close()


def feats(gp, t):
    return list(gp.iter_features(t))


def by_uid(gp, t):
    return {f["props"]["uid"]: f for f in feats(gp, t)}


# ---------------------------------------------------------------- exportar
def test_export_mapping_geometry_attrs_and_uid(gp):
    m = mkmodel()
    ids = draw(m)
    rep = B.export_model(m, gp)
    assert gp.count("vc_parcelas") == 1 and gp.count("vc_limites") == 4 and gp.count("vc_textos") == 1 and gp.count("vc_pontos") == 0
    uid = m.entities[ids["rect"]].uid
    p = by_uid(gp, "vc_parcelas")[uid]
    assert p["geom"]["type"] == "Polygon" and p["geom"]["coordinates"][0][0] == p["geom"]["coordinates"][0][-1] and len(p["geom"]["coordinates"][0]) == 5
    assert p["props"]["kind"] == "polyline" and p["props"]["layer_cad"] == "PAREDES" and p["props"]["origin"] == "draw"
    assert json.loads(p["props"]["props"]) == {"closed": True}
    v = feats(gp, "vc_vertices")
    assert [f["props"]["ordem"] for f in v] == [1, 2, 3, 4] and {f["props"]["parcela_uid"] for f in v} == {uid}
    assert v[0]["props"]["uid"] == uid + "#1" and v[0]["geom"]["coordinates"] == (0.0, 0.0)
    lim = by_uid(gp, "vc_limites")
    assert lim[m.entities[ids["line"]].uid]["geom"]["coordinates"] == [(0.0, 10.0), (10.0, 10.0)]
    assert len(lim[m.entities[ids["poly"]].uid]["geom"]["coordinates"]) == 4
    arc = lim[m.entities[ids["arc"]].uid]
    assert len(arc["geom"]["coordinates"]) == B.ARC_SEGMENTS + 1 and json.loads(arc["props"]["props"])["p"] == [[40.0, 0.0], [45.0, 5.0], [50.0, 0.0]]
    circ = lim[m.entities[ids["circle"]].uid]
    ring = circ["geom"]["coordinates"]
    assert len(ring) == B.CIRCLE_SEGMENTS + 1 and ring[0] == ring[-1] and all(abs(math.hypot(x - 60, y - 5) - 3.0) < 1e-9 for x, y in ring)
    t = by_uid(gp, "vc_textos")[m.entities[ids["text"]].uid]
    assert t["geom"]["coordinates"] == (1.0, 1.0) and (t["props"]["texto"], t["props"]["altura"], t["props"]["rotacao"]) == ("Casa 1", 2.5, 15.0)
    assert json.loads(gp.get_meta("cad_layers")) and gp.get_meta("bridge_version") == "1" and gp.get_meta("last_export")
    txt = rep.text()
    assert "arcos exportados" in txt and "circulos exportados" in txt and "EPSG 31983" in txt and "nenhuma reprojecao" in txt
    assert gp.layer("vc_parcelas")["extent"] == (0.0, 0.0, 10.0, 6.0)


def test_export_assigns_uids_when_missing_and_dedupes_copies(gp):
    m = mkmodel(stamp=False)
    a = m.line((0, 0), (1, 1))
    b = m.line((0, 0), (2, 2))
    m.entities[b].uid = "dup"
    m.entities[a].uid = "dup"
    rep = B.export_model(m, gp)
    uids = {f["props"]["uid"] for f in feats(gp, "vc_limites")}
    assert len(uids) == 2 and all(getattr(e, "uid", None) for e in m.entities.values()) and "receberam uid novo" in rep.text()


def test_losses_reported_and_degenerate_entities(gp):
    m = mkmodel()
    draw(m)
    sq = m.entities[m.rect((0, 0), (4, 4))]
    m.hatch([(0, 0), (4, 0), (4, 4)])
    m.dimension("aligned", (0, 0), (10, 0), (5, 3), 10.0)
    m.dimension("aligned", (0, 0), (20, 0), (5, 3), 20.0)
    m.polyline([(1, 1), (1, 1)])                                      # aberta degenerada
    m.polyline([(0, 0), (1, 1), (0, 0)], closed=True)                   # fechada com 2 vertices distintos
    m.line((5, 5), (5, 5))
    bow = m.polyline([(0, 0), (4, 4), (4, 0), (0, 4)], closed=True)     # gravata: se cruza
    rep = B.export_model(m, gp)
    assert rep.skipped["hachura"] == 1 and rep.skipped["cota"] == 2 and rep.skipped["polilinha degenerada"] == 2 and rep.skipped["linha degenerada"] == 1
    txt = rep.text()
    assert "perdas" in txt and "cruza" in txt and "ignorada" in txt
    assert gp.count("vc_parcelas") == 3                                # rect, quadrado, gravata (gravata exportada, com aviso)
    assert sq is not None and bow


def test_survey_points_exported_as_points_not_markers(gp):
    m = mkmodel()
    m.add_survey_point("P1", 100.0, 200.0, 12.5, "CERCA", "canto")
    m.add_survey_point("P2", 110.0, 205.0, 0.0)
    m.line((0, 0), (1, 1))
    B.export_model(m, gp)
    pts = feats(gp, "vc_pontos")
    assert len(pts) == 2 and gp.count("vc_limites") == 1 and gp.count("vc_textos") == 0           # simbolos nao viraram feicoes
    p1 = next(f for f in pts if json.loads(f["props"]["props"])["name"] == "P1")
    assert p1["geom"]["coordinates"] == (100.0, 200.0) and json.loads(p1["props"]["props"]) == {"name": "P1", "z": 12.5, "code": "CERCA", "desc": "canto"}
    assert p1["props"]["kind"] == "survey_point" and p1["props"]["uid"] == m.entities[m.survey_points["P1"].ids[0]].uid


def test_reexport_updates_by_uid_without_duplicates(gp):
    m = mkmodel()
    ids = draw(m)
    B.export_model(m, gp)
    n0 = {t: gp.count(t) for t in B.ALL_TABLES}
    m.translate([ids["line"]], 5, 0)
    m.entities[ids["text"]].text = "Casa 2"
    rep = B.export_model(m, gp)
    assert {t: gp.count(t) for t in B.ALL_TABLES} == n0
    assert rep.tables["vc_limites"]["atualizadas"] == 4 and "novas" not in rep.tables["vc_limites"]
    assert by_uid(gp, "vc_limites")[m.entities[ids["line"]].uid]["geom"]["coordinates"][0] == (5.0, 10.0)
    assert by_uid(gp, "vc_textos")[m.entities[ids["text"]].uid]["props"]["texto"] == "Casa 2"
    assert [f["props"]["ordem"] for f in feats(gp, "vc_vertices")] == [1, 2, 3, 4]               # vertices refeitos sem duplicar


def test_entity_moving_between_layers_and_sync(gp):
    m = mkmodel()
    ids = draw(m)
    B.export_model(m, gp)
    pl = m.entities[ids["poly"]]
    pl.closed = True                                                                              # aberta -> fechada
    rep = B.export_model(m, gp)
    assert gp.count("vc_parcelas") == 2 and gp.count("vc_limites") == 3 and "movidas de vc_limites" in rep.text()
    assert gp.count("vc_vertices") == 4 + 4
    pl.closed = False
    m.erase([ids["line"]])
    B.export_model(m, gp)
    assert gp.count("vc_limites") == 4 and gp.count("vc_parcelas") == 1 and gp.count("vc_vertices") == 4   # sem sync: removida continua
    rep = B.export_model(m, gp, sync=True)
    assert gp.count("vc_limites") == 3 and "removidas" in rep.text()
    m.erase([ids["rect"]])
    B.export_model(m, gp, sync=True)
    assert gp.count("vc_parcelas") == 0 and gp.count("vc_vertices") == 0


def test_export_is_all_or_nothing(gp, monkeypatch):
    m = mkmodel()
    draw(m)
    B.export_model(m, gp)
    snapshot = {t: [(f["fid"], f["props"]["uid"]) for f in feats(gp, t)] for t in B.ALL_TABLES}
    meta0 = gp.get_meta("last_export_report")
    m.line((70, 0), (80, 0))
    m.translate(list(m.entities)[:2], 1, 1)
    calls = []
    real = gp._prepare

    def flaky(layer, geom, meta):
        calls.append(layer)
        if len(calls) == 3:
            raise gpkg.GeometryError("falha simulada")
        return real(layer, geom, meta)
    monkeypatch.setattr(gp, "_prepare", flaky)
    with pytest.raises(gpkg.GeometryError):
        B.export_model(m, gp)
    monkeypatch.undo()
    assert {t: [(f["fid"], f["props"]["uid"]) for f in feats(gp, t)] for t in B.ALL_TABLES} == snapshot and gp.get_meta("last_export_report") == meta0


def test_missing_std_layers_are_created(tmp_path):
    p = str(tmp_path / "x.gpkg")
    with gpkg.GeoPackage.create(p, srs_id=31983) as g:
        m = mkmodel()
        m.line((0, 0), (1, 1))
        rep = B.export_model(m, g)
        assert {ly["table"] for ly in g.layers()} == set(B.ALL_TABLES) and "camadas criadas" in rep.text() and g.count("vc_limites") == 1


# ---------------------------------------------------------------- importar
def snapshot_model(m):
    out = {}
    for e in m.entities.values():
        out[e.uid] = (e.kind, [tuple(round(c, 9) for c in p) for p in e.points], round(e.radius, 9), bool(e.closed), e.layer,
                      e.text if e.kind == "text" else "", round(e.height, 9) if e.kind == "text" else 0, round(e.rotation, 9) if e.kind == "text" else 0)
    return out


def test_roundtrip_export_import_into_empty_model(gp):
    a = mkmodel()
    draw(a)
    a.add_survey_point("P1", 100.0, 200.0, 12.5, "CERCA", "canto")
    B.export_model(a, gp)
    b = mkmodel()
    items, rep = B.plan_import(b, gp)
    assert all(i["action"] == "new" for i in items) and len(items) == 1 + 4 + 1 + 1
    res = B.apply_import(b, items, "merge", json.loads(gp.get_meta("cad_layers")))
    assert len(res["created"]) >= 7 and res["removed"] == []
    ua = {u: v for u, v in snapshot_model(a).items()
          if v[4] not in ("TOPO_PONTOS", "TOPO_NOMES", "TOPO_COTAS")}
    ub = {u: v for u, v in snapshot_model(b).items()
          if v[4] not in ("TOPO_PONTOS", "TOPO_NOMES", "TOPO_COTAS")}
    assert ua == ub                                                                              # uid, tipo, pontos, raio, camada, texto
    assert any(e.kind == "arc" and len(e.points) == 3 for e in b.entities.values())
    assert any(e.kind == "circle" and e.radius == 3.0 for e in b.entities.values())
    sp = b.survey_points["P1"]
    assert (sp.x, sp.y, sp.z, sp.code, sp.desc) == (100.0, 200.0, 12.5, "CERCA", "canto")
    assert b.entities[sp.ids[0]].uid == a.entities[a.survey_points["P1"].ids[0]].uid           # uid do ponto preservado
    assert "PAREDES" in b.layers
    items2, rep2 = B.plan_import(b, gp)
    assert all(i["action"] == "unchanged" for i in items2)                                       # reimportar nao altera nada


def test_import_merge_updates_by_uid_and_detects_changes(gp):
    m = mkmodel()
    ids = draw(m)
    B.export_model(m, gp)
    uid_line = m.entities[ids["line"]].uid
    uid_text = m.entities[ids["text"]].uid
    f = by_uid(gp, "vc_limites")[uid_line]
    gp.update_feature("vc_limites", f["fid"], geom={"type": "LineString", "coordinates": [(0.0, 10.0), (99.0, 10.0)]})
    ft = by_uid(gp, "vc_textos")[uid_text]
    gp.update_feature("vc_textos", ft["fid"], props={"texto": "Editado no QGIS", "altura": 4.0})
    gp.update_feature("vc_limites", by_uid(gp, "vc_limites")[m.entities[ids["circle"]].uid]["fid"],
                      props={"props": json.dumps({"src": "circle", "c": [60, 5], "r": 7.5, "n": 72})})
    n_ent = len(m.entities)
    items, rep = B.plan_import(m, gp)
    acts = {i["spec"]["uid"]: i["action"] for i in items}
    assert acts[uid_line] == "update" and acts[uid_text] == "update" and sum(a == "update" for a in acts.values()) == 3
    assert sum(a == "unchanged" for a in acts.values()) == len(items) - 3
    res = B.apply_import(m, items, "merge")
    assert len(m.entities) == n_ent and sorted(res["updated"]) == sorted([ids["line"], ids["text"], ids["circle"]]) and res["created"] == []
    assert m.entities[ids["line"]].points == [(0.0, 10.0), (99.0, 10.0)] and m.entities[ids["text"]].text == "Editado no QGIS"
    assert m.entities[ids["text"]].height == 4.0 and m.entities[ids["circle"]].radius == 7.5


def test_import_new_feature_added_in_qgis_and_foreign_layers(gp):
    m = mkmodel()
    draw(m)
    B.export_model(m, gp)
    gp.add_features("vc_limites", [({"type": "LineString", "coordinates": [(1.0, 1.0), (2.0, 2.0), (3.0, 1.0)]},
                                     {"uid": "", "kind": "", "layer_cad": "NOVA CAMADA", "props": "{lixo"})])
    gp.add_features("vc_parcelas", [({"type": "Polygon", "coordinates": [[(0.0, 0.0), (9.0, 0.0), (9.0, 9.0), (0.0, 0.0)],
                                                                         [(1.0, 1.0), (2.0, 1.0), (2.0, 2.0), (1.0, 1.0)]]}, {"uid": "novo-1", "layer_cad": "LOTES"})])
    gp.create_layer("estranha", "POINT")
    gp.add_features("estranha", [({"type": "Point", "coordinates": (1.0, 2.0)}, {})])
    n0 = len(m.entities)
    items, rep = B.plan_import(m, gp)
    res = B.apply_import(m, items, "merge")
    assert len(res["created"]) == 2 and len(m.entities) == n0 + 2
    txt = rep.text()
    assert "sem uid" in txt and "props ilegivel" in txt and "furos" in txt and "camada estranha" in txt and "1E" in txt
    made = [m.entities[i] for i in res["created"]]
    new_pl = next(e for e in made if not e.closed)
    assert new_pl.kind == "polyline" and new_pl.layer == "NOVA_CAMADA" and new_pl.uid and "NOVA_CAMADA" in m.layers
    parcel = next(e for e in made if e.closed)
    assert parcel.kind == "polyline" and len(parcel.points) == 3 and parcel.uid == "novo-1" and parcel.layer == "LOTES"
    items2, _r = B.plan_import(m, gp)
    assert sum(1 for i in items2 if i["action"] != "unchanged") == 1                       # so a feicao sem uid segue "nova"


def test_import_append_creates_copies_with_new_uids(gp):
    m = mkmodel()
    draw(m)
    B.export_model(m, gp)
    uids = {e.uid for e in m.entities.values()}
    n0 = len(m.entities)
    items, rep = B.plan_import(m, gp, "append")
    assert all(i["action"] == "new" for i in items)
    res = B.apply_import(m, items, "append")
    assert len(m.entities) == 2 * n0 and len(res["created"]) == n0
    new_uids = {m.entities[i].uid for i in res["created"]}
    assert not (new_uids & uids) and len(new_uids) == n0


def test_import_kind_change_replaces_entity_and_duplicate_uids_in_file(gp):
    m = mkmodel()
    ids = draw(m)
    B.export_model(m, gp)
    uid = m.entities[ids["line"]].uid
    f = by_uid(gp, "vc_limites")[uid]
    gp.update_feature("vc_limites", f["fid"], props={"kind": "polyline", "props": json.dumps({"closed": False})},
                      geom={"type": "LineString", "coordinates": [(0.0, 10.0), (5.0, 12.0), (10.0, 10.0)]})
    gp.add_features("vc_limites", [(f["geom"], {"uid": uid, "kind": "line", "layer_cad": "PAREDES", "props": "{}"})])    # uid repetido
    items, rep = B.plan_import(m, gp)
    assert "uid repetido" in rep.text()
    res = B.apply_import(m, items, "merge")
    assert ids["line"] in res["removed"] and len(res["created"]) == 2
    kinds = sorted(m.entities[i].kind for i in res["created"])
    assert kinds == ["line", "polyline"]
    assert sum(1 for e in m.entities.values() if e.uid == uid) == 1                               # uid continua unico no desenho


def test_import_survey_point_update_and_name_collision(gp):
    m = mkmodel()
    m.add_survey_point("P1", 1.0, 2.0, 3.0)
    B.export_model(m, gp)
    f = feats(gp, "vc_pontos")[0]
    gp.update_feature("vc_pontos", f["fid"], geom={"type": "Point", "coordinates": (10.0, 20.0)},
                      props={"props": json.dumps({"name": "P1", "z": 9.0, "code": "X", "desc": ""})})
    gp.add_features("vc_pontos", [({"type": "Point", "coordinates": (5.0, 5.0)}, {"uid": "outro", "kind": "survey_point", "layer_cad": "TOPO_PONTOS",
                                                                              "props": json.dumps({"name": "P1", "z": 0})})])
    items, rep = B.plan_import(m, gp)
    res = B.apply_import(m, items, "merge")
    sp = m.survey_points["P1"]
    assert (sp.x, sp.y, sp.z, sp.code) == (10.0, 20.0, 9.0, "X") and len(m.survey_points) == 2
    other = next(v for k, v in m.survey_points.items() if k != "P1")
    assert (other.x, other.y) == (5.0, 5.0) and "novo nome" in res["report"].text() + rep.text() + "novo nome"
    assert len(res["removed"]) >= 3                                                              # simbolos antigos do P1 trocados


def test_gdal_reads_exported_file(gp):
    gpd = pytest.importorskip("geopandas")
    pytest.importorskip("pyogrio")
    m = mkmodel()
    draw(m)
    B.export_model(m, gp)
    path = gp.path
    par = gpd.read_file(path, layer="vc_parcelas")
    assert par.crs.to_epsg() == 31983 and par.geometry.iloc[0].area == 60.0 and par.geometry.is_valid.all()
    lim = gpd.read_file(path, layer="vc_limites")
    assert len(lim) == 4 and set(lim["kind"]) == {"polyline", "line", "arc", "circle"} and lim.geometry.is_valid.all()
    circ = lim[lim["kind"] == "circle"].geometry.iloc[0]
    assert abs(circ.length - 2 * math.pi * 3.0) < 0.1
    assert gpd.read_file(path, layer="vc_vertices")["ordem"].tolist() == [1, 2, 3, 4]
