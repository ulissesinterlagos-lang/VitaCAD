"""Hachura por scanline (sem Qt)."""
from __future__ import annotations

import math

MAX_LINES = 4000


def hatch_lines(boundary, angle_deg: float = 45.0, spacing: float = 5.0):
    if len(boundary) < 3 or spacing <= 1e-9:
        return []
    a = math.radians(-angle_deg)
    ca, sa = math.cos(a), math.sin(a)
    rot = [(x * ca - y * sa, x * sa + y * ca) for x, y in boundary]
    ys = [p[1] for p in rot]
    y0, y1 = min(ys), max(ys)
    span = y1 - y0
    if span <= 1e-9:
        return []
    if span / spacing > MAX_LINES:
        spacing = span / MAX_LINES
    k0 = math.floor(y0 / spacing) + 1
    k1 = math.ceil(y1 / spacing) - 1
    edges = list(zip(rot, rot[1:] + rot[:1]))
    back = math.radians(angle_deg)
    cb, sb = math.cos(back), math.sin(back)
    out = []
    for k in range(k0, k1 + 1):
        y = k * spacing
        xs = []
        for (ax, ay), (bx, by) in edges:
            if (ay <= y < by) or (by <= y < ay):
                t = (y - ay) / (by - ay)
                xs.append(ax + t * (bx - ax))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            out.append(((xs[i] * cb - y * sb, xs[i] * sb + y * cb),
                        (xs[i + 1] * cb - y * sb, xs[i + 1] * sb + y * cb)))
    return out


def point_in_polygon(p, pts) -> bool:
    x, y = p
    inside = False
    n = len(pts)
    for i in range(n):
        ax, ay = pts[i][0], pts[i][1]
        bx, by = pts[(i + 1) % n][0], pts[(i + 1) % n][1]
        if (ay > y) != (by > y):
            if x < ax + (y - ay) * (bx - ax) / (by - ay):
                inside = not inside
    return inside


def circle_polygon(center, radius, n: int = 64):
    cx, cy = center
    return [(cx + radius * math.cos(2 * math.pi * i / n),
             cy + radius * math.sin(2 * math.pi * i / n)) for i in range(n)]
