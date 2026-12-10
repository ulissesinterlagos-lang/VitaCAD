"""VitaCAD FASE 3 - clothoid, superelevacao, intersecao, cadernetas, tiles, DXF."""
import math

import pytest

from core import dxf2000, fieldbook, serial_link, sigef_client, tiles
from model import clothoid, intersection, superelev
from model.cad_model_fase3 import CADModelFase3
from model.contour_smooth import catmull_rom, chaikin, label_contours
from model.dimstyle import DimStyle, StyleBook


def test_clothoid_point_and_theta():
    A = math.sqrt(300.0 * 80.0)
    x, y, tau = clothoid.clothoid_point(A, 80.0)
    assert tau == pytest.approx(80.0 / (2 * 300.0), rel=1e-9)
    assert 79.0 < x < 80.0
    assert 0.0 < y < 5.0


def test_spiral_elements_and_stations():
    el = clothoid.spiral_elements(300.0, 80.0, 60.0)
    assert el is not None
    assert el["A"] == pytest.approx(math.sqrt(24000.0))
    assert el["L_total"] == pytest.approx(2 * 80.0 + el["Lc"])
    st = clothoid.spiral_stations(1000.0, el)
    assert st["TS"] == pytest.approx(1000.0 - el["Ts"])
    assert st["ST"] == pytest.approx(st["TS"] + el["L_total"])
    assert st["SC"] < st["CS"]


def test_scs_geometry_closure():
    res = clothoid.scs_report((0.0, 0.0), 0.0, 1000.0, 300.0, 80.0, 60.0, 1.0, 5.0)
    assert res is not None
    pts = res["pontos"]
    assert len(pts) > 20
    total = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
    assert total == pytest.approx(res["elementos"]["L_total"], rel=0.01)
    assert clothoid.spiral_elements(300.0, 200.0, 10.0) is None


def test_superelev_and_widening():
    assert superelev.superelev(150.0, 60.0) == pytest.approx(6.0)
    assert superelev.superelev(2000.0, 60.0) == pytest.approx(0.0)
    assert superelev.runoff_length(60.0, 6.0, 2) > 10.0
    assert superelev.widening(100.0, 60.0, 2) > 0.0
    assert superelev.cross_slope(0.0, 10.0, 50.0, 150.0, 190.0, 6.0) == pytest.approx(-2.0)
    assert superelev.cross_slope(100.0, 10.0, 50.0, 150.0, 190.0, 6.0) == pytest.approx(6.0)
    mid = superelev.cross_slope(30.0, 10.0, 50.0, 150.0, 190.0, 6.0)
    assert -2.0 < mid < 6.0


def test_intersection_and_turn():
    a = [(-100.0, 0.0), (100.0, 0.0)]
    b = [(0.0, -100.0), (0.0, 100.0)]
    res = intersection.intersection_returns(a, b, 8.0)
    assert res is not None
    assert res["centro"] == pytest.approx((0.0, 0.0))
    assert res["angulo_deg"] == pytest.approx(90.0)
    assert len(res["concordancias"]) == 4
    f = res["concordancias"][0]
    assert f["tangent"] == pytest.approx(8.0, rel=1e-6)
    tp = intersection.turn_path((0.0, 0.0), 0.0, 90.0, 12.0, 6.0)
    assert tp["arraste"] > 0.0
    assert len(tp["dianteiro"]) == len(tp["traseiro"])


def test_sdr33_and_gts7_and_nikon():
    sdr = ("00NMSDR33 V04-04.02" + chr(10)
           + "08TP" + "M1".ljust(16) + "100.000".ljust(16)
           + "200.000".ljust(16) + "10.500".ljust(16) + "MARCO".ljust(16) + chr(10))
    r = fieldbook.parse_any(sdr, "job.sdr")
    assert r["format"] == "SDR33" and len(r["points"]) == 1
    assert r["points"][0]["x"] == pytest.approx(200.0)
    assert r["points"][0]["y"] == pytest.approx(100.0)
    gts = "STN,1,1.500," + chr(10) + "SS,2,1.400,100.000,90.0000,45.0000,PT" + chr(10)
    g = fieldbook.parse_any(gts, "job.gts")
    assert g["format"] == "GTS7" and len(g["obs"]) == 1
    nik = "MP,P1,100.0,200.0,10.0,MARCO" + chr(10)
    n = fieldbook.parse_any(nik, "job.raw")
    assert n["format"] == "NIKON" and n["points"][0]["x"] == pytest.approx(200.0)


def test_landxml_roundtrip_and_jobxml():
    pts = [{"name": "M1", "x": 200.0, "y": 100.0, "z": 10.0, "code": "MARCO"}]
    xml = fieldbook.export_landxml(pts)
    r = fieldbook.parse_any(xml, "p.xml")
    assert r["format"] == "LANDXML"
    assert r["points"][0]["y"] == pytest.approx(100.0)
    assert r["points"][0]["x"] == pytest.approx(200.0)
    jxl = ("<JobFile><FieldBook><PointRecord><Name>M2</Name><North>50.0</North>"
           "<East>60.0</East><Elevation>5.0</Elevation></PointRecord></FieldBook></JobFile>")
    j = fieldbook.parse_any(jxl, "p.jxl")
    assert j["format"] == "JOBXML" and j["points"][0]["x"] == pytest.approx(60.0)


