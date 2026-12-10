"""Geometria 2D pura (sem Qt)."""
from __future__ import annotations

import math

Point = tuple[float, float]


def cross(ax, ay, bx, by):
    return ax * by - ay * bx


def seg_intersect(p1, p2, p3, p4):
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4
    d1x, d1y = x2 - x1, y2 - y1
    d2x, d2y = x4 - x3, y4 - y3
    den = cross(d1x, d1y, d2x, d2y)
    if abs(den) < 1e-12:
        return None
    t = cross(x3 - x1, y3 - y1, d2x, d2y) / den
    u = cross(x3 - x1, y3 - y1, d1x, d1y) / den
    if -1e-9 <= t <= 1 + 1e-9 and -1e-9 <= u <= 1 + 1e-9:
        return (x1 + t * d1x, y1 + t * d1y), t, u
    return None


def line_intersect(l1, l2):
    (x1, y1), (x2, y2) = l1
    (x3, y3), (x4, y4) = l2
    d1x, d1y = x2 - x1, y2 - y1
    d2x, d2y = x4 - x3, y4 - y3
    den = cross(d1x, d1y, d2x, d2y)
    if abs(den) < 1e-12:
        return None
    t = cross(x3 - x1, y3 - y1, d2x, d2y) / den
    return (x1 + t * d1x, y1 + t * d1y)


def seg_distance(p, a, b):
    ax, ay = a
    bx, by = b
    px, py = p
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    if l2 <= 1e-18:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def circle_from_3pts(p1, p2, p3):
    (x1, y1), (x2, y2), (x3, y3) = p1, p2, p3
    d = 2.0 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
    if abs(d) < 1e-12:
        return None
    s1, s2, s3 = x1 * x1 + y1 * y1, x2 * x2 + y2 * y2, x3 * x3 + y3 * y3
    ux = (s1 * (y2 - y3) + s2 * (y3 - y1) + s3 * (y1 - y2)) / d
    uy = (s1 * (x3 - x2) + s2 * (x1 - x3) + s3 * (x2 - x1)) / d
    return ux, uy, math.hypot(x1 - ux, y1 - uy)


def reflect_point(p, a, b):
    ax, ay = a
    bx, by = b
    px, py = p
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    if l2 <= 1e-18:
        return p
    t = ((px - ax) * dx + (py - ay) * dy) / l2
    return 2.0 * (ax + t * dx) - px, 2.0 * (ay + t * dy) - py


def polyline_params(pts):
    s = [0.0]
    for a, b in zip(pts, pts[1:]):
        s.append(s[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    return s


def point_at(pts, params, target):
    if target <= 0:
        return pts[0]
    if target >= params[-1]:
        return pts[-1]
    for i in range(len(pts) - 1):
        if params[i] <= target <= params[i + 1]:
            seg = params[i + 1] - params[i]
            if seg <= 1e-12:
                return pts[i]
            t = (target - params[i]) / seg
            ax, ay = pts[i]
            bx, by = pts[i + 1]
            return ax + t * (bx - ax), ay + t * (by - ay)
    return pts[-1]


def nearest_param(pts, params, p):
    best_s, best_d = 0.0, float("inf")
    for i in range(len(pts) - 1):
        ax, ay = pts[i]
        bx, by = pts[i + 1]
        px, py = p
        dx, dy = bx - ax, by - ay
        l2 = dx * dx + dy * dy
        t = 0.0 if l2 <= 1e-18 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
        d = math.hypot(px - (ax + t * dx), py - (ay + t * dy))
        if d < best_d:
            best_d, best_s = d, params[i] + t * math.hypot(dx, dy)
    return best_s


def seg_normal(p1, p2, side):
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    L = math.hypot(dx, dy)
    if L < 1e-18:
        return 0.0, 0.0
    n1 = (-dy / L, dx / L)
    mx, my = (p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0
    if n1[0] * (side[0] - mx) + n1[1] * (side[1] - my) >= 0:
        return n1
    return dy / L, -dx / L


def arc_data(p1, p2, p3):
    c = circle_from_3pts(p1, p2, p3)
    if c is None:
        return None
    cx, cy, r = c
    a1 = math.degrees(math.atan2(p1[1] - cy, p1[0] - cx))
    a2 = math.degrees(math.atan2(p2[1] - cy, p2[0] - cx))
    a3 = math.degrees(math.atan2(p3[1] - cy, p3[0] - cx))
    span_ccw = (a3 - a1) % 360.0
    t2 = (a2 - a1) % 360.0
    if span_ccw <= 1e-9:
        span = 360.0
    elif 0.0 < t2 < span_ccw:
        span = span_ccw
    else:
        span = span_ccw - 360.0
    return (cx, cy), r, a1, span


def arc_samples(p1, p2, p3, n: int = 32):
    data = arc_data(p1, p2, p3)
    if data is None:
        return [p1, p3]
    (cx, cy), r, a1, span = data
    out = []
    for i in range(n + 1):
        ang = math.radians(a1 + span * i / n)
        out.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return out
