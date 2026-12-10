"""VitaCAD FASE 2 - MDT avancado: breaklines, mapas tematicos, volumes, plato."""
from __future__ import annotations

import math

from model.terrain import TIN, triangulate


def _seg_dist(p, a, b):
    ax, ay = a[0], a[1]
    bx, by = b[0], b[1]
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    if l2 <= 1e-18:
        return math.hypot(p[0] - ax, p[1] - ay)
    t = max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / l2))
    return math.hypot(p[0] - (ax + t * dx), p[1] - (ay + t * dy))


def dist_to_boundary(p, poly):
    n = len(poly)
    return min((_seg_dist(p, poly[i], poly[(i + 1) % n]) for i in range(n)), default=1e18)


def inside(p, poly):
    x, y = p[0], p[1]
    ins = False
    n = len(poly)
    for i in range(n):
        ax, ay = poly[i][0], poly[i][1]
        bx, by = poly[(i + 1) % n][0], poly[(i + 1) % n][1]
        if (ay > y) != (by > y):
            if x < ax + (y - ay) * (bx - ax) / (by - ay):
                ins = not ins
    return ins


def densify(polyline, step):
    out = []
    step = max(0.05, float(step))
    for a, b in zip(polyline, polyline[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, int(L / step))
        for k in range(n):
            f = k / n
            out.append((a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1])))
    if polyline:
        out.append(tuple(polyline[-1]))
    return out


def _edge_set(tris):
    s = set()
    for a, b, c in tris:
        for e in ((a, b), (b, c), (c, a)):
            s.add(tuple(sorted(e)))
    return s


def _cross(p1, p2, p3, p4):
    def cr(ax, ay, bx, by):
        return ax * by - ay * bx
    d1 = (p2[0] - p1[0], p2[1] - p1[1])
    d2 = (p4[0] - p3[0], p4[1] - p3[1])
    den = cr(d1[0], d1[1], d2[0], d2[1])
    if abs(den) < 1e-12:
        return False
    t = cr(p3[0] - p1[0], p3[1] - p1[1], d2[0], d2[1]) / den
    u = cr(p3[0] - p1[0], p3[1] - p1[1], d1[0], d1[1]) / den
    return 1e-9 < t < 1 - 1e-9 and 1e-9 < u < 1 - 1e-9


def enforce_edges(tris, pts, wanted, max_iter=400):
    """Forca arestas (breaklines) por troca de diagonal em quadrilateros convexos."""
    tris = list(tris)
    for i, j in wanted:
        key = tuple(sorted((i, j)))
        for _ in range(max_iter):
            if key in _edge_set(tris):
                break
            hit = None
            for t in tris:
                for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                    a, b = e
                    if (a, b) in (key, key[::-1]):
                        continue
                    if _cross(pts[i], pts[j], pts[a], pts[b]):
                        hit = (a, b)
                        break
                if hit:
                    break
            if hit is None:
                break
            a, b = hit
            t1 = t2 = None
            for t in tris:
                if a in t and b in t:
                    if t1 is None:
                        t1 = t
                    else:
                        t2 = t
            if t1 is None or t2 is None:
                break
            o1 = [v for v in t1 if v not in (a, b)][0]
            o2 = [v for v in t2 if v not in (a, b)][0]
            if _cross(pts[o1], pts[o2], pts[a], pts[b]):
                break
            tris = [t for t in tris if t not in (t1, t2)]
            tris.append((o1, o2, a))
            tris.append((o1, o2, b))
    return tris


