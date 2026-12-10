"""VitaCAD - leitor DXF tolerante (ASCII, R12 a R2018). Sem Qt.

Duas etapas: parse(texto) -> Drawing (puro; se falhar nada e alterado) e apply(drawing, model).
Suporta LINE, CIRCLE, ARC, TEXT/ATTRIB, MTEXT, LWPOLYLINE/POLYLINE (bulge), INSERT/MINSERT
(aninhado), DIMENSION (via bloco), SOLID, 3DFACE, ELLIPSE, SPLINE (aproximada).
O restante e contado em stats["kinds"].
"""
from __future__ import annotations

import colorsys
import math
import re
from collections import Counter
from dataclasses import dataclass, field

MAX_DEPTH = 8
MAX_MINSERT = 5000
SKIP_SILENT = {"ATTDEF", "SEQEND", "VERTEX", "BLOCK", "ENDBLK", "ENDSEC", "EOF"}


class DxfReadError(ValueError):
    pass


@dataclass
class Prim:
    kind: str
    pts: list = field(default_factory=list)
    radius: float = 0.0
    closed: bool = False
    text: str = ""
    height: float = 0.0
    rotation: float = 0.0
    layer: str = "0"
    aci: int | None = None


@dataclass
class Drawing:
    layers: dict = field(default_factory=dict)
    prims: list = field(default_factory=list)
    stats: dict = field(default_factory=dict)
    dimstyles: list = field(default_factory=list)  # lista de dicts com dados do DIMSTYLE


