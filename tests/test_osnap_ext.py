import math
import types

import pytest

from core import osnap_ext as X
from model.cad_model_ext import CADModelEx as Model
from model.cad_model_topo import CADModelTopo

ALL = ("endpoint", "midpoint", "center", "node", "quadrant", "intersection", "insertion", "perpendicular", "tangent", "nearest")


def best(m, modes, p, R=3.0, base=None):
    return X.pick_best(X.find_snaps(m, modes, p[0], p[1], R, base), p[0], p[1])


def test_geometry_helpers():
    assert X.closest_on_segment((5, 5), (0, 0), (10, 0))[0] == (5, 0)
    assert X.closest_on_segment((-5, 5), (0, 0), (10, 0))[0] == (0, 0)
    assert X.foot_on_segment((5, 5), (0, 0), (10, 0)) == (5, 0) and X.foot_on_segment((-5, 5), (0, 0), (10, 0)) is None
    assert X.seg_intersection((0, 0), (10, 10), (0, 10), (10, 0)) == pytest.approx((5, 5))
    assert X.seg_intersection((0, 0), (1, 0), (0, 1), (1, 1)) is None
    assert X.seg_intersection((0, 0), (4, 0), (5, -1), (5, 1)) is None
    pts = X.seg_circle((-10, 0), (10, 0), (0, 0), 5)
    assert sorted(pts) == [(-5.0, 0.0), (5.0, 0.0)] and X.seg_circle((-1, 0), (1, 0), (0, 0), 5) == []
    cc = X.circle_circle((0, 0), 5, (6, 0), 5)
    assert len(cc) == 2 and all(abs(math.hypot(x, y) - 5) < 1e-9 for x, y in cc)
    assert X.circle_circle((0, 0), 1, (10, 0), 1) == []
    t = X.circle_tangents((10, 0), (0, 0), 5)
    assert len(t) == 2
    for x, y in t:
        assert abs(math.hypot(x, y) - 5) < 1e-9 and abs((x * (x - 10) + y * y)) < 1e-9
    assert X.circle_tangents((1, 0), (0, 0), 5) == []
    assert X.circle_nearest((10, 0), (0, 0), 5) == (5.0, 0.0) and X.circle_nearest((0, 0), (0, 0), 5) is None


def test_basic_modes_as_before():
    m = Model()
    m.line((0, 0), (10, 0))
    m.circle((20, 20), 5)
    assert best(m, ("endpoint",), (0.5, 0.5))[:3] == ("endpoint", 0, 0)
    assert best(m, ("midpoint",), (5.2, 0.4))[:3] == ("midpoint", 5.0, 0.0)
    assert best(m, ("center",), (20.5, 19.5))[:3] == ("center", 20, 20)
    assert best(m, ("quadrant",), (25.3, 20.2))[:3] == ("quadrant", 25, 20)
    assert best(m, ("endpoint",), (5, 0)) is None
    assert best(m, (), (0, 0)) is None


def test_intersection_line_line_and_priority():
    m = Model()
    m.line((0, 0), (10, 10))
    m.line((0, 10), (10, 0))
    k, x, y, _ = best(m, ALL, (5.4, 4.8))
    assert k == "intersection" and (x, y) == pytest.approx((5, 5))
    assert best(m, ("endpoint", "midpoint"), (5, 5)) is not None and best(m, ("endpoint",), (5, 5)) is None


def test_intersection_polyline_and_no_false_vertex_hit():
    m = Model()
    m.polyline([(0, 0), (10, 0), (10, 10)])
    k = best(m, ("intersection",), (10.2, 0.1))
    assert k is None                                        # vertice comum da propria polilinha nao e intersecao
    m.line((5, -5), (5, 5))
    assert best(m, ("intersection",), (5.1, 0.2))[:3] == ("intersection", 5.0, 0.0)


def test_intersection_line_circle_and_circle_circle():
    m = Model()
    m.line((-10, 0), (10, 0))
    m.circle((0, 0), 5)
    k, x, y, _ = best(m, ("intersection",), (5.2, 0.3))
    assert k == "intersection" and (x, y) == pytest.approx((5, 0))
    m2 = Model()
    m2.circle((0, 0), 5)
    m2.circle((6, 0), 5)
    r = X.find_snaps(m2, ("intersection",), 3.0, 4.0, 1.0, None)
    assert r and r[0][1:3] == pytest.approx((3.0, 4.0))


