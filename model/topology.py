"""VitaCAD LEGAL - topologia de poligonos: sobreposicao, lacunas, coincidencia,
desmembramento/remembramento. Sem Qt.

AVISO TECNICO: areas de sobreposicao/lacuna sao obtidas por integracao numerica
(passo configuravel). Intersecao de segmentos e contencao sao exatas. Para laudo
definitivo use passo fino e confira o erro estimado informado no relatorio."""
from __future__ import annotations

import math
from dataclasses import dataclass, field


def area(pts):
    n = len(pts)
    if n < 3:
        return 0.0
    s = 0.0
    for i in range(n):
        x1, y1 = pts[i][0], pts[i][1]
        x2, y2 = pts[(i + 1) % n][0], pts[(i + 1) % n][1]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2.0


def bbox(pts):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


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


def _cross(ax, ay, bx, by):
    return ax * by - ay * bx


def seg_hit(p1, p2, p3, p4):
    x1, y1 = p1[0], p1[1]
    x2, y2 = p2[0], p2[1]
    x3, y3 = p3[0], p3[1]
    x4, y4 = p4[0], p4[1]
    d1x, d1y = x2 - x1, y2 - y1
    d2x, d2y = x4 - x3, y4 - y3
    den = _cross(d1x, d1y, d2x, d2y)
    if abs(den) < 1e-12:
        return None
    t = _cross(x3 - x1, y3 - y1, d2x, d2y) / den
    u = _cross(x3 - x1, y3 - y1, d1x, d1y) / den
    if -1e-9 <= t <= 1 + 1e-9 and -1e-9 <= u <= 1 + 1e-9:
        return (x1 + t * d1x, y1 + t * d1y)
    return None


def edges(poly):
    n = len(poly)
    return [(poly[i], poly[(i + 1) % n]) for i in range(n)]


def boundary_crossings(a, b):
    hits = []
    for p1, p2 in edges(a):
        for p3, p4 in edges(b):
            h = seg_hit(p1, p2, p3, p4)
            if h is not None:
                hits.append(h)
    return hits


def is_convex(poly):
    n = len(poly)
    if n < 4:
        return True
    sign = 0
    for i in range(n):
        ax, ay = poly[i][0], poly[i][1]
        bx, by = poly[(i + 1) % n][0], poly[(i + 1) % n][1]
        cx, cy = poly[(i + 2) % n][0], poly[(i + 2) % n][1]
        cr = _cross(bx - ax, by - ay, cx - bx, cy - by)
        if abs(cr) < 1e-9:
            continue
        s = 1 if cr > 0 else -1
        if sign == 0:
            sign = s
        elif s != sign:
            return False
    return True


def clip_convex(subject, clipper):
    """Sutherland-Hodgman: clipper deve ser convexo (CCW)."""
    out = list(subject)
    cl = list(clipper)
    if area(cl) < 1e-12:
        return []
    if _signed(cl) < 0:
        cl.reverse()
    for p3, p4 in edges(cl):
        if not out:
            break
        inp = out
        out = []
        for i in range(len(inp)):
            cur = inp[i]
            prv = inp[i - 1]
            sc = _cross(p4[0] - p3[0], p4[1] - p3[1], cur[0] - p3[0], cur[1] - p3[1])
            sp = _cross(p4[0] - p3[0], p4[1] - p3[1], prv[0] - p3[0], prv[1] - p3[1])
            if sc >= -1e-12:
                if sp < -1e-12:
                    h = seg_hit(prv, cur, p3, p4)
                    if h:
                        out.append(h)
                out.append(cur)
            elif sp >= -1e-12:
                h = seg_hit(prv, cur, p3, p4)
                if h:
                    out.append(h)
    return out


def _signed(pts):
    s = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i][0], pts[i][1]
        x2, y2 = pts[(i + 1) % n][0], pts[(i + 1) % n][1]
        s += x1 * y2 - x2 * y1
    return s / 2.0


@dataclass
class OverlapResult:
    intersects: bool = False
    area: float = 0.0
    method: str = ""
    step: float = 0.0
    err_est: float = 0.0
    crossings: list = field(default_factory=list)
    contained_a_in_b: bool = False
    contained_b_in_a: bool = False
    polygon: list = field(default_factory=list)


