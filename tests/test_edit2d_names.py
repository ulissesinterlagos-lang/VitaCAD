import ast
import os
import sys
import types
import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
from ui import edit2d_menu as EM
from ui import panel_names as PN


def src(rel):
    with open(os.path.join(HERE, rel.replace("/", os.sep)), encoding="utf-8") as fh:
        return fh.read()


def const(rel, name):
    for n in ast.parse(src(rel)).body:
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in n.targets):
            return ast.literal_eval(n.value)
    raise AssertionError("sem %s em %s" % (name, rel))


def test_command_module_names_are_real():
    for mod, name, canon in EM.MODULES:
        rel = mod.replace(".", "/") + ".py"
        assert canon in const(rel, name), (rel, name)
        assert "def install(win" in src(rel), rel


def test_catalog_extra_lists_all_commands_and_diag():
    from core import cmd_suggest as S
    from core import cmd_catalog_extra as E
    for mod, name, canon in EM.MODULES:
        for alias in const(mod.replace(".", "/") + ".py", name):
            assert alias in E.EXTRA_COMMANDS, alias
    assert "EDIT2DDIAG" in E.EXTRA_COMMANDS and "NOMESDIAG" in E.EXTRA_COMMANDS
    assert "CAMPOVIAS" in E.EXTRA_COMMANDS and "CADAVANCADO" in E.EXTRA_COMMANDS
    assert all(S.NAME_RE.match(k) for k in E.EXTRA_COMMANDS)
    cat = S.build_catalog([], {}, {}, extra=E.EXTRA_COMMANDS)
    assert all(c in cat for _l, c, _i in EM.COMMANDS)


def test_tab_attrs_and_old_texts_exist_in_window_sources():
    files = {"topo_panel": "ui/main_window_topo.py", "legal_panel": "ui/main_window_legal.py",
             "topo2_panel": "ui/main_window_topo2.py", "dim2_panel": "ui/main_window_dim2.py",
             "fase3_panel": "ui/main_window_fase3.py", "fase4_panel": "ui/main_window_fase4.py",
             "assistant_panel": "ui/main_window_assistant.py"}
    for attr, old, new in PN.TAB_NAMES:
        assert 'addTab(self.%s, "%s")' % (attr, old) in src(files[attr]), attr


def test_header_and_action_texts_exist_in_sources():
    panels = [src("ui/%s.py" % n) for n in ("topo2_panels", "dimensor2_panels", "fase3_panels", "fase4_panels")]
    for old in PN.HEADERS:
        assert any('QLabel("%s")' % old in s for s in panels), old
    pool = src("ui/ui_groups.py") + "".join(src("ui/main_window_%s.py" % n) for n in
                                           ("topo", "topo2", "legal", "dim2", "fase3", "fase4"))
    for old in PN.PANEL_ACTIONS:
        assert '"%s"' % old in pool, old


def test_group_menu_bar_and_aliases_exist():
    g = src("ui/ui_groups.py")
    assert '"menu": "CAD A&vancado"' in g and '"key": "cad"' in g
    assert 'tb.setObjectName("grp_" + g["key"])' in src("ui/main_window_ext.py")
    assert '"bar": "CAD avancado"' in g
    for mod, var, alias, target in PN.NEW_ALIASES:
        d = const(mod.replace(".", "/") + ".py", var)
        assert d["FASE3" if var == "F3_ALIASES" else "FASE4"] == target


def test_main_installs_new_modules_before_show():
    m = src("main.py")
    a, b, c = m.index("edit2d_menu.install(win)"), m.index("panel_names.install(win)"), m.index("win.show()")
    assert m.index("join_cmd.install(win)") < a < b < c


class FakeLabel:
    def __init__(self, t):
        self.t = t
    def text(self):
        return self.t
    def setText(self, t):
        self.t = t


class FakePanel:
    def __init__(self, *labels):
        self.labels = [FakeLabel(x) for x in labels]
    def findChildren(self, cls):
        return self.labels if cls is FakeLabel else []


