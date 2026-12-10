"""Mapa vivo (Map ON/OFF) - logica pura: zoom, tiles visiveis, celulas afins, buscador em thread, permissoes."""
import io
import math
import time

import pytest

from core import basemaps as B
from core import live_basemap as L
from core import tiles as T
from model import geodesy

E0, N0 = 510000.0, 7930000.0


@pytest.fixture
def cfg(tmp_path):
    c = B.BasemapConfig(str(tmp_path / "b.json"))
    c.cache_root = str(tmp_path / "cache")
    return c


def test_choose_zoom_monotonic_and_clamped():
    zs = [L.choose_zoom(s, -23.5, 0, 19) for s in (1e-6, 1e-4, 1e-2, 1.0, 10.0, 1e3)]
    assert zs == sorted(zs) and zs[0] >= L.MIN_LIVE_ZOOM and zs[-1] == 19
    assert L.choose_zoom(1.0, -23.5, 0, 17) == 17
    assert L.choose_zoom(1.0, -23.5, 0, 19, bias=-2) == L.choose_zoom(1.0, -23.5, 0, 19) - 2


def test_choose_zoom_pixel_scale_matches_tile_resolution():
    z = L.choose_zoom(1.0, -23.5, 0, 22)               # 1 px = 1 m
    res = 156543.03392 * math.cos(math.radians(23.5)) / 2 ** z
    assert res <= 1.0 and res * 2 > 1.0


def test_plan_view_covers_center_and_respects_cap():
    bbox = (E0 - 300, N0 - 200, E0 + 300, N0 + 200)
    plan = L.plan_view(bbox, 2.0, 23, True, "SIRGAS2000")
    assert plan and 0 < len(plan["tiles"]) <= L.MAX_VISIBLE_TILES
    lat, lon = geodesy.utm_to_latlon(E0, N0, 23, True, "SIRGAS2000")
    cx, cy = T.lonlat_to_tile(lon, lat, plan["z"])
    assert plan["tiles"][0] == (int(cx), int(cy), plan["z"])
    big = L.plan_view((E0 - 3e5, N0 - 3e5, E0 + 3e5, N0 + 3e5), 2.0, 23, True, "SIRGAS2000", cap=20)
    assert len(big["tiles"]) <= 20 and big["capped"] and big["z"] < plan["z"]


def test_plan_view_rejects_far_from_zone_and_invalid():
    assert L.plan_view((10, 10, 5, 5), 1.0, 23, True, "SIRGAS2000") is None
    assert L.plan_view((E0, N0, E0 + 10, N0 + 10), 0.0, 23, True, "SIRGAS2000") is None
    far = L.plan_view((E0, N0, E0 + 100, N0 + 100), 1.0, 1, True, "SIRGAS2000")      # fuso 1 com dados do fuso 23
    assert far is None or far["z"] >= L.MIN_LIVE_ZOOM


def test_ancestor_geometry():
    assert L.ancestor(5, 6, 4, 0) is None and L.ancestor(0, 0, 1, 2) is None
    (xa, ya, za), (sx, sy, sw, sh) = L.ancestor(5, 6, 4, 1)
    assert (xa, ya, za) == (2, 3, 3) and (sx, sy, sw, sh) == (128.0, 0.0, 128.0, 128.0)
    (xa, ya, za), (sx, sy, sw, sh) = L.ancestor(7, 7, 4, 2)
    assert (xa, ya, za) == (1, 1, 2) and (sx, sy) == (192.0, 192.0) and sw == 64.0


@pytest.mark.parametrize("z,tol", [(18, 0.01), (16, 0.03), (14, 0.2), (12, 1.0), (8, 25.0)])
def test_tile_cells_affine_accuracy(z, tol):
    lat, lon = geodesy.utm_to_latlon(E0, N0, 23, True, "SIRGAS2000")
    xt, yt = T.lonlat_to_tile(lon, lat, z)
    x, y = int(xt), int(yt)
    cells = L.tile_cells(x, y, z, 23, True, "SIRGAS2000")
    assert len(cells) == L._n_cells(z) ** 2
    nt = 2 ** z
    worst = 0.0
    for (sx, sy, sw, sh), aff in cells:
        for fu, fv in ((0, 0), (1, 0), (0, 1), (1, 1), (0.5, 0.5), (0.3, 0.8)):
            u, v = fu * sw, fv * sh
            e = aff[0] * u + aff[2] * v + aff[4]
            n = aff[1] * u + aff[3] * v + aff[5]
            px, py = sx + u, sy + v
            lo = (x + px / 256.0) / nt * 360 - 180
            la = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (y + py / 256.0) / nt))))
            ee, nn, _ = geodesy.latlon_to_utm(la, lo, 23, True, "SIRGAS2000")
            worst = max(worst, math.hypot(e - ee, n - nn))
    assert worst < tol


