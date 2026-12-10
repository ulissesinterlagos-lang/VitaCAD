"""VitaCAD Topo - curva horizontal circular e curva vertical parabolica."""
from __future__ import annotations

import math


def circular_curve(delta_deg, radius):
    d = abs(float(delta_deg))
    R = float(radius)
    if R <= 0 or d <= 1e-9 or d >= 360:
        return None
    rad = math.radians(d)
    T = R * math.tan(rad / 2.0)
    L = math.pi * R * d / 180.0
    E = R * (1.0 / math.cos(rad / 2.0) - 1.0)
    M = R * (1.0 - math.cos(rad / 2.0))
    G = math.degrees(2.0 * math.asin(min(1.0, 10.0 / R)))
    return {"delta": d, "R": R, "T": T, "L": L, "E": E, "M": M, "G20": G,
            "grau_corda20": G}


def curve_stations(pi_station, curve):
    pc = float(pi_station) - curve["T"]
    pt = pc + curve["L"]
    return {"PC": pc, "PI": float(pi_station), "PT": pt}


def deflection_table(curve, chord=20.0):
    R, L = curve["R"], curve["L"]
    rows = []
    s = 0.0
    while s < L - 1e-9:
        c = min(chord, L - s)
        defl = math.degrees(c / (2.0 * R))
        rows.append((s + c, c, defl))
        s += c
    return rows


def curve_points(pc_xy, az_tangent_deg, curve, delta_sign=1.0, step=10.0):
    """Pontos da curva a partir do PC e do azimute da tangente de entrada."""
    R, L = curve["R"], curve["L"]
    sgn = 1.0 if delta_sign >= 0 else -1.0
    az0 = math.radians(az_tangent_deg)
    cx = pc_xy[0] + sgn * R * math.cos(az0)
    cy = pc_xy[1] - sgn * R * math.sin(az0)
    a0 = math.atan2(pc_xy[1] - cy, pc_xy[0] - cx)
    out = []
    n = max(2, int(L / max(0.1, step)))
    for k in range(n + 1):
        arc = L * k / n
        ang = a0 + sgn * arc / R
        out.append((cx + R * math.cos(ang), cy + R * math.sin(ang)))
    return out


def vertical_curve(pvi_station, pvi_z, g1_pct, g2_pct, length):
    L = float(length)
    if L <= 0:
        return None
    g1, g2 = float(g1_pct) / 100.0, float(g2_pct) / 100.0
    pvi, zv = float(pvi_station), float(pvi_z)
    pvc = pvi - L / 2.0
    pvt = pvi + L / 2.0
    z_pvc = zv - g1 * (L / 2.0)
    A = g2 - g1

    def elev(st):
        x = st - pvc
        if x < -1e-9 or x > L + 1e-9:
            return None
        return z_pvc + g1 * x + (A / (2.0 * L)) * x * x

    extreme = None
    if abs(A) > 1e-12:
        xe = -g1 * L / A
        if 0.0 <= xe <= L:
            extreme = {"estaca": pvc + xe, "cota": elev(pvc + xe),
                       "tipo": "BAIXO" if A > 0 else "ALTO"}
    return {"PVC": pvc, "PVI": pvi, "PVT": pvt, "L": L, "g1": g1_pct, "g2": g2_pct,
            "A": (g2 - g1) * 100.0, "z_pvc": z_pvc, "extremo": extreme, "elev": elev}


def vertical_table(vc, step=20.0):
    rows = []
    st = vc["PVC"]
    guard = 0
    while st <= vc["PVT"] + 1e-9 and guard < 5000:
        rows.append((st, vc["elev"](st)))
        st += max(0.1, float(step))
        guard += 1
    if rows and abs(rows[-1][0] - vc["PVT"]) > 1e-6:
        rows.append((vc["PVT"], vc["elev"](vc["PVT"])))
    return rows
