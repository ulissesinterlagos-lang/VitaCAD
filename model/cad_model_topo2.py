"""VitaCAD FASE 2 TOPO - extensao aditiva do model (raster, temas, prancha, lotes)."""
from __future__ import annotations

import copy

try:
    from model.cad_model_legal import CADModelLegal as _Base
except Exception:
    try:
        from model.cad_model_topo import CADModelTopo as _Base
    except Exception:
        from model.cad_model_ext import CADModelEx as _Base

TOPO2_LAYERS = [
    ("TOPO_MLINE", "#00D3E0", "CONTINUOUS", 0.20),
    ("TOPO_TALUDE", "#C08A5A", "CONTINUOUS", 0.13),
    ("TOPO_BREAKLINE", "#FF8A3D", "DASHDOT", 0.25),
    ("TEMA_DECL_1", "#3DDC84", "CONTINUOUS", 0.09),
    ("TEMA_DECL_2", "#A8E05F", "CONTINUOUS", 0.09),
    ("TEMA_DECL_3", "#FFB020", "CONTINUOUS", 0.09),
    ("TEMA_DECL_4", "#FF8A3D", "CONTINUOUS", 0.09),
    ("TEMA_DECL_5", "#FF3B30", "CONTINUOUS", 0.09),
    ("TEMA_DECL_6", "#A78BFA", "CONTINUOUS", 0.09),
    ("TEMA_HIPSO", "#2D7FF9", "CONTINUOUS", 0.09),
    ("TEMA_AGUA", "#00A8FF", "CONTINUOUS", 0.13),
    ("PROJETO_PLATO", "#FF4FD8", "DASHED", 0.25),
    ("PROJETO_TALUDE", "#FF8A3D", "DASHED", 0.18),
    ("VIA_EIXO", "#FF3B30", "CENTER", 0.25),
    ("VIA_GABARITO", "#3DDC84", "CONTINUOUS", 0.18),
    ("LOTEAMENTO", "#FFB020", "CONTINUOUS", 0.25),
    ("LOTE_ROTULOS", "#E8D9A0", "CONTINUOUS", 0.13),
    ("PRANCHA_MOLDURA", "#F2F4F7", "CONTINUOUS", 0.35),
    ("PRANCHA_MALHA", "#7A8290", "CONTINUOUS", 0.09),
    ("PRANCHA_TEXTOS", "#E8D9A0", "CONTINUOUS", 0.13),
    ("PRANCHA_SITUACAO", "#00D3E0", "CONTINUOUS", 0.20),
]


class CADModelTopo2(_Base):
    def __init__(self):
        super().__init__()
        self.rasters: dict[str, dict] = {}
        self.surfaces2: dict[str, list] = {}
        self.breaklines: dict[str, list] = {}
        self.lots: list = []
        self.sheets: list = []
        self.thematic: dict[str, dict] = {}
        for n, c, lt, lw in TOPO2_LAYERS:
            self.add_layer(n, c, lt, lw)
        if self.current_layer not in self.layers:
            self.current_layer = "0"

    def draw_poly_on(self, layer, pts, closed=False):
        prev = self.current_layer
        self.current_layer = layer
        eid = self.polyline(pts, closed=closed)
        self.current_layer = prev
        return eid

    def draw_many(self, layer, polys, closed=True):
        prev = self.current_layer
        self.current_layer = layer
        ids = [self.polyline(p, closed=closed) for p in polys if len(p) >= 2]
        self.current_layer = prev
        return ids

    def draw_text_on(self, layer, pos, text, height=None):
        prev = self.current_layer
        self.current_layer = layer
        eid = self.text(pos, text, height or self.text_height)
        self.current_layer = prev
        return eid

    def draw_prims(self, prims):
        ids = []
        for pr in prims:
            if pr[0] == "poly":
                ids.append(self.draw_poly_on(pr[1], pr[2], pr[3]))
            elif pr[0] == "text":
                ids.append(self.draw_text_on(pr[1], pr[2][0], pr[3], pr[4]))
        return ids

    def draw_thematic(self, cells, layer_prefix="TEMA_DECL_", solid=True):
        prev = self.current_layer
        ids = []
        for k, poly in cells:
            lay = layer_prefix + str(int(k) + 1)
            if lay not in self.layers:
                lay = "TEMA_HIPSO"
            self.current_layer = lay
            if solid:
                ids.append(self.hatch(poly, "SOLID", 45.0, max(1.0, self.text_height)))
            else:
                ids.append(self.polyline(poly, closed=True))
        self.current_layer = prev
        return ids

    def store_surface(self, name, pts):
        self.surfaces2[name] = [(float(p[0]), float(p[1]), float(p[2])) for p in pts]
        if hasattr(self, "surfaces"):
            self.surfaces[name] = list(self.surfaces2[name])
        return name

    def surface_points(self, name):
        if name in self.surfaces2:
            return self.surfaces2[name]
        return getattr(self, "surfaces", {}).get(name, [])

    def snapshot(self):
        return {"base": super().snapshot(),
                "rasters": copy.deepcopy(self.rasters),
                "surfaces2": copy.deepcopy(self.surfaces2),
                "breaklines": copy.deepcopy(self.breaklines),
                "lots": copy.deepcopy(self.lots),
                "sheets": copy.deepcopy(self.sheets),
                "thematic": copy.deepcopy(self.thematic)}

    def restore(self, snap):
        if isinstance(snap, dict) and "base" in snap and "surfaces2" in snap:
            super().restore(snap["base"])
            self.rasters = copy.deepcopy(snap.get("rasters", {}))
            self.surfaces2 = copy.deepcopy(snap.get("surfaces2", {}))
            self.breaklines = copy.deepcopy(snap.get("breaklines", {}))
            self.lots = copy.deepcopy(snap.get("lots", []))
            self.sheets = copy.deepcopy(snap.get("sheets", []))
            self.thematic = copy.deepcopy(snap.get("thematic", {}))
            return
        super().restore(snap)