def test_observation_reduction():
    gts = "STN,1,1.500," + chr(10) + "SS,P2,1.500,100.000,90.0000,0.0000,PT" + chr(10)
    res = fieldbook.parse_any(gts, "j.gts")
    pts = fieldbook.observations_to_points(res, (100.0, 100.0), 10.0, 0.0)
    assert len(pts) == 1
    assert pts[0]["y"] == pytest.approx(200.0, abs=1e-6)
    assert pts[0]["x"] == pytest.approx(100.0, abs=1e-6)


def test_serial_simulator():
    payload = "MP,P1,10.0,20.0,1.0,X" + chr(10)
    txt, fmt = serial_link.download("", "NIKON_RAW",
                                    link=serial_link.LoopbackLink(payload))
    assert txt == payload
    r = fieldbook.parse_any(txt, "", fmt)
    assert r["points"][0]["x"] == pytest.approx(20.0)
    assert isinstance(serial_link.available(), bool)


def test_tiles_math_and_cache(tmp_path):
    x, y = tiles.lonlat_to_tile(-46.6333, -23.5505, 16)
    tx, ty = int(x), int(y)
    lw, ln_, le, ls = tiles.tile_bounds(tx, ty, 16)
    assert lw <= -46.6333 <= le and ls <= -23.5505 <= ln_
    plan = tiles.mosaic_plan(-46.64, -23.56, -46.62, -23.54, 16, 23)
    assert plan["n"] >= 1
    assert plan["residuo_max_m"] < 50.0
    c = tiles.TileCache(str(tmp_path / "cache"))
    c.put(tx, ty, 16, b"abc")
    assert c.get(tx, ty, 16) == b"abc" and c.count() == 1
    with pytest.raises(RuntimeError):
        tiles.fetch_tile("http://x/{z}/{x}/{y}.png", 1, 1, 1)


def test_sigef_queue_offline(tmp_path):
    q = sigef_client.JobQueue()
    j = q.add("SIGEF", "M1", {"a": 1})
    assert q.mark(j.id, "ENVIADO")
    p = tmp_path / "fila.json"
    q.save(str(p))
    q2 = sigef_client.JobQueue()
    assert q2.load(str(p)) == 1
    assert "FILA DE INTEGRACAO" in q2.report()
    cli = sigef_client.OnlineClient()
    assert not cli.ready()
    with pytest.raises(RuntimeError):
        cli.request("parcelas")


def test_dimstyle_and_smoothing():
    book = StyleBook()
    assert book.format_value(123.456, "PADRAO") == "123.46"
    book.add(DimStyle("X", decimals=3, suffix=" m"))
    assert book.format_value(1.0, "X") == "1.000 m"
    pts = [(0, 0), (10, 0), (10, 10), (0, 10)]
    sm = chaikin(pts, 2, closed=True)
    assert len(sm) > len(pts)
    cr = catmull_rom(pts, 6)
    assert len(cr) > len(pts)
    labels = label_contours([(10.0, [pts]), (11.0, [pts])], spacing=15.0, text_h=2.0, min_len=10.0)
    assert labels and all("pos" in lb for lb in labels)


def test_dxf2000_roundtrip(tmp_path):
    m = CADModelFase3()
    assert "VIA_ESPIRAL" in m.layers and "PAREDES" in m.layers
    m.current_layer = "PAREDES"
    m.rect((0, 0), (10, 10))
    m.circle((20, 20), 5)
    m.line((0, 0), (30, 30))
    m.text((1, 1), "OLA", 2.5)
    m.hatch([(40, 0), (50, 0), (50, 10), (40, 10)], "SOLID")
    a = m.line((100, 0), (110, 0))
    m.define_block("BL", [a], (100, 0))
    m.insert("BL", (200, 200), 2.0, 0.0)
    p = tmp_path / "r2000.dxf"
    dxf2000.save(str(p), m)
    txt = p.read_text(encoding="utf-8")
    assert "AC1015" in txt and "LWPOLYLINE" in txt and "HATCH" in txt
    assert "INSERT" in txt and "BLOCK_RECORD" in txt
    m2 = CADModelFase3()
    st = dxf2000.load(str(p), m2)
    assert st["imported"] >= 5
    kinds = {e.kind for e in m2.entities.values()}
    assert {"polyline", "circle", "line", "text", "hatch"} <= kinds


def test_model_fase3_undo_compat():
    m = CADModelFase3()
    snap = m.snapshot()
    res = clothoid.scs_report((0, 0), 0.0, 1000.0, 300.0, 80.0, 60.0)
    ids = m.draw_alignment("A", res)
    assert ids and all(i in m.entities for i in ids)
    assert "A" in m.alignments
    m.restore(snap)
    assert not m.alignments
    m.restore({"entities": {}})
    assert isinstance(m.entities, dict)
