# -*- coding: utf-8 -*-
"""VitaCAD - formas do "fantasma" de comando (linha elastica, retangulo, circulo, regua...). Sem Qt.

Entrada: comando, passo, pontos ja clicados, cursor e ponto-base (tuplas (x, y) em unidades do desenho).
Saida: lista de primitivas desenhadas no primeiro plano da vista (nao viram entidades do desenho):
  ("line", a, b, estilo) | ("poly", [pts], estilo) | ("rect", a, b, estilo) | ("circle", c, r, estilo)
  ("label", (x, y), texto)         estilo: "rubber" (tracejado de destaque), "fixed" (solido), "aux" (pontilhado)
Retorna None quando o comando nao e tratado aqui (o gerenciador usa o fantasma antigo).
"""
from __future__ import annotations

import math

from model import geom

HANDLED = {"LINE", "PLINE", "ARC", "CIRCLE", "RECTANG", "ZOOM", "DIST", "MOVE", "COPY", "ROTATE", "MIRROR"}


def _fmt(v):
    return ("%.3f" % v).rstrip("0").rstrip(".") if abs(v) < 1e7 else "%.0f" % v


def _ang(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 360.0


def shapes(cmd, step, pts, cur, base=None):
    if cmd not in HANDLED or cur is None:
        return None
    pts = list(pts or ())
    if cmd == "LINE":
        return [("line", pts[-1], cur, "rubber")] if pts else []
    if cmd == "PLINE":
        if not pts:
            return []
        out = [("poly", pts, "fixed")] if len(pts) > 1 else []
        out.append(("line", pts[-1], cur, "rubber"))
        return out
    if cmd == "ARC":
        if not pts:
            return []
        if len(pts) == 1:
            return [("line", pts[0], cur, "rubber")]
        try:
            s = geom.arc_samples(pts[-2], pts[-1], cur, 48)
        except (ValueError, ZeroDivisionError):
            s = None
        out = [("line", pts[-2], pts[-1], "aux")]
        out.append(("poly", list(s), "rubber") if s else ("line", pts[-1], cur, "rubber"))
        return out
    if cmd == "CIRCLE":
        if step != 1 or not pts:
            return []
        c = pts[0]
        r = math.hypot(cur[0] - c[0], cur[1] - c[1])
        return [("circle", c, r, "rubber"), ("line", c, cur, "aux"), ("label", cur, "R = " + _fmt(r))]
    if cmd in ("RECTANG", "ZOOM"):
        if step != 1 or not pts:
            return []
        a = pts[0]
        out = [("rect", a, cur, "rubber")]
        if cmd == "RECTANG":
            out.append(("label", cur, "%s x %s" % (_fmt(abs(cur[0] - a[0])), _fmt(abs(cur[1] - a[1])))))
        return out
    if cmd == "DIST":
        if step != 1 or not pts:
            return []
        a = pts[0]
        dx, dy = cur[0] - a[0], cur[1] - a[1]
        return [("line", a, cur, "rubber"),
                ("label", cur, "d = %s   \u2220 %s\u00b0   \u0394x %s  \u0394y %s" % (
                    _fmt(math.hypot(dx, dy)), _fmt(_ang(a, cur)), _fmt(dx), _fmt(dy)))]
    if cmd in ("MOVE", "COPY"):
        if step != 2 or base is None:
            return []
        return [("line", base, cur, "rubber"), ("label", cur, "\u0394 = %s, %s" % (_fmt(cur[0] - base[0]), _fmt(cur[1] - base[1])))]
    if cmd == "ROTATE":
        if step != 2 or base is None:
            return []
        return [("line", base, cur, "rubber"), ("label", cur, "\u2220 " + _fmt(_ang(base, cur)) + "\u00b0")]
    if cmd == "MIRROR":
        if step < 1 or base is None:
            return []
        return [("line", base, cur, "rubber")]
    return None


def bounds(prims):
    """Retangulo (x0, y0, x1, y1) que contem as primitivas (para repintura localizada) ou None."""
    xs, ys = [], []
    for p in prims:
        k = p[0]
        if k == "line" or k == "rect":
            xs += [p[1][0], p[2][0]]
            ys += [p[1][1], p[2][1]]
        elif k == "poly":
            xs += [q[0] for q in p[1]]
            ys += [q[1] for q in p[1]]
        elif k == "circle":
            xs += [p[1][0] - p[2], p[1][0] + p[2]]
            ys += [p[1][1] - p[2], p[1][1] + p[2]]
        elif k == "label":
            xs.append(p[1][0])
            ys.append(p[1][1])
    return (min(xs), min(ys), max(xs), max(ys)) if xs else None