def test_tile_cells_offset_and_datum_shift():
    base = L.tile_cells(100, 200, 18, 23, True, "SIRGAS2000")[0][1]
    off = L.tile_cells(100, 200, 18, 23, True, "SIRGAS2000", (3.0, -2.0))[0][1]
    assert off[4] - base[4] == pytest.approx(3.0) and off[5] - base[5] == pytest.approx(-2.0)
    sad = L.tile_cells(100, 200, 18, 23, True, "SAD69")[0][1]
    assert math.hypot(sad[4] - base[4], sad[5] - base[5]) > 1.0


def _png():
    pytest.importorskip("PIL.Image")
    from PIL import Image
    b = io.BytesIO()
    Image.new("RGB", (256, 256), (1, 2, 3)).save(b, "PNG")
    return b.getvalue()


def test_map_requirements_and_enable(cfg):
    assert L.map_requirements(cfg) == ["rede"]
    ok, _ = L.enable_for_map(cfg, False)
    assert not ok and cfg.allow_network is False
    ok, _ = L.enable_for_map(cfg, True)
    assert ok and cfg.allow_network is True and L.map_requirements(cfg) == []
    cfg.set_active("google_sat")
    assert L.map_requirements(cfg) == ["licenca"]
    ok, _ = L.enable_for_map(cfg, True)
    assert ok and "google_sat" in cfg.acknowledged
    cfg.custom["k"] = {"name": "k", "url": "https://a/{z}/{x}/{y}?k={key}", "restricted": False, "needs_key": True, "ext": "png"}
    cfg.active = "k"
    assert "chave" in L.map_requirements(cfg) and L.enable_for_map(cfg, True)[0] is False
    cfg.active = "nada"
    assert L.map_requirements(cfg) == ["fonte"]


def test_fetcher_blocked_without_permission(cfg):
    f = L.TileFetcher(cfg, "osm", fetch=lambda u: _png())
    n, why = f.request([(1, 1, 3)])
    assert n == 0 and "rede" in why and f.pending() == 0


def test_fetcher_downloads_caches_and_reports(cfg):
    cfg.allow_network = True
    calls = []
    f = L.TileFetcher(cfg, "osm", fetch=lambda u: calls.append(u) or _png(), delay_s=0)
    n, _ = f.request([(1, 1, 3), (2, 1, 3), (3, 1, 3)])
    assert n == 3
    for _i in range(100):
        if f.fetched == 3:
            break
        time.sleep(0.02)
    assert f.fetched == 3 and sorted(f.pop_done()) == [(1, 1, 3), (2, 1, 3), (3, 1, 3)]
    assert f.has(1, 1, 3) and calls[0].startswith("https://tile.openstreetmap.org/3/")
    assert f.get(2, 1, 3)[:4] == b"\x89PNG"
    n, _ = f.request([(1, 1, 3), (4, 1, 3)])
    assert n == 1
    f.stop()


def test_fetcher_rejects_non_image_and_backs_off(cfg):
    cfg.allow_network = True
    now = [1000.0]
    f = L.TileFetcher(cfg, "osm", fetch=lambda u: b"<html>", delay_s=0, retry_s=60, clock=lambda: now[0])
    f.request([(5, 5, 4)])
    for _i in range(100):
        if f.errors:
            break
        time.sleep(0.02)
    f.join(3)
    assert f.errors and not f.has(5, 5, 4) and f.fetched == 0
    assert f.request([(5, 5, 4)])[0] == 0            # em backoff
    now[0] += 61
    assert f.request([(5, 5, 4)])[0] == 1
    f.stop()


def test_fetcher_replaces_queue_and_stop(cfg):
    cfg.allow_network = True
    gate = []

    def slow(u):
        time.sleep(0.05)
        gate.append(u)
        return _png()
    f = L.TileFetcher(cfg, "osm", fetch=slow, delay_s=0)
    f.request([(i, 0, 8) for i in range(30)])
    time.sleep(0.12)
    f.request([(i, 1, 8) for i in range(2)])
    f.stop()
    f.join(3)
    assert len(gate) < 30


def test_fetcher_restricted_needs_license(cfg):
    cfg.allow_network = True
    f = L.TileFetcher(cfg, "google_sat", fetch=lambda u: _png(), delay_s=0)
    assert f.request([(1, 1, 3)])[0] == 0
    cfg.acknowledge("google_sat")
    assert f.request([(1, 1, 3)])[0] == 1
    f.stop()
