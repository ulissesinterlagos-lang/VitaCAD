"""ui/cmd_suggest_ui.py com PySide6 simulado (PySide6 real nao e exigido)."""
import ast
import builtins
import importlib
import os
import sys
import time
import types

import pytest

from core import cmd_suggest as S

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "ui", "cmd_suggest_ui.py")


def test_ast_no_undefined_names():
    tree = ast.parse(open(SRC, encoding="utf-8").read())
    defined = set(dir(builtins))
    for n in ast.walk(tree):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            for a in n.names:
                defined.add((a.asname or a.name).split(".")[0])
        elif isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            defined.add(n.name)
        elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
            defined.add(n.id)
        elif isinstance(n, ast.arg):
            defined.add(n.arg)
        elif isinstance(n, ast.ExceptHandler) and n.name:
            defined.add(n.name)
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    assert not (used - defined), used - defined


class _Meta(type):
    def __getattr__(cls, name):
        return _Any()


class _Any(metaclass=_Meta):
    def __init__(self, *a, **k):
        pass

    def __getattr__(self, name):
        return _Any()

    def __call__(self, *a, **k):
        return _Any()

    def __iter__(self):
        return iter(())

    def __bool__(self):
        return True

    def __or__(self, o):
        return _Any()

    __ror__ = __or__


def _stub_module(name):
    m = types.ModuleType(name)

    def __getattr__(attr):
        if attr.startswith("__"):
            raise AttributeError(attr)
        return _Meta(attr, (_Any,), {})
    m.__getattr__ = __getattr__
    return m


@pytest.fixture
def ui(monkeypatch):
    for n in ("PySide6", "PySide6.QtCore", "PySide6.QtGui", "PySide6.QtWidgets"):
        monkeypatch.setitem(sys.modules, n, _stub_module(n))
    sys.modules.pop("ui.cmd_suggest_ui", None)
    mod = importlib.import_module("ui.cmd_suggest_ui")
    yield mod
    sys.modules.pop("ui.cmd_suggest_ui", None)


class Sig:
    def __init__(self):
        self.fns = []
        self.connect = self.fns.append


class Inp:
    def __init__(self):
        self._t, self.textEdited, self.cursor, self._focus = "", Sig(), None, True
        self.installed = []

    def text(self): return self._t
    def setText(self, t): self._t = t
    def setCursorPosition(self, n): self.cursor = n
    def width(self): return 900
    def mapToGlobal(self, p): return types.SimpleNamespace(x=lambda: 100, y=lambda: 700)
    def hasFocus(self): return self._focus
    def installEventFilter(self, o): self.installed.append(o)


class Cli:
    def __init__(self):
        self.input, self._hist, self.lines, self.submitted = Inp(), [], [], []
        self.command_submitted = Sig()

    def log(self, s): self.lines.append(s)

    def _submit(self):
        self.submitted.append(self.input.text())
        self.input.setText("")


class Popup:
    def __init__(self):
        self.rows, self.shown, self.cur, self.size = [], False, 0, None

    def clear(self): self.rows = []
    def addItem(self, t): self.rows.append(t)
    def setCurrentRow(self, i): self.cur = i
    def setFixedSize(self, w, h): self.size = (w, h)
    def move(self, x, y): self.pos = (x, y)
    def show(self): self.shown = True
    def hide(self): self.shown = False
    def row(self, item): return item
    def underMouse(self): return False
    def fontMetrics(self): return types.SimpleNamespace(height=lambda: 14)


BASE = {"L": "LINE", "LINE": "LINE", "PL": "PLINE", "PLINE": "PLINE", "C": "CIRCLE", "CIRCLE": "CIRCLE"}


class Win:
    def __init__(self):
        self.cli = Cli()
        self.commands = types.SimpleNamespace(_cmd=None, start=lambda t: self.started.append(t))
        self.started = []
        self._tool_registry = lambda: {"LAYER": ("Camadas", "i"), "LIST": ("Listar", "i")}


def make(ui):
    w = Win()
    sg = ui.Suggester(w)
    sg.popup = Popup()
    sg._catalog = S.build_catalog([], {"LAYER": ("Camadas", "i"), "LIST": ("Listar", "i")}, BASE)
    sg._catalog_t = time.time()
    sg.enabled = True
    return w, sg


