"""VitaCAD FASE 4 - Paper Space: layouts, viewports e escala de plotagem.

Unidades do papel: milimetros. Escala 1:N significa
1 mm no papel = N/1000 metros no modelo (modelo em metros).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

SIZES = {"A0": (1189.0, 841.0), "A1": (841.0, 594.0), "A2": (594.0, 420.0),
         "A3": (420.0, 297.0), "A4": (297.0, 210.0)}


@dataclass
class Viewport:
    name: str = "VP1"
    x: float = 25.0
    y: float = 20.0
    w: float = 250.0
    h: float = 200.0
    center_x: float = 0.0
    center_y: float = 0.0
    scale: float = 1000.0
    rotation: float = 0.0
    frozen: tuple = ()
    locked: bool = False

    def paper_rect(self):
        return (self.x, self.y, self.w, self.h)

    def model_rect(self):
        """Retangulo do modelo visivel: (x0, y0, largura, altura) em metros."""
        k = self.scale / 1000.0
        mw, mh = self.w * k, self.h * k
        return (self.center_x - mw / 2.0, self.center_y - mh / 2.0, mw, mh)

    def px_per_unit(self, dpi=150.0):
        return (dpi / 25.4) * (1000.0 / max(1e-9, self.scale))


@dataclass
class Layout:
    name: str = "Layout1"
    size: str = "A3"
    landscape: bool = True
    margin: float = 10.0
    left_bind: float = 25.0
    title: str = "VITACAD - PECA TECNICA"
    owner: str = ""
    place: str = ""
    scale_note: str = "1:1000"
    date: str = ""
    viewports: list = field(default_factory=list)

    def paper_size(self):
        w, h = SIZES.get(self.size.upper(), SIZES["A3"])
        return (w, h) if self.landscape else (h, w)

    def drawable(self):
        w, h = self.paper_size()
        return (self.left_bind, self.margin,
                w - self.left_bind - self.margin, h - 2 * self.margin)


def frame_prims(layout):
    """Primitivas do papel: moldura, area util, carimbo e divisoes."""
    W, H = layout.paper_size()
    dx, dy, dw, dh = layout.drawable()
    P = []

    def rect(x, y, w, h, layer="PAPEL_MOLDURA"):
        P.append(("poly", layer, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], True))

    def line(a, b, layer="PAPEL_MOLDURA"):
        P.append(("poly", layer, [a, b], False))

    def text(p, s, h, layer="PAPEL_TEXTOS"):
        P.append(("text", layer, [p], s, h))

    rect(0.0, 0.0, W, H)
    rect(dx, dy, dw, dh)
    tb_w, tb_h = min(180.0, dw * 0.55), 55.0
    tx, ty = dx + dw - tb_w, dy
    rect(tx, ty, tb_w, tb_h)
    rows = 5
    for i in range(1, rows):
        line((tx, ty + tb_h * i / rows), (tx + tb_w, ty + tb_h * i / rows))
    th = 3.2
    labels = [layout.title, layout.owner or "PROPRIETARIO",
              layout.place or "MUNICIPIO / UF", layout.date or "DATA",
              "ESC " + (layout.scale_note or "1:1000")]
    for i, s in enumerate(labels):
        yy = ty + tb_h * (rows - i - 1) / rows + 2.0
        text((tx + 3.0, yy), s, th if i == 0 else th * 0.85)
    for vp in layout.viewports:
        rect(vp.x, vp.y, vp.w, vp.h, "PAPEL_VIEWPORT")
        text((vp.x + 2.0, vp.y + vp.h + 1.5),
             vp.name + "  1:" + str(int(vp.scale)), 2.6)
    return {"prims": P, "W": W, "H": H}


def fit_viewport(vp, model_bounds, margin=1.08, presets=None):
    """Ajusta centro e escala para enquadrar o modelo no viewport."""
    if not model_bounds:
        return False
    x0, y0, x1, y1 = model_bounds
    mw = max(1e-6, (x1 - x0)) * margin
    mh = max(1e-6, (y1 - y0)) * margin
    vp.center_x = (x0 + x1) / 2.0
    vp.center_y = (y0 + y1) / 2.0
    need = max(mw / max(1e-9, vp.w), mh / max(1e-9, vp.h)) * 1000.0
    if presets:
        vp.scale = min((s for s in presets if s >= need), default=need)
    else:
        vp.scale = need
    return True


SCALE_PRESETS = [50, 100, 200, 250, 500, 750, 1000, 1250, 2000, 2500,
                 5000, 10000, 20000, 50000]


def layout_report(layout):
    W, H = layout.paper_size()
    L = ["LAYOUT " + layout.name, "=" * 20,
         "Formato," + layout.size + (" paisagem" if layout.landscape else " retrato"),
         "Papel_mm," + f"{W:.1f} x {H:.1f}", "",
         "Viewport,E_mm,N_mm,L_mm,A_mm,Escala,Centro_E,Centro_N"]
    for v in layout.viewports:
        L.append(",".join([v.name, f"{v.x:.2f}", f"{v.y:.2f}", f"{v.w:.2f}",
                           f"{v.h:.2f}", "1:" + str(int(v.scale)),
                           f"{v.center_x:.3f}", f"{v.center_y:.3f}"]))
    return chr(10).join(L) + chr(10)
