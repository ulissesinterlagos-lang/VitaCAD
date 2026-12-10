"""VitaCAD LEGAL - LerMemo: le memorial descritivo em texto livre (PT-BR)
e converte em elementos perimetricais. Sem Qt."""
from __future__ import annotations

import re

from model.legal import DEGCH, Element, az_to_rumo, num, parse_angle, rumo_to_az

N = r"\d+(?:[.,]\d+)?"
_ANGLE = (r"(?:" + N + r"\s*[" + DEGCH + r"](?:\s*" + N + r"\s*['\u2032](?:\s*" + N
          + r"\s*(?:\"|\u2033|'')?)?)?|" + N + r")")

_PATTERNS = [
    ("coord", re.compile(r"(?:coordenadas?|amarra\w*)[^.]{0,80}?"
                         r"(?:e|este|east)\s*[=:]?\s*(" + N + r")\s*[,;e\s]{1,4}"
                         r"(?:n|norte|north)\s*[=:]?\s*(" + N + r")", re.I)),
    ("curve", re.compile(r"curva[^.]{0,120}?raio\s*[=:]?\s*(" + N + r")[^.]{0,80}?"
                         r"(?:desenvolvimento|comprimento|arco)\s*[=:]?\s*(" + N + r")"
                         r"[^.]{0,40}?(direita|esquerda|d|e)?", re.I)),
    ("rumo", re.compile(r"rumo\s*(?:de\s*)?(" + _ANGLE + r")\s*(NE|SE|SW|NW|NO|SO)"
                        r"|rumo\s*(?:de\s*)?(NE|SE|SW|NW|NO|SO)\s*(" + _ANGLE + r")", re.I)),
    ("defl", re.compile(r"deflex\w*\s*(?:a|à|de)?\s*(direita|esquerda)\s*(?:de\s*)?("
                        + _ANGLE + r")", re.I)),
    ("int", re.compile(r"(?:[âa]ngulo\s+interno|ang\.?\s*int\.?)\s*(?:de\s*)?("
                       + _ANGLE + r")", re.I)),
    ("ext", re.compile(r"(?:[âa]ngulo\s+externo|ang\.?\s*ext\.?)\s*(?:de\s*)?("
                       + _ANGLE + r")", re.I)),
    ("az", re.compile(r"azimute\s*(?:de\s*)?(" + _ANGLE + r")|az\.?\s*(" + _ANGLE + r")", re.I)),
    ("dist", re.compile(r"(?:dist[âa]ncia|dist\.?)\s*(?:horizontal\s*)?(?:de\s*)?("
                        + N + r")\s*(?:m\b|metros?\b)?", re.I)),
    ("confront", re.compile(r"confrontando\s*(?:com|por)?\s*([^;.]{3,90})", re.I)),
    ("vertex", re.compile(r"(?:v[ée]rtice|marco|ponto)\s*([A-Za-z0-9_\-]{1,18})", re.I)),
]


def _norm(text):
    s = text.replace(chr(8217), "'").replace(chr(8216), "'")
    s = s.replace(chr(8220), chr(34)).replace(chr(8221), chr(34))
    s = re.sub(r"[ \t]+", " ", s)
    return s


def scan(text, datum="SIRGAS2000", zone=None, _info=None):
    """Retorna tokens ordenados por posicao: (pos, tipo, grupos)."""
    s = _norm(text)
    hits = []
    for kind, rx in _PATTERNS:
        if kind == "coord":                     # substituido por model.coordparse (N/E, geograficas, milhar BR)
            continue
        for m in rx.finditer(s):
            hits.append((m.start(), kind, m.groups(), m.group(0)))
    try:
        from model import coordparse
        coords, cinfo = coordparse.find_coordinates(s, datum, zone)
        for c in coords:
            hits.append((c["start"], "coord", (c["e"], c["n"]), c["raw"]))
        if _info is not None:
            _info.update(cinfo)
    except Exception as exc:                    # noqa: BLE001
        if _info is not None:
            _info.setdefault("avisos", []).append("coordparse falhou: %s" % exc)
    hits.sort(key=lambda h: (h[0], -len(h[3])))
    out = []
    last_end = -1
    for pos, kind, groups, raw in hits:
        if pos < last_end:
            continue
        out.append((pos, kind, groups, raw))
        last_end = pos + len(raw)
    return out


