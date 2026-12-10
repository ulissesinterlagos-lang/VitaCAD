"""VitaCAD Topo - janela que ESTENDE VitaCADMainWindow (nao a substitui)."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QToolBar

from ui.icons import icon
from ui.main_window import VitaCADMainWindow
from ui.topo_panels import TABS, TopoPanel

TOPO_TOOLS = [("Pontos", "properties", "TOPO"), ("Poligonal", "polyline", "POLIG"),
              ("Nivelamento", "dim", "NIVEL"), ("Areas", "rect", "AREA"),
              ("Divisao", "offset", "DIVAREA"), ("Curvas de nivel", "hatch", "CURVAS"),
              ("Perfil", "line", "PERFIL"), ("Secoes", "trim", "SECAO"),
              ("Volume", "blocks", "VOLUME"), ("Curva H", "arc", "CURVAH"),
              ("Curva V", "polyline", "CURVAV"), ("UTM", "zoom", "UTM"),
              ("Helmert", "move", "HELMERT"), ("Quantitativos", "layers", "QUANT"),
              ("Memorial", "save", "MEMORIAL")]


class VitaCADTopoWindow(VitaCADMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("VitaCAD 1.0 - CAD 2D + Topografia + Quantitativos")
        self.topo_panel = TopoPanel(self.model, self.adapter, self.commands, self.viewport)
        self.tabs.addTab(self.topo_panel, "Topo")
        self.topo_panel.changed.connect(self._after_model_change)
        self.topo_panel.changed.connect(self.topo_panel.refresh_points)
        self.commands.request_topo.connect(self._show_topo)
        self.commands.request_import_points.connect(lambda: self._import_pts())
        self.commands.request_export_points.connect(lambda: self._export_pts())
        self._build_topo_toolbar()
        self._build_topo_menu()
        self.cli.log("VitaCAD Topo ativo: PT POLIG NIVEL AREA DIVAREA CURVAS PERFIL SECAO "
                     "VOLUME CURVAH CURVAV UTM HELMERT QUANT MEMORIAL QUADRO")

    def _show_topo(self, index):
        self.dock_left.show()
        self.tabs.setCurrentWidget(self.topo_panel)
        self.topo_panel.show_tab(int(index))

    def _import_pts(self):
        self._show_topo(0)
        self.topo_panel._pt_import()

    def _export_pts(self):
        self._show_topo(0)
        self.topo_panel._pt_export()

    def _build_topo_toolbar(self):
        tb = QToolBar("Topo", self)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, tb)
        for label, ic, cmd in TOPO_TOOLS:
            tb.addAction(self._action(label, lambda c=cmd: self._run(c),
                                      tip=label + " (" + cmd + ")", ic=ic))

    def _build_topo_menu(self):
        mb = self.menuBar()
        m = mb.addMenu("Topo&grafia")
        for label, ic, cmd in TOPO_TOOLS:
            m.addAction(self._action(label, lambda c=cmd: self._run(c), ic=ic))
        m.addSeparator()
        m.addAction(self._action("Importar caderneta...", lambda: self._run("IMPORTPTS"), ic="open"))
        m.addAction(self._action("Exportar pontos...", lambda: self._run("EXPORTPTS"), ic="save"))
        m.addSeparator()
        m.addAction(self._action("Painel Topo", lambda: self._show_topo(0), "Ctrl+4", ic="layers"))
        m.addAction(self._action("Sobre o modulo Topo", lambda: self.cli.log(
            "VitaCAD Topo: poligonais, nivelamento, areas/divisao, MDT/curvas, perfil/secoes, "
            "volumes, curvas H/V, UTM/Helmert, quantitativos e memorial.")))


AutoCAD2008TopoWindow = VitaCADTopoWindow
