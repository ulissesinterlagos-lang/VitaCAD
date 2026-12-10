"""VitaCAD - grips interativos sem alterar cad_viewport.py (event filter)."""
from __future__ import annotations

from PySide6.QtCore import QEvent, QObject, QPointF, Qt
from PySide6.QtGui import QBrush, QColor, QPen
from PySide6.QtWidgets import QGraphicsRectItem

COLD = "#2D7FF9"
HOT = "#FF3B30"
HOVER = "#FFB020"


class GripManager(QObject):
    def __init__(self, model, adapter, scene, viewport, state, push_undo, log):
        super().__init__()
        self.model, self.adapter, self.scene = model, adapter, scene
        self.viewport, self.state = viewport, state
        self.push_undo, self.log = push_undo, log
        self.items = []
        self.selection = set()
        self.cold = COLD
        self._drag = None
        self._snapshot = None
        self._hover = None
        viewport.viewport().installEventFilter(self)

    def clear(self):
        for item, _eid, _g in self.items:
            self.scene.removeItem(item)
        self.items.clear()
        self._drag = None
        self._hover = None

    def sync(self, ids):
        self.clear()
        self.selection = set(ids)
        if self.state.active_command is not None:
            return
        for eid in sorted(self.selection):
            e = self.model.entities.get(eid)
            if e is None or not self.model.is_editable(e):
                continue
            for g in self.model.grips(e):
                item = QGraphicsRectItem(-4.0, -4.0, 8.0, 8.0)
                item.setFlag(QGraphicsRectItem.GraphicsItemFlag.ItemIgnoresTransformations, True)
                item.setPos(QPointF(*g.point))
                item.setBrush(QBrush(QColor(self.cold)))
                item.setPen(QPen(QColor("#05070C"), 1))
                item.setZValue(90.0)
                self.scene.addItem(item)
                self.items.append((item, eid, g))

    def _refresh_positions(self, eid):
        e = self.model.entities.get(eid)
        if e is None:
            return
        grips = self.model.grips(e)
        mine = [(it, g) for it, i, g in self.items if i == eid]
        for k, (it, g) in enumerate(mine):
            if k < len(grips):
                g.point = grips[k].point
                it.setPos(QPointF(*grips[k].point))

    def _scene_at(self, pos):
        return self.viewport._scene_at(pos)

    def _hit(self, pos):
        best, bd = None, 8.0
        for item, eid, g in self.items:
            sp = self.viewport._to_view(QPointF(*g.point))
            d = (QPointF(sp) - pos).manhattanLength()
            if d <= bd:
                best, bd = (item, eid, g), d
        return best

    def _paint(self, item, color):
        item.setBrush(QBrush(QColor(color)))

    def eventFilter(self, obj, event):
        t = event.type()
        if t == QEvent.Type.MouseButtonPress and event.button() == Qt.MouseButton.LeftButton:
            hit = self._hit(QPointF(event.position()))
            if hit is not None:
                self._snapshot = self.model.snapshot()
                self.push_undo()
                self._drag = hit
                self._paint(hit[0], HOT)
                self.viewport.viewport().setCursor(Qt.CursorShape.SizeAllCursor)
                self.viewport.viewport().update()
                return True
        elif t == QEvent.Type.MouseMove:
            pos = QPointF(event.position())
            if self._drag is not None:
                item, eid, g = self._drag
                new = self.viewport.constrain(self._scene_at(pos))
                if self.model.apply_grip(eid, g, (new.x(), new.y())):
                    g.point = (new.x(), new.y())
                    self.adapter.refresh([eid])
                    self._refresh_positions(eid)
                    self._paint(item, HOT)
                    self.viewport.coordinates_changed.emit(new.x(), new.y())
                self.viewport.viewport().update()
                return True
            hit = self._hit(pos)
            if hit is not self._hover:
                if self._hover is not None:
                    self._paint(self._hover[0], self.cold)
                self._hover = hit
                if hit is not None:
                    self._paint(hit[0], HOVER)
                    self.viewport.viewport().setCursor(Qt.CursorShape.SizeAllCursor)
                else:
                    self.viewport.viewport().setCursor(Qt.CursorShape.BlankCursor)
                self.viewport.viewport().update()
        elif t == QEvent.Type.MouseButtonRelease and event.button() == Qt.MouseButton.LeftButton:
            if self._drag is not None:
                _item, eid, _g = self._drag
                self._drag = None
                self._snapshot = None
                self.viewport.viewport().setCursor(Qt.CursorShape.BlankCursor)
                self.adapter.refresh([eid])
                self.sync(self.selection)
                self.log("Grip aplicado.")
                return True
        elif t == QEvent.Type.KeyPress and event.key() == Qt.Key.Key_Escape:
            if self._drag is not None and self._snapshot is not None:
                self.model.restore(self._snapshot)
                self.adapter.sync()
                self.sync(self.selection)
                self._snapshot = None
                self.viewport.viewport().setCursor(Qt.CursorShape.BlankCursor)
                self.log("*Cancel* grip")
                return True
        return False
