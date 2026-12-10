"""VitaCAD - janela final: interface condensada por conjuntos, calculadora e extensoes.

Camada por cima da janela do Assistente (que ja herda de todas as fases). Nao altera as
janelas anteriores: remove os menus/barras duplicados por fase e monta um unico conjunto
por area (Topografia, Dimensor/Legal, CAD avancado, Assistente de IA, Utilitarios).
"""
from __future__ import annotations

import os

from PySide6.QtCore import QUrl, Qt
from PySide6.QtGui import QAction, QDesktopServices, QKeySequence
from PySide6.QtWidgets import (QFileDialog, QLabel, QMenu, QMessageBox, QToolBar, QToolButton)

import ui.main_window as _mw
from ui.main_window_assistant import VitaCADAssistantWindow as _Base

from core.ext_commands import CommandManagerExt
from ui import ui_groups as G
from ui.icons import icon

for _n in ("CommandManagerFase4", "CommandManagerFase3", "CommandManagerDim2",
           "CommandManagerTopo2", "CommandManagerLegal", "CommandManagerTopo", "CommandManagerEx"):
    if hasattr(_mw, _n):
        setattr(_mw, _n, CommandManagerExt)

CALC_SHORTCUT = "Ctrl+Shift+K"


class VitaCADExtWindow(_Base):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("VitaCAD 1.0")
        self._calc = None
        self._ext_menu = None
        self._build_ext_host()
        self._consolidate_ui()
        self._build_util_menu()
        self._rebuild_ext_menu()
        self.cli.log("VitaCAD: CALC = calculadora (%s) | APPLOAD = carregar extensao | "
                     "EXTLIST = extensoes carregadas." % CALC_SHORTCUT)

    # ------------------------------------------------------------ extensoes
    def _builtin_names(self):
        import importlib
        names = set()
        for mod in ("core.command_manager", "core.commands_ext", "core.survey_commands",
                    "core.legal_commands", "core.topo2_commands", "core.dimensor2_commands",
                    "core.fase3_commands", "core.fase4_commands"):
            try:
                m = importlib.import_module(mod)
            except Exception:
                continue
            for k, v in vars(m).items():
                if k.endswith("ALIASES") and isinstance(v, dict):
                    for a, b in v.items():
                        names.add(str(a).upper())
                        names.add(str(b).upper())
        for _g in G.GROUPS:
            for _t, cmds in _g["sections"]:
                names |= set(cmds)
        names |= {"CALC", "CAL", "APPLOAD", "AP", "EXTLIST", "EXTRELOAD", "IMPORTPTS", "EXPORTPTS"}
        return names

    def _build_ext_host(self):
        from core.extensions import ExtensionHost
        app_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.ext_host = ExtensionHost(
            self.model, self.state, self.cli, refresh=self._ext_refresh, manager=self.commands,
            builtin_names=self._builtin_names(), app_dir=app_dir, alert=self._ext_alert,
            hooks={"begin": lambda n: self.state.begin_command(n),
                   "end": lambda: self.state.end_command()})
        c = self.commands
        c.ext_host = self.ext_host
        c.request_calc.connect(self.show_calculator)
        c.request_appload.connect(self.appload_dialog)
        c.request_ext_list.connect(self.ext_list)
        c.request_ext_reload.connect(self.ext_reload)
        n = self.ext_host.load_startup()
        self.cli.log("Extensoes carregadas na inicializacao: %d" % n)

    def _ext_refresh(self):
        self.adapter.sync()
        self._after_model_change()

    def _ext_alert(self, msg):
        QMessageBox.information(self, "VitaCAD - extensao", str(msg))

    def appload_dialog(self):
        path, _ = QFileDialog.getOpenFileName(self, "Carregar extensao", self.ext_host.user_dir,
                                              "Extensoes Python (*.py)")
        if not path:
            return
        if self.ext_host.load_file(path):
            r = QMessageBox.question(self, "Carregar extensao",
                                     "Carregar esta extensao automaticamente a cada inicializacao?")
            if r == QMessageBox.StandardButton.Yes:
                self.ext_host.add_autoload(path)
                self.cli.log("Adicionada a inicializacao: " + path)
        self._rebuild_ext_menu()

    def ext_list(self):
        lines = self.ext_host.describe()
        if not lines:
            self.cli.log("Nenhuma extensao carregada. Pastas: " + " | ".join(self.ext_host.search_dirs()))
        for ln in lines:
            self.cli.log(ln)

    def ext_reload(self):
        n = self.ext_host.reload_all()
        self.cli.log("Extensoes recarregadas: %d" % n)
        self._rebuild_ext_menu()

    def _open_ext_folder(self):
        os.makedirs(self.ext_host.user_dir, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(self.ext_host.user_dir))

    # ------------------------------------------------------------ calculadora
    def show_calculator(self):
        from ui.calculator import CalculatorDialog
        if self._calc is None:
            self._calc = CalculatorDialog(self)
            self._calc.send_to_command.connect(self.cli.append_text_and_focus)
        self._calc.show()
        self._calc.raise_()
        self._calc.activateWindow()
        self.cli.prompt("Command:")

    # ------------------------------------------------------------ menus
    def _build_util_menu(self):
        m = QMenu("&Utilitarios", self)
        m.addAction(self._action("Calculadora cientifica (fx-82MS)", self.show_calculator,
                                 CALC_SHORTCUT, tip="Comando: CALC", ic="properties"))
        m.addSeparator()
        sub = m.addMenu("&Extensoes")
        sub.addAction(self._action("Carregar extensao... (APPLOAD)", self.appload_dialog, ic="open"))
        sub.addAction(self._action("Recarregar extensoes (EXTRELOAD)", self.ext_reload))
        sub.addAction(self._action("Listar extensoes (EXTLIST)", self.ext_list))
        sub.addAction(self._action("Abrir pasta de extensoes", self._open_ext_folder, ic="open"))
        self._ext_menu = sub.addMenu("Comandos das extensoes")
        self._insert_before_help(m)

    def _insert_before_help(self, menu):
        mb = self.menuBar()
        help_act = next((a for a in mb.actions() if a.text().replace("&", "") == "Help"), None)
        if help_act is not None:
            mb.insertMenu(help_act, menu)
        else:
            mb.addMenu(menu)

    def _rebuild_ext_menu(self):
        m = self._ext_menu
        if m is None:
            return
        m.clear()
        items = self.ext_host.menu_items()
        if not items:
            a = m.addAction("(nenhum)")
            a.setEnabled(False)
            return
        subs = {}
        for path, label, cmd, ext in items:
            parts = [p for p in path.split("/") if p and p.lower() != "extensoes"]
            cur = m
            for p in parts:
                key = (id(cur), p)
                if key not in subs:
                    subs[key] = cur.addMenu(p)
                cur = subs[key]
            cur.addAction(self._action(label, lambda c=cmd: self._run(c), tip=cmd + " [" + ext + "]"))

    # ------------------------------------------------------------ consolidacao
    def _tool_registry(self):
        from ui.main_window_dim2 import D2_TOOLS
        from ui.main_window_fase3 import F3_TOOLS
        from ui.main_window_fase4 import F4_TOOLS
        from ui.main_window_legal import LEGAL_TOOLS
        from ui.main_window_topo import TOPO_TOOLS
        from ui.main_window_topo2 import T2_TOOLS
        reg = {}
        for lst in (TOPO_TOOLS, LEGAL_TOOLS, T2_TOOLS, D2_TOOLS, F3_TOOLS, F4_TOOLS):
            for label, ic, cmd in lst:
                reg[cmd] = (label, ic)   # fases posteriores sobrescrevem as anteriores
        return reg

    def _remove_old_ui(self):
        removed = []
        for tb in list(self.findChildren(QToolBar)):
            if tb.windowTitle() in G.OLD_TOOLBARS:
                removed += tb.actions()
                self.removeToolBar(tb)
                tb.deleteLater()
        mb = self.menuBar()
        for act in list(mb.actions()):
            if act.text().replace("&", "") in G.OLD_MENUS:
                if act.menu() is not None:
                    removed += act.menu().actions()
                    act.menu().deleteLater()
                mb.removeAction(act)
        for a in removed:
            a.setShortcut(QKeySequence())
            a.deleteLater()
        gone = set(map(id, removed))
        used = set()
        for a in self.findChildren(QAction):
            if id(a) not in gone and not a.shortcut().isEmpty():
                used.add(a.shortcut().toString())
        self._used_shortcuts = used

    def _run_extra(self, cmd):
        if cmd == "@raster":
            if hasattr(self, "_raster_dialog"):
                self._raster_dialog()
        else:
            self._run(cmd)

    def _consolidate_ui(self):
        self._remove_old_ui()
        for tb in self.findChildren(QToolBar):
            self.removeToolBarBreak(tb)
        layout = G.build_layout(self._tool_registry())
        first_bar = None
        for g in layout:
            menu = QMenu(g["menu"], self)
            tb = QToolBar(g["bar"], self)
            tb.setObjectName("grp_" + g["key"])
            self.addToolBar(Qt.ToolBarArea.TopToolBarArea, tb)
            if first_bar is None:
                first_bar = tb
            lbl = QLabel(" " + g["bar"] + " ")
            lbl.setStyleSheet("color:#00D3E0;font-weight:bold;")
            tb.addWidget(lbl)
            for title, items in g["sections"]:
                sub = menu.addMenu(title)
                bmenu = QMenu(title, self)
                for cmd, label, ic in items:
                    tip = "%s (%s)" % (label, cmd)
                    sub.addAction(self._action(label, lambda c=cmd: self._run(c), tip=tip, ic=ic))
                    bmenu.addAction(self._action(label, lambda c=cmd: self._run(c), tip=tip, ic=ic))
                btn = QToolButton()
                btn.setText(title)
                btn.setIcon(icon(items[0][2]))
                btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
                btn.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
                btn.setMenu(bmenu)
                btn.setToolTip(title + ": " + ", ".join(c for c, _l, _i in items))
                tb.addWidget(btn)
            if g["extras"]:
                menu.addSeparator()
                for label, cmd, ic in g["extras"]:
                    menu.addAction(self._action(label, lambda c=cmd: self._run_extra(c), ic=ic))
            if g["panels"]:
                menu.addSeparator()
                for label, sc, meth in g["panels"]:
                    if hasattr(self, meth):
                        menu.addAction(self._action(label, lambda m=meth: getattr(self, m)(0), sc,
                                                    ic="layers"))
            self._insert_before_help(menu)
        if first_bar is not None:
            self.insertToolBarBreak(first_bar)


VitaCADFullWindow = VitaCADExtWindow
