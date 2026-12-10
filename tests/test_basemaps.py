"""Basemaps: URLs, config, seguranca de rede, datums e raster UTM (logica pura)."""
import io
import json
import os

import pytest

from core import basemaps as B
from core import tiles as T
from model import geodesy


def test_quadkey_known_value():
    assert B.quadkey(3, 5, 3) == "213"


def test_build_url_variants():
    s = B.BUILTIN_SOURCES
    assert B.build_url(s["osm"], 5, 6, 7) == "https://tile.openstreetmap.org/7/5/6.png"
    assert B.build_url(s["esri_imagery"], 5, 6, 7).endswith("/tile/7/6/5")
    assert B.build_url({"url": "http://h/{z}/{x}/{y}.png", "scheme": "tms"}, 1, 0, 2).endswith("/2/1/3.png")
    assert "a213.jpeg" in B.build_url(s["bing_aerial"], 3, 5, 3)
    assert B.build_url({"url": "http://h/{z}/{x}/{y}.png?k={key}"}, 1, 2, 3, "ABC").endswith("k=ABC")


def test_config_defaults_and_roundtrip(tmp_path):
    c = B.BasemapConfig(str(tmp_path / "b.json"))
    assert c.allow_network is False and c.active == "osm"
    c.add_source("meu_wms", "https://x/{z}/{x}/{y}.png", name="Meu", attribution="eu")
    c.zone, c.datum, c.offset = 22, "SAD69", [1.5, -2.0]
    c.save()
    c2 = B.BasemapConfig(str(tmp_path / "b.json"))
    assert "meu_wms" in c2.sources() and c2.zone == 22 and c2.datum == "SAD69" and c2.offset == [1.5, -2.0]
    assert c2.allow_network is False


@pytest.mark.parametrize("sid,url", [("osm", "https://a/{z}/{x}/{y}"), ("", "https://a/{z}/{x}/{y}"),
                                     ("ok", "ftp://a/{z}/{x}/{y}"), ("ok", "https://a/semplaceholder")])
def test_add_source_rejects_bad(tmp_path, sid, url):
    c = B.BasemapConfig(str(tmp_path / "b.json"))
    with pytest.raises(ValueError):
        c.add_source(sid, url)


def test_network_blocked_by_default_and_restricted_ack(tmp_path):
    c = B.BasemapConfig(str(tmp_path / "b.json"))
    ok, why = c.can_download("osm")
    assert not ok and "rede" in why
    with pytest.raises(PermissionError):
        B.DownloadJob(c, "osm", [(1, 1, 1)])
    c.allow_network = True
    assert c.can_download("osm")[0]
    assert not c.can_download("google_sat")[0]
    c.acknowledge("google_sat")
    assert c.can_download("google_sat")[0]


def _png(color=(10, 200, 30)):
    from PIL import Image
    b = io.BytesIO()
    Image.new("RGB", (256, 256), color).save(b, "PNG")
    return b.getvalue()


def test_download_job_stub_and_cache(tmp_path):
    c = B.BasemapConfig(str(tmp_path / "b.json"))
    c.cache_root = str(tmp_path / "cache")
    c.allow_network = True
    calls = []

    def fetch(url):
        calls.append(url)
        return b"<html>erro</html>" if url.endswith("/9/9/9.png") else _png()

    job = B.DownloadJob(c, "osm", [(1, 2, 3), (9, 9, 9)], fetcher=fetch, delay_s=0).start()
    job.join(5)
    st = job.status()
    assert st["finished"] and st["total"] == 2 and st["done"] == 2 and st["failed"] == 1
    assert c.cache_for("osm").has(1, 2, 3, "png") and not c.cache_for("osm").has(9, 9, 9, "png")
    job2 = B.DownloadJob(c, "osm", [(1, 2, 3)], fetcher=fetch, delay_s=0)
    assert job2.total == 0


def test_download_job_limit(tmp_path):
    c = B.BasemapConfig(str(tmp_path / "b.json"))
    c.allow_network = True
    with pytest.raises(ValueError):
        B.DownloadJob(c, "osm", [(i, 0, 12) for i in range(B.MAX_TILES_PER_JOB + 1)])


def test_download_cancel(tmp_path):
    c = B.BasemapConfig(str(tmp_path / "b.json"))
    c.cache_root = str(tmp_path / "cache")
    c.allow_network = True
    job = B.DownloadJob(c, "osm", [(i, 0, 12) for i in range(50)], fetcher=lambda u: _png(), delay_s=0.02)
    job.start()
    job.cancel()
    job.join(5)
    assert job.finished and job.done < 50


