# -*- coding: utf-8 -*-
"""VitaCAD - imagens de fundo (satelite/mapas): fontes configuraveis, cache, download opt-in assincrono,
datums/CRS do Brasil e reprojecao de tiles para um raster UTM norte-acima (PNG + world file).

Principios de seguranca:
- REDE DESLIGADA por padrao; so baixa com allow_network=True explicito.
- Fontes com termos restritivos (Google/Bing diretos) exigem confirmacao de licenca por fonte.
- Nada e inventado: ondulacao geoidal (N) e deslocamentos manuais sao informados pelo usuario.
- Logica pura (sem PySide6); Pillow/numpy so para montar o raster.
"""
from __future__ import annotations

import json
import math
import os
import threading
import time
from typing import Callable, Optional

from core import tiles as T
from model import geodesy

USER_AGENT = "VitaCAD/1.0 (basemap; contato do usuario no cadastro da fonte)"
MAX_TILES_PER_JOB = 256
MAX_RASTER_PIXELS = 16_000_000
ATTR_FILE_SUFFIX = ".fonte.json"

BUILTIN_SOURCES = {
    "osm": {"name": "OpenStreetMap (mapa)", "url": "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
            "scheme": "xyz", "ext": "png", "min_zoom": 0, "max_zoom": 19, "restricted": False, "needs_key": False,
            "attribution": "\u00a9 contribuidores do OpenStreetMap",
            "terms_url": "https://operations.osmfoundation.org/policies/tiles/",
            "note": "Politica de tiles do OSM: sem download em massa; use cache e poucas conexoes."},
    "esri_imagery": {"name": "Esri World Imagery (satelite)",
                     "url": "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
                     "scheme": "xyz", "ext": "jpg", "min_zoom": 0, "max_zoom": 19, "restricted": False,
                     "needs_key": False, "attribution": "Imagens: Esri, Maxar, Earthstar Geographics e comunidade GIS",
                     "terms_url": "https://www.esri.com/en-us/legal/terms/full-master-agreement",
                     "note": "Confira os termos de uso da Esri para o seu caso (uso comercial/impressao)."},
    "google_sat": {"name": "Google Satelite (restrito)", "url": "https://mt1.google.com/vt/lyrs=s&x={x}&y={y}&z={z}",
                   "scheme": "xyz", "ext": "jpg", "min_zoom": 0, "max_zoom": 20, "restricted": True,
                   "needs_key": False, "attribution": "Imagens \u00a9 Google",
                   "terms_url": "https://cloud.google.com/maps-platform/terms",
                   "note": "Acesso direto a tiles pode violar os termos do Google; use a API oficial com chave."},
    "bing_aerial": {"name": "Bing Aereo (restrito)",
                    "url": "https://ecn.t{s}.tiles.virtualearth.net/tiles/a{q}.jpeg?g=1",
                    "scheme": "quadkey", "ext": "jpg", "min_zoom": 1, "max_zoom": 19, "restricted": True,
                    "needs_key": False, "subdomains": "0123", "attribution": "Imagens \u00a9 Microsoft/Bing",
                    "terms_url": "https://www.microsoft.com/maps/product/terms.html",
                    "note": "Exige contrato/chave Bing Maps; confirme licenca antes de habilitar."},
}

# ---------------------------------------------------------------- CRS / datums do Brasil
_ZONES_S = list(range(18, 26))
CRS_BRASIL = {
    "SIRGAS2000": {"geographic": 4674, "utm_s": {z: 31960 + z for z in _ZONES_S},
                   "note": "Oficial no Brasil; para tiles WGS84 a diferenca e desprezivel (ordem de decimetros)."},
    "SAD69": {"geographic": 4618, "utm_s": {z: 29170 + z for z in _ZONES_S},
              "note": "Sistema legado; ha realizacoes (SAD69/96) com parametros distintos - confirme a sua."},
    "CORREGO_ALEGRE": {"geographic": 4225, "utm_s": {}, "note": "Sistema legado (1970-72); EPSG UTM nao catalogado aqui."},
    "WGS84": {"geographic": 4326, "utm_s": {}, "note": "Base dos tiles; Web Mercator = EPSG:3857."},
}
VERTICAL_DATUMS = {
    "IMBITUBA": "Datum vertical do SGB (maregrafo de Imbituba-SC); referencia ortometrica oficial no Brasil, exceto Amapa.",
    "SANTANA": "Datum vertical do SGB (maregrafo de Santana-AP) para a rede do Amapa.",
    "ELIPSOIDAL": "Altura geometrica (h) sobre o elipsoide; h = H + N (N = ondulacao geoidal).",
}


