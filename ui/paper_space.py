"""VitaCAD - Paper Space: abas Modelo | Layouts, folha em mm, viewports vivos do modelo (v3.1).

Instalado por instancia: paper_space.install(win) (chamado por file_ops.install, dentro de try).
- O CADViewport e reparentado para um QStackedWidget (nada muda na classe/heranca).
- Cada layout e uma cena em mm (origem no canto superior esquerdo da folha; o modelo de dados
  usa y para cima, convertido em H - y).
- Viewport = item que renderiza a propria cena do modelo (1:N, espessuras em mm, branco->preto).

v3.1: duplo clique tratado na PaperView (confiavel), zoom do MSPACE adiado ate o layout ser
aplicado, erros nas acoes aparecem na linha de comando.
"""
from __future__ import annotations

import sys
import traceback

from PySide6.QtCore import QObject, QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QAction, QBrush, QColor, QFont, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (QGraphicsItem, QGraphicsScene, QGraphicsView, QInputDialog, QLineEdit, QMenu,
                               QMessageBox, QStackedWidget, QTabBar, QToolBar, QVBoxLayout, QWidget, QComboBox, QLabel)

from core import layout_ops as L
from ui.print_render import prepare_items, restore_items

SCREEN_STYLE = ("color", "layer", 0.25)
HANDLE = 5.0


def _guard(fn):
    def wrapper(self, *a, **k):
        try:
            return fn(self, *a, **k)
        except Exception as exc:               # noqa: BLE001
            tb = traceback.format_exc()
            sys.stderr.write(tb)
            try:
                self.win.cli.log("ERRO Paper Space (%s): %s: %s" % (fn.__name__, type(exc).__name__, exc))
                for ln in tb.strip().splitlines()[-3:]:
                    self.win.cli.log("  " + ln.strip())
            except Exception:
                pass
    wrapper.__name__ = fn.__name__
    return wrapper


def _pen(color, width_mm, cosmetic=False, dash=False):
    p = QPen(QColor(color))
    p.setWidthF(width_mm)
    p.setCosmetic(cosmetic)
    if dash:
        p.setStyle(Qt.PenStyle.DashLine)
    return p


def _text_item(scene, text, x, y_bottom, height_mm, color="#000000"):
    """Texto com altura aproximada height_mm (independe do DPI); (x, y_bottom) = canto inferior esquerdo."""
    it = scene.addSimpleText(str(text), QFont("Arial"))
    br = it.boundingRect()
    s = (1.25 * height_mm) / max(1e-6, br.height())
    it.setScale(s)
    it.setBrush(QBrush(QColor(color)))
    it.setPos(x, y_bottom - br.height() * s)
    return it


