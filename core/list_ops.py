"""VitaCAD - LIST: dados das entidades (estilo AutoCAD) em forma estruturada e em texto. Sem Qt.

entity_data() devolve numeros (4 casas) para o assistente e relatorios; format_entity() gera o
texto do comando LIST. Unidades = unidades do desenho; Z sempre 0.0000 (CAD 2D).
"""
from __future__ import annotations

import math
import re
import unicodedata

from model import geom

KINDS = ["circle", "line", "polyline", "arc", "text", "hatch", "dimension", "insert"]
LABELS = {"line": "LINE", "circle": "CIRCLE", "arc": "ARC", "polyline": "LWPOLYLINE", "text": "TEXT",
          "hatch": "HATCH", "dimension": "DIMENSION", "insert": "INSERT", "point": "POINT"}
_STEMS = [("circul", "circle"), ("circle", "circle"), ("circ", "circle"), ("polilinh", "polyline"),
          ("polyline", "polyline"), ("pline", "polyline"), ("lwpoly", "polyline"), ("linha", "line"),
          ("line", "line"), ("arco", "arc"), ("arc", "arc"), ("texto", "text"), ("text", "text"),
          ("hachur", "hatch"), ("hatch", "hatch"), ("cota", "dimension"), ("dimens", "dimension"),
          ("bloco", "insert"), ("insert", "insert"), ("block", "insert")]


def strip_accents(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", str(s)) if unicodedata.category(c) != "Mn")


def normalize_kind(word):
    w = strip_accents(word).lower().strip()
    if not w:
        return None
    for stem, k in _STEMS:
        if w.startswith(stem):
            return k
    return None


def _r(v, n=4):
    return round(float(v), n)


def _pt(p):
    return [_r(p[0]), _r(p[1])]


def _length(pts, closed):
    if len(pts) < 2:
        return 0.0
    s = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    return s + (math.dist(pts[-1], pts[0]) if closed else 0.0)


def _area(pts):
    s = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2.0


def entity_data(model, eid, vertex_limit=None, include_uid=False):
    e = model.entities.get(eid)
    if e is None:
        return None
    d = {"id": eid, "kind": e.kind, "layer": e.layer}
    if include_uid and getattr(e, "uid", None):
        d["uid"] = e.uid
    pts = list(e.points)
    k = e.kind
    if k == "circle" and pts:
        r = float(e.radius)
        d.update(center=_pt(pts[0]), radius=_r(r), diameter=_r(2 * r),
                 circumference=_r(2 * math.pi * r), area=_r(math.pi * r * r))
    elif k == "line" and len(pts) >= 2:
        (x1, y1), (x2, y2) = pts[0], pts[1]
        d.update(start=_pt(pts[0]), end=_pt(pts[1]), length=_r(math.dist(pts[0], pts[1])),
                 angle_deg=_r(math.degrees(math.atan2(y2 - y1, x2 - x1)) % 360.0),
                 delta=[_r(x2 - x1), _r(y2 - y1)])
    elif k == "arc" and len(pts) >= 3:
        ad = geom.arc_data(pts[0], pts[1], pts[2])
        if ad is None:
            d.update(points=[_pt(p) for p in pts])
        else:
            (cx, cy), r, a1, span = ad
            a0, a_end = (a1, a1 + span) if span >= 0 else (a1 + span, a1)
            d.update(center=_pt((cx, cy)), radius=_r(r), start_angle=_r(a0 % 360.0), end_angle=_r(a_end % 360.0),
                     span_deg=_r(abs(span)), length=_r(abs(math.radians(span)) * r),
                     start=_pt(pts[0]), end=_pt(pts[2]))
    elif k in ("polyline", "hatch"):
        closed = bool(e.closed) or k == "hatch"
        d.update(closed=closed, n_vertices=len(pts), length=_r(_length(pts, closed)))
        if closed and len(pts) >= 3:
            d["area"] = _r(_area(pts))
        if k == "hatch":
            d.update(pattern=e.pattern, hatch_angle=_r(e.hatch_angle), hatch_spacing=_r(e.hatch_spacing))
        lim = len(pts) if vertex_limit is None else vertex_limit
        if len(pts) <= lim:
            d["vertices"] = [_pt(p) for p in pts]
    elif k == "text" and pts:
        d.update(position=_pt(pts[0]), height=_r(e.height), rotation=_r(e.rotation), text=e.text)
    elif k == "dimension":
        d.update(dim_kind=getattr(e, "dim_kind", ""), points=[_pt(p) for p in pts], text=getattr(e, "text", ""))
    elif k == "insert" and pts:
        d.update(block=getattr(e, "block_name", ""), position=_pt(pts[0]), scale=_r(getattr(e, "scale", 1.0)),
                 rotation=_r(getattr(e, "rotation", 0.0)))
    else:
        d["points"] = [_pt(p) for p in pts]
    return d


def _xyz(label, p):
    return "%-14s X= %12.4f  Y= %12.4f  Z= %12.4f" % (label, p[0], p[1], 0.0)


def format_entity(model, eid, vertex_limit=30):
    d = entity_data(model, eid, vertex_limit=10 ** 9)
    if d is None:
        return ["ID %s inexistente." % eid]
    e = model.entities[eid]
    ind = " " * 12
    head = "%-12s Layer: %-14s ID: %d" % (LABELS.get(d["kind"], d["kind"].upper()), d["layer"], eid)
    out = [head]
    uid = getattr(e, "uid", None)
    if uid:
        out.append(ind + "UID: " + uid)
    k = d["kind"]
    if k == "circle":
        out += [ind + _xyz("Center point:", d["center"]), ind + "Radius:         %.4f" % d["radius"],
                ind + "Diameter:       %.4f" % d["diameter"], ind + "Circumference: %.4f" % d["circumference"],
                ind + "Area:           %.4f" % d["area"]]
    elif k == "line":
        out += [ind + _xyz("From point:", d["start"]), ind + _xyz("To point:", d["end"]),
                ind + "Length:         %.4f" % d["length"],
                ind + "Angle in XY Plane: %.4f" % d["angle_deg"],
                ind + "Delta X: %.4f   Delta Y: %.4f" % tuple(d["delta"])]
    elif k == "arc" and "center" in d:
        out += [ind + _xyz("Center point:", d["center"]), ind + "Radius:         %.4f" % d["radius"],
                ind + "Start angle:    %.4f" % d["start_angle"], ind + "End angle:      %.4f" % d["end_angle"],
                ind + "Length:         %.4f" % d["length"], ind + _xyz("Start point:", d["start"]),
                ind + _xyz("End point:", d["end"])]
    elif k in ("polyline", "hatch"):
        out.append(ind + ("%s, %d vertices" % ("Closed" if d["closed"] else "Open", d["n_vertices"])))
        if k == "hatch":
            out.append(ind + "Pattern: %s  Angle: %.4f  Spacing: %.4f" % (d["pattern"], d["hatch_angle"], d["hatch_spacing"]))
        out.append(ind + ("Perimeter:      %.4f" if d["closed"] else "Length:         %.4f") % d["length"])
        if "area" in d:
            out.append(ind + "Area:           %.4f" % d["area"])
        pts = e.points
        for i, p in enumerate(pts[:vertex_limit], 1):
            out.append(ind + _xyz("Vertex %d:" % i, p))
        if len(pts) > vertex_limit:
            out.append(ind + "... +%d vertices (use UIDREPORT para o CSV completo)" % (len(pts) - vertex_limit))
    elif k == "text":
        out += [ind + _xyz("Insertion pt:", d["position"]), ind + "Height:         %.4f   Rotation: %.4f" %
                (d["height"], d["rotation"]), ind + 'Text: "%s"' % d["text"]]
    elif k == "dimension":
        out.append(ind + "Type: %s   Text: %s" % (d.get("dim_kind", ""), d.get("text", "")))
        for i, p in enumerate(d["points"], 1):
            out.append(ind + _xyz("Point %d:" % i, p))
    elif k == "insert":
        out += [ind + 'Block name: "%s"' % d["block"], ind + _xyz("Insertion pt:", d["position"]),
                ind + "Scale: %.4f   Rotation: %.4f" % (d["scale"], d["rotation"])]
    else:
        for i, p in enumerate(d.get("points", []), 1):
            out.append(ind + _xyz("Point %d:" % i, p))
    return out


def select_ids(model, ids=None, kind=None, layer=None):
    kind = normalize_kind(kind) if kind and kind != "any" else None
    layer = (layer or "").strip().lower()
    out = []
    for eid in sorted(model.entities if ids is None else (i for i in ids if i in model.entities)):
        e = model.entities[eid]
        if kind and e.kind != kind:
            continue
        if layer and e.layer.lower() != layer:
            continue
        out.append(eid)
    return out


def summary(model, ids):
    cnt = {}
    for i in ids:
        k = model.entities[i].kind
        cnt[k] = cnt.get(k, 0) + 1
    return dict(sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0])))


