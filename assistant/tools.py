"""VitaCAD Assistente - registro fechado de ferramentas ligadas a API real.

Cada handler recebe (args, ex, dry). ex = ExecContext.
dry=True NAO muta nada: devolve apenas a previsao.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from assistant.contract import ToolSpec, fld
from assistant.sandbox import SandboxError, calc

DATUMS = ["WGS84", "SIRGAS2000", "SAD69", "CORREGO_ALEGRE"]
PATTERNS = ["SOLID", "ANSI31", "ANSI32", "ANSI33", "ANSI34", "ANSI37", "ANSI38",
            "ISO02W100", "ISO05W100", "ISO06W100", "BRICK", "EARTH", "CONCRETE", "GRAVEL"]


@dataclass
class ExecContext:
    model: object
    adapter: object
    commands: object
    viewport: object
    window: object = None


def _az(a, b):
    return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 360.0


def _dms(v):
    v = float(v)
    s = "-" if v < 0 else ""
    v = abs(v)
    d = int(v)
    mf = (v - d) * 60.0
    m = int(mf)
    sec = (mf - m) * 60.0
    if sec >= 59.995:
        sec = 0.0
        m += 1
    if m >= 60:
        m = 0
        d += 1
    return s + str(d) + chr(176) + str(m).zfill(2) + "'" + f"{sec:05.2f}" + chr(34)


def _rumo(az):
    az = az % 360.0
    if az <= 90.0:
        return "NE", az
    if az <= 180.0:
        return "SE", 180.0 - az
    if az <= 270.0:
        return "SW", az - 180.0
    return "NW", 360.0 - az


def _geodesy():
    try:
        from model import geodesy
        return geodesy
    except Exception:
        try:
            from model import coordsys
            return coordsys
        except Exception:
            return None


def _pt_of(ex, name):
    p = ex.model.survey_points[name]
    return (p.x, p.y, p.z)


def _poly_pts(ex, eid):
    e = ex.model.entities[int(eid)]
    return [(float(p[0]), float(p[1])) for p in e.points]


def _draw_table(ex, rows, ox, oy, row_h, text_h):
    if hasattr(ex.model, "add_table"):
        return ex.model.add_table(rows, (ox, oy), None, row_h, text_h)
    ids = []
    ncol = max(len(r) for r in rows)
    widths = []
    for c in range(ncol):
        w = max((len(str(r[c])) if c < len(r) else 0) for r in rows)
        widths.append(max(14.0, w * text_h * 0.68 + 4.0))
    W = sum(widths)
    H = row_h * len(rows)
    prev = ex.model.current_layer
    ex.model.current_layer = "TABELA_GRADE" if "TABELA_GRADE" in ex.model.layers else prev
    ids.append(ex.model.polyline([(ox, oy), (ox + W, oy), (ox + W, oy + H), (ox, oy + H)],
                                 closed=True))
    for r in range(1, len(rows)):
        yy = oy + H - r * row_h
        ids.append(ex.model.line((ox, yy), (ox + W, yy)))
    ex.model.current_layer = "TABELA_TEXTO" if "TABELA_TEXTO" in ex.model.layers else prev
    for r, row in enumerate(rows):
        yy = oy + H - (r + 1) * row_h + row_h * 0.28
        cx = ox
        for c in range(ncol):
            txt = str(row[c]) if c < len(row) else ""
            ids.append(ex.model.text((cx + 1.5, yy), txt, text_h))
            cx += widths[c]
    ex.model.current_layer = prev
    return ids


def _origin(ex, args):
    if "origin_x" in args and "origin_y" in args:
        return float(args["origin_x"]), float(args["origin_y"])
    b = ex.model.bounds()
    if b:
        return float(b[2] + 40.0), float(b[1])
    return 0.0, 0.0


# ------------------------------------------------------------------ handlers
def h_stats(a, ex, dry):
    m = ex.model
    b = m.bounds()
    return {"entities": len(m.entities), "layers": len(m.layers),
            "blocks": len(getattr(m, "blocks", {})),
            "points": len(getattr(m, "survey_points", {})),
            "parcels": len(getattr(getattr(m, "registry", None), "parcels", {})),
            "bounds": [round(float(v), 4) for v in b] if b else None,
            "current_layer": m.current_layer}


def h_layers(a, ex, dry):
    q = str(a.get("filter", "")).upper()
    out = []
    for n in getattr(ex.model, "layer_order", list(ex.model.layers)):
        if q and q not in n.upper():
            continue
        lay = ex.model.layers[n]
        out.append({"name": n, "color": getattr(lay, "color", ""),
                    "visible": bool(getattr(lay, "visible", True)),
                    "locked": bool(getattr(lay, "locked", False)),
                    "count": ex.model.layer_count(n) if hasattr(ex.model, "layer_count") else 0})
    return {"layers": out}


def h_selection(a, ex, dry):
    out = []
    for eid in sorted(ex.adapter.selected):
        e = ex.model.entities.get(eid)
        if e is None:
            continue
        out.append({"entity_id": eid, "kind": e.kind, "layer": e.layer,
                    "n_vertices": len(e.points)})
    return {"selection": out}


def h_entity(a, ex, dry):
    e = ex.model.entities[int(a["entity_id"])]
    d = {"entity_id": e.id, "kind": e.kind, "layer": e.layer,
         "closed": bool(getattr(e, "closed", False)),
         "vertices": [[round(float(p[0]), 4), round(float(p[1]), 4)] for p in e.points]}
    if e.kind == "circle":
        d["radius"] = round(float(e.radius), 4)
    if e.kind == "text":
        d["text"] = e.text
    if e.kind == "insert":
        d["block"] = getattr(e, "block_name", "")
        d["scale"] = float(getattr(e, "scale", 1.0))
    return d


def h_points(a, ex, dry):
    pts = getattr(ex.model, "survey_points", {})
    if not pts:
        return {"error": "sem pontos topograficos (modulo Topo)"}
    q = str(a.get("filter", "")).upper()
    out = []
    for k in sorted(pts):
        p = pts[k]
        if q and q not in k.upper() and q not in str(p.code).upper():
            continue
        out.append({"name": k, "E": round(p.x, 4), "N": round(p.y, 4),
                    "Z": round(p.z, 4), "code": p.code})
    return {"points": out[:200], "total": len(out)}


def h_parcels(a, ex, dry):
    reg = getattr(ex.model, "registry", None)
    if reg is None:
        return {"error": "SIG nao instalado (modulo Legal)"}
    q = str(a.get("filter", "")).upper()
    out = []
    for k in reg.keys():
        p = reg.get(k)
        if q and q not in k.upper() and q not in str(p.proprietario).upper():
            continue
        out.append({"key": k, "area_m2": round(p.area_m2, 3),
                    "n_vertices": len(p.perimeter), "owner": p.proprietario})
    return {"parcels": out[:200], "total": len(out)}


def h_segment(a, ex, dry):
    e = ex.model.entities[int(a["entity_id"])]
    if e.kind != "line" or len(e.points) < 2:
        return {"error": "entity_id nao e uma LINE de 2 pontos"}
    p, q = e.points[0], e.points[1]
    az = _az(p, q)
    r, ra = _rumo(az)
    return {"de": [round(p[0], 4), round(p[1], 4)],
            "para": [round(q[0], 4), round(q[1], 4)],
            "distancia": round(math.hypot(q[0] - p[0], q[1] - p[1]), 6),
            "azimute": round(az, 6), "azimute_dms": _dms(az),
            "rumo": r, "rumo_dms": _dms(ra),
            "dE": round(q[0] - p[0], 6), "dN": round(q[1] - p[1], 6)}


def h_az_pts(a, ex, dry):
    p = _pt_of(ex, a["from_point"])
    q = _pt_of(ex, a["to_point"])
    az = _az(p, q)
    r, ra = _rumo(az)
    return {"azimute": round(az, 6), "azimute_dms": _dms(az),
            "rumo": r, "rumo_dms": _dms(ra),
            "distancia": round(math.hypot(q[0] - p[0], q[1] - p[1]), 6)}


def h_dist_pts(a, ex, dry):
    p = _pt_of(ex, a["from_point"])
    q = _pt_of(ex, a["to_point"])
    dh = math.hypot(q[0] - p[0], q[1] - p[1])
    dz = q[2] - p[2]
    return {"dist_horizontal": round(dh, 6), "desnivel": round(dz, 6),
            "dist_inclinada": round(math.hypot(dh, dz), 6)}


def h_metrics(a, ex, dry):
    pts = _poly_pts(ex, a["entity_id"])
    if len(pts) < 3:
        return {"error": "poligono precisa de 3+ vertices"}
    s = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    area = abs(s) / 2.0
    per = sum(math.hypot(pts[(i + 1) % n][0] - pts[i][0],
                         pts[(i + 1) % n][1] - pts[i][1]) for i in range(n))
    return {"area_m2": round(area, 6), "area_ha": round(area / 10000.0, 8),
            "perimetro": round(per, 6), "vertices": n}


def h_utm_geo(a, ex, dry):
    g = _geodesy()
    if g is None:
        return {"error": "conversao geodesica indisponivel (aplique patch Legal ou Topo)"}
    lat, lon = g.utm_to_latlon(float(a["easting"]), float(a["northing"]),
                               int(a["zone"]), bool(a["south"]), a["datum"])
    return {"latitude": round(lat, 9), "longitude": round(lon, 9),
            "zone": int(a["zone"]), "datum": a["datum"],
            "lat_dms": _dms(lat), "lon_dms": _dms(lon)}


def h_geo_utm(a, ex, dry):
    g = _geodesy()
    if g is None:
        return {"error": "conversao geodesica indisponivel"}
    z = int(a["zone"]) if int(a.get("zone", 0)) else None
    e, n, zz = g.latlon_to_utm(float(a["latitude"]), float(a["longitude"]),
                               z, bool(a["south"]), a["datum"])
    return {"easting": round(e, 4), "northing": round(n, 4), "zone": int(zz),
            "datum": a["datum"]}


def h_calc(a, ex, dry):
    try:
        v = calc(a["expression"])
    except SandboxError as exc:
        return {"error": "sandbox: " + str(exc)}
    return {"expression": a["expression"], "value": v}


def h_seg_table(a, ex, dry):
    pts = _poly_pts(ex, a["entity_id"])
    if len(pts) < 2:
        return {"error": "polilinha precisa de 2+ vertices"}
    closed = bool(getattr(ex.model.entities[int(a["entity_id"])], "closed", False))
    n = len(pts)
    idx = list(range(n)) if closed else list(range(n - 1))
    head = ["LADO"]
    if a["with_coordinates"]:
        head += ["E_ini", "N_ini", "E_fim", "N_fim"]
    if a["with_azimuth"]:
        head += ["AZIMUTE", "RUMO"]
    if a["with_distance"]:
        head += ["DIST_m"]
    rows = [head]
    for i in idx:
        j = (i + 1) % n
        p, q = pts[i], pts[j]
        az = _az(p, q)
        r, ra = _rumo(az)
        row = ["V" + str(i + 1) + "-V" + str(j + 1)]
        if a["with_coordinates"]:
            row += [f"{p[0]:.3f}", f"{p[1]:.3f}", f"{q[0]:.3f}", f"{q[1]:.3f}"]
        if a["with_azimuth"]:
            row += [_dms(az), r + " " + _dms(ra)]
        if a["with_distance"]:
            row += [f"{math.hypot(q[0] - p[0], q[1] - p[1]):.3f}"]
        rows.append(row)
    ox, oy = _origin(ex, a)
    if dry:
        return {"preview": "tabela de segmentos", "linhas": len(rows),
                "colunas": len(head), "origem": [round(ox, 3), round(oy, 3)],
                "cabecalho": head}
    ids = _draw_table(ex, rows, ox, oy, float(a["row_h"]), float(a["text_h"]))
    return {"entity_ids": ids, "linhas": len(rows), "colunas": len(head)}


def h_pt_table(a, ex, dry):
    names = list(a["point_names"])
    rows = [["PONTO", "E", "N", "Z", "CODIGO"]]
    for k in names:
        p = ex.model.survey_points[k]
        rows.append([k, f"{p.x:.3f}", f"{p.y:.3f}", f"{p.z:.3f}", p.code])
    ox, oy = _origin(ex, a)
    if dry:
        return {"preview": "quadro de coordenadas", "pontos": len(names),
                "origem": [round(ox, 3), round(oy, 3)]}
    ids = _draw_table(ex, rows, ox, oy, float(a["row_h"]), float(a["text_h"]))
    return {"entity_ids": ids, "pontos": len(names)}


def h_parcel_table(a, ex, dry):
    reg = ex.model.registry
    p = reg.get(a["parcel_key"])
    pts = [(float(q[0]), float(q[1])) for q in p.perimeter]
    n = len(pts)
    rows = [["VERT", "E", "N", "AZIMUTE", "DIST_m", "CONFRONTANTE"]]
    for i in range(n):
        j = (i + 1) % n
        az = _az(pts[i], pts[j])
        cf = p.confrontantes[i] if i < len(p.confrontantes) else ""
        rows.append(["V" + str(i + 1), f"{pts[i][0]:.3f}", f"{pts[i][1]:.3f}",
                     _dms(az),
                     f"{math.hypot(pts[j][0] - pts[i][0], pts[j][1] - pts[i][1]):.3f}", cf])
    rows.append(["AREA_m2", f"{p.area_m2:.3f}", "", "", "", ""])
    ox, oy = _origin(ex, a)
    if dry:
        return {"preview": "roteiro perimetrico", "vertices": n,
                "matricula": a["parcel_key"], "origem": [round(ox, 3), round(oy, 3)]}
    ids = _draw_table(ex, rows, ox, oy, float(a["row_h"]), float(a["text_h"]))
    return {"entity_ids": ids, "vertices": n}


def h_memorial(a, ex, dry):
    p = ex.model.registry.get(a["parcel_key"])
    try:
        from core import legal_reports
        txt = legal_reports.memorial(p, tabular=bool(a["tabular"]))
    except Exception:
        pts = p.perimeter
        L = ["MEMORIAL DESCRITIVO", "Matricula: " + p.label(),
             "Area_m2: " + f"{p.area_m2:.3f}"]
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            L.append("V" + str(i + 1) + "-V" + str(j + 1) + " az "
                     + _dms(_az(pts[i], pts[j])) + " dist "
                     + f"{math.hypot(pts[j][0] - pts[i][0], pts[j][1] - pts[i][1]):.3f}")
        txt = chr(10).join(L)
    ox, oy = _origin(ex, a)
    if dry:
        return {"preview": "memorial descritivo", "caracteres": len(txt),
                "origem": [round(ox, 3), round(oy, 3)]}
    if hasattr(ex.model, "add_mtext"):
        ids = ex.model.add_mtext(txt, (ox, oy), float(a["width"]), float(a["text_h"]))
    else:
        ids = [ex.model.text((ox, oy - i * float(a["text_h"]) * 1.4), ln,
                             float(a["text_h"]))
               for i, ln in enumerate(txt.splitlines())]
    return {"entity_ids": ids, "linhas": len(txt.splitlines())}


def h_north(a, ex, dry):
    ox, oy = float(a["origin_x"]), float(a["origin_y"])
    s = float(a["size"])
    if dry:
        return {"preview": "seta de norte", "origem": [ox, oy], "tamanho": s}
    prev = ex.model.current_layer
    if "PRANCHA_MOLDURA" in ex.model.layers:
        ex.model.current_layer = "PRANCHA_MOLDURA"
    ids = [ex.model.polyline([(ox, oy + s), (ox - s * 0.28, oy),
                              (ox, oy + s * 0.22), (ox + s * 0.28, oy)], closed=True),
           ex.model.text((ox - s * 0.16, oy + s * 1.1), "N", s * 0.45)]
    ex.model.current_layer = prev
    return {"entity_ids": ids}


def h_new_point(a, ex, dry):
    if not hasattr(ex.model, "add_survey_point"):
        return {"error": "pontos topograficos indisponiveis (modulo Topo)"}
    name = str(a.get("name") or "").strip() or ex.model.next_point_name()
    if dry:
        return {"preview": "criar ponto", "name": name,
                "E": a["x"], "N": a["y"], "Z": a.get("z", 0.0)}
    nm = ex.model.add_survey_point(name, float(a["x"]), float(a["y"]),
                                   float(a.get("z", 0.0)), str(a.get("code", "")))
    ids = list(ex.model.survey_points[nm].ids)
    return {"name": nm, "entity_ids": ids}


def h_new_polyline(a, ex, dry):
    names = list(a["point_names"])
    if len(names) < 2:
        return {"error": "minimo 2 pontos"}
    pts = [(ex.model.survey_points[k].x, ex.model.survey_points[k].y) for k in names]
    if dry:
        return {"preview": "polilinha por pontos", "vertices": len(pts),
                "pontos": names, "fechada": bool(a["closed"])}
    prev = ex.model.current_layer
    if a.get("layer"):
        ex.model.current_layer = a["layer"]
    eid = ex.model.polyline(pts, closed=bool(a["closed"]))
    ex.model.current_layer = prev
    return {"entity_id": eid, "vertices": len(pts)}


def h_new_line(a, ex, dry):
    p = _pt_of(ex, a["from_point"])
    q = _pt_of(ex, a["to_point"])
    if dry:
        return {"preview": "linha entre pontos", "de": a["from_point"], "para": a["to_point"]}
    return {"entity_id": ex.model.line((p[0], p[1]), (q[0], q[1]))}


def h_dim(a, ex, dry):
    p = _pt_of(ex, a["from_point"])
    q = _pt_of(ex, a["to_point"])
    off = float(a["offset"])
    kind = a["kind"]
    if kind == "vertical":
        qq = (max(p[0], q[0]) + off, (p[1] + q[1]) / 2.0)
        val = abs(q[1] - p[1])
    elif kind == "horizontal":
        qq = ((p[0] + q[0]) / 2.0, max(p[1], q[1]) + off)
        val = abs(q[0] - p[0])
    else:
        qq = ((p[0] + q[0]) / 2.0 + off, (p[1] + q[1]) / 2.0 + off)
        val = math.hypot(q[0] - p[0], q[1] - p[1])
    if dry:
        return {"preview": "cota " + kind, "valor": round(val, 4)}
    prev = ex.model.current_layer
    if "COTAS" in ex.model.layers:
        ex.model.current_layer = "COTAS"
    eid = ex.model.dimension(kind, (p[0], p[1]), (q[0], q[1]), qq, val)
    ex.model.current_layer = prev
    return {"entity_id": eid, "valor": round(val, 6)}


def h_hatch(a, ex, dry):
    eid = int(a["entity_id"])
    e = ex.model.entities[eid]
    pts = [(float(p[0]), float(p[1])) for p in e.points]
    if len(pts) < 3:
        return {"error": "contorno precisa de 3+ vertices"}
    if dry:
        return {"preview": "hachura " + a["pattern"], "vertices": len(pts),
                "escala": a["scale"]}
    if a["pattern"] in ("SOLID", "LINES") or not hasattr(ex.model, "add_pattern_hatch"):
        hid = ex.model.hatch(pts, "SOLID" if a["pattern"] == "SOLID" else "LINES",
                             45.0, max(0.5, float(a["scale"])))
        return {"entity_id": hid}
    key = ex.model.add_pattern_hatch([pts], a["pattern"], float(a["scale"]), 0.0, [eid])
    return {"hatch_key": key}


def h_traverse(a, ex, dry):
    names = list(a["point_names"])
    pts = [(ex.model.survey_points[k].x, ex.model.survey_points[k].y) for k in names]
    try:
        from model import survey
        res = survey.traverse_from_coords(names, pts,
                                          pts[0] if a["closed"] else None)
        return {"perimetro": round(res.perimeter, 6),
                "erro_linear": round(res.linear_error, 6),
                "precisao_1_N": round(res.precision, 2),
                "lados": [round(s, 4) for s in res.sides],
                "azimutes": [round(z, 6) for z in res.azimuths]}
    except Exception:
        per = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
                  for i in range(len(pts) - 1))
        return {"perimetro": round(per, 6), "lados_n": len(pts) - 1,
                "aviso": "modulo survey ausente; apenas perimetro"}


def h_contours(a, ex, dry):
    name = str(a.get("surface") or "MDT")
    getter = getattr(ex.model, "get_tin", None)
    tin = getter(name) if getter else None
    if tin is None:
        return {"error": "superficie " + name + " inexistente; gere o MDT primeiro"}
    try:
        from model.terrain import contours
    except Exception:
        return {"error": "modulo de terreno ausente"}
    levels = contours(tin, float(a["interval"]))
    if dry:
        return {"preview": "curvas de nivel", "niveis": len(levels),
                "equidistancia": a["interval"]}
    ids = ex.model.draw_contours(levels, int(a["index_every"]))
    return {"entity_ids": ids, "niveis": len(levels)}


def h_volume(a, ex, dry):
    getter = getattr(ex.model, "get_tin", None)
    tin = getter("MDT") if getter else None
    if tin is None:
        return {"error": "MDT inexistente"}
    try:
        from model import terrain2
    except Exception:
        return {"error": "modulo terrain2 ausente (Fase 2)"}
    poly = _poly_pts(ex, a["entity_id"])
    vol = terrain2.plateau_volume(tin, poly, float(a["z0"]), 0.0, 0.0, float(a["step"]))
    return {"corte_m3": round(vol["corte"], 4), "aterro_m3": round(vol["aterro"], 4),
            "saldo_m3": round(vol["saldo"], 4), "celulas": vol["celulas"]}


def h_closure(a, ex, dry):
    pts = _poly_pts(ex, a["entity_id"])
    if len(pts) < 3:
        return {"error": "poligono precisa de 3+ vertices"}
    ex_v = pts[-1][0] - pts[0][0]
    ey = pts[-1][1] - pts[0][1]
    err = math.hypot(ex_v, ey)
    per = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
              for i in range(len(pts) - 1))
    return {"erro_dE": round(ex_v, 6), "erro_dN": round(ey, 6),
            "erro_linear": round(err, 6), "perimetro": round(per, 6),
            "precisao_1_N": round(per / err, 2) if err > 1e-9 else 0.0,
            "fecha": bool(err <= 0.10)}


def h_overlap(a, ex, dry):
    reg = ex.model.registry
    try:
        from model.topology import overlap
    except Exception:
        return {"error": "modulo topology ausente (Fase Legal)"}
    pa = reg.get(a["key_a"]).perimeter
    pb = reg.get(a["key_b"]).perimeter
    ov = overlap(pa, pb, float(a["step"]) or None)
    return {"intersecta": bool(ov.intersects), "area_m2": round(ov.area, 4),
            "metodo": ov.method, "cruzamentos": len(ov.crossings),
            "erro_estimado_m2": round(getattr(ov, "err_est", 0.0), 4)}


def h_subdiv(a, ex, dry):
    reg = ex.model.registry
    try:
        from model.topology import check_subdivision
    except Exception:
        return {"error": "modulo topology ausente"}
    mother = reg.get(a["mother_key"]).perimeter
    parts = [reg.get(k).perimeter for k in a["part_keys"]]
    chk = check_subdivision(mother, parts, None, 0.01)
    return {"veredicto": chk["veredicto"], "area_mae": round(chk["area_mae"], 4),
            "soma_partes": round(chk["soma_partes"], 4),
            "delta_area": round(chk["delta_area"], 6),
            "sobreposicoes": len(chk["sobreposicoes_internas"]),
            "lacuna_m2": round(chk["lacuna"]["area"], 4)}


def h_export_dxf(a, ex, dry):
    path = str(a["path"])
    if dry:
        return {"preview": "exportar DXF", "path": path, "nativo": bool(a["native"])}
    if a["native"]:
        try:
            from core import dxf_native
            n = dxf_native.save(path, ex.model)
            return {"path": path, "entidades": n, "formato": "R2000"}
        except Exception as exc:
            return {"error": "DXF nativo indisponivel: " + str(exc)}
    from core import dxf
    n = dxf.save(path, ex.model)
    return {"path": path, "entidades": n, "formato": "R12"}


def h_export_points(a, ex, dry):
    pts = getattr(ex.model, "survey_points", {})
    if not pts:
        return {"error": "sem pontos"}
    if dry:
        return {"preview": "exportar pontos", "path": a["path"], "pontos": len(pts)}
    try:
        from core import importers
        txt = importers.export_points(ex.model.point_list(), a["order"], ",")
    except Exception:
        L = ["P,N,E,Z,D"]
        for k in sorted(pts):
            p = pts[k]
            L.append(",".join([k, f"{p.y:.3f}", f"{p.x:.3f}", f"{p.z:.3f}", p.code]))
        txt = chr(10).join(L) + chr(10)
    with open(str(a["path"]), "wb") as fh:
        fh.write(txt.encode("utf-8"))
    return {"path": a["path"], "pontos": len(pts)}


def h_export_ods(a, ex, dry):
    p = ex.model.registry.get(a["parcel_key"])
    if dry:
        return {"preview": "exportar ODS SIGEF", "path": a["path"], "matricula": p.label()}
    try:
        from core import legal_io
    except Exception:
        return {"error": "modulo legal_io ausente"}
    legal_io.write_ods(str(a["path"]), legal_io.sigef_sheets(p))
    return {"path": a["path"], "matricula": p.label()}


_ORIGIN = {"origin_x": fld("number", "setting", "Origem X da tabela", default=0.0),
           "origin_y": fld("number", "setting", "Origem Y da tabela", default=0.0)}


def _table_style():
    return {"row_h": fld("number", "setting", "Altura da linha", default=8.0, lo=1.0, hi=200.0),
            "text_h": fld("number", "setting", "Altura do texto", default=3.0, lo=0.2, hi=100.0)}


TOOLS = [
    ToolSpec("drawing_stats", "consulta", "Estatisticas e limites do desenho", {},
             example="quantas entidades tem o desenho"),
    ToolSpec("list_layers", "consulta", "Lista camadas com cor/estado/contagem",
             {"filter": fld("string", "text", "Filtro por nome", default="")}),
    ToolSpec("get_selection", "consulta", "Objetos atualmente selecionados", {}),
    ToolSpec("entity_info", "consulta", "Detalhes e vertices de uma entidade",
             {"entity_id": fld("integer", "ref", "ID da entidade", True, ref_kind="entity")}),
    ToolSpec("list_points", "consulta", "Lista pontos topograficos",
             {"filter": fld("string", "text", "Filtro nome/codigo", default="")},
             needs="modulo Topo"),
    ToolSpec("list_parcels", "consulta", "Lista matriculas do SIG",
             {"filter": fld("string", "text", "Filtro", default="")}, needs="modulo Legal"),
    ToolSpec("measure_segment", "consulta", "Distancia, azimute e rumo de uma LINE",
             {"entity_id": fld("integer", "ref", "ID da LINE", True, ref_kind="entity")}),
    ToolSpec("azimuth_between", "consulta", "Azimute/rumo/distancia entre 2 pontos",
             {"from_point": fld("string", "ref", "Ponto de origem", True, ref_kind="point"),
              "to_point": fld("string", "ref", "Ponto de destino", True, ref_kind="point")}),
    ToolSpec("distance_between", "consulta", "Distancia horizontal/inclinada entre pontos",
             {"from_point": fld("string", "ref", "Origem", True, ref_kind="point"),
              "to_point": fld("string", "ref", "Destino", True, ref_kind="point")}),
    ToolSpec("polygon_metrics", "consulta", "Area, perimetro e vertices de poligono",
             {"entity_id": fld("integer", "ref", "ID do poligono", True, ref_kind="entity")}),
    ToolSpec("utm_to_geographic", "conversao", "Converte UTM para latitude/longitude",
             {"easting": fld("number", "fact", "Coordenada E (m)", True),
              "northing": fld("number", "fact", "Coordenada N (m)", True),
              "zone": fld("integer", "setting", "Fuso UTM", True, lo=1, hi=60),
              "south": fld("boolean", "setting", "Hemisferio sul", default=True),
              "datum": fld("enum", "setting", "Datum", default="SIRGAS2000", choices=DATUMS)},
             example="converter E=334000 N=7395000 fuso 23 para geografica"),
    ToolSpec("geographic_to_utm", "conversao", "Converte latitude/longitude para UTM",
             {"latitude": fld("number", "fact", "Latitude (graus)", True, lo=-90.0, hi=90.0),
              "longitude": fld("number", "fact", "Longitude (graus)", True, lo=-180.0, hi=180.0),
              "zone": fld("integer", "setting", "Fuso (0=auto)", default=0, lo=0, hi=60),
              "south": fld("boolean", "setting", "Hemisferio sul", default=True),
              "datum": fld("enum", "setting", "Datum", default="SIRGAS2000", choices=DATUMS)}),
    ToolSpec("python_calc", "conversao", "Calcula aritmetica exata (unica via de gerar numero)",
             {"expression": fld("string", "text", "Expressao matematica", True)},
             example="sqrt(30**2 + 40**2)"),
    ToolSpec("draw_segment_table", "desenho",
             "Tabela de segmentos: nomes, coordenadas, azimutes e distancias",
             dict({"entity_id": fld("integer", "ref", "ID da polilinha", True, ref_kind="entity"),
                   "with_names": fld("boolean", "setting", "Incluir nomes", default=True),
                   "with_coordinates": fld("boolean", "setting", "Incluir E/N", default=True),
                   "with_azimuth": fld("boolean", "setting", "Incluir azimute/rumo", default=True),
                   "with_distance": fld("boolean", "setting", "Incluir distancia", default=True)},
                  **_ORIGIN, **_table_style()), True,
             example="desenhar tabela com nomes coordenadas azimutes e distancias"),
    ToolSpec("draw_point_table", "desenho", "Quadro de coordenadas de pontos nomeados",
             dict({"point_names": fld("array", "ref", "Nomes de pontos", True,
                                      items={"type": "string", "role": "ref", "ref_kind": "point"})},
                  **_ORIGIN, **_table_style()), True, needs="modulo Topo"),
    ToolSpec("draw_parcel_table", "desenho", "Roteiro perimetrico de matricula",
             dict({"parcel_key": fld("string", "ref", "Matricula", True, ref_kind="parcel")},
                  **_ORIGIN, **_table_style()), True, needs="modulo Legal"),
    ToolSpec("draw_memorial_text", "desenho", "Memorial descritivo em texto no desenho",
             dict({"parcel_key": fld("string", "ref", "Matricula", True, ref_kind="parcel"),
                   "tabular": fld("boolean", "setting", "Formato tabular", default=False),
                   "width": fld("number", "setting", "Largura do bloco", default=180.0,
                                lo=10.0, hi=5000.0),
                   "text_h": fld("number", "setting", "Altura do texto", default=3.0,
                                 lo=0.2, hi=100.0)}, **_ORIGIN), True),
    ToolSpec("draw_north", "desenho", "Seta de norte",
             {"origin_x": fld("number", "setting", "X", default=0.0),
              "origin_y": fld("number", "setting", "Y", default=0.0),
              "size": fld("number", "setting", "Tamanho", default=20.0, lo=0.5, hi=2000.0)}, True),
    ToolSpec("create_point", "desenho", "Cria ponto topografico com coordenadas informadas",
             {"name": fld("string", "text", "Nome (vazio=auto)", default=""),
              "x": fld("number", "fact", "E (m)", True),
              "y": fld("number", "fact", "N (m)", True),
              "z": fld("number", "fact", "Cota (m)", default=0.0),
              "code": fld("string", "text", "Codigo", default="")}, True),
    ToolSpec("create_polyline", "desenho", "Polilinha ligando pontos nomeados",
             {"point_names": fld("array", "ref", "Sequencia de pontos", True,
                                 items={"type": "string", "role": "ref", "ref_kind": "point"}),
              "closed": fld("boolean", "setting", "Fechar", default=False),
              "layer": fld("string", "ref", "Camada", default="", ref_kind="layer")}, True),
    ToolSpec("create_line", "desenho", "Linha entre dois pontos nomeados",
             {"from_point": fld("string", "ref", "Origem", True, ref_kind="point"),
              "to_point": fld("string", "ref", "Destino", True, ref_kind="point")}, True),
    ToolSpec("dimension_between", "desenho", "Cota entre dois pontos nomeados",
             {"from_point": fld("string", "ref", "Origem", True, ref_kind="point"),
              "to_point": fld("string", "ref", "Destino", True, ref_kind="point"),
              "offset": fld("number", "setting", "Afastamento", default=20.0),
              "kind": fld("enum", "setting", "Tipo", default="aligned",
                          choices=["aligned", "horizontal", "vertical"])}, True),
    ToolSpec("hatch_entity", "desenho", "Hachura dentro de contorno fechado",
             {"entity_id": fld("integer", "ref", "ID do contorno", True, ref_kind="entity"),
              "pattern": fld("enum", "setting", "Padrao", default="ANSI31", choices=PATTERNS),
              "scale": fld("number", "setting", "Escala", default=1.0, lo=0.01, hi=1000.0)}, True),
    ToolSpec("traverse_from_points", "topografia", "Perimetro/erro/precisao de poligonal",
             {"point_names": fld("array", "ref", "Vertices em ordem", True,
                                 items={"type": "string", "role": "ref", "ref_kind": "point"}),
              "closed": fld("boolean", "setting", "Fechada", default=True)}),
    ToolSpec("contours_from_surface", "topografia", "Curvas de nivel de uma superficie MDT",
             {"surface": fld("string", "text", "Nome da superficie", default="MDT"),
              "interval": fld("number", "setting", "Equidistancia", default=1.0, lo=0.01, hi=1000.0),
              "index_every": fld("integer", "setting", "Mestra a cada", default=5, lo=0, hi=20)},
             True, needs="MDT gerado"),
    ToolSpec("volume_platform", "topografia", "Volume de corte/aterro de plato no contorno",
             {"entity_id": fld("integer", "ref", "ID do contorno", True, ref_kind="entity"),
              "z0": fld("number", "fact", "Cota de projeto", True),
              "step": fld("number", "setting", "Passo da celula", default=5.0, lo=0.2, hi=200.0)},
             needs="MDT + Fase 2"),
    ToolSpec("closure_diagnostic", "legal", "Erro de fechamento linear e precisao",
             {"entity_id": fld("integer", "ref", "ID do poligono", True, ref_kind="entity")}),
    ToolSpec("overlap_check", "legal", "Sobreposicao entre duas matriculas",
             {"key_a": fld("string", "ref", "Matricula A", True, ref_kind="parcel"),
              "key_b": fld("string", "ref", "Matricula B", True, ref_kind="parcel"),
              "step": fld("number", "setting", "Passo grid (0=auto)", default=0.0,
                          lo=0.0, hi=1000.0)}, needs="modulo Legal"),
    ToolSpec("subdivision_check", "legal", "Confere desmembramento contra matricula mae",
             {"mother_key": fld("string", "ref", "Matricula mae", True, ref_kind="parcel"),
              "part_keys": fld("array", "ref", "Partes", True,
                               items={"type": "string", "role": "ref", "ref_kind": "parcel"})},
             needs="modulo Legal"),
    ToolSpec("export_dxf", "exportacao", "Exporta desenho em DXF",
             {"path": fld("string", "path", "Arquivo de saida", True),
              "native": fld("boolean", "setting", "R2000 nativo", default=True)}, True),
    ToolSpec("export_points", "exportacao", "Exporta pontos topograficos em CSV",
             {"path": fld("string", "path", "Arquivo de saida", True),
              "order": fld("enum", "setting", "Ordem das colunas", default="PNEZD",
                           choices=["PNEZD", "PENZD", "PNEZ", "PENZ", "NEZD", "PXYZ"])}, True),
    ToolSpec("export_ods", "exportacao", "Exporta planilha ODS SIGEF da matricula",
             {"parcel_key": fld("string", "ref", "Matricula", True, ref_kind="parcel"),
              "path": fld("string", "path", "Arquivo de saida", True)}, True,
             needs="modulo Legal"),
]

HANDLERS = {
    "drawing_stats": h_stats, "list_layers": h_layers, "get_selection": h_selection,
    "entity_info": h_entity, "list_points": h_points, "list_parcels": h_parcels,
    "measure_segment": h_segment, "azimuth_between": h_az_pts,
    "distance_between": h_dist_pts, "polygon_metrics": h_metrics,
    "utm_to_geographic": h_utm_geo, "geographic_to_utm": h_geo_utm,
    "python_calc": h_calc, "draw_segment_table": h_seg_table,
    "draw_point_table": h_pt_table, "draw_parcel_table": h_parcel_table,
    "draw_memorial_text": h_memorial, "draw_north": h_north,
    "create_point": h_new_point, "create_polyline": h_new_polyline,
    "create_line": h_new_line, "dimension_between": h_dim, "hatch_entity": h_hatch,
    "traverse_from_points": h_traverse, "contours_from_surface": h_contours,
    "volume_platform": h_volume, "closure_diagnostic": h_closure,
    "overlap_check": h_overlap, "subdivision_check": h_subdiv,
    "export_dxf": h_export_dxf, "export_points": h_export_points,
    "export_ods": h_export_ods,
}

BY_NAME = {t.name: t for t in TOOLS}


def dispatch(name, args, ex, dry=False):
    if name not in HANDLERS:
        return {"error": "ferramenta fora do registro: " + str(name)}
    return HANDLERS[name](args, ex, dry)