class ViewportItem(QGraphicsItem):
    def __init__(self, ps, lay, vp, H, interactive, style):
        super().__init__()
        self.ps, self.lay, self.vp, self.H = ps, lay, vp, H
        self.interactive, self.style = interactive, style
        self._ready = False
        self._pushed = False
        self._resizing = False
        self.setPos(vp.x, H - (vp.y + vp.h))
        if interactive:
            self.setFlags(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |
                          QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
                          QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
            self.setCacheMode(QGraphicsItem.CacheMode.DeviceCoordinateCache)
            self.setAcceptedMouseButtons(Qt.MouseButton.LeftButton)
        self.setZValue(1.0)
        self._ready = True

    def boundingRect(self):
        return QRectF(-1.0, -1.0, self.vp.w + 2.0 + HANDLE, self.vp.h + 2.0 + HANDLE)

    def paint(self, painter, option, widget=None):
        vp, umm = self.vp, L.unit_mm(self.lay)
        r = QRectF(0, 0, vp.w, vp.h)
        mx, my, mw, mh = L.model_rect(vp, umm)
        win = self.ps.win
        k = vp.w / max(1e-12, mw)
        painter.save()
        painter.setClipRect(r)
        painter.translate(0, vp.h)
        painter.scale(k, -k)
        painter.translate(-mx, -my)
        style, lw_mode, uni = self.style
        saved = prepare_items(win, style, lw_mode, uni, k)
        try:
            src = QRectF(mx, my, mw, mh)
            win.scene.render(painter, src, src, Qt.AspectRatioMode.IgnoreAspectRatio)
        finally:
            restore_items(saved)
            painter.restore()
        painter.setBrush(Qt.BrushStyle.NoBrush)
        if self.interactive and self.isSelected():
            painter.setPen(_pen("#00AEEF", 0.6))
            painter.drawRect(r)
            painter.setBrush(QBrush(QColor("#00AEEF")))
            painter.drawRect(QRectF(vp.w - HANDLE, vp.h - HANDLE, HANDLE, HANDLE))
        else:
            painter.setPen(_pen("#000000", 0.18))
            painter.drawRect(r)

    def _push_once(self):
        if not self._pushed:
            self._pushed = True
            self.ps.push_undo()

    def itemChange(self, change, value):
        if self._ready and self.interactive:
            if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange:
                self._push_once()
            elif change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged:
                self.vp.x = self.pos().x()
                self.vp.y = self.H - (self.pos().y() + self.vp.h)
        return super().itemChange(change, value)

    def mousePressEvent(self, event):
        p = event.pos()
        if self.interactive and self.isSelected() and p.x() >= self.vp.w - HANDLE and p.y() >= self.vp.h - HANDLE:
            self._resizing = True
            self._pushed = False
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._resizing:
            self._push_once()
            self.prepareGeometryChange()
            top = self.H - (self.vp.y + self.vp.h)
            self.vp.w = max(15.0, event.pos().x())
            self.vp.h = max(15.0, event.pos().y())
            self.vp.y = self.H - (top + self.vp.h)
            self.update()
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        was = self._resizing
        self._resizing = False
        self._pushed = False
        super().mouseReleaseEvent(event)
        if was:
            name = self.vp.name
            QTimer.singleShot(0, lambda: self.ps.rebuild(keep_selection=name))


def populate_scene(scene, ps, lay, interactive, style=SCREEN_STYLE):
    """Desenha folha, moldura/carimbo e viewports. Retorna a lista de ViewportItem."""
    W, H = lay.paper_size()
    scene.setSceneRect(QRectF(-30, -30, W + 60, H + 60))
    if interactive:
        scene.addRect(QRectF(3, 3, W, H), QPen(Qt.PenStyle.NoPen), QBrush(QColor(0, 0, 0, 90)))
    sheet = scene.addRect(QRectF(0, 0, W, H), _pen("#888888", 0.0, True) if interactive else QPen(Qt.PenStyle.NoPen),
                          QBrush(QColor("#FFFFFF")))
    sheet.setZValue(0.0)
    fr = L.frame_prims_no_vp(lay)
    for pr in fr["prims"]:
        if pr[0] == "poly":
            pts, closed = pr[2], pr[3]
            full = closed and len(pts) == 4 and all(abs(p[0]) < 1e-6 or abs(p[0] - W) < 1e-6 for p in pts) \
                and all(abs(p[1]) < 1e-6 or abs(p[1] - H) < 1e-6 for p in pts)
            if full and not interactive:
                continue
            path = QPainterPath(QPointF(pts[0][0], H - pts[0][1]))
            for p in pts[1:]:
                path.lineTo(p[0], H - p[1])
            if closed:
                path.closeSubpath()
            it = scene.addPath(path, _pen("#000000", 0.35 if full or pr[1] == "PAPEL_MOLDURA" else 0.25))
            it.setZValue(2.0)
        else:
            it = _text_item(scene, pr[3], pr[2][0][0], H - pr[2][0][1], pr[4])
            it.setZValue(2.0)
    items = []
    for vp in lay.viewports:
        vi = ViewportItem(ps, lay, vp, H, interactive, style)
        scene.addItem(vi)
        items.append(vi)
        if interactive:
            lab = _text_item(scene, "%s  %s" % (vp.name, L.format_scale(vp.scale)), 0.0, -1.0, 2.6, "#5A6270")
            lab.setParentItem(vi)
            vi._label = lab
    return items


class PaperView(QGraphicsView):
    def __init__(self, scene, ps):
        super().__init__(scene)
        self.ps = ps
        self.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing)
        self.setBackgroundBrush(QBrush(QColor("#2B2F36")))
        self.setDragMode(QGraphicsView.DragMode.NoDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.SmartViewportUpdate)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._pan = False
        self._last = QPointF()

    def fit_sheet(self):
        lay = self.ps.layout()
        if lay is None:
            return
        W, H = lay.paper_size()
        self.resetTransform()
        self.fitInView(QRectF(-8, -8, W + 16, H + 16), Qt.AspectRatioMode.KeepAspectRatio)

    def wheelEvent(self, event):
        dy = event.angleDelta().y()
        if dy == 0:
            event.ignore()
            return
        f = 1.15 ** (dy / 120.0)
        cur = self.transform().m11()
        if 0.02 < cur * f < 200.0:
            self.scale(f, f)
        event.accept()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.MiddleButton:
            self._pan = True
            self._last = QPointF(event.position())
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            it = self.itemAt(event.position().toPoint())
            while it is not None and not isinstance(it, ViewportItem):
                it = it.parentItem()
            if it is not None and it.interactive:
                event.accept()
                self.ps.enter_viewport(it.vp)
                return
        super().mouseDoubleClickEvent(event)

    def mouseMoveEvent(self, event):
        if self._pan:
            d = QPointF(event.position()) - self._last
            self._last = QPointF(event.position())
            self.horizontalScrollBar().setValue(int(self.horizontalScrollBar().value() - d.x()))
            self.verticalScrollBar().setValue(int(self.verticalScrollBar().value() - d.y()))
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._pan and event.button() == Qt.MouseButton.MiddleButton:
            self._pan = False
            self.unsetCursor()
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Delete:
            self.ps.delete_selected()
            event.accept()
            return
        super().keyPressEvent(event)


