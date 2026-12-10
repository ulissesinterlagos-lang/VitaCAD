"""VitaCAD - camadas reais, blocos (INSERT), estilos e grips."""
from __future__ import annotations

import copy
import math
from dataclasses import dataclass, field

from model import linetypes
from model.cad_model import CADModel, Entity

Point = tuple[float, float]


@dataclass
class Layer:
    name: str
    color: str = "#FFFFFF"
    linetype: str = "CONTINUOUS"
    lineweight: float = 0.25
    visible: bool = True
    frozen: bool = False
    locked: bool = False
    plottable: bool = True


@dataclass
class BlockDef:
    name: str
    base_point: Point = (0.0, 0.0)
    entities: list = field(default_factory=list)
    description: str = ""


@dataclass
class EntityEx(Entity):
    color: str = "BYLAYER"
    linetype: str = "BYLAYER"
    lineweight: float = -1.0
    block_name: str = ""
    scale: float = 1.0


@dataclass
class Grip:
    kind: str
    index: int
    point: Point


DEFAULT_LAYERS = [
    ("0", "#F2F4F7", "CONTINUOUS", 0.25),
    ("EIXOS", "#FF3B30", "CENTER", 0.18),
    ("PAREDES", "#FFFFFF", "CONTINUOUS", 0.50),
    ("PILARES", "#2D7FF9", "CONTINUOUS", 0.35),
    ("PORTAS", "#FFB020", "CONTINUOUS", 0.25),
    ("JANELAS", "#00D3E0", "CONTINUOUS", 0.25),
    ("COTAS", "#3DDC84", "CONTINUOUS", 0.18),
    ("HACHURA", "#FF4FD8", "CONTINUOUS", 0.13),
    ("TEXTOS", "#E8D9A0", "CONTINUOUS", 0.18),
    ("CONSTRUCAO", "#7A8290", "DASHED", 0.13),
]


