import csv
import json
import math
import os
import pytest
from core import cogo as C
from core import cogo_d3 as D3
from core import cogo_table as T
from core import dxf2000, dxf_native, gpkg_bridge as B, gpkg_cmd, hnor_cmd as HC, hnor_grid as G
from model.cad_model_topo import CADModelTopo
from ui import cogo_install as CI


def fresh():
    class M(CADModelTopo):
        pass
    CI.patch_model(M, [], None)
    return M()


def add(m, name, x, y, z=0.0, code="", desc=""):
    return C.sp_dict(m)[C.create(m, name, x, y, z, code, desc)].ids[0]


def sample():
    m = fresh()
    i1 = add(m, "P1", 100.0, 200.0, 612.345, "MARCO", "marco um")
    i2 = add(m, "P2", 110.0, 205.0, 600.0)
    cp = m.entities[i1].cp
    cp["z_ortho"] = 590.125
    cp["attrs"].update({"material": "concreto", "ano": 2024, "gps": 1.5})
    return m, i1, i2


# ---------- DXF R2000 / nativo ----------
@pytest.mark.parametrize("mod", [dxf2000, dxf_native])
def test_dxf_points_written_with_xyz_and_appid(mod):
    m, i1, _ = sample()
    txt = mod.dumps(m)
    pairs = txt.replace("\r", "").split("\n")
    assert "VITACAD_COGO" in pairs and "AcDbRegAppTableRecord" in pairs
    k = pairs.index("AcDbPoint")
    assert pairs[k + 1:k + 7] == ["10", "100.000000", "20", "200.000000", "30", "612.345000"]
    tables = [pairs[i + 2] for i, v in enumerate(pairs) if v == "TABLE" and pairs[i - 1] == "0"]
    assert "APPID" in tables and tables.index("APPID") < tables.index("DIMSTYLE")


@pytest.mark.parametrize("mod", [dxf2000, dxf_native])
def test_dxf_points_roundtrip_xdata(mod):
    m, i1, _ = sample()
    pts = C.parse_dxf_points(mod.dumps(m))
    p1 = next(p for p in pts if p["name"] == "P1")
    assert (p1["x"], p1["y"], p1["z"]) == (100.0, 200.0, 612.345) and p1["zortho"] == 590.125
    assert p1["code"] == "MARCO" and p1["attrs"] == {"material": "concreto", "ano": 2024, "gps": 1.5}
    m2 = fresh()
    assert C.apply_dxf_points(m2, pts) == 2
    cp = next(e.cp for e in C.point_entities(m2) if e.cp["name"] == "P1")
    assert cp["z"] == 612.345 and cp["z_ortho"] == 590.125 and cp["attrs"]["ano"] == 2024


# ---------- GeoPackage ----------
@pytest.fixture
def gp(tmp_path):
    g = gpkg_cmd.create_project(str(tmp_path / "t.gpkg"), 31983)
    yield g
    g.close()


def test_gpkg_props_keep_cogo_fields(gp):
    m, i1, i2 = sample()
    B.export_model(m, gp)
    props = {json.loads(f["props"]["props"])["name"]: json.loads(f["props"]["props"]) for f in gp.iter_features("vc_pontos")}
    assert props["P1"]["z_ortho"] == 590.125 and props["P1"]["number"] == 1
    assert props["P1"]["attrs"] == {"material": "concreto", "ano": 2024, "gps": 1.5}
    assert "z_ortho" not in props["P2"] and "attrs" not in props["P2"]


def test_gpkg_legacy_point_props_unchanged(gp):
    m = CADModelTopo()
    m.add_survey_point("P1", 100.0, 200.0, 12.5, "CERCA", "canto")
    B.export_model(m, gp)
    f = next(iter(gp.iter_features("vc_pontos")))
    assert json.loads(f["props"]["props"]) == {"name": "P1", "z": 12.5, "code": "CERCA", "desc": "canto"}


def test_gpkg_roundtrip_restores_cogo_fields(gp):
    m, i1, i2 = sample()
    B.export_model(m, gp)
    m2 = fresh()
    items, rep = B.plan_import(m2, gp, "merge")
    B.apply_import(m2, items, "merge")
    cps = {e.cp["name"]: e.cp for e in C.point_entities(m2)}
    assert set(cps) == {"P1", "P2"}
    assert cps["P1"]["z"] == 612.345 and cps["P1"]["z_ortho"] == 590.125 and cps["P1"]["number"] == 1
    assert cps["P1"]["attrs"] == {"material": "concreto", "ano": 2024, "gps": 1.5}
    assert cps["P2"]["z_ortho"] is None


def test_gpkg_merge_detects_attr_only_change(gp):
    m, i1, _ = sample()
    B.export_model(m, gp)
    m2 = fresh()
    B.apply_import(m2, *[B.plan_import(m2, gp, "merge")[0]], "merge")
    items, _ = B.plan_import(m2, gp, "merge")
    assert {it["action"] for it in items} == {"unchanged"}
    next(e for e in C.point_entities(m2) if e.cp["name"] == "P1").cp["z_ortho"] = 1.0
    C.ensure(m2)
    items, _ = B.plan_import(m2, gp, "merge")
    assert [it["action"] for it in items if it["spec"]["survey"]["name"] == "P1"] == ["replace"]


