"""VitaCAD FASE 4 - extensao aditiva: layouts, hachura associativa, grupos,
nuvens de pontos, tabelas e mtext."""
from __future__ import annotations

import copy

try:
    from model.cad_model_fase3 import CADModelFase3 as _Base
except Exception:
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

from model import dim_advanced, hatch_patterns, paperspace, text_table

F4_LAYERS = [
    ("PAPEL_MOLDURA", "#F2F4F7", "CONTINUOUS", 0.35),
    ("PAPEL_VIEWPORT", "#00D3E0", "CONTINUOUS", 0.20),
    ("PAPEL_TEXTOS", "#E8D9A0", "CONTINUOUS", 0.13),
    ("HACHURA_PADRAO", "#FF4FD8", "CONTINUOUS", 0.09),
    ("HACHURA_CONTORNO", "#FF8A3D", "CONTINUOUS", 0.18),
    ("COTA_ANGULAR", "#3DDC84", "CONTINUOUS", 0.18),
    ("COTA_ORDENADA", "#A78BFA", "CONTINUOUS", 0.18),
    ("TABELA_GRADE", "#F2F4F7", "CONTINUOUS", 0.20),
    ("TABELA_TEXTO", "#E8D9A0", "CONTINUOUS", 0.13),
    ("NUVEM_PONTOS", "#7A8290", "CONTINUOUS", 0.05),
]


