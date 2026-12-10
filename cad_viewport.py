"""VitaCAD - nucleo da area de desenho (QGraphicsView estilo AutoCAD 2008)."""
from __future__ import annotations

import math
import time
from dataclasses import dataclass
from enum import Enum, auto

from PySide6.QtCore import QObject, QPointF, QRectF, Qt, Signal
from PySide6.QtGui import (QColor, QFont, QKeyEvent, QMouseEvent, QPainter, QPen,
                           QPolygonF, QTransform, QWheelEvent)
from PySide6.QtWidgets import QFrame, QGraphicsScene, QGraphicsView
from PySide6.QtCore import QPoint
from PySide6.QtGui import QCursor

__all__ = ["IsoPlane", "CADState", "CADViewport", "CADTheme", "OsnapHit", "cad_pen"]
_MISSING = object()


def cad_pen(color, width_px: int = 1, style: Qt.PenStyle = Qt.PenStyle.SolidLine) -> QPen:
    pen = QPen(QColor(color))
    pen.setCosmetic(True)
    pen.setWidth(max(1, int(width_px)))
    pen.setStyle(style)
    return pen


def _ang_distance(a: float, b: float) -> float:
    d = abs(a - b) % 360.0
    return min(d, 360.0 - d)


class IsoPlane(Enum):
    NONE = auto()
    TOP = auto()
    RIGHT = auto()
    LEFT = auto()

    @property
    def angles(self):
        return {IsoPlane.NONE: (0.0, 90.0), IsoPlane.TOP: (30.0, 150.0),
                IsoPlane.RIGHT: (30.0, 90.0), IsoPlane.LEFT: (90.0, 150.0)}[self]

    @property
    def ortho_angles(self):
        a, b = self.angles
        return (a, b, (a + 180.0) % 360.0, (b + 180.0) % 360.0)

    @property
    def label(self) -> str:
        return {IsoPlane.NONE: "ISO", IsoPlane.TOP: "ISOTOP",
                IsoPlane.RIGHT: "ISORIGHT", IsoPlane.LEFT: "ISOLEFT"}[self]

    def next(self):
        order = (IsoPlane.NONE, IsoPlane.TOP, IsoPlane.RIGHT, IsoPlane.LEFT)
        return order[(order.index(self) + 1) % len(order)]


@dataclass
class OsnapHit:
    kind: str
    point: QPointF
    entity: object | None = None


OSNAP_LABELS = {
    "endpoint": "Ponto final", "midpoint": "Ponto medio", "center": "Centro",
    "intersection": "Intersecao", "nearest": "Mais proximo",
    "perpendicular": "Perpendicular", "quadrant": "Quadrante", "node": "No",
}


@dataclass
class CADTheme:
    background: str = "#000000"
    grid_minor: str = "#1E1E1E"
    grid_major: str = "#323232"
    axis_x: str = "#662222"
    axis_y: str = "#226622"
    crosshair: str = "#FFFFFF"
    osnap: str = "#FFA500"
    tracking: str = "#7A7A7A"
    window_line: str = "#3366FF"
    crossing_line: str = "#33CC33"
    tooltip_bg: str = "#1E1E1E"
    tooltip_fg: str = "#E0E0E0"
    tooltip_border: str = "#555555"
    ucs: str = "#9A9A9A"


