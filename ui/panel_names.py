from __future__ import annotations
import sys
import traceback
import types
import unicodedata

CAD = "CAD Avan\u00e7ado"
TAB_NAMES = (
    ("topo_panel", "Topo", "Topografia"),
    ("legal_panel", "Legal", "Legal e Memorial"),
    ("topo2_panel", "Topo2", "Terreno e Lotes"),
    ("dim2_panel", "Legal2", "Dimensor Legal"),
    ("fase3_panel", "Fase3", "Campo e Vias"),
    ("fase4_panel", "Fase4", CAD),
    ("assistant_panel", "IA", "Assistente"),
)
HEADERS = {
    "VITACAD TOPO - FASE 2": "VITACAD - TERRENO E LOTES",
    "VITACAD DIMENSOR - FASE 2": "VITACAD - DIMENSOR LEGAL",
    "VITACAD - FASE 3": "VITACAD - CAMPO E VIAS",
    "VITACAD - FASE 4": "VITACAD - CAD AVAN\u00c7ADO",
}
PANEL_ACTIONS = {
    "Painel Topo": "Painel Topografia",
    "Painel Topo 2": "Painel Terreno e Lotes",
    "Painel Topo2": "Painel Terreno e Lotes",
    "Painel Legal": "Painel Legal e Memorial",
    "Painel Dimensor": "Painel Dimensor Legal",
    "Painel Legal2": "Painel Dimensor Legal",
    "Painel Campo / Vias": "Painel Campo e Vias",
    "Painel Fase 3": "Painel Campo e Vias",
    "Painel CAD avancado": "Painel " + CAD,
    "Painel Fase 4": "Painel " + CAD,
}
GROUP_MENU = ("cad avancado", "CAD A&van\u00e7ado")
GROUP_BAR = ("grp_cad", "CAD avancado", " " + CAD + " ")
NEW_ALIASES = (
    ("core.fase3_commands", "F3_ALIASES", "CAMPOVIAS", "PANEL"),
    ("core.fase4_commands", "F4_ALIASES", "CADAVANCADO", "PANEL"),
)
DIAG_NAME = "NOMESDIAG"


def _norm(text):
    s = unicodedata.normalize("NFKD", str(text).replace("&", ""))
    return s.encode("ascii", "ignore").decode("ascii").strip().lower()


def _qt():
    from PySide6.QtGui import QAction
    from PySide6.QtWidgets import QLabel, QToolBar
    return types.SimpleNamespace(QAction=QAction, QLabel=QLabel, QToolBar=QToolBar)


def rename_tabs(win):
    rep = []
    tabs = getattr(win, "tabs", None)
    for attr, old, new in TAB_NAMES:
        panel = getattr(win, attr, None)
        if tabs is None or panel is None:
            rep.append(("aba", attr, old, new, "AUSENTE"))
            continue
        idx = tabs.indexOf(panel)
        if idx < 0:
            rep.append(("aba", attr, old, new, "FORA_DAS_ABAS"))
            continue
        cur = tabs.tabText(idx)
        if cur == new:
            rep.append(("aba", attr, cur, new, "JA_APLICADO"))
        else:
            tabs.setTabText(idx, new)
            rep.append(("aba", attr, cur, new, "RENOMEADO"))
    return rep


def rename_headers(win, q):
    rep = []
    for attr, _old, _new in TAB_NAMES:
        panel = getattr(win, attr, None)
        if panel is None:
            continue
        for lb in panel.findChildren(q.QLabel):
            t = lb.text()
            if t in HEADERS:
                lb.setText(HEADERS[t])
                rep.append(("titulo", attr, t, HEADERS[t], "RENOMEADO"))
    return rep


def rename_actions(win, q):
    rep = []
    for act in win.findChildren(q.QAction):
        t = act.text()
        if t in PANEL_ACTIONS:
            act.setText(PANEL_ACTIONS[t])
            rep.append(("menu", "painel", t, PANEL_ACTIONS[t], "RENOMEADO"))
    return rep


def rename_group(win, q):
    rep = []
    for act in win.menuBar().actions():
        if _norm(act.text()) == GROUP_MENU[0] and act.text() != GROUP_MENU[1]:
            old = act.text()
            act.setText(GROUP_MENU[1])
            rep.append(("menu", "grupo", old, GROUP_MENU[1], "RENOMEADO"))
    tb = win.findChild(q.QToolBar, GROUP_BAR[0])
    if tb is not None:
        if tb.windowTitle() != CAD:
            old = tb.windowTitle()
            tb.setWindowTitle(CAD)
            rep.append(("barra", GROUP_BAR[0], old, CAD, "RENOMEADO"))
        for lb in tb.findChildren(q.QLabel):
            if lb.text().strip() == GROUP_BAR[1]:
                lb.setText(GROUP_BAR[2])
                rep.append(("barra", "rotulo", GROUP_BAR[1], GROUP_BAR[2], "RENOMEADO"))
    return rep


def add_aliases(tables=None):
    import importlib
    rep = []
    for mod, var, alias, target in NEW_ALIASES:
        try:
            tab = tables[(mod, var)] if tables else getattr(importlib.import_module(mod), var)
        except Exception as exc:
            rep.append(("alias", alias, "", target, "FALHA %s" % exc))
            continue
        if alias in tab:
            rep.append(("alias", alias, tab[alias], target, "JA_APLICADO"))
        else:
            tab[alias] = target
            rep.append(("alias", alias, "", target, "ADICIONADO"))
    return rep


def apply(win, tables=None):
    q = _qt()
    rep = rename_tabs(win)
    rep += rename_headers(win, q)
    rep += rename_actions(win, q)
    rep += rename_group(win, q)
    rep += add_aliases(tables)
    return rep


def report_lines(rep):
    out = ["NOMESDIAG - nomes dos paineis e menus (%d itens)" % len(rep)]
    for kind, target, old, new, status in rep:
        out.append("  %-6s %-16s %r -> %r [%s]" % (kind, target, old, new, status))
    bad = [r for r in rep if r[4] in ("AUSENTE", "FORA_DAS_ABAS") or r[4].startswith("FALHA")]
    out.append("Itens com problema: %d" % len(bad))
    return out


def _hook_diag(win):
    cm = win.commands
    if getattr(cm, "_names_diag_installed", False):
        return
    cm._names_diag_installed = True
    orig = cm.start

    def start(token, _o=orig):
        parts = (token or "").strip().split(None, 1)
        if parts and parts[0].upper() == DIAG_NAME:
            try:
                for ln in report_lines(getattr(win, "_panel_names_report", [])):
                    win.cli.log(ln)
            except Exception:
                sys.stderr.write(traceback.format_exc())
                win.cli.log("NOMESDIAG: erro, veja o console (stderr).")
            return
        _o(token)
    cm.start = start


def install(win):
    if getattr(win, "_panel_names_installed", False):
        return
    win._panel_names_installed = True
    try:
        rep = apply(win)
        win._panel_names_report = rep
        _hook_diag(win)
        done = len([r for r in rep if r[4] in ("RENOMEADO", "ADICIONADO")])
        win.cli.log("Nomes dos paineis atualizados (%d itens). NOMESDIAG mostra o detalhe." % done)
    except Exception:
        sys.stderr.write(traceback.format_exc())
        raise
