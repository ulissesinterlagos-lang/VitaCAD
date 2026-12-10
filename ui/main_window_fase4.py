"""VitaCAD FASE 4 - janela final; estende a mais derivada e injeta as classes."""
from __future__ import annotations

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QBrush, QColor, QPainterPath, QPen
from PySide6.QtWidgets import QToolBar

import ui.main_window as _mw
from ui.main_window_fase3 import VitaCADFase3Window as _BaseWindow
from core.fase4_commands import CommandManagerFase4
from model.cad_model_fase4 import CADModelFase4

for _n in ("CADModelFase3", "CADModelDim2", "CADModelTopo2", "CADModelLegal",
           "CADModelTopo", "CADModelEx"):
    if hasattr(_mw, _n):
        setattr(_mw, _n, CADModelFase4)
for _n in ("CommandManagerFase3", "CommandManagerDim2", "CommandManagerTopo2",
           "CommandManagerLegal", "CommandManagerTopo", "CommandManagerEx"):
    if hasattr(_mw, _n):
        setattr(_mw, _n, CommandManagerFase4)

from ui.fase4_panels import Fase4Panel

F4_TOOLS = [("Layout / Paper Space", "save", "LAYOUT"),
            ("Plotar PDF", "save", "PLOT"),
            ("Cota angular", "dim", "DAN"),
            ("Cota continua", "dim", "DCO"),
            ("Cota de base", "dim", "DBA"),
            ("Cota ordenada", "dim", "DOR"),
            ("Hachura ANSI/ISO", "hatch", "HPATTERN"),
            ("MTEXT", "properties", "MTEXT"),
            ("Tabela", "blocks", "TABLE"),
            ("Nuvem de pontos", "layers", "CLOUD"),
            ("Historico / Macro", "undo", "UNDOHIST"),
            ("DXF nativo (DIMSTYLE)", "save", "DXFNATIVE")]


class VitaCADFase4Window(_BaseWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("VitaCAD 1.0 - CAD + Topografia + Engenharia Legal")
        self._cloud_items = {}
        self.fase4_panel = Fase4Panel(self.model, self.adapter, self.commands,
                                      self.viewport, self)
        self.tabs.addTab(self.fase4_panel, "Fase4")
        self.fase4_panel.changed.connect(self._after_model_change)
        if hasattr(self.commands, "request_fase4"):
            self.commands.request_fase4.connect(self._show_f4)
        tb = QToolBar("Fase4", self)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, tb)
        m = self.menuBar().addMenu("Fase &4")
        for label, ic, cmd in F4_TOOLS:
            tb.addAction(self._action(label, lambda c=cmd: self._run(c), tip=label, ic=ic))
            m.addAction(self._action(label, lambda c=cmd: self._run(c), ic=ic))
        m.addSeparator()
        m.addAction(self._action("Painel Fase 4", lambda: self._show_f4(0), "Ctrl+9", ic="layers"))
        self.cli.log("VitaCAD FASE 4: LAYOUT PLOT DAN DCO DBA DOR HPATTERN MTEXT "
                     "TABLE CLOUD UNDOHIST DXFNATIVE")

    def _show_f4(self, i):
        self.dock_left.show()
        self.tabs.setCurrentWidget(self.fase4_panel)
        self.fase4_panel.show_tab(int(i))

    def place_cloud(self, pts, name, size=0.6):
        """Um unico QGraphicsPathItem para toda a nuvem (performance)."""
        path = QPainterPath()
        s = max(0.02, float(size))
        for p in pts:
            x, y = p[0], p[1]
            path.moveTo(x - s, y)
            path.lineTo(x + s, y)
            path.moveTo(x, y - s)
            path.lineTo(x, y + s)
        pen = QPen(QColor("#7A8290"), 1)
        pen.setCosmetic(True)
        item = self.scene.addPath(path, pen)
        item.setZValue(-5.0)
        old = self._cloud_items.pop(name, None)
        if old is not None:
            self.scene.removeItem(old)
        self._cloud_items[name] = item
        self.viewport.viewport().update()
        return len(pts)


VitaCADFullWindow = VitaCADFase4Window
