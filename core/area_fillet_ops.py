from __future__ import annotations
import math

EPS = 1e-9


def poly_area(pts):
    n = len(pts)
    if n < 3:
        return 0.0
    s = 0.0
    for i in range(n):
        x1, y1 = pts[i][0], pts[i][1]
        x2, y2 = pts[(i + 1) % n][0], pts[(i + 1) % n][1]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2.0


def poly_perimeter(pts, closed=True):
    n = len(pts)
    if n < 2:
        return 0.0
    tot = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(n - 1))
    if closed and n > 2:
        tot += math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1])
    return tot


def area_of_entities(model, ids):
    # (area, perimetro, n_fechados). Circulos, polilinhas fechadas e hachuras contam area.
    area = perim = 0.0
    n = 0
    for eid in sorted(ids):
        e = model.entities.get(eid)
        if e is None:
            continue
        if e.kind == "circle":
            area += math.pi * e.radius * e.radius
            perim += 2.0 * math.pi * e.radius
            n += 1
        elif e.kind in ("polyline", "hatch"):
            closed = bool(e.closed) or e.kind == "hatch"
            perim += poly_perimeter(e.points, closed)
            if closed:
                area += poly_area(e.points)
                n += 1
    return area, perim, n


def line_intersection(a, b, c, d):
    # Interseccao das retas infinitas a-b e c-d. Retorna ((x, y), t, s) ou None se paralelas.
    d1 = (b[0] - a[0], b[1] - a[1])
    d2 = (d[0] - c[0], d[1] - c[1])
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) <= 1e-12 * max(1.0, math.hypot(*d1) * math.hypot(*d2)):
        return None
    ca = (c[0] - a[0], c[1] - a[1])
    t = (ca[0] * d2[1] - ca[1] * d2[0]) / den
    s = (ca[0] * d1[1] - ca[1] * d1[0]) / den
    return (a[0] + t * d1[0], a[1] + t * d1[1]), t, s


def kept_end(a, b, corner, pick):
    # Extremo que PERMANECE: o do lado do ponto clicado em relacao ao canto (como no AutoCAD).
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    if L < EPS:
        return b
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    s_corner = (corner[0] - a[0]) * ux + (corner[1] - a[1]) * uy
    s_pick = (pick[0] - a[0]) * ux + (pick[1] - a[1]) * uy
    return b if s_pick >= s_corner else a


def fillet_lines(l1, q1, l2, q2, radius):
    # l1, l2: (p, p) das linhas; q1, q2: pontos clicados. radius 0 = unir no canto (estende ou apara).
    # Retorna {"line1": [p, p], "line2": [p, p], "arc": (t1, meio, t2) | None, "corner": (x, y), "tangent": t}
    # ou {"error": "paralelas" | "degenerada" | "angulo" | "grande"}.
    from model.cad_tools import fillet
    hit = line_intersection(l1[0], l1[1], l2[0], l2[1])
    if hit is None:
        return {"error": "paralelas"}
    corner = hit[0]
    k1 = kept_end(l1[0], l1[1], corner, q1)
    k2 = kept_end(l2[0], l2[1], corner, q2)
    d1 = math.hypot(k1[0] - corner[0], k1[1] - corner[1])
    d2 = math.hypot(k2[0] - corner[0], k2[1] - corner[1])
    if d1 < EPS or d2 < EPS:
        return {"error": "degenerada"}
    if radius <= 0:
        return {"line1": [k1, corner], "line2": [k2, corner], "arc": None, "corner": corner, "tangent": 0.0}
    res = fillet(k1, corner, k2, radius)
    if res is None:
        return {"error": "angulo"}
    t = res["tangent"]
    if t > d1 + 1e-9 or t > d2 + 1e-9:
        return {"error": "grande"}
    cx, cy = res["center"]
    vx, vy = corner[0] - cx, corner[1] - cy
    vl = math.hypot(vx, vy) or 1.0
    mid = (cx + radius * vx / vl, cy + radius * vy / vl)
    return {"line1": [k1, res["t1"]], "line2": [k2, res["t2"]], "arc": (res["t1"], mid, res["t2"]),
            "corner": corner, "tangent": t, "delta_deg": res["delta_deg"]}
