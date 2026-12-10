"""VitaCAD - DXF R12 (AC1009) ASCII: LINE, CIRCLE, ARC, POLYLINE, LWPOLYLINE, TEXT."""
from __future__ import annotations

import math

from model import dimension as dim_mod
from model import geom
from model import hatch as hatch_mod

NL = chr(10)


class DxfError(ValueError):
    pass


def _fmt(v):
    return f"{float(v):.6f}"


def _pairs(text):
    lines = text.splitlines()
    for i in range(0, len(lines) - 1, 2):
        try:
            code = int(lines[i].strip())
        except ValueError:
            continue
        yield code, lines[i + 1].strip()


def _f(data, code, default=0.0):
    try:
        return float(data.get(code, default))
    except (TypeError, ValueError):
        return float(default)


def _polar(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def dumps(model) -> str:
    out: list[str] = []

    def p(code, val):
        out.append(str(code))
        out.append(str(val))

    def pt(code, x, y):
        p(code, _fmt(x))
        p(code + 10, _fmt(y))
        p(code + 20, "0.0")

    def polyline(pts, closed, layer):
        p(0, "POLYLINE")
        p(8, layer)
        p(66, 1)
        p(70, 1 if closed else 0)
        for x, y in pts:
            p(0, "VERTEX")
            p(8, layer)
            pt(10, x, y)
        p(0, "SEQEND")
        p(8, layer)

    def text_item(pos, string, height, rotation, layer):
        p(0, "TEXT")
        p(8, layer)
        pt(10, pos[0], pos[1])
        p(40, _fmt(height))
        p(1, string)
        p(50, _fmt(rotation))

    names = ["0"] + [n for n in model.layers if n != "0"]
    p(0, "SECTION")
    p(2, "HEADER")
    p(9, "$ACADVER")
    p(1, "AC1009")
    p(0, "ENDSEC")
    p(0, "SECTION")
    p(2, "TABLES")
    p(0, "TABLE")
    p(2, "LAYER")
    p(70, len(names))
    for n in names:
        p(0, "LAYER")
        p(2, n)
        p(70, 0)
        p(62, 7)
        p(6, "CONTINUOUS")
    p(0, "ENDTAB")
    p(0, "ENDSEC")
    p(0, "SECTION")
    p(2, "ENTITIES")
    source = (model.expanded_for_export() if hasattr(model, "expanded_for_export")
              else list(model.entities.values()))
    for e in source:
        L = e.layer
        if e.kind == "line":
            (x1, y1), (x2, y2) = e.points
            p(0, "LINE")
            p(8, L)
            pt(10, x1, y1)
            pt(11, x2, y2)
        elif e.kind == "circle":
            (cx, cy), r = e.points[0], e.radius
            p(0, "CIRCLE")
            p(8, L)
            pt(10, cx, cy)
            p(40, _fmt(r))
        elif e.kind == "arc":
            data = geom.arc_data(*e.points)
            if data is None:
                continue
            (cx, cy), r, a1, span = data
            a0, aend = (a1, a1 + span) if span >= 0 else (a1 + span, a1)
            p(0, "ARC")
            p(8, L)
            pt(10, cx, cy)
            p(40, _fmt(r))
            p(50, _fmt(a0 % 360.0))
            p(51, _fmt(aend % 360.0))
        elif e.kind == "polyline":
            polyline(e.points, e.closed, L)
        elif e.kind == "hatch":
            polyline(e.points, True, L)
            if e.pattern != "SOLID":
                for a, b in hatch_mod.hatch_lines(e.points, e.hatch_angle, e.hatch_spacing):
                    p(0, "LINE")
                    p(8, L)
                    pt(10, *a)
                    pt(11, *b)
        elif e.kind == "text":
            text_item(e.points[0], e.text, e.height, e.rotation, L)
        elif e.kind == "dimension":
            for pr in dim_mod.primitives(e):
                if pr.kind == "line":
                    p(0, "LINE")
                    p(8, L)
                    pt(10, *pr.points[0])
                    pt(11, *pr.points[1])
                elif pr.kind == "poly":
                    polyline(pr.points, True, L)
                elif pr.kind == "text":
                    text_item(pr.points[0], pr.text, pr.height, pr.rotation, L)
    p(0, "ENDSEC")
    p(0, "EOF")
    return NL.join(out) + NL


def save(path, model) -> int:
    with open(path, "wb") as fh:
        fh.write(dumps(model).encode("utf-8"))
    return len(model.entities)


def loads(text, model) -> dict:
    pairs = list(_pairs(text))
    start = None
    for i, (c, v) in enumerate(pairs):
        if c == 0 and v == "SECTION" and i + 1 < len(pairs) and pairs[i + 1] == (2, "ENTITIES"):
            start = i + 2
            break
    if start is None:
        raise DxfError("Secao ENTITIES nao encontrada.")
    chunks, cur = [], None
    for c, v in pairs[start:]:
        if c == 0:
            if cur:
                chunks.append(cur)
            if v in ("ENDSEC", "EOF"):
                cur = None
                break
            cur = {"kind": v, "data": {}, "verts": []}
            continue
        if cur is None:
            continue
        if cur["kind"] == "LWPOLYLINE" and c in (10, 20):
            cur["verts"].append((c, v))
        elif c in (1, 8, 10, 11, 20, 21, 40, 50, 51, 70):
            cur["data"][c] = v
    if cur:
        chunks.append(cur)
    stats = {"imported": 0, "skipped": 0}
    pending = None
    old_layer = model.current_layer
    for ch in chunks:
        k, d = ch["kind"], ch["data"]
        layer = d.get(8, "0") or "0"
        if layer not in model.layers:
            if hasattr(model, "add_layer"):
                model.add_layer(layer)
            else:
                model.layers.append(layer)
        model.current_layer = layer
        if k == "LINE":
            model.line((_f(d, 10), _f(d, 20)), (_f(d, 11), _f(d, 21)))
            stats["imported"] += 1
        elif k == "CIRCLE":
            model.circle((_f(d, 10), _f(d, 20)), _f(d, 40))
            stats["imported"] += 1
        elif k == "ARC":
            cx, cy, r = _f(d, 10), _f(d, 20), _f(d, 40)
            a0, a1 = _f(d, 50), _f(d, 51)
            sweep = (a1 - a0) % 360.0
            if r <= 0 or sweep <= 1e-9:
                stats["skipped"] += 1
                continue
            model.arc(_polar(cx, cy, r, a0), _polar(cx, cy, r, a0 + sweep / 2.0),
                      _polar(cx, cy, r, a0 + sweep))
            stats["imported"] += 1
        elif k == "TEXT":
            model.text((_f(d, 10), _f(d, 20)), d.get(1, ""), _f(d, 40, 5.0), _f(d, 50, 0.0))
            stats["imported"] += 1
        elif k == "LWPOLYLINE":
            xs, ys, pts = [], [], []
            for code, val in ch["verts"]:
                if code == 10:
                    if xs and ys:
                        pts.append((xs.pop(0), ys.pop(0)))
                    xs.append(float(val))
                else:
                    ys.append(float(val))
            if xs and ys:
                pts.append((xs[0], ys[0]))
            if len(pts) >= 2:
                model.polyline(pts, closed=bool(int(_f(d, 70)) & 1))
                stats["imported"] += 1
            else:
                stats["skipped"] += 1
        elif k == "POLYLINE":
            pending = {"pts": [], "closed": bool(int(_f(d, 70)) & 1)}
        elif k == "VERTEX" and pending is not None:
            pending["pts"].append((_f(d, 10), _f(d, 20)))
        elif k == "SEQEND" and pending is not None:
            if len(pending["pts"]) >= 2:
                model.polyline(pending["pts"], closed=pending["closed"])
                stats["imported"] += 1
            pending = None
        else:
            stats["skipped"] += 1
    model.current_layer = old_layer
    return stats


def load(path, model) -> dict:
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        return loads(fh.read(), model)
