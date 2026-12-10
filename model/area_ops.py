"""VitaCAD Topo - area, perimetro, centroide e divisao de gleba (sem Qt)."""
from __future__ import annotations

import math


def area_gauss(pts) -> float:
    n = len(pts)
    if n < 3:
        return 0.0
    s = 0.0
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return s / 2.0


def perimeter(pts, closed=True) -> float:
    if len(pts) < 2:
        return 0.0
    seq = list(pts) + ([pts[0]] if closed else [])
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(seq, seq[1:]))


def centroid(pts):
    a = area_gauss(pts)
    if abs(a) < 1e-12:
        n = max(1, len(pts))
        return sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n
    cx = cy = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        cr = x1 * y2 - x2 * y1
        cx += (x1 + x2) * cr
        cy += (y1 + y2) * cr
    return cx / (6.0 * a), cy / (6.0 * a)


def _clip(pts, nrm, t, keep_le=True):
    out = []
    m = len(pts)
    for i in range(m):
        a = pts[i]
        b = pts[(i + 1) % m]
        da = a[0] * nrm[0] + a[1] * nrm[1] - t
        db = b[0] * nrm[0] + b[1] * nrm[1] - t
        ina = (da <= 0.0) if keep_le else (da >= 0.0)
        inb = (db <= 0.0) if keep_le else (db >= 0.0)
        if ina:
            out.append(a)
        if ina != inb and abs(da - db) > 1e-15:
            f = da / (da - db)
            out.append((a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1])))
    return out


def cut_segment(pts, nrm, t):
    hits = []
    m = len(pts)
    for i in range(m):
        a = pts[i]
        b = pts[(i + 1) % m]
        da = a[0] * nrm[0] + a[1] * nrm[1] - t
        db = b[0] * nrm[0] + b[1] * nrm[1] - t
        if (da < 0 < db) or (db < 0 < da):
            f = da / (da - db)
            hits.append((a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1])))
    if len(hits) < 2:
        return None
    d = (-nrm[1], nrm[0])
    hits.sort(key=lambda p: p[0] * d[0] + p[1] * d[1])
    return hits[0], hits[-1]


def divide_by_normal(pts, target_area, normal_deg, iterations=80):
    """Divide por reta cuja NORMAL tem o azimute matematico normal_deg.

    Retorna (poligono_A, poligono_B, segmento_corte) com area(A) ~ target_area.
    """
    total = abs(area_gauss(pts))
    target = max(1e-9, min(float(target_area), total - 1e-9))
    a = math.radians(normal_deg)
    nrm = (math.cos(a), math.sin(a))
    proj = [p[0] * nrm[0] + p[1] * nrm[1] for p in pts]
    lo, hi = min(proj), max(proj)
    for _ in range(iterations):
        mid = (lo + hi) / 2.0
        area = abs(area_gauss(_clip(pts, nrm, mid, True)))
        if area < target:
            lo = mid
        else:
            hi = mid
    t = (lo + hi) / 2.0
    pa = _clip(pts, nrm, t, True)
    pb = _clip(pts, nrm, t, False)
    return pa, pb, cut_segment(pts, nrm, t)


def divide_parallel_to_side(pts, target_area, side_index=0):
    i = int(side_index) % max(1, len(pts))
    a = pts[i]
    b = pts[(i + 1) % len(pts)]
    d = math.atan2(b[1] - a[1], b[0] - a[0])
    normal_deg = math.degrees(d) + 90.0
    return divide_by_normal(pts, target_area, normal_deg)


def divide_by_direction(pts, target_area, line_direction_deg):
    return divide_by_normal(pts, target_area, float(line_direction_deg) + 90.0)


def divide_through_point(pts, target_area, pivot, iterations=80):
    """Reta de corte passando por pivot; busca o angulo por bissecao.

    Robusto para poligonos convexos; em concavos pode haver multiplas solucoes.
    """
    total = abs(area_gauss(pts))
    target = max(1e-9, min(float(target_area), total - 1e-9))
    lo, hi = 0.0, 180.0
    for _ in range(iterations):
        mid = (lo + hi) / 2.0
        a = math.radians(mid)
        nrm = (-math.sin(a), math.cos(a))
        t = pivot[0] * nrm[0] + pivot[1] * nrm[1]
        area = abs(area_gauss(_clip(pts, nrm, t, True)))
        if area > target:
            lo = mid
        else:
            hi = mid
    ang = (lo + hi) / 2.0
    a = math.radians(ang)
    nrm = (-math.sin(a), math.cos(a))
    t = pivot[0] * nrm[0] + pivot[1] * nrm[1]
    return _clip(pts, nrm, t, True), _clip(pts, nrm, t, False), cut_segment(pts, nrm, t)
