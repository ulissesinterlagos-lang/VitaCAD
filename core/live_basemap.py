# -*- coding: utf-8 -*-
"""VitaCAD - mapa de fundo "vivo" (Map ON/OFF): tiles carregados conforme a vista, cache persistente. Sem Qt.

Logica pura: escolha do zoom pela escala da tela, tiles visiveis, geometria (celulas afins pixel->UTM por tile),
tile ancestral como substituto enquanto o tile definitivo nao chegou e um buscador (thread) que NUNCA roda na
interface. Rede so com permissao (BasemapConfig.can_download).
"""
from __future__ import annotations

import math
import threading
import time
from collections import deque

from core import basemaps as B
from core import tiles as T
from model import geodesy

MIN_LIVE_ZOOM = 3
MAX_VISIBLE_TILES = 80
MAX_QUEUE = 96
TILE_PX = 256


def choose_zoom(scale_px_per_m, lat, min_zoom=0, max_zoom=19, bias=0):
    """Menor zoom cujo pixel de tile nao e maior que ~1 pixel de tela (bias>0 = mais nitido, <0 = mais rapido)."""
    c = max(0.05, math.cos(math.radians(lat)))
    s = max(float(scale_px_per_m), 1e-9)
    z = int(math.ceil(math.log2(156543.03392 * c * s))) + int(bias)
    lo = max(int(min_zoom), MIN_LIVE_ZOOM)
    return max(lo, min(int(max_zoom), z))


def _to_wgs(e, n, zone, south, datum, offset):
    lat, lon = geodesy.utm_to_latlon(e - offset[0], n - offset[1], zone, south, datum)
    lat, lon, _ = B.datum_to_wgs84(lat, lon, datum)
    return lat, lon


def plan_view(bbox, scale, zone, south, datum, offset=(0.0, 0.0), min_zoom=0, max_zoom=19, cap=MAX_VISIBLE_TILES, bias=0,
              force_z=None):
    """bbox=(xmin, ymin, xmax, ymax) em UTM visivel. -> dict(z, tiles, capped, lonlat) ou None se fora da faixa util."""
    x0, y0, x1, y1 = [float(v) for v in bbox]
    if not (x1 > x0 and y1 > y0) or scale <= 0:
        return None
    pts = [(x0, y0), (x1, y0), (x0, y1), (x1, y1), ((x0 + x1) / 2, (y0 + y1) / 2),
           ((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1), (x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)]
    ll = []
    for e, n in pts:
        try:
            ll.append(_to_wgs(e, n, zone, south, datum, offset))
        except (ValueError, ZeroDivisionError, OverflowError):
            return None
    lats, lons = [p[0] for p in ll], [p[1] for p in ll]
    if max(lats) > 85.0 or min(lats) < -85.0 or max(lons) > 180.0 or min(lons) < -180.0:
        return None
    cm = geodesy.central_meridian(zone)
    if abs(((sum(lons) / len(lons)) - cm + 180) % 360 - 180) > 25:
        return None
    z = int(force_z) if force_z is not None else choose_zoom(scale, sum(lats) / len(lats), min_zoom, max_zoom, bias)
    capped = False
    while force_z is None:
        tl = T.tiles_for_bbox(min(lons), min(lats), max(lons), max(lats), z)
        if len(tl) <= cap or z <= max(int(min_zoom), MIN_LIVE_ZOOM):
            break
        z -= 1
        capped = True
    if force_z is not None:
        tl = T.tiles_for_bbox(min(lons), min(lats), max(lons), max(lats), z)
    clon, clat = ll[4][1], ll[4][0]
    cx, cy = T.lonlat_to_tile(clon, clat, z)
    tl.sort(key=lambda t: (t[0] + 0.5 - cx) ** 2 + (t[1] + 0.5 - cy) ** 2)
    return {"z": z, "tiles": tl[:cap], "capped": capped, "lonlat": (min(lons), min(lats), max(lons), max(lats))}


def ancestor(x, y, z, k):
    """Tile ancestral k niveis acima e retangulo (sx, sy, sw, sh) em pixels do ancestral que cobre o tile."""
    if k <= 0 or z - k < 0:
        return None
    xa, ya = x >> k, y >> k
    f = 2 ** k
    sw = TILE_PX / f
    return (xa, ya, z - k), ((x - (xa << k)) * sw, (y - (ya << k)) * sw, sw, sw)


def _n_cells(z):
    return 1 if z >= 16 else 2 if z >= 14 else 4 if z >= 10 else 8


def tile_cells(x, y, z, zone, south, datum, offset=(0.0, 0.0)):
    """Celulas afins do tile: lista de (src=(sx,sy,sw,sh) em pixels do tile, aff=(m11,m12,m21,m22,dx,dy)).

    aff leva coordenadas locais (u,v) em [0,sw]x[0,sh] para UTM: E = m11*u + m21*v + dx; N = m12*u + m22*v + dy."""
    n = _n_cells(z)
    side = TILE_PX / n
    nt = 2 ** int(z)
    grid = {}

    def pt(i, j):
        k = (i, j)
        if k not in grid:
            px, py = i * side, j * side
            lon = (x + px / TILE_PX) / nt * 360.0 - 180.0
            lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (y + py / TILE_PX) / nt))))
            la, lo, _ = B.wgs84_to_datum(lat, lon, datum)
            e, nn, _z = geodesy.latlon_to_utm(la, lo, zone, south, datum)
            grid[k] = (e + offset[0], nn + offset[1])
        return grid[k]

    cells = []
    for j in range(n):
        for i in range(n):
            nw, ne, sw = pt(i, j), pt(i + 1, j), pt(i, j + 1)
            aff = ((ne[0] - nw[0]) / side, (ne[1] - nw[1]) / side, (sw[0] - nw[0]) / side, (sw[1] - nw[1]) / side, nw[0], nw[1])
            cells.append(((i * side, j * side, side, side), aff))
    return cells