def epsg_for(datum: str, zone: Optional[int] = None, south: bool = True) -> Optional[int]:
    info = CRS_BRASIL.get(str(datum).upper())
    if not info:
        return None
    if zone is None:
        return info["geographic"]
    if not south:
        return None
    return info["utm_s"].get(int(zone))


def datum_to_wgs84(lat, lon, datum="SIRGAS2000", h=0.0):
    """Translacao geocentrica (3 parametros de geodesy.DATUMS). SIRGAS2000 ~ WGS84 (sem deslocamento)."""
    if str(datum).upper() not in geodesy.DATUMS:
        raise ValueError("datum desconhecido: %s" % datum)
    a, f, sh = geodesy.DATUMS[str(datum).upper()]
    if not any(sh):
        return lat, lon, h
    X, Y, Z = geodesy._ecef(lat, lon, h, a, f)
    wa, wf, _ = geodesy.DATUMS["WGS84"]
    return geodesy._from_ecef(X + sh[0], Y + sh[1], Z + sh[2], wa, wf)


def wgs84_to_datum(lat, lon, datum="SIRGAS2000", h=0.0):
    a, f, sh = geodesy.DATUMS[str(datum).upper()]
    if not any(sh):
        return lat, lon, h
    wa, wf, _ = geodesy.DATUMS["WGS84"]
    X, Y, Z = geodesy._ecef(lat, lon, h, wa, wf)
    return geodesy._from_ecef(X - sh[0], Y - sh[1], Z - sh[2], a, f)


def ortho_to_ellipsoidal(H, N):
    """h = H + N. N (ondulacao geoidal, ex.: do MAPGEO) DEVE ser informada pelo usuario."""
    if N is None:
        raise ValueError("ondulacao geoidal N nao informada (nao sera presumida)")
    return float(H) + float(N)


def ellipsoidal_to_ortho(h, N):
    if N is None:
        raise ValueError("ondulacao geoidal N nao informada (nao sera presumida)")
    return float(h) - float(N)


# ---------------------------------------------------------------- tiles / URLs
def quadkey(x, y, z):
    q = []
    for i in range(int(z), 0, -1):
        d, mask = 0, 1 << (i - 1)
        if x & mask:
            d += 1
        if y & mask:
            d += 2
        q.append(str(d))
    return "".join(q)


def build_url(src: dict, x, y, z, key: str = "") -> str:
    url = src["url"]
    yy = (2 ** int(z) - 1 - int(y)) if src.get("scheme") == "tms" else int(y)
    subs = src.get("subdomains") or ""
    s = subs[(int(x) + int(y)) % len(subs)] if subs else ""
    for k, v in (("{z}", z), ("{x}", x), ("{y}", yy), ("{q}", quadkey(x, y, z) if "{q}" in url else ""),
                 ("{s}", s), ("{key}", key)):
        url = url.replace(k, str(v))
    return url


def zoom_for_pixel(pixel_m: float, lat: float, min_zoom=0, max_zoom=19) -> int:
    """Menor zoom cuja resolucao (m/pixel de tile) e <= pixel_m."""
    c = max(0.05, math.cos(math.radians(lat)))
    for z in range(int(min_zoom), int(max_zoom) + 1):
        if 156543.03392 * c / (2 ** z) <= pixel_m:
            return z
    return int(max_zoom)


def _is_image(data: bytes) -> bool:
    return data[:8] == b"\x89PNG\r\n\x1a\n" or data[:3] == b"\xff\xd8\xff"


# ---------------------------------------------------------------- configuracao
def default_config_path():
    return os.path.join(os.path.expanduser("~"), ".vitacad", "basemaps.json")


