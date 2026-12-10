import math

import pytest

from core import preview_shapes as PS


def kinds(r):
    return [p[0] for p in r]


def test_unhandled_returns_none():
    assert PS.shapes("DIMLINEAR", 2, [(0, 0)], (1, 1)) is None
    assert PS.shapes("INSERT", 1, [], (1, 1)) is None
    assert PS.shapes("LINE", 0, [], None) is None


def test_line_pline():
    assert PS.shapes("LINE", 0, [], (5, 5)) == []
    assert PS.shapes("LINE", 1, [(0, 0)], (5, 5)) == [("line", (0, 0), (5, 5), "rubber")]
    assert PS.shapes("LINE", 1, [(0, 0), (3, 3)], (5, 5))[0][1] == (3, 3)           # ultimo ponto clicado
    r = PS.shapes("PLINE", 1, [(0, 0), (1, 0), (1, 1)], (2, 2))
    assert kinds(r) == ["poly", "line"] and r[0][1] == [(0, 0), (1, 0), (1, 1)] and r[1][1:3] == ((1, 1), (2, 2))
    assert kinds(PS.shapes("PLINE", 1, [(0, 0)], (2, 2))) == ["line"]


def test_circle_and_rect_labels():
    r = PS.shapes("CIRCLE", 1, [(0, 0)], (3, 4))
    assert r[0] == ("circle", (0, 0), 5.0, "rubber") and r[2][2] == "R = 5"
    assert PS.shapes("CIRCLE", 0, [(0, 0)], (3, 4)) == []
    r = PS.shapes("RECTANG", 1, [(0, 0)], (3.5, -2))
    assert r[0][0] == "rect" and r[1][2] == "3.5 x 2"
    assert kinds(PS.shapes("ZOOM", 1, [(0, 0)], (3, 4))) == ["rect"]


def test_dist_ruler_readout():
    r = PS.shapes("DIST", 1, [(0, 0)], (3, 4))
    assert r[0] == ("line", (0, 0), (3, 4), "rubber")
    txt = r[1][2]
    assert "d = 5" in txt and "53.13" in txt and "\u0394x 3" in txt and "\u0394y 4" in txt
    assert PS.shapes("DIST", 0, [], (3, 4)) == []
    assert "270" in PS.shapes("DIST", 1, [(0, 0)], (0, -1))[1][2]


def test_arc_stages():
    assert PS.shapes("ARC", 0, [], (1, 1)) == []
    assert PS.shapes("ARC", 1, [(0, 0)], (1, 1)) == [("line", (0, 0), (1, 1), "rubber")]
    r = PS.shapes("ARC", 2, [(0, 0), (5, 5)], (10, 0))
    assert r[0][3] == "aux" and r[1][0] == "poly" and len(r[1][1]) > 10
    r = PS.shapes("ARC", 2, [(0, 0), (5, 0)], (10, 0))                  # colineares: nao quebra
    assert r[-1][0] in ("poly", "line")


def test_move_rotate_mirror_need_base():
    assert PS.shapes("MOVE", 1, [], (1, 1), base=(0, 0)) == []
    assert PS.shapes("MOVE", 2, [], (1, 1), base=None) == []
    r = PS.shapes("COPY", 2, [], (3, 4), base=(0, 0))
    assert r[0][1:3] == ((0, 0), (3, 4)) and "3, 4" in r[1][2]
    assert "90" in PS.shapes("ROTATE", 2, [], (0, 5), base=(0, 0))[1][2]
    assert kinds(PS.shapes("MIRROR", 1, [], (1, 1), base=(0, 0))) == ["line"]
    assert PS.shapes("MIRROR", 0, [], (1, 1), base=(0, 0)) == []


def test_bounds():
    r = PS.shapes("CIRCLE", 1, [(10, 10)], (13, 14))
    assert PS.bounds(r) == pytest.approx((5.0, 5.0, 15.0, 15.0)) or PS.bounds(r)[0] <= 5.0
    assert PS.bounds([]) is None
    assert PS.bounds([("line", (0, 0), (2, 3), "x")]) == (0, 0, 2, 3)


def test_all_handled_commands_have_a_branch():
    for c in PS.HANDLED:
        assert PS.shapes(c, 2, [(0, 0), (1, 1)], (2, 2), base=(0, 0)) is not None
