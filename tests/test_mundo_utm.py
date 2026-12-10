"""Model space: planeta inteiro em UTM/Mercator (polo a polo, Alasca <-> Russia)."""
import ast
import os
import re

from core import doc_ops
from model import geodesy

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MERC = 20037508.342789244


def _src(rel):
    return open(os.path.join(HERE, rel.replace("/", os.sep)), encoding="utf-8").read()


def _contains(r, x0, y0, x1, y1):
    return r[0] <= x0 and r[1] <= y0 and r[0] + r[2] >= x1 and r[1] + r[3] >= y1


def test_world_constants_cover_mercator_square_with_margin():
    assert doc_ops.WORLD_HALF >= 2 * MERC
    r = doc_ops.scene_rect_around(0.0, 0.0)
    assert _contains(r, -MERC, -MERC, MERC, MERC)


def test_utm_extremes_of_every_zone_fit():
    for zone in (1, 30, 60):
        for lat in (84.0, 0.0, -80.0):
            lon = geodesy.central_meridian(zone) + 3.0
            e, n, _ = geodesy.latlon_to_utm(lat, lon, zone, lat < 0, "WGS84")
            assert abs(e) < doc_ops.WORLD_HALF and abs(n) < doc_ops.WORLD_HALF
    unrolled = [(z - 31) * 6 / 360.0 * 2 * MERC for z in (1, 60)]
    assert all(abs(x) < doc_ops.WORLD_HALF for x in unrolled)


def test_antimeridian_alaska_to_russia_span():
    r = doc_ops.scene_rect_covering(-MERC, -MERC, 2 * MERC, 2 * MERC)
    assert _contains(r, -MERC, -MERC, MERC, MERC) and r[2] == r[3]
    r2 = doc_ops.scene_rect_covering(509900.0, 7929880.0, 220.0, 300.0)
    assert _contains(r2, 509900.0, 7929880.0, 510120.0, 7930180.0)


def test_min_scale_allows_whole_planet_in_1000px():
    m = re.search(r"MIN_SCALE\s*=\s*([0-9.eE+-]+)", _src("cad_viewport.py"))
    assert float(m.group(1)) <= 1000.0 / (2 * MERC)


def test_initial_scene_covers_planet():
    s = _src("ui/main_window.py")
    m = re.search(r"QGraphicsScene\(\s*(-?[0-9.e+]+)\s*,\s*(-?[0-9.e+]+)\s*,\s*([0-9.e+]+)\s*,\s*([0-9.e+]+)\s*\)", s)
    x, y, w, h = (float(v) for v in m.groups())
    assert _contains((x, y, w, h), -MERC, -MERC, MERC, MERC)


def test_property_spin_accepts_utm_coordinates():
    tree = ast.parse(_src("ui/panels.py"))
    fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "_spin")
    lo = ast.literal_eval(fn.args.defaults[0])
    hi = ast.literal_eval(fn.args.defaults[1])
    assert lo <= -2.1e7 and hi >= 2.1e7


def test_zoom_window_recenters_scene():
    s = _src("cad_viewport.py")
    body = s[s.index("def zoom_window"):s.index("def reset_view")]
    assert body.index("scene_rect_covering") < body.index("fitInView")
