"""VitaCAD - parametros e matematica de impressao/plotagem. Sem Qt."""
from __future__ import annotations

from dataclasses import dataclass

PAPERS = {"A0": (841.0, 1189.0), "A1": (594.0, 841.0), "A2": (420.0, 594.0), "A3": (297.0, 420.0),
          "A4": (210.0, 297.0), "Carta": (215.9, 279.4), "Oficio": (216.0, 330.0),
          "Tabloide": (279.4, 431.8)}
UNITS_MM = {"m": 1000.0, "cm": 10.0, "mm": 1.0}
STD_SCALES = [1, 2, 2.5, 4, 5, 10, 20, 25, 40, 50, 75, 100, 125, 150, 200, 250, 300, 400, 500,
              600, 750, 1000, 1250, 1500, 2000, 2500, 3000, 4000, 5000, 7500, 10000, 15000,
              20000, 25000, 50000, 100000]


@dataclass
class PlotSetup:
    paper: str = "A3"
    landscape: bool = True
    margin: float = 10.0
    unit: str = "m"
    scale_mode: str = "fit_std"      # fit_std | fit | fixed
    scale_n: float = 100.0
    style: str = "color"             # color | mono | gray
    lw_mode: str = "layer"           # layer | uniform
    uniform_mm: float = 0.25
    frame: bool = False
    copies: int = 1


@dataclass
class Layout:
    k: float
    n: float
    ox: float
    oy: float
    area_w: float
    area_h: float
    paper_w: float
    paper_h: float
    avail_w: float
    avail_h: float
    fits: bool


def paper_size(setup):
    w, h = PAPERS.get(setup.paper, PAPERS["A4"])
    return (max(w, h), min(w, h)) if setup.landscape else (min(w, h), max(w, h))


def window_bounds(x1, y1, x2, y2):
    return (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))


def fit_scale(avail_w, avail_h, w, h, unit_mm):
    w, h = max(w, 1e-9), max(h, 1e-9)
    exact = unit_mm / min(avail_w / w, avail_h / h)
    std = next((s for s in STD_SCALES if s >= exact * (1 - 1e-9)), exact)
    return exact, float(std)


def compute_layout(setup, bounds, paper=None):
    xmin, ymin, xmax, ymax = bounds
    w, h = max(xmax - xmin, 1e-9), max(ymax - ymin, 1e-9)
    pw, ph = paper if paper else paper_size(setup)
    m = max(0.0, setup.margin)
    aw, ah = max(1.0, pw - 2 * m), max(1.0, ph - 2 * m)
    unit_mm = UNITS_MM.get(setup.unit, 1000.0)
    exact, std = fit_scale(aw, ah, w, h, unit_mm)
    n = exact if setup.scale_mode == "fit" else (max(1e-6, float(setup.scale_n)) if setup.scale_mode == "fixed" else std)
    k = unit_mm / n
    fits = w * k <= aw + 1e-6 and h * k <= ah + 1e-6
    return Layout(k, n, m + (aw - w * k) / 2.0, m + (ah - h * k) / 2.0, w, h, pw, ph, aw, ah, fits)


def to_paper(layout, bounds, x, y):
    return (layout.ox + (x - bounds[0]) * layout.k, layout.oy + (bounds[3] - y) * layout.k)


def _lum(hexcolor):
    h = hexcolor.lstrip("#")
    if len(h) != 6:
        return 0.0
    return 0.299 * int(h[0:2], 16) + 0.587 * int(h[2:4], 16) + 0.114 * int(h[4:6], 16)


def print_color(hexcolor, style="color"):
    """Branco/cores claras viram preto. mono = tudo preto; gray = tons de cinza."""
    if style == "mono":
        return "#000000"
    lum = _lum(hexcolor)
    if lum >= 205:
        return "#000000"
    if style == "gray":
        g = int(min(lum, 150))
        return "#%02X%02X%02X" % (g, g, g)
    return hexcolor.upper() if hexcolor.startswith("#") else hexcolor


def scale_label(n):
    return "1:%g" % (round(n, 2) if n < 100 else round(n))
