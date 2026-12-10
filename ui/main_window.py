"""VitaCAD - janela principal estilo AutoCAD 2008 Classic."""
from __future__ import annotations

import random

from PySide6.QtCore import Qt
from PySide6.QtGui import QTransform
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import (QApplication, QComboBox, QDockWidget, QDialog, QDialogButtonBox,
                               QFileDialog, QGraphicsScene, QLabel, QMainWindow, QPushButton,
                               QTabWidget, QTextEdit, QToolBar, QVBoxLayout, QWidget)

from adapters.scene_adapter import SceneAdapter
from cad_viewport import CADState, CADViewport
from core.commands_ext import CommandManagerEx
from core.survey_commands import CommandManagerTopo
from core.grips import GripManager
from core.osnap import make_provider
from core.seed import seed_project
from model.cad_model_ext import CADModelEx
from model.cad_model_topo import CADModelTopo
from ui.command_line import CommandLineWidget
from ui.icons import icon
from ui.panels import BlockPanel, DraftingPanel, LayerPanel, PropertiesPanel
from ui.status_bar import CADStatusBar
from ui.style import build_qss
try:  # VITACAD_ENTREGA123
    from ui import file_ops as _file_ops
except Exception:
    _file_ops = None

DRAW = [("Line", "line", "LINE"), ("Polyline", "polyline", "PLINE"), ("Circle", "circle", "CIRCLE"),
        ("Arc", "arc", "ARC"), ("Rectangle", "rect", "RECTANG"), ("Hatch", "hatch", "HATCH"),
        ("Insert Block", "insert", "INSERT"), ("Make Block", "blocks", "BLOCK")]
MODIFY = [("Erase", "erase", "ERASE"), ("Copy", "copy", "COPY"), ("Mirror", "mirror", "MIRROR"),
          ("Offset", "offset", "OFFSET"), ("Move", "move", "MOVE"), ("Rotate", "rotate", "ROTATE"),
          ("Trim", "trim", "TRIM"), ("Extend", "extend", "EXTEND"), ("Explode", "explode", "EXPLODE")]
DIMS = [("Linear", "dim", "DIMLINEAR"), ("Aligned", "dim", "DIMALIGNED"),
        ("Radius", "dim", "DIMRADIUS"), ("Diameter", "dim", "DIMDIAMETER")]


class VitaCADMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("VitaCAD 1.0 - CAD 2D Profissional")
        self.resize(1560, 940)
        self.accent = "#00D3E0"
        self.views = {}
        self._variant = 0
        self.state = CADState()
        self.state.grid_spacing = 20.0
        self.state.snap_spacing = 10.0
        self.model = CADModelTopo()
        seed_project(self.model, 0)
        self.scene = QGraphicsScene(-5e7, -5e7, 1e8, 1e8)      # planeta inteiro em UTM/Mercator
        self.scene.setItemIndexMethod(QGraphicsScene.ItemIndexMethod.NoIndex)
        self.adapter = SceneAdapter(self.scene, self.model)
        self.viewport = CADViewport(self.scene, self.state, self)
        self.setCentralWidget(self.viewport)
        self.cli = CommandLineWidget()
        self.dock_cli = QDockWidget("Command Line", self)
        self.dock_cli.setTitleBarWidget(QWidget())
        self.dock_cli.setWidget(self.cli)
        self.addDockWidget(Qt.DockWidgetArea.BottomDockWidgetArea, self.dock_cli)
        self.resizeDocks([self.dock_cli], [132], Qt.Orientation.Vertical)
        self.status = CADStatusBar(self.state, self)
        self.setStatusBar(self.status)
        self.commands = CommandManagerTopo(self.state, self.model, self.adapter,
                                         self.scene, self.viewport, self.cli)
        self.viewport.set_osnap_provider(make_provider(self.model, self.state))
        self.grips = GripManager(self.model, self.adapter, self.scene, self.viewport,
                                 self.state, self.commands.push_undo, self.cli.log)
        self.commands.grips = self.grips
        self.layers_panel = LayerPanel(self.model, self.adapter, self.commands)
        self.props_panel = PropertiesPanel(self.model, self.adapter, self.commands, self.viewport)
        self.blocks_panel = BlockPanel(self.model, self.adapter, self.commands)
        self.draft_panel = DraftingPanel(self.model, self.state, self.adapter, self.viewport)
        self.tabs = QTabWidget()
        self.tabs.addTab(self.layers_panel, "Camadas")
        self.tabs.addTab(self.props_panel, "Propriedades")
        self.tabs.addTab(self.blocks_panel, "Blocos")
        self.dock_left = QDockWidget("Gerenciador", self)
        self.dock_left.setWidget(self.tabs)
        self.dock_left.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetMovable |
                                   QDockWidget.DockWidgetFeature.DockWidgetFloatable)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.dock_left)
        self.resizeDocks([self.dock_left], [340], Qt.Orientation.Horizontal)
        self.dock_right = QDockWidget("Controles", self)
        self.dock_right.setWidget(self.draft_panel)
        self.dock_right.setFeatures(QDockWidget.DockWidgetFeature.NoDockWidgetFeatures)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.dock_right)
        self.resizeDocks([self.dock_right], [286], Qt.Orientation.Horizontal)
        self.adapter.on_selection_changed = self._on_selection
        if _file_ops is not None:
            try:
                _file_ops.install(self)
            except Exception as exc:
                print('VitaCAD: file_ops indisponivel:', exc)
        self._connect()
        self._build_toolbars()
        self._build_menus()
        self._build_shortcuts()
        self.setStyleSheet(build_qss(self.accent))
        self.adapter.rebuild()
        self.viewport.zoom_extents()
        self.viewport.setFocus()
        self.cli.log("VitaCAD: planta baixa + 5 blocos carregados. Comandos: LA, PR, BLOCKS, I, BLOCK, X.")

    def _connect(self):
        vp, cli, cm = self.viewport, self.cli, self.commands
        vp.point_clicked.connect(cm.on_point)
        vp.confirm_or_repeat.connect(cm.confirm)
        vp.cancel_command.connect(cm.cancel)
        vp.key_typed.connect(cli.append_text_and_focus)
        vp.key_forwarded.connect(lambda ev: QApplication.sendEvent(cli.input, ev))
        vp.coordinates_changed.connect(self.status.set_coordinates)
        vp.selection_requested.connect(cm.on_selection)
        cli.command_submitted.connect(cm.submit)
        cli.command_submitted.connect(lambda _: vp.setFocus())
        cli.cancel_requested.connect(cm.cancel)
        cli.cancel_requested.connect(vp.setFocus)
        cli.repeat_last_requested.connect(cm.repeat_last)
        cm.request_import.connect(self._on_open)
        cm.request_export.connect(self._on_save)
        cm.request_layers.connect(lambda: self._show_tab(0))
        cm.request_properties.connect(lambda: self._show_tab(1))
        cm.request_blocks.connect(lambda: (self._show_tab(2), self.blocks_panel.refresh()))
        self.layers_panel.layers_changed.connect(self._after_model_change)
        self.layers_panel.current_changed.connect(self._sync_layer_combo)
        self.props_panel.changed.connect(self._after_model_change)
        self.blocks_panel.changed.connect(self._after_model_change)
        dp = self.draft_panel
        dp.accent_changed.connect(self._apply_accent)
        dp.reset_requested.connect(self._reset_defaults)
        dp.randomize_requested.connect(self._randomize)
        dp.export_dxf_requested.connect(self._on_save)
        dp.export_png_requested.connect(self._export_png)
        dp.view_save_requested.connect(self._save_view)
        dp.view_restore_requested.connect(self._restore_view)
        dp.view_delete_requested.connect(self._delete_view)

    def _on_selection(self, ids):
        self.grips.sync(ids)
        self.props_panel.set_selection(ids)

    def _after_model_change(self):
        self._sync_layer_combo()
        self.layers_panel.refresh()
        self.blocks_panel.refresh()
        self.props_panel.rebuild()
        self.grips.sync(self.adapter.selected)
        self.viewport.viewport().update()

    def _show_tab(self, index):
        self.dock_left.show()
        self.tabs.setCurrentIndex(index)

    def _apply_accent(self, color):
        self.accent = color
        self.setStyleSheet(build_qss(color))
        self.adapter.selection_color = color
        self.grips.cold = color
        self.adapter.refresh()
        self.grips.sync(self.adapter.selected)

    def _sync_layer_combo(self):
        if hasattr(self, "layer_combo"):
            with self.layer_combo.blockSignals(True):
                self.layer_combo.clear()
                self.layer_combo.addItems(self.model.layer_names)
                self.layer_combo.setCurrentText(self.model.current_layer)

    def _run(self, name):
        self.commands.start(name)
        self.viewport.setFocus()

    def _on_open(self):
        path, _ = QFileDialog.getOpenFileName(self, "VitaCAD - Importar DXF", "", "DXF (*.dxf)")
        if path:
            self.commands.import_dxf(path)
            self._after_model_change()
        self.viewport.setFocus()

    def _on_save(self):
        path, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Exportar DXF", "planta.dxf", "DXF (*.dxf)")
        if path:
            self.commands.export_dxf(path if path.lower().endswith(".dxf") else path + ".dxf")
        self.viewport.setFocus()

    def _export_png(self):
        path, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Exportar PNG", "viewport.png", "PNG (*.png)")
        if path:
            self.grips.clear()
            pm = self.viewport.viewport().grab()
            pm.save(path if path.lower().endswith(".png") else path + ".png")
            self.grips.sync(self.adapter.selected)
            self.cli.log(f"PNG exportado: {path}")
        self.viewport.setFocus()

    def _save_view(self, name):
        if not name:
            return
        self.views[name] = QTransform(self.viewport.transform())
        self.draft_panel.set_views(sorted(self.views))
        self.cli.log(f"Vista '{name}' salva.")

    def _restore_view(self, name):
        if name in self.views:
            self.viewport.restore_transform(self.views[name])
            self.cli.log(f"Vista '{name}' restaurada.")

    def _delete_view(self, name):
        if self.views.pop(name, None) is not None:
            self.draft_panel.set_views(sorted(self.views))

    def _reset_defaults(self):
        self.state.grid_spacing = 20.0
        self.state.snap_spacing = 10.0
        self.state.crosshair_size = 100.0
        self.state.pickbox_size = 5.0
        self.state.aperture_size = 8.0
        self.state.polar_increment = 45.0
        self.state.grid_style = "dots"
        self.model.ltscale = 1.0
        self.model.text_height = 12.0
        self.model.dim_scale = 1.0
        self.model.hatch_spacing = 8.0
        self.model.hatch_angle = 45.0
        self.draft_panel.sync_defaults()
        for e in self.model.entities.values():
            if e.kind == "hatch":
                e.hatch_spacing, e.hatch_angle = 8.0, 45.0
            elif e.kind == "dimension":
                self.model.refresh_dim(e)
        self.adapter.rebuild()
        self.cli.log("Parametros restaurados.")

    def _randomize(self):
        self.commands.push_undo()
        self._variant = random.randint(1, 9999)
        seed_project(self.model, self._variant)
        self.adapter.sync()
        self.viewport.zoom_extents()
        self._after_model_change()
        self.cli.log(f"Planta regenerada (seed {self._variant}).")

    def _action(self, text, slot, shortcut=None, tip=None, ic=None):
        act = QAction(text, self)
        act.triggered.connect(lambda _=False: slot())
        if shortcut:
            used = self.__dict__.setdefault("_used_shortcuts", set())
            if shortcut not in used:
                used.add(shortcut)
                act.setShortcut(QKeySequence(shortcut))
                act.setShortcutContext(Qt.ShortcutContext.ApplicationShortcut)
        if ic:
            act.setIcon(icon(ic))
        act.setToolTip(tip or text)
        return act

    def _build_toolbars(self):
        std = QToolBar("Standard", self)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, std)
        if hasattr(self, "_on_new"):
            std.addAction(self._action("Novo", self._on_new, "Ctrl+N", ic="new"))
        std.addAction(self._action("Abrir DXF", self._on_open, "Ctrl+O", ic="open"))
        std.addAction(self._action("Exportar DXF", self._on_save, "Ctrl+Shift+S", ic="save"))
        if hasattr(self, "_on_print"):
            std.addAction(self._action("Imprimir", self._on_print, "Ctrl+P", ic="print"))
        std.addSeparator()
        std.addAction(self._action("Zoom Extents", self.viewport.zoom_extents, ic="zoom"))
        std.addAction(self._action("Zoom Previous", self.viewport.zoom_previous, ic="zoom"))
        std.addAction(self._action("Undo", self.commands.undo, "Ctrl+Z", ic="undo"))
        std.addAction(self._action("Redo", self.commands.redo, "Ctrl+Y", ic="redo"))
        lay = QToolBar("Layers", self)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, lay)
        self.layer_combo = QComboBox()
        self.layer_combo.setMinimumWidth(150)
        self.layer_combo.addItems(self.model.layer_names)
        self.layer_combo.setCurrentText(self.model.current_layer)
        self.layer_combo.currentTextChanged.connect(lambda t: setattr(self.model, "current_layer", t))
        lay.addWidget(self.layer_combo)
        lay.addAction(self._action("Camadas", lambda: self._show_tab(0), ic="layers"))
        lay.addAction(self._action("Propriedades", lambda: self._show_tab(1), ic="properties"))
        lay.addAction(self._action("Blocos", lambda: self._show_tab(2), "Ctrl+3", ic="blocks"))
        dim = QToolBar("Dimension", self)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, dim)
        for label, ic, cmd in DIMS:
            dim.addAction(self._action(label, lambda c=cmd: self._run(c), tip=f"{label} ({cmd})", ic=ic))
        draw = QToolBar("Draw", self)
        self.addToolBar(Qt.ToolBarArea.LeftToolBarArea, draw)
        for label, ic, cmd in DRAW:
            draw.addAction(self._action(label, lambda c=cmd: self._run(c), tip=f"{label} ({cmd})", ic=ic))
        mod = QToolBar("Modify", self)
        self.addToolBar(Qt.ToolBarArea.RightToolBarArea, mod)
        for label, ic, cmd in MODIFY:
            mod.addAction(self._action(label, lambda c=cmd: self._run(c), tip=f"{label} ({cmd})", ic=ic))

    def _build_menus(self):
        mb = self.menuBar()
        f = mb.addMenu("&File")
        if hasattr(self, "_on_new"):
            f.addAction(self._action("Novo", self._on_new, "Ctrl+N", ic="new"))
        f.addAction(self._action("Abrir DXF...", self._on_open, "Ctrl+O"))
        f.addAction(self._action("Exportar DXF...", self._on_save, "Ctrl+Shift+S"))
        f.addAction(self._action("Exportar PNG...", self._export_png))
        if hasattr(self, "_on_import_merge"):
            f.addAction(self._action("Importar DXF (mesclar)...", self._on_import_merge))
        if hasattr(self, "_on_print"):
            f.addSeparator()
            f.addAction(self._action("Imprimir / Plotar...", self._on_print, "Ctrl+P", ic="print"))
        f.addSeparator()
        f.addAction(self._action("Sair", self.close, "Ctrl+Q"))
        e = mb.addMenu("&Edit")
        e.addAction(self._action("Undo", self.commands.undo, "Ctrl+Z"))
        e.addAction(self._action("Redo", self.commands.redo, "Ctrl+Y"))
        e.addAction(self._action("Explodir", lambda: self._run("EXPLODE")))
        v = mb.addMenu("&View")
        v.addAction(self._action("Zoom Extents", self.viewport.zoom_extents))
        v.addAction(self._action("Zoom Previous", self.viewport.zoom_previous))
        v.addAction(self._action("Regen", lambda: self.adapter.rebuild()))
        v.addAction(self._action("Painel Gerenciador",
                                 lambda: self.dock_left.setVisible(not self.dock_left.isVisible()), "Ctrl+1"))
        v.addAction(self._action("Painel Controles",
                                 lambda: self.dock_right.setVisible(not self.dock_right.isVisible()), "Ctrl+2"))
        v.addAction(self._action("Clean Screen", self._clean_screen, "Ctrl+0"))
        for name, items in (("Draw", DRAW), ("Modify", MODIFY), ("Dimension", DIMS)):
            m = mb.addMenu(f"&{name}")
            for label, ic, cmd in items:
                m.addAction(self._action(label, lambda c=cmd: self._run(c), ic=ic))
        fmt = mb.addMenu("F&ormat")
        fmt.addAction(self._action("Camadas...", lambda: self._show_tab(0), ic="layers"))
        fmt.addAction(self._action("Propriedades...", lambda: self._show_tab(1), ic="properties"))
        fmt.addAction(self._action("Blocos...", lambda: self._show_tab(2), ic="blocks"))
        ins = mb.addMenu("&Insert")
        ins.addAction(self._action("Bloco...", lambda: self._run("INSERT"), ic="insert"))
        ins.addAction(self._action("Criar bloco...", lambda: self._run("BLOCK"), ic="blocks"))
        tools = mb.addMenu("&Tools")
        tools.addAction(self._action("Randomizar planta", self._randomize))
        tools.addAction(self._action("Restaurar padroes", self._reset_defaults))
        h = mb.addMenu("&Help")
        h.addAction(self._action("Sobre o VitaCAD",
                                 lambda: self._show_info_dialog(
                                     "Sobre o VitaCAD",
                                     "VitaCAD 1.0 - CAD 2D em Python/PySide6.\n"
                                     "Ergonomia AutoCAD 2008 Classic.\n\n"
                                     "DXF e formato nativo do desenho tecnico.\n"
                                     "GeoPackage como complemento opcional.")))
        h.addAction(self._action("Atalhos",
                                 lambda: self._show_info_dialog(
                                     "Atalhos do VitaCAD",
                                     "Desenho: L PL C REC A H BH\n"
                                     "Edicao: E M CO RO MI O TR EX Z\n"
                                     "Cotas: DLI DAL DRA DDI\n"
                                     "Camadas/Props: LA PR BLOCKS\n"
                                     "Navegacao: Ctrl+1/2/3\n"
                                     "Barra de comandos: digite <comando> help|ajuda|? para ajuda especifica.\n"
                                     "Exemplo: LINE help")))

    def _build_shortcuts(self):
        for key, attr in ((Qt.Key.Key_F3, "osnap"), (Qt.Key.Key_F7, "grid"), (Qt.Key.Key_F8, "ortho"),
                          (Qt.Key.Key_F9, "snap"), (Qt.Key.Key_F10, "polar"),
                          (Qt.Key.Key_F12, "dynamic_input")):
            self.addAction(self._action(attr, lambda a=attr: self.state.toggle(a), QKeySequence(key)))
        self.addAction(self._action("Isoplane", self.state.cycle_isoplane, QKeySequence(Qt.Key.Key_F5)))
        self.addAction(self._action("Text Window", self._toggle_cli, QKeySequence(Qt.Key.Key_F2)))
        self.addAction(self._action("Help", lambda: self.cli.log(
            "Grips: selecione e arraste os quadrados azuis. ESC cancela."), QKeySequence(Qt.Key.Key_F1)))

    def _show_info_dialog(self, title, text):
        """Abre uma janela flutuante modal (estilo Windows 7) com informacoes."""
        dlg = QDialog(self)
        dlg.setWindowTitle(title)
        dlg.setMinimumWidth(520)
        dlg.setMinimumHeight(300)
        lay = QVBoxLayout(dlg)
        txt = QTextEdit()
        txt.setReadOnly(True)
        txt.setPlainText(text)
        lay.addWidget(txt)
        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)
        btns.accepted.connect(dlg.accept)
        lay.addWidget(btns)
        dlg.exec()

    def _toggle_cli(self):
        self.resizeDocks([self.dock_cli], [330 if self.dock_cli.height() < 200 else 132],
                         Qt.Orientation.Vertical)
    def _clean_screen(self):
        hide = self.dock_cli.isVisible()
        for d in (self.dock_cli, self.dock_left, self.dock_right):
            d.setVisible(not hide)
        for tb in self.findChildren(QToolBar):
            tb.setVisible(not hide)


AutoCAD2008MainWindow = VitaCADMainWindow
