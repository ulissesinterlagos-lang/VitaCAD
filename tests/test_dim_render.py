import math

import pytest

from model import dim_render as R
from model import dimstyle_ext as X
from model.cad_model_ext import CADModelEx as Model


def mk(kind="aligned", p1=(0, 0), p2=(20, 0), q=(10, 6), val=20.0):
    m = Model()
    eid = m.dimension(kind, p1, p2, q, val)
    return m.entities[eid]


def style(**kw):
    b = X.StyleBookEx()
    return b.new("T", **kw)


def kinds(prims): return [p.kind for p in prims]


def test_unhandled_kinds_return_none():
    e = mk()
    e.dim_kind = "angular"
    assert R.styled_primitives(e, style()) is None
    e2 = mk()
    e2.kind = "line"
    assert R.styled_primitives(e2, style()) is None


def test_aligned_basic_structure_and_text():
    e = mk()
    e.text = "20.00"
    st = style(text_height=2.0, arrow_size=2.0, ext_offset=1.0, ext_overshoot=1.5, gap=0.5, font="Tahoma", text_bold=True, text_color="#112233")
    pr = R.styled_primitives(e, st)
    assert kinds(pr) == ["line", "line", "line", "poly", "poly", "text"]
    ext1, ext2, dim = pr[0], pr[1], pr[2]
    assert ext1.points[0] == pytest.approx((0, 1.0)) and ext1.points[1] == pytest.approx((0, 7.5))   # afasta 1 e passa 1.5
    assert dim.points == [pytest.approx((0, 6)), pytest.approx((20, 6))] or dim.points == [(0, 6), (20, 6)]
    t = pr[-1]
    assert t.text == "20.00" and t.font == "Tahoma" and t.bold and t.color == "#112233" and t.height == 2.0
    assert t.points[0] == pytest.approx((10, 6 + 0.5 + 2.0)) and t.align == "center"


def test_scale_multiplies_sizes():
    e = mk()
    a = R.styled_primitives(e, style(text_height=2.0, scale=1.0))
    b = R.styled_primitives(e, style(text_height=2.0, scale=3.0))
    assert b[-1].height == pytest.approx(6.0) and a[-1].height == pytest.approx(2.0)


@pytest.mark.parametrize("arrow,expect", [("closed", ["poly", "poly"]), ("open", ["line"] * 4), ("tick", ["line", "line"]),
                                           ("dot", ["poly", "poly"]), ("none", [])])
def test_terminator_types(arrow, expect):
    e = mk()
    pr = R.styled_primitives(e, style(arrow_first=arrow, arrow_second=arrow))
    body = [p.kind for p in pr[3:-1]]
    assert body == expect


def test_terminator_geometry():
    tip, u = (0.0, 0.0), (1.0, 0.0)
    c = R.terminator("closed", tip, u, 3.0)[0]
    assert c.points[0] == tip and all(p[0] == pytest.approx(-3.0) for p in c.points[1:]) and abs(c.points[1][1]) == pytest.approx(0.5)
    t = R.terminator("tick", tip, u, 2.0)[0]
    (x1, y1), (x2, y2) = t.points
    assert math.hypot(x2 - x1, y2 - y1) == pytest.approx(2.0) and abs(abs(y2 - y1) - abs(x2 - x1)) < 1e-9   # 45 graus
    d = R.terminator("dot", tip, u, 4.0)[0]
    assert len(d.points) == R.DOT_SIDES and all(math.hypot(*p) == pytest.approx(2.0) for p in d.points)
    assert R.terminator("closed", tip, u, 0) == [] and R.terminator("none", tip, u, 3) == []


def test_mixed_terminators_each_end():
    e = mk()
    pr = R.styled_primitives(e, style(arrow_first="dot", arrow_second="tick"))
    assert [p.kind for p in pr[3:-1]] == ["poly", "line"]


def test_short_dimension_puts_arrows_outside_with_stubs():
    e = mk(p2=(3, 0), q=(1.5, 5), val=3.0)
    st = style(arrow_size=2.0)
    pr = R.styled_primitives(e, st)
    dim = pr[2]
    assert dim.points[0][0] == pytest.approx(0 - 3.0) and dim.points[1][0] == pytest.approx(3 + 3.0)
    arrow = pr[3]
    assert arrow.points[0] == pytest.approx((0.0, 5.0))
    assert arrow.points[1][0] < 0                                       # corpo fora da cota, ponta apontando para dentro


def test_suppress_extension_lines():
    e = mk()
    full = len(R.styled_primitives(e, style()))
    one = R.styled_primitives(e, style(suppress_ext1=True))
    both = R.styled_primitives(e, style(suppress_ext1=True, suppress_ext2=True))
    assert len(one) == full - 1 and len(both) == full - 2 and kinds(both)[0] == "line"


def test_text_placement_offsets():
    e = mk()
    h, gap = 2.0, 0.5
    ys = {}
    for pl in ("above", "centered", "below"):
        ys[pl] = R.styled_primitives(e, style(text_height=h, gap=gap, text_placement=pl))[-1].points[0][1]
    assert ys["above"] == pytest.approx(6 + gap + h) and ys["centered"] == pytest.approx(6 + h / 2) and ys["below"] == pytest.approx(6 - gap)


def test_horizontal_vertical_and_per_origin_direction():
    m = Model()
    eid = m.dimension("horizontal", (0, 0), (10, 8), (5, 4), 10.0)       # origens em lados opostos da cota
    pr = R.styled_primitives(m.entities[eid], style(ext_offset=0.5, ext_overshoot=1.0))
    e1, e2 = pr[0], pr[1]
    assert e1.points[0][1] == pytest.approx(0.5) and e1.points[1][1] == pytest.approx(5.0)       # sobe
    assert e2.points[0][1] == pytest.approx(7.5) and e2.points[1][1] == pytest.approx(3.0)       # desce
    eid = m.dimension("vertical", (0, 0), (0, 10), (6, 5), 10.0)
    pr = R.styled_primitives(m.entities[eid], style())
    assert pr[2].points[0][0] == pytest.approx(6) and pr[2].points[1][0] == pytest.approx(6)


def test_radius_and_diameter_use_leader_terminator():
    m = Model()
    eid = m.dimension_radial((0, 0), (5, 5), 5.0, diameter=False)
    pr = R.styled_primitives(m.entities[eid], style(arrow_leader="tick"))
    assert kinds(pr) == ["line", "line", "text"]
    eid = m.dimension_radial((0, 0), (5, 5), 5.0, diameter=True)
    pr = R.styled_primitives(m.entities[eid], style(arrow_leader="open"))
    assert kinds(pr) == ["line"] + ["line"] * 4 + ["text"]
    pr = R.styled_primitives(m.entities[eid], style(arrow_leader="none"))
    assert kinds(pr) == ["line", "text"]


def test_degenerate_inputs_do_not_crash():
    e = mk(p1=(0, 0), p2=(0, 0), q=(0, 0), val=0.0)
    assert R.styled_primitives(e, style())                          # nao levanta
    e.points = e.points[:2]
    assert R.styled_primitives(e, style()) == []
