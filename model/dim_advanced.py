"""VitaCAD FASE 4 - cotas angular, ordenada, continua e de base (baseline).

As cotas avancadas sao materializadas com kinds ja suportados pelo adapter
(line / arc / text / dimension), portanto nenhum renderizador precisa mudar.
"""
from __future__ import annotations

import math


def _ang(vertex, p):
    return math.degrees(math.atan2(p[1] - vertex[1], p[0] - vertex[0])) % 360.0


def angular_elements(vertex, p1, p2, radius):
    """Arco de cota angular entre as semirretas vertex->p1 e vertex->p2."""
    a1, a2 = _ang(vertex, p1), _ang(vertex, p2)
    sweep = (a2 - a1) % 360.0
    if sweep > 180.0:
        sweep -= 360.0
    R = max(1e-6, float(radius))
    n = max(8, int(abs(sweep) / 3.0) + 2)
    arc = []
    for i in range(n + 1):
        a = math.radians(a1 + sweep * i / n)
        arc.append((vertex[0] + R * math.cos(a), vertex[1] + R * math.sin(a)))
    mid = math.radians(a1 + sweep / 2.0)
    tp = (vertex[0] + (R * 1.12) * math.cos(mid), vertex[1] + (R * 1.12) * math.sin(mid))
    rot = math.degrees(mid) + 90.0
    while rot > 90.0:
        rot -= 180.0
    while rot <= -90.0:
        rot += 180.0
    return {"arc": arc, "text_pos": tp, "text": f"{abs(sweep):.2f}",
            "rotation": rot, "value": abs(sweep),
            "ext1": [vertex, p1], "ext2": [vertex, p2], "radius": R}


def ordinate_elements(base, point, axis="X", leader=10.0, elbow=4.0):
    """Cota ordenada (datum): distancia X ou Y a partir da origem base."""
    ax = str(axis).upper()
    val = (point[0] - base[0]) if ax == "X" else (point[1] - base[1])
    if ax == "X":
        p_mid = (point[0], point[1] + leader)
        p_end = (point[0] + elbow, point[1] + leader)
        rot = 90.0
    else:
        p_mid = (point[0] + leader, point[1])
        p_end = (point[0] + leader, point[1] + elbow)
        rot = 0.0
    return {"leader": [point, p_mid, p_end], "text_pos": p_end,
            "text": f"{val:.2f}", "rotation": rot, "value": val, "axis": ax}


def continue_chain(points, offset, kind="horizontal"):
    """Cadeia continua: cada par consecutivo, linha de cota no mesmo offset."""
    out = []
    for a, b in zip(points, points[1:]):
        if kind == "vertical":
            q = (max(a[0], b[0]) + offset, (a[1] + b[1]) / 2.0)
            val = abs(b[1] - a[1])
        else:
            q = ((a[0] + b[0]) / 2.0, max(a[1], b[1]) + offset)
            val = abs(b[0] - a[0])
        out.append({"kind": kind, "p1": a, "p2": b, "q": q, "value": val})
    return out


def baseline_stack(origin, points, base_offset, step, kind="horizontal"):
    """Cotas de base: todas partindo da mesma origem, empilhadas."""
    out = []
    for i, p in enumerate(points):
        off = base_offset + i * step
        if kind == "vertical":
            q = (max(origin[0], p[0]) + off, (origin[1] + p[1]) / 2.0)
            val = abs(p[1] - origin[1])
        else:
            q = ((origin[0] + p[0]) / 2.0, max(origin[1], p[1]) + off)
            val = abs(p[0] - origin[0])
        out.append({"kind": kind, "p1": origin, "p2": p, "q": q, "value": val})
    return out


def dim_report(rows, title="COTAS"):
    L = [title, "=" * len(title), "", "Tipo,P1_E,P1_N,P2_E,P2_N,Valor"]
    for r in rows:
        L.append(str(r.get("kind", "angular")) + ","
                 + f"{r['p1'][0]:.3f},{r['p1'][1]:.3f},"
                 + f"{r['p2'][0]:.3f},{r['p2'][1]:.3f},"
                 + f"{r['value']:.4f}")
    return chr(10).join(L) + chr(10)