# ---------------------------------------------------------------- permissao / ON-OFF
def map_requirements(cfg):
    """Lista do que falta para o mapa automatico baixar tiles: 'rede', 'licenca', 'chave'."""
    s = cfg.sources().get(cfg.active)
    need = []
    if s is None:
        return ["fonte"]
    if not cfg.allow_network:
        need.append("rede")
    if s.get("restricted") and cfg.active not in cfg.acknowledged:
        need.append("licenca")
    if s.get("needs_key") and not cfg.keys.get(cfg.active):
        need.append("chave")
    return need


def enable_for_map(cfg, accepted):
    """Aplica a confirmacao do usuario (rede + licenca). 'chave' nao pode ser concedida aqui."""
    need = map_requirements(cfg)
    if "fonte" in need or "chave" in need:
        return False, "Cadastre/escolha um provedor valido" + (" e informe a chave (BASEMAP CHAVE)." if "chave" in need else ".")
    if need and not accepted:
        return False, "Mapa nao ligado: confirmacao de uso/licenca nao concedida."
    if "rede" in need:
        cfg.allow_network = True
    if "licenca" in need:
        cfg.acknowledge(cfg.active)
    cfg.save()
    return True, "ok"


# ---------------------------------------------------------------- buscador em thread
class TileFetcher:
    """Fila de tiles com prioridade; uma thread; cache em disco; backoff para falhas. Nunca bloqueia a interface."""

    def __init__(self, cfg, sid, fetch=None, delay_s=0.03, retry_s=60.0, clock=time.time):
        self.cfg, self.sid = cfg, sid
        self.src = cfg.sources()[sid]
        self.cache = cfg.cache_for(sid)
        self.ext = self.src.get("ext", "png")
        self._fetch = fetch or self._http
        self.delay_s, self.retry_s, self._clock = delay_s, retry_s, clock
        self._cv = threading.Condition()
        self._queue = deque()
        self._failed = {}
        self._done = deque()
        self.errors = deque(maxlen=20)
        self.fetched = 0
        self._stop = False
        self._pause_until = 0.0
        self._thread = None
        self._running = False

    def _http(self, url):
        import urllib.request
        req = urllib.request.Request(url, headers={"User-Agent": B.USER_AGENT})
        with urllib.request.urlopen(req, timeout=10.0) as r:
            return r.read()

    def has(self, x, y, z):
        return self.cache.has(x, y, z, self.ext)

    def get(self, x, y, z):
        return self.cache.get(x, y, z, self.ext)

    def request(self, tiles):
        """Substitui a fila pelos tiles pedidos (ordem = prioridade). Retorna (n_enfileirados, motivo_se_bloqueado)."""
        ok, why = self.cfg.can_download(self.sid)
        if not ok:
            return 0, why
        now = self._clock()
        wanted = []
        for t in tiles:
            if len(wanted) >= MAX_QUEUE:
                break
            if self.has(*t) or self._failed.get(t, 0) > now:
                continue
            wanted.append(t)
        with self._cv:
            self._queue = deque(wanted)
            if wanted and not self._running and not self._stop:
                self._running = True
                self._thread = threading.Thread(target=self._run, name="vitacad-livemap", daemon=True)
                self._thread.start()
            self._cv.notify_all()
        return len(wanted), ""

    def pending(self):
        with self._cv:
            return len(self._queue)

    def pop_done(self):
        out = []
        while self._done:
            out.append(self._done.popleft())
        return out

    def stop(self):
        with self._cv:
            self._stop = True
            self._queue.clear()
            self._cv.notify_all()

    def join(self, timeout=2.0):
        t = self._thread
        if t is not None:
            t.join(timeout)

    def _run(self):
        while True:
            with self._cv:
                if self._stop:
                    self._running = False
                    return
                if not self._queue:
                    self._cv.wait(timeout=1.0)
                    if self._stop or not self._queue:
                        self._running = False
                        return
                t = self._queue.popleft()
            if self._clock() < self._pause_until:
                time.sleep(min(0.5, self._pause_until - self._clock()))
            if self.has(*t):
                continue
            try:
                url = B.build_url(self.src, t[0], t[1], t[2], self.cfg.keys.get(self.sid, ""))
                data = self._fetch(url)
                if not B._is_image(data):
                    raise ValueError("resposta nao e imagem")
                self.cache.put(t[0], t[1], t[2], data, self.ext)
                self.fetched += 1
                self._done.append(t)
            except Exception as exc:                    # noqa: BLE001
                self._failed[t] = self._clock() + self.retry_s
                msg = str(exc)
                self.errors.append(msg)
                if "429" in msg or "403" in msg:
                    self._pause_until = self._clock() + 30.0
            time.sleep(self.delay_s)
