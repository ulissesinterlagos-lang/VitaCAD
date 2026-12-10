"""VitaCAD FASE 3 - intersecoes viarias: cruzamento, concordancia de cantos,
ilhas e caminho de giro simplificado."""
from __future__ import annotations

import math


def _unit(dx, dy):
    L = math.hypot(dx, dy)
    return (dx / L, dy / L) if L > 1e-12 else (0.0, 0.0)


def line_cross(a, b, c, d):
    """Intersecao das RETAS infinitas ab e cd -> (ponto, t, u) ou None."""
    d1 = (b[0] - a[0], b[1] - a[1])
    d2 = (d[0] - c[0], d[1] - c[1])
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) < 1e-12:
        return None
    t = ((c[0] - a[0]) * d2[1] - (c[1] - a[1]) * d2[0]) / den
    u = ((c[0] - a[0]) * d1[1] - (c[1] - a[1]) * d1[0]) / den
    return (a[0] + t * d1[0], a[1] + t * d1[1]), t, u


def corner_fillet(corner, dir_a, dir_b, radius):
    """Arco concordante entre duas direcoes que SAEM do canto (raio de guia)."""
    ua = _unit(*dir_a)
    ub = _unit(*dir_b)
    dot = max(-1.0, min(1.0, ua[0] * ub[0] + ua[1] * ub[1]))
    theta = math.acos(dot)
    if theta < 1e-6 or abs(theta - math.pi) < 1e-6 or radius <= 0:
        return None
    t = radius / math.tan(theta / 2.0)
    t1 = (corner[0] + ua[0] * t, corner[1] + ua[1] * t)
    t2 = (corner[0] + ub[0] * t, corner[1] + ub[1] * t)
    bis = _unit(ua[0] + ub[0], ua[1] + ub[1])
    dc = radius / math.sin(theta / 2.0)
    cx, cy = corner[0] + bis[0] * dc, corner[1] + bis[1] * dc
    a1 = math.atan2(t1[1] - cy, t1[0] - cx)
    a2 = math.atan2(t2[1] - cy, t2[0] - cx)
    sweep = (a2 - a1) % (2 * math.pi)
    if sweep > math.pi:
        sweep -= 2 * math.pi
    n = max(8, int(abs(sweep) / 0.06) + 2)
    pts = []
    for i in range(n + 1):
        ang = a1 + sweep * i / n
        pts.append((cx + radius * math.cos(ang), cy + radius * math.sin(ang)))
    return {"t1": t1, "t2": t2, "center": (cx, cy), "radius": radius,
            "tangent": t, "delta_deg": math.degrees(abs(sweep)), "points": pts,
            "area_corner": abs(t * radius - math.pi * radius * radius
                               * abs(sweep) / (2 * math.pi))}


def intersection_returns(axis_a, axis_b, radius=8.0):
    """Gera as 4 concordancias de guia no cruzamento de dois eixos retos."""
    if len(axis_a) < 2 or len(axis_b) < 2:
        return None
    a1, a2 = axis_a[0], axis_a[-1]
    b1, b2 = axis_b[0], axis_b[-1]
    hit = line_cross(a1, a2, b1, b2)
    if hit is None:
        return None
    P = hit[0]
    ua = _unit(a2[0] - a1[0], a2[1] - a1[1])
    ub = _unit(b2[0] - b1[0], b2[1] - b1[1])
    dirs = [ua, ub, (-ua[0], -ua[1]), (-ub[0], -ub[1])]
    out = []
    for i in range(4):
        d1 = dirs[i]
        d2 = dirs[(i + 1) % 4]
        f = corner_fillet(P, d1, d2, radius)
        if f is not None:
            out.append(f)
    ang = math.degrees(math.acos(max(-1.0, min(1.0, ua[0] * ub[0] + ua[1] * ub[1]))))
    return {"centro": P, "angulo_deg": min(ang, 180.0 - ang), "concordancias": out}


def turn_path(entry_pt, entry_az_deg, exit_az_deg, radius=12.0,
              wheelbase=6.0, side=1.0):
    """Caminho de giro simplificado do eixo dianteiro + arraste do traseiro."""
    sgn = 1.0 if side >= 0 else -1.0
    delta = ((exit_az_deg - entry_az_deg + 180.0) % 360.0) - 180.0
    R = max(1.0, abs(float(radius)))
    a0 = math.radians(90.0 - entry_az_deg)
    cx = entry_pt[0] - sgn * R * math.sin(a0)
    cy = entry_pt[1] + sgn * R * math.cos(a0)
    ang0 = math.atan2(entry_pt[1] - cy, entry_pt[0] - cx)
    sweep = math.radians(delta)
    n = max(10, int(abs(delta) / 2.0) + 4)
    front, rear = [], []
    Rr = math.sqrt(max(0.0, R * R - float(wheelbase) ** 2))
    for i in range(n + 1):
        ang = ang0 + sweep * i / n
        front.append((cx + R * math.cos(ang), cy + R * math.sin(ang)))
        rear.append((cx + Rr * math.cos(ang), cy + Rr * math.sin(ang)))
    return {"dianteiro": front, "traseiro": rear, "raio": R,
            "arraste": R - Rr, "delta_deg": delta}


def intersection_report(res, radius):
    L = ["INTERSECAO VIARIA", "=" * 18, "",
         "Centro E," + f"{res['centro'][0]:.3f}",
         "Centro N," + f"{res['centro'][1]:.3f}",
         "Angulo entre eixos," + f"{res['angulo_deg']:.4f}",
         "Raio de guia," + f"{radius:.3f}", "",
         "Canto,Tangente_m,Delta_graus,Area_guia_m2"]
    for i, f in enumerate(res["concordancias"], start=1):
        L.append(str(i) + "," + f"{f['tangent']:.3f}" + ","
                 + f"{f['delta_deg']:.4f}" + "," + f"{f['area_corner']:.3f}")
    return chr(10).join(L) + chr(10)