class PaperSpace(QObject):
    def __init__(self, win):
        super().__init__(win)
        self.win = win
        self.model = win.model
        self.current = None            # None = aba Modelo
        self.active_vp = None          # (layout, viewport) da ultima entrada MSPACE
        self._built = None
        self._names = ()
        self._busy = False
        self.scene = QGraphicsScene(self)
        self.view = PaperView(self.scene, self)
        self.items = []
        self._build_ui()

    # ------------------------------------------------------------ UI
    def _build_ui(self):
        win = self.win
        vpw = win.takeCentralWidget()
        try:
            self._build_ui_inner(win, vpw)
        except Exception:
            if win.centralWidget() is None:
                win.setCentralWidget(vpw)       # nunca deixa a janela sem o desenho
            raise

    def _build_ui_inner(self, win, vpw):
        self.stack = QStackedWidget()
        self.stack.addWidget(vpw)
        self.page = QWidget()
        pl = QVBoxLayout(self.page)
        pl.setContentsMargins(0, 0, 0, 0)
        pl.setSpacing(0)
        self.toolbar = QToolBar("Layout")
        self.toolbar.setMovable(False)
        for text, fn, tip in (
                ("Gerenciar...", self.manage, "Papel, carimbo, unidade e viewports"),
                ("+ Viewport", self.add_viewport, "Adiciona um viewport ao layout"),
                ("- Viewport", self.delete_selected, "Remove o viewport selecionado (Del)"),
                ("Enquadrar desenho", self.fit_selected, "Enquadra o desenho todo no viewport selecionado"),
                ("Entrar no viewport", self.enter_selected, "Vai ao modelo na vista do viewport (duplo clique)"),
                ("Zoom folha", self.view.fit_sheet, "Mostra a folha inteira"),
                ("Imprimir layout...", self.print_layout, "Abre o dialogo de impressao neste layout")):
            a = QAction(text, self.toolbar)
            a.setToolTip(tip)
            a.triggered.connect(lambda _=False, f=fn: f())
            self.toolbar.addAction(a)
        self.toolbar.addSeparator()
        self.toolbar.addWidget(QLabel(" Escala do viewport: "))
        self.cb_scale = QComboBox()
        self.cb_scale.setEditable(True)
        self.cb_scale.setMinimumWidth(110)
        self.cb_scale.addItems([L.format_scale(n) for n in L.SCALE_LIST])
        self.cb_scale.setToolTip("Escala do viewport selecionado: escolha na lista ou digite (1:37.5, 2:1)")
        self.cb_scale.textActivated.connect(lambda t: self.apply_scale_text(t))
        self.toolbar.addWidget(self.cb_scale)
        self.scene.selectionChanged.connect(lambda: self._sync_scale_combo())
        pl.addWidget(self.toolbar)
        pl.addWidget(self.view, 1)
        self.stack.addWidget(self.page)
        self.tabbar = QTabBar()
        self.tabbar.setShape(QTabBar.Shape.RoundedSouth)
        self.tabbar.setExpanding(False)
        self.tabbar.setDrawBase(False)
        self.tabbar.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.tabbar.customContextMenuRequested.connect(self._tab_menu)
        self.tabbar.tabBarDoubleClicked.connect(self._rename_tab)
        self.tabbar.currentChanged.connect(self._tab_changed)
        box = QWidget()
        bl = QVBoxLayout(box)
        bl.setContentsMargins(0, 0, 0, 0)
        bl.setSpacing(0)
        bl.addWidget(self.stack, 1)
        bl.addWidget(self.tabbar)
        win.setCentralWidget(box)
        self.refresh_tabs()

    # ------------------------------------------------------------ dados
    def layout(self):
        return self.model.layouts.get(self.current) if self.current else None

    def push_undo(self):
        try:
            self.win.commands.push_undo()
        except Exception:
            pass

    def ensure_default(self):
        """Layout1 recem-criado (sem viewport e sem unidade): cria um viewport enquadrando o desenho."""
        for lay in self.model.layouts.values():
            if not lay.viewports and not hasattr(lay, "unit_mm"):
                L.set_unit(lay, L.guess_unit_mm(self.model))
                vp = L.default_viewport(lay)
                try:
                    b = self.model.bounds()
                except Exception:
                    b = None
                L.fit_viewport(vp, b, L.unit_mm(lay))
                lay.viewports.append(vp)
                lay.scale_note = "1:%d" % int(vp.scale)

    def fresh_default(self):
        """Apos importar DXF sem layouts salvos: Layout1 unico, unidade deduzida e desenho enquadrado."""
        self.model.layouts.clear()
        L.new_layout(self.model, "Layout1")
        self.model.current_layout = "Layout1"
        self.current = None

    # ------------------------------------------------------------ abas
    def refresh_tabs(self):
        names = tuple(self.model.layouts)
        self._names = names
        self._busy = True
        try:
            while self.tabbar.count():
                self.tabbar.removeTab(0)
            self.tabbar.addTab("Modelo")
            for n in names:
                self.tabbar.addTab(n)
            self.tabbar.addTab("+")
            idx = 0 if self.current is None else (names.index(self.current) + 1 if self.current in names else 0)
            self.tabbar.setCurrentIndex(idx)
        finally:
            self._busy = False

    def _tab_changed(self, i):
        if self._busy or i < 0:
            return
        n = len(self._names)
        if i == 0:
            self.show_model()
        elif i == n + 1:
            self.new_layout()
        else:
            self.show_layout(self._names[i - 1])

    def _tab_menu(self, pos):
        i = self.tabbar.tabAt(pos)
        m = QMenu(self.tabbar)
        m.addAction("Novo layout", lambda: self.new_layout())
        if 1 <= i <= len(self._names):
            name = self._names[i - 1]
            m.addAction("Renomear...", lambda: self._rename_tab(i))
            m.addAction("Duplicar", lambda: self.duplicate(name))
            m.addAction("Excluir", lambda: self.delete_layout(name))
            m.addAction("Imprimir...", lambda: (self.show_layout(name), self.print_layout()))
        m.addSeparator()
        m.addAction("Gerenciar...", lambda: self.manage())
        m.exec(self.tabbar.mapToGlobal(pos))

    def _rename_tab(self, i):
        if not (1 <= i <= len(self._names)):
            return
        old = self._names[i - 1]
        text, ok = QInputDialog.getText(self.win, "Renomear layout", "Novo nome:", QLineEdit.EchoMode.Normal, old)
        if ok and text.strip() and text.strip() != old:
            self.push_undo()
            if L.rename_layout(self.model, old, text.strip()):
                if self.current == old:
                    self.current = text.strip()
                self.refresh_tabs()
            else:
                QMessageBox.warning(self.win, "VitaCAD", "Nome invalido ou ja existente.")

    # ------------------------------------------------------------ alternar
    def show_model(self):
        self.win.commands.cancel(silent=True)
        self.current = None
        self.stack.setCurrentWidget(self.win.viewport)
        self.win.viewport.setFocus()
        self.refresh_tabs()

    @_guard
    def show_layout(self, name=None):
        if not self.model.layouts:
            return
        name = name if name in self.model.layouts else (
            self.model.current_layout if self.model.current_layout in self.model.layouts else next(iter(self.model.layouts)))
        try:
            self.win.commands.cancel(silent=True)
            self.win.grips.clear()
            self.win.adapter.set_selection(set())
        except Exception:
            pass
        self.current = name
        self.model.current_layout = name
        self.stack.setCurrentWidget(self.page)
        self.rebuild()
        self.view.fit_sheet()
        self.refresh_tabs()
        self.view.setFocus()

    def rebuild(self, keep_selection=None):
        self.scene.clear()
        self.items = []
        lay = self.layout()
        self._built = None
        if lay is None:
            return
        self.items = populate_scene(self.scene, self, lay, True)
        self._built = (lay.name, id(lay))
        if keep_selection:
            for it in self.items:
                if it.vp.name == keep_selection:
                    it.setSelected(True)
        self._sync_scale_combo()

    def reset(self):
        """Apos Novo/Abrir: modelo foi reiniciado."""
        self.current = None
        self.active_vp = None
        self.scene.clear()
        self.items = []
        self._built = None
        self.ensure_default()
        self.stack.setCurrentWidget(self.win.viewport)
        self.refresh_tabs()

    def on_model_changed(self):
        """Chamado apos _after_model_change / undo / redo."""
        try:
            if tuple(self.model.layouts) != self._names:
                self.refresh_tabs()
            if self.current is not None:
                lay = self.layout()
                if lay is None:
                    self.show_model()
                elif self._built != (lay.name, id(lay)):
                    self.rebuild()
                else:
                    for it in self.items:
                        it.update()
        except Exception:
            pass

    # ------------------------------------------------------------ operacoes
    def _sync_scale_combo(self):
        cb = getattr(self, "cb_scale", None)
        if cb is None:
            return
        vp = None
        for it in self.scene.selectedItems():
            if isinstance(it, ViewportItem):
                vp = it.vp
                break
        if vp is None:
            lay = self.layout()
            vp = lay.viewports[0] if lay and lay.viewports else None
        old = cb.blockSignals(True)
        cb.setCurrentText(L.format_scale(vp.scale) if vp is not None else "")
        cb.blockSignals(old)
        cb.setEnabled(vp is not None)

    @_guard
    def apply_scale_text(self, text):
        lay, vp = self.layout(), self.selected_vp()
        if lay is None or vp is None:
            return
        n = L.parse_scale(text, vp.scale)
        if abs(n - vp.scale) < 1e-9:
            self._sync_scale_combo()
            return
        self.push_undo()
        vp.scale = n
        lay.scale_note = L.format_scale(n)
        self.rebuild(keep_selection=vp.name)
        self.win.cli.log("Viewport %s: escala %s (centro mantido)." % (vp.name, L.format_scale(n)))

    @_guard
    def new_layout(self):
        self.push_undo()
        lay = L.new_layout(self.model)
        self.refresh_tabs()
        self.show_layout(lay.name)
        self.win.cli.log("Layout '%s' criado (%s, 1 viewport)." % (lay.name, lay.size))

    @_guard
    def duplicate(self, name):
        self.push_undo()
        lay = L.duplicate_layout(self.model, name)
        self.refresh_tabs()
        self.show_layout(lay.name)

    @_guard
    def delete_layout(self, name):
        if len(self.model.layouts) <= 1:
            QMessageBox.information(self.win, "VitaCAD", "O desenho precisa ter ao menos um layout.")
            return
        B = QMessageBox.StandardButton
        if QMessageBox.question(self.win, "VitaCAD", "Excluir o layout '%s'?" % name, B.Yes | B.No, B.No) != B.Yes:
            return
        self.push_undo()
        L.delete_layout(self.model, name)
        if self.current == name:
            self.current = None
        self.refresh_tabs()
        self.show_model()

    def selected_vp(self):
        for it in self.scene.selectedItems():
            if isinstance(it, ViewportItem):
                return it.vp
        lay = self.layout()
        return lay.viewports[0] if lay and lay.viewports else None

    @_guard
    def add_viewport(self):
        lay = self.layout()
        if lay is None:
            return
        self.push_undo()
        vp = L.add_viewport(lay)
        try:
            b = self.model.bounds()
        except Exception:
            b = None
        L.fit_viewport(vp, b, L.unit_mm(lay))
        self.rebuild(keep_selection=vp.name)

    @_guard
    def delete_selected(self):
        lay = self.layout()
        sel = [it.vp for it in self.scene.selectedItems() if isinstance(it, ViewportItem)]
        if lay is None or not sel:
            return
        self.push_undo()
        for vp in sel:
            if vp in lay.viewports:
                lay.viewports.remove(vp)
        self.rebuild()

    @_guard
    def fit_selected(self):
        lay, vp = self.layout(), self.selected_vp()
        if lay is None or vp is None:
            self.win.cli.log("Layout sem viewport.")
            return
        try:
            b = self.model.bounds()
        except Exception:
            b = None
        if not b:
            self.win.cli.log("Desenho vazio.")
            return
        self.push_undo()
        L.fit_viewport(vp, b, L.unit_mm(lay))
        lay.scale_note = "1:%d" % int(vp.scale)
        self.rebuild(keep_selection=vp.name)
        self.win.cli.log("Viewport %s enquadrado em 1:%g." % (vp.name, vp.scale))

    @_guard
    def enter_selected(self):
        vp = self.selected_vp()
        if vp is None:
            self.win.cli.log("Layout sem viewport.")
            return
        self.enter_viewport(vp)

    @_guard
    def enter_viewport(self, vp):
        """MSPACE: vai ao modelo enquadrado na area do viewport. O zoom e adiado para depois que o
        modelo estiver visivel e dimensionado."""
        lay = self.layout()
        if lay is None:
            return
        x0, y0, w, h = L.model_rect(vp, L.unit_mm(lay))
        self.active_vp = (lay.name, vp.name)
        self.show_model()
        rect = QRectF(x0, y0, w, h)

        def zoom():
            try:
                self.win.viewport.zoom_window(rect)
            except Exception as exc:           # noqa: BLE001
                self.win.cli.log("Erro no zoom do viewport: %s" % exc)

        QTimer.singleShot(0, zoom)
        self.win.cli.log("MSPACE: viewport %s (1:%g) do layout %s. Ajuste a vista e use Layout > Capturar vista "
                         "atual no viewport ativo; a aba do layout volta a folha." % (vp.name, vp.scale, lay.name))

    @_guard
    def capture_into_active(self, mode="exact"):
        mode = mode if isinstance(mode, str) else "exact"
        """Atualiza o viewport ativo (ou o selecionado) com a vista atual do modelo (escala padrao)."""
        lay = target = None
        if self.active_vp and self.active_vp[0] in self.model.layouts:
            lay = self.model.layouts[self.active_vp[0]]
            target = next((v for v in lay.viewports if v.name == self.active_vp[1]), None)
        if target is None and self.layout() is not None:
            lay, target = self.layout(), self.selected_vp()
        if target is None:
            self.win.cli.log("Nenhum viewport ativo: de duplo clique em um viewport do layout (ou selecione um) "
                             "e depois ajuste a vista no modelo.")
            return
        if self.current is not None:
            self.win.cli.log("A captura usa a vista do MODELO: entre no viewport (duplo clique), ajuste o zoom "
                             "e capture a partir da aba Modelo.")
            return
        vw = self.win.viewport
        r = vw.mapToScene(vw.viewport().rect()).boundingRect()
        self.push_undo()
        L.capture_view_mode(target, (r.x(), r.y(), r.width(), r.height()), L.unit_mm(lay), mode)
        lay.scale_note = "1:%d" % int(target.scale)
        self.win.cli.log("Viewport %s do layout %s atualizado: 1:%g, centro (%.3f, %.3f)." %
                         (target.name, lay.name, target.scale, target.center_x, target.center_y))
        self.show_layout(lay.name)

    @_guard
    def manage(self):
        from ui.layout_manager import LayoutManagerDialog
        LayoutManagerDialog(self, self.win).exec()
        self.refresh_tabs()
        if self.current is not None:
            self.rebuild()

    @_guard
    def print_layout(self):
        name = self.current or self.model.current_layout
        self.win._on_print({"source": name})

    # ------------------------------------------------------------ persistencia
    def save_sidecar(self, dxf_path):
        try:
            p = L.save_sidecar(self.model, dxf_path)
            self.win.cli.log("Layouts salvos em %s" % p)
        except Exception as exc:                      # noqa: BLE001
            self.win.cli.log("Falha ao salvar layouts: %s" % exc)

    def load_sidecar(self, dxf_path):
        try:
            n = L.load_sidecar(self.model, dxf_path)
        except Exception as exc:                      # noqa: BLE001
            self.win.cli.log("Falha ao ler layouts: %s" % exc)
            n = 0
        if n:
            self.win.cli.log("%d layout(s) carregado(s) de %s" % (n, L.sidecar_path(dxf_path)))
        return n