def test_d3_helpers_ignore_files_without_extras():
    m = fresh()
    name = C.create(m, "A", 1, 2, 3)
    assert D3.apply_extra(m, name, {"name": "A"}) is False
    assert D3.same_extra(C.sp_dict(m)[name], {"cogo": {}}) is True
    assert D3.spec_extra({"number": "x", "attrs": "no"}) == {}


# ---------- grade hgeoHNOR ----------
def write_grid(path, lon0, lat_top, n, step, fn):
    with open(path, "w") as fh:
        for j in range(n):
            for i in range(n):
                lon, lat = lon0 + i * step, lat_top - j * step
                fh.write(" %.7f   %.7f   %.3f\n" % (lon, lat, fn(lon, lat)))


@pytest.fixture
def hdir(tmp_path):
    f = lambda lon, lat: 10.0 + 0.5 * (lon - 300.0) - 2.0 * lat
    write_grid(tmp_path / "x_SAT-RN_AAAA1_fatores-conversão.txt", 300.0, 10.0, 11, 1.0, f)
    write_grid(tmp_path / "x_SAT-RN_AAAA1_incertezas.txt", 300.0, 10.0, 11, 1.0, lambda a, b: 0.05)
    g2 = lambda lon, lat: -20.0
    write_grid(tmp_path / "x_SAT-RN_BBBB2_fatores-conversão.txt", 303.0, 7.0, 3, 1.0, g2)
    (tmp_path / "polig_hgeoHNOR_BBBB.txt").write_text(" -56.5   6.5\n -56.5   4.5\n -54.5   4.5\n -54.5   6.5\n")
    return tmp_path, f


def test_grid_bilinear_exact_on_linear_field(hdir):
    d, f = hdir
    g = G.load_xyz(str(d / "x_SAT-RN_AAAA1_fatores-conversão.txt"))
    assert (g.nx, g.ny) == (11, 11) and abs(g.dlon - 1.0) < 1e-9
    for lon, lat in ((300.0, 10.0), (305.37, 4.81), (-55.0 - 1.0 + 0.123, 0.5), (310.0, 0.0)):
        assert g.at(lon, lat) == pytest.approx(f(lon % 360.0, lat), abs=1e-6)
    with pytest.raises(G.OutOfGrid):
        g.at(299.9, 5.0)
    with pytest.raises(G.OutOfGrid):
        g.at(305.0, 10.1)


def test_discover_polygon_selects_region_and_default(hdir):
    d, f = hdir
    spec = G.discover(str(d))
    assert set(spec) == {"AAAA1", "BBBB2"} and "polygon" in spec["BBBB2"] and "polygon" not in spec["AAAA1"] and "sigma" in spec["AAAA1"]
    m = G.build(spec)
    o = m.ortho(100.0, -55.5, 5.5)
    assert o["grade"] == "BBBB2" and o["fator"] == pytest.approx(-20.0) and o["HN"] == pytest.approx(120.0)
    o = m.ortho(100.0, -52.3, 5.5)
    assert o["grade"] == "AAAA1" and o["incerteza"] == pytest.approx(0.05)
    assert o["HN"] == pytest.approx(100.0 - f(307.7, 5.5))
    with pytest.raises(G.OutOfGrid):
        m.ortho(100.0, -80.0, 5.5)


def test_load_rejects_irregular_grid(tmp_path):
    p = tmp_path / "bad.txt"
    p.write_text(" 300.0 10.0 1.0\n 301.0 10.0 1.0\n 300.0 9.0 1.0\n")
    with pytest.raises(G.HnorError):
        G.load_xyz(str(p))


def test_two_grids_without_polygon_is_an_error(hdir):
    d, _ = hdir
    spec = G.discover(str(d))
    spec["BBBB2"].pop("polygon")
    with pytest.raises(G.HnorError):
        G.build(spec)


def test_validate_csv_ibge_layout(hdir, tmp_path):
    d, f = hdir
    m = G.build(G.discover(str(d)))
    lat, lon = 5.5, -52.3
    fat = f(lon % 360.0, lat)
    csvp = tmp_path / "res.csv"
    head = ["RN", "SAT", "Região", "UF", "Latitude", "Longitude", "Data N", "Data G", "Altitude Normal (HN)", "Altitude Geométrica (h)",
            "Dif", "Fator de conversão", "Incerteza", "Resíduos", "Observação"]
    rows = [[], [], head, ["1A", "9", "N", "AP", "5,5", "-52,3", "", "", "%.4f" % (100.0 - fat), "100,0", "", ("%.3f" % (fat + 0.01)).replace(".", ","), "", "", ""]]
    with open(csvp, "w", encoding="latin-1", newline="") as fh:
        csv.writer(fh, delimiter=",", lineterminator="\n").writerows(rows)
    r = G.parse_validation_csv(str(csvp))
    assert len(r) == 1 and r[0]["h"] == 100.0 and r[0]["lat"] == 5.5
    rep = G.validate(m, r, 0.05)
    assert rep["n"] == 1 and rep["rms_fator"] == pytest.approx(0.01, abs=1e-6) and rep["acima_tol"] == 0 and rep["por_grade"] == {"AAAA1": 1}