def parse_memo(text, datum="SIRGAS2000", zone=None):
    """-> (start_xy|None, elements, info)."""
    cinfo = {}
    tokens = scan(text, datum, zone, cinfo)
    start = None
    elements = []
    cur = None
    info = {"tokens": len(tokens), "confrontantes": [], "curvas": 0,
            "avisos": list(cinfo.get("avisos", [])), "formatos_coord": cinfo.get("formatos", []),
            "fuso": cinfo.get("zone")}
    for _pos, kind, g, raw in tokens:
        if kind == "coord":
            e = g[0] if isinstance(g[0], float) else num(g[0])
            n = g[1] if isinstance(g[1], float) else num(g[1])
            if e is not None and n is not None:
                if start is None and not elements:
                    start = (e, n)
                elif cur is not None and cur.kind != "coord" and (cur.dist > 1e-9 or cur.kind == "curve"):
                    cur.end_coord = (e, n)      # coordenada declarada do vertice final do trecho (conferencia)
                else:
                    if cur:
                        elements.append(cur)
                        cur = None
                    elements.append(Element(kind="coord", coord=(e, n), raw=raw))
            continue
        if kind == "dist":
            d = num(g[0])
            if cur is not None and d is not None:
                cur.dist = d
            continue
        if kind == "confront":
            txt = (g[0] or "").strip(" ,")
            if txt:
                info["confrontantes"].append(txt)
                if cur is not None:
                    cur.confront = txt
            continue
        if kind == "vertex":
            if cur is not None and not cur.vertex:
                cur.vertex = (g[0] or "").strip()
            continue
        if cur is not None:
            elements.append(cur)
        cur = Element(raw=raw)
        if kind == "az":
            cur.kind = "az"
            cur.angle = parse_angle(g[0] or g[1]) or 0.0
        elif kind == "rumo":
            cur.kind = "rumo"
            if g[0]:
                cur.angle = parse_angle(g[0]) or 0.0
                cur.quad = (g[1] or "NE").upper().replace("NO", "NW").replace("SO", "SW")
            else:
                cur.quad = (g[2] or "NE").upper().replace("NO", "NW").replace("SO", "SW")
                cur.angle = parse_angle(g[3]) or 0.0
        elif kind == "defl":
            cur.kind = "defl"
            cur.side = "D" if (g[0] or "").lower().startswith("d") else "E"
            cur.angle = parse_angle(g[1]) or 0.0
        elif kind in ("int", "ext"):
            cur.kind = kind
            cur.angle = parse_angle(g[0]) or 0.0
        elif kind == "curve":
            cur.kind = "curve"
            cur.radius = num(g[0]) or 0.0
            cur.develop = num(g[1]) or 0.0
            cur.side = "D" if (g[2] or "d").lower().startswith("d") else "E"
            info["curvas"] += 1
    if cur is not None:
        elements.append(cur)
    elements = [e for e in elements
                if e.kind == "coord" or e.dist > 1e-9 or e.kind == "curve"]
    if start is None:
        info["sem_inicio"] = True
        info["avisos"].append("Coordenada inicial NAO encontrada no memorial: E/N iniciais ficam como digitados (0,0 se vazios).")
    try:
        extra = _declared_summary(start, elements)
        info["avisos"].extend(extra.pop("avisos", []))
        info.update(extra)
    except Exception as exc:                    # noqa: BLE001
        info["avisos"].append("Conferencia de coordenadas declaradas falhou: %s" % exc)
    return start, elements, info


def _declared_summary(start, elements, tol=0.05):
    """Compara as coordenadas declaradas por vertice (end_coord) com as calculadas por azimute/distancia."""
    import math
    from model.legal import restitute
    out = {}
    if start is None:
        return out
    idx = [i for i, e in enumerate(elements) if getattr(e, "end_coord", None) is not None]
    if not idx:
        return out
    res = restitute(start, elements, closed=False)
    if len(res.points) != len(elements) + 1:
        return {"avisos": []}
    worst, wname = 0.0, ""
    for i in idx:
        nm, x, y = res.points[i + 1]
        ex, ey = elements[i].end_coord
        d = math.hypot(x - ex, y - ey)
        if d > worst:
            worst, wname = d, nm
    out["declaradas"] = len(idx)
    out["desvio_max_m"] = worst
    out["desvio_vertice"] = wname
    pts = [tuple(start)] + [tuple(e.end_coord) for e in elements if getattr(e, "end_coord", None) is not None]
    if len(idx) == len([e for e in elements if e.kind != "coord"]) and len(pts) > 3:
        if math.hypot(pts[-1][0] - pts[0][0], pts[-1][1] - pts[0][1]) < 1e-6:
            pts = pts[:-1]
        a = 0.0
        for k in range(len(pts)):
            x1, y1 = pts[k]
            x2, y2 = pts[(k + 1) % len(pts)]
            a += x1 * y2 - x2 * y1
        out["area_declarada"] = abs(a) / 2.0
    try:
        out["area_restituida"] = restitute(start, elements, closed=True).area
    except Exception:                           # noqa: BLE001
        pass
    if worst > tol:
        out["avisos"] = ["Coordenadas declaradas divergem das calculadas por azimute/distancia em ate %.3f m (vertice %s); o desenho usa azimute/distancia." % (worst, wname)]
    return out


def elements_to_text(elements):
    from model.legal import dms
    out = []
    for i, e in enumerate(elements, start=1):
        if e.kind == "coord":
            out.append(str(i) + " COORD E=" + format(e.coord[0], ".3f")
                       + " N=" + format(e.coord[1], ".3f"))
            continue
        if e.kind == "curve":
            out.append(str(i) + " CURVA R=" + format(e.radius, ".3f")
                       + " L=" + format(e.develop, ".3f") + " " + e.side)
            continue
        if e.kind == "rumo":
            d = e.quad + " " + dms(e.angle)
        elif e.kind == "defl":
            d = "DEFL " + ("DIREITA" if e.side == "D" else "ESQUERDA") + " " + dms(e.angle)
        elif e.kind == "int":
            d = "INT " + dms(e.angle)
        elif e.kind == "ext":
            d = "EXT " + dms(e.angle)
        else:
            d = "AZ " + dms(e.angle)
        out.append(str(i) + " " + d + "  D=" + format(e.dist, ".3f")
                   + ("  -> " + e.vertex if e.vertex else "")
                   + ("  | " + e.confront if e.confront else ""))
    return chr(10).join(out)