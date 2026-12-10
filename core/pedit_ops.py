# -*- coding: utf-8 -*-
"""VitaCAD - operacoes puras do PEDIT (sem Qt): converter, unir, fechar/abrir, inverter e editar vertices.

Polilinhas do VitaCAD sao listas de vertices retos (sem bulge/largura). Arcos sao convertidos por amostragem
(ARC_SEGMENTS segmentos): a forma fica aproximada - o comando avisa quando isso acontece.
"""
from __future__ import annotations

import math

ARC_SEGMENTS = 48
TOL_DEFAULT = 0.001
KINDS = ("line", "polyline", "arc")


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def clean(pts, eps=1e-12):
    """Remove vertices consecutivos coincidentes."""
    out = []
    for p in pts:
        p = (float(p[0]), float(p[1]))
        if not out or dist(out[-1], p) > eps:
            out.append(p)
    return out


def entity_points(model, e):
    """Vertices da entidade como polilinha, ou None se o tipo nao e suportado."""
    if e.kind in ("line", "polyline"):
        return [tuple(p) for p in e.points]
    if e.kind == "arc":
        return [tuple(p) for p in model.arc_points(e, ARC_SEGMENTS)]
    return None


def is_closed_entity(e):
    return e.kind == "polyline" and bool(e.closed)


def convert_in_place(model, e):
    """Line/arc -> polilinha na MESMA entidade (id, layer e cor preservados). Retorna texto de aviso ou ''."""
    if e.kind == "polyline":
        return ""
    pts = entity_points(model, e)
    if pts is None:
        raise ValueError("tipo nao suportado: " + e.kind)
    note = "arco aproximado por %d segmentos" % ARC_SEGMENTS if e.kind == "arc" else ""
    e.kind, e.points, e.closed, e.radius = "polyline", clean(pts), False, 0.0
    return note


def length(pts, closed=False):
    n = sum(dist(a, b) for a, b in zip(pts, pts[1:]))
    if closed and len(pts) > 2:
        n += dist(pts[-1], pts[0])
    return n


def area(pts):
    if len(pts) < 3:
        return 0.0
    s = 0.0
    for a, b in zip(pts, pts[1:] + pts[:1]):
        s += a[0] * b[1] - b[0] * a[1]
    return abs(s) / 2.0


def set_closed(pts, closed):
    """(pts, closed) com vertice final duplicado removido ao fechar."""
    pts = clean(pts)
    if closed and len(pts) > 2 and dist(pts[0], pts[-1]) < 1e-9:
        pts = pts[:-1]
    return pts, bool(closed) and len(pts) > 2


def reverse(pts):
    return list(reversed(pts))


def join_chain(base, cands, tol=TOL_DEFAULT):
    """Une a `base` (lista de pontos) as candidatas (lista de (id, pts)) cujos extremos tocam a cadeia (dist <= tol),
    repetidamente. Retorna (pontos, fechou, ids_usados)."""
    chain = clean(base)
    rest = [(i, clean(p)) for i, p in cands if len(clean(p)) >= 2]
    used = []
    progress = True
    while progress and rest:
        progress = False
        for k, (cid, cp) in enumerate(rest):
            if dist(chain[-1], cp[0]) <= tol:
                chain = chain + cp[1:]
            elif dist(chain[-1], cp[-1]) <= tol:
                chain = chain + list(reversed(cp))[1:]
            elif dist(chain[0], cp[-1]) <= tol:
                chain = cp[:-1] + chain
            elif dist(chain[0], cp[0]) <= tol:
                chain = list(reversed(cp))[:-1] + chain
            else:
                continue
            used.append(cid)
            del rest[k]
            progress = True
            break
    chain = clean(chain)
    closed = False
    if len(chain) >= 3 and dist(chain[0], chain[-1]) <= tol:
        chain = chain[:-1]
        closed = True
    return chain, closed, used


def nearest_vertex(pts, p, tol):
    best, bd = None, None
    for i, q in enumerate(pts):
        d = dist(q, p)
        if d <= tol and (bd is None or d < bd):
            best, bd = i, d
    return best


def nearest_segment(pts, p, closed=False):
    """Indice i do segmento (i -> i+1, com volta se fechada) mais proximo de p."""
    segs = list(zip(range(len(pts)), pts, pts[1:]))
    if closed and len(pts) > 2:
        segs.append((len(pts) - 1, pts[-1], pts[0]))
    best, bd = None, None
    for i, a, b in segs:
        d = _seg_dist(p, a, b)
        if bd is None or d < bd:
            best, bd = i, d
    return best


def _seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dy * dy
    if l2 <= 1e-18:
        return dist(p, a)
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l2))
    return dist(p, (a[0] + t * dx, a[1] + t * dy))


def insert_vertex(pts, closed, p):
    """Insere p no segmento mais proximo. Retorna (novos_pts, indice_inserido)."""
    i = nearest_segment(pts, p, closed)
    if i is None:
        return list(pts), None
    new = list(pts[:i + 1]) + [(float(p[0]), float(p[1]))] + list(pts[i + 1:])
    return new, i + 1


def delete_vertex(pts, closed, idx):
    """Remove o vertice idx; retorna novos pts ou None se ficaria com poucos vertices."""
    need = 3 if closed else 2
    if idx is None or not (0 <= idx < len(pts)) or len(pts) - 1 < need:
        return None
    return pts[:idx] + pts[idx + 1:]


def move_vertex(pts, idx, p):
    new = list(pts)
    new[idx] = (float(p[0]), float(p[1]))
    return new


def summary(pts, closed):
    s = "%d vertices | comprimento %.4f" % (len(pts), length(pts, closed))
    if closed:
        s += " | FECHADA | area %.4f" % area(pts)
    return s
