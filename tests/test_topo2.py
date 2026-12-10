"""VitaCAD FASE 2 TOPO - testes."""
import math

import pytest

from core import raster
from model import cad_tools, roadwork, sheet, terrain2
from model.cad_model_topo2 import CADModelTopo2


def _flat(z):
    return [(0, 0, z), (100, 0, z), (100, 100, z), (0, 100, z), (50, 50, z)]


def _ramp():
    return [(0, 0, 0), (100, 0, 10), (100, 100, 10), (0, 100, 0)]


def test_tin2_slope():
    t = terrain2.TIN2(_ramp())
    s = t.slope(50.0, 50.0)
    assert s is not None
    assert s[0] == pytest.approx(10.0, rel=0.05)


def test_breaklines_keep_edge():
    pts = _flat(10.0)
    bl = [[(0, 0, 10), (100, 100, 10)]]
    t = terrain2.TIN2(pts, bl, 0.0)
    assert len(t.tris) >= 1
    assert t.elevation(50, 50) == pytest.approx(10.0, abs=0.5)


def test_slope_map_areas():
    t = terrain2.TIN2(_ramp())
    poly = [(0, 0), (100, 0), (100, 100), (0, 100)]
    r = terrain2.slope_map(t, poly, 5.0)
    assert r["cells"]
    assert sum(r["areas"].values()) == pytest.approx(10000.0, rel=0.08)


def test_flood_map():
    t = terrain2.TIN2(_flat(5.0))
    poly = [(0, 0), (100, 0), (100, 100), (0, 100)]
    r = terrain2.flood_map(t, poly, 7.0, 5.0)
    assert r["area"] == pytest.approx(10000.0, rel=0.08)
    assert r["volume"] == pytest.approx(20000.0, rel=0.10)


def test_volume_between_and_plateau():
    poly = [(0, 0), (100, 0), (100, 100), (0, 100)]
    a = terrain2.TIN2(_flat(12.0))
    b = terrain2.TIN2(_flat(10.0))
    v = terrain2.volume_between(a, b, poly, 5.0)
    assert v["corte"] == pytest.approx(20000.0, rel=0.06)
    p = terrain2.plateau_volume(a, poly, 10.0, 0.0, 0.0, 5.0)
    assert p["corte"] == pytest.approx(20000.0, rel=0.06)
    q = terrain2.plateau_volume(a, poly, 10.0, 2.0, 0.0, 5.0)
    assert q["corte"] > 0.0


def test_fillet_right_angle():
    r = cad_tools.fillet((10, 0), (0, 0), (0, 10), 5.0)
    assert r is not None
    assert r["tangent"] == pytest.approx(5.0)
    assert r["t1"] == pytest.approx((5.0, 0.0))
    assert r["t2"] == pytest.approx((0.0, 5.0))
    assert r["delta_deg"] == pytest.approx(90.0, abs=0.5)


def test_multiline_and_stretch_and_align():
    pts = [(0, 0), (10, 0), (10, 10)]
    ml = cad_tools.multiline(pts, [-1.0, 0.0, 1.0])
    assert len(ml) == 3
    assert ml[2][1][0] == pytest.approx((0.0, 1.0))
    assert ml[2][1][1] == pytest.approx((9.0, 1.0))
    sp, moved = cad_tools.stretch_points(pts, (9, -1, 11, 11), 5.0, 0.0)
    assert moved == 2 and sp[1][0] == pytest.approx(15.0)
    par = cad_tools.align_transform([(0, 0), (10, 0)], [(5, 5), (15, 5)])
    assert par["tx"] == pytest.approx(5.0) and par["scale"] == pytest.approx(1.0)


def test_slope_ticks_and_lots():
    ticks = cad_tools.slope_ticks([(0, 0), (100, 0)], [(0, -10), (100, -10)], 10.0)
    assert len(ticks) >= 9
    block = [(0, 0), (60, 0), (60, 30), (0, 30)]
    lots = cad_tools.subdivide_lots(block, 12.0, 300.0, 0)
    assert len(lots) == 5
    assert sum(l["area"] for l in lots) == pytest.approx(1800.0, rel=0.02)


def test_road_template_and_earthwork():
    tpl = roadwork.road_template()
    assert tpl[0][0] < 0 < tpl[-1][0]
    t = terrain2.TIN2(_flat(10.0))
    res = roadwork.road_earthwork(t, [(0, 50), (100, 50)], 20.0, 15.0, 10.0, 0.0, tpl)
    assert len(res["secoes"]) >= 5
    note = roadwork.service_note(res)
    assert "NOTA DE SERVICO" in note and "TOTAL CORTE" in note


def test_sheet_and_grid():
    sh = sheet.sheet_polys("A3", 1000.0, (0, 0))
    assert sh["W"] == pytest.approx(420.0) and sh["H"] == pytest.approx(297.0)
    assert len(sh["prims"]) > 8
    g = sheet.coord_grid((0, 0, 500, 500), 100.0)
    assert len(g) > 20
    assert sheet.north_arrow((0, 0), 10.0)


def test_raster_world(tmp_path):
    w = raster.world_from_bounds(100, 80, 500000.0, 7400000.0, 0.5)
    p = tmp_path / "img.jgw"
    raster.write_world(str(p), **{k: w[k] for k in ("A", "D", "B", "E", "C")}, Ff=w["F"])
    r = raster.read_world(str(p))
    assert r["A"] == pytest.approx(0.5) and r["E"] == pytest.approx(-0.5)
    fp = raster.footprint(r, 100, 80)
    assert fp[2][0] == pytest.approx(500050.0)
    assert fp[2][1] == pytest.approx(7399960.0)


def test_model_topo2_layers_and_undo():
    m = CADModelTopo2()
    assert "TOPO_TALUDE" in m.layers and "PRANCHA_MOLDURA" in m.layers
    assert "PAREDES" in m.layers
    snap = m.snapshot()
    ids = m.draw_many("LOTEAMENTO", [[(0, 0), (10, 0), (10, 10), (0, 10)]])
    assert ids and all(i in m.entities for i in ids)
    m.restore(snap)
    assert not m.lots
    m.restore({"entities": {}})
    assert isinstance(m.entities, dict)