def decode_bytes(raw: bytes) -> str:
    if raw[:22].startswith(b"AutoCAD Binary DXF"):
        raise DxfReadError("DXF binario nao suportado. Salve como DXF ASCII (texto).")
    if raw[:3] == b"\xef\xbb\xbf":
        raw = raw[3:]
    for enc in ("utf-8", "cp1252"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("latin-1", errors="replace")


def read_file(path) -> str:
    with open(path, "rb") as fh:
        return decode_bytes(fh.read())


def _pairs(text):
    lines = text.splitlines()
    out, i, n = [], 0, len(lines)
    while i < n - 1:
        try:
            code = int(lines[i].strip())
        except ValueError:
            i += 1
            continue
        out.append((code, lines[i + 1].strip()))
        i += 2
    return out


class _Ent:
    __slots__ = ("kind", "c", "verts")

    def __init__(self, kind):
        self.kind = kind
        self.c = []
        self.verts = []

    def get(self, code, default=None):
        for k, v in self.c:
            if k == code:
                return v
        return default

    def f(self, code, default=0.0):
        v = self.get(code)
        if v is None:
            return default
        try:
            return float(v.replace(",", "."))
        except ValueError:
            return default

    def i(self, code, default=0):
        return int(self.f(code, default))

    def all(self, code):
        return [v for k, v in self.c if k == code]


def _split(pairs, start):
    ents, cur, j = [], None, start
    while j < len(pairs):
        c, v = pairs[j]
        j += 1
        if c == 0:
            if v == "ENDSEC":
                break
            cur = _Ent(v)
            ents.append(cur)
        elif cur is not None:
            cur.c.append((c, v))
    return ents, j


def _group(ents):
    out, poly = [], None
    for e in ents:
        k = e.kind
        if k == "POLYLINE":
            poly = e
            out.append(e)
        elif k == "VERTEX" and poly is not None:
            poly.verts.append(e)
        elif k == "SEQEND":
            poly = None
        else:
            if k != "ATTRIB":
                poly = None
            out.append(e)
    return out


_ACI_BASE = {1: "#FF0000", 2: "#FFFF00", 3: "#00FF00", 4: "#00FFFF", 5: "#0000FF",
             6: "#FF00FF", 7: "#FFFFFF", 8: "#808080", 9: "#C0C0C0"}
_ACI_SV = [(1, 1), (.5, 1), (1, .65), (.5, .65), (1, .5), (.5, .5), (1, .3), (.5, .3), (1, .25), (.5, .25)]


def aci_to_hex(n: int) -> str:
    n = abs(int(n))
    if n in _ACI_BASE:
        return _ACI_BASE[n]
    if 10 <= n <= 249:
        s, v = _ACI_SV[(n - 10) % 10]
        r, g, b = colorsys.hsv_to_rgb(((n - 10) // 10) * 15.0 / 360.0, s, v)
        return "#%02X%02X%02X" % (round(r * 255), round(g * 255), round(b * 255))
    if 250 <= n <= 255:
        g = int(round(51 + (n - 250) * 40.8))
        return "#%02X%02X%02X" % (g, g, g)
    return "#FFFFFF"


def clean_text(s: str, mtext: bool = False) -> str:
    s = s or ""
    s = s.replace("%%d", "\u00b0").replace("%%D", "\u00b0").replace("%%p", "\u00b1").replace("%%P", "\u00b1")
    s = s.replace("%%c", "\u00d8").replace("%%C", "\u00d8")
    s = re.sub(r"%%[uUoO]", "", s)
    s = re.sub(r"\\U\+([0-9A-Fa-f]{4})", lambda m: chr(int(m.group(1), 16)), s)
    if mtext:
        s = s.replace("\\P", "\n").replace("\\~", " ")
        s = re.sub(r"\\S([^;^/#]*)[/^#]([^;]*);", lambda m: m.group(1) + "/" + m.group(2), s)
        s = re.sub(r"\\[ACFfHhQqTtWw][^;\\]*;", "", s)
        s = re.sub(r"\\[LlOoKk]", "", s)
        s = s.replace("\\\\", "\x00").replace("{", "").replace("}", "").replace("\x00", "\\")
    return s


def _est_width(text, h):
    return 0.6 * h * max(1, len(text))


IDENT = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)


def mat_mul(m2, m1):
    """Aplica m1 e depois m2. x' = a x + c y + e ; y' = b x + d y + f."""
    return (m2[0] * m1[0] + m2[2] * m1[1], m2[1] * m1[0] + m2[3] * m1[1],
            m2[0] * m1[2] + m2[2] * m1[3], m2[1] * m1[2] + m2[3] * m1[3],
            m2[0] * m1[4] + m2[2] * m1[5] + m2[4], m2[1] * m1[4] + m2[3] * m1[5] + m2[5])


def mat_pt(m, p):
    return (m[0] * p[0] + m[2] * p[1] + m[4], m[1] * p[0] + m[3] * p[1] + m[5])


def _arc_pts(cx, cy, r, a0, a1):
    sweep = (a1 - a0) % 360.0
    if sweep <= 1e-9:
        sweep = 360.0
    pt = lambda a: (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
    return [pt(a0), pt(a0 + sweep / 2.0), pt(a0 + sweep)]


def bulge_points(p1, p2, b, step_deg=5.0):
    """Pontos do arco com bulge b entre p1 e p2 (sem p1, terminando em p2)."""
    if abs(b) < 1e-9:
        return [p2]
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    L = math.hypot(dx, dy)
    if L < 1e-12:
        return [p2]
    h = (L / 2.0) * (1.0 - b * b) / (2.0 * b)
    cx = (p1[0] + p2[0]) / 2.0 - dy / L * h
    cy = (p1[1] + p2[1]) / 2.0 + dx / L * h
    r = math.hypot(p1[0] - cx, p1[1] - cy)
    a0 = math.atan2(p1[1] - cy, p1[0] - cx)
    sweep = 4.0 * math.atan(b)
    n = max(2, int(math.ceil(abs(math.degrees(sweep)) / step_deg)))
    out = [(cx + r * math.cos(a0 + sweep * i / n), cy + r * math.sin(a0 + sweep * i / n)) for i in range(1, n)]
    out.append(p2)
    return out


def _poly_from_verts(verts, closed):
    n = len(verts)
    if n == 0:
        return []
    pts = [(verts[0][0], verts[0][1])]
    for i in range(n if closed else n - 1):
        a, b = verts[i], verts[(i + 1) % n]
        seg = bulge_points((a[0], a[1]), (b[0], b[1]), a[2])
        if closed and i == n - 1:
            seg = seg[:-1]
        pts.extend(seg)
    return pts


def _dedupe(pts):
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) > 1e-12 or abs(p[1] - out[-1][1]) > 1e-12:
            out.append(p)
    return out


class _Ctx:
    def __init__(self, blocks, stats, kinds):
        self.blocks, self.stats, self.kinds = blocks, stats, kinds
        self.prims = []


def _aci_of(e, inherit):
    if e.get(62) is None:
        return None
    v = e.i(62)
    if v == 256:
        return None
    return inherit if v == 0 else v


def _convert(e, ctx, M, layer_ctx, aci_ctx, depth):
    k = e.kind
    layer = e.get(8, "0") or "0"
    if layer == "0" and layer_ctx:
        layer = layer_ctx
    aci = _aci_of(e, aci_ctx)
    flip = e.f(230, 1.0) < 0
    fx = (lambda p: (-p[0], p[1])) if flip else (lambda p: p)
    T = lambda p: mat_pt(M, fx(p))
    det = M[0] * M[3] - M[1] * M[2]
    sc = math.sqrt(abs(det))
    mrot = math.degrees(math.atan2(M[1], M[0]))

    def P(kind, **kw):
        ctx.prims.append(Prim(kind, layer=layer, aci=aci, **kw))

    if k == "LINE":
        P("line", pts=[mat_pt(M, (e.f(10), e.f(20))), mat_pt(M, (e.f(11), e.f(21)))])
    elif k == "CIRCLE":
        r = e.f(40)
        if r <= 0:
            ctx.kinds["CIRCLE(raio 0)"] += 1
            return
        c = (e.f(10), e.f(20))
        a, b = math.hypot(M[0], M[1]), math.hypot(M[2], M[3])
        if abs(a - b) <= 1e-6 * max(a, b, 1.0):
            P("circle", pts=[T(c)], radius=r * sc)
        else:
            P("poly", pts=[T((c[0] + r * math.cos(t), c[1] + r * math.sin(t)))
                           for t in [2 * math.pi * i / 72 for i in range(72)]], closed=True)
    elif k == "ARC":
        r = e.f(40)
        if r <= 0:
            ctx.kinds["ARC(raio 0)"] += 1
            return
        P("arc", pts=[T(p) for p in _arc_pts(e.f(10), e.f(20), r, e.f(50), e.f(51))])
    elif k in ("TEXT", "ATTRIB"):
        if k == "ATTRIB" and e.i(70) & 1:
            return
        s = clean_text(e.get(1, ""))
        if not s.strip():
            return
        h, rot, pos, h72 = e.f(40), e.f(50), (e.f(10), e.f(20)), e.i(72)
        if (h72 in (1, 2, 4) or e.i(73) in (1, 2, 3)) and e.get(11) is not None:
            pos = (e.f(11), e.f(21))
            w = _est_width(s, h or 2.5)
            sh = w / 2.0 if h72 in (1, 4) else (w if h72 == 2 else 0.0)
            pos = (pos[0] - sh * math.cos(math.radians(rot)), pos[1] - sh * math.sin(math.radians(rot)))
        P("text", pts=[T(pos)], text=s, height=h * sc, rotation=(180.0 - rot if flip else rot) + mrot)
    elif k == "MTEXT":
        s = clean_text("".join(e.all(3)) + (e.get(1, "") or ""), mtext=True)
        lines = s.split("\n")
        if not any(ln.strip() for ln in lines):
            return
        h = e.f(40) or 2.5
        rot = math.degrees(math.atan2(e.f(21), e.f(11))) if e.get(11) is not None else e.f(50)
        at, n, lead = e.i(71, 1), len(lines), 1.4 * h
        first = -h if at in (1, 2, 3) else (n * lead / 2.0 - h if at in (4, 5, 6) else (n - 1) * lead)
        ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        for idx, ln in enumerate(lines):
            if not ln.strip():
                continue
            off_n = first - idx * lead
            w = _est_width(ln, h)
            off_t = 0.0 if at in (1, 4, 7) else (-w / 2.0 if at in (2, 5, 8) else -w)
            x = e.f(10) + off_t * ca - off_n * sa
            y = e.f(20) + off_t * sa + off_n * ca
            P("text", pts=[T((x, y))], text=ln, height=h * sc,
              rotation=(180.0 - rot if flip else rot) + mrot)
    elif k == "LWPOLYLINE":
        verts, cur = [], None
        for c, v in e.c:
            if c == 10:
                cur = [float(v), 0.0, 0.0]
                verts.append(cur)
            elif c == 20 and cur is not None:
                cur[1] = float(v)
            elif c == 42 and cur is not None:
                cur[2] = float(v)
        closed = bool(e.i(70) & 1)
        pts = _dedupe([T(p) for p in _poly_from_verts([tuple(v) for v in verts], closed)])
        if len(pts) >= 2:
            P("poly", pts=pts, closed=closed and len(pts) >= 3)
        else:
            ctx.kinds["LWPOLYLINE(vazia)"] += 1
    elif k == "POLYLINE":
        fl = e.i(70)
        if fl & (16 | 64):
            ctx.kinds["POLYLINE(malha)"] += 1
            return
        verts = [(v.f(10), v.f(20), v.f(42)) for v in e.verts if not v.i(70) & 16]
        closed = bool(fl & 1)
        pts = _dedupe([T(p) for p in _poly_from_verts(verts, closed)])
        if len(pts) >= 2:
            P("poly", pts=pts, closed=closed and len(pts) >= 3)
        else:
            ctx.kinds["POLYLINE(vazia)"] += 1
    elif k in ("SOLID", "3DFACE", "TRACE"):
        q = [(e.f(10), e.f(20))]
        for a_, b_ in ((11, 21), (12, 22), (13, 23)):
            if e.get(a_) is not None:
                q.append((e.f(a_), e.f(b_)))
        if k != "3DFACE" and len(q) == 4:
            q = [q[0], q[1], q[3], q[2]]
        pts = _dedupe([T(p) if k != "3DFACE" else mat_pt(M, p) for p in q])
        if len(pts) >= 3:
            P("poly", pts=pts, closed=True)
    elif k == "ELLIPSE":
        cx, cy, mx, my = e.f(10), e.f(20), e.f(11), e.f(21)
        ratio, t0, t1 = e.f(40, 1.0), e.f(41, 0.0), e.f(42, 2 * math.pi)
        sweep = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        n = max(24, int(sweep / (2 * math.pi) * 96))
        pts = [mat_pt(M, (cx + mx * math.cos(t0 + sweep * i / n) - my * ratio * math.sin(t0 + sweep * i / n),
                          cy + my * math.cos(t0 + sweep * i / n) + mx * ratio * math.sin(t0 + sweep * i / n)))
               for i in range(n + 1)]
        full = abs(sweep - 2 * math.pi) < 1e-6
        P("poly", pts=_dedupe(pts[:-1] if full else pts), closed=full)
    elif k == "SPLINE":
        fit = list(zip([float(v) for v in e.all(11)], [float(v) for v in e.all(21)]))
        ctrl = list(zip([float(v) for v in e.all(10)], [float(v) for v in e.all(20)]))
        pts = _dedupe([mat_pt(M, p) for p in (fit or ctrl)])
        if len(pts) >= 2:
            ctx.kinds["SPLINE(aproximada)"] += 1
            P("poly", pts=pts, closed=bool(e.i(70) & 1) and len(pts) >= 3)
    elif k in ("INSERT", "DIMENSION"):
        blk = ctx.blocks.get(e.get(2, ""))
        if blk is None:
            ctx.kinds[k + "(bloco ausente)"] += 1
            return
        if depth >= MAX_DEPTH:
            ctx.kinds[k + "(aninhamento)"] += 1
            return
        base, sub = blk
        if k == "DIMENSION":
            mats = [M]
        else:
            sx, sy = e.f(41, 1.0) or 1.0, e.f(42, 1.0) or 1.0
            rot = e.f(50)
            cols, rows = max(1, e.i(70, 1)), max(1, e.i(71, 1))
            dc, dr = e.f(44), e.f(45)
            if cols * rows > MAX_MINSERT:
                cols = rows = 1
            ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
            mats = []
            for ri in range(rows):
                for ci in range(cols):
                    ox, oy = ci * dc, ri * dr
                    ins = (e.f(10) + ox * ca - oy * sa, e.f(20) + ox * sa + oy * ca)
                    m = mat_mul((1, 0, 0, 1, ins[0], ins[1]),
                                mat_mul((ca, sa, -sa, ca, 0, 0),
                                        mat_mul((sx, 0, 0, sy, 0, 0), (1, 0, 0, 1, -base[0], -base[1]))))
                    if flip:
                        m = mat_mul((-1, 0, 0, 1, 0, 0), m)
                    mats.append(mat_mul(M, m))
            ctx.stats["inserts"] += len(mats)
        for m in mats:
            for se in sub:
                _convert(se, ctx, m, layer, aci, depth + 1)
    elif k in SKIP_SILENT:
        return
    else:
        ctx.kinds[k] += 1


def parse(text: str) -> Drawing:
    pairs = _pairs(text)
    if not pairs:
        raise DxfReadError("Arquivo vazio ou nao e um DXF.")
    sections, header = {}, {}
    i, n = 0, len(pairs)
    while i < n:
        if pairs[i] == (0, "SECTION") and i + 1 < n and pairs[i + 1][0] == 2:
            name = pairs[i + 1][1].upper()
            if name == "HEADER":
                j, cur = i + 2, None
                while j < n and pairs[j] != (0, "ENDSEC"):
                    c, v = pairs[j]
                    if c == 9:
                        cur = v
                    elif cur is not None and cur not in header:
                        header[cur] = (c, v)
                    j += 1
                i = j
            else:
                ents, j = _split(pairs, i + 2)
                sections[name] = ents
                i = j
        else:
            i += 1
    if "ENTITIES" not in sections:
        raise DxfReadError("Secao ENTITIES nao encontrada (nao parece um DXF ASCII valido).")
    layers = {}
    dimstyles = []
    for e in sections.get("TABLES", []):
        if e.kind == "LAYER" and e.get(2):
            aci = e.i(62, 7)
            layers[e.get(2)] = {"aci": abs(aci) or 7, "linetype": (e.get(6, "CONTINUOUS") or "CONTINUOUS").upper(),
                                "off": aci < 0 or bool(e.i(70) & 1)}
        elif e.kind == "DIMSTYLE" and e.get(2):
            # Importa registro DIMSTYLE
            dimstyles.append(_parse_dimstyle_record(e))
    blocks, cur_name, cur_base, cur_list = {}, None, (0.0, 0.0), []
    for e in sections.get("BLOCKS", []):
        if e.kind == "BLOCK":
            cur_name, cur_base, cur_list = e.get(2, ""), (e.f(10), e.f(20)), []
        elif e.kind == "ENDBLK":
            if cur_name:
                blocks[cur_name] = (cur_base, _group(cur_list))
            cur_name = None
        elif cur_name is not None:
            cur_list.append(e)
    stats, kinds = Counter(), Counter()
    ctx = _Ctx(blocks, stats, kinds)
    for e in _group(sections["ENTITIES"]):
        try:
            _convert(e, ctx, IDENT, None, None, 0)
        except Exception as exc:
            kinds["%s(erro: %s)" % (e.kind, type(exc).__name__)] += 1
    ctx.prims = [pr for pr in ctx.prims if all(math.isfinite(c) for p in pr.pts for c in p)]
    xs = [p[0] for pr in ctx.prims for p in pr.pts]
    ys = [p[1] for pr in ctx.prims for p in pr.pts]
    extent = (min(xs), min(ys), max(xs), max(ys)) if xs else None
    units = header.get("$INSUNITS")
    d = Drawing(layers=layers, prims=ctx.prims)
    d.stats = {"primitives": len(ctx.prims), "skipped": sum(kinds.values()), "kinds": dict(kinds),
               "blocks": len(blocks), "inserts": stats["inserts"], "extent": extent,
               "insunits": int(float(units[1])) if units else None}
    d.dimstyles = dimstyles
    return d


def parse_file(path) -> Drawing:
    return parse(read_file(path))


_LT_OK = {"CONTINUOUS", "DASHED", "HIDDEN", "CENTER", "DASHDOT", "PHANTOM", "DOTTED"}


def apply(drawing: Drawing, model) -> dict:
    # Importa DIMSTYLEs se o modelo suportar
    if hasattr(model, "dimstyles") and drawing.dimstyles:
        from model.dimstyle import DimStyle
        for ds in drawing.dimstyles:
            try:
                # Cria DimStyle a partir dos dados importados
                style_data = {k: v for k, v in ds.items() if k != "name"}
                style_data["name"] = ds.get("name", "IMPORTED")
                st = DimStyle(**style_data)
                model.dimstyles.styles[st.name] = st
            except Exception:
                pass  # ignora erros em estilos individuais
    
    used = {pr.layer for pr in drawing.prims} | {"0"}
    names, layer_aci = {}, {}
    for raw in used:
        info = drawing.layers.get(raw, {"aci": 7, "linetype": "CONTINUOUS", "off": False})
        lt = info["linetype"] if info["linetype"] in _LT_OK else "CONTINUOUS"
        lay = model.add_layer(raw, aci_to_hex(info["aci"]), lt, 0.25)
        names[raw], layer_aci[raw] = lay.name, info["aci"]
        if info.get("off") and lay.name != "0":
            lay.visible = False
    prev = model.current_layer
    count = 0
    from model import geom
    for pr in drawing.prims:
        eid = None
        try:
            if pr.kind == "line":
                eid = model.line(pr.pts[0], pr.pts[1])
            elif pr.kind == "circle":
                eid = model.circle(pr.pts[0], pr.radius)
            elif pr.kind == "arc":
                if geom.circle_from_3pts(*pr.pts) is not None:
                    eid = model.arc(*pr.pts)
            elif pr.kind == "poly":
                eid = model.polyline(pr.pts, closed=pr.closed)
            elif pr.kind == "text":
                h = pr.height if pr.height > 0 else float(getattr(model, "text_height", 5.0))
                eid = model.text(pr.pts[0], pr.text, h, pr.rotation)
        except Exception:
            eid = None
        if eid is None:
            continue
        e = model.entities[eid]
        e.layer = names.get(pr.layer, "0")
        if pr.aci is not None and pr.aci != layer_aci.get(pr.layer) and hasattr(e, "color"):
            e.color = aci_to_hex(pr.aci)
        count += 1
    model.current_layer = prev if prev in model.layers else "0"
    out = dict(drawing.stats)
    out["imported"] = count
    out["skipped"] = out.get("skipped", 0) + (out.get("primitives", 0) - count)
    out["layers"] = len(names)
    return out


def _parse_dimstyle_record(e):
    """Extrai dados de um registro DIMSTYLE da seção TABLES."""
    data = {"name": e.get(2, "STANDARD")}
    
    field_map = {
        "scale": (40, float, 1.0),
        "arrow_size": (41, float, 2.5),
        "ext_offset": (42, float, 1.0),
        "ext_overshoot": (44, float, 1.5),
        "decimals": (78, int, 2),
        "text_height": (140, float, 2.5),
        "gap": (147, float, 0.8),
    }
    
    for key, (code, converter, default) in field_map.items():
        val = e.get(code)
        if val is not None:
            try:
                data[key] = converter(val)
            except (ValueError, TypeError):
                data[key] = default
        else:
            data[key] = default
    
    return data


def summary_lines(stats: dict) -> list:
    lines = ["DXF importado: %d entidade(s), %d ignorada(s); %d bloco(s), %d insercao(oes) expandida(s)."
             % (stats.get("imported", 0), stats.get("skipped", 0), stats.get("blocks", 0), stats.get("inserts", 0))]
    ext = stats.get("extent")
    if ext:
        lines.append("Extensao: X [%.3f ... %.3f] | Y [%.3f ... %.3f]" % (ext[0], ext[2], ext[1], ext[3]))
    kinds = stats.get("kinds") or {}
    if kinds:
        lines.append("Ignoradas por tipo: " + ", ".join("%s x%d" % (k, v) for k, v in
                                                          sorted(kinds.items(), key=lambda kv: -kv[1])))
    return lines
