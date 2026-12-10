# -*- coding: utf-8 -*-
"""VitaCAD - cota desenhada a partir de um DimStyle (terminadores, afastamentos, posicao do texto, fonte). Sem Qt.

styled_primitives(e, style) -> lista de StyledPrim (mesmo contrato de model.dimension.Prim: "line" | "poly" | "text",
com campos extras font/bold/italic/color/filled lidos por quem desenha) ou None para tipos de cota nao tratados aqui
(o chamador usa model.dimension.primitives). O texto vem de e.text (ja formatado por StyleBook.apply_to_entity).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from model.dimension import Prim

HANDLED = ("aligned", "horizontal", "vertical", "radius", "diameter")
DOT_SIDES = 14


@dataclass
class StyledPrim(Prim):
    font: str = ""
    bold: bool = False
    italic: bool = False
    color: str = "BYLAYER"
    filled: bool = True


def _unit(dx, dy):
    L = math.hypot(dx, dy)
    return (dx / L, dy / L) if L > 1e-12 else (1.0, 0.0)


def _norm_rot(rot):
    while rot > 90.0:
        rot -= 180.0
    while rot <= -90.0:
        rot += 180.0
    return rot


def terminator(kind, tip, u, size, color="BYLAYER"):
    """Primitivas do terminador com a ponta em `tip`; u = direcao para onde ele aponta (unitario)."""
    if kind == "none" or size <= 0:
        return []
    ux, uy = u
    nx, ny = -uy, ux
    if kind in ("closed", "open"):
        bx, by = tip[0] - ux * size, tip[1] - uy * size
        w = size / 6.0
        c1, c2 = (bx + nx * w, by + ny * w), (bx - nx * w, by - ny * w)
        if kind == "closed":
            return [StyledPrim("poly", [tip, c1, c2], color=color, filled=True)]
        return [StyledPrim("line", [tip, c1], color=color), StyledPrim("line", [tip, c2], color=color)]
    if kind == "tick":
        tx, ty = _unit(ux + nx, uy + ny)
        h = size / 2.0
        return [StyledPrim("line", [(tip[0] - tx * h, tip[1] - ty * h), (tip[0] + tx * h, tip[1] + ty * h)], color=color)]
    if kind == "dot":
        r = size / 2.0
        pts = [(tip[0] + r * math.cos(2 * math.pi * i / DOT_SIDES), tip[1] + r * math.sin(2 * math.pi * i / DOT_SIDES))
               for i in range(DOT_SIDES)]
        return [StyledPrim("poly", pts, color=color, filled=True)]
    return []


def _text(mid, rot, text, st, h, gap, off):
    rad = math.radians(rot)
    vx, vy = math.sin(rad), -math.cos(rad)
    return StyledPrim("text", [(mid[0] - vx * off, mid[1] - vy * off)], text=text, height=h, rotation=rot, align="center",
                      font=st.font, bold=st.text_bold, italic=st.text_italic,
                      color=st.text_color)


def _text_offset(st, h, gap):
    if st.text_placement == "centered":
        return h / 2.0
    if st.text_placement == "below":
        return -gap
    return gap + h


def styled_primitives(e, st):
    k = getattr(e, "dim_kind", "")
    if k not in HANDLED or e.kind != "dimension":
        return None
    sc = st.scale
    h = max(1e-6, st.text_height * sc)
    asz, off, over, gap = st.arrow_size * sc, st.ext_offset * sc, st.ext_overshoot * sc, st.gap * sc
    lc = st.line_color
    out = []
    if k in ("aligned", "horizontal", "vertical"):
        if len(e.points) < 3:
            return []
        p1, p2, q = e.points[0], e.points[1], e.points[2]
        if k == "aligned":
            ux, uy = _unit(p2[0] - p1[0], p2[1] - p1[1])
            nx, ny = -uy, ux
            o = (q[0] - p1[0]) * nx + (q[1] - p1[1]) * ny
            d1, d2 = (p1[0] + nx * o, p1[1] + ny * o), (p2[0] + nx * o, p2[1] + ny * o)
        elif k == "horizontal":
            d1, d2 = (p1[0], q[1]), (p2[0], q[1])
            ux, uy = (1.0 if d2[0] >= d1[0] else -1.0), 0.0
        else:
            d1, d2 = (q[0], p1[1]), (q[0], p2[1])
            ux, uy = 0.0, (1.0 if d2[1] >= d1[1] else -1.0)
        nxd, nyd = -uy, ux
        for i, (p, d) in enumerate(((p1, d1), (p2, d2))):
            if (st.suppress_ext1, st.suppress_ext2)[i]:
                continue
            vx, vy = d[0] - p[0], d[1] - p[1]
            dist = math.hypot(vx, vy)
            nx_, ny_ = (vx / dist, vy / dist) if dist > 1e-12 else (nxd, nyd)
            if dist > off:
                out.append(StyledPrim("line", [(p[0] + nx_ * off, p[1] + ny_ * off), (d[0] + nx_ * over, d[1] + ny_ * over)], color=lc))
        length = math.hypot(d2[0] - d1[0], d2[1] - d1[1])
        inside = length >= 2.2 * asz
        a1, a2 = st.arrow_first, st.arrow_second
        if inside:
            out.append(StyledPrim("line", [d1, d2], color=lc))
            out += terminator(a1, d1, (-ux, -uy), asz, lc)
            out += terminator(a2, d2, (ux, uy), asz, lc)
        else:
            stub = asz * 1.5
            out.append(StyledPrim("line", [(d1[0] - ux * stub, d1[1] - uy * stub), (d2[0] + ux * stub, d2[1] + uy * stub)], color=lc))
            out += terminator(a1, d1, (ux, uy), asz, lc)
            out += terminator(a2, d2, (-ux, -uy), asz, lc)
        mid = ((d1[0] + d2[0]) / 2.0, (d1[1] + d2[1]) / 2.0)
        out.append(_text(mid, _norm_rot(math.degrees(math.atan2(uy, ux))), e.text, st, h, gap, _text_offset(st, h, gap)))
        return out
    if len(e.points) < 2:
        return []
    c, p = e.points[0], e.points[1]
    ux, uy = _unit(p[0] - c[0], p[1] - c[1])
    r = e.radius
    tip = (c[0] + ux * r, c[1] + uy * r)
    if k == "radius":
        out.append(StyledPrim("line", [c, tip], color=lc))
        out += terminator(st.arrow_leader, tip, (ux, uy), asz, lc)
        mid = ((c[0] + tip[0]) / 2.0, (c[1] + tip[1]) / 2.0)
    else:
        other = (c[0] - ux * r, c[1] - uy * r)
        out.append(StyledPrim("line", [other, tip], color=lc))
        out += terminator(st.arrow_leader, tip, (ux, uy), asz, lc)
        out += terminator(st.arrow_leader, other, (-ux, -uy), asz, lc)
        mid = c
    out.append(_text(mid, _norm_rot(math.degrees(math.atan2(uy, ux))), e.text, st, h, gap, _text_offset(st, h, gap)))
    return out
