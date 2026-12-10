# -*- coding: utf-8 -*-
"""VitaCAD - quadro de propriedades (logica pura, sem Qt). Fase A.

build_sections(model, ids) devolve [(titulo, [(rotulo, valor_texto), ...]), ...] para uma, varias ou nenhuma entidade selecionada.
Nao altera o modelo. Le atributos de forma tolerante (com e sem '_' no nome) e nunca levanta excecao por entidade estranha.
Pontos topograficos (model.survey_points) sao reconhecidos pelos ids das entidades que os desenham; atributos livres do ponto
(p.attrs: sigmas, ratio, Q, hora, referencia da altura...) aparecem em "Ponto topografico".
Altura: se p.attrs['height_ref'] indicar elipsoidal, o quadro sinaliza a pendencia de conversao (hgeoHNOR).
"""
from __future__ import annotations

import math

QLABEL = {1: "Fixa", 2: "Flutuante", 3: "SBAS", 4: "DGPS", 5: "Single", 6: "PPP"}
ATTR_LABELS = {
    "sdn": "σ Norte (m)", "sde": "σ Este (m)", "sdu": "σ Altura (m)", "sdne": "σ NE (m)", "sdeu": "σ EU (m)", "sdun": "σ UN (m)",
    "sigman": "σ Norte (m)", "sigmae": "σ Este (m)", "sigmau": "σ Altura (m)", "sigmah": "σ Altura (m)",
    "ratio": "Ratio (AR)", "q": "Qualidade (Q)", "ns": "Nº de satélites", "age": "Idade da correção (s)",
    "time": "Hora (GPST)", "gpst": "Hora (GPST)", "lat": "Latitude (°)", "lon": "Longitude (°)", "hellip": "Altura elipsoidal (m)",
    "heightref": "Referência da altura", "source": "Origem",
}


def g(o, *names, default=None):
    for n in names:
        if hasattr(o, n):
            v = getattr(o, n)
            if v is not None:
                return v
    return default


def fmt(v, n=4):
    try:
        return "%.*f" % (n, float(v))
    except (TypeError, ValueError):
        return str(v)


def dms(deg):
    d = float(deg) % 360.0
    total = round(d * 3600.0, 2)
    dd, rem = divmod(total, 3600.0)
    mm, ss = divmod(rem, 60.0)
    if ss >= 59.995:
        ss, mm = 0.0, mm + 1
    if mm >= 60:
        mm, dd = 0, dd + 1
    return "%d°%02d'%05.2f\"" % (int(dd) % 360, int(mm), ss)


def xy(p):
    try:
        return "%s ; %s" % (fmt(p[0]), fmt(p[1]))
    except (TypeError, IndexError):
        return "-"


def pts_of(e):
    out = []
    for p in g(e, "points", default=[]) or []:
        try:
            out.append((float(p[0]), float(p[1])))
        except (TypeError, ValueError, IndexError):
            continue
    return out


def seg_length(pts, closed=False):
    if len(pts) < 2:
        return 0.0
    s = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    return s + (math.dist(pts[-1], pts[0]) if closed and len(pts) > 2 else 0.0)


def poly_area(pts):
    if len(pts) < 3:
        return 0.0
    s = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2.0


def centroid(pts):
    if not pts:
        return None
    a2 = 0.0
    cx = cy = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        c = x1 * y2 - x2 * y1
        a2 += c
        cx += (x1 + x2) * c
        cy += (y1 + y2) * c
    if abs(a2) < 1e-12:
        return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
    return (cx / (3.0 * a2), cy / (3.0 * a2))


def arc_from3(p1, p2, p3):
    ax, ay = p1
    bx, by = p2
    cx, cy = p3
    d = 2.0 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-12:
        return None
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
    r = math.hypot(ax - ux, ay - uy)
    a1, a2, a3 = (round(math.degrees(math.atan2(p[1] - uy, p[0] - ux)), 9) % 360.0 for p in (p1, p2, p3))
    ccw13 = (a3 - a1) % 360.0
    if (a2 - a1) % 360.0 <= ccw13:
        start, span = a1, ccw13
    else:
        start, span = a3, (a1 - a3) % 360.0
    return ux, uy, r, start, (start + span) % 360.0, span


