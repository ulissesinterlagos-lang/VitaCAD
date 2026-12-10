"""VitaCAD FASE 4 - padroes de hachura ANSI/ISO e recorte com ilhas (even-odd).

Familia = (angulo_graus, ox, oy, dx, dy, tracos)
  dx = deslocamento ao longo da linha entre membros consecutivos
  dy = espacamento perpendicular entre membros
  tracos = [pen_down, pen_up, ...] (negativo = gap; vazio = continuo)
Valores base em polegadas convertidos para mm; use `scale` para o desenho.
"""
from __future__ import annotations

import math

MAX_SEGMENTS = 9000

PATTERNS = {
    "SOLID": [],
    "ANSI31": [(45.0, 0.0, 0.0, 0.0, 3.175, [])],
    "ANSI32": [(45.0, 0.0, 0.0, 0.0, 3.175, []),
               (135.0, 0.0, 0.0, 0.0, 3.175, [])],
    "ANSI33": [(45.0, 0.0, 0.0, 0.0, 3.175, []),
               (45.0, 1.5875, 0.0, 0.0, 3.175, [])],
    "ANSI34": [(45.0, 0.0, 0.0, 0.0, 3.175, []),
               (135.0, 0.0, 0.0, 0.0, 6.35, [])],
    "ANSI35": [(45.0, 0.0, 0.0, 0.0, 3.175, []),
               (0.0, 0.0, 0.0, 0.0, 3.175, [6.35, 3.175])],
    "ANSI36": [(0.0, 0.0, 0.0, 0.0, 3.175, [6.35, 1.5875, 1.5875, 1.5875])],
    "ANSI37": [(45.0, 0.0, 0.0, 0.0, 3.175, []),
               (135.0, 0.0, 0.0, 0.0, 3.175, [])],
    "ANSI38": [(45.0, 0.0, 0.0, 0.0, 3.175, []),
               (0.0, 0.0, 0.0, 0.0, 6.35, [])],
    "ISO02W100": [(45.0, 0.0, 0.0, 0.0, 2.0, [])],
    "ISO03W100": [(45.0, 0.0, 0.0, 2.0, 4.0, [])],
    "ISO04W100": [(45.0, 0.0, 0.0, 0.0, 3.0, [4.0, 2.0]),
                  (0.0, 0.0, 0.0, 0.0, 6.0, [4.0, 2.0])],
    "ISO05W100": [(45.0, 0.0, 0.0, 0.0, 3.0, []),
                  (135.0, 0.0, 0.0, 0.0, 3.0, [])],
    "ISO06W100": [(0.0, 0.0, 0.0, 0.0, 3.0, []),
                  (90.0, 0.0, 0.0, 0.0, 3.0, [])],
    "ISO07W100": [(0.0, 0.0, 0.0, 0.0, 3.0, [3.0, 3.0]),
                  (90.0, 0.0, 0.0, 3.0, 6.0, [3.0, 3.0])],
    "ISO08W100": [(45.0, 0.0, 0.0, 0.0, 2.5, [5.0, 2.5]),
                  (90.0, 0.0, 0.0, 0.0, 5.0, [1.0, 4.0])],
    "ISO09W100": [(0.0, 0.0, 0.0, 0.0, 2.5, [5.0, 2.5]),
                  (60.0, 0.0, 0.0, 0.0, 5.0, [1.0, 4.0])],
    "ISO10W100": [(45.0, 0.0, 0.0, 0.0, 3.0, [1.0, 2.0])],
    "ISO11W100": [(0.0, 0.0, 0.0, 0.0, 3.0, [1.0, 2.0]),
                  (90.0, 0.0, 0.0, 0.0, 3.0, [1.0, 2.0])],
    "ISO12W100": [(45.0, 0.0, 0.0, 0.0, 3.0, []),
                  (0.0, 0.0, 0.0, 0.0, 6.0, [1.0, 5.0])],
    "ISO13W100": [(0.0, 0.0, 0.0, 0.0, 3.0, []),
                  (90.0, 0.0, 0.0, 0.0, 6.0, [1.0, 5.0])],
    "BRICK": [(0.0, 0.0, 0.0, 0.0, 6.0, []),
              (90.0, 0.0, 0.0, 6.0, 12.0, [6.0, 6.0])],
    "EARTH": [(0.0, 0.0, 0.0, 0.0, 6.0, [6.0, 3.0]),
              (90.0, 0.0, 0.0, 6.0, 12.0, [6.0, 3.0]),
              (45.0, 0.0, 0.0, 0.0, 9.0, [3.0, 6.0])],
    "CONCRETE": [(45.0, 0.0, 0.0, 0.0, 4.0, []),
                 (0.0, 0.0, 0.0, 0.0, 8.0, [1.0, 7.0]),
                 (90.0, 0.0, 0.0, 8.0, 16.0, [1.0, 7.0])],
    "GRAVEL": [(0.0, 0.0, 0.0, 0.0, 8.0, [2.0, 6.0]),
               (60.0, 0.0, 0.0, 4.0, 8.0, [2.0, 6.0]),
               (120.0, 0.0, 0.0, 4.0, 8.0, [2.0, 6.0])],
}