class FakeTabs:
    def __init__(self, panels, texts):
        self.panels, self.texts = panels, dict(texts)
    def indexOf(self, p):
        return self.panels.index(p) if p in self.panels else -1
    def tabText(self, i):
        return self.texts[i]
    def setTabText(self, i, t):
        self.texts[i] = t


class FakeAction:
    def __init__(self, t, menu=None, sep=False):
        self.t, self._menu, self._sep = t, menu, sep
    def text(self):
        return self.t
    def setText(self, t):
        self.t = t
    def menu(self):
        return self._menu
    def isSeparator(self):
        return self._sep


class FakeToolbar:
    def __init__(self, title, labels=()):
        self.title, self.labels, self.widgets = title, [FakeLabel(x) for x in labels], []
    def windowTitle(self):
        return self.title
    def setWindowTitle(self, t):
        self.title = t
    def findChildren(self, cls):
        return self.labels if cls is FakeLabel else []
    def addWidget(self, w):
        self.widgets.append(w)


class FakeMenu:
    def __init__(self, title="", parent=None):
        self.title, self.items = title, []
    def addAction(self, a):
        self.items.append(a)
    def actions(self):
        return list(self.items)
    def insertMenu(self, before, menu):
        self.items.insert(self.items.index(before), FakeAction(menu.title, menu))
    def addMenu(self, menu):
        self.items.append(FakeAction(menu.title, menu))


class FakeButton:
    class ToolButtonPopupMode:
        InstantPopup = 1
    def __init__(self):
        self.menu = None
    def setText(self, t): self.text = t
    def setToolButtonStyle(self, s): pass
    def setPopupMode(self, m): pass
    def setMenu(self, m): self.menu = m
    def setToolTip(self, t): pass


QT = types.SimpleNamespace(
    Qt=types.SimpleNamespace(ToolButtonStyle=types.SimpleNamespace(ToolButtonTextBesideIcon=1)),
    QMenu=FakeMenu, QToolBar=FakeToolbar, QToolButton=FakeButton, QLabel=FakeLabel, QAction=FakeAction)


class FakeWin:
    def __init__(self, with_group=True):
        self.p = {a: FakePanel("VITACAD - FASE 3", "VITACAD - FASE 4", "outro") for a, _o, _n in PN.TAB_NAMES}
        order = list(self.p.values())
        self.tabs = FakeTabs(order, {i: o for i, (_a, o, _n) in enumerate(PN.TAB_NAMES)})
        for a, panel in self.p.items():
            setattr(self, a, panel)
        self.group = FakeMenu("CAD A&vancado")
        self.group.items = [FakeAction("Edicao"), FakeAction("", sep=True), FakeAction("Painel CAD avancado")]
        self.acts = [self.group.items[2], FakeAction("Painel Topo 2"), FakeAction("Outro")]
        self.bar = FakeToolbar("CAD avancado", [" CAD avancado "])
        self.mb = [FakeAction("CAD A&vancado", self.group)] if with_group else []
        self.logs, self.ran, self.started, self.helpmenus = [], [], [], []
        self.cli = types.SimpleNamespace(log=self.logs.append)
        self.commands = types.SimpleNamespace(start=self.started.append)
    def menuBar(self):
        return types.SimpleNamespace(actions=lambda: self.mb)
    def findChildren(self, cls):
        return self.acts if cls is FakeAction else []
    def findChild(self, cls, name):
        return self.bar if (cls is FakeToolbar and name == "grp_cad") else None
    def _action(self, label, slot, tip=None, ic=None):
        return FakeAction(label)
    def _run(self, c):
        self.ran.append(c)
    def _insert_before_help(self, m):
        self.helpmenus.append(m)


@pytest.fixture
def patched(monkeypatch):
    monkeypatch.setattr(PN, "_qt", lambda: QT)
    monkeypatch.setattr(EM, "_qt", lambda: QT)
    return QT