def _color_text(e, model):
    c = g(e, "color", default="BYLAYER")
    if str(c).upper() in ("BYLAYER", "PORCAMADA"):
        lay = (g(model, "layers", default={}) or {}).get(g(e, "layer", default=0))
        lc = g(lay, "color") if lay is not None else None
        return "PorCamada" + (" (%s)" % lc if lc else "")
    return str(c)


def _lt_text(e):
    lt = str(g(e, "linetype", "line_type", default="BYLAYER"))
    return "PorCamada" if lt.upper() in ("BYLAYER", "PORCAMADA", "") else lt


def _lw_text(e):
    lw = g(e, "line_weight", "lineweight", default=-1.0)
    try:
        return "PorCamada" if float(lw) < 0 else "%.2f mm" % float(lw)
    except (TypeError, ValueError):
        return str(lw)


def _survey_map(model):
    sp = g(model, "survey_points", "surveypoints", default={}) or {}
    out = {}
    try:
        for p in sp.values():
            for i in g(p, "ids", default=[]) or []:
                out[i] = p
    except AttributeError:
        pass
    return out


def _key(k):
    return str(k).lower().replace("_", "").replace(" ", "")


def point_section(p, model=None):
    attrs = g(p, "attrs", default={}) or (g(model, "point_attrs", default={}) or {}).get(g(p, "name", default=""), {}) or {}
    ref = ""
    for k, v in attrs.items():
        if _key(k) == "heightref":
            ref = str(v)
    elip = ref.lower().startswith(("elip", "ellip"))
    z = g(p, "z", default=0.0)
    rows = [("Nome", str(g(p, "name", default="-"))), ("X (Este)", fmt(g(p, "x", default=0.0))), ("Y (Norte)", fmt(g(p, "y", default=0.0))),
            ("Altitude (Z)" + (" elipsoidal" if elip else ""), fmt(z))]
    num, zo = g(p, "number"), g(p, "z_ortho")
    if num is not None:
        rows.insert(1, ("Número", str(num)))
    if zo is not None:
        rows.append(("Altitude ortométrica", fmt(zo)))
    if not ref:
        rows.append(("Referência da altura", "não informada"))
    code, desc = g(p, "code", default=""), g(p, "desc", default="")
    if code:
        rows.append(("Código", str(code)))
    if desc:
        rows.append(("Descrição", str(desc)))
    for k, v in attrs.items():
        lab = ATTR_LABELS.get(_key(k), str(k))
        if _key(k) == "q":
            try:
                v = "%s (%s)" % (v, QLABEL.get(int(v), "?"))
            except (TypeError, ValueError):
                pass
        elif isinstance(v, float):
            v = fmt(v, 4 if abs(v) < 1000 else 3)
        rows.append((lab, str(v)))
    if elip:
        rows.append(("Pendência", "altura elipsoidal: falta converter para altitude ortométrica/normal (hgeoHNOR)"))
    return ("Ponto topográfico", rows)