class CADState(QObject):
    """Estado global observavel. ORTHO e POLAR sao mutuamente exclusivos."""
    changed = Signal(str, object)

    _BOOLS = {"ortho", "osnap", "grid", "snap", "polar", "dynamic_input",
              "ucs_icon", "osnap_tooltip"}
    _FLOAT_MIN = {"grid_spacing": 1e-9, "snap_spacing": 1e-9, "polar_increment": 1e-6,
                  "polar_tolerance": 0.0, "crosshair_size": 1.0,
                  "pickbox_size": 0.0, "aperture_size": 1.0}
    _MUTEX = {"ortho": "polar", "polar": "ortho"}

    def __init__(self, parent=None):
        super().__init__(parent)
        self._ready = False
        self.ortho = False
        self.osnap = True
        self.grid = True
        self.snap = False
        self.polar = False
        self.dynamic_input = True
        self.isoplane = IsoPlane.NONE
        self.grid_spacing = 10.0
        self.snap_spacing = 5.0
        self.polar_increment = 45.0
        self.polar_tolerance = 5.0
        self.crosshair_size = 100.0
        self.pickbox_size = 5.0
        self.aperture_size = 8.0
        self.grid_style = "dots"
        self.grid_major_every = 5
        self.ucs_icon = True
        self.osnap_tooltip = True
        self.osnap_modes = ("endpoint", "midpoint", "center", "intersection")
        self.active_command = None
        self.last_command = None
        self.base_point = None
        self._ready = True

    def __setattr__(self, name, value):
        if name in self._FLOAT_MIN:
            value = max(self._FLOAT_MIN[name], float(value))
            if name == "crosshair_size":
                value = min(value, 100.0)
        elif name in self._BOOLS:
            value = bool(value)
        old = getattr(self, name, _MISSING)
        super().__setattr__(name, value)
        if getattr(self, "_ready", False) and old is not _MISSING and old != value:
            self.changed.emit(name, value)
            other = self._MUTEX.get(name)
            if other and value:
                setattr(self, other, False)

    def toggle(self, name: str) -> bool:
        if name == "isoplane":
            self.cycle_isoplane()
            return True
        new = not bool(getattr(self, name))
        setattr(self, name, new)
        return new

    def cycle_isoplane(self):
        self.isoplane = self.isoplane.next()
        return self.isoplane

    @property
    def is_iso(self) -> bool:
        return self.isoplane is not IsoPlane.NONE

    def begin_command(self, name):
        self.active_command = name
        self.last_command = name
        self.base_point = None

    def end_command(self):
        self.active_command = None
        self.base_point = None

    reset_transient = end_command