class CADModelEx(CADModel):
    def __init__(self) -> None:
        super().__init__()
        self.layers: dict[str, Layer] = {}
        self.layer_order: list[str] = []
        for n, c, lt, lw in DEFAULT_LAYERS:
            self.add_layer(n, c, lt, lw)
        self.blocks: dict[str, BlockDef] = {}
        self.ltscale = 1.0
        self.lineweight_display = False
        self.text_height = 12.0
        self.dim_scale = 1.0
        self.hatch_angle = 45.0
        self.hatch_spacing = 8.0
        self.current_layer = "PAREDES"

    @property
    def layer_names(self):
        return list(self.layer_order)

    def add_layer(self, name, color="#FFFFFF", linetype="CONTINUOUS", lineweight=0.25):
        name = str(name).strip().upper().replace(" ", "_") or "0"
        if name in self.layers:
            return self.layers[name]
        lay = Layer(name, color, linetype, float(lineweight))
        self.layers[name] = lay
        self.layer_order.append(name)
        return lay

    def remove_layer(self, name, reassign="0") -> int:
        if name in ("0", self.current_layer) or name not in self.layers:
            return -1
        moved = 0
        for e in self.entities.values():
            if e.layer == name:
                e.layer = reassign if reassign in self.layers else "0"
                moved += 1
        self.layers.pop(name, None)
        if name in self.layer_order:
            self.layer_order.remove(name)
        return moved

    def rename_layer(self, old, new) -> bool:
        new = str(new).strip().upper().replace(" ", "_")
        if not new or old not in self.layers or new in self.layers:
            return False
        lay = self.layers.pop(old)
        lay.name = new
        self.layers[new] = lay
        self.layer_order[self.layer_order.index(old)] = new
        for e in self.entities.values():
            if e.layer == old:
                e.layer = new
        for b in self.blocks.values():
            for t in b.entities:
                if t.layer == old:
                    t.layer = new
        if self.current_layer == old:
            self.current_layer = new
        return True

    def move_layer(self, name, delta) -> bool:
        if name not in self.layer_order:
            return False
        i = self.layer_order.index(name)
        j = max(0, min(len(self.layer_order) - 1, i + delta))
        if i == j:
            return False
        self.layer_order.insert(j, self.layer_order.pop(i))
        return True

    def z_of(self, layer_name) -> float:
        try:
            return 1.0 + self.layer_order.index(layer_name) * 0.05
        except ValueError:
            return 1.0

    def layer_count(self, name) -> int:
        return sum(1 for e in self.entities.values() if e.layer == name)

    def _add(self, kind, pts, radius=0.0, closed=False) -> int:
        eid = next(self._ids)
        self.entities[eid] = EntityEx(eid, kind, [(float(x), float(y)) for x, y in pts],
                                      float(radius), closed, self.current_layer)
        return eid

    def effective(self, e):
        lay = self.layers.get(e.layer)
        c = getattr(e, "color", "BYLAYER")
        if c in linetypes.BY_VALUES:
            c = lay.color if lay else "#FFFFFF"
        lt = getattr(e, "linetype", "BYLAYER")
        if lt in linetypes.BY_VALUES:
            lt = lay.linetype if lay else "CONTINUOUS"
        lw = getattr(e, "lineweight", -1.0)
        if lw is None or lw < 0:
            lw = lay.lineweight if lay else 0.25
        return c, lt, float(lw)

    def is_visible(self, e) -> bool:
        lay = self.layers.get(e.layer)
        return True if lay is None else (lay.visible and not lay.frozen)

    def is_editable(self, e) -> bool:
        lay = self.layers.get(e.layer)
        return self.is_visible(e) and (lay is None or not lay.locked)

    @staticmethod
    def _xf(pt, ins, s, rot):
        x, y = pt[0] * s, pt[1] * s
        a = math.radians(rot)
        ca, sa = math.cos(a), math.sin(a)
        return ins[0] + x * ca - y * sa, ins[1] + x * sa + y * ca

    def resolve(self, e):
        if e.kind != "insert":
            return [e]
        bd = self.blocks.get(e.block_name)
        if bd is None or not e.points:
            return []
        ins, s, rot = e.points[0], (e.scale or 1.0), e.rotation
        out = []
        for t in bd.entities:
            n = copy.deepcopy(t)
            n.id = e.id
            n.points = [self._xf(p, ins, s, rot) for p in t.points]
            n.radius = t.radius * s
            n.height = t.height * s
            n.rotation = t.rotation + rot
            n.hatch_spacing = max(0.1, t.hatch_spacing * s)
            if t.layer == "0":
                n.layer = e.layer
            if getattr(n, "color", "BYLAYER") == "BYBLOCK":
                n.color = e.color
            if getattr(n, "linetype", "BYLAYER") == "BYBLOCK":
                n.linetype = e.linetype
            out.append(n)
        return out

    def expanded_for_export(self):
        out = []
        for e in self.entities.values():
            out.extend(self.resolve(e))
        return out

    def define_block(self, name, ids, base_point, description=""):
        name = str(name).strip().upper().replace(" ", "_")
        if not name or name in self.blocks:
            return None
        ids = [i for i in ids if i in self.entities and self.is_editable(self.entities[i])]
        templates = []
        for eid in ids:
            for sub in self.resolve(self.entities[eid]):
                t = copy.deepcopy(sub)
                t.points = [(x - base_point[0], y - base_point[1]) for x, y in sub.points]
                t.id = -len(templates) - 1
                templates.append(t)
        if not templates:
            return None
        self.blocks[name] = BlockDef(name, tuple(base_point), templates, description)
        self.erase(ids)
        return name

    def insert(self, block_name, pos, scale=1.0, rotation=0.0):
        if block_name not in self.blocks:
            return None
        eid = self._add("insert", [pos])
        e = self.entities[eid]
        e.block_name, e.scale, e.rotation = block_name, float(scale), float(rotation)
        return eid

    def explode(self, eid):
        e = self.entities.get(eid)
        if e is None or e.kind != "insert" or not self.is_editable(e):
            return []
        new = []
        for sub in self.resolve(e):
            n = copy.deepcopy(sub)
            n.id = next(self._ids)
            self.entities[n.id] = n
            new.append(n.id)
        self.erase([eid])
        return new

    def block_usage(self, name) -> int:
        return sum(1 for e in self.entities.values()
                   if e.kind == "insert" and e.block_name == name)

    def delete_block(self, name, purge_refs=False) -> bool:
        if name not in self.blocks:
            return False
        if self.block_usage(name) and not purge_refs:
            return False
        self.erase([i for i, e in self.entities.items()
                    if e.kind == "insert" and e.block_name == name])
        self.blocks.pop(name, None)
        return True

    def rename_block(self, old, new) -> bool:
        new = str(new).strip().upper().replace(" ", "_")
        if not new or old not in self.blocks or new in self.blocks:
            return False
        bd = self.blocks.pop(old)
        bd.name = new
        self.blocks[new] = bd
        for e in self.entities.values():
            if e.kind == "insert" and e.block_name == old:
                e.block_name = new
        return True

    def grips(self, e):
        k = e.kind
        if k == "line":
            a, b = e.points
            return [Grip("vertex", 0, a), Grip("vertex", 1, b),
                    Grip("move", -1, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))]
        if k in ("polyline", "hatch", "arc", "dimension"):
            return [Grip("vertex", i, p) for i, p in enumerate(e.points)]
        if k == "circle":
            cx, cy = e.points[0]
            r = e.radius
            qs = ((cx + r, cy), (cx, cy + r), (cx - r, cy), (cx, cy - r))
            return [Grip("move", -1, (cx, cy))] + [Grip("radius", i, q) for i, q in enumerate(qs)]
        if k == "text":
            return [Grip("move", -1, e.points[0])]
        if k == "insert":
            ins = e.points[0]
            ref = max(1e-6, 10.0 * (e.scale or 1.0))
            a = math.radians(e.rotation)
            return [Grip("move", -1, ins),
                    Grip("scale", -2, (ins[0] + math.cos(a) * ref, ins[1] + math.sin(a) * ref))]
        return []

    def apply_grip(self, eid, grip, newpos) -> bool:
        e = self.entities.get(eid)
        if e is None or not self.is_editable(e):
            return False
        np = (float(newpos[0]), float(newpos[1]))
        if grip.kind == "move":
            self.translate([eid], np[0] - grip.point[0], np[1] - grip.point[1])
            return True
        if grip.kind == "vertex":
            if 0 <= grip.index < len(e.points):
                e.points[grip.index] = np
                if e.kind == "dimension":
                    self.refresh_dim(e)
                return True
            return False
        if grip.kind == "radius":
            cx, cy = e.points[0]
            r = math.hypot(np[0] - cx, np[1] - cy)
            if r > 1e-9:
                e.radius = r
                return True
            return False
        if grip.kind == "scale":
            ins = e.points[0]
            d = math.hypot(np[0] - ins[0], np[1] - ins[1])
            if d > 1e-9:
                e.scale = d / 10.0
                return True
        return False

    def refresh_dim(self, e):
        if e.dim_kind in ("aligned", "horizontal", "vertical") and len(e.points) >= 3:
            p1, p2 = e.points[0], e.points[1]
            if e.dim_kind == "aligned":
                val = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
            elif e.dim_kind == "horizontal":
                val = abs(p2[0] - p1[0])
            else:
                val = abs(p2[1] - p1[1])
            e.text = f"{val:.2f}"
            e.height = max(1.0, val * 0.05) * self.dim_scale
        elif e.dim_kind in ("radius", "diameter"):
            e.text = f"D{2 * e.radius:.2f}" if e.dim_kind == "diameter" else f"R{e.radius:.2f}"
            e.height = max(1.0, e.radius * 0.12) * self.dim_scale

    def dimension(self, kind, p1, p2, q, value):
        eid = super().dimension(kind, p1, p2, q, value)
        self.entities[eid].height *= self.dim_scale
        return eid

    def dimension_radial(self, center, pick, radius, diameter=False):
        eid = super().dimension_radial(center, pick, radius, diameter)
        self.entities[eid].height *= self.dim_scale
        return eid

    def text(self, pos, string, height=None, rotation=0.0):
        return super().text(pos, string, self.text_height if height is None else height, rotation)

    def bbox(self, e):
        if e.kind == "insert":
            subs = self.resolve(e)
            if not subs:
                x, y = e.points[0]
                return x, y, x, y
            boxes = [super(CADModelEx, self).bbox(s) for s in subs]
            return (min(b[0] for b in boxes), min(b[1] for b in boxes),
                    max(b[2] for b in boxes), max(b[3] for b in boxes))
        return super().bbox(e)

    def segments(self, e):
        if e.kind == "insert":
            for s in self.resolve(e):
                yield from super(CADModelEx, self).segments(s)
            return
        yield from super().segments(e)

    def distance(self, e, p):
        if e.kind == "insert":
            subs = self.resolve(e)
            return min((super(CADModelEx, self).distance(s, p) for s in subs), default=1e18)
        return super().distance(e, p)

    def snap_points(self, e):
        if e.kind == "insert":
            yield "endpoint", e.points[0]
            for s in self.resolve(e):
                yield from super(CADModelEx, self).snap_points(s)
            return
        yield from super().snap_points(e)

    def pick(self, p, tol):
        best, bd = None, tol
        for eid, e in self.entities.items():
            if not self.is_visible(e):
                continue
            d = self.distance(e, p)
            if d <= bd:
                best, bd = eid, d
        return best

    def select(self, rect, crossing=False):
        return [i for i in super().select(rect, crossing) if self.is_visible(self.entities[i])]

    def erase(self, ids):
        super().erase([i for i in list(ids)
                       if i in self.entities and self.is_editable(self.entities[i])])

    def translate(self, ids, dx, dy):
        super().translate([i for i in ids
                           if i in self.entities and self.is_editable(self.entities[i])], dx, dy)

    def trim(self, picked_id, click, cutting_ids) -> bool:
        e = self.entities.get(picked_id)
        if e is None or not self.is_editable(e):
            return False
        return super().trim(picked_id, click, cutting_ids)

    def extend(self, picked_id, click, boundary_ids) -> bool:
        e = self.entities.get(picked_id)
        if e is None or not self.is_editable(e):
            return False
        return super().extend(picked_id, click, boundary_ids)
