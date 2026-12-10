"""VitaCAD Assistente - janela final; estende a mais derivada disponivel."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QToolBar

from ui.assistant_panels import AssistantPanel

from ui.main_window_fase4 import VitaCADFase4Window as _Base

AI_TOOLS = [("Assistente", "properties", 0), ("Catalogo de ferramentas", "blocks", 1),
            ("Contexto enviado", "layers", 2), ("Modelo local", "open", 3),
            ("Regras e prompts", "save", 4), ("Auditoria", "undo", 5)]


class VitaCADAssistantWindow(_Base):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("VitaCAD 1.0 - CAD + Topografia + Legal + Assistente")
        self.assistant_panel = AssistantPanel(self.model, self.adapter, self.commands,
                                              self.viewport, self.state, self)
        self.tabs.addTab(self.assistant_panel, "IA")
        self.assistant_panel.changed.connect(self._after_model_change)
        tb = QToolBar("Assistente", self)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, tb)
        m = self.menuBar().addMenu("&Assistente")
        for label, ic, idx in AI_TOOLS:
            tb.addAction(self._action(label, lambda i=idx: self._show_ai(i),
                                      tip=label, ic=ic))
            m.addAction(self._action(label, lambda i=idx: self._show_ai(i), ic=ic))
        m.addSeparator()
        m.addAction(self._action("Painel do Assistente", lambda: self._show_ai(0),
                                 "Ctrl+I", ic="properties"))
        m.addAction(self._action("Sobre o Assistente", lambda: self.cli.log(
            "Assistente local: roteador de ferramentas. Nunca inventa numeros "
            "(procedencia obrigatoria), nunca chama ferramenta fora do catalogo.")))
        self._wrap_toolbars()
        self.cli.log("Assistente IA ativo (Ctrl+I). Sem modelo carregado opera por "
                     "regras deterministicas. Catalogo com "
                     + str(len(__import__("assistant.tools", fromlist=["TOOLS"]).TOOLS))
                     + " ferramentas.")

    def _wrap_toolbars(self):
        """Distribui as toolbars em varias linhas (evita corte por falta de largura)."""
        tbs = [t for t in self.findChildren(QToolBar)
               if self.toolBarArea(t) == Qt.ToolBarArea.TopToolBarArea]
        acc = 0
        for t in tbs:
            n = len(t.actions())
            if acc and acc + n > 30:
                self.insertToolBarBreak(t)
                acc = 0
            acc += n + 1

    def _show_ai(self, i):
        self.dock_left.show()
        self.tabs.setCurrentWidget(self.assistant_panel)
        self.assistant_panel.show_tab(int(i))


VitaCADFullWindow = VitaCADAssistantWindow
