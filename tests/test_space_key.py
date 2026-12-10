import ast
import builtins
import importlib
import os
import sys
import types

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "ui", "space_key.py")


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
    def __init__(self, *a, **k): pass
    def __getattr__(self, name): return _Any()
    def __call__(self, *a, **k): return _Any()
    def __iter__(self): return iter(())
    def __bool__(self): return True
    def __or__(self, o): return _Any()
    __ror__ = __or__


def _stub(name):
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
        monkeypatch.setitem(sys.modules, n, _stub(n))
    sys.modules.pop("ui.space_key", None)
    mod = importlib.import_module("ui.space_key")
    monkeypatch.setattr(mod, "QEvent", types.SimpleNamespace(Type=types.SimpleNamespace(KeyPress="KP")))
    monkeypatch.setattr(mod, "Qt", types.SimpleNamespace(Key=types.SimpleNamespace(Key_Space="SP"),
                                                         KeyboardModifier=types.SimpleNamespace(ControlModifier=1, ShiftModifier=2)))
    yield mod
    sys.modules.pop("ui.space_key", None)


class Sig:
    def __init__(self): self.fns = []
    def connect(self, f): self.fns.append(f)
    def emit(self, *a):
        for f in list(self.fns): f(*a)


class Inp:
    def __init__(self): self._t, self.filters, self.space_pressed = "", [], Sig()
    def text(self): return self._t
    def insert(self, s): self._t += s
    def installEventFilter(self, f): self.filters.append(f)


class Cli:
    def __init__(self):
        self.input, self.lines, self.submitted = Inp(), [], []
        self.repeat_last_requested = Sig()
        self.repeat_last_requested.connect(lambda: self.submitted.append("REPEAT"))
        self.input.space_pressed.connect(lambda: self.submitted.append("OLD-HANDLER"))    # nunca deve ser chamado

    def log(self, s): self.lines.append(s)

    def _submit(self):
        self.submitted.append(self.input._t)
        self.input._t = ""


class Store:
    def __init__(self, d=None): self.d = dict(d or {})
    def get(self, k, default=None): return self.d.get(k, default)
    def set(self, k, v): self.d[k] = v


class Act:
    def __init__(self, text):
        self._t, self.checked, self.toggled_fns, self.blocked = text, False, [], False
        self.toggled = types.SimpleNamespace(connect=self.toggled_fns.append, disconnect=lambda: self.toggled_fns.clear())
    def text(self): return self._t
    def setCheckable(self, v): pass
    def blockSignals(self, v): self.blocked = v
    def setChecked(self, v):
        self.checked = v
        if not self.blocked:
            for f in list(self.toggled_fns): f(v)


def make(ui, store=None, menu=True):
    cli = Cli()
    cm = types.SimpleNamespace(_cmd=None, _pe=None, started=[], cancel=lambda silent=False: None)
    cm.start = lambda t: cm.started.append(t)
    legacy = Act("Espaco = Enter na linha de comando (estilo AutoCAD)")
    legacy.toggled_fns.append(lambda f: cli.submitted.append("LEGACY-TOGGLE"))
    other = Act("Listar entidades (LIST)")
    dados = types.SimpleNamespace(actions=lambda: [other, legacy])
    win = types.SimpleNamespace(cli=cli, commands=cm, legacy=legacy,
                                menuBar=lambda: types.SimpleNamespace(actions=lambda: (
                                    [types.SimpleNamespace(menu=lambda: dados)] if menu else [])))
    ui.install(win, store or Store(), hook_delay_ms=None)
    return win


def key(win, mods=0, auto=False, k="SP"):
    ev = types.SimpleNamespace(type=lambda: "KP", key=lambda: k, modifiers=lambda: mods, isAutoRepeat=lambda: auto)
    return win.space_key.eventFilter(win.cli.input, ev)


def press(win, text, **kw):
    win.cli.input._t = text
    assert key(win, **kw) is True
    return win.cli.input._t


