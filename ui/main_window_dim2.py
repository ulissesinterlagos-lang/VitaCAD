"""VitaCAD FASE 2 DIMENSOR - janela final (estende a mais derivada disponivel)."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QToolBar

import ui.main_window as _mw
from ui.main_window_topo2 import VitaCADTopo2Window as _BaseWindow
from core.dimensor2_commands import CommandManagerDim2
from model.cad_model_dim2 import CADModelDim2

for _n in ("CADModelTopo2", "CADModelLegal", "CADModelTopo", "CADModelEx"):
    if hasattr(_mw, _n):
        setattr(_mw, _n, CADModelDim2)
for _n in ("CommandManagerTopo2", "CommandManagerLegal", "CommandManagerTopo", "CommandManagerEx"):
    if hasattr(_mw, _n):
        setattr(_mw, _n, CommandManagerDim2)

from ui.dimensor2_panels import Dimensor2Panel

D2_TOOLS = [("Shapefile", "open", "SHPIN"), ("Retificacao", "properties", "RETIFICA"),
            ("SIG avancado", "layers", "SIGADV"), ("Pacote ONR", "save", "ONR"),
            ("Vistoria", "zoom", "VISTORIA"), ("Croqui", "dim", "CROQUI2"),
            ("Exportar mapa", "save", "EXPORTIMG")]


class VitaCADDim2Window(_BaseWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("VitaCAD 1.0 - CAD + Topografia + Engenharia Legal")
        self.dim2_panel = Dimensor2Panel(self.model, self.adapter, self.commands,
                                         self.viewport, self)
        self.tabs.addTab(self.dim2_panel, "Legal2")
        self.dim2_panel.changed.connect(self._after_model_change)
        if hasattr(self.commands, "request_dim2"):
            self.commands.request_dim2.connect(self._show_dim2)
        tb = QToolBar("Legal2", self)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, tb)
        m = self.menuBar().addMenu("Legal &2")
        for label, ic, cmd in D2_TOOLS:
            tb.addAction(self._action(label, lambda c=cmd: self._run(c), tip=label, ic=ic))
            m.addAction(self._action(label, lambda c=cmd: self._run(c), ic=ic))
        m.addSeparator()
        m.addAction(self._action("Painel Legal2", lambda: self._show_dim2(0), "Ctrl+7", ic="layers"))
        self.dim2_panel._fill_keys()
        self.cli.log("VitaCAD DIMENSOR2 ativo: SHPIN SHPOUT RETIFICA SIGADV ONR VISTORIA "
                     "CROQUI2 EXPORTIMG")

    def _show_dim2(self, i):
        self.dock_left.show()
        self.tabs.setCurrentWidget(self.dim2_panel)
        if 0 <= int(i) < self.dim2_panel.tabs.count():
            self.dim2_panel.tabs.setCurrentIndex(int(i))


VitaCADFullWindow = VitaCADDim2Window
