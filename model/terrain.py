"""VitaCAD Topo - TIN/Delaunay, curvas de nivel, perfil, secoes, volumes."""
from __future__ import annotations

import math
from collections import Counter

MAX_TIN_POINTS = 3000


def _circum(a, b, c):
    ax, ay = a
    bx, by = b
    cx, cy = c
    d = 2.0 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-12:
        return None
    s1, s2, s3 = ax * ax + ay * ay, bx * bx + by * by, cx * cx + cy * cy
    ux = (s1 * (by - cy) + s2 * (cy - ay) + s3 * (ay - by)) / d
    uy = (s1 * (cx - bx) + s2 * (ax - cx) + s3 * (bx - ax)) / d
    return ux, uy, (ax - ux) ** 2 + (ay - uy) ** 2


def triangulate(pts):
    """Bowyer-Watson. pts = [(x, y)]. Retorna Indices de triangulos."""
    n = len(pts)
    if n < 3:
        return []
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    mnx, mxx, mny, mxy = min(xs), max(xs), min(ys), max(ys)
    span = max(mxx - mnx, mxy - mny, 1.0) * 20.0
    mx, my = (mnx + mxx) / 2.0, (mny + mxy) / 2.0
    P = list(pts) + [(mx - span, my - span), (mx + span, my - span), (mx, my + span)]
    tris = [(n, n + 1, n + 2)]
    for i in range(min(n, MAX_TIN_POINTS)):
        bad = []
        for t in tris:
            cc = _circum(P[t[0]], P[t[1]], P[t[2]])
            if cc is None:
                continue
            if (P[i][0] - cc[0]) ** 2 + (P[i][1] - cc[1]) ** 2 <= cc[2] + 1e-9:
                bad.append(t)
        if not bad:
            continue
        edges = []
        for t in bad:
            for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                edges.append(tuple(sorted(e)))
        cnt = Counter(edges)
        badset = set(bad)
        tris = [t for t in tris if t not in badset]
        for e, c in cnt.items():
            if c == 1:
                tris.append((e[0], e[1], i))
    return [t for t in tris if t[0] < n and t[1] < n and t[2] < n]


class TIN:
    def __init__(self, points):
        self.pts = [(float(p[0]), float(p[1]), float(p[2])) for p in points]
        self.tris = triangulate([(p[0], p[1]) for p in self.pts])

    def elevation(self, x, y):
        for t in self.tris:
            a, b, c = self.pts[t[0]], self.pts[t[1]], self.pts[t[2]]
            d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(d) < 1e-12:
                continue
            w1 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / d
            w2 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / d
            w3 = 1.0 - w1 - w2
            if w1 >= -1e-7 and w2 >= -1e-7 and w3 >= -1e-7:
                return w1 * a[2] + w2 * b[2] + w3 * c[2]
        return None

    def bounds(self):
        if not self.pts:
            return None
        xs = [p[0] for p in self.pts]
        ys = [p[1] for p in self.pts]
        return min(xs), min(ys), max(xs), max(ys)


def _chain(segs, tol=1e-6):
    rem = [list(s) for s in segs]
    out = []

    def key(p):
        return (round(p[0] / tol), round(p[1] / tol))

    while rem:
        s = rem.pop(0)
        line = [s[0], s[1]]
        moved = True
        while moved:
            moved = False
            for i, t in enumerate(rem):
                if key(t[0]) == key(line[-1]):
                    line.append(t[1])
                elif key(t[1]) == key(line[-1]):
                    line.append(t[0])
                elif key(t[1]) == key(line[0]):
                    line.insert(0, t[0])
                elif key(t[0]) == key(line[0]):
                    line.insert(0, t[1])
                else:
                    continue
                rem.pop(i)
                moved = True
                break
        out.append(line)
    return out