def test_install_uses_event_filter_only_and_is_idempotent(ui):
    win = make(ui)
    assert win.cli.input.filters == [win.space_key]
    ui.install(win, Store(), hook_delay_ms=None)
    assert win.cli.input.filters == [win.space_key] and win.cli.input.space_pressed.fns       # sinais nao foram tocados
    win.cli.input.space_pressed.fns.clear()                                                    # (se houvesse handler, nunca dispara)


def test_space_behaviours(ui):
    win = make(ui)
    assert press(win, "MULTIPLE") == "MULTIPLE " and win.cli.submitted == []
    assert press(win, "MULTIPLE DIST") == "MULTIPLE DIST " and win.cli.submitted == []
    assert press(win, "L") == "" and win.cli.submitted == ["L"]
    press(win, "")
    assert win.cli.submitted[-1] == "REPEAT"
    win.commands._cmd = "TEXT"
    assert press(win, "ola") == "ola "
    win.commands._cmd = "PEDIT"
    win.commands._pe = types.SimpleNamespace(stage="join")
    assert press(win, "T") == "T "
    win.commands._pe = types.SimpleNamespace(stage="options")
    assert press(win, "J") == "" and win.cli.submitted[-1] == "J"
    assert "OLD-HANDLER" not in win.cli.submitted


def test_ctrl_shift_and_autorepeat(ui):
    win = make(ui)
    assert press(win, "L", mods=1) == "L " and press(win, "L ", mods=2) == "L  "
    assert win.cli.submitted == []
    assert press(win, "MULTIPLE", auto=True) == "MULTIPLE "                      # segurar espaco insere espacos
    assert press(win, "L", auto=True) == "L" and win.cli.submitted == []          # auto-repeat nunca envia nem repete
    assert press(win, "", auto=True) == "" and win.cli.submitted == []
    assert key(win, k="X") is False
    assert win.space_key.eventFilter(None, types.SimpleNamespace(type=lambda: "OTHER")) is False


def test_modes_command_persistence_and_legacy_key(ui):
    st = Store({"cli/space_enter": True})                                         # valor antigo preso em Enter
    win = make(ui, st)
    assert win.space_key.mode == "smart" and st.d["cli/space_enter"] is False and "cli/space_mode" not in st.d
    win.commands.start("ESPACO TEXTO")
    assert win.space_key.mode == "texto" and st.d["cli/space_mode"] == "texto" and "TEXTO" in win.cli.lines[-1]
    assert press(win, "L") == "L "
    win.commands.start("espaco enter")
    assert st.d["cli/space_enter"] is True and press(win, "MULTIPLE") == "" and win.cli.submitted[-1] == "MULTIPLE"
    win.commands.start("ESPACO")
    assert "modo ENTER" in win.cli.lines[-1]
    win.commands.start("ESPACO banana")
    assert win.space_key.mode == "enter"
    win.commands.start("LINE")
    assert win.commands.started == ["LINE"]
    assert make(ui, Store({"cli/space_mode": "texto"})).space_key.mode == "texto"


def test_menu_hook_controls_mode_and_replaces_old_handler(ui):
    st = Store()
    win = make(ui, st)
    assert win.space_key.hook_menu() is True and win.legacy.checked is False
    assert len(win.legacy.toggled_fns) == 1                                       # handler antigo (list_ui) removido
    win.legacy.setChecked(True)
    assert win.space_key.mode == "enter" and st.d["cli/space_mode"] == "enter" and st.d["cli/space_enter"] is True
    assert "LEGACY-TOGGLE" not in win.cli.submitted
    win.legacy.setChecked(False)
    assert win.space_key.mode == "smart"
    win.commands.start("ESPACO TEXTO")
    assert win.legacy.checked is False
    win.commands.start("ESPACO ENTER")
    assert win.legacy.checked is True and win.space_key.mode == "enter"
    assert make(ui, menu=False).space_key.hook_menu() is False