# ---------- comando HGEOHNOR ----------
class FakeCli:
    def __init__(self):
        self.lines = []

    def log(self, s):
        self.lines.append(s)


class FakeCM:
    def __init__(self):
        self.undo = 0

    def push_undo(self):
        self.undo += 1

    def pop_undo(self):
        self.undo -= 1

    def cancel(self, silent=False):
        pass

    def start(self, token):
        self.started = token


class FakeAdapter:
    selected = set()

    def refresh(self, ids):
        self.refreshed = list(ids)


def mkwin(model):
    class W:
        pass
    w = W()
    w.model, w.commands, w.cli, w.adapter = model, FakeCM(), FakeCli(), FakeAdapter()
    return w


@pytest.fixture
def cmdenv(hdir, monkeypatch, tmp_path):
    d, f = hdir
    monkeypatch.setattr(G, "config_path", lambda: str(tmp_path / "cfg" / "hgeohnor.json"))
    HC._STATE["model"] = None
    return d, f


def test_cmd_requires_grid_then_loads_and_converts(cmdenv):
    d, f = cmdenv
    w = mkwin(fresh())
    assert "nenhuma grade" in HC.run(w, ["CONVERTER", "LL", "5.5", "-52.3", "100"])[0]
    out = HC.run(w, ["CARREGAR", str(d)])
    assert out[0].startswith("hgeoHNOR: 2 grade") and os.path.isfile(G.config_path())
    HC._STATE["model"] = None
    out = HC.run(w, ["CONVERTER", "LL", "5.5", "-52.3", "100"])
    assert "grade AAAA1" in out[-1] and ("HN %.4f" % (100.0 - f(307.7, 5.5))) in out[-1]


def test_cmd_aplicar_writes_z_ortho_and_undo_marker(cmdenv, monkeypatch):
    d, f = cmdenv
    from model import coordsys
    lat, lon = 5.5, -52.3
    e, n, zone = coordsys.latlon_to_utm(lat, lon, 22, True, "SIRGAS2000")
    m = fresh()
    add(m, "A", e, n, 100.0)
    add(m, "FORA", e - 4000000.0, n, 50.0)
    w = mkwin(m)
    HC.run(w, ["CARREGAR", str(d)])
    out = HC.run(w, ["APLICAR", "FUSO=22", "HEMI=S", "SIMULAR"])
    assert "SIMULAR" in " ".join(out) and all(r["z_ortho"] is None for r in T.rows(m))
    out = HC.run(w, ["APLICAR", "FUSO=22", "HEMI=S"])
    rows = {r["name"]: r for r in T.rows(m)}
    assert rows["A"]["z_ortho"] == pytest.approx(100.0 - f(307.7, 5.5), abs=2e-4) and rows["A"]["z"] == 100.0
    assert rows["FORA"]["z_ortho"] is None and w.commands.undo == 1 and "1 ponto(s)" in out[-1]


def test_cmd_validar_writes_log(cmdenv, tmp_path):
    d, f = cmdenv
    w = mkwin(fresh())
    HC.run(w, ["CARREGAR", str(d)])
    p = tmp_path / "v.csv"
    p.write_text("nome;lat;lon;h;hn;fator\nA;5,5;-52,3;100,0;%s;%s\n" % (("%.4f" % (100.0 - f(307.7, 5.5))).replace(".", ","), ("%.4f" % f(307.7, 5.5)).replace(".", ",")), encoding="utf-8")
    log = tmp_path / "rel.csv"
    out = HC.run(w, ["VALIDAR", str(p), "TOL=0.05", "LOG=" + str(log)])
    assert "RMS 0.000" in " ".join(out) and log.read_text(encoding="utf-8-sig").startswith("id;uf;lat;lon")


def test_install_intercepts_only_hgeohnor(cmdenv):
    w = mkwin(fresh())
    cm = w.commands
    HC.install(w)
    cm.start("LINE")
    assert cm.started == "LINE"
    cm.start("HGEOHNOR")
    assert any("HGEOHNOR CARREGAR" in ln for ln in w.cli.lines)
    assert not hasattr(cm, "started") or cm.started == "LINE"


REAL = os.environ.get("VITACAD_HNOR_DIR")


@pytest.mark.skipif(not REAL or not os.path.isdir(REAL or ""), reason="defina VITACAD_HNOR_DIR (pasta hgeoHNOR2025) para validar com a planilha do IBGE")
def test_real_ibge_residuals():
    m = G.build(G.discover(REAL))
    csvp = next(os.path.join(REAL, f) for f in os.listdir(REAL) if f.lower().endswith(".csv") and "res" in f.lower())
    rep = G.validate(m, G.parse_validation_csv(csvp), 0.05)
    assert rep["fora_grade"] == 0 and rep["rms_fator"] < 0.02 and rep["max_fator"] < 0.15
