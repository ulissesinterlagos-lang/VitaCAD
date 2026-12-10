"""VitaCAD - suite consolidada (geometria, model, DXF, camadas, blocos, grips)."""
import math

import pytest

from core import dxf
from core.coordinates import CoordinateError, parse
from core.seed import seed_project
from model import geom
from model import hatch as hatch_mod
from model.cad_model import CADModel
from model.cad_model_ext import CADModelEx


@pytest.mark.parametrize("text,base,direction,expected", [
    ("100,50", None, None, (100, 50)),
    ("@50,0", (10, 10), None, (60, 10)),
    ("@100<45", (0, 0), None, (70.710678, 70.710678)),
    ("100<45", (10, 10), None, (70.710678, 70.710678)),
    ("#100,50", (10, 10), None, (100, 50)),
    ("@100<-45", (0, 0), None, (70.710678, -70.710678)),
    ("-20,-30", None, None, (-20, -30)),
    ("1e2,2.5", None, None, (100, 2.5)),
    ("100", (0, 0), 30.0, (86.602540, 50)),
])
def test_coordinates(text, base, direction, expected):
    x, y = parse(text, base=base, cursor_dir=direction)
    assert math.isclose(x, expected[0], abs_tol=1e-5)
    assert math.isclose(y, expected[1], abs_tol=1e-5)


def test_coordinate_invalid():
    with pytest.raises(CoordinateError):
        parse("100;50")


def test_geom_intersections():
    pt, t, _u = geom.seg_intersect((0, 0), (10, 0), (5, -5), (5, 5))
    assert pt == pytest.approx((5, 0)) and t == pytest.approx(0.5)
    assert geom.seg_intersect((0, 0), (10, 0), (0, 1), (10, 1)) is None
    assert geom.line_intersect(((0, 0), (10, 0)), ((5, -5), (5, 5))) == pytest.approx((5, 0))
    assert geom.reflect_point((3, 4), (0, 0), (0, 1)) == pytest.approx((-3, 4))
    cx, cy, r = geom.circle_from_3pts((1, 0), (0, 1), (-1, 0))
    assert (cx, cy) == pytest.approx((0, 0), abs=1e-9) and r == pytest.approx(1.0)
    assert geom.circle_from_3pts((0, 0), (1, 0), (2, 0)) is None


def test_hatch_lines():
    square = [(0, 0), (10, 0), (10, 10), (0, 10)]
    segs = hatch_mod.hatch_lines(square, 0.0, 2.0)
    assert len(segs) == 4
    for a, b in segs:
        assert -1e-9 <= a[0] <= 10 + 1e-9 and -1e-9 <= b[0] <= 10 + 1e-9
    assert len(hatch_mod.hatch_lines(square, 45.0, 1e-6)) <= hatch_mod.MAX_LINES + 2
    assert hatch_mod.point_in_polygon((5, 5), square)
    assert not hatch_mod.point_in_polygon((15, 5), square)


def test_model_ops():
    m = CADModel()
    eid = m.line((1, 0), (5, 0))
    new = m.mirror([eid], (0, 0), (0, 1))
    assert m.entities[new[0]].points[1] == pytest.approx((-5, 0))
    lid = m.line((0, 0), (10, 0))
    off = m.offset([lid], 5, (5, 5))
    assert m.entities[off[0]].points[0] == pytest.approx((0, 5))
    target = m.line((0, 0), (10, 0))
    cut = m.line((5, -5), (5, 5))
    assert m.trim(target, (7, 0), [cut]) is True
    assert target not in m.entities
    ext_t = m.line((0, 0), (5, 0))
    boundary = m.line((10, -5), (10, 5))
    assert m.extend(ext_t, (5, 0), [boundary]) is True
    assert m.entities[ext_t].points[1] == pytest.approx((10, 0))


def test_offset_closed_polyline():
    m = CADModel()
    eid = m.polyline([(0, 0), (10, 0), (10, 10), (0, 10)], closed=True)
    new = m.offset([eid], 2, (5, 5))
    pts = m.entities[new[0]].points
    assert sorted(p[0] for p in pts)[0] == pytest.approx(2)
    assert sorted(p[0] for p in pts)[-1] == pytest.approx(8)


def test_boundary_and_hatch_from():
    m = CADModel()
    m.rect((0, 0), (100, 100))
    inner = m.rect((20, 20), (40, 40))
    assert m.boundary_at((30, 30)) == inner
    cid = m.circle((0, 0), 10)
    hid = m.hatch_from(cid, "LINES", 45.0, 2.0)
    assert m.entities[hid].kind == "hatch" and len(m.entities[hid].points) == 64


