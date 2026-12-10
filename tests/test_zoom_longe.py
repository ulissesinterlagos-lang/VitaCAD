"""Desenhos longe da origem (UTM ~ 510000, 7930078) precisam de sceneRect que os contenha."""
import ast
import os

import pytest

from core import doc_ops

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _contains(r, x, y, w, h):
    return r[0] <= x and r[1] <= y and r[0] + r[2] >= x + w and r[1] + r[3] >= y + h


def test_scene_rect_covers_utm_drawing():
    x, y, w, h = 509900.0, 7929880.0, 220.0, 300.0
    initial = (-1e6, -1e6, 2e6, 2e6)
    assert not _contains(initial, x, y, w, h)
    r = doc_ops.scene_rect_covering(x, y, w, h)
    assert _contains(r, x, y, w, h) and r[2] == r[3] >= 2e6


def test_scene_rect_grows_for_huge_extents():
    r = doc_ops.scene_rect_covering(0, 0, 5e6, 1e6)
    assert _contains(r, 0, 0, 5e6, 1e6)


def test_scene_rect_degenerate():
    r = doc_ops.scene_rect_covering(10, 10, 0, 0)
    assert r[2] == r[3] and _contains(r, 10, 10, 0, 0)


def test_viewport_zoom_window_uses_helper():
    p = os.path.join(HERE, "cad_viewport.py")
    src = open(p, encoding="utf-8").read()
    ast.parse(src)
    i = src.index("def zoom_window")
    j = src.index("def reset_view")
    body = src[i:j]
    assert "scene_rect_covering" in body and body.index("scene_rect_covering") < body.index("fitInView")