def tables():
    return {("core.fase3_commands", "F3_ALIASES"): {"FASE3": "PANEL"},
            ("core.fase4_commands", "F4_ALIASES"): {"FASE4": "PANEL"}}


def test_panel_names_apply_and_idempotent(patched):
    w = FakeWin()
    t = tables()
    rep = PN.apply(w, t)
    assert [w.tabs.texts[i] for i in range(len(PN.TAB_NAMES))] == [n for _a, _o, n in PN.TAB_NAMES]
    assert w.p["fase3_panel"].labels[0].t == "VITACAD - CAMPO E VIAS" and w.p["fase3_panel"].labels[2].t == "outro"
    assert w.acts[0].t == "Painel CAD Avan\u00e7ado" and w.acts[1].t == "Painel Terreno e Lotes" and w.acts[2].t == "Outro"
    assert w.mb[0].t == "CAD A&van\u00e7ado" and w.bar.title == PN.CAD and w.bar.labels[0].t.strip() == PN.CAD
    assert t[("core.fase3_commands", "F3_ALIASES")]["CAMPOVIAS"] == "PANEL"
    assert t[("core.fase4_commands", "F4_ALIASES")]["CADAVANCADO"] == "PANEL"
    again = PN.apply(w, t)
    assert not [r for r in again if r[4] in ("RENOMEADO", "ADICIONADO")]
    assert any(r[4] == "RENOMEADO" for r in rep)


def test_panel_names_reports_missing_panel(patched):
    w = FakeWin()
    del w.fase3_panel
    rep = PN.rename_tabs(w)
    assert [r for r in rep if r[1] == "fase3_panel"][0][4] == "AUSENTE"
    assert any("Itens com problema: 1" in ln for ln in PN.report_lines(rep))


def test_panel_names_install_and_diag_command(patched, monkeypatch):
    w = FakeWin()
    monkeypatch.setattr(PN, "add_aliases", lambda tables=None: [])
    PN.install(w)
    PN.install(w)
    assert w.logs and "NOMESDIAG" in w.logs[0]
    w.commands.start("nomesdiag")
    assert any("Topografia" in ln for ln in w.logs) and not w.started
    w.commands.start("LINE")
    assert w.started == ["LINE"]


def test_edit2d_menu_inserted_before_first_separator(patched):
    w = FakeWin()
    EM.install(w)
    EM.install(w)
    kinds = [a.t for a in w.group.items]
    assert kinds.count(EM.MENU_TITLE) == 1 and kinds.index(EM.MENU_TITLE) == 1
    sub = [a for a in w.group.items if a.t == EM.MENU_TITLE][0].menu()
    assert len(sub.items) == len(EM.COMMANDS)
    assert len(w.bar.widgets) == 1 and len(w.bar.widgets[0].menu.items) == len(EM.COMMANDS)
    assert "menu CAD Avancado" in w._edit2d_where and "barra CAD Avancado" in w._edit2d_where


def test_edit2d_menu_falls_back_without_group(patched):
    w = FakeWin(with_group=False)
    w.bar = None
    w.findChild = lambda cls, name: None
    EM.install(w)
    assert len(w.helpmenus) == 1 and any("nao encontrada" in x for x in w._edit2d_where)


def test_edit2d_diag_runs_and_passes_other_commands(patched):
    w = FakeWin()
    EM.install(w)
    w.cmd_suggest = types.SimpleNamespace(catalog={"BREAK": 1})
    w.commands.start("EDIT2DDIAG")
    txt = "\n".join(w.logs)
    assert "1/8" in txt and "faltam" in txt and "BREAK" in txt
    w.commands.start("JOIN")
    assert w.started == ["JOIN"]


def test_edit2d_commands_dispatch_through_run(patched):
    w = FakeWin()
    seen = []
    w._action = lambda label, slot, tip=None, ic=None: (seen.append(slot), FakeAction(label))[1]
    EM.build_menu(w, QT)
    for s in seen:
        s()
    assert w.ran == [c for _l, c, _i in EM.COMMANDS]
