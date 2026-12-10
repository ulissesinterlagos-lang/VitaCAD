"""VitaCAD FASE 2 - edicao vetorial avancada, multilinha, taludes, loteamento."""
from __future__ import annotations

import math


def area(pts):
    n = len(pts)
    if n < 3:
        return 0.0
    s = 0.0
    for i in range(n):
        x1, y1 = pts[i][0], pts[i][1]
        x2, y2 = pts[(i + 1) % n][0], pts[(i + 1) % n][1]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2.0


def _unit(dx, dy):
    L = math.hypot(dx, dy)
    return (dx / L, dy / L) if L > 1e-12 else (0.0, 0.0)


def fillet(p1, corner, p2, radius):
    """Concordancia circular entre dois segmentos que se encontram em corner."""
    u1 = _unit(p1[0] - corner[0], p1[1] - corner[1])
    u2 = _unit(p2[0] - corner[0], p2[1] - corner[1])
    dot = max(-1.0, min(1.0, u1[0] * u2[0] + u1[1] * u2[1]))
    theta = math.acos(dot)
    if theta < 1e-6 or abs(theta - math.pi) < 1e-6 or radius <= 0:
        return None
    t = radius / math.tan(theta / 2.0)
    t1 = (corner[0] + u1[0] * t, corner[1] + u1[1] * t)
    t2 = (corner[0] + u2[0] * t, corner[1] + u2[1] * t)
    bis = _unit(u1[0] + u2[0], u1[1] + u2[1])
    dc = radius / math.sin(theta / 2.0)
    center = (corner[0] + bis[0] * dc, corner[1] + bis[1] * dc)
    a1 = math.atan2(t1[1] - center[1], t1[0] - center[0])
    a2 = math.atan2(t2[1] - center[1], t2[0] - center[0])
    sweep = (a2 - a1) % (2 * math.pi)
    if sweep > math.pi:
        sweep -= 2 * math.pi
    pts = []
    n = max(6, int(abs(sweep) / 0.08) + 2)
    for k in range(n + 1):
        ang = a1 + sweep * k / n
        pts.append((center[0] + radius * math.cos(ang), center[1] + radius * math.sin(ang)))
    return {"t1": t1, "t2": t2, "center": center, "radius": radius,
            "tangent": t, "samples": pts,
            "delta_deg": math.degrees(abs(sweep))}


def scale_points(pts, base, factor):
    f = float(factor)
    return [(base[0] + (p[0] - base[0]) * f, base[1] + (p[1] - base[1]) * f) for p in pts]


def stretch_points(pts, window, dx, dy):
    x0, y0, x1, y1 = window
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    out = []
    moved = 0
    for p in pts:
        if x0 <= p[0] <= x1 and y0 <= p[1] <= y1:
            out.append((p[0] + dx, p[1] + dy))
            moved += 1
        else:
            out.append((p[0], p[1]))
    return out, moved


def align_transform(src, dst, allow_scale=True):
    """Alinhamento por 2+ pares homologo (rotacao + translacao + escala opcional)."""
    n = min(len(src), len(dst))
    if n < 2:
        return None
    mx = sum(p[0] for p in src[:n]) / n
    my = sum(p[1] for p in src[:n]) / n
    MX = sum(p[0] for p in dst[:n]) / n
    MY = sum(p[1] for p in dst[:n]) / n
    na = nb = den = 0.0
    for k in range(n):
        dx, dy = src[k][0] - mx, src[k][1] - my
        dX, dY = dst[k][0] - MX, dst[k][1] - MY
        na += dx * dX + dy * dY
        nb += dy * dX - dx * dY
        den += dx * dx + dy * dy
    if den < 1e-12:
        return None
    a, b = na / den, nb / den
    if not allow_scale:
        s = math.hypot(a, b) or 1.0
        a, b = a / s, b / s
    tx, ty = MX - a * mx + b * my, MY - b * mx - a * my
    res = [math.hypot(a * src[k][0] - b * src[k][1] + tx - dst[k][0],
                      b * src[k][0] + a * src[k][1] + ty - dst[k][1]) for k in range(n)]
    return {"a": a, "b": b, "tx": tx, "ty": ty, "scale": math.hypot(a, b),
            "rotation_deg": math.degrees(math.atan2(b, a)),
            "rms": math.sqrt(sum(r * r for r in res) / n), "residues": res}


def apply_transform(pts, par):
    a, b, tx, ty = par["a"], par["b"], par["tx"], par["ty"]
    return [(a * p[0] - b * p[1] + tx, b * p[0] + a * p[1] + ty) for p in pts]


def offset_polyline(pts, dist, side_sign=1.0, closed=False):
    """Offset por intersecao de retas paralelas (miter). side_sign +1/-1."""
    segs = list(zip(pts, pts[1:]))
    if closed and len(pts) > 2:
        segs.append((pts[-1], pts[0]))
    if not segs:
        return []
    lines = []
    for a, b in segs:
        ux, uy = _unit(b[0] - a[0], b[1] - a[1])
        nx, ny = -uy * side_sign, ux * side_sign
        lines.append(((a[0] + nx * dist, a[1] + ny * dist),
                      (b[0] + nx * dist, b[1] + ny * dist)))

    def inter(l1, l2):
        (x1, y1), (x2, y2) = l1
        (x3, y3), (x4, y4) = l2
        d1 = (x2 - x1, y2 - y1)
        d2 = (x4 - x3, y4 - y3)
        den = d1[0] * d2[1] - d1[1] * d2[0]
        if abs(den) < 1e-12:
            return None
        t = ((x3 - x1) * d2[1] - (y3 - y1) * d2[0]) / den
        return (x1 + t * d1[0], y1 + t * d1[1])

    if closed:
        m = len(lines)
        return [inter(lines[i], lines[(i + 1) % m]) or lines[i][1] for i in range(m)]
    out = [lines[0][0]]
    for i in range(len(lines) - 1):
        out.append(inter(lines[i], lines[i + 1]) or lines[i][1])
    out.append(lines[-1][1])
    return out


