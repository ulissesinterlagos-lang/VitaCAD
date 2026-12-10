"""VitaCAD FASE 3 - espiral de transicao (clothoid) e alinhamento espiral-curva-espiral.

Convencao: A^2 = R * Ls ; theta(s) = s^2 / (2 A^2).
Integracao numerica (Simpson) da curvatura -> sem dependencia de bibliotecas.
"""
from __future__ import annotations

import math


def _simpson(f, a, b, n):
    n = max(2, int(n))
    if n % 2:
        n += 1
    h = (b - a) / n
    s = f(a) + f(b)
    for i in range(1, n):
        s += f(a + i * h) * (4.0 if i % 2 else 2.0)
    return s * h / 3.0


def clothoid_point(A, length, n=200):
    """Ponto local (x, y) e tangente (rad) no comprimento `length` da espiral."""
    A = abs(float(A))
    L = float(length)
    if A <= 1e-9:
        return L, 0.0, 0.0
    tau = L * L / (2.0 * A * A)
    steps = max(n, int(abs(tau) * 60) + 20)
    x = _simpson(lambda s: math.cos(s * s / (2.0 * A * A)), 0.0, L, steps)
    y = _simpson(lambda s: math.sin(s * s / (2.0 * A * A)), 0.0, L, steps)
    return x, y, tau


def spiral_elements(R, Ls, delta_deg):
    """Elementos da espiral-curva-espiral simetrica."""
    R = abs(float(R))
    Ls = abs(float(Ls))
    D = abs(float(delta_deg))
    if R <= 1e-9 or D <= 1e-9:
        return None
    A2 = R * Ls
    theta_s = Ls / (2.0 * R) if Ls > 0 else 0.0
    X, Y, _t = clothoid_point(math.sqrt(A2), Ls) if Ls > 0 else (0.0, 0.0, 0.0)
    p = Y - R * (1.0 - math.cos(theta_s))
    k = X - R * math.sin(theta_s)
    dr = math.radians(D)
    if dr - 2.0 * theta_s <= 1e-9:
        return None
    Ts = (R + p) * math.tan(dr / 2.0) + k
    Es = (R + p) / math.cos(dr / 2.0) - R
    Lc = R * (dr - 2.0 * theta_s)
    return {"R": R, "Ls": Ls, "A": math.sqrt(A2), "delta": D,
            "theta_s_deg": math.degrees(theta_s), "p": p, "k": k,
            "Ts": Ts, "Es": Es, "Lc": Lc, "L_total": 2.0 * Ls + Lc,
            "X": X, "Y": Y}


def spiral_stations(pi_station, el):
    ts = float(pi_station) - el["Ts"]
    sc = ts + el["Ls"]
    cs = sc + el["Lc"]
    st = cs + el["Ls"]
    return {"TS": ts, "SC": sc, "CS": cs, "ST": st, "PI": float(pi_station)}


def _heading(s, el, sign):
    Ls, R, Lc = el["Ls"], el["R"], el["Lc"]
    A2 = R * Ls if Ls > 0 else 1.0
    tot = 2.0 * Ls + Lc
    if Ls > 0 and s <= Ls:
        th = s * s / (2.0 * A2)
    elif s <= Ls + Lc:
        th = el["theta_s_deg"] * math.pi / 180.0 + (s - Ls) / R
    else:
        rem = tot - s
        th = (el["theta_s_deg"] * math.pi / 180.0 + Lc / R
              + (Ls * Ls - rem * rem) / (2.0 * A2))
    return sign * th


def scs_points(ts_xy, az_in_deg, el, side=1.0, step=5.0):
    """Polilinha da espiral-curva-espiral no plano (X=E, Y=N)."""
    sign = 1.0 if side >= 0 else -1.0
    a0 = math.radians(90.0 - az_in_deg)
    tot = el["L_total"]
    n = max(8, int(tot / max(0.2, step)))
    pts = []
    for i in range(n + 1):
        s = tot * i / n
        def fx(u):
            return math.cos(a0 + _heading(u, el, sign))
        def fy(u):
            return math.sin(a0 + _heading(u, el, sign))
        steps = max(40, int(s * 4) + 20)
        dx = _simpson(fx, 0.0, s, steps) if s > 0 else 0.0
        dy = _simpson(fy, 0.0, s, steps) if s > 0 else 0.0
        pts.append((ts_xy[0] + dx, ts_xy[1] + dy))
    return pts


def scs_report(pi_xy, az_in, pi_station, R, Ls, delta, side=1.0, step=5.0):
    el = spiral_elements(R, Ls, delta)
    if el is None:
        return None
    st = spiral_stations(pi_station, el)
    a = math.radians(90.0 - az_in)
    ts = (pi_xy[0] - el["Ts"] * math.cos(a), pi_xy[1] - el["Ts"] * math.sin(a))
    pts = scs_points(ts, az_in, el, side, step)
    return {"elementos": el, "estacas": st, "TS_xy": ts, "pontos": pts,
            "deflexoes": deflection_table(el, st, chord=step)}


def deflection_table(el, stations, chord=20.0):
    """Deflexoes (graus) a partir do TS, para locacao com estacao total."""
    out = []
    tot = el["L_total"]
    s = 0.0
    while s < tot - 1e-9:
        s = min(tot, s + chord)
        x, y, _t = _local_xy(el, s)
        d = math.hypot(x, y)
        defl = math.degrees(math.atan2(y, x)) if d > 1e-12 else 0.0
        out.append((stations["TS"] + s, d, defl))
    return out


def _local_xy(el, s):
    sign = 1.0
    def fx(u):
        return math.cos(_heading(u, el, sign))
    def fy(u):
        return math.sin(_heading(u, el, sign))
    steps = max(40, int(s * 4) + 20)
    return (_simpson(fx, 0.0, s, steps) if s > 0 else 0.0,
            _simpson(fy, 0.0, s, steps) if s > 0 else 0.0, 0.0)


def clothoid_report(res):
    L = ["ALINHAMENTO ESPIRAL-CURVA-ESPIRAL", "=" * 34, ""]
    e = res["elementos"]
    for k in ("R", "Ls", "A", "delta", "theta_s_deg", "p", "k", "Ts", "Es", "Lc", "L_total"):
        L.append(k + "," + f"{e[k]:.6f}")
    L.append("")
    L.append("Ponto,Estaca")
    for k, v in res["estacas"].items():
        L.append(k + "," + f"{v:.3f}")
    L.append("")
    L.append("Estaca,Corda_m,Deflexao_graus")
    for st, d, df in res["deflexoes"]:
        L.append(f"{st:.3f},{d:.3f},{df:.6f}")
    return chr(10).join(L) + chr(10)
