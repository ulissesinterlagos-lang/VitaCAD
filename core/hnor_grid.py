"""hgeoHNOR (IBGE): grades em texto lon/lat/valor, escolha da grade por regiao e conversao h -> HN.

Convencao validada com a planilha de residuos do IBGE (hgeoHNOR2025, 1410 estacoes SAT-RN):
    HN = h - fator      (residuo IBGE = h - HN - fator)
Arquivo de grade: tres colunas (longitude 0..360, latitude, valor em metros), malha regular, nos no
centro das celulas de 5', varredura de norte para sul e de oeste para leste.
"""
from __future__ import annotations
import csv
import io
import json
import math
import os
import re
import unicodedata
from array import array

CONFIG_NAME = "hgeohnor.json"
NODATA = (-9999.0, -99999.0, 9999.0, 99999.0, -88.8888)
CONVENTION = "HN = h - fator (fator = valor interpolado na grade hgeoHNOR)"


class HnorError(ValueError):
    pass


class OutOfGrid(HnorError):
    pass


def _fold(s):
    return unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode("ascii").lower()


def norm_lon(lon):
    return (float(lon) + 180.0) % 360.0 - 180.0


class HnorGrid:
    def __init__(self, name, lon0, lat_top, dlon, dlat, nx, ny, values, path=""):
        self.name, self.lon0, self.lat_top = name, float(lon0), float(lat_top)
        self.dlon, self.dlat, self.nx, self.ny = float(dlon), float(dlat), int(nx), int(ny)
        self.values, self.path = values, path
        if len(values) != self.nx * self.ny:
            raise HnorError("grade %s: %d valores para %dx%d nos" % (name, len(values), self.nx, self.ny))

    @property
    def lon_span(self):
        return (self.nx - 1) * self.dlon

    @property
    def lat_min(self):
        return self.lat_top - (self.ny - 1) * self.dlat

    def extent(self):
        return (norm_lon(self.lon0), self.lat_min, norm_lon(self.lon0 + self.lon_span), self.lat_top)

    def _node(self, ix, iy):
        v = self.values[iy * self.nx + ix]
        return None if v != v or v in NODATA else v

    def contains(self, lon, lat):
        dx = (float(lon) - self.lon0) % 360.0
        return dx <= self.lon_span + 1e-9 and self.lat_min - 1e-9 <= lat <= self.lat_top + 1e-9

    def at(self, lon, lat):
        if not self.contains(lon, lat):
            raise OutOfGrid("ponto fora da grade %s" % self.name)
        x = ((float(lon) - self.lon0) % 360.0) / self.dlon
        y = (self.lat_top - float(lat)) / self.dlat
        ix = min(max(int(math.floor(x)), 0), self.nx - 2)
        iy = min(max(int(math.floor(y)), 0), self.ny - 2)
        fx, fy = x - ix, y - iy
        v = [self._node(ix, iy), self._node(ix + 1, iy), self._node(ix, iy + 1), self._node(ix + 1, iy + 1)]
        if any(a is None for a in v):
            raise OutOfGrid("sem dado (NODATA) na grade %s neste ponto" % self.name)
        return v[0] * (1 - fx) * (1 - fy) + v[1] * fx * (1 - fy) + v[2] * (1 - fx) * fy + v[3] * fx * fy

    def stats(self):
        vals = [v for v in self.values if v == v and v not in NODATA]
        return (min(vals), max(vals)) if vals else (None, None)