def overlap(a, b, step=None, max_cells=400000):
    r = OverlapResult()
    if len(a) < 3 or len(b) < 3:
        return r
    r.crossings = boundary_crossings(a, b)
    r.contained_a_in_b = all(inside(p, b) for p in a)
    r.contained_b_in_a = all(inside(p, a) for p in b)
    r.intersects = bool(r.crossings) or r.contained_a_in_b or r.contained_b_in_a
    if not r.intersects:
        r.method = "sem intersecao"
        return r
    if r.contained_a_in_b:
        r.area, r.method, r.polygon = area(a), "exata (A contida em B)", list(a)
        return r
    if r.contained_b_in_a:
        r.area, r.method, r.polygon = area(b), "exata (B contida em A)", list(b)
        return r
    if is_convex(b):
        poly = clip_convex(a, b)
        if len(poly) >= 3:
            r.area, r.method, r.polygon = area(poly), "exata (clip convexo)", poly
            return r
    if is_convex(a):
        poly = clip_convex(b, a)
        if len(poly) >= 3:
            r.area, r.method, r.polygon = area(poly), "exata (clip convexo)", poly
            return r
    ax0, ay0, ax1, ay1 = bbox(a)
    bx0, by0, bx1, by1 = bbox(b)
    x0, y0 = max(ax0, bx0), max(ay0, by0)
    x1, y1 = min(ax1, bx1), min(ay1, by1)
    if x1 <= x0 or y1 <= y0:
        return r
    if step is None:
        step = max((x1 - x0), (y1 - y0)) / 220.0
    step = max(1e-6, float(step))
    while ((x1 - x0) / step) * ((y1 - y0) / step) > max_cells:
        step *= 1.6
    cell = step * step
    total = 0.0
    perim_len = sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in edges(b))
    nx = int((x1 - x0) / step) + 1
    ny = int((y1 - y0) / step) + 1
    for i in range(nx):
        x = x0 + (i + 0.5) * step
        for j in range(ny):
            y = y0 + (j + 0.5) * step
            if inside((x, y), a) and inside((x, y), b):
                total += cell
    r.area = total
    r.method = "numerica (grid)"
    r.step = step
    r.err_est = perim_len * step
    r.polygon = []
    return r


def vertex_coincidence(a, b, tol=0.05):
    out = []
    for i, p in enumerate(a):
        for j, q in enumerate(b):
            if math.hypot(p[0] - q[0], p[1] - q[1]) <= tol:
                out.append((i, j, math.hypot(p[0] - q[0], p[1] - q[1])))
    return out


def gaps(mosaic, parcels, step=None, max_cells=400000):
    """Lacunas: area do mosaico nao coberta por nenhum poligono de parcela."""
    if len(mosaic) < 3:
        return {"area": 0.0, "cells": [], "step": 0.0}
    x0, y0, x1, y1 = bbox(mosaic)
    if step is None:
        step = max(x1 - x0, y1 - y0) / 200.0
    step = max(1e-6, float(step))
    while ((x1 - x0) / step) * ((y1 - y0) / step) > max_cells:
        step *= 1.6
    cell = step * step
    total = 0.0
    cells = []
    nx = int((x1 - x0) / step) + 1
    ny = int((y1 - y0) / step) + 1
    for i in range(nx):
        x = x0 + (i + 0.5) * step
        for j in range(ny):
            y = y0 + (j + 0.5) * step
            if not inside((x, y), mosaic):
                continue
            if not any(inside((x, y), p) for p in parcels if len(p) >= 3):
                total += cell
                if len(cells) < 4000:
                    cells.append((x, y))
    return {"area": total, "cells": cells, "step": step}


def check_subdivision(mother, parts, step=None, area_tol=0.01):
    am = area(mother)
    ap = [area(p) for p in parts]
    soma = sum(ap)
    inter = []
    for i in range(len(parts)):
        for j in range(i + 1, len(parts)):
            ov = overlap(parts[i], parts[j], step)
            if ov.intersects and ov.area > area_tol:
                inter.append((i, j, ov.area, ov.method))
    covered = 0.0
    falta = {"area": 0.0}
    sobra = 0.0
    if len(mother) >= 3:
        g = gaps(mother, parts, step)
        falta = {"area": g["area"], "step": g["step"]}
        for p in parts:
            ov = overlap(p, mother, step)
            covered += ov.area
        sobra = max(0.0, soma - covered)
    delta = soma - am
    return {"area_mae": am, "area_partes": ap, "soma_partes": soma,
            "delta_area": delta, "delta_rel": (delta / am) if am > 0 else 0.0,
            "ok_area": abs(delta) <= max(area_tol, am * 1e-5),
            "sobreposicoes_internas": inter, "lacuna": falta, "sobra": sobra,
            "veredicto": ("COMPATIVEL" if abs(delta) <= max(area_tol, am * 1e-5)
                          and not inter and falta["area"] <= max(area_tol, am * 1e-4)
                          else "DIVERGENTE")}
