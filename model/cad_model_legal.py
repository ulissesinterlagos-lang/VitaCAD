"""VitaCAD LEGAL - extensao aditiva do model para pecas registrais.
Acopla-se ao Topo se existir; caso contrario, direto ao CADModelEx."""
from __future__ import annotations

import copy

try:
    from model.cad_model_topo import CADModelTopo as _Base
    HAS_TOPO = True
except Exception:
    from model.cad_model_ext import CADModelEx as _Base
    HAS_TOPO = False

from model.registry import Parcel, Registry

LEGAL_LAYERS = [
    ("LEGAL_PERIMETRO", "#00D3E0", "CONTINUOUS", 0.35),
    ("LEGAL_VERTICES", "#FFB020", "CONTINUOUS", 0.18),
    ("LEGAL_ROTULOS", "#E8D9A0", "CONTINUOUS", 0.13),
    ("LEGAL_SOBREPOSICAO", "#FF3B30", "CONTINUOUS", 0.13),
    ("LEGAL_LACUNA", "#FF4FD8", "DASHED", 0.13),
    ("LEGAL_MOSAICO", "#3DDC84", "CONTINUOUS", 0.20),
    ("LEGAL_RESTITUICAO", "#A78BFA", "DASHDOT", 0.25),
]


class CADModelLegal(_Base):
    def __init__(self):
        super().__init__()
        self.registry = Registry()
        self.vertex_types: dict[str, str] = {}
        self.last_restitution = None
        self.last_diagnosis = None
        for n, c, lt, lw in LEGAL_LAYERS:
            self.add_layer(n, c, lt, lw)
        if self.current_layer not in self.layers:
            self.current_layer = "0"

    def draw_perimeter(self, pts, labels=None, layer="LEGAL_PERIMETRO",
                       closed=True, mark=True, label_prefix="V"):
        prev = self.current_layer
        ids = []
        self.current_layer = layer
        ids.append(self.polyline(pts, closed=closed))
        if mark:
            size = max(0.6, self.text_height * 0.35)
            self.current_layer = "LEGAL_VERTICES"
            for p in pts:
                ids.append(self.line((p[0] - size, p[1]), (p[0] + size, p[1])))
                ids.append(self.line((p[0], p[1] - size), (p[0], p[1] + size)))
        if labels is not False:
            self.current_layer = "LEGAL_ROTULOS"
            for i, p in enumerate(pts):
                nm = labels[i] if labels and i < len(labels) else label_prefix + str(i + 1)
                ids.append(self.text((p[0] + self.text_height * 0.5,
                                      p[1] + self.text_height * 0.3),
                                     str(nm), self.text_height * 0.7))
        self.current_layer = prev
        return ids

    def draw_arc_samples(self, samples, layer="LEGAL_RESTITUICAO"):
        prev = self.current_layer
        self.current_layer = layer
        eid = self.polyline(samples, closed=False)
        self.current_layer = prev
        return eid

    def draw_area_fill(self, pts, layer="LEGAL_SOBREPOSICAO", solid=False):
        if len(pts) < 3:
            return None
        prev = self.current_layer
        self.current_layer = layer
        eid = self.hatch(pts, "SOLID" if solid else "LINES", 45.0,
                         max(1.0, self.text_height * 0.6))
        self.current_layer = prev
        return eid

    def parcel_from_polygon(self, pts, matricula="", **kw):
        from model.topology import area
        p = Parcel(matricula=matricula, perimeter=[(q[0], q[1]) for q in pts],
                   area_m2=area(pts), **kw)
        return p

    def register_polygon(self, pts, matricula="", layer="LEGAL_MOSAICO", **kw):
        p = self.parcel_from_polygon(pts, matricula, **kw)
        ids = self.draw_perimeter(pts, layer=layer, label_prefix="V")
        p.entity_id = ids[0] if ids else 0
        key = self.registry.put(p)
        return key, ids

    def set_vertex_type(self, name, kind):
        k = str(kind).upper()[:1]
        if k in ("M", "V", "P"):
            self.vertex_types[str(name)] = k
            return True
        return False

    def insert_virtual_vertices(self, pts, spacing=None, count=0, kind="V"):
        """Insere vertices virtuais/de alinhamento sobre os lados (INCRA)."""
        import math
        out = []
        n = len(pts)
        for i in range(n):
            a = pts[i]
            b = pts[(i + 1) % n]
            out.append((a[0], a[1]))
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            k = int(count) if count else (int(L / spacing) if spacing else 0)
            for j in range(1, max(0, k) + 1):
                f = j / (k + 1.0)
                out.append((a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1])))
                self.set_vertex_type("VIRT_" + str(len(out)), kind)
        return out

    def snapshot(self):
        base = super().snapshot()
        wrap = {"base": base,
                "parcels": copy.deepcopy([p.__dict__ for p in self.registry.parcels.values()]),
                "vtypes": copy.deepcopy(self.vertex_types)}
        return wrap

    def restore(self, snap):
        if isinstance(snap, dict) and "base" in snap and "parcels" in snap:
            super().restore(snap["base"])
            self.registry.parcels.clear()
            for d in snap.get("parcels", []):
                self.registry.put(Parcel(**{k: v for k, v in d.items()
                                            if k in Parcel.__dataclass_fields__}))
            self.vertex_types = copy.deepcopy(snap.get("vtypes", {}))
            return
        super().restore(snap)