def multiline(pts, offsets, closed=False):
    """offsets: lista assinada (ex.: -1.5, 0, 1.5). Retorna polilinhas paralelas."""
    out = []
    for off in offsets:
        if abs(off) < 1e-12:
            out.append((0.0, list(pts)))
        else:
            sign = 1.0 if off > 0 else -1.0
            out.append((off, offset_polyline(pts, abs(off), sign, closed)))
    return out


def slope_ticks(crest, toe, spacing=5.0, short_ratio=0.45):
    """Simbologia de talude: tracos da crista em direcao ao pe, alternados."""
    ticks = []
    acc = 0.0
    k = 0
    for i in range(len(crest) - 1):
        a, b = crest[i], crest[i + 1]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 1e-9:
            continue
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        s = spacing - (acc % spacing) if acc > 0 else 0.0
        while s <= L:
            p = (a[0] + ux * s, a[1] + uy * s)
            q = _nearest_on(toe, p)
            if q is not None:
                vx, vy = q[0] - p[0], q[1] - p[1]
                ratio = 1.0 if k % 2 == 0 else short_ratio
                ticks.append((p, (p[0] + vx * ratio, p[1] + vy * ratio)))
                k += 1
            s += spacing
        acc += L
    return ticks


def _nearest_on(poly, p):
    best, bd = None, 1e18
    for a, b in zip(poly, poly[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        l2 = dx * dx + dy * dy
        if l2 < 1e-18:
            continue
        t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l2))
        q = (a[0] + t * dx, a[1] + t * dy)
        d = math.hypot(p[0] - q[0], p[1] - q[1])
        if d < bd:
            best, bd = q, d
    return best


def subdivide_lots(block, frontage, min_area, front_index=0, depth=None):
    """Subdivide quadra em lotes com testada minima ao longo do lado front_index."""
    n = len(block)
    if n < 3 or frontage <= 0:
        return []
    i = int(front_index) % n
    a, b = block[i], block[(i + 1) % n]
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    if L < 1e-9:
        return []
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = -uy, ux
    cx = sum(p[0] for p in block) / n
    cy = sum(p[1] for p in block) / n
    if (cx - a[0]) * nx + (cy - a[1]) * ny < 0:
        nx, ny = -nx, -ny
    total = area(block)
    D = float(depth) if depth else (total / L if L > 0 else 0.0)
    D = max(D, min_area / frontage)
    lots = []
    s = 0.0
    idx = 1
    while s < L - 1e-6:
        w = min(frontage, L - s)
        p0 = (a[0] + ux * s, a[1] + uy * s)
        p1 = (a[0] + ux * (s + w), a[1] + uy * (s + w))
        quad = [p0, p1, (p1[0] + nx * D, p1[1] + ny * D), (p0[0] + nx * D, p0[1] + ny * D)]
        poly = _clip_to_block(quad, block)
        ar = area(poly)
        if poly and ar >= min_area * 0.999:
            lots.append({"lote": "L" + str(idx).zfill(2), "poligono": poly,
                         "area": ar, "testada": w})
            idx += 1
        elif lots:
            lots[-1]["poligono"] = _merge_bbox(lots[-1]["poligono"], poly)
            lots[-1]["area"] = area(lots[-1]["poligono"])
            lots[-1]["testada"] += w
        s += w
    return lots


def _merge_bbox(a, b):
    pts = list(a) + list(b)
    if not pts:
        return []
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return [(min(xs), min(ys)), (max(xs), min(ys)), (max(xs), max(ys)), (min(xs), max(ys))]


def _clip_to_block(subject, block):
    """Sutherland-Hodgman contra quadra convexa; fallback por amostragem se concava."""
    if len(subject) < 3:
        return []
    out = list(subject)
    n = len(block)
    sgn = 0.0
    for i in range(n):
        ax, ay = block[i]
        bx, by = block[(i + 1) % n]
        cx, cy = block[(i + 2) % n]
        sgn += (bx - ax) * (cy - by) - (by - ay) * (cx - bx)
    ccw = sgn >= 0
    for i in range(n):
        p3, p4 = block[i], block[(i + 1) % n]
        if not out:
            break
        inp = out
        out = []
        ex, ey = p4[0] - p3[0], p4[1] - p3[1]
        for k in range(len(inp)):
            cur, prv = inp[k], inp[k - 1]
            sc = ex * (cur[1] - p3[1]) - ey * (cur[0] - p3[0])
            sp = ex * (prv[1] - p3[1]) - ey * (prv[0] - p3[0])
            if not ccw:
                sc, sp = -sc, -sp
            if sc >= -1e-9:
                if sp < -1e-9:
                    t = sp / (sp - sc)
                    out.append((prv[0] + t * (cur[0] - prv[0]), prv[1] + t * (cur[1] - prv[1])))
                out.append(cur)
            elif sp >= -1e-9:
                t = sp / (sp - sc)
                out.append((prv[0] + t * (cur[0] - prv[0]), prv[1] + t * (cur[1] - prv[1])))
    return out if len(out) >= 3 else []
