"""VitaCAD FASE 2 - folha padrao INCRA, malha UTM, carimbo, norte, situacao."""
from __future__ import annotations

import math

SIZES = {"A0": (1189.0, 841.0), "A1": (841.0, 594.0), "A2": (594.0, 420.0),
         "A3": (420.0, 297.0), "A4": (297.0, 210.0)}


def sheet_polys(size="A3", scale=1000.0, origin=(0.0, 0.0)):
    """Retorna primitivas em unidades do desenho (m) para a prancha."""
    wmm, hmm = SIZES.get(size.upper(), SIZES["A3"])
    k = float(scale) / 1000.0
    W, H = wmm * k, hmm * k
    ox, oy = origin
    m = 10.0 * k
    inner_left = ox + 25.0 * k
    prims = []

    def rect(x, y, w, h, layer):
        prims.append(("poly", layer, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], True))

    def line(a, b, layer):
        prims.append(("poly", layer, [a, b], False))

    def text(p, s, h, layer):
        prims.append(("text", layer, [p], s, h))

    rect(ox, oy, W, H, "PRANCHA_MOLDURA")
    rect(inner_left, oy + m, W - 25.0 * k - m, H - 2 * m, "PRANCHA_MOLDURA")
    tb_w, tb_h = 180.0 * k, 60.0 * k
    tx = ox + W - m - tb_w
    ty = oy + m
    rect(tx, ty, tb_w, tb_h, "PRANCHA_MOLDURA")
    for i in range(1, 5):
        line((tx, ty + tb_h * i / 5.0), (tx + tb_w, ty + tb_h * i / 5.0), "PRANCHA_MOLDURA")
    th = 4.0 * k
    text((tx + 3 * k, ty + tb_h - 9 * k), "VITACAD - PECA TECNICA", th, "PRANCHA_TEXTOS")
    text((tx + 3 * k, ty + tb_h * 0.62), "IMAVEL / PROPRIETARIO", th * 0.8, "PRANCHA_TEXTOS")
    text((tx + 3 * k, ty + tb_h * 0.42), "MUNICIPIO / UF", th * 0.8, "PRANCHA_TEXTOS")
    text((tx + 3 * k, ty + tb_h * 0.22), "DATUM SIRGAS2000 - FUSO", th * 0.8, "PRANCHA_TEXTOS")
    text((tx + 3 * k, ty + tb_h * 0.02 + 2 * k), "ESC 1:" + str(int(scale)), th * 0.9, "PRANCHA_TEXTOS")
    return {"prims": prims, "W": W, "H": H, "origin": origin,
            "draw_area": (inner_left, oy + m, W - 25.0 * k - m, H - 2 * m)}


def coord_grid(bbox, step=100.0, cross=6.0, label_h=4.0):
    x0, y0, x1, y1 = bbox
    step = max(1.0, float(step))
    prims = []
    i0 = int(math.ceil(x0 / step))
    i1 = int(math.floor(x1 / step))
    j0 = int(math.ceil(y0 / step))
    j1 = int(math.floor(y1 / step))
    for i in range(i0, i1 + 1):
        x = i * step
        for j in range(j0, j1 + 1):
            y = j * step
            prims.append(("poly", "PRANCHA_MALHA",
                          [(x - cross, y), (x + cross, y)], False))
            prims.append(("poly", "PRANCHA_MALHA",
                          [(x, y - cross), (x, y + cross)], False))
            prims.append(("text", "PRANCHA_TEXTOS", [(x + cross * 0.4, y + cross * 0.4)],
                          f"{x:.0f}", label_h))
    for j in range(j0, j1 + 1):
        y = j * step
        prims.append(("text", "PRANCHA_TEXTOS", [(x0 + cross, y + cross * 0.4)],
                      f"{y:.0f}", label_h))
    return prims


def north_arrow(pos, size=20.0):
    x, y = pos
    s = float(size)
    return [("poly", "PRANCHA_MOLDURA",
             [(x, y + s), (x - s * 0.28, y), (x, y + s * 0.22), (x + s * 0.28, y)], True),
            ("text", "PRANCHA_TEXTOS", [(x - s * 0.16, y + s * 1.1)], "N", s * 0.45)]


def situation_plan(parcel, origin, size=120.0, roads=None, labels=None):
    """Croqui de situacao: poligono simplificado + vias + rotulos."""
    xs = [p[0] for p in parcel]
    ys = [p[1] for p in parcel]
    x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
    w, h = max(1e-6, x1 - x0), max(1e-6, y1 - y0)
    k = size / max(w, h)
    ox, oy = origin

    def mp(p):
        return (ox + (p[0] - x0) * k, oy + (p[1] - y0) * k)

    prims = [("poly", "PRANCHA_SITUACAO", [mp(p) for p in parcel], True)]
    for r in (roads or []):
        prims.append(("poly", "PRANCHA_SITUACAO", [mp(p) for p in r], False))
    th = size * 0.05
    prims.append(("text", "PRANCHA_TEXTOS", [(ox, oy + size * 1.05)],
                  "PLANTA DE SITUACAO", th))
    for txt, p in (labels or []):
        prims.append(("text", "PRANCHA_TEXTOS", [mp(p)], txt, th * 0.8))
    return prims


def legend(entries, origin, height=5.0, width=40.0):
    prims = []
    x, y = origin
    for k, (label, layer) in enumerate(entries):
        yy = y - k * height * 1.6
        prims.append(("poly", layer,
                      [(x, yy), (x + height, yy), (x + height, yy + height), (x, yy + height)], True))
        prims.append(("text", "PRANCHA_TEXTOS", [(x + height * 1.4, yy + height * 0.15)],
                      label, height * 0.7))
    return prims
