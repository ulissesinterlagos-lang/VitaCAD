"""VitaCAD LEGAL - janela que estende a existente (Topo ou base) sem edita-la.

As classes de model/commands usadas pelo construtor da janela base sao
substituidas por injecao de atributo no modulo ui.main_window. Isso evita
qualquer edicao nos arquivos ja gerados e e reversivel."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QToolBar

import ui.main_window as _mw
from ui.main_window_topo import VitaCADTopoWindow as _BaseWindow
from core.legal_commands import CommandManagerLegal
from model.cad_model_legal import CADModelLegal
from ui.legal_panels import TABS, LegalPanel

_MODEL_NAMES = ("CADModelTopo", "CADModelEx")
_CMD_NAMES = ("CommandManagerTopo", "CommandManagerEx")
_ORIG = {}
for _n in _MODEL_NAMES:
    if hasattr(_mw, _n):
        _ORIG[_n] = getattr(_mw, _n)
        setattr(_mw, _n, CADModelLegal)
for _n in _CMD_NAMES:
    if hasattr(_mw, _n):
        _ORIG[_n] = getattr(_mw, _n)
        setattr(_mw, _n, CommandManagerLegal)


LEGAL_TOOLS = [("LerMemo / Restituicao", "properties", "LERMEMO"),
               ("Fechamento", "dim", "FECHA"),
               ("Sobreposicao / Gaps", "hatch", "SOBREPOE"),
               ("Desmembramento", "offset", "DESMEM"),
               ("Laudo comparativo", "copy", "LAUDO"),
               ("SIG Cartorial", "layers", "SIG"),
               ("Memorial descritivo", "save", "MEMORIALOUT"),
               ("Roteiro perimetrico", "polyline", "ROTEIRO"),
               ("Planilha ODS (SIGEF)", "save", "ODSOUT"),
               ("KML / KMZ", "open", "KMLOUT"),
               ("Locacao / Stakeout", "move", "LOCACAO"),
               ("Transposicao de fuso", "zoom", "FUSO"),
               ("SGL local", "rect", "SGL"),
               ("Nivel. trigonometrico", "line", "NIVELTRIG"),
               ("Roteiro no comando", "trim", "PERIMAZ")]


class VitaCADLegalWindow(_BaseWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("VitaCAD 1.0 - CAD 2D + Topografia + Analise Registral")
        self.legal_panel = LegalPanel(self.model, self.adapter, self.commands, self.viewport)
        self.tabs.addTab(self.legal_panel, "Legal")
        self.legal_panel.changed.connect(self._after_model_change)
        self.legal_panel.changed.connect(self.legal_panel.refresh_sig)
        if hasattr(self.commands, "request_legal"):
            self.commands.request_legal.connect(self._show_legal)
        self._build_legal_toolbar()
        self._build_legal_menu()
        self.cli.log("VitaCAD LEGAL ativo: LERMEMO FECHA SOBREPOE DESMEM LAUDO SIG "
                     "MEMORIALOUT ROTEIRO ODSOUT KMLOUT LOCACAO FUSO SGL NIVELTRIG PERIMAZ")

    def _show_legal(self, index):
        self.dock_left.show()
        self.tabs.setCurrentWidget(self.legal_panel)
        self.legal_panel.show_tab(int(index))

    def _build_legal_toolbar(self):
        tb = QToolBar("Legal", self)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, tb)
        for label, ic, cmd in LEGAL_TOOLS:
            tb.addAction(self._action(label, lambda c=cmd: self._run(c),
                                      tip=label + " (" + cmd + ")", ic=ic))

    def _build_legal_menu(self):
        m = self.menuBar().addMenu("&Legal")
        for label, ic, cmd in LEGAL_TOOLS:
            m.addAction(self._action(label, lambda c=cmd: self._run(c), ic=ic))
        m.addSeparator()
        m.addAction(self._action("Painel Legal", lambda: self._show_legal(0), "Ctrl+5", ic="layers"))
        m.addAction(self._action("Sobre o modulo Legal", lambda: self.cli.log(
            "VitaCAD LEGAL: restituicao perimetral (LerMemo), fechamento, sobreposicao/gaps, "
            "desmembramento, laudo, SIG cartorial, ODS/KML/DOCX/PDF, locacao e geodesia.")))


AutoCAD2008LegalWindow = VitaCADLegalWindow