class TIN2(TIN):
    def __init__(self, points, breaklines=None, densify_step=0.0):
        pts = [(float(p[0]), float(p[1]), float(p[2])) for p in points]
        wanted = []
        if breaklines:
            for bl in breaklines:
                if len(bl) < 2:
                    continue
                seq = densify(bl, densify_step) if densify_step > 0 else list(bl)
                base = len(pts)
                for k, q in enumerate(seq):
                    z = q[2] if len(q) > 2 else self._z_near(pts, q)
                    pts.append((q[0], q[1], z))
                    if k > 0:
                        wanted.append((base + k - 1, base + k))
        self.pts = pts
        self.breaklines = list(breaklines or [])
        tris = triangulate([(p[0], p[1]) for p in pts])
        if wanted:
            tris = enforce_edges(tris, pts, wanted)
            keep = []
            for t in tris:
                bad = False
                for bl in self.breaklines:
                    for a, b in zip(bl, bl[1:]):
                        for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                            if _cross(pts[e[0]], pts[e[1]], a, b):
                                bad = True
                                break
                        if bad:
                            break
                    if bad:
                        break
                if not bad:
                    keep.append(t)
            tris = keep
        self.tris = tris

    @staticmethod
    def _z_near(pts, q):
        best, bd = 0.0, 1e18
        for p in pts:
            d = math.hypot(p[0] - q[0], p[1] - q[1])
            if d < bd:
                best, bd = p[2], d
        return best

    def triangle_at(self, x, y):
        for t in self.tris:
            a, b, c = self.pts[t[0]], self.pts[t[1]], self.pts[t[2]]
            d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(d) < 1e-12:
                continue
            w1 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / d
            w2 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / d
            w3 = 1.0 - w1 - w2
            if w1 >= -1e-7 and w2 >= -1e-7 and w3 >= -1e-7:
                return (a, b, c)
        return None

    def gradient(self, x, y):
        tri = self.triangle_at(x, y)
        if tri is None:
            return None
        a, b, c = tri
        den = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(den) < 1e-12:
            return None
        gx = ((b[2] - a[2]) * (c[1] - a[1]) - (c[2] - a[2]) * (b[1] - a[1])) / den
        gy = ((b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2])) / den
        return gx, gy

    def slope(self, x, y):
        g = self.gradient(x, y)
        if g is None:
            return None
        m = math.hypot(g[0], g[1])
        aspect = math.degrees(math.atan2(-g[0], -g[1])) % 360.0
        return m * 100.0, math.degrees(math.atan(m)), aspect


SLOPE_CLASSES = [(0.0, 5.0), (5.0, 10.0), (10.0, 20.0), (20.0, 45.0),
                 (45.0, 75.0), (75.0, 1e9)]


def _bbox(poly):
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    return min(xs), min(ys), max(xs), max(ys)


def _runs(x0, y0, step, nx, ny, classify, boundary=None, max_cells=250000):
    """Agrupa celulas contiguas de mesma classe em retangulos (poucas entidades)."""
    out = []
    count = 0
    for j in range(ny):
        y = y0 + (j + 0.5) * step
        run_cls = None
        run_start = 0
        for i in range(nx + 1):
            cls = None
            if i < nx:
                count += 1
                if count > max_cells:
                    return out
                x = x0 + (i + 0.5) * step
                if boundary is None or inside((x, y), boundary):
                    cls = classify(x, y)
            if cls != run_cls:
                if run_cls is not None and i > run_start:
                    a = x0 + run_start * step
                    b = x0 + i * step
                    c = y0 + j * step
                    d = y0 + (j + 1) * step
                    out.append((run_cls, [(a, c), (b, c), (b, d), (a, d)]))
                run_cls = cls
                run_start = i
    return out


def slope_map(tin, boundary, step=5.0, classes=None):
    classes = classes or SLOPE_CLASSES
    x0, y0, x1, y1 = _bbox(boundary)
    step = max(0.2, float(step))
    nx = max(1, int((x1 - x0) / step) + 1)
    ny = max(1, int((y1 - y0) / step) + 1)

    def cls(x, y):
        s = tin.slope(x, y)
        if s is None:
            return None
        for k, (lo, hi) in enumerate(classes):
            if lo <= s[0] < hi:
                return k
        return len(classes) - 1

    cells = _runs(x0, y0, step, nx, ny, cls, boundary)
    areas = {}
    for k, poly in cells:
        areas[k] = areas.get(k, 0.0) + (poly[1][0] - poly[0][0]) * (poly[2][1] - poly[1][1])
    return {"cells": cells, "areas": areas, "step": step, "classes": classes}


def hypsometric_map(tin, boundary, interval=5.0, step=5.0):
    x0, y0, x1, y1 = _bbox(boundary)
    step = max(0.2, float(step))
    interval = max(0.01, float(interval))
    nx = max(1, int((x1 - x0) / step) + 1)
    ny = max(1, int((y1 - y0) / step) + 1)

    def cls(x, y):
        z = tin.elevation(x, y)
        return None if z is None else int(math.floor(z / interval))

    cells = _runs(x0, y0, step, nx, ny, cls, boundary)
    areas = {}
    for k, poly in cells:
        areas[k] = areas.get(k, 0.0) + (poly[1][0] - poly[0][0]) * (poly[2][1] - poly[1][1])
    return {"cells": cells, "areas": areas, "step": step, "interval": interval}