class BasemapConfig:
    """Fontes do usuario, fonte ativa, datum/fuso, opt-in de rede e licencas confirmadas (JSON)."""

    def __init__(self, path=None):
        self.path = path or default_config_path()
        self.custom: dict = {}
        self.active = "osm"
        self.datum = "SIRGAS2000"
        self.zone = 23
        self.south = True
        self.allow_network = False
        self.acknowledged: set = set()
        self.keys: dict = {}
        self.offset = [0.0, 0.0]
        self.cache_root = os.path.join(os.path.dirname(self.path), "tile_cache")
        self.load()

    def sources(self):
        d = {k: dict(v) for k, v in BUILTIN_SOURCES.items()}
        d.update({k: dict(v) for k, v in self.custom.items()})
        return d

    def add_source(self, sid, url, name=None, scheme="xyz", ext="png", attribution="", min_zoom=0, max_zoom=19,
                   needs_key=False):
        sid = str(sid).strip().lower()
        if not sid or not sid.replace("_", "").replace("-", "").isalnum():
            raise ValueError("id invalido (use letras, numeros, - e _)")
        if sid in BUILTIN_SOURCES:
            raise ValueError("id reservado por fonte embutida: " + sid)
        if not url.lower().startswith(("http://", "https://", "file://")):
            raise ValueError("a URL precisa comecar com http://, https:// ou file://")
        if scheme not in ("xyz", "tms", "quadkey"):
            raise ValueError("esquema deve ser xyz, tms ou quadkey")
        if "{z}" not in url and "{q}" not in url:
            raise ValueError("a URL precisa conter {z}/{x}/{y} (ou {q} para quadkey)")
        self.custom[sid] = {"name": name or sid, "url": url, "scheme": scheme, "ext": ext, "min_zoom": int(min_zoom),
                            "max_zoom": int(max_zoom), "restricted": True, "needs_key": bool(needs_key),
                            "attribution": attribution, "terms_url": "", "note": "Fonte cadastrada pelo usuario."}
        return sid

    def remove_source(self, sid):
        return self.custom.pop(sid, None) is not None

    def set_active(self, sid):
        if sid not in self.sources():
            raise ValueError("fonte desconhecida: " + sid)
        self.active = sid

    def acknowledge(self, sid):
        if sid not in self.sources():
            raise ValueError("fonte desconhecida: " + sid)
        self.acknowledged.add(sid)

    def can_download(self, sid):
        s = self.sources().get(sid)
        if s is None:
            return False, "fonte desconhecida"
        if not self.allow_network:
            return False, "rede desligada (use BASEMAP REDE ON)"
        if s.get("restricted") and sid not in self.acknowledged:
            return False, "fonte restrita: confirme a licenca com BASEMAP LICENCA %s" % sid
        if s.get("needs_key") and not self.keys.get(sid):
            return False, "fonte exige chave: BASEMAP CHAVE %s <chave>" % sid
        return True, ""

    def to_dict(self):
        return {"custom": self.custom, "active": self.active, "datum": self.datum, "zone": self.zone,
                "south": self.south, "allow_network": self.allow_network, "acknowledged": sorted(self.acknowledged),
                "keys": self.keys, "offset": self.offset, "cache_root": self.cache_root}

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(self.to_dict(), fh, ensure_ascii=False, indent=2)
        os.replace(tmp, self.path)

    def load(self):
        if not os.path.isfile(self.path):
            return
        try:
            with open(self.path, encoding="utf-8") as fh:
                d = json.load(fh)
        except (OSError, ValueError):
            return
        self.custom = d.get("custom", {}) or {}
        self.active = d.get("active", self.active)
        self.datum = d.get("datum", self.datum)
        self.zone = int(d.get("zone", self.zone))
        self.south = bool(d.get("south", self.south))
        self.allow_network = bool(d.get("allow_network", False))
        self.acknowledged = set(d.get("acknowledged", []))
        self.keys = d.get("keys", {}) or {}
        self.offset = list(d.get("offset", [0.0, 0.0]))
        self.cache_root = d.get("cache_root", self.cache_root)

    def cache_for(self, sid):
        return T.TileCache(os.path.join(self.cache_root, sid))