class CADModelFase4(_Base):
    def __init__(self):
        super().__init__()
        self.layouts: dict[str, paperspace.Layout] = {}
        self.current_layout = ""
        self.hatch_assoc: dict[int, list] = {}
        self.hatch_rings: dict[int, list] = {}
        self.hatch_meta: dict[int, dict] = {}
        self.groups: dict[str, list] = {}
        self.clouds: dict[str, list] = {}
        self.cloud_meta: dict[str, dict] = {}
        self._group_seq = 1
        for n, c, lt, lw in F4_LAYERS:
            self.add_layer(n, c, lt, lw)
        if self.current_layer not in self.layers:
            self.current_layer = "0"
        self.layouts["Layout1"] = paperspace.Layout()
        self.current_layout = "Layout1"

    # ------------------------------------------------------------- helpers
    def _poly(self, layer, pts, closed=False):
        prev = self.current_layer
        self.current_layer = layer
        eid = self.polyline(pts, closed=closed)
        self.current_layer = prev
        return eid

    def _line(self, layer, a, b):
        prev = self.current_layer
        self.current_layer = layer
        eid = self.line(a, b)
        self.current_layer = prev
        return eid

    def _txt(self, layer, pos, s, h=None, rot=0.0):
        prev = self.current_layer
        self.current_layer = layer
        eid = self.text(pos, s, h or self.text_height * 0.6, rot)
        self.current_layer = prev
        return eid

    def draw_prims4(self, prims):
        ids = []
        for pr in prims:
            if pr[0] == "poly":
                ids.append(self._poly(pr[1], pr[2], pr[3]))
            elif pr[0] == "text":
                ids.append(self._txt(pr[1], pr[2][0], pr[3], pr[4]))
        return ids

    def new_group(self, prefix="G"):
        g = prefix + str(self._group_seq)
        self._group_seq += 1
        self.groups[g] = []
        return g

    # -------------------------------------------------- hachura com ilhas
    def add_pattern_hatch(self, rings, pattern="ANSI31", scale=1.0, angle=0.0,
                          boundary_ids=None, layer="HACHURA_PADRAO"):
        rings = [list(r) for r in rings if len(r) >= 3]
        if not rings:
            return None
        g = self.new_group("HATCH")
        ids = []
        for r in rings:
            ids.append(self._poly("HACHURA_CONTORNO", r, True))
        if str(pattern).upper() == "SOLID" and len(rings) == 1:
            prev = self.current_layer
            self.current_layer = layer
            hid = self.hatch(rings[0], "SOLID", angle, max(0.5, scale))
            self.current_layer = prev
            ids.append(hid)
        else:
            segs = hatch_patterns.pattern_lines(rings, pattern, scale, angle)
            for a, b in segs:
                ids.append(self._line(layer, a, b))
        self.groups[g] = ids
        key = ids[0]
        self.hatch_rings[key] = rings
        self.hatch_meta[key] = {"padrao": pattern, "escala": scale,
                                "angulo": angle, "grupo": g, "segmentos": len(ids)}
        if boundary_ids:
            self.hatch_assoc[key] = list(boundary_ids)
        return key

    def regen_hatch(self, key):
        meta = self.hatch_meta.get(key)
        if meta is None:
            return False
        rings = self.hatch_rings.get(key)
        assoc = self.hatch_assoc.get(key)
        if assoc:
            new_rings = []
            for i, bid in enumerate(assoc):
                e = self.entities.get(bid)
                if e is None:
                    continue
                if e.kind == "circle":
                    from model.hatch import circle_polygon
                    new_rings.append(circle_polygon(e.points[0], e.radius))
                elif len(e.points) >= 3:
                    new_rings.append([(p[0], p[1]) for p in e.points])
            if new_rings:
                rings = new_rings
        g = meta.get("grupo")
        for eid in self.groups.get(g, []):
            self.entities.pop(eid, None)
        self.groups[g] = []
        self.hatch_meta.pop(key, None)
        self.hatch_rings.pop(key, None)
        self.hatch_assoc.pop(key, None)
        nk = self.add_pattern_hatch(rings, meta["padrao"], meta["escala"],
                                    meta["angulo"], assoc)
        return nk is not None

    def regen_all_hatches(self):
        n = 0
        for key in list(self.hatch_meta):
            if self.regen_hatch(key):
                n += 1
        return n

    # ---------------------------------------------------- cotas avancadas
    def add_angular_dim(self, vertex, p1, p2, radius, layer="COTA_ANGULAR"):
        el = dim_advanced.angular_elements(vertex, p1, p2, radius)
        g = self.new_group("DAN")
        ids = [self._poly(layer, el["arc"], False),
               self._line(layer, vertex, p1),
               self._line(layer, vertex, p2),
               self._txt(layer, el["text_pos"], el["text"] + chr(176),
                         self.text_height * 0.6, el["rotation"])]
        self.groups[g] = ids
        return {"grupo": g, "ids": ids, "valor": el["value"], "kind": "angular",
                "p1": p1, "p2": p2}

    def add_ordinate_dim(self, base, point, axis="X", leader=10.0,
                         layer="COTA_ORDENADA"):
        el = dim_advanced.ordinate_elements(base, point, axis, leader)
        g = self.new_group("DOR")
        ids = [self._poly(layer, el["leader"], False),
               self._txt(layer, el["text_pos"], el["text"],
                         self.text_height * 0.6, el["rotation"])]
        self.groups[g] = ids
        return {"grupo": g, "ids": ids, "valor": el["value"],
                "kind": "ordenada-" + el["axis"], "p1": base, "p2": point}

    def add_dim_chain(self, rows, layer="COTAS"):
        prev = self.current_layer
        self.current_layer = layer if layer in self.layers else prev
        ids = []
        for r in rows:
            ids.append(self.dimension(r["kind"], r["p1"], r["p2"], r["q"], r["value"]))
        self.current_layer = prev
        g = self.new_group("DIM")
        self.groups[g] = ids
        return ids

    # ------------------------------------------------------- mtext / table
    def add_mtext(self, text, origin, width, height=None, layer="TEXTOS"):
        h = height or self.text_height * 0.6
        prims = text_table.mtext_prims(text, origin, width, h, layer)
        ids = self.draw_prims4(prims)
        g = self.new_group("MTEXT")
        self.groups[g] = ids
        return ids

    def add_table(self, rows, origin, col_widths=None, row_h=8.0, text_h=3.0):
        prims = text_table.table_prims(rows, origin, col_widths, row_h, text_h)
        ids = self.draw_prims4(prims)
        g = self.new_group("TABLE")
        self.groups[g] = ids
        return ids

    # ---------------------------------------------------------- paper space
    def layout(self, name=None):
        key = name or self.current_layout
        if key not in self.layouts:
            self.layouts[key] = paperspace.Layout(name=key)
        return self.layouts[key]

    def draw_layout_frame(self, name=None, origin=(0.0, 0.0)):
        lay = self.layout(name)
        fr = paperspace.frame_prims(lay)
        ox, oy = origin
        shifted = []
        for pr in fr["prims"]:
            if pr[0] == "poly":
                shifted.append(("poly", pr[1],
                                [(p[0] + ox, p[1] + oy) for p in pr[2]], pr[3]))
            else:
                shifted.append(("text", pr[1],
                                [(pr[2][0][0] + ox, pr[2][0][1] + oy)], pr[3], pr[4]))
        ids = self.draw_prims4(shifted)
        g = self.new_group("LAYOUT")
        self.groups[g] = ids
        return ids

    # ------------------------------------------------------------ nuvens
    def store_cloud(self, name, pts, meta=None):
        self.clouds[name] = [(float(p[0]), float(p[1]), float(p[2])) for p in pts]
        self.cloud_meta[name] = dict(meta or {})
        return name

    def cloud_surface(self, name, cell=1.0, max_points=4000):
        from model import pointcloud
        pts = self.clouds.get(name, [])
        if len(pts) < 3:
            return None
        dec = pointcloud.decimate(pts, cell, "high")
        dec = pointcloud.thin(dec, max_points)
        if hasattr(self, "store_surface"):
            self.store_surface(name, dec)
        elif hasattr(self, "surfaces"):
            self.surfaces[name] = dec
        return dec

    # ---------------------------------------------------- undo compativel
    def snapshot(self):
        return {"base": super().snapshot(),
                "layouts": copy.deepcopy(self.layouts),
                "cur_layout": self.current_layout,
                "hatch_assoc": copy.deepcopy(self.hatch_assoc),
                "hatch_rings": copy.deepcopy(self.hatch_rings),
                "hatch_meta": copy.deepcopy(self.hatch_meta),
                "groups": copy.deepcopy(self.groups),
                "clouds": copy.deepcopy(self.clouds),
                "cloud_meta": copy.deepcopy(self.cloud_meta),
                "gseq": self._group_seq}

    def restore(self, snap):
        if isinstance(snap, dict) and "base" in snap and "layouts" in snap:
            super().restore(snap["base"])
            self.layouts = copy.deepcopy(snap.get("layouts", {}))
            self.current_layout = snap.get("cur_layout", "Layout1")
            self.hatch_assoc = copy.deepcopy(snap.get("hatch_assoc", {}))
            self.hatch_rings = copy.deepcopy(snap.get("hatch_rings", {}))
            self.hatch_meta = copy.deepcopy(snap.get("hatch_meta", {}))
            self.groups = copy.deepcopy(snap.get("groups", {}))
            self.clouds = copy.deepcopy(snap.get("clouds", {}))
            self.cloud_meta = copy.deepcopy(snap.get("cloud_meta", {}))
            self._group_seq = snap.get("gseq", self._group_seq)
            return
        super().restore(snap)