def load_xyz(path, name=None):
    xs, ys, vs = [], [], []
    base = os.path.basename(path)
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for ln, line in enumerate(fh, 1):
            p = line.replace(";", " ").replace(",", ".").split()
            if not p:
                continue
            if len(p) < 3:
                raise HnorError("%s linha %d: esperado 'lon lat valor'" % (base, ln))
            try:
                xs.append(float(p[0]))
                ys.append(float(p[1]))
                vs.append(float(p[2]))
            except ValueError:
                raise HnorError("%s linha %d: numero invalido" % (base, ln))
    if not vs:
        raise HnorError("%s: arquivo vazio" % base)
    ux = sorted({round(x, 5) for x in xs})
    uy = sorted({round(y, 5) for y in ys})
    nx, ny = len(ux), len(uy)
    if nx < 2 or ny < 2 or nx * ny != len(vs):
        raise HnorError("%s: malha irregular (%d x %d nos distintos para %d linhas)" % (base, nx, ny, len(vs)))
    if ux[-1] - ux[0] > 180.0:
        raise HnorError("%s: grade cruza o meridiano 0/360 (nao suportado)" % base)
    dlon, dlat = (ux[-1] - ux[0]) / (nx - 1), (uy[-1] - uy[0]) / (ny - 1)
    lon0, lat_top = ux[0], uy[-1]
    arr = array("d", [float("nan")] * (nx * ny))
    worst = 0.0
    for x, y, v in zip(xs, ys, vs):
        fx, fy = (x - lon0) / dlon, (lat_top - y) / dlat
        ix, iy = int(round(fx)), int(round(fy))
        worst = max(worst, abs(fx - ix), abs(fy - iy))
        arr[iy * nx + ix] = v
    if worst > 0.02 or any(a != a for a in arr):
        raise HnorError("%s: malha nao e regular (desvio %.3f do passo) ou tem nos faltando" % (base, worst))
    return HnorGrid(name or os.path.splitext(base)[0], lon0, lat_top, dlon, dlat, nx, ny, arr, path)


def load_polygon(path):
    pts = []
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            p = line.replace(",", ".").split()
            if len(p) >= 2:
                pts.append((norm_lon(float(p[0])), float(p[1])))
    if len(pts) < 3:
        raise HnorError("poligono com menos de 3 vertices: %s" % os.path.basename(path))
    return pts


def in_polygon(lon, lat, poly):
    lon = norm_lon(lon)
    inside, n = False, len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


class Region:
    def __init__(self, name, grid, sigma=None, polygon=None):
        self.name, self.grid, self.sigma, self.polygon = name, grid, sigma, polygon


class HnorModel:
    def __init__(self):
        self.regions = []
        self.sources = {}

    def add(self, region):
        self.regions = [r for r in self.regions if r.name != region.name] + [region]

    def pick(self, lon, lat):
        for r in self.regions:
            if r.polygon is not None and in_polygon(lon, lat, r.polygon) and r.grid.contains(lon, lat):
                return r
        for r in self.regions:
            if r.polygon is None and r.grid.contains(lon, lat):
                return r
        raise OutOfGrid("ponto (lat %.5f, lon %.5f) fora de todas as grades carregadas" % (lat, norm_lon(lon)))

    def factor(self, lon, lat):
        r = self.pick(lon, lat)
        f = r.grid.at(lon, lat)
        s = None
        if r.sigma is not None:
            try:
                s = r.sigma.at(lon, lat)
            except OutOfGrid:
                s = None
        return f, s, r.name

    def ortho(self, h, lon, lat):
        f, s, name = self.factor(lon, lat)
        return {"h": float(h), "fator": f, "HN": float(h) - f, "incerteza": s, "grade": name}


def discover(folder):
    regs, polys = {}, {}
    for fn in sorted(os.listdir(folder)):
        low = _fold(fn)
        full = os.path.join(folder, fn)
        if not low.endswith(".txt"):
            continue
        m = re.search(r"_([a-z]{4}\d)_", low)
        if "polig" in low:
            polys[low] = full
        elif m and "fatores" in low:
            regs.setdefault(m.group(1).upper(), {})["grid"] = full
        elif m and "incertezas" in low:
            regs.setdefault(m.group(1).upper(), {})["sigma"] = full
    for name, d in regs.items():
        for pl, pf in polys.items():
            if name[:4].lower() in pl:
                d["polygon"] = pf
    return {k: v for k, v in regs.items() if "grid" in v}


def build(spec):
    m = HnorModel()
    for name, d in spec.items():
        g = load_xyz(d["grid"], name)
        s = load_xyz(d["sigma"], name + "_sigma") if d.get("sigma") and os.path.isfile(d["sigma"]) else None
        poly = load_polygon(d["polygon"]) if d.get("polygon") and os.path.isfile(d["polygon"]) else None
        m.add(Region(name, g, s, poly))
    m.sources = spec
    nopoly = [r for r in m.regions if r.polygon is None]
    if len(nopoly) > 1:
        raise HnorError("mais de uma grade sem poligono (%s): nao ha como escolher entre elas" % ", ".join(r.name for r in nopoly))
    return m


def config_path():
    return os.path.join(os.path.expanduser("~"), ".vitacad", CONFIG_NAME)


