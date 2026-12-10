"""VitaCAD FASE 3 - janela final; estende a mais derivada e injeta as classes."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QTransform
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QToolBar

import ui.main_window as _mw
from ui.main_window_dim2 import VitaCADDim2Window as _BaseWindow
from core.fase3_commands import CommandManagerFase3
from model.cad_model_fase3 import CADModelFase3

for _n in ("CADModelDim2", "CADModelTopo2", "CADModelLegal", "CADModelTopo", "CADModelEx"):
    if hasattr(_mw, _n):
        setattr(_mw, _n, CADModelFase3)
for _n in ("CommandManagerDim2", "CommandManagerTopo2", "CommandManagerLegal",
           "CommandManagerTopo", "CommandManagerEx"):
    if hasattr(_mw, _n):
        setattr(_mw, _n, CommandManagerFase3)

from ui.fase3_panels import Fase3Panel

F3_TOOLS = [("Espiral / Clothoid", "arc", "ESPIRAL"),
            ("Superelevacao", "polyline", "SUPERELEV"),
            ("Intersecao viaria", "offset", "INTERSEC"),
            ("Caderneta eletronica", "open", "CADERNETA"),
            ("Descarregamento", "save", "DESCARREGAR"),
            ("Suavizar curvas", "hatch", "SUAVIZAR"),
            ("Estilo de cota", "dim", "DIMSTYLE"),
            ("Mosaico de tiles", "blocks", "MOSAICO"),
            ("Fila SIGEF / ONR", "layers", "SIGEF"),
            ("DXF R2000", "save", "DXF2000")]


class VitaCADFase3Window(_BaseWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("VitaCAD 1.0 - CAD + Topografia + Engenharia Legal")
        self._tile_items = {}
        self.fase3_panel = Fase3Panel(self.model, self.adapter, self.commands,
                                      self.viewport, self)
        self.tabs.addTab(self.fase3_panel, "Fase3")
        self.fase3_panel.changed.connect(self._after_model_change)
        if hasattr(self.commands, "request_fase3"):
            self.commands.request_fase3.connect(self._show_f3)
        tb = QToolBar("Fase3", self)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, tb)
        m = self.menuBar().addMenu("Fase &3")
        for label, ic, cmd in F3_TOOLS:
            tb.addAction(self._action(label, lambda c=cmd: self._run(c), tip=label, ic=ic))
            m.addAction(self._action(label, lambda c=cmd: self._run(c), ic=ic))
        m.addSeparator()
        m.addAction(self._action("Painel Fase 3", lambda: self._show_f3(0), "Ctrl+8", ic="layers"))
        self.cli.log("VitaCAD FASE 3: ESPIRAL SUPERELEV INTERSEC CADERNETA DESCARREGAR "
                     "SUAVIZAR DIMSTYLE MOSAICO SIGEF DXF2000")

    def _show_f3(self, i):
        self.dock_left.show()
        self.tabs.setCurrentWidget(self.fase3_panel)
        if 0 <= int(i) < self.fase3_panel.tabs.count():
            self.fase3_panel.tabs.setCurrentIndex(int(i))

    def place_tile(self, data, affine, name):
        pm = QPixmap()
        if not pm.loadFromData(data):
            return False
        item = self.scene.addPixmap(pm)
        item.setTransform(QTransform(affine["m11"], affine["m12"],
                                     affine["m21"], affine["m22"],
                                     affine["dx"], affine["dy"]))
        item.setZValue(-20.0)
        item.setOpacity(0.85)
        old = self._tile_items.pop(name, None)
        if old is not None:
            self.scene.removeItem(old)
        self._tile_items[name] = item
        self.viewport.viewport().update()
        return True


VitaCADFullWindow = VitaCADFase3Window
