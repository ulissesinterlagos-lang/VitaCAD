import math

import pytest

from core import pedit_ops as P
from model.cad_model_ext import CADModelEx as Model


def test_clean_and_lengths():
    assert P.clean([(0, 0), (0, 0), (1, 0)]) == [(0.0, 0.0), (1.0, 0.0)]
    assert P.length([(0, 0), (3, 4)]) == 5.0
    assert P.length([(0, 0), (4, 0), (4, 3)], True) == 12.0
    assert P.area([(0, 0), (4, 0), (4, 3)]) == 6.0 and P.area([(0, 0), (1, 1)]) == 0.0
    assert "FECHADA" in P.summary([(0, 0), (4, 0), (4, 3)], True) and "FECHADA" not in P.summary([(0, 0), (1, 0)], False)


def test_convert_line_arc_polyline_keep_id_layer_color():
    m = Model()
    m.current_layer = "PAREDES"
    a = m.line((0, 0), (5, 0))
    m.entities[a].color = "#FF0000"
    assert P.convert_in_place(m, m.entities[a]) == ""
    e = m.entities[a]
    assert (e.kind, e.points, e.closed, e.layer, e.color) == ("polyline", [(0.0, 0.0), (5.0, 0.0)], False, "PAREDES", "#FF0000")
    b = m.arc((0, 0), (5, 5), (10, 0))
    note = P.convert_in_place(m, m.entities[b])
    eb = m.entities[b]
    assert "aproximado" in note and eb.kind == "polyline" and len(eb.points) == P.ARC_SEGMENTS + 1
    assert eb.points[0] == pytest.approx((0, 0)) and eb.points[-1] == pytest.approx((10, 0))
    assert P.convert_in_place(m, eb) == ""
    c = m.circle((0, 0), 1)
    with pytest.raises(ValueError):
        P.convert_in_place(m, m.entities[c])


def test_set_closed_reverse():
    pts, c = P.set_closed([(0, 0), (1, 0), (1, 1), (0, 0)], True)
    assert c and len(pts) == 3
    assert P.set_closed([(0, 0), (1, 0)], True)[1] is False
    assert P.set_closed([(0, 0), (1, 0), (1, 1)], False)[1] is False
    assert P.reverse([(0, 0), (1, 1)]) == [(1, 1), (0, 0)]


def test_join_chain_orientations_and_closing():
    base = [(0, 0), (10, 0)]
    cands = [(1, [(10, 5), (10, 0)]),          # toca o fim (invertida)
             (2, [(10, 5), (0, 5)]),           # continua
             (3, [(0, 0), (0, 5)])]            # fecha o laco (toca o inicio da base e o fim do anterior)
    pts, closed, used = P.join_chain(base, cands)
    assert closed and sorted(used) == [1, 2, 3] and len(pts) == 4
    assert P.length(pts, True) == pytest.approx(30.0)
    assert P.area(pts) == pytest.approx(50.0)


def test_join_chain_prepend_and_tolerance_and_ignore():
    pts, closed, used = P.join_chain([(10, 0), (20, 0)], [(1, [(0, 0), (10, 0.0005)])], 0.001)
    assert used == [1] and pts[0] == (0.0, 0.0) and pts[-1] == (20.0, 0.0) and not closed
    pts, closed, used = P.join_chain([(10, 0), (20, 0)], [(1, [(0, 0), (10, 0.5)])], 0.001)
    assert used == [] and len(pts) == 2
    pts, closed, used = P.join_chain([(0, 0), (1, 0)], [(1, [(1, 0), (1, 0)])])           # degenerada
    assert used == []
    pts, closed, used = P.join_chain([(0, 0), (1, 0)], [(1, [(5, 5), (6, 6)]), (2, [(1, 0), (2, 0)])])
    assert used == [2] and pts[-1] == (2.0, 0.0)


def test_vertex_ops():
    pts = [(0, 0), (10, 0), (10, 10)]
    assert P.nearest_vertex(pts, (10.2, 0.1), 0.5) == 1 and P.nearest_vertex(pts, (5, 5), 0.5) is None
    assert P.nearest_segment(pts, (5, 0.2)) == 0 and P.nearest_segment(pts, (10.1, 5)) == 1
    assert P.nearest_segment(pts, (4, 6), closed=True) == 2                      # segmento de fechamento
    new, idx = P.insert_vertex(pts, False, (5, 0.3))
    assert idx == 1 and new[1] == (5.0, 0.3) and len(new) == 4
    new, idx = P.insert_vertex(pts, True, (4, 6))
    assert idx == 3 and new[-1] == (4.0, 6.0)
    assert P.delete_vertex(pts, False, 1) == [(0, 0), (10, 10)]
    assert P.delete_vertex([(0, 0), (1, 1)], False, 0) is None
    assert P.delete_vertex(pts, True, 0) is None and P.delete_vertex(pts, False, 9) is None
    assert P.move_vertex(pts, 2, (11, 12))[2] == (11.0, 12.0) and pts[2] == (10, 10)