def save_config(spec, path=None):
    p = path or config_path()
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(spec, fh, ensure_ascii=False, indent=1)
    return p


def load_config(path=None):
    p = path or config_path()
    if not os.path.isfile(p):
        return None
    with open(p, "r", encoding="utf-8") as fh:
        return json.load(fh)


def _num(s):
    s = str(s).strip().replace(",", ".")
    return float(s) if s else None


def parse_validation_csv(path):
    """Planilha de residuos do IBGE ou CSV simples (cabecalho: nome;lat;lon;h;hn[;fator])."""
    raw = open(path, "rb").read()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("latin-1")
    delim = ";" if text[:4000].count(";") > text[:4000].count(",") * 0.5 and ";" in text[:4000] else ","
    rows = list(csv.reader(io.StringIO(text), delimiter=delim))
    hi = next((i for i, r in enumerate(rows) if r and _fold(r[0]).strip() in ("rn", "nome", "name", "id", "ponto")), None)
    if hi is None:
        raise HnorError("cabecalho nao encontrado (esperado RN ou nome na primeira coluna)")
    head = [_fold(c).strip() for c in rows[hi]]

    def col(keys, exact=False):
        for i, h in enumerate(head):
            if any((h == k) if exact else h.startswith(k) for k in keys):
                return i
        return None

    ci = {"lat": col(("latitude", "lat")), "lon": col(("longitude", "lon")),
          "HN": col(("altitude normal", "hn", "h_orto", "ortometrica")),
          "h": col(("altitude geom", "h_elip", "h_geom", "elipsoidal")) or col(("h",), exact=True),
          "fator": col(("fator", "factor")), "uf": col(("unidade da federacao", "uf")), "obs": col(("observ",))}
    if ci["lat"] is None or ci["lon"] is None or ci["h"] is None:
        raise HnorError("colunas obrigatorias nao achadas (latitude, longitude, altura geometrica h)")
    need = max(v for v in ci.values() if v is not None)
    out = []
    for r in rows[hi + 1:]:
        if len(r) <= need or not r[0].strip():
            continue
        try:
            d = {"id": r[0].strip(), "lat": _num(r[ci["lat"]]), "lon": _num(r[ci["lon"]]), "h": _num(r[ci["h"]]),
                 "HN": _num(r[ci["HN"]]) if ci["HN"] is not None else None,
                 "fator": _num(r[ci["fator"]]) if ci["fator"] is not None else None,
                 "uf": r[ci["uf"]].strip() if ci["uf"] is not None else "",
                 "obs": r[ci["obs"]].strip() if ci["obs"] is not None else ""}
        except ValueError:
            continue
        if None in (d["lat"], d["lon"], d["h"]):
            continue
        out.append(d)
    return out


def validate(model, rows, tol=0.05):
    res, fails = [], 0
    for d in rows:
        try:
            o = model.ortho(d["h"], d["lon"], d["lat"])
        except OutOfGrid as exc:
            fails += 1
            res.append(dict(d, erro=str(exc)))
            continue
        r = dict(d, f_calc=o["fator"], HN_calc=o["HN"], grade=o["grade"], incerteza=o["incerteza"])
        r["d_fator"] = o["fator"] - d["fator"] if d.get("fator") is not None else None
        r["d_HN"] = o["HN"] - d["HN"] if d.get("HN") is not None else None
        res.append(r)
    ok = [r for r in res if "erro" not in r]
    df = sorted(abs(r["d_fator"]) for r in ok if r["d_fator"] is not None)
    dh = [r["d_HN"] for r in ok if r["d_HN"] is not None]
    rep = {"n": len(rows), "fora_grade": fails, "tol": tol, "linhas": res}
    if df:
        rep.update(rms_fator=math.sqrt(sum(x * x for x in df) / len(df)), max_fator=df[-1], p95_fator=df[min(len(df) - 1, int(0.95 * len(df)))],
                   acima_tol=sum(1 for x in df if x > tol), n_fator=len(df))
    if dh:
        m = sum(dh) / len(dh)
        rep.update(media_dHN=m, rms_dHN=math.sqrt(sum(x * x for x in dh) / len(dh)), std_dHN=math.sqrt(sum((x - m) ** 2 for x in dh) / len(dh)))
    by = {}
    for r in ok:
        by[r["grade"]] = by.get(r["grade"], 0) + 1
    rep["por_grade"] = by
    return rep
