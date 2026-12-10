"""VitaCAD Topo - quantitativos, quadro de coordenadas e memorial descritivo."""
from __future__ import annotations

import math

from model import survey
from model.area_ops import area_gauss, perimeter


def takeoff(model):
    rows = {}
    blocks = {}
    for e in model.entities.values():
        r = rows.setdefault(e.layer, {"camada": e.layer, "entidades": 0,
                                      "comprimento": 0.0, "area": 0.0, "linhas": 0,
                                      "polilinhas": 0, "circulos": 0, "arcos": 0,
                                      "textos": 0, "hachuras": 0, "cotas": 0,
                                      "blocos": 0})
        r["entidades"] += 1
        if e.kind == "line":
            r["linhas"] += 1
            r["comprimento"] += perimeter(e.points, closed=False)
        elif e.kind == "polyline":
            r["polilinhas"] += 1
            r["comprimento"] += perimeter(e.points, closed=e.closed)
            if e.closed:
                r["area"] += abs(area_gauss(e.points))
        elif e.kind == "circle":
            r["circulos"] += 1
            r["comprimento"] += 2.0 * math.pi * e.radius
            r["area"] += math.pi * e.radius * e.radius
        elif e.kind == "arc":
            r["arcos"] += 1
            pts = model.arc_points(e, 48)
            r["comprimento"] += perimeter(pts, closed=False)
        elif e.kind == "text":
            r["textos"] += 1
        elif e.kind == "hatch":
            r["hachuras"] += 1
            r["area"] += abs(area_gauss(e.points))
        elif e.kind == "dimension":
            r["cotas"] += 1
        elif e.kind == "insert":
            r["blocos"] += 1
            blocks[e.block_name] = blocks.get(e.block_name, 0) + 1
    total = {"entidades": sum(r["entidades"] for r in rows.values()),
             "comprimento": sum(r["comprimento"] for r in rows.values()),
             "area": sum(r["area"] for r in rows.values())}
    return {"por_camada": rows, "blocos": blocks, "total": total}


def coordinate_table(points, decimals=3):
    rows = []
    for p in points:
        rows.append((p.name, round(p.x, decimals), round(p.y, decimals),
                     round(p.z, decimals), p.code))
    return rows


def memorial(points, start_name=None, confrontations=None, area_m2=None):
    """Memorial descritivo de poligonal fechada (azimutes + distancias)."""
    if len(points) < 3:
        return "Poligono insuficiente para memorial (minimo 3 vertices)."
    names = [p.name for p in points]
    xy = [(p.x, p.y) for p in points]
    conf = confrontations or {}
    lines = ["MEMORIAL DESCRITIVO", ""]
    a = abs(area_gauss(xy)) if area_m2 is None else float(area_m2)
    per = perimeter(xy, closed=True)
    lines.append("Area: " + f"{a:.3f}" + " m2 (" + f"{a / 10000.0:.6f}" + " ha)")
    lines.append("Perimetro: " + f"{per:.3f}" + " m")
    lines.append("")
    lines.append("Partindo do vertice " + (start_name or names[0]) + ", de coordenadas "
                 + "E=" + f"{xy[0][0]:.3f}" + " N=" + f"{xy[0][1]:.3f}" + ";")
    n = len(xy)
    for i in range(n):
        j = (i + 1) % n
        az = survey.azimute(xy[i], xy[j])
        q, ang = survey.rumo(az)
        d = math.hypot(xy[j][0] - xy[i][0], xy[j][1] - xy[i][1])
        conf_txt = conf.get(names[i] + "-" + names[j], "")
        seg = ("deste, segue com azimute de " + survey.dms(az) + " (rumo "
               + survey.dms(ang) + " " + q + ") e distancia de " + f"{d:.3f}"
               + " m, ate o vertice " + names[j])
        if conf_txt:
            seg += ", confrontando com " + conf_txt
        lines.append(seg + ";")
    lines.append("")
    lines.append("fechando assim o perimetro descrito.")
    return NL_JOIN(lines)


def NL_JOIN(seq):
    return chr(10).join(seq)