def test_nearest_and_perpendicular_tangent():
    m = Model()
    m.line((0, 0), (10, 0))
    k, x, y, _ = best(m, ("nearest",), (3.3, 0.9))
    assert k == "nearest" and (x, y) == pytest.approx((3.3, 0.0))
    assert best(m, ("perpendicular",), (3.3, 0.9)) is None                # sem ponto-base
    k, x, y, _ = best(m, ("perpendicular",), (3.0, 0.5), base=(3.0, 8.0))
    assert k == "perpendicular" and (x, y) == pytest.approx((3.0, 0.0))
    assert best(m, ("perpendicular",), (0.2, 0.3), base=(-3.0, 8.0)) is None   # pe fora do segmento
    c = Model()
    c.circle((0, 0), 5)
    ts = X.circle_tangents((10, 0), (0, 0), 5)
    k, x, y, _ = best(c, ("tangent",), (ts[0][0] + 0.2, ts[0][1] + 0.1), base=(10, 0))
    assert k == "tangent" and (x, y) == pytest.approx(ts[0])
    assert best(c, ("tangent",), (ts[0][0], ts[0][1]), base=None) is None
    k, x, y, _ = best(c, ("perpendicular",), (5.2, 0.1), base=(10, 0))
    assert k == "perpendicular" and (x, y) == pytest.approx((5, 0))


def test_node_survey_points_and_insertion():
    m = CADModelTopo()
    m.add_survey_point("P1", 100.0, 200.0, 5.0)
    k = best(m, ("node",), (100.4, 200.3), R=1.0)
    assert k[0] == "node" and k[1:3] == (100.0, 200.0)
    sz = max(0.6, m.text_height * 0.35)
    assert best(m, ("endpoint",), (100.0 + sz, 200.0), R=0.5)[0] == "endpoint"      # extremos da cruzeta do ponto
    e = types.SimpleNamespace(kind="insert", points=[(5.0, 5.0)], layer="0", radius=0.0)
    m.entities[999] = e
    m.bbox_orig = m.bbox
    m.bbox = lambda ent, _o=m.bbox_orig: (5.0, 5.0, 5.0, 5.0) if ent is e else _o(ent)
    m.snap_points_orig = m.snap_points
    m.snap_points = lambda ent, _o=m.snap_points_orig: iter(()) if ent is e else _o(ent)
    k = best(m, ("insertion",), (5.2, 5.1), R=1.0)
    assert k and k[0] == "insertion" and k[3] == 999


def test_hidden_layers_and_hatch_text_ignored_for_geometric_modes():
    m = Model()
    a = m.line((0, 0), (10, 0))
    m.add_layer("X")
    m.current_layer = "X"
    m.line((0, -5), (0, 5))
    m.layers["X"].visible = False
    assert best(m, ("intersection", "nearest"), (0.1, 0.1)) is not None and \
        best(m, ("intersection",), (0.1, 0.1)) is None
    m.current_layer = "0"
    m.hatch([(0, 0), (10, 0), (10, 10)])
    m.text((50, 50), "oi", 5.0)
    assert best(m, ("nearest",), (5.0, 5.0), R=0.5) is None


def test_time_budget_degrades_gracefully():
    m = Model()
    for i in range(200):
        m.line((0, i), (100, i + 0.5))
    ticks = iter(range(10 ** 6))
    r = X.find_snaps(m, ("nearest", "intersection"), 50, 50, 3.0, None, budget_s=0.0, clock=lambda: next(ticks))
    assert isinstance(r, list)                                          # nao levanta; pode vir incompleto


def test_provider_wrapper():
    m = Model()
    m.line((0, 0), (10, 0))
    st = types.SimpleNamespace(osnap=True, osnap_modes=("endpoint", "nearest"), base_point=None)
    P = lambda x, y: types.SimpleNamespace(x=lambda: x, y=lambda: y)         # noqa: E731
    Hit = lambda kind, pt, eid: (kind, pt.x(), pt.y(), eid)                  # noqa: E731
    f = X.make_provider(m, st, Hit, P)
    assert f(P(0.3, 0.2), 1.0)[0] == "endpoint"
    assert f(P(4.0, 0.2), 1.0)[0] == "nearest"
    st.osnap = False
    assert f(P(0.3, 0.2), 1.0) is None
    st.osnap, st.osnap_modes = True, ()
    assert f(P(0.3, 0.2), 1.0) is None
    st.osnap_modes, st.base_point = ("perpendicular",), P(4.0, 7.0)
    assert f(P(4.1, 0.2), 1.0)[0] == "perpendicular"