def test_dxf_roundtrip(tmp_path):
    m = CADModel()
    m.line((0, 0), (10, 0))
    m.circle((5, 5), 3)
    m.arc((1, 0), (0, 1), (-1, 0))
    m.rect((0, 0), (4, 4))
    m.text((1, 1), "OLA", 2.5, 0.0)
    path = tmp_path / "t.dxf"
    dxf.save(str(path), m)
    m2 = CADModel()
    stats = dxf.load(str(path), m2)
    assert stats["imported"] == 5
    assert sorted(e.kind for e in m2.entities.values()) == ["arc", "circle", "line", "polyline", "text"]


def test_dxf_missing_section():
    with pytest.raises(dxf.DxfError):
        dxf.loads("0" + chr(10) + "EOF" + chr(10), CADModel())


def test_layers():
    m = CADModelEx()
    assert "PAREDES" in m.layers and m.layer_order[0] == "0"
    assert m.move_layer("COTAS", 1) is True
    m.current_layer = "PORTAS"
    eid = m.line((0, 0), (10, 0))
    assert m.rename_layer("PORTAS", "PORTAS_01") is True
    assert m.entities[eid].layer == "PORTAS_01"
    m.current_layer = "0"
    assert m.remove_layer("PORTAS_01") == 1
    assert m.entities[eid].layer == "0"


def test_visibility_and_lock():
    m = CADModelEx()
    m.current_layer = "PAREDES"
    eid = m.line((0, 0), (10, 0))
    m.layers["PAREDES"].visible = False
    assert m.pick((5, 0), 1.0) is None
    m.layers["PAREDES"].visible = True
    m.layers["PAREDES"].locked = True
    assert m.pick((5, 0), 1.0) == eid
    m.erase([eid])
    assert eid in m.entities
    assert m.trim(eid, (5, 0), []) is False


def test_effective_style():
    m = CADModelEx()
    m.current_layer = "EIXOS"
    eid = m.line((0, 0), (1, 0))
    color, lt, _lw = m.effective(m.entities[eid])
    assert color == "#FF3B30" and lt == "CENTER"
    m.entities[eid].color = "#3DDC84"
    assert m.effective(m.entities[eid])[0] == "#3DDC84"


def test_blocks_define_insert_explode():
    m = CADModelEx()
    m.current_layer = "0"
    a = m.line((0, 0), (10, 0))
    b = m.line((10, 0), (10, 10))
    assert m.define_block("L_TEN", [a, b], (0, 0)) == "L_TEN"
    ref = m.insert("L_TEN", (100, 50), 2.0, 90.0)
    subs = m.resolve(m.entities[ref])
    assert subs[0].points[0] == pytest.approx((100, 50))
    assert subs[0].points[1] == pytest.approx((100, 70))
    assert len(m.explode(ref)) == 2 and ref not in m.entities


def test_seed_and_block_usage():
    m = CADModelEx()
    seed_project(m, 0)
    kinds = {e.kind for e in m.entities.values()}
    assert {"line", "polyline", "insert", "dimension", "text", "hatch"} <= kinds
    assert len(m.blocks) == 5 and len(m.entities) > 30
    assert m.block_usage("PILAR_20") == 6
    assert m.rename_block("NORTE", "NORTE_01") is True
    assert m.delete_block("NORTE_01", purge_refs=True) is True


def test_grips():
    m = CADModelEx()
    m.current_layer = "0"
    eid = m.line((0, 0), (10, 0))
    grips = m.grips(m.entities[eid])
    assert len(grips) == 3
    assert m.apply_grip(eid, grips[0], (-5, 5)) is True
    assert m.entities[eid].points[0] == pytest.approx((-5, 5))
    cid = m.circle((0, 0), 10)
    assert m.apply_grip(cid, m.grips(m.entities[cid])[1], (25, 0)) is True
    assert m.entities[cid].radius == pytest.approx(25)


def test_dimension_refresh():
    m = CADModelEx()
    m.current_layer = "COTAS"
    eid = m.dimension("horizontal", (0, 0), (100, 0), (50, -40), 100.0)
    assert m.entities[eid].text == "100.00"
    m.apply_grip(eid, m.grips(m.entities[eid])[1], (250, 0))
    assert m.entities[eid].text == "250.00"
    r = m.dimension_radial((0, 0), (10, 0), 10.0)
    assert m.entities[r].text == "R10.00"