def geometry_rows(e):
    k = str(g(e, "kind", default="?"))
    pts = pts_of(e)
    rows = []
    if k == "line" and len(pts) >= 2:
        (x1, y1), (x2, y2) = pts[0], pts[1]
        ang = math.degrees(math.atan2(y2 - y1, x2 - x1)) % 360.0
        rows += [("Ponto inicial", xy(pts[0])), ("Ponto final", xy(pts[1])), ("Δ X ; Δ Y", "%s ; %s" % (fmt(x2 - x1), fmt(y2 - y1))),
                 ("Comprimento", fmt(math.dist(pts[0], pts[1]))), ("Ângulo no plano XY", fmt(ang) + "°"),
                 ("Azimute (do Norte)", dms(90.0 - ang))]
    elif k in ("polyline", "hatch"):
        closed = bool(g(e, "closed", default=False)) or k == "hatch"
        rows.append(("Vértices", str(len(pts))))
        if pts:
            rows += [("Primeiro vértice", xy(pts[0])), ("Último vértice", xy(pts[-1]))]
        rows.append(("Fechada", "Sim" if closed else "Não"))
        ln = seg_length(pts, closed)
        rows.append(("Perímetro total" if closed else "Comprimento total", fmt(ln)))
        if closed and len(pts) >= 3:
            rows.append(("Área total", fmt(poly_area(pts))))
            c = centroid(pts)
            if c:
                rows.append(("Centróide", xy(c)))
        segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
        if segs:
            rows += [("Menor segmento", fmt(min(segs))), ("Maior segmento", fmt(max(segs)))]
        if k == "hatch":
            rows += [("Padrão", str(g(e, "pattern", default="-"))), ("Ângulo da hachura", fmt(g(e, "hatch_angle", "hatchangle", default=0.0))),
                     ("Espaçamento", fmt(g(e, "hatch_spacing", "hatchspacing", default=0.0)))]
    elif k == "circle" and pts:
        r = float(g(e, "radius", default=0.0))
        rows += [("Centro", xy(pts[0])), ("Raio", fmt(r)), ("Diâmetro", fmt(2 * r)), ("Circunferência", fmt(2 * math.pi * r)),
                 ("Área", fmt(math.pi * r * r))]
    elif k == "arc" and len(pts) >= 3:
        a = arc_from3(pts[0], pts[1], pts[2])
        if a is None:
            rows.append(("Pontos", "; ".join(xy(p) for p in pts)))
        else:
            cx, cy, r, s, en, span = a
            rows += [("Centro", xy((cx, cy))), ("Raio", fmt(r)), ("Ângulo inicial", fmt(s) + "°"), ("Ângulo final", fmt(en) + "°"),
                     ("Abertura", fmt(span) + "°"), ("Comprimento do arco", fmt(math.radians(span) * r)),
                     ("Corda", fmt(math.dist(pts[0], pts[2]))), ("Ponto inicial", xy(pts[0])), ("Ponto final", xy(pts[2]))]
    elif k == "text" and pts:
        rows += [("Conteúdo", str(g(e, "text", default="")).replace("\n", " ")), ("Posição", xy(pts[0])),
                 ("Altura do texto", fmt(g(e, "height", default=0.0))), ("Rotação", fmt(g(e, "rotation", default=0.0)) + "°")]
    elif k == "insert" and pts:
        rows += [("Bloco", str(g(e, "block_name", "blockname", default="-"))), ("Posição", xy(pts[0])),
                 ("Escala", fmt(g(e, "scale", default=1.0))), ("Rotação", fmt(g(e, "rotation", default=0.0)) + "°")]
    elif k == "dimension":
        rows += [("Tipo de cota", str(g(e, "dim_kind", "dimkind", default="-"))), ("Valor/Texto", str(g(e, "text", default="")))]
        for i, p in enumerate(pts, 1):
            rows.append(("Ponto %d" % i, xy(p)))
    else:
        for i, p in enumerate(pts[:20], 1):
            rows.append(("Ponto %d" % i, xy(p)))
    if pts:
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        if k == "circle":
            r = float(g(e, "radius", default=0.0))
            xs, ys = [xs[0] - r, xs[0] + r], [ys[0] - r, ys[0] + r]
        rows.append(("Extensão (X ; Y)", "%s ; %s" % (fmt(max(xs) - min(xs)), fmt(max(ys) - min(ys)))))
    return rows


def _ent_len(e):
    k, pts = g(e, "kind", default=""), pts_of(e)
    if k == "line" and len(pts) >= 2:
        return math.dist(pts[0], pts[1])
    if k == "polyline":
        return seg_length(pts, bool(g(e, "closed", default=False)))
    if k == "arc" and len(pts) >= 3:
        a = arc_from3(*pts[:3])
        return math.radians(a[5]) * a[2] if a else 0.0
    return 0.0


def _ent_area(e):
    k, pts = g(e, "kind", default=""), pts_of(e)
    if k == "circle":
        return math.pi * float(g(e, "radius", default=0.0)) ** 2
    if k == "hatch" or (k == "polyline" and g(e, "closed", default=False)):
        return poly_area(pts)
    return 0.0