class CADViewport(QGraphicsView):
    """Zoom sub-pixel sob o cursor, pan por transformacao, crosshair, OSNAP overlay."""
    coordinates_changed = Signal(float, float)
    point_clicked = Signal(QPointF)
    confirm_or_repeat = Signal()
    cancel_command = Signal()
    key_typed = Signal(str)
    key_forwarded = Signal(object)
    zoom_changed = Signal(float)
    selection_requested = Signal(QRectF, bool)
    osnap_changed = Signal(object)

    MIN_SCALE = 1e-6                    # enquadra o planeta inteiro (~4e7 m) em ~1000 px
    MAX_SCALE = 1e4

    _TOGGLE_KEYS = {Qt.Key.Key_F3: "osnap", Qt.Key.Key_F5: "isoplane", Qt.Key.Key_F7: "grid",
                    Qt.Key.Key_F8: "ortho", Qt.Key.Key_F9: "snap", Qt.Key.Key_F10: "polar",
                    Qt.Key.Key_F12: "dynamic_input"}
    _FORWARD_KEYS = {Qt.Key.Key_Backspace, Qt.Key.Key_Delete, Qt.Key.Key_Left, Qt.Key.Key_Right,
                     Qt.Key.Key_Home, Qt.Key.Key_End, Qt.Key.Key_Up, Qt.Key.Key_Down, Qt.Key.Key_Tab}

    def __init__(self, scene, state, parent=None):
        super().__init__(scene, parent)
        self.state = state
        self.theme = CADTheme()
        self.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing)
        self.setOptimizationFlag(QGraphicsView.OptimizationFlag.DontAdjustForAntialiasing, True)
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.FullViewportUpdate)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setDragMode(QGraphicsView.DragMode.NoDrag)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.NoAnchor)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.setMouseTracking(True)
        self.viewport().setMouseTracking(True)
        self.setCursor(Qt.CursorShape.BlankCursor)
        self.viewport().setCursor(Qt.CursorShape.BlankCursor)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.scale(1.0, -1.0)
        self._is_panning = False
        self._pan_last = QPointF()
        self._last_viewport_pos = QPointF()
        self._current_scene_pos = QPointF(0.0, 0.0)
        self._cursor_inside = False
        self._zoom_step = 1.15
        self._view_stack = []
        self._last_push = 0.0
        self._osnap_provider = None
        self._osnap_hit = None
        self._tracking_angle = None
        self.auto_selection_window = True
        self._sel_pending = False
        self._sel_active = False
        self._sel_anchor = QPointF()
        self._sel_current = QPointF()
        self._sel_press_pos = QPointF()
        self._sel_press_screen = QPointF()
        self._first_show = True
        self._build_cache()

    def apply_theme(self, theme):
        self.theme = theme
        self._build_cache()
        self.viewport().update()

    def _build_cache(self):
        t = self.theme
        self._c_bg = QColor(t.background)
        self._pen_axis_x = cad_pen(t.axis_x)
        self._pen_axis_y = cad_pen(t.axis_y)
        self._pen_grid_minor = cad_pen(t.grid_minor)
        self._pen_grid_major = cad_pen(t.grid_major)
        self._pen_dot_minor = QPen(QColor(t.grid_minor), 1)
        self._pen_dot_major = QPen(QColor(t.grid_major), 2)
        self._pen_crosshair = QPen(QColor(t.crosshair), 1)
        self._pen_osnap = QPen(QColor(t.osnap), 2)
        self._pen_tracking = QPen(QColor(t.tracking), 1, Qt.PenStyle.DashLine)
        self._pen_window = QPen(QColor(t.window_line), 1, Qt.PenStyle.SolidLine)
        self._pen_crossing = QPen(QColor(t.crossing_line), 1, Qt.PenStyle.DashLine)
        self._brush_window = QColor(51, 102, 255, 45)
        self._brush_crossing = QColor(51, 204, 51, 45)
        self._pen_tip_border = QPen(QColor(t.tooltip_border), 1)
        self._brush_tip = QColor(t.tooltip_bg)
        self._c_tip_fg = QColor(t.tooltip_fg)
        self._c_osnap = QColor(t.osnap)
        self._pen_ucs = QPen(QColor(t.ucs), 1)
        self._font_tip = QFont("Consolas", 9)
        self._font_tip.setStyleHint(QFont.StyleHint.Monospace)
        self._font_ucs = QFont("Arial", 7)

    @property
    def zoom_level(self) -> float:
        return abs(self.transform().m11())

    @property
    def units_per_pixel(self) -> float:
        s = self.zoom_level
        return 1.0 / s if s > 0 else 1.0

    @property
    def cursor_scene_pos(self) -> QPointF:
        return QPointF(self._current_scene_pos)

    def set_osnap_provider(self, provider):
        self._osnap_provider = provider

    def constrain(self, raw_pos, base=None, use_osnap: bool = True) -> QPointF:
        pos = QPointF(raw_pos)
        bp = base if base is not None else self.state.base_point
        self._tracking_angle = None
        if self.state.snap and self.state.snap_spacing > 0:
            s = self.state.snap_spacing
            pos.setX(round(pos.x() / s) * s)
            pos.setY(round(pos.y() / s) * s)
        if bp is not None:
            dx, dy = pos.x() - bp.x(), pos.y() - bp.y()
            dist = math.hypot(dx, dy)
            if dist > 1e-12:
                raw_ang = math.degrees(math.atan2(dy, dx)) % 360.0
                target = None
                if self.state.ortho:
                    target = min(self.state.isoplane.ortho_angles,
                                 key=lambda a: _ang_distance(raw_ang, a))
                elif self.state.polar:
                    inc = self.state.polar_increment
                    cands = [(round(raw_ang / inc) * inc) % 360.0]
                    if self.state.is_iso:
                        cands.extend(self.state.isoplane.ortho_angles)
                    best = min(cands, key=lambda a: _ang_distance(raw_ang, a))
                    if _ang_distance(raw_ang, best) <= self.state.polar_tolerance:
                        target = best
                        self._tracking_angle = best
                if target is not None:
                    rad = math.radians(target)
                    pos.setX(bp.x() + dist * math.cos(rad))
                    pos.setY(bp.y() + dist * math.sin(rad))
        hit = None
        if use_osnap and self.state.osnap and self._osnap_provider is not None:
            radius = self.state.aperture_size * self.units_per_pixel
            try:
                hit = self._osnap_provider(QPointF(pos), radius)
            except Exception:
                hit = None
        self._set_osnap_hit(hit)
        return QPointF(hit.point) if hit is not None else pos

    def _apply_constraints(self, raw_pos):
        return self.constrain(raw_pos)

    def _get_allowed_ortho_angles(self):
        return list(self.state.isoplane.ortho_angles)

    def _set_osnap_hit(self, hit):
        prev = self._osnap_hit
        same = (prev is None and hit is None) or (
            prev is not None and hit is not None
            and prev.kind == hit.kind and prev.point == hit.point)
        if not same:
            self._osnap_hit = hit
            self.osnap_changed.emit(hit)

    def _translate_pixels(self, delta):
        m = self.transform()
        if m.m11() == 0.0 or m.m22() == 0.0:
            return
        self.translate(delta.x() / m.m11(), delta.y() / m.m22())

    def _zoom_at(self, factor, viewport_pos=None):
        cur = self.zoom_level
        if cur <= 0.0:
            return
        target = max(self.MIN_SCALE, min(self.MAX_SCALE, cur * factor))
        factor = target / cur
        if abs(factor - 1.0) < 1e-12:
            return
        if viewport_pos is None:
            viewport_pos = QPointF(self.viewport().width() / 2.0, self.viewport().height() / 2.0)
        anchor = self._scene_at(viewport_pos)
        self.scale(factor, factor)
        self._translate_pixels(viewport_pos - self._to_view(anchor))
        self._commit_view()

    def _commit_view(self):
        self._ensure_scene_bounds()
        self._refresh_cursor_pos()
        self.zoom_changed.emit(self.zoom_level)
        self.viewport().update()

    def _ensure_scene_bounds(self):
        sc = self.scene()
        if sc is None:
            return
        visible = self.mapToScene(self.viewport().rect()).boundingRect()
        if visible.isEmpty():
            return
        target = visible.adjusted(-visible.width(), -visible.height(),
                                  visible.width(), visible.height())
        current = sc.sceneRect()
        if current.contains(target) and current.width() <= target.width() * 64.0:
            return
        kept = QTransform(self.transform())
        sc.setSceneRect(target)
        self.setTransform(kept)

    def _scene_at(self, viewport_pos):
        """Viewport (px, float) -> cena. Usa viewportTransform (inclui scroll/centerOn)."""
        inv, ok = self.viewportTransform().inverted()
        return inv.map(QPointF(viewport_pos)) if ok else self.mapToScene(viewport_pos.toPoint())

    def _to_view(self, scene_pt):
        """Cena -> viewport (px, float), consistente com o que o Qt desenha."""
        return self.viewportTransform().map(QPointF(scene_pt))

    def _refresh_cursor_pos(self):
        self._current_scene_pos = self.constrain(self._scene_at(self._last_viewport_pos),
                                                 use_osnap=not self._is_panning)
        self.coordinates_changed.emit(self._current_scene_pos.x(), self._current_scene_pos.y())

    def _push_view(self, debounce: bool = False):
        now = time.monotonic()
        if debounce and (now - self._last_push) < 0.6:
            return
        self._last_push = now
        self._view_stack.append(QTransform(self.transform()))
        if len(self._view_stack) > 20:
            del self._view_stack[0]

    def zoom_previous(self) -> bool:
        if not self._view_stack:
            return False
        self.setTransform(self._view_stack.pop())
        self._commit_view()
        return True

    def zoom_in(self):
        self._push_view()
        self._zoom_at(self._zoom_step)

    def zoom_out(self):
        self._push_view()
        self._zoom_at(1.0 / self._zoom_step)

    def zoom_extents(self, margin: float = 0.06) -> bool:
        sc = self.scene()
        rect = sc.itemsBoundingRect() if sc is not None else QRectF()
        if rect.isNull() and (sc is None or not sc.items()):
            self.reset_view()
            return False
        w = rect.width() or 1.0
        h = rect.height() or 1.0
        pad = max(w, h) * margin
        self.zoom_window(rect.adjusted(-pad, -pad, pad, pad))
        return True

    def zoom_window(self, rect):
        if rect.isEmpty():
            return
        self._push_view()
        sc = self.scene()
        if sc is not None and not sc.sceneRect().contains(rect):    # desenho longe da origem (UTM)
            from core import doc_ops
            sc.setSceneRect(QRectF(*doc_ops.scene_rect_covering(rect.x(), rect.y(), rect.width(), rect.height())))
        self.fitInView(rect, Qt.AspectRatioMode.KeepAspectRatio)
        s = self.zoom_level
        if s > self.MAX_SCALE:
            self.scale(self.MAX_SCALE / s, self.MAX_SCALE / s)
        elif 0 < s < self.MIN_SCALE:
            self.scale(self.MIN_SCALE / s, self.MIN_SCALE / s)
        self.centerOn(rect.center())
        self._commit_view()

    def reset_view(self):
        self._push_view()
        self.setTransform(QTransform.fromScale(1.0, -1.0))
        self.centerOn(0.0, 0.0)
        self._commit_view()

    def pan_to(self, scene_pos):
        self._push_view()
        self.centerOn(scene_pos)
        self._commit_view()

    def restore_transform(self, t):
        self._push_view()
        self.setTransform(QTransform(t))
        self._commit_view()

    def start_selection_window(self, anchor):
        self._sel_anchor = QPointF(anchor)
        self._sel_current = QPointF(anchor)
        self._sel_active = True
        self.viewport().update()

    def update_selection_window(self, pos):
        self._sel_current = QPointF(pos)
        self.viewport().update()

    def end_selection_window(self):
        if not self._sel_active:
            return None
        self._sel_active = False
        a, b = self._sel_anchor, self._sel_current
        rect = QRectF(a, b).normalized()
        crossing = b.x() < a.x()
        self.viewport().update()
        return rect, crossing

    def wheelEvent(self, event):
        dy = event.angleDelta().y()
        if dy == 0 and not event.pixelDelta().isNull():
            dy = event.pixelDelta().y() * 3
        if dy == 0:
            event.ignore()
            return
        self._push_view(debounce=True)
        self._zoom_at(self._zoom_step ** (dy / 120.0), QPointF(event.position()))
        event.accept()

    def mousePressEvent(self, event):
        self.setFocus(Qt.FocusReason.MouseFocusReason)
        self._last_viewport_pos = QPointF(event.position())
        btn = event.button()
        if btn == Qt.MouseButton.MiddleButton:
            self._push_view()
            self._is_panning = True
            self._pan_last = QPointF(event.position())
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            self.viewport().setCursor(Qt.CursorShape.ClosedHandCursor)
            self.viewport().update()
            event.accept()
            return
        if btn == Qt.MouseButton.LeftButton:
            snapped = self.constrain(self._scene_at(event.position()))
            if self.auto_selection_window and self.state.active_command is None:
                self._sel_pending = True
                self._sel_press_pos = snapped
                self._sel_press_screen = QPointF(event.position())
                self._sel_anchor = snapped
            else:
                self.point_clicked.emit(snapped)
            event.accept()
            return
        if btn == Qt.MouseButton.RightButton:
            self.confirm_or_repeat.emit()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        pos = QPointF(event.position())
        if self._is_panning or self._sel_active or self._sel_pending:
            vp = self.viewport()
            ix, iy = int(pos.x()), int(pos.y())
            cx = min(max(ix, 0), max(0, vp.width() - 1))
            cy = min(max(iy, 0), max(0, vp.height() - 1))
            if (cx, cy) != (ix, iy):
                QCursor.setPos(vp.mapToGlobal(QPoint(cx, cy)))
                pos = QPointF(float(cx), float(cy))
        self._last_viewport_pos = pos
        if self._is_panning:
            self._translate_pixels(pos - self._pan_last)
            self._pan_last = pos
            self._commit_view()
            event.accept()
            return
        self._current_scene_pos = self.constrain(self._scene_at(pos))
        self.coordinates_changed.emit(self._current_scene_pos.x(), self._current_scene_pos.y())
        if self._sel_pending and (pos - self._sel_press_screen).manhattanLength() > 4.0:
            self._sel_pending = False
            self.start_selection_window(self._sel_anchor)
        if self._sel_active:
            self.update_selection_window(self._scene_at(pos))
        self.viewport().update()
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        btn = event.button()
        if btn == Qt.MouseButton.MiddleButton and self._is_panning:
            self._is_panning = False
            self.setCursor(Qt.CursorShape.BlankCursor)
            self.viewport().setCursor(Qt.CursorShape.BlankCursor)
            self._commit_view()
            event.accept()
            return
        if btn == Qt.MouseButton.LeftButton:
            if self._sel_active:
                result = self.end_selection_window()
                if result is not None:
                    rect, crossing = result
                    self.selection_requested.emit(rect, crossing)
                self._sel_pending = False
                event.accept()
                return
            if self._sel_pending:
                self._sel_pending = False
                self.point_clicked.emit(self._sel_press_pos)
                event.accept()
                return
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.MiddleButton:
            self.zoom_extents()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    def enterEvent(self, event):
        self._cursor_inside = True
        self.viewport().update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._cursor_inside = False
        self._set_osnap_hit(None)
        self.viewport().update()
        super().leaveEvent(event)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._commit_view()

    def showEvent(self, event):
        super().showEvent(event)
        if self._first_show:
            self._first_show = False
            self._last_viewport_pos = QPointF(self.viewport().width() / 2.0,
                                              self.viewport().height() / 2.0)
            self.centerOn(0.0, 0.0)
        self._commit_view()

    def keyPressEvent(self, event):
        key = event.key()
        mods = event.modifiers()
        blocked = mods & (Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.AltModifier
                          | Qt.KeyboardModifier.MetaModifier)
        if not blocked and key in self._TOGGLE_KEYS:
            self.state.toggle(self._TOGGLE_KEYS[key])
            self._refresh_cursor_pos()
            self.viewport().update()
            event.accept()
            return
        if key == Qt.Key.Key_Escape:
            if self._is_panning:
                self._is_panning = False
                self.setCursor(Qt.CursorShape.BlankCursor)
                self.viewport().setCursor(Qt.CursorShape.BlankCursor)
            self._sel_pending = False
            self.end_selection_window()
            self.cancel_command.emit()
            event.accept()
            return
        if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Space):
            self.confirm_or_repeat.emit()
            event.accept()
            return
        if key == Qt.Key.Key_E and mods & Qt.KeyboardModifier.ControlModifier:
            self.state.cycle_isoplane()
            self.viewport().update()
            event.accept()
            return
        if key in self._FORWARD_KEYS and not blocked:
            self.key_forwarded.emit(event)
            event.accept()
            return
        text = event.text()
        if text and text.isprintable() and not blocked:
            self.key_typed.emit(text)
            event.accept()
            return
        super().keyPressEvent(event)

    def _grid_step(self, scale):
        base = max(float(self.state.grid_spacing), 1e-9)
        min_px = 12.0 if self.state.grid_style == "dots" else 8.0
        ratio = max((24.0 / scale) / base, 1e-12)
        exp = math.floor(math.log10(ratio))
        for e in (exp, exp + 1):
            for m in (1.0, 2.0, 5.0):
                step = base * (10.0 ** e) * m
                if step * scale >= min_px:
                    return step
        return base

    def drawBackground(self, painter, rect):
        painter.save()
        painter.fillRect(rect, self._c_bg)
        hook = getattr(self, "background_hook", None)          # mapa de fundo automatico (MAP ON)
        if hook is not None:
            try:
                hook(painter, rect)
            except Exception:                                  # noqa: BLE001
                self.background_hook = None                    # nunca derruba a pintura
        scale = self.zoom_level
        if scale <= 0.0:
            painter.restore()
            return
        if self.state.grid:
            step = self._grid_step(scale)
            i0, i1 = math.floor(rect.left() / step), math.ceil(rect.right() / step)
            j0, j1 = math.floor(rect.top() / step), math.ceil(rect.bottom() / step)
            nx, ny = i1 - i0 + 1, j1 - j0 + 1
            every = max(int(self.state.grid_major_every), 0)
            if self.state.grid_style == "dots":
                if nx * ny <= 40000:
                    minor, major = QPolygonF(), QPolygonF()
                    for i in range(i0, i1 + 1):
                        x = i * step
                        for j in range(j0, j1 + 1):
                            pt = QPointF(x, j * step)
                            if every and i % every == 0 and j % every == 0:
                                major.append(pt)
                            else:
                                minor.append(pt)
                    painter.setPen(self._pen_dot_minor)
                    painter.drawPoints(minor)
                    painter.setPen(self._pen_dot_major)
                    painter.drawPoints(major)
            elif nx + ny <= 2000:
                for i in range(i0, i1 + 1):
                    painter.setPen(self._pen_grid_major if every and i % every == 0
                                   else self._pen_grid_minor)
                    x = i * step
                    painter.drawLine(QPointF(x, rect.top()), QPointF(x, rect.bottom()))
                for j in range(j0, j1 + 1):
                    painter.setPen(self._pen_grid_major if every and j % every == 0
                                   else self._pen_grid_minor)
                    y = j * step
                    painter.drawLine(QPointF(rect.left(), y), QPointF(rect.right(), y))
        painter.setPen(self._pen_axis_x)
        painter.drawLine(QPointF(rect.left(), 0.0), QPointF(rect.right(), 0.0))
        painter.setPen(self._pen_axis_y)
        painter.drawLine(QPointF(0.0, rect.top()), QPointF(0.0, rect.bottom()))
        painter.restore()

    def drawForeground(self, painter, rect):
        painter.save()
        painter.resetTransform()
        self._draw_selection_window(painter)
        self._draw_tracking(painter)
        hook = getattr(self, "foreground_hook", None)          # fantasma dos comandos (ui/preview_ui.py)
        if hook is not None:
            try:
                hook(painter)
            except Exception:                                  # noqa: BLE001
                self.foreground_hook = None                    # nunca derruba a pintura
        self._draw_crosshair(painter)
        self._draw_osnap_marker(painter)
        self._draw_dynamic_input(painter)
        self._draw_ucs_icon(painter)
        painter.restore()

    def _draw_crosshair(self, painter):
        if self._is_panning or not self._cursor_inside:
            return
        if self.state.snap and self.state.snap_spacing > 0:
            sp = self.state.snap_spacing
            sc = self._scene_at(self._last_viewport_pos)
            p = self._to_view(QPointF(round(sc.x() / sp) * sp, round(sc.y() / sp) * sp))
        else:
            p = self._last_viewport_pos
        cx, cy = float(p.x()), float(p.y())
        w, h = self.viewport().width(), self.viewport().height()
        reach = math.hypot(w, h) * (self.state.crosshair_size / 100.0)
        painter.setPen(self._pen_crosshair)
        if getattr(self.state, "pick_only", False):
            b = max(float(self.state.pickbox_size), 4.0)
            painter.drawRect(QRectF(cx - b, cy - b, 2 * b, 2 * b))
            return
        for deg in self.state.isoplane.angles:
            rad = math.radians(deg)
            dx, dy = math.cos(rad) * reach, -math.sin(rad) * reach
            painter.drawLine(QPointF(cx - dx, cy - dy), QPointF(cx + dx, cy + dy))
        if self.state.active_command is None and self.state.pickbox_size > 0:
            b = self.state.pickbox_size
            painter.drawRect(QRectF(cx - b, cy - b, 2 * b, 2 * b))

    def _draw_osnap_marker(self, painter):
        hit = self._osnap_hit
        if hit is None or self._is_panning:
            return
        p = self._to_view(hit.point)
        x, y = float(p.x()), float(p.y())
        s = max(6.0, self.state.aperture_size)
        painter.setPen(self._pen_osnap)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        k = hit.kind
        if k == "midpoint":
            painter.drawPolygon(QPolygonF([QPointF(x - s, y + s), QPointF(x + s, y + s),
                                           QPointF(x, y - s)]))
        elif k == "center":
            painter.drawEllipse(QPointF(x, y), s, s)
        elif k == "quadrant":
            painter.drawPolygon(QPolygonF([QPointF(x, y - s), QPointF(x + s, y),
                                           QPointF(x, y + s), QPointF(x - s, y)]))
        elif k == "intersection":
            painter.drawLine(QPointF(x - s, y - s), QPointF(x + s, y + s))
            painter.drawLine(QPointF(x - s, y + s), QPointF(x + s, y - s))
        elif k == "perpendicular":
            painter.drawLine(QPointF(x - s, y + s), QPointF(x - s, y - s))
            painter.drawLine(QPointF(x - s, y + s), QPointF(x + s, y + s))
            painter.drawRect(QRectF(x - s, y, s * 0.5, s * 0.5))
        else:
            painter.drawRect(QRectF(x - s, y - s, 2 * s, 2 * s))
        if self.state.osnap_tooltip:
            self._draw_tooltip(painter, x + s + 8, y + s + 8,
                               OSNAP_LABELS.get(k, k), self._c_osnap)

    def _draw_tracking(self, painter):
        if self._tracking_angle is None or self.state.base_point is None or self._is_panning:
            return
        base = self._to_view(self.state.base_point)
        reach = math.hypot(self.viewport().width(), self.viewport().height())
        rad = math.radians(self._tracking_angle)
        dx, dy = math.cos(rad) * reach, -math.sin(rad) * reach
        painter.setPen(self._pen_tracking)
        painter.drawLine(QPointF(base), QPointF(base.x() + dx, base.y() + dy))

    def _draw_dynamic_input(self, painter):
        st = self.state
        if not st.dynamic_input or st.active_command is None or not self._cursor_inside:
            return
        p = self._current_scene_pos
        if st.base_point is not None:
            dx, dy = p.x() - st.base_point.x(), p.y() - st.base_point.y()
            ang = math.degrees(math.atan2(dy, dx)) % 360.0
            text = f"{math.hypot(dx, dy):.4f} < {ang:.2f}"
        else:
            text = f"{p.x():.4f}, {p.y():.4f}"
        c = self._to_view(p)
        self._draw_tooltip(painter, float(c.x()) + 18, float(c.y()) + 18, text)

    def _draw_tooltip(self, painter, x, y, text, fg=None):
        painter.setFont(self._font_tip)
        fm = painter.fontMetrics()
        w = fm.horizontalAdvance(text) + 10
        h = fm.height() + 6
        x = min(max(2.0, x), max(2.0, self.viewport().width() - w - 2))
        y = min(max(2.0, y), max(2.0, self.viewport().height() - h - 2))
        box = QRectF(x, y, w, h)
        painter.setPen(self._pen_tip_border)
        painter.setBrush(self._brush_tip)
        painter.drawRect(box)
        painter.setPen(fg or self._c_tip_fg)
        painter.drawText(box, Qt.AlignmentFlag.AlignCenter, text)
        painter.setBrush(Qt.BrushStyle.NoBrush)

    def _draw_selection_window(self, painter):
        if not self._sel_active:
            return
        a = self._to_view(self._sel_anchor)
        b = self._to_view(self._sel_current)
        rect = QRectF(a, b).normalized()
        if self._sel_current.x() < self._sel_anchor.x():
            painter.setPen(self._pen_crossing)
            painter.setBrush(self._brush_crossing)
        else:
            painter.setPen(self._pen_window)
            painter.setBrush(self._brush_window)
        painter.drawRect(rect)
        painter.setBrush(Qt.BrushStyle.NoBrush)

    def _draw_ucs_icon(self, painter):
        if not self.state.ucs_icon:
            return
        ox, oy, length = 32.0, float(self.viewport().height() - 32), 26.0
        painter.setPen(self._pen_ucs)
        painter.setFont(self._font_ucs)
        painter.drawRect(QRectF(ox - 2, oy - 2, 4, 4))
        for deg, label in zip(self.state.isoplane.angles, ("X", "Y")):
            rad = math.radians(deg)
            ex, ey = ox + math.cos(rad) * length, oy - math.sin(rad) * length
            painter.drawLine(QPointF(ox, oy), QPointF(ex, ey))
            painter.drawText(QPointF(ex + 2, ey - 2), label)


if __name__ == "__main__":
    from PySide6.QtWidgets import QApplication, QLabel, QMainWindow
    app = QApplication([])
    scene = QGraphicsScene(-1e6, -1e6, 2e6, 2e6)
    scene.setItemIndexMethod(QGraphicsScene.ItemIndexMethod.NoIndex)
    scene.addLine(-120, -70, 120, 70, cad_pen("#FFFFFF"))
    scene.addRect(QRectF(-80, -40, 160, 80), cad_pen("#00D3E0"))
    scene.addEllipse(QRectF(-25, -25, 50, 50), cad_pen("#FFB020"))
    st = CADState()
    st.snap = True
    vw = CADViewport(scene, st)
    win = QMainWindow()
    win.setWindowTitle("VitaCAD - smoke test do viewport")
    win.setCentralWidget(vw)
    win.resize(1100, 720)
    lbl = QLabel("X: 0.0000, Y: 0.0000, Z: 0.0000")
    win.statusBar().addWidget(lbl)
    vw.coordinates_changed.connect(lambda x, y: lbl.setText(f"X: {x:.4f}, Y: {y:.4f}, Z: 0.0000"))
    win.show()
    vw.setFocus()
    raise SystemExit(app.exec())