def summary_text(model, ids):
    s = summary(model, ids)
    return ", ".join("%d %s" % (n, LABELS.get(k, k.upper())) for k, n in s.items()) or "nenhum"


# ---------------------------------------------------------------- roteamento PT-BR (assistente)
_EXCLUDE = re.compile(r"tabela|quadro|roteiro|memorial|azimut|rumo|fecha|sobrepos|desmembr|utm|geogr|norte")
_DATA = re.compile(r"coordenad|centro|liste|listar|lista\b|quais|dados|propriedad|detalh|raio|diametro|"
                   r"comprimento|vertice|quantos|quantas|contar|conte|quantidade|\blist\b")


_DRAW_VERBS = re.compile(r"\b(desenhe|desenhar|desenha|crie|criar|trace|tracar|insira|inserir)\b")
_LIST_VERBS = re.compile(r"\b(liste|listar|lista|list|conte|contar|quantos|quantas)\b")


def route_text(text):
    """Retorna dict(kind, selection_only) se o pedido e uma listagem/contagem de entidades, senao None."""
    t = strip_accents(text).lower()
    if _DRAW_VERBS.search(t) and not _LIST_VERBS.search(t):      # "desenhe um circulo de raio 5" nao e listagem
        return None
    if _EXCLUDE.search(t) and not re.search(r"\b(liste|listar|lista|conte|contar|quantos|quantas)\b", t):
        return None
    kind = None
    for stem, k in _STEMS:
        if re.search(r"\b" + stem, t):
            kind = k
            break
    sel = bool(re.search(r"selecion", t))
    if kind and _DATA.search(t):
        return {"kind": kind, "selection_only": sel}
    if re.search(r"\b(liste|listar|lista|list)\b", t) and re.search(r"entidade|objeto|desenho|selecion|tudo|todos", t):
        return {"kind": "any", "selection_only": sel}
    return None