def _general(e, model, eid):
    rows = [("Tipo", str(g(e, "kind", default="?")).upper()), ("Camada", str(g(e, "layer", default="-"))), ("Cor", _color_text(e, model)),
            ("Tipo de linha", _lt_text(e)), ("Espessura", _lw_text(e)), ("ID", str(eid))]
    uid = g(e, "uid")
    if uid:
        rows.append(("UID", str(uid)))
    org = g(e, "origin")
    if org:
        rows.append(("Origem", str(org)))
    return rows


def drawing_summary(model):
    ents = g(model, "entities", default={}) or {}
    kinds = {}
    for e in ents.values():
        k = str(g(e, "kind", default="?"))
        kinds[k] = kinds.get(k, 0) + 1
    rows = [("Objetos", str(len(ents))), ("Camadas", str(len(g(model, "layers", default={}) or {}))), ("Camada corrente", str(g(model, "current_layer", "currentlayer", default="-")))]
    rows += [("  " + k, str(n)) for k, n in sorted(kinds.items(), key=lambda kv: -kv[1])]
    sp = g(model, "survey_points", "surveypoints", default={}) or {}
    if sp:
        rows.append(("Pontos topográficos", str(len(sp))))
    try:
        b = model.bounds
        b = b() if callable(b) else b
        if b:
            rows.append(("Extensão (X ; Y)", "%s ; %s" % (fmt(b[2] - b[0], 1), fmt(b[3] - b[1], 1))))
    except Exception:                                           # noqa: BLE001
        pass
    return [("Desenho (nada selecionado)", rows)]


def build_sections(model, ids):
    ents = g(model, "entities", default={}) or {}
    sel = [(i, ents[i]) for i in sorted(ids or []) if i in ents]
    if not sel:
        return drawing_summary(model)
    smap = _survey_map(model)
    if len(sel) == 1:
        eid, e = sel[0]
        out = [("Geral", _general(e, model, eid)), ("Geometria", geometry_rows(e))]
        if eid in smap:
            out.insert(1, point_section(smap[eid], model))
        return out
    kinds, layers, pts_sel = {}, set(), {}
    for eid, e in sel:
        k = str(g(e, "kind", default="?"))
        kinds[k] = kinds.get(k, 0) + 1
        layers.add(str(g(e, "layer", default="-")))
        if eid in smap:
            pts_sel[id(smap[eid])] = smap[eid]
    rows = [("Objetos selecionados", str(len(sel)))]
    rows += [("  " + k, str(n)) for k, n in sorted(kinds.items(), key=lambda kv: -kv[1])]
    rows.append(("Camada", next(iter(layers)) if len(layers) == 1 else "*VÁRIAS* (%d)" % len(layers)))
    ln = sum(_ent_len(e) for _i, e in sel)
    ar = sum(_ent_area(e) for _i, e in sel)
    rows += [("Comprimento total (linhas, polilinhas, arcos)", fmt(ln)), ("Área total (fechados, círculos, hachuras)", fmt(ar))]
    allp = []
    for _i, e in sel:
        ps = pts_of(e)
        if g(e, "kind", default="") == "circle" and ps:
            r = float(g(e, "radius", default=0.0))
            ps = [(ps[0][0] - r, ps[0][1] - r), (ps[0][0] + r, ps[0][1] + r)]
        allp += ps
    if allp:
        xs, ys = [p[0] for p in allp], [p[1] for p in allp]
        rows += [("Extensão (X ; Y)", "%s ; %s" % (fmt(max(xs) - min(xs)), fmt(max(ys) - min(ys)))), ("Canto inferior esquerdo", xy((min(xs), min(ys)))),
                 ("Canto superior direito", xy((max(xs), max(ys))))]
    out = [("Resumo da seleção", rows)]
    if pts_sel:
        zs = [float(g(p, "z", default=0.0)) for p in pts_sel.values()]
        out.append(("Pontos topográficos na seleção", [("Quantidade", str(len(pts_sel))), ("Altitude mín. ; máx.", "%s ; %s" % (fmt(min(zs)), fmt(max(zs))))]))
    return out


def sections_text(sections):
    lines = []
    for title, rows in sections:
        lines.append("== %s ==" % title)
        lines += ["%-34s %s" % (a, b) for a, b in rows]
    return "\n".join(lines)
