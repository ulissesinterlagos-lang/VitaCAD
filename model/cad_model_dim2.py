"""VitaCAD FASE 2 DIMENSOR - croqui, divergencias, legendas e quadros de area."""
from __future__ import annotations

import copy
import math

try:
    from model.cad_model_topo2 import CADModelTopo2 as _Base
except Exception:
    try:
        from model.cad_model_legal import CADModelLegal as _Base
    except Exception:
        try:
            from model.cad_model_topo import CADModelTopo as _Base
        except Exception:
            from model.cad_model_ext import CADModelEx as _Base

D2_LAYERS = [
    ("CROQUI_SETA", "#FFB020", "CONTINUOUS", 0.25),
    ("CROQUI_LEGENDA", "#E8D9A0", "CONTINUOUS", 0.13),
    ("CROQUI_QUADRO", "#F2F4F7", "CONTINUOUS", 0.20),
    ("ANALISE_DIVERGENCIA", "#FF3B30", "DASHED", 0.30),
    ("ANALISE_ENCAIXE", "#3DDC84", "DASHDOT", 0.25),
]


class CADModelDim2(_Base):
    def __init__(self):
        super().__init__()
        self.divergences: list = []
        self.croquis: list = []
        for n, c, lt, lw in D2_LAYERS:
            self.add_layer(n, c, lt, lw)
        if self.current_layer not in self.layers:
            self.current_layer = "0"

    def _poly(self, layer, pts, closed=False):
        prev = self.current_layer
        self.current_layer = layer
        eid = self.polyline(pts, closed=closed)
        self.current_layer = prev
        return eid

    def _txt(self, layer, pos, s, h=None):
        prev = self.current_layer
        self.current_layer = layer
        eid = self.text(pos, s, h or self.text_height * 0.8)
        self.current_layer = prev
        return eid

    def arrow(self, p_from, p_to, head=None):
        h = head or max(1.0, self.text_height * 0.6)
        dx, dy = p_to[0] - p_from[0], p_to[1] - p_from[1]
        L = math.hypot(dx, dy)
        if L < 1e-9:
            return []
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        b = (p_to[0] - ux * h, p_to[1] - uy * h)
        ids = [self._poly("CROQUI_SETA", [p_from, p_to])]
        ids.append(self._poly("CROQUI_SETA",
                              [p_to, (b[0] + nx * h * 0.35, b[1] + ny * h * 0.35),
                               (b[0] - nx * h * 0.35, b[1] - ny * h * 0.35)], True))
        return ids

    def area_table(self, rows, origin, row_h=None):
        rh = row_h or max(2.0, self.text_height * 1.4)
        w = rh * 14.0
        x, y = origin
        ids = []
        n = len(rows) + 1
        ids.append(self._poly("CROQUI_QUADRO",
                              [(x, y), (x + w, y), (x + w, y + rh * n), (x, y + rh * n)], True))
        ids.append(self._txt("CROQUI_LEGENDA", (x + rh * 0.3, y + rh * (n - 0.75)),
                             "IDENTIFICACAO", rh * 0.5))
        ids.append(self._txt("CROQUI_LEGENDA", (x + w * 0.62, y + rh * (n - 0.75)),
                             "AREA (m2)", rh * 0.5))
        for k, (name, area) in enumerate(rows):
            yy = y + rh * (n - k - 1.75)
            ids.append(self._poly("CROQUI_QUADRO", [(x, yy + rh * 0.75), (x + w, yy + rh * 0.75)]))
            ids.append(self._txt("CROQUI_LEGENDA", (x + rh * 0.3, yy), str(name), rh * 0.45))
            ids.append(self._txt("CROQUI_LEGENDA", (x + w * 0.62, yy), f"{area:.3f}", rh * 0.45))
        self.croquis.append({"tipo": "quadro_areas", "itens": len(rows)})
        return ids

    def legend_box(self, entries, origin, row_h=None):
        rh = row_h or max(2.0, self.text_height * 1.2)
        x, y = origin
        ids = []
        for k, (label, layer) in enumerate(entries):
            yy = y - k * rh * 1.5
            lay = layer if layer in self.layers else "CROQUI_LEGENDA"
            prev = self.current_layer
            self.current_layer = lay
            ids.append(self.polyline([(x, yy), (x + rh, yy), (x + rh, yy + rh), (x, yy + rh)],
                                     closed=True))
            self.current_layer = prev
            ids.append(self._txt("CROQUI_LEGENDA", (x + rh * 1.4, yy + rh * 0.15), label, rh * 0.5))
        return ids

    def mark_divergence(self, p, label="DIVERGENCIA"):
        s = max(1.0, self.text_height * 0.8)
        ids = [self._poly("ANALISE_DIVERGENCIA",
                          [(p[0] - s, p[1] - s), (p[0] + s, p[1] + s)]),
               self._poly("ANALISE_DIVERGENCIA",
                          [(p[0] - s, p[1] + s), (p[0] + s, p[1] - s)]),
               self._txt("ANALISE_DIVERGENCIA", (p[0] + s, p[1] + s), label, s * 0.7)]
        return ids

    def snapshot(self):
        return {"base": super().snapshot(),
                "divergences": copy.deepcopy(self.divergences),
                "croquis": copy.deepcopy(self.croquis)}

    def restore(self, snap):
        if isinstance(snap, dict) and "base" in snap and "divergences" in snap:
            super().restore(snap["base"])
            self.divergences = copy.deepcopy(snap.get("divergences", []))
            self.croquis = copy.deepcopy(snap.get("croquis", []))
            return
        super().restore(snap)
