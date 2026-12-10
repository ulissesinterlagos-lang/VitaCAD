"""VitaCAD FASE 2 - world file (.tfw/.jgw/.pgw) e georreferenciamento de raster."""
from __future__ import annotations

import os

WORLD_EXT = {".tif": ".tfw", ".tiff": ".tfw", ".jpg": ".jgw", ".jpeg": ".jgw",
             ".png": ".pgw", ".bmp": ".bpw"}


def world_path(image_path):
    base, ext = os.path.splitext(str(image_path))
    return base + WORLD_EXT.get(ext.lower(), ".wld")


def read_world(path):
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        vals = [float(x.strip()) for x in fh.read().split() if x.strip()]
    if len(vals) < 6:
        raise ValueError("World file invalido (esperado 6 valores).")
    A, D, B, E, C, Ff = vals[:6]
    return {"A": A, "D": D, "B": B, "E": E, "C": C, "F": Ff}


def write_world(path, A, D, B, E, C, Ff):
    txt = chr(10).join(f"{v:.10f}" for v in (A, D, B, E, C, Ff)) + chr(10)
    with open(path, "wb") as fh:
        fh.write(txt.encode("utf-8"))
    return path


def world_from_bounds(ncols, nrows, xmin, ymax, pixel_size):
    return {"A": pixel_size, "D": 0.0, "B": 0.0, "E": -pixel_size,
            "C": xmin, "F": ymax}


def transform_tuple(w, ncols=0, nrows=0):
    """QTransform(m11,m12,m21,m22,dx,dy) que leva pixel -> cena (Y matematico)."""
    return (w["A"], w["D"], w["B"], w["E"], w["C"], w["F"])


def footprint(w, ncols, nrows):
    def mp(c, r):
        return (w["A"] * c + w["B"] * r + w["C"], w["D"] * c + w["E"] * r + w["F"])
    return [mp(0, 0), mp(ncols, 0), mp(ncols, nrows), mp(0, nrows)]
