"""Cotas decompostas em primitivas (linha / poligono / texto)."""
from __future__ import annotations

import math
from dataclasses import dataclass, field


@dataclass
class Prim:
    kind: str
    points: list = field(default_factory=list)
    text: str = ""
    height: float = 5.0
    rotation: float = 0.0
    align: str = "left"


def _unit(dx, dy):
    L = math.hypot(dx, dy)
    return (dx / L, dy / L) if L > 1e-12 else (1.0, 0.0)


def _norm_rot(rot):
    while rot > 90.0:
        rot -= 180.0
    while rot <= -90.0:
        rot += 180.0
    return rot


def _arrow(tip, u, length, width):
    ux, uy = u
    bx, by = tip[0] - ux * length, tip[1] - uy * length
    nx, ny = -uy, ux
    return Prim("poly", [tip, (bx + nx * width / 2, by + ny * width / 2),
                         (bx - nx * width / 2, by - ny * width / 2)])


def _text_prim(mid, rot, text, h, gap):
    rad = math.radians(rot)
    vx, vy = math.sin(rad), -math.cos(rad)
    return Prim("text", [(mid[0] - vx * (gap + h), mid[1] - vy * (gap + h))],
                text=text, height=h, rotation=rot, align="center")


def primitives(e):
    h = max(1e-6, e.height)
    al, aw, gap = h * 0.9, h * 0.35, h * 0.35
    out = []
    k = e.dim_kind
    if k in ("aligned", "horizontal", "vertical"):
        if len(e.points) < 3:
            return out
        p1, p2, q = e.points[0], e.points[1], e.points[2]
        if k == "aligned":
            ux, uy = _unit(p2[0] - p1[0], p2[1] - p1[1])
            nx, ny = -uy, ux
            off = (q[0] - p1[0]) * nx + (q[1] - p1[1]) * ny
            d1 = (p1[0] + nx * off, p1[1] + ny * off)
            d2 = (p2[0] + nx * off, p2[1] + ny * off)
        elif k == "horizontal":
            d1, d2 = (p1[0], q[1]), (p2[0], q[1])
            ux, uy = (1.0 if d2[0] >= d1[0] else -1.0), 0.0
            nx, ny = 0.0, (1.0 if q[1] >= p1[1] else -1.0)
        else:
            d1, d2 = (q[0], p1[1]), (q[0], p2[1])
            ux, uy = 0.0, (1.0 if d2[1] >= d1[1] else -1.0)
            nx, ny = (1.0 if q[0] >= p1[0] else -1.0), 0.0
        out.append(Prim("line", [p1, (d1[0] + nx * gap, d1[1] + ny * gap)]))
        out.append(Prim("line", [p2, (d2[0] + nx * gap, d2[1] + ny * gap)]))
        out.append(Prim("line", [d1, d2]))
        out.append(_arrow(d1, (-ux, -uy), al, aw))
        out.append(_arrow(d2, (ux, uy), al, aw))
        mid = ((d1[0] + d2[0]) / 2.0, (d1[1] + d2[1]) / 2.0)
        out.append(_text_prim(mid, _norm_rot(math.degrees(math.atan2(uy, ux))), e.text, h, gap))
        return out
    if k in ("radius", "diameter"):
        if len(e.points) < 2:
            return out
        c, p = e.points[0], e.points[1]
        ux, uy = _unit(p[0] - c[0], p[1] - c[1])
        r = e.radius
        tip = (c[0] + ux * r, c[1] + uy * r)
        if k == "radius":
            out.append(Prim("line", [c, tip]))
            out.append(_arrow(tip, (ux, uy), al, aw))
            mid = ((c[0] + tip[0]) / 2.0, (c[1] + tip[1]) / 2.0)
        else:
            other = (c[0] - ux * r, c[1] - uy * r)
            out.append(Prim("line", [other, tip]))
            out.append(_arrow(tip, (ux, uy), al, aw))
            out.append(_arrow(other, (-ux, -uy), al, aw))
            mid = c
        out.append(_text_prim(mid, _norm_rot(math.degrees(math.atan2(uy, ux))), e.text, h, gap))
    return out
