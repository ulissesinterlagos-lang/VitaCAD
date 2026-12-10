"""VitaCAD Topo - extensao ADITIVA do model: pontos, superficies, alinhamentos.

Nao altera CADModel/CADModelEx. Entidades novas reutilizam kinds existentes
(line/text/polyline), portanto o SceneAdapter nao precisa de nenhuma mudanca.
"""
from __future__ import annotations

import copy
from dataclasses import dataclass, field

from model.cad_model_ext import CADModelEx

TOPO_LAYERS = [
    ("TOPO_PONTOS", "#FFB020", "CONTINUOUS", 0.18),
    ("TOPO_NOMES", "#E8D9A0", "CONTINUOUS", 0.13),
    ("TOPO_COTAS", "#3DDC84", "CONTINUOUS", 0.13),
    ("TOPO_POLIGONAL", "#2D7FF9", "DASHDOT", 0.25),
    ("TOPO_NIVELAMENTO", "#A78BFA", "CONTINUOUS", 0.18),
    ("CURVAS_NIVEL", "#C08A5A", "CONTINUOUS", 0.13),
    ("CURVAS_MESTRAS", "#FF8A3D", "CONTINUOUS", 0.25),
    ("TOPO_PERFIL", "#00D3E0", "CONTINUOUS", 0.20),
    ("TOPO_SECAO", "#7A8290", "DASHED", 0.13),
    ("TOPO_EIXO", "#FF3B30", "CENTER", 0.20),
    ("TOPO_DIVISAO", "#FF4FD8", "DASHED", 0.25),
]


@dataclass
class SurveyPoint:
    name: str
    x: float
    y: float
    z: float = 0.0
    code: str = ""
    desc: str = ""
    ids: list = field(default_factory=list)


