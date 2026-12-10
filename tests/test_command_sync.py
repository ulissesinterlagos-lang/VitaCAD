import pathlib
import sys
import types

import pytest

from core import cmd_suggest as S
from core import command_sync as K
from core import help as H

ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_table_has_no_duplicate_names_and_every_row_is_complete():
    seen = {}
    for r in K.ROWS:
        for n in [r["canon"]] + r["aliases"]:
            assert n not in seen, (n, r["canon"], seen.get(n))
            seen[n] = r["canon"]
        assert r["cat"], r["canon"]
    assert len(K.ROWS) > 120


def test_catalog_adds_missing_names_and_fills_descriptions():
    base = {"MTEXT": ["T"]}
    tables = [("x.ALIASES", {"DT": "TEXT", "MT": "MTEXT"})]
    cat = K.wrap_catalog(S.build_catalog)(tables, {}, {}, hidden=(), extra={})
    names = set(cat) | {a for e in cat.values() for a in e["aliases"]}
    for n in ("VIA", "DXFCHECK", "DXFPONTOS", "DRAWORDER", "DR", "SELFILTER", "FILTRO", "HATCHTOBACK", "TEXTTOFRONT", "DDIM", "TEXT"):
        assert n in names, n
    assert cat["VIA"]["desc"].startswith("Gerador de vias")
    assert all(cat[n]["desc"] for n in ("VIA", "DXFCHECK", "DRAWORDER", "SELFILTER"))


def test_catalog_hidden_names_are_not_resurrected_and_wrapper_does_not_mutate_extra():
    extra = {"FOO": "x"}
    cat = K.wrap_catalog(S.build_catalog)([], {}, {}, hidden=("DXFNATIVE",), extra=extra)
    names = set(cat) | {a for e in cat.values() for a in e["aliases"]}
    assert "DXFNATIVE" not in names and "DXF2000" not in names and "DXFR2000" not in names and extra == {"FOO": "x"}


def test_help_resolves_aliases_adds_sections_and_keeps_unknown_message(monkeypatch):
    monkeypatch.setattr(H, "ALL_HELP", dict(H.ALL_HELP))
    g = K.wrap_help(H, H.get_help)
    # Alias "aa" resolve para "AREA" com ajuda formatada
    out = g("aa")[0]
    assert out.startswith("AREA [dialog]:")
    assert "Área e perímetro" in out
    assert "Exemplo: AREA" in out
    # Outros aliases
    assert g("li")[0].startswith("LIST [")
    assert g("FILTRO")[0].startswith("SELFILTER ")
    assert g("VIA")[0].startswith("VIA [")
    assert "GPKG [dialog]:" in g("GPKG")[0]
    assert "Gerencia GeoPackage" in g("GPKG")[0]
    orig_help = H.get_help
    g2 = K.wrap_help(H, lambda c=None: orig_help(c) if c is None else ["Comando '%s' nao encontrado." % c])
    assert "nao encontrado" in g2("XYZ123")[0]
    lst = g()
    assert "Mais ferramentas:" in lst and any(x.strip().startswith("DRAWORDER:") for x in lst)
    assert lst[:5] == H.get_help()[:5]


def test_install_updates_polygon_help_and_is_idempotent(monkeypatch):
    monkeypatch.setattr(H, "ALL_HELP", dict(H.ALL_HELP, POLYGON="POLYGON / POL - Cria poligonos regulares. (Nao implementado)"))
    monkeypatch.setattr(S, "build_catalog", S.build_catalog)
    monkeypatch.setattr(H, "get_help", H.get_help)
    win = FakeWin()
    K.install(win)
    f1, f2 = S.build_catalog, H.get_help
    K.install(win)
    assert S.build_catalog is f1 and H.get_help is f2 and "Nao implementado" not in H.ALL_HELP["POLYGON"]
    assert "SYNCDIAG" not in " ".join(win.cli.lines[:0])
    win.commands.start("SYNCDIAG")
    assert any(x.startswith("SYNCDIAG:") for x in win.cli.lines)


class Sig:
    def __init__(self):
        self.fns = []

    def connect(self, f):
        self.fns.append(f)


class Act:
    def __init__(self, text, menu=None):
        self._t, self._m, self.tip, self.triggered = text, menu, "", Sig()

    def text(self):
        return self._t

    def menu(self):
        return self._m

    def setToolTip(self, t):
        self.tip = t


class Menu:
    def __init__(self, title=""):
        self.title, self.acts = title, []

    def actions(self):
        return list(self.acts)

    def addMenu(self, title):
        m = Menu(title)
        self.acts.append(Act(title, m))
        return m

    def addAction(self, label):
        a = Act(label)
        self.acts.append(a)
        return a


class Bar(Menu):
    pass


class FakeWin:
    def __init__(self, with_menus=True):
        self.bar = Bar()
        if with_menus:
            for t in ("&Topografia", "&Dimensor / Legal", "CAD A&vancado", "&Tools"):
                self.bar.addMenu(t)
        self.ran, self.lines = [], []
        self.cli = types.SimpleNamespace(log=self.lines.append, lines=self.lines)
        self._started = []
        self.commands = types.SimpleNamespace(start=self._started.append, cancel=lambda silent=False: None)
        self._run = self.ran.append

    def menuBar(self):
        return self.bar


def test_menus_created_in_right_hosts_run_commands_and_are_not_duplicated():
    win = FakeWin()
    made = K.attach_menus(win)
    assert len(made) == len(K.MENUS)
    host = {norm: m for norm, m in ((K.norm(a.text()), a.menu()) for a in win.bar.actions())}
    titles = lambda k: [a.text() for a in host[k].actions()]
    assert "CogoPoints" in titles("topografia") and "Selecao e ordem de desenho" in titles("cad avancado") and "Diagnostico" in titles("tools")
    sub = next(a.menu() for a in host["cad avancado"].actions() if a.text() == "Selecao e ordem de desenho")
    act = sub.actions()[1]
    assert act.tip == "Comando: DRAWORDER"
    act.triggered.fns[0](False)
    assert win.ran == ["DRAWORDER"]
    assert K.attach_menus(win) == []


def test_menu_fallback_to_tools_or_new_menu_when_host_missing():
    win = FakeWin(with_menus=False)
    made = K.attach_menus(win)
    assert made and any(K.norm(a.text()) == "ferramentas" for a in win.bar.actions())


def test_every_menu_command_has_help_and_no_command_is_listed_twice():
    cmds = [c for _h, _t, items in K.MENUS for c, _l in items]
    assert len(cmds) == len(set(cmds))
    g = K.wrap_help(H, H.get_help)
    for c in cmds:
        if c != "SYNCDIAG":
            assert "nao encontrado" not in g(c)[0], c


def test_names_used_exist_in_real_sources():
    def read(rel):
        p = ROOT / rel
        return p.read_text(encoding="utf-8") if p.is_file() else None
    sug, hlp, mw = read("core/cmd_suggest.py"), read("core/help.py"), read("ui/main_window.py")
    if sug is None:
        pytest.skip("fontes reais nao encontradas")
    assert "def build_catalog(tables, registry=None, base_table=None, hidden=(), extra=None)" in sug and "def collect_from_modules" in sug
    assert "def get_help(command=None)" in hlp and "ALL_HELP" in hlp
    assert "def _run(self, name)" in mw and "menuBar()" in mw