def names():
    return sorted(PATTERNS)


def _rot(rings, ang):
    a = math.radians(-ang)
    ca, sa = math.cos(a), math.sin(a)
    return [[(x * ca - y * sa, x * sa + y * ca) for x, y in r] for r in rings]


def _unrot(p, ang):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return (p[0] * ca - p[1] * sa, p[0] * sa + p[1] * ca)


def _dashes(x0, x1, dashes, phase):
    if not dashes:
        return [(x0, x1)]
    seq = [abs(float(d)) for d in dashes]
    total = sum(seq)
    if total <= 1e-9 or x1 - x0 <= 1e-9:
        return [(x0, x1)] if x1 > x0 else []
    p = (-phase) % total
    i = 0
    acc = 0.0
    guard = 0
    while acc + seq[i] <= p and guard < 10000:
        acc += seq[i]
        i = (i + 1) % len(seq)
        guard += 1
    rem = seq[i] - (p - acc)
    down = dashes[i] > 0
    x = x0
    out = []
    guard = 0
    while x < x1 - 1e-9 and guard < 20000:
        guard += 1
        seg = min(rem, x1 - x)
        if down and seg > 1e-9:
            out.append((x, x + seg))
        x += seg
        if seg >= rem - 1e-12:
            i = (i + 1) % len(seq)
            rem = seq[i]
            down = dashes[i] > 0
        else:
            rem -= seg
    return out


def family_lines(rings, angle, ox, oy, dx, dy, dashes, scale=1.0):
    """Recorte even-odd: outer + ilhas na mesma lista de aneis."""
    rings = [r for r in rings if len(r) >= 3]
    if not rings or dy * scale <= 1e-9:
        return []
    rot = _rot(rings, angle)
    ys = [p[1] for r in rot for p in r]
    y0, y1 = min(ys), max(ys)
    sp = dy * scale
    span = y1 - y0
    if span / sp > 4000:
        sp = span / 4000.0
    base = oy * scale
    k0 = math.floor((y0 - base) / sp) - 1
    k1 = math.ceil((y1 - base) / sp) + 1
    edges = []
    for r in rot:
        edges.extend(zip(r, r[1:] + r[:1]))
    out = []
    for k in range(k0, k1 + 1):
        y = base + k * sp
        xs = []
        for (ax, ay), (bx, by) in edges:
            if (ay <= y < by) or (by <= y < ay):
                t = (y - ay) / (by - ay)
                xs.append(ax + t * (bx - ax))
        if len(xs) < 2:
            continue
        xs.sort()
        phase = k * dx * scale + ox * scale
        for i in range(0, len(xs) - 1, 2):
            for a, b in _dashes(xs[i], xs[i + 1], dashes, phase):
                out.append((_unrot((a, y), angle), _unrot((b, y), angle)))
                if len(out) >= MAX_SEGMENTS:
                    return out
    return out


def pattern_lines(rings, name="ANSI31", scale=1.0, angle_offset=0.0):
    fams = PATTERNS.get(str(name).upper())
    if fams is None:
        fams = PATTERNS["ANSI31"]
    if not fams:
        sp = max(0.2, 1.0 * scale)
        return family_lines(rings, 45.0 + angle_offset, 0, 0, 0, sp / max(scale, 1e-9),
                            [], scale)
    out = []
    for (ang, ox, oy, dx, dy, dashes) in fams:
        out.extend(family_lines(rings, ang + angle_offset, ox, oy, dx, dy, dashes, scale))
        if len(out) >= MAX_SEGMENTS:
            break
    return out[:MAX_SEGMENTS]