def flood_map(tin, boundary, water_level, step=5.0):
    x0, y0, x1, y1 = _bbox(boundary)
    step = max(0.2, float(step))
    nx = max(1, int((x1 - x0) / step) + 1)
    ny = max(1, int((y1 - y0) / step) + 1)
    vol = 0.0
    area = 0.0

    def cls(x, y):
        z = tin.elevation(x, y)
        return None if z is None else (1 if z <= water_level else 0)

    cells = _runs(x0, y0, step, nx, ny, cls, boundary)
    out = []
    for k, poly in cells:
        if k != 1:
            continue
        out.append((k, poly))
        ncell = max(1, int(round((poly[1][0] - poly[0][0]) / step)))
        cy = (poly[0][1] + poly[2][1]) / 2.0
        area += ncell * step * (poly[2][1] - poly[1][1])
        for ci in range(ncell):
            cx = poly[0][0] + (ci + 0.5) * step
            z = tin.elevation(cx, cy)
            if z is not None:
                vol += max(0.0, water_level - z) * step * step
    return {"cells": out, "area": area, "volume": vol, "step": step,
            "water_level": water_level}


def volume_between(tin_a, tin_b, boundary, step=5.0):
    """A = superficie primitiva (natural) ; B = modificada (projeto)."""
    x0, y0, x1, y1 = _bbox(boundary)
    step = max(0.2, float(step))
    cell = step * step
    cut = fill = 0.0
    n = 0
    x = x0 + step / 2.0
    guard = 0
    while x < x1 and guard < 400000:
        y = y0 + step / 2.0
        while y < y1 and guard < 400000:
            guard += 1
            if inside((x, y), boundary):
                za = tin_a.elevation(x, y)
                zb = tin_b.elevation(x, y)
                if za is not None and zb is not None:
                    d = za - zb
                    if d > 0:
                        cut += d * cell
                    else:
                        fill += -d * cell
                    n += 1
            y += step
        x += step
    return {"corte": cut, "aterro": fill, "saldo": cut - fill,
            "celulas": n, "step": step}


def plateau_design(x, y, origin, z0, gx_pct, gy_pct):
    return z0 + (gx_pct / 100.0) * (x - origin[0]) + (gy_pct / 100.0) * (y - origin[1])


def plateau_volume(tin, boundary, z0, gx_pct=0.0, gy_pct=0.0, step=5.0,
                   cut_ratio=1.0, fill_ratio=1.5, ring_width=0.0):
    """Plato plano ou inclinado. ring_width > 0 estima taludes fora do poligono."""
    x0, y0, x1, y1 = _bbox(boundary)
    step = max(0.2, float(step))
    cell = step * step
    origin = (x0, y0)
    cut = fill = 0.0
    n = 0
    ring_cut = ring_fill = 0.0
    ring_area = 0.0
    rw = max(0.0, float(ring_width))
    ex0, ey0, ex1, ey1 = x0 - rw, y0 - rw, x1 + rw, y1 + rw
    x = ex0 + step / 2.0
    guard = 0
    while x < ex1 and guard < 500000:
        y = ey0 + step / 2.0
        while y < ey1 and guard < 500000:
            guard += 1
            zin = inside((x, y), boundary)
            zt = tin.elevation(x, y)
            if zt is not None:
                if zin:
                    zd = plateau_design(x, y, origin, z0, gx_pct, gy_pct)
                    d = zt - zd
                    if d > 0:
                        cut += d * cell
                    else:
                        fill += -d * cell
                    n += 1
                elif rw > 0.0:
                    dist = dist_to_boundary((x, y), boundary)
                    if dist <= rw:
                        zd = plateau_design(x, y, origin, z0, gx_pct, gy_pct)
                        d = zt - zd
                        ratio = cut_ratio if d > 0 else fill_ratio
                        limit = dist / max(0.05, ratio)
                        h = max(0.0, abs(d) - limit)
                        if d > 0:
                            ring_cut += h * cell
                        else:
                            ring_fill += h * cell
                        ring_area += cell
            y += step
        x += step
    return {"corte": cut, "aterro": fill, "saldo": cut - fill, "celulas": n,
            "talude_corte": ring_cut, "talude_aterro": ring_fill,
            "talude_area": ring_area, "step": step,
            "total_corte": cut + ring_cut, "total_aterro": fill + ring_fill}
