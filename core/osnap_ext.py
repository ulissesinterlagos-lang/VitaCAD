# -*- coding: utf-8 -*-
"""VitaCAD - provider de OSNAP completo (ponto final, medio, centro, no, quadrante, intersecao, insercao,
perpendicular, tangente, mais proximo). Geometria pura (sem Qt); o ponto/hit sao injetados.

Intersecao/mais proximo/perpendicular/tangente so olham objetos que passam dentro da abertura do cursor e respeitam
um orcamento de tempo (padrao 10 ms) para nao travar o mouse em desenhos grandes. Arcos e cotas sao tratados pelos
segmentos amostrados do modelo (aproximado).
"""
from __future__ import annotations

import math
import time

PRIORITY = {"intersection": 0, "endpoint": 1, "midpoint": 2, "center": 3, "node": 3, "insertion": 3,
            "quadrant": 4, "perpendicular": 5, "tangent": 5, "nearest": 7}
EPS = 1e-9
MAX_NEAR_SEGS = 80


def closest_on_segment(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L2 = dx * dx + dy * dy
    if L2 < EPS:
        return a, 0.0
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2))
    return (a[0] + t * dx, a[1] + t * dy), t


def foot_on_segment(p, a, b):
    """Pe da perpendicular de p sobre o segmento ab, apenas se cair DENTRO do segmento."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    L2 = dx * dx + dy * dy
    if L2 < EPS:
        return None
    t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2
    if t < -1e-9 or t > 1 + 1e-9:
        return None
    return (a[0] + t * dx, a[1] + t * dy)


def seg_intersection(a, b, c, d):
    d1 = (b[0] - a[0], b[1] - a[1])
    d2 = (d[0] - c[0], d[1] - c[1])
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) < EPS:
        return None
    t = ((c[0] - a[0]) * d2[1] - (c[1] - a[1]) * d2[0]) / den
    u = ((c[0] - a[0]) * d1[1] - (c[1] - a[1]) * d1[0]) / den
    if -1e-9 <= t <= 1 + 1e-9 and -1e-9 <= u <= 1 + 1e-9:
        return (a[0] + t * d1[0], a[1] + t * d1[1])
    return None


def seg_circle(a, b, c, r):
    dx, dy = b[0] - a[0], b[1] - a[1]
    fx, fy = a[0] - c[0], a[1] - c[1]
    A = dx * dx + dy * dy
    if A < EPS:
        return []
    B = 2 * (fx * dx + fy * dy)
    C = fx * fx + fy * fy - r * r
    disc = B * B - 4 * A * C
    if disc < 0:
        return []
    s = math.sqrt(disc)
    out = []
    for t in sorted({(-B - s) / (2 * A), (-B + s) / (2 * A)}):
        if -1e-9 <= t <= 1 + 1e-9:
            out.append((a[0] + t * dx, a[1] + t * dy))
    return out


def circle_circle(c1, r1, c2, r2):
    d = math.hypot(c2[0] - c1[0], c2[1] - c1[1])
    if d < EPS or d > r1 + r2 + 1e-9 or d < abs(r1 - r2) - 1e-9:
        return []
    a = (r1 * r1 - r2 * r2 + d * d) / (2 * d)
    h2 = r1 * r1 - a * a
    h = math.sqrt(h2) if h2 > 0 else 0.0
    mx, my = c1[0] + a * (c2[0] - c1[0]) / d, c1[1] + a * (c2[1] - c1[1]) / d
    ox, oy = -(c2[1] - c1[1]) / d * h, (c2[0] - c1[0]) / d * h
    pts = [(mx + ox, my + oy)]
    if h > 1e-9:
        pts.append((mx - ox, my - oy))
    return pts


def circle_nearest(q, c, r):
    d = math.hypot(q[0] - c[0], q[1] - c[1])
    if d < EPS:
        return None
    return (c[0] + r * (q[0] - c[0]) / d, c[1] + r * (q[1] - c[1]) / d)


def circle_tangents(base, c, r):
    d = math.hypot(base[0] - c[0], base[1] - c[1])
    if d <= r + 1e-9:
        return []
    ang = math.atan2(base[1] - c[1], base[0] - c[0])
    off = math.acos(r / d)
    return [(c[0] + r * math.cos(ang + s * off), c[1] + r * math.sin(ang + s * off)) for s in (1, -1)]


def _bbox_near(model, e, px, py, R):
    try:
        x0, y0, x1, y1 = model.bbox(e)
    except Exception:                                    # noqa: BLE001
        return True
    return not (px < x0 - R or px > x1 + R or py < y0 - R or py > y1 + R)


def find_snaps(model, modes, px, py, radius, base=None, budget_s=0.010, clock=time.perf_counter):
    """Lista de (kind, x, y, entity_id) a menos de `radius` de (px, py). `base` = (x, y) do ultimo ponto ou None."""
    modes = set(modes)
    if not modes:
        return []
    R = float(radius)
    t_end = clock() + budget_s
    out = []
    segs, circles = [], []
    basic = modes & {"endpoint", "midpoint", "center", "quadrant"}
    geo = modes & {"intersection", "nearest", "perpendicular", "tangent"}
    for eid, e in list(model.entities.items()):
        if hasattr(model, "is_visible") and not model.is_visible(e):
            continue
        if not _bbox_near(model, e, px, py, R):
            continue
        if basic:
            for kind, (x, y) in model.snap_points(e):
                if kind in basic and math.hypot(x - px, y - py) <= R:
                    out.append((kind, x, y, eid))
        if "insertion" in modes and e.kind == "insert" and e.points:
            x, y = e.points[0]
            if math.hypot(x - px, y - py) <= R:
                out.append(("insertion", x, y, eid))
        if "node" in modes and e.kind == "point" and e.points:
            x, y = e.points[0]
            if math.hypot(x - px, y - py) <= R:
                out.append(("node", x, y, eid))
        if geo and e.kind not in ("hatch", "text") and clock() < t_end:
            if e.kind == "circle":
                (cx, cy), r = e.points[0], e.radius
                if abs(math.hypot(px - cx, py - cy) - r) <= R:
                    circles.append(((cx, cy), r, eid))
            elif len(segs) < MAX_NEAR_SEGS:
                for a, b in model.segments(e):
                    q, _t = closest_on_segment((px, py), a, b)
                    if math.hypot(q[0] - px, q[1] - py) <= R:
                        segs.append((a, b, eid))
                        if len(segs) >= MAX_NEAR_SEGS:
                            break
    if "node" in modes:
        for p in getattr(model, "survey_points", {}).values():
            if math.hypot(p.x - px, p.y - py) <= R:
                out.append(("node", p.x, p.y, None))
    cur = (px, py)

    def add(kind, pt, eid):
        if pt is not None and math.hypot(pt[0] - px, pt[1] - py) <= R:
            out.append((kind, pt[0], pt[1], eid))

    if "nearest" in modes:
        for a, b, eid in segs:
            add("nearest", closest_on_segment(cur, a, b)[0], eid)
        for c, r, eid in circles:
            add("nearest", circle_nearest(cur, c, r), eid)
    if "perpendicular" in modes and base is not None:
        for a, b, eid in segs:
            add("perpendicular", foot_on_segment(base, a, b), eid)
        for c, r, eid in circles:
            q = circle_nearest(base, c, r)
            if q is not None:
                add("perpendicular", q, eid)
                add("perpendicular", (2 * c[0] - q[0], 2 * c[1] - q[1]), eid)
    if "tangent" in modes and base is not None:
        for c, r, eid in circles:
            for q in circle_tangents(base, c, r):
                add("tangent", q, eid)
    if "intersection" in modes:
        for i in range(len(segs)):
            a, b, e1 = segs[i]
            for j in range(i + 1, len(segs)):
                c, d, e2 = segs[j]
                if e1 == e2 and (a == c or a == d or b == c or b == d):
                    continue                                   # vertice comum da mesma polilinha
                add("intersection", seg_intersection(a, b, c, d), e1)
            for cc, r, e2 in circles:
                for q in seg_circle(a, b, cc, r):
                    add("intersection", q, e1)
        for i in range(len(circles)):
            for j in range(i + 1, len(circles)):
                for q in circle_circle(circles[i][0], circles[i][1], circles[j][0], circles[j][1]):
                    add("intersection", q, circles[i][2])
    return out


def pick_best(cands, px, py):
    best, best_key = None, None
    for kind, x, y, eid in cands:
        key = (PRIORITY.get(kind, 9), math.hypot(x - px, y - py))
        if best_key is None or key < best_key:
            best_key, best = key, (kind, x, y, eid)
    return best


def make_provider(model, state, hit_factory, point_factory, budget_s=0.010):
    """Provider compativel com CADViewport.set_osnap_provider: f(QPointF, radius) -> hit|None."""
    def provider(pos, radius):
        if not state.osnap:
            return None
        px, py = pos.x(), pos.y()
        bp = getattr(state, "base_point", None)
        base = (bp.x(), bp.y()) if bp is not None else None
        best = pick_best(find_snaps(model, state.osnap_modes, px, py, radius, base, budget_s), px, py)
        if best is None:
            return None
        kind, x, y, eid = best
        return hit_factory(kind, point_factory(x, y), eid)
    return provider
