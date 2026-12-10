"""VitaCAD FASE 3 - suavizacao de curvas de nivel e rotulagem sem colisao."""
from __future__ import annotations

import math


def chaikin(pts, iterations=2, closed=False):
    if len(pts) < 3 or iterations <= 0:
        return list(pts)
    out = list(pts)
    for _ in range(int(iterations)):
        seq = out + ([out[0]] if closed else [])
        new = [] if closed else [seq[0]]
        for a, b in zip(seq, seq[1:]):
            new.append((a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25))
            new.append((a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75))
        if not closed:
            new.append(seq[-1])
        out = new
        if len(out) > 20000:
            break
    return out


def catmull_rom(pts, samples=8, closed=False):
    if len(pts) < 3:
        return list(pts)
    P = list(pts)
    if closed:
        P = [P[-1]] + P + [P[0], P[1]]
    else:
        P = [P[0]] + P + [P[-1]]
    out = []
    for i in range(len(P) - 3):
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        for k in range(samples):
            t = k / samples
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t
                       + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t
                       + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(pts[-1] if not closed else pts[0])
    return out


def _length(pts):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))


def _at(pts, target):
    acc = 0.0
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if acc + L >= target and L > 1e-12:
            f = (target - acc) / L
            ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            if ang > 90:
                ang -= 180
            elif ang < -90:
                ang += 180
            return (a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1])), ang
        acc += L
    return pts[-1], 0.0


def label_contours(levels, spacing=120.0, text_h=3.0, min_len=40.0,
                   avoid=None, index_every=5):
    """Posicoes de rotulo com afastamento minimo entre etiquetas de niveis."""
    placed = list(avoid or [])
    out = []
    box = text_h * 3.2
    k = 0
    for lv, polylines in levels:
        major = (index_every > 0 and k % index_every == 0)
        for pl in polylines:
            L = _length(pl)
            if L < min_len:
                continue
            n = max(1, int(L / max(1.0, spacing)))
            for i in range(n):
                target = L * (i + 0.5) / n
                pos, ang = _at(pl, target)
                if any(math.hypot(pos[0] - q[0], pos[1] - q[1]) < box for q in placed):
                    continue
                placed.append(pos)
                out.append({"cota": lv, "pos": pos, "rot": ang,
                            "mestra": major, "altura": text_h * (1.15 if major else 1.0)})
        k += 1
    return out