def test_epsg_codes():
    assert B.epsg_for("SIRGAS2000", 22) == 31982 and B.epsg_for("SIRGAS2000", 18) == 31978
    assert B.epsg_for("SIRGAS2000", 25) == 31985 and B.epsg_for("SAD69", 22) == 29192
    assert B.epsg_for("SIRGAS2000") == 4674 and B.epsg_for("WGS84") == 4326
    assert B.epsg_for("SIRGAS2000", 22, south=False) is None


def test_datum_shift_roundtrip_and_magnitude():
    lat, lon = -23.55, -46.63
    la, lo, _ = B.datum_to_wgs84(lat, lon, "SIRGAS2000")
    assert (la, lo) == (lat, lon)
    la, lo, _ = B.datum_to_wgs84(lat, lon, "SAD69")
    d = geodesy.latlon_to_utm(la, lo, 23, True, "WGS84")
    d0 = geodesy.latlon_to_utm(lat, lon, 23, True, "WGS84")
    dist = ((d[0] - d0[0]) ** 2 + (d[1] - d0[1]) ** 2) ** 0.5
    assert 5 < dist < 100
    b = B.wgs84_to_datum(la, lo, "SAD69")
    assert abs(b[0] - lat) < 1e-8 and abs(b[1] - lon) < 1e-8
    with pytest.raises(ValueError):
        B.datum_to_wgs84(0, 0, "XYZ")


def test_geoid_requires_user_value():
    assert B.ortho_to_ellipsoidal(100.0, -3.2) == pytest.approx(96.8)
    assert B.ellipsoidal_to_ortho(96.8, -3.2) == pytest.approx(100.0)
    with pytest.raises(ValueError):
        B.ortho_to_ellipsoidal(100.0, None)


def test_zoom_for_pixel():
    z = B.zoom_for_pixel(1.0, -23.5)
    assert 17 <= z <= 18
    assert B.zoom_for_pixel(0.001, -23.5, 0, 19) == 19


def _tile_color(x, y):
    return ((x * 37) % 256, (y * 53) % 256, 128)


def test_build_utm_raster_picks_right_tile(tmp_path):
    pytest.importorskip("PIL")
    import numpy as np
    from PIL import Image
    e0, n0 = 333000.0, 7394000.0
    bbox = (e0, n0, e0 + 300.0, n0 + 300.0)
    z = 16
    plan = B.plan_raster(bbox, 23, True, "SIRGAS2000", 1.0, z)
    assert plan["tiles"] and plan["ncols"] == 300

    def getter(x, y, zz):
        return _png(_tile_color(x, y)) if zz == z else None

    out = str(tmp_path / "bg.png")
    r = B.build_utm_raster(bbox, 23, True, "SIRGAS2000", 1.0, z, getter, out, source_info={"id": "teste"})
    assert r["tiles_found"] >= 1 and os.path.isfile(out) and os.path.isfile(out[:-4] + ".pgw")
    im = np.asarray(Image.open(out))
    cx, cy = 150, 150
    lat, lon = geodesy.utm_to_latlon(e0 + cx + 0.5, n0 + 300 - cy - 0.5, 23, True, "SIRGAS2000")
    xt, yt = T.lonlat_to_tile(lon, lat, z)
    assert tuple(im[cy, cx][:3]) == _tile_color(int(xt), int(yt)) and im[cy, cx][3] == 255
    w = open(out[:-4] + ".pgw").read().split()
    assert float(w[0]) == 1.0 and float(w[3]) == -1.0
    assert float(w[4]) == pytest.approx(e0 + 0.5) and float(w[5]) == pytest.approx(n0 + 300 - 0.5)
    side = json.load(open(out + B.ATTR_FILE_SUFFIX, encoding="utf-8"))
    assert side["id"] == "teste" and side["zone"] == 23


def test_raster_missing_tiles_transparent_and_limits(tmp_path):
    pytest.importorskip("PIL")
    import numpy as np
    from PIL import Image
    bbox = (333000.0, 7394000.0, 333050.0, 7394050.0)
    out = str(tmp_path / "x.png")
    r = B.build_utm_raster(bbox, 23, True, "SIRGAS2000", 1.0, 16, lambda x, y, z: None, out)
    assert r["tiles_found"] == 0 and np.asarray(Image.open(out))[..., 3].max() == 0
    with pytest.raises(ValueError):
        B.plan_raster((0, 0, 100000, 100000), 23, True, "SIRGAS2000", 1.0)
    with pytest.raises(ValueError):
        B.plan_raster((0, 0, -1, 5), 23)