# ---------------------------------------------------------------------- instalacao
PS_ALIASES = {"PSPACE", "PS", "PAPER", "PAPERSPACE", "LAYOUTS"}
MS_ALIASES = {"MSPACE", "MS", "MODELO", "MODEL"}


def install(win):
    ps = PaperSpace(win)
    win.ps = ps
    ps.ensure_default()
    ps.refresh_tabs()

    orig_after = win._after_model_change

    def after():
        orig_after()
        ps.on_model_changed()

    win._after_model_change = after
    cm = win.commands
    for nm in ("undo", "redo"):
        orig = getattr(cm, nm)

        def wrap(_o=orig):
            _o()
            ps.on_model_changed()

        setattr(cm, nm, wrap)
    orig_start = cm.start

    def start(token, _o=orig_start):
        up = (token or "").strip().upper()
        if up in PS_ALIASES:
            cm.cancel(silent=True)
            ps.show_layout(ps.model.current_layout)
            return
        if up in MS_ALIASES:
            cm.cancel(silent=True)
            ps.show_model()
            return
        _o(token)

    cm.start = start
    QTimer.singleShot(0, lambda: _add_menu(win, ps))


def _add_menu(win, ps):
    try:
        mb = win.menuBar()
        m = QMenu("&Layout", win)
        m.addAction("Modelo", lambda: ps.show_model())
        m.addAction("Layout atual (Paper Space)", lambda: ps.show_layout(ps.model.current_layout))
        m.addSeparator()
        m.addAction("Novo layout", lambda: ps.new_layout())
        m.addAction("Gerenciar layouts...", lambda: ps.manage())
        m.addAction("Capturar vista atual (escala exata)", lambda: ps.capture_into_active("exact"))
        m.addAction("Capturar vista atual (escala da lista mais proxima)", lambda: ps.capture_into_active("nearest"))
        m.addAction("Imprimir layout...", lambda: ps.print_layout())
        help_act = next((a for a in mb.actions() if a.text().replace("&", "") == "Help"), None)
        if help_act is not None:
            mb.insertMenu(help_act, m)
        else:
            mb.addMenu(m)
    except Exception as exc:                          # noqa: BLE001
        print("VitaCAD: menu Layout indisponivel:", exc)
