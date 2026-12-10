"""VitaCAD FASE 3 - extensao aditiva: alinhamentos, estilos, observacoes, tiles."""
from __future__ import annotations

import copy
import math

try:
    from model.cad_model_dim2 import CADModelDim2 as _Base
except Exception:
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

from model.dimstyle_ext import StyleBookEx as StyleBook

F3_LAYERS = [
    ("VIA_ESPIRAL", "#FF8A3D", "CONTINUOUS", 0.25),
    ("VIA_SUPERELEV", "#A78BFA", "DASHED", 0.15),
    ("VIA_INTERSECAO", "#3DDC84", "CONTINUOUS", 0.25),
    ("VIA_GIRO", "#7A8290", "DASHDOT", 0.13),
    ("TOPO_OBSERVACOES", "#FFB020", "DOTTED", 0.13),
    ("CURVAS_SUAVES", "#C08A5A", "CONTINUOUS", 0.15),
    ("CURVAS_ROTULOS", "#E8D9A0", "CONTINUOUS", 0.13),
    ("MOSAICO_TILES", "#7A8290", "CONTINUOUS", 0.09),
]


class CADModelFase3(_Base):
    def __init__(self):
        super().__init__()
        self.dimstyles = StyleBook()
        self.alignments: dict = {}
        self.observations: list = []
        self.fieldbooks: list = []
        self.mosaics: list = []
        self.smoothed: list = []
        for n, c, lt, lw in F3_LAYERS:
            self.add_layer(n, c, lt, lw)
        if self.current_layer not in self.layers:
            self.current_layer = "0"

    def _poly(self, layer, pts, closed=False):
        prev = self.current_layer
        self.current_layer = layer
        eid = self.polyline(pts, closed=closed)
        self.current_layer = prev
        return eid

    def _txt(self, layer, pos, s, h=None, rot=0.0):
        prev = self.current_layer
        self.current_layer = layer
        eid = self.text(pos, s, h or self.text_height * 0.6, rot)
        self.current_layer = prev
        return eid

    def draw_alignment(self, name, res, layer="VIA_ESPIRAL", label=True):
        ids = [self._poly(layer, res["pontos"], False)]
        self.alignments[name] = {"elementos": res["elementos"],
                                 "estacas": res["estacas"]}
        if label:
            for tag in ("TS", "SC", "CS", "ST"):
                st = res["estacas"][tag]
                frac = ((st - res["estacas"]["TS"])
                        / max(1e-9, res["elementos"]["L_total"]))
                k = min(len(res["pontos"]) - 1, max(0, int(frac * (len(res["pontos"]) - 1))))
                p = res["pontos"][k]
                ids.append(self._txt("CURVAS_ROTULOS",
                                     (p[0] + self.text_height * 0.4,
                                      p[1] + self.text_height * 0.4), tag))
        return ids

    def draw_smoothed_contours(self, levels, iterations=2, label=True,
                               spacing=120.0, index_every=5):
        from model.contour_smooth import chaikin, label_contours
        ids = []
        smoothed = []
        for lv, polylines in levels:
            new = [chaikin(pl, iterations) for pl in polylines if len(pl) >= 3]
            smoothed.append((lv, new))
            for pl in new:
                ids.append(self._poly("CURVAS_SUAVES", pl, False))
        if label:
            for lb in label_contours(smoothed, spacing, self.text_height * 0.55,
                                     index_every=index_every):
                ids.append(self._txt("CURVAS_ROTULOS", lb["pos"],
                                     f"{lb['cota']:.2f}", lb["altura"], lb["rot"]))
        self.smoothed = smoothed
        return ids

    def apply_dimstyle(self, ids=None, name=None):
        targets = ids if ids is not None else list(self.entities)
        n = 0
        for eid in targets:
            e = self.entities.get(eid)
            if e is not None and self.dimstyles.apply_to_entity(e, name):
                n += 1
        return n

    def add_observations(self, obs, source=""):
        self.observations.extend(obs)
        self.fieldbooks.append({"fonte": source, "obs": len(obs)})
        return len(obs)

    def snapshot(self):
        return {"base": super().snapshot(),
                "alignments": copy.deepcopy(self.alignments),
                "observations": copy.deepcopy(self.observations),
                "fieldbooks": copy.deepcopy(self.fieldbooks),
                "mosaics": copy.deepcopy(self.mosaics),
                "dimstyles": copy.deepcopy([s.__dict__ for s in self.dimstyles.styles.values()]),
                "dimcurrent": self.dimstyles.current}

    def restore(self, snap):
        if isinstance(snap, dict) and "base" in snap and "alignments" in snap:
            super().restore(snap["base"])
            self.alignments = copy.deepcopy(snap.get("alignments", {}))
            self.observations = copy.deepcopy(snap.get("observations", []))
            self.fieldbooks = copy.deepcopy(snap.get("fieldbooks", []))
            self.mosaics = copy.deepcopy(snap.get("mosaics", []))
            from model.dimstyle import DimStyle
            for d in snap.get("dimstyles", []):
                st = DimStyle(**{k: v for k, v in d.items()
                                 if k in DimStyle.__dataclass_fields__})
                self.dimstyles.styles[st.name] = st
            self.dimstyles.current = snap.get("dimcurrent", "PADRAO")
            return
        super().restore(snap)
