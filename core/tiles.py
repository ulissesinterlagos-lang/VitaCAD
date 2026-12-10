"""VitaCAD FASE 3 - mosaico XYZ/TMS: matematica de tiles, cache local e
posicionamento no plano UTM. Download de rede e OPCIONAL e desligado.
"""
from __future__ import annotations

import math
import os

MAX_TILE_FETCH = 64


def lonlat_to_tile(lon, lat, z):
    z = int(z)
    n = 2 ** z
    lat = max(-85.05112878, min(85.05112878, float(lat)))
    xt = (float(lon) + 180.0) / 360.0 * n
    lr = math.radians(lat)
    yt = (1.0 - math.log(math.tan(lr) + 1.0 / math.cos(lr)) / math.pi) / 2.0 * n
    return xt, yt


def tile_bounds(x, y, z):
    n = 2 ** int(z)
    lon_w = x / n * 360.0 - 180.0
    lon_e = (x + 1) / n * 360.0 - 180.0
    lat_n = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n))))
    lat_s = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (y + 1) / n))))
    return lon_w, lat_n, lon_e, lat_s


def tiles_for_bbox(lon_w, lat_s, lon_e, lat_n, z):
    x0, y0 = lonlat_to_tile(lon_w, lat_n, z)
    x1, y1 = lonlat_to_tile(lon_e, lat_s, z)
    xa, xb = sorted((int(math.floor(x0)), int(math.floor(x1))))
    ya, yb = sorted((int(math.floor(y0)), int(math.floor(y1))))
    n = 2 ** int(z)
    out = []
    for x in range(max(0, xa), min(n - 1, xb) + 1):
        for y in range(max(0, ya), min(n - 1, yb) + 1):
            out.append((x, y, int(z)))
            if len(out) > MAX_TILE_FETCH * 8:
                return out
    return out


class TileCache:
    def __init__(self, root="tile_cache"):
        self.root = root

    def path(self, x, y, z, ext="png"):
        return os.path.join(self.root, str(z), str(x), str(y) + "." + ext)

    def has(self, x, y, z, ext="png"):
        return os.path.isfile(self.path(x, y, z, ext))

    def get(self, x, y, z, ext="png"):
        p = self.path(x, y, z, ext)
        if not os.path.isfile(p):
            return None
        with open(p, "rb") as fh:
            return fh.read()

    def put(self, x, y, z, data, ext="png"):
        p = self.path(x, y, z, ext)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as fh:
            fh.write(data)
        return p

    def count(self):
        n = 0
        for _r, _d, files in os.walk(self.root):
            n += len(files)
        return n


def tile_affine(x, y, z, zone, south=True, datum="SIRGAS2000", size=256):
    """Afim pixel->UTM ajustada por 3 cantos (NW, NE, SW).

    Aproximacao: valida para tiles de zoom alto (>=14). Distorcao de Mercator
    cresce em zoom baixo; o relatorio informa o residuo no 4o canto.
    """
    from model import geodesy
    lw, ln_, le, ls = tile_bounds(x, y, z)
    def utm(lon, lat):
        e, n, _zz = geodesy.latlon_to_utm(lat, lon, zone, south, datum)
        return e, n
    NW = utm(lw, ln_)
    NE = utm(le, ln_)
    SW = utm(lw, ls)
    SE = utm(le, ls)
    ax = (NE[0] - NW[0]) / size
    ay = (NE[1] - NW[1]) / size
    bx = (SW[0] - NW[0]) / size
    by = (SW[1] - NW[1]) / size
    pred = (NW[0] + ax * size + bx * size, NW[1] + ay * size + by * size)
    resid = math.hypot(pred[0] - SE[0], pred[1] - SE[1])
    return {"m11": ax, "m12": ay, "m21": bx, "m22": by,
            "dx": NW[0], "dy": NW[1], "residuo_m": resid,
            "bounds": (lw, ln_, le, ls)}


def mosaic_plan(lon_w, lat_s, lon_e, lat_n, z, zone, south=True,
                datum="SIRGAS2000", cache=None):
    tiles = tiles_for_bbox(lon_w, lat_s, lon_e, lat_n, z)
    plan = []
    worst = 0.0
    for (x, y, zz) in tiles:
        af = tile_affine(x, y, zz, zone, south, datum)
        worst = max(worst, af["residuo_m"])
        plan.append({"x": x, "y": y, "z": zz, "affine": af,
                     "cached": bool(cache and cache.has(x, y, zz))})
    return {"tiles": plan, "zoom": int(z), "residuo_max_m": worst,
            "n": len(plan)}


def fetch_tile(url_template, x, y, z, timeout=8.0, allow_network=False):
    """Download OPCIONAL. Exige allow_network=True explicito do usuario."""
    if not allow_network:
        raise RuntimeError("rede desabilitada: habilite explicitamente e "
                           "verifique a licenca/termos do provedor de tiles")
    import urllib.request
    url = (url_template.replace("{z}", str(z)).replace("{x}", str(x))
           .replace("{y}", str(y)))
    req = urllib.request.Request(url, headers={"User-Agent": "VitaCAD/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()