class CADModelTopo(CADModelEx):
    def __init__(self) -> None:
        super().__init__()
        self.survey_points: dict[str, SurveyPoint] = {}
        self.surfaces: dict[str, list] = {}
        self.alignments: dict[str, list] = {}
        self.traverses: list = []
        self.level_runs: list = []
        self.divisions: list = []
        self._pt_seq = 1
        for n, c, lt, lw in TOPO_LAYERS:
            self.add_layer(n, c, lt, lw)
        self.current_layer = "PAREDES"

    # ------------------------------------------------------------- pontos
    def next_point_name(self) -> str:
        while ("P" + str(self._pt_seq)) in self.survey_points:
            self._pt_seq += 1
        name = "P" + str(self._pt_seq)
        self._pt_seq += 1
        return name

    def add_survey_point(self, name, x, y, z=0.0, code="", desc="", marker=None):
        name = str(name).strip() or self.next_point_name()
        if name in self.survey_points:
            self.remove_survey_point(name)
        size = float(marker) if marker else max(0.6, self.text_height * 0.35)
        prev = self.current_layer
        ids = []
        self.current_layer = "TOPO_PONTOS"
        ids.append(self.line((x - size, y), (x + size, y)))
        ids.append(self.line((x, y - size), (x, y + size)))
        self.current_layer = "TOPO_NOMES"
        ids.append(self.text((x + size * 1.2, y + size * 0.4), name, self.text_height * 0.7))
        if abs(float(z)) > 1e-9:
            self.current_layer = "TOPO_COTAS"
            ids.append(self.text((x + size * 1.2, y - size * 1.6), f"{float(z):.3f}",
                                 self.text_height * 0.6))
        self.current_layer = prev
        self.survey_points[name] = SurveyPoint(name, float(x), float(y), float(z),
                                               str(code), str(desc), ids)
        return name

    def remove_survey_point(self, name) -> bool:
        p = self.survey_points.get(name)
        if p is None:
            return False
        for i in p.ids:
            self.entities.pop(i, None)
        self.survey_points.pop(name, None)
        return True

    def move_survey_point(self, name, x, y, z=None) -> bool:
        p = self.survey_points.get(name)
        if p is None:
            return False
        self.add_survey_point(name, x, y, p.z if z is None else z, p.code, p.desc)
        return True

    def point_list(self):
        return [self.survey_points[k] for k in sorted(self.survey_points)]

    def points_xyz(self, names=None):
        seq = self.point_list() if names is None else [
            self.survey_points[n] for n in names if n in self.survey_points]
        return [(p.x, p.y, p.z) for p in seq]

    def import_points(self, rows, prefix="", overwrite=True):
        n = 0
        for r in rows:
            name = str(r.get("name") or "").strip() or self.next_point_name()
            if prefix:
                name = prefix + name
            if name in self.survey_points and not overwrite:
                continue
            self.add_survey_point(name, r["x"], r["y"], r.get("z", 0.0),
                                  r.get("code", ""), r.get("desc", ""))
            n += 1
        return n

    # -------------------------------------------------------- superficies
    def build_surface(self, name="MDT", names=None):
        pts = self.points_xyz(names)
        if len(pts) < 3:
            return None
        from model.terrain import TIN
        self.surfaces[name] = pts
        return TIN(pts)

    def get_tin(self, name="MDT"):
        from model.terrain import TIN
        pts = self.surfaces.get(name)
        if not pts or len(pts) < 3:
            return None
        return TIN(pts)

    def draw_contours(self, levels, index_every=5, base_index=0):
        prev = self.current_layer
        created = []
        k = base_index
        for lv, polylines in levels:
            major = (index_every > 0 and k % index_every == 0)
            self.current_layer = "CURVAS_MESTRAS" if major else "CURVAS_NIVEL"
            for pl in polylines:
                if len(pl) >= 2:
                    created.append(self.polyline(pl, closed=False))
            if major and polylines:
                self.current_layer = "TOPO_COTAS"
                pl = max(polylines, key=len)
                mid = pl[len(pl) // 2]
                created.append(self.text((mid[0], mid[1]), f"{lv:.2f}",
                                         self.text_height * 0.6))
            k += 1
        self.current_layer = prev
        return created

    def draw_polyline_on(self, layer, pts, closed=False):
        prev = self.current_layer
        self.current_layer = layer
        eid = self.polyline(pts, closed=closed)
        self.current_layer = prev
        return eid

    def draw_profile(self, rows, origin=(0.0, 0.0), h_scale=1.0, v_scale=10.0, label="PERFIL"):
        prev = self.current_layer
        self.current_layer = "TOPO_PERFIL"
        pts = [(origin[0] + r[0] * h_scale, origin[1] + r[4] * v_scale) for r in rows]
        ids = [self.polyline(pts, closed=False)] if len(pts) >= 2 else []
        self.current_layer = "TOPO_NOMES"
        if pts:
            ids.append(self.text((pts[0][0], pts[0][1] + self.text_height * 2.0),
                                 label + "  VH " + f"{v_scale:g}:1", self.text_height))
        self.current_layer = prev
        return ids

    def draw_section(self, samples, design_z, origin, v_scale=5.0, label="SECAO"):
        prev = self.current_layer
        self.current_layer = "TOPO_SECAO"
        pts = [(origin[0] + o, origin[1] + z * v_scale) for o, z in samples]
        ids = [self.polyline(pts, closed=False)] if len(pts) >= 2 else []
        self.current_layer = "TOPO_EIXO"
        if samples:
            o0, o1 = samples[0][0], samples[-1][0]
            ids.append(self.line((origin[0] + o0, origin[1] + design_z * v_scale),
                                 (origin[0] + o1, origin[1] + design_z * v_scale)))
        self.current_layer = "TOPO_NOMES"
        if pts:
            ids.append(self.text((pts[0][0], pts[0][1] + self.text_height * 2.0),
                                 label, self.text_height * 0.8))
        self.current_layer = prev
        return ids

    # --------------------------------------------------- undo compativel
    def snapshot(self):
        return {"entities": super().snapshot(),
                "points": copy.deepcopy(self.survey_points),
                "surfaces": copy.deepcopy(self.surfaces),
                "alignments": copy.deepcopy(self.alignments),
                "traverses": copy.deepcopy(self.traverses),
                "level_runs": copy.deepcopy(self.level_runs),
                "divisions": copy.deepcopy(self.divisions),
                "seq": self._pt_seq}

    def restore(self, snap):
        if isinstance(snap, dict) and "entities" in snap:
            super().restore(snap["entities"])
            self.survey_points = copy.deepcopy(snap.get("points", {}))
            self.surfaces = copy.deepcopy(snap.get("surfaces", {}))
            self.alignments = copy.deepcopy(snap.get("alignments", {}))
            self.traverses = copy.deepcopy(snap.get("traverses", []))
            self.level_runs = copy.deepcopy(snap.get("level_runs", []))
            self.divisions = copy.deepcopy(snap.get("divisions", []))
            self._pt_seq = snap.get("seq", self._pt_seq)
            return
        super().restore(snap)
