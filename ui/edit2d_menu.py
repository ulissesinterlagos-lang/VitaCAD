from __future__ import annotations
import importlib
import sys
import traceback
import types
import unicodedata

MENU_TITLE = "Edi\u00e7\u00e3o 2D"
GROUP_MENU = "cad avancado"
GROUP_BAR = "grp_cad"
DIAG_NAME = "EDIT2DDIAG"
COMMANDS = (
    ("Quebrar (BREAK)", "BREAK", "trim"),
    ("Chanfro (CHAMFER)", "CHAMFER", "offset"),
    ("Matriz (ARRAY)", "ARRAY", "copy"),
    ("Alongar (LENGTHEN)", "LENGTHEN", "extend"),
    ("Dividir (DIVIDE)", "DIVIDE", "line"),
    ("Medir (MEASURE)", "MEASURE", "dim"),
    ("Unir (JOIN)", "JOIN", "polyline"),
    ("Pol\u00edgono (POLYGON)", "POLYGON", "rect"),
)
MODULES = (
    ("core.break_cmd", "BREAK_NAMES", "BREAK"),
    ("core.chamfer_cmd", "CHAMFER_NAMES", "CHAMFER"),
    ("core.array_cmd", "ARRAY_NAMES", "ARRAY"),
    ("core.lengthen_cmd", "LENGTHEN_NAMES", "LENGTHEN"),
    ("core.divide_cmd", "DIVIDE_NAMES", "DIVIDE"),
    ("core.divide_cmd", "MEASURE_NAMES", "MEASURE"),
    ("core.polygon_cmd", "POLYGON_NAMES", "POLYGON"),
    ("core.join_cmd", "JOIN_NAMES", "JOIN"),
)


def _norm(text):
    s = unicodedata.normalize("NFKD", str(text).replace("&", ""))
    return s.encode("ascii", "ignore").decode("ascii").strip().lower()


def _qt():
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QMenu, QToolBar, QToolButton
    return types.SimpleNamespace(Qt=Qt, QMenu=QMenu, QToolBar=QToolBar, QToolButton=QToolButton)


def build_menu(win, q):
    menu = q.QMenu(MENU_TITLE, win)
    for label, cmd, ic in COMMANDS:
        menu.addAction(win._action(label, lambda c=cmd: win._run(c), tip="%s: comando %s" % (label, cmd), ic=ic))
    return menu


def find_group_menu(win):
    for act in win.menuBar().actions():
        if _norm(act.text()) == GROUP_MENU and act.menu() is not None:
            return act.menu()
    return None


def attach_menu(win, q):
    where = []
    group = find_group_menu(win)
    menu = build_menu(win, q)
    if group is not None:
        sep = next((a for a in group.actions() if a.isSeparator()), None)
        if sep is not None:
            group.insertMenu(sep, menu)
        else:
            group.addMenu(menu)
        where.append("menu CAD Avancado")
    else:
        win._insert_before_help(menu)
        where.append("menu proprio (grupo CAD Avancado nao encontrado)")
    tb = win.findChild(q.QToolBar, GROUP_BAR)
    if tb is not None:
        btn = q.QToolButton()
        btn.setText(MENU_TITLE)
        btn.setToolButtonStyle(q.Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        btn.setPopupMode(q.QToolButton.ToolButtonPopupMode.InstantPopup)
        btn.setMenu(build_menu(win, q))
        btn.setToolTip(MENU_TITLE + ": " + ", ".join(c for _l, c, _i in COMMANDS))
        tb.addWidget(btn)
        where.append("barra CAD Avancado")
    else:
        where.append("barra grp_cad nao encontrada")
    return menu, where


def read_catalog(sg):
    cat = sg.catalog
    return cat() if callable(cat) else cat


def diag_lines(win):
    out = ["EDIT2DDIAG - comandos de edicao 2D"]
    for mod, const, canon in MODULES:
        try:
            m = importlib.import_module(mod)
            names = sorted(getattr(m, const))
            out.append("  %-9s modulo %s: %s" % (canon, mod, ", ".join(names)))
        except Exception as exc:
            out.append("  %-9s FALHA em %s: %s" % (canon, mod, exc))
    sg = getattr(win, "cmd_suggest", None)
    cat = None
    if sg is not None:
        try:
            cat = read_catalog(sg)
        except Exception:
            sys.stderr.write(traceback.format_exc())
            out.append("  sugestao: erro ao ler o catalogo (veja stderr)")
    if cat is None:
        if sg is None:
            out.append("  sugestao: catalogo indisponivel")
    else:
        miss = [c for _l, c, _i in COMMANDS if c not in cat]
        out.append("  sugestao: %d/%d comandos no catalogo%s" % (
            len(COMMANDS) - len(miss), len(COMMANDS), "" if not miss else " (faltam: %s)" % ", ".join(miss)))
    info = getattr(win, "_edit2d_where", None)
    out.append("  menus: %s" % (", ".join(info) if info else "nao instalado"))
    return out


def _hook_diag(win):
    cm = win.commands
    if getattr(cm, "_edit2d_diag_installed", False):
        return
    cm._edit2d_diag_installed = True
    orig = cm.start

    def start(token, _o=orig):
        parts = (token or "").strip().split(None, 1)
        if parts and parts[0].upper() == DIAG_NAME:
            try:
                for ln in diag_lines(win):
                    win.cli.log(ln)
            except Exception:
                sys.stderr.write(traceback.format_exc())
                win.cli.log("EDIT2DDIAG: erro, veja o console (stderr).")
            return
        _o(token)
    cm.start = start


def install(win):
    if getattr(win, "_edit2d_menu_installed", False):
        return
    win._edit2d_menu_installed = True
    try:
        q = _qt()
        menu, where = attach_menu(win, q)
        win._edit2d_menu = menu
        win._edit2d_where = where
        _hook_diag(win)
        win.cli.log("Edicao 2D: BREAK CHAMFER ARRAY LENGTHEN DIVIDE MEASURE POLYGON JOIN no menu CAD Avancado. EDIT2DDIAG mostra o detalhe.")
    except Exception:
        sys.stderr.write(traceback.format_exc())
        raise