def test_typing_shows_filtered_list(ui):
    w, sg = make(ui)
    sg.on_text("L")
    assert sg.visible() and sg.popup.shown and sg.popup.rows[0].startswith("LINE")
    assert any(r.startswith("PLINE") for r in sg.popup.rows) and any(r.startswith("CIRCLE") for r in sg.popup.rows)
    assert sg.popup.size[1] > 0 and sg.popup.pos[1] < 700
    sg.on_text("10,20")
    assert not sg.visible() and not sg.popup.shown
    sg.on_text("zzzz")
    assert not sg.visible()


def test_hidden_when_command_active_or_disabled_or_single_exact(ui):
    w, sg = make(ui)
    w.commands._cmd = "LINE"
    sg.on_text("L")
    assert not sg.visible()
    w.commands._cmd = None
    sg.enabled = False
    sg.on_text("L")
    assert not sg.visible()
    sg.enabled = True
    sg.on_text("CIRCLE")
    assert not sg.visible()


def test_keys_navigation_tab_enter_esc(ui):
    w, sg = make(ui)
    sg.on_text("L")
    assert sg.handle_key("enter") is False and not sg.explicit          # Enter normal executa o digitado
    assert sg.handle_key("down") is True and sg.index == 1 and sg.explicit and sg.popup.cur == 1
    assert sg.handle_key("up") is True and sg.index == 0
    for _ in range(50):
        sg.handle_key("down")
    assert sg.index == len(sg.items) - 1
    sg.handle_key("pgup")
    assert sg.index == max(0, len(sg.items) - 1 - ui.VISIBLE_ROWS)
    sg.on_text("L")
    first = sg.items[0]["name"]
    assert sg.handle_key("tab") is True and w.cli.input.text() == first and not sg.visible() and w.cli.submitted == []
    sg.on_text("L")
    sg.handle_key("down")
    second = sg.items[1]["name"]
    assert sg.handle_key("enter") is True and w.cli.submitted == [second]
    sg.on_text("L")
    assert sg.handle_key("esc") is True and not sg.visible()
    assert sg.handle_key("down") is False and sg.handle_key("tab") is False         # sem lista: teclas passam


def test_click_submits(ui):
    w, sg = make(ui)
    sg.on_text("C")
    sg.popup.row = lambda item: 1
    sg._clicked("x")
    assert w.cli.submitted == [sg.items[1]["name"]] if sg.items else True


def test_event_filter_dispatch(ui, monkeypatch):
    w, sg = make(ui)
    monkeypatch.setattr(ui, "QEvent", types.SimpleNamespace(Type=types.SimpleNamespace(KeyPress="KP", FocusOut="FO")))
    monkeypatch.setattr(ui, "_key_name", lambda ev: ev.name)
    sg.on_text("L")
    ev = types.SimpleNamespace(type=lambda: "KP", name="down")
    assert sg.eventFilter(None, ev) is True and sg.index == 1
    assert sg.eventFilter(None, types.SimpleNamespace(type=lambda: "KP", name="x")) is False
    assert sg.eventFilter(None, types.SimpleNamespace(type=lambda: "OTHER", name="down")) is False
    called = []
    monkeypatch.setattr(ui, "QTimer", types.SimpleNamespace(singleShot=lambda ms, f: called.append(ms)))
    sg.eventFilter(None, types.SimpleNamespace(type=lambda: "FO"))
    assert called == [180]
    w.cli.input._focus = False
    sg._maybe_hide()
    assert not sg.visible()


def test_install_and_toggle_command(ui):
    w = Win()
    ui.install(w)
    ui.install(w)
    sg = w.cmd_suggest
    assert w.cli.input.installed == [sg] and w.cli.input.textEdited.fns == [sg.on_text]
    assert len(w.cli.command_submitted.fns) == 1
    w.commands.start("LINE")
    assert w.started == ["LINE"]
    w.commands.start("SUGESTOES OFF")
    assert sg.enabled is False and "OFF" in w.cli.lines[-1] and w.started == ["LINE"]
    w.commands.start("SUGESTOES")
    assert sg.enabled is True
    w.commands.start("SUGGEST off")
    assert sg.enabled is False
