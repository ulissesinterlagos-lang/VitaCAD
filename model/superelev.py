"""VitaCAD FASE 3 - superelevacao, transicao e superlargura.

AVISO: as tabelas abaixo sao VALORES DE TRABALHO editaveis, inspirados em
praticas usuais de projeto. Nao substituem a norma vigente (DNIT/AASHTO/DER).
Confirme os limites antes de emitir projeto executivo.
"""
from __future__ import annotations

import math

# (raio_minimo_m, superelevacao_%) por velocidade diretriz km/h
TABLE = {
    30: [(30, 8.0), (45, 6.0), (70, 4.0), (110, 2.5), (200, 0.0)],
    40: [(55, 8.0), (80, 6.0), (125, 4.0), (200, 2.5), (350, 0.0)],
    60: [(120, 8.0), (180, 6.0), (280, 4.0), (450, 2.5), (800, 0.0)],
    80: [(220, 8.0), (320, 6.0), (500, 4.0), (800, 2.5), (1400, 0.0)],
    100: [(350, 8.0), (500, 6.0), (780, 4.0), (1250, 2.5), (2200, 0.0)],
    120: [(500, 8.0), (720, 6.0), (1120, 4.0), (1800, 2.5), (3200, 0.0)],
}


def superelev(radius, speed=60.0, emax=8.0, table=None):
    tbl = (table or TABLE)
    keys = sorted(tbl)
    v = min(keys, key=lambda k: abs(k - float(speed)))
    rows = tbl[v]
    R = abs(float(radius))
    for rlim, e in rows:
        if R <= rlim:
            return min(float(e), float(emax))
    return 0.0


def runoff_length(speed=60.0, e_pct=6.0, lanes=2, max_rel_slope_pct=0.5,
                  lane_width=3.5):
    """Comprimento de transicao pela inclinacao relativa maxima do bordo."""
    e = abs(float(e_pct)) / 100.0
    slope = max(0.05, float(max_rel_slope_pct)) / 100.0
    w = float(lane_width) * max(1, int(lanes)) / 2.0
    L = w * e / slope
    Lmin = 0.6 * float(speed) / 3.6
    return max(L, Lmin)


def cross_slope(station, ts, sc, cs, st, e_pct, crown_pct=-2.0):
    """Abaulamento (%) na estaca: normal -> giro -> superelevacao plena -> retorno."""
    e = float(e_pct)
    c = float(crown_pct)
    s = float(station)
    if s <= ts or s >= st:
        return c
    if ts < s < sc and sc > ts:
        f = (s - ts) / (sc - ts)
        return c + f * (e - c)
    if sc <= s <= cs:
        return e
    if cs < s < st and st > cs:
        f = (st - s) / (st - cs)
        return c + f * (e - c)
    return c


def widening(radius, speed=60.0, lanes=2, wheelbase=6.0, lane_width=3.5,
             front_overhang=1.2):
    """Superlargura por arraste (offtracking) + allowance psicologico.

    Aproximacao de projeto; validar com gabarito do veiculo de projeto.
    """
    R = abs(float(radius))
    if R <= 1e-6:
        return 0.0
    n = max(1, int(lanes))
    R_eff = max(R, float(wheelbase) + 1.0)
    off = R_eff - math.sqrt(max(0.0, R_eff * R_eff - float(wheelbase) ** 2))
    off += float(front_overhang) * 0.1
    psych = 0.6 * (float(speed) / 3.6) / math.sqrt(R)
    total = (off + psych) * n
    return max(0.0, round(total, 3))


def superelev_table(axis_len, ts, sc, cs, st, e_pct, crown=-2.0, step=10.0,
                    radius=None, speed=60.0, lanes=2):
    rows = []
    s = 0.0
    step = max(0.5, float(step))
    while s <= axis_len + 1e-9:
        rows.append((s, cross_slope(s, ts, sc, cs, st, e_pct, crown)))
        s += step
    w = widening(radius, speed, lanes) if radius else 0.0
    return {"rows": rows, "largura_extra": w,
            "runoff": runoff_length(speed, e_pct, lanes)}


def superelev_report(res, e_pct, speed, radius, lanes):
    L = ["SUPERELEVACAO / SUPERLARGURA", "=" * 30, "",
         "Velocidade diretriz km/h," + str(speed),
         "Raio m," + (f"{radius:.3f}" if radius else "-"),
         "Superelevacao %," + f"{e_pct:.3f}",
         "Faixas," + str(lanes),
         "Superlargura m," + f"{res['largura_extra']:.3f}",
         "Comprimento transicao m," + f"{res['runoff']:.3f}", "",
         "AVISO: valores de trabalho; conferir norma vigente.", "",
         "Estaca,Abaulamento_pct"]
    for s, cs in res["rows"]:
        L.append(f"{s:.3f},{cs:.4f}")
    return chr(10).join(L) + chr(10)