def contours(tin, interval, base=None):
    if interval <= 1e-9 or not tin.pts:
        return []
    zs = [p[2] for p in tin.pts]
    z0 = float(base) if base is not None else math.floor(min(zs) / interval) * interval
    out = []
    lv = z0
    guard = 0
    while lv <= max(zs) + 1e-9 and guard < 2000:
        segs = []
        for t in tin.tris:
            a, b, c = tin.pts[t[0]], tin.pts[t[1]], tin.pts[t[2]]
            hit = []
            for p, q in ((a, b), (b, c), (c, a)):
                if (p[2] - lv) * (q[2] - lv) < 0.0:
                    f = (lv - p[2]) / (q[2] - p[2])
                    hit.append((p[0] + f * (q[0] - p[0]), p[1] + f * (q[1] - p[1])))
            if len(hit) == 2:
                segs.append((hit[0], hit[1]))
        if segs:
            out.append((lv, _chain(segs)))
        lv += interval
        guard += 1
    return out


def profile(tin, path, step=10.0):
    """path = [(x,y)] -> [(estaca, dist_acum, x, y, z)]"""
    out = []
    acc = 0.0
    step = max(0.01, float(step))
    for i in range(len(path) - 1):
        a, b = path[i], path[i + 1]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 1e-9:
            continue
        n = max(1, int(L / step))
        for k in range(n + 1):
            f = k / n
            x, y = a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1])
            z = tin.elevation(x, y)
            if z is not None:
                out.append((acc + f * L, acc + f * L, x, y, z))
        acc += L
    return out


def cross_section(tin, center, direction_deg, width, step=2.0):
    a = math.radians(direction_deg + 90.0)
    ux, uy = math.cos(a), math.sin(a)
    out = []
    step = max(0.05, float(step))
    n = max(1, int(width / step))
    for k in range(-n, n + 1):
        off = k * step
        x, y = center[0] + ux * off, center[1] + uy * off
        z = tin.elevation(x, y)
        if z is not None:
            out.append((off, z))
    return out


def section_areas(samples, design_z):
    """Integra corte/aterro por trapezios, dividindo no cruzamento com o greide."""
    cut = fill = 0.0
    for (o1, z1), (o2, z2) in zip(samples, samples[1:]):
        d1, d2 = z1 - design_z, z2 - design_z
        w = o2 - o1
        if w <= 0:
            continue
        if d1 * d2 >= 0:
            area = (abs(d1) + abs(d2)) / 2.0 * w
            if (d1 if d1 != 0 else d2) >= 0:
                cut += area
            else:
                fill += area
        else:
            f = d1 / (d1 - d2)
            w1, w2 = w * f, w * (1 - f)
            a1 = abs(d1) / 2.0 * w1
            a2 = abs(d2) / 2.0 * w2
            if d1 > 0:
                cut += a1
                fill += a2
            else:
                fill += a1
                cut += a2
    return cut, fill


def volume_sections(sections):
    """sections = [(estaca, cut_area, fill_area)] -> medias das areas."""
    vc = vf = 0.0
    rows = []
    for (s1, c1, f1), (s2, c2, f2) in zip(sections, sections[1:]):
        d = s2 - s1
        if d <= 0:
            continue
        mc, mf = (c1 + c2) / 2.0 * d, (f1 + f2) / 2.0 * d
        vc += mc
        vf += mf
        rows.append((s1, s2, d, mc, mf))
    return {"corte": vc, "aterro": vf, "saldo": vc - vf, "trechos": rows}


def volume_platform(tin, boundary, platform_z, step=10.0):
    from model.area_ops import area_gauss
    from model.hatch import point_in_polygon
    b = tin.bounds()
    boundary = [(float(q[0]), float(q[1])) for q in boundary]
    if b is None or len(boundary) < 3:
        return {"corte": 0.0, "aterro": 0.0, "saldo": 0.0, "area": 0.0, "celulas": 0}
    step = max(0.1, float(step))
    cell = step * step
    cut = fill = 0.0
    count = 0
    x = b[0] + step / 2.0
    guard = 0
    while x < b[2] and guard < 400000:
        y = b[1] + step / 2.0
        while y < b[3] and guard < 400000:
            guard += 1
            if point_in_polygon((x, y), boundary):
                z = tin.elevation(x, y)
                if z is not None:
                    d = z - platform_z
                    if d > 0:
                        cut += d * cell
                    else:
                        fill += -d * cell
                    count += 1
            y += step
        x += step
    return {"corte": cut, "aterro": fill, "saldo": cut - fill,
            "area": abs(area_gauss(boundary)), "celulas": count}
