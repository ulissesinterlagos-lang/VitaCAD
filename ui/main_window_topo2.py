"""VitaCAD FASE 2 TOPO - janela que estende a existente sem edita-la."""
from __future__ import annotations

import os

from PySide6.QtCore import Qt
from PySide6.QtGui import QTransform
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QFileDialog, QToolBar

import ui.main_window as _mw
from ui.main_window_legal import VitaCADLegalWindow as _BaseWindow
from core.topo2_commands import CommandManagerTopo2
from model.cad_model_topo2 import CADModelTopo2

for _n in ("CADModelLegal", "CADModelTopo", "CADModelEx"):
    if hasattr(_mw, _n):
        setattr(_mw, _n, CADModelTopo2)
for _n in ("CommandManagerLegal", "CommandManagerTopo", "CommandManagerEx"):
    if hasattr(_mw, _n):
        setattr(_mw, _n, CommandManagerTopo2)

from ui.topo2_panels import Topo2Panel

T2_TOOLS = [("Multilinha", "polyline", "MLINE"), ("Taludes", "hatch", "TALUDE"),
            ("Fillet", "arc", "FILLET"), ("Alinhar", "move", "ALIGN"),
            ("Esticar", "extend", "STRETCH"), ("Escalar", "offset", "SC"),
            ("Igualar props", "properties", "MA"), ("Breaklines", "line", "BREAKLINE"),
            ("Declividade", "hatch", "DECLIV"), ("Hipsometrico", "layers", "HIPSO"),
            ("Inundacao", "circle", "INUNDA"), ("Volume 2 MDT", "blocks", "VOL2MDT"),
            ("Plato", "rect", "PLATO"), ("Arruamento", "polyline", "ARRU"),
            ("Loteamento", "blocks", "LOTE"), ("Prancha INCRA", "save", "FOLHA"),
            ("Situacao", "zoom", "SITUACAO"), ("Raster", "open", "RASTER")]


class VitaCADTopo2Window(_BaseWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("VitaCAD 1.0 - CAD 2D + Topografia + Analise Registral")
        self._raster_items = {}
        self.topo2_panel = Topo2Panel(self.model, self.adapter, self.commands,
                                      self.viewport, self)
        self.tabs.addTab(self.topo2_panel, "Topo2")
        self.topo2_panel.changed.connect(self._after_model_change)
        if hasattr(self.commands, "request_topo2"):
            self.commands.request_topo2.connect(self._show_topo2)
        tb = QToolBar("Topo2", self)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, tb)
        m = self.menuBar().addMenu("Topo &2")
        for label, ic, cmd in T2_TOOLS:
            act = self._action(label, lambda c=cmd: self._run(c), tip=label, ic=ic)
            tb.addAction(act)
            m.addAction(self._action(label, lambda c=cmd: self._run(c), ic=ic))
        m.addSeparator()
        m.addAction(self._action("Inserir imagem georreferenciada...", self._raster_dialog, ic="open"))
        m.addAction(self._action("Painel Topo2", lambda: self._show_topo2(0), "Ctrl+6", ic="layers"))
        self.cli.log("VitaCAD TOPO2 ativo: MLINE TALUDE FILLET ALIGN STRETCH SC MA DECLIV "
                     "HIPSO INUNDA VOL2MDT PLATO ARRU LOTE FOLHA SITUACAO RASTER")

    def _show_topo2(self, i):
        self.dock_left.show()
        self.tabs.setCurrentWidget(self.topo2_panel)
        self.topo2_panel.show_tab(int(i))

    def _raster_dialog(self):
        path, _ = QFileDialog.getOpenFileName(self, "VitaCAD - Imagem", "",
                                              "Imagens (*.tif *.tiff *.jpg *.jpeg *.png *.bmp)")
        if path:
            msg = self.add_raster(path, 1.0, 0.0, 0.0, True, 0.8)
            self.cli.log(msg)
        self.viewport.setFocus()

    def add_raster(self, path, pixel=1.0, xmin=0.0, ymax=0.0, use_world=True, opacity=0.8):
        from core import raster as R
        if not os.path.isfile(path):
            return "Arquivo nao encontrado: " + path
        pm = QPixmap(path)
        if pm.isNull():
            return "Falha ao carregar imagem: " + path
        w = None
        wp = R.world_path(path)
        if use_world and os.path.isfile(wp):
            w = R.read_world(wp)
            src = "world file " + os.path.basename(wp)
        else:
            w = R.world_from_bounds(pm.width(), pm.height(), xmin, ymax, pixel)
            src = "parametros manuais"
        item = self.scene.addPixmap(pm)
        a, d, b, e, c, f = R.transform_tuple(w)
        item.setTransform(QTransform(a, d, b, e, c, f))
        item.setOpacity(max(0.05, min(1.0, float(opacity))))
        item.setZValue(-10.0)
        name = os.path.basename(path)
        old = self._raster_items.pop(name, None)
        if old is not None:
            self.scene.removeItem(old)
        self._raster_items[name] = item
        self.model.rasters[name] = {"path": path, "world": w,
                                    "ncols": pm.width(), "nrows": pm.height()}
        fp = R.footprint(w, pm.width(), pm.height())
        self.adapter.add(self.model.draw_poly_on("PRANCHA_SITUACAO", fp, True))
        self.viewport.viewport().update()
        return ("Raster " + name + " inserido (" + src + "). "
                + str(pm.width()) + "x" + str(pm.height()) + " px | pixel "
                + f"{w['A']:.4f}" + " m")


AutoCAD2008Topo2Window = VitaCADTopo2Window