# ---------------------------------------------------------------- download assincrono
class DownloadJob:
    """Baixa tiles ausentes do cache em thread propria. Cancelavel; exige permissao explicita."""

    def __init__(self, cfg: BasemapConfig, sid: str, tiles, fetcher: Optional[Callable] = None,
                 delay_s: float = 0.05, on_done: Optional[Callable] = None):
        ok, why = cfg.can_download(sid)
        if not ok:
            raise PermissionError(why)
        tiles = list(tiles)
        if len(tiles) > MAX_TILES_PER_JOB:
            raise ValueError("tiles demais (%d > %d): reduza a area ou o zoom" % (len(tiles), MAX_TILES_PER_JOB))
        self.cfg, self.sid, self.src = cfg, sid, cfg.sources()[sid]
        self.cache = cfg.cache_for(sid)
        self.tiles = [t for t in tiles if not self.cache.has(t[0], t[1], t[2], self.src.get("ext", "png"))]
        self.total, self.done, self.failed = len(self.tiles), 0, []
        self._fetch = fetcher or self._http_fetch
        self._stop = threading.Event()
        self._delay = delay_s
        self._on_done = on_done
        self.finished = False
        self._thread = threading.Thread(target=self._run, name="vitacad-basemap", daemon=True)

    def start(self):
        self._thread.start()
        return self

    def cancel(self):
        self._stop.set()

    def join(self, timeout=None):
        self._thread.join(timeout)

    def _http_fetch(self, url):
        import urllib.request
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=10.0) as r:
            return r.read()

    def _run(self):
        ext = self.src.get("ext", "png")
        key = self.cfg.keys.get(self.sid, "")
        try:
            for (x, y, z) in self.tiles:
                if self._stop.is_set():
                    break
                try:
                    data = self._fetch(build_url(self.src, x, y, z, key))
                    if not _is_image(data):
                        raise ValueError("resposta nao e imagem")
                    self.cache.put(x, y, z, data, ext)
                except Exception as exc:            # noqa: BLE001
                    self.failed.append((x, y, z, str(exc)))
                self.done += 1
                time.sleep(self._delay)
        finally:
            self.finished = True
            if self._on_done:
                try:
                    self._on_done(self)
                except Exception:                   # noqa: BLE001
                    pass

    def status(self):
        return {"total": self.total, "done": self.done, "failed": len(self.failed), "finished": self.finished,
                "cancelled": self._stop.is_set()}


# ---------------------------------------------------------------- raster UTM
def _merc_px(lon, lat, z):
    import numpy as np
    n = 256.0 * (2 ** z)
    lat = np.clip(lat, -85.05112878, 85.05112878)
    x = (lon + 180.0) / 360.0 * n
    r = np.radians(lat)
    y = (1.0 - np.log(np.tan(r) + 1.0 / np.cos(r)) / math.pi) / 2.0 * n
    return x, y


def plan_raster(bbox_utm, zone, south=True, datum="SIRGAS2000", pixel_m=1.0, zoom=None, offset=(0.0, 0.0),
                max_zoom=19):
    """Calcula a lista de tiles e o tamanho do raster para a caixa UTM (xmin, ymin, xmax, ymax)."""
    xmin, ymin, xmax, ymax = [float(v) for v in bbox_utm]
    if xmax <= xmin or ymax <= ymin or pixel_m <= 0:
        raise ValueError("caixa/pixel invalidos")
    ncols, nrows = int(math.ceil((xmax - xmin) / pixel_m)), int(math.ceil((ymax - ymin) / pixel_m))
    if ncols * nrows > MAX_RASTER_PIXELS:
        raise ValueError("raster grande demais (%dx%d); aumente o pixel ou reduza a area" % (ncols, nrows))
    ox, oy = offset
    ll = []
    for e, n in ((xmin, ymin), (xmax, ymin), (xmin, ymax), (xmax, ymax)):
        lat, lon = geodesy.utm_to_latlon(e - ox, n - oy, zone, south, datum)
        lat, lon, _ = datum_to_wgs84(lat, lon, datum)
        ll.append((lat, lon))
    lats, lons = [p[0] for p in ll], [p[1] for p in ll]
    z = int(zoom) if zoom is not None else zoom_for_pixel(pixel_m, sum(lats) / 4.0, 0, max_zoom)
    tl = T.tiles_for_bbox(min(lons), min(lats), max(lons), max(lats), z)
    return {"zoom": z, "tiles": tl, "ncols": ncols, "nrows": nrows, "pixel": pixel_m,
            "bbox": (xmin, ymin, xmax, ymax)}


