"""VitaCAD - ponte Model <-> QGraphicsScene (camadas, estilos, blocos)."""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QPainterPath, QTransform
from PySide6.QtWidgets import QGraphicsScene

from cad_viewport import cad_pen
from model import dimension as dim_mod
from model import geom
from model import hatch as hatch_mod
from model import linetypes


class SceneAdapter:
    def __init__(self, scene: QGraphicsScene, model):
        self.scene = scene
        self.model = model
        self.items: dict[int, list] = {}
        self.selected: set[int] = set()
        self.selection_color = "#00D3E0"
        self.on_selection_changed = None
        self._font = QFont("Arial")

    @property
    def font(self):
        return self._font

    def _pen(self, e, locked=False):
        color, lt, lw = self.model.effective(e)
        if e.id in self.selected:
            color, lt = self.selection_color, "DASHED"
        elif locked:
            c = QColor(color)
            color = QColor(int(c.red() * 0.42 + 60), int(c.green() * 0.42 + 62),
                           int(c.blue() * 0.42 + 70)).name()
        px = linetypes.weight_px(lw) if self.model.lineweight_display else 1
        pen = cad_pen(color, px)
        pat = linetypes.pattern(lt, self.model.ltscale)
        if pat:
            pen.setDashPattern(pat)
            pen.setCapStyle(Qt.PenCapStyle.FlatCap)
        return pen, color

    def _path(self, pts, close=False):
        path = QPainterPath(QPointF(*pts[0]))
        for x, y in pts[1:]:
            path.lineTo(QPointF(x, y))
        if close:
            path.closeSubpath()
        return path

    def _text_item(self, pos, text, height, rotation, color, center=False):
        item = self.scene.addSimpleText(str(text), self._font)
        br = item.boundingRect()
        s = height / (br.height() or 1.0)
        ox = -br.width() / 2.0 if center else 0.0
        a = math.radians(rotation)
        ca, sa = math.cos(a), math.sin(a)
        item.setTransform(QTransform(ca * s, sa * s, sa * s, -ca * s,
                                     pos[0] + ca * s * ox, pos[1] + sa * s * ox))
        item.setBrush(QBrush(QColor(color)))
        return item

    def _build_one(self, e, pen, color):
        out = []
        if e.kind == "circle":
            (cx, cy), r = e.points[0], e.radius
            out.append(self.scene.addEllipse(QRectF(cx - r, cy - r, 2 * r, 2 * r), pen))
        elif e.kind == "line":
            (x1, y1), (x2, y2) = e.points
            out.append(self.scene.addLine(x1, y1, x2, y2, pen))
        elif e.kind in ("polyline", "arc"):
            pts = geom.arc_samples(*e.points, 64) if e.kind == "arc" else list(e.points)
            if len(pts) >= 2:
                out.append(self.scene.addPath(
                    self._path(pts, e.closed and e.kind == "polyline"), pen))
        elif e.kind == "hatch":
            if len(e.points) >= 3:
                boundary = self._path(e.points, True)
                if e.pattern == "SOLID":
                    fill = QColor(color)
                    fill.setAlpha(80)
                    out.append(self.scene.addPath(boundary, pen, QBrush(fill)))
                else:
                    out.append(self.scene.addPath(boundary, pen))
                    hp = QPainterPath()
                    for a, b in hatch_mod.hatch_lines(e.points, e.hatch_angle, e.hatch_spacing):
                        hp.moveTo(QPointF(*a))
                        hp.lineTo(QPointF(*b))
                    if not hp.isEmpty():
                        out.append(self.scene.addPath(hp, cad_pen(color, 1)))
        elif e.kind == "text":
            out.append(self._text_item(e.points[0], e.text, e.height, e.rotation, color))
        elif e.kind == "dimension":
            for pr in dim_mod.primitives(e):
                if pr.kind == "line":
                    (ax, ay), (bx, by) = pr.points
                    out.append(self.scene.addLine(ax, ay, bx, by, pen))
                elif pr.kind == "poly":
                    out.append(self.scene.addPath(self._path(pr.points, True), pen,
                                                  QBrush(QColor(color))))
                elif pr.kind == "text":
                    out.append(self._text_item(pr.points[0], pr.text, pr.height, pr.rotation,
                                               color, center=pr.align == "center"))
        return out

    def _build(self, e):
        if not self.model.is_visible(e):
            return []
        lay = self.model.layers.get(e.layer)
        locked = bool(lay and lay.locked)
        pen, color = self._pen(e, locked)
        if e.kind == "insert":
            items = []
            for sub in self.model.resolve(e):
                spen, scolor = (pen, color) if e.id in self.selected else self._pen(sub, locked)
                items.extend(self._build_one(sub, spen, scolor))
        else:
            items = self._build_one(e, pen, color)
        z = self.model.z_of(e.layer)
        for it in items:
            it.setData(0, e.id)
            it.setZValue(z)
        return items

    def add(self, eid):
        if eid in self.model.entities:
            self.remove([eid])
            self.items[eid] = self._build(self.model.entities[eid])

    def remove(self, ids):
        for i in list(ids):
            for it in self.items.pop(i, []):
                self.scene.removeItem(it)

    def refresh(self, ids=None):
        for i in (list(ids) if ids is not None else list(self.items)):
            self.add(i)

    def rebuild(self):
        for lst in list(self.items.values()):
            for it in lst:
                self.scene.removeItem(it)
        self.items.clear()
        for eid in list(self.model.entities):
            self.add(eid)

    def set_selection(self, ids):
        old = self.selected
        self.selected = set(ids)
        for i in old | self.selected:
            self.refresh([i])
        if self.on_selection_changed is not None:
            self.on_selection_changed(self.selected)

    def sync(self):
        self.selected.clear()
        self.rebuild()
        if self.on_selection_changed is not None:
            self.on_selection_changed(set())

    def draw_order(self, ids, front=True):
        zs = [it.zValue() for lst in self.items.values() for it in lst] or [1.0]
        target = (max(zs) + 0.5) if front else (min(zs) - 0.5)
        for i in ids:
            for it in self.items.get(i, []):
                it.setZValue(target)