def build_utm_raster(bbox_utm, zone, south, datum, pixel_m, zoom, tile_getter: Callable, out_png,
                     offset=(0.0, 0.0), source_info=None, ctrl=17):
    """Monta PNG RGBA norte-acima em UTM + world file (.pgw) + sidecar de atribuicao.

    tile_getter(x, y, z) -> bytes|None. Pixels sem tile ficam transparentes.
    O mapeamento usa malha de controle (ctrl x ctrl) interpolada bilinearmente (erro << 1 pixel em areas de
    alguns km); o centro do pixel e amostrado pelo vizinho mais proximo.
    """
    import io
    import numpy as np
    from PIL import Image
    plan = plan_raster(bbox_utm, zone, south, datum, pixel_m, zoom, offset)
    xmin, ymin, xmax, ymax = plan["bbox"]
    ncols, nrows, z = plan["ncols"], plan["nrows"], plan["zoom"]
    ox, oy = offset
    gx = np.linspace(0, ncols, ctrl)
    gy = np.linspace(0, nrows, ctrl)
    LON = np.zeros((ctrl, ctrl))
    LAT = np.zeros((ctrl, ctrl))
    for j, py in enumerate(gy):
        for i, px in enumerate(gx):
            lat, lon = geodesy.utm_to_latlon(xmin + px * pixel_m - ox, ymax - py * pixel_m - oy, zone, south, datum)
            lat, lon, _ = datum_to_wgs84(lat, lon, datum)
            LAT[j, i], LON[j, i] = lat, lon
    cx = (np.arange(ncols) + 0.5)
    cy = (np.arange(nrows) + 0.5)

    def interp(G):
        fx = np.clip(cx / ncols * (ctrl - 1), 0, ctrl - 1 - 1e-9)
        fy = np.clip(cy / nrows * (ctrl - 1), 0, ctrl - 1 - 1e-9)
        ix, iy = fx.astype(int), fy.astype(int)
        tx, ty = (fx - ix)[None, :], (fy - iy)[:, None]
        g00 = G[np.ix_(iy, ix)]
        g01 = G[np.ix_(iy, ix + 1)]
        g10 = G[np.ix_(iy + 1, ix)]
        g11 = G[np.ix_(iy + 1, ix + 1)]
        return g00 * (1 - tx) * (1 - ty) + g01 * tx * (1 - ty) + g10 * (1 - tx) * ty + g11 * tx * ty

    mx, my = _merc_px(interp(LON), interp(LAT), z)
    tx_i, ty_i = np.floor(mx / 256.0).astype(int), np.floor(my / 256.0).astype(int)
    out = np.zeros((nrows, ncols, 4), dtype=np.uint8)
    found = 0
    for (tx, ty) in sorted({(int(a), int(b)) for a, b in zip(tx_i.ravel(), ty_i.ravel())}):
        data = tile_getter(tx, ty, z)
        if not data:
            continue
        try:
            im = np.asarray(Image.open(io.BytesIO(data)).convert("RGBA").resize((256, 256)))
        except Exception:                           # noqa: BLE001
            continue
        mask = (tx_i == tx) & (ty_i == ty)
        px = np.clip((mx[mask] - tx * 256).astype(int), 0, 255)
        py = np.clip((my[mask] - ty * 256).astype(int), 0, 255)
        out[mask] = im[py, px]
        found += 1
    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    Image.fromarray(out, "RGBA").save(out_png)
    base = os.path.splitext(out_png)[0]
    world = {"A": pixel_m, "D": 0.0, "B": 0.0, "E": -pixel_m, "C": xmin + pixel_m / 2.0, "F": ymax - pixel_m / 2.0}
    from core import raster
    raster.write_world(base + ".pgw", world["A"], world["D"], world["B"], world["E"], world["C"], world["F"])
    info = dict(source_info or {})
    info.update({"datum": datum, "zone": zone, "south": south, "zoom": z, "pixel_m": pixel_m,
                 "offset_manual_m": list(offset), "tiles_usados": found, "tiles_previstos": len(plan["tiles"]),
                 "aviso": "Imagem de fundo para referencia visual; nao substitui levantamento. Confira atribuicao/licenca."})
    with open(out_png + ATTR_FILE_SUFFIX, "w", encoding="utf-8") as fh:
        json.dump(info, fh, ensure_ascii=False, indent=2)
    return {"png": out_png, "world": world, "ncols": ncols, "nrows": nrows, "tiles_found": found,
            "tiles_planned": len(plan["tiles"]), "zoom": z}
