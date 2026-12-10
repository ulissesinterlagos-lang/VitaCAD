"""ui/osnap_ui.py com PySide6 simulado (PySide6 real nao e exigido)."""
import ast
import builtins
import importlib
import os
import sys
import types

import pytest

from core import osnap_ops as O

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "ui", "osnap_ui.py")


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
    sys.modules.pop("ui.osnap_ui", None)
    mod = importlib.import_module("ui.osnap_ui")
    yield mod
    sys.modules.pop("ui.osnap_ui", None)


class Sig:
    def __init__(self):
        self.fns = []
        self.connect = self.fns.append


class State:
    def __init__(self):
        self.osnap, self.osnap_modes, self.changed = True, ("endpoint", "midpoint", "center", "intersection"), Sig()


class Cli:
    def __init__(self):
        self.lines = []

    def log(self, s):
        self.lines.append(s)


class Store:
    def __init__(self, d=None):
        self.d = dict(d or {})

    def get(self, k, default=None):
        return self.d.get(k, default)

    def set(self, k, v):
        self.d[k] = v


class FAct:
    def __init__(self, label):
        self.label, self.checkable, self.checked, self.fn, self.tip = label, False, False, None, ""
        self.triggered = types.SimpleNamespace(connect=lambda f: setattr(self, "fn", f))

    def setCheckable(self, v): self.checkable = v
    def setChecked(self, v): self.checked = v
    def setToolTip(self, t): self.tip = t


class FMenu:
    def __init__(self): self.items = []
    def clear(self): self.items = []
    def addSeparator(self): self.items.append("--")

    def addAction(self, label):
        a = FAct(label)
        self.items.append(a)
        return a

    def acts(self): return [i for i in self.items if i != "--"]


def make(ui, store=None):
    w = types.SimpleNamespace(state=State(), cli=Cli())
    return w, ui.OsnapController(w, store or Store())


def test_load_defaults_and_saved(ui):
    w, c = make(ui)
    c.load()
    assert w.state.osnap_modes == O.DEFAULT and w.state.osnap is True
    w, c = make(ui, Store({"snap/modes": O.dumps(("nearest", "node")), "snap/on": "false"}))
    c.load()
    assert w.state.osnap_modes == ("node", "nearest") and w.state.osnap is False


def test_set_modes_toggle_and_persist(ui):
    st = Store()
    w, c = make(ui, st)
    c.set_modes(["nearest", "endpoint", "zzz"])
    assert w.state.osnap_modes == ("endpoint", "nearest") and O.loads(st.d["snap/modes"]) == ("endpoint", "nearest")
    c.toggle_mode("tangent", True)
    assert "tangent" in w.state.osnap_modes
    c.toggle_mode("endpoint", False)
    assert "endpoint" not in w.state.osnap_modes
    w.state.osnap = False
    c.toggle_mode("center", True)
    assert w.state.osnap is True and st.d["snap/on"] == "true"
    c.set_master(False)
    assert st.d["snap/on"] == "false"


def test_menu_reflects_state_and_triggers(ui):
    w, c = make(ui)
    m = FMenu()
    c.fill_menu(m)
    acts = m.acts()
    assert acts[0].label.startswith("Snap de objeto ligado") and acts[0].checked
    modes = acts[1:1 + len(O.MODES)]
    assert [a.checked for a in modes] == [k in O.DEFAULT for k in O.KEYS]
    per = next(a for a in modes if "Perpendicular" in a.label)
    assert per.label.endswith("*") and "ultimo ponto" in per.tip
    next(a for a in modes if "Mais proximo" in a.label).fn(True)
    assert "nearest" in w.state.osnap_modes
    next(a for a in m.acts() if a.label == "Limpar todos").fn()
    assert w.state.osnap_modes == ()
    next(a for a in m.acts() if a.label == "Selecionar todos").fn()
    assert w.state.osnap_modes == O.KEYS
    acts[0].fn(False)
    assert w.state.osnap is False


def test_osmode_and_osnap_commands(ui):
    w, c = make(ui)
    c.command("OSMODE", "")
    assert "OSMODE=39" in w.cli.lines[-1]
    c.command("OSMODE", "16385")
    assert w.state.osnap is False and w.state.osnap_modes == ("endpoint",)
    c.command("OSNAP", "END MID per")
    assert w.state.osnap_modes == ("endpoint", "midpoint", "perpendicular") and w.state.osnap is True
    c.command("OSNAP", "banana")
    assert "desconhecido" in w.cli.lines[-1]
    opened = []
    c.open_dialog = lambda: opened.append(1)
    c.command("OSNAP", "")
    assert opened == [1]


def test_hit_arrow_zone(ui):
    assert ui.hit_arrow(80, 90) is True and ui.hit_arrow(10, 90) is False
    assert ui.hit_arrow(70, 90) is True and ui.hit_arrow(69, 90) is False
    assert ui.hit_arrow(30, 40) is False              # botao estreito demais: nunca abre menu sem querer


def test_arrow_filter_opens_menu_only_on_arrow(ui, monkeypatch):
    monkeypatch.setattr(ui, "QEvent", types.SimpleNamespace(Type=types.SimpleNamespace(MouseButtonPress="MP")))
    monkeypatch.setattr(ui, "Qt", types.SimpleNamespace(MouseButton=types.SimpleNamespace(LeftButton="L")))
    w, c = make(ui)
    opened = []
    c.popup_at = lambda widget: opened.append(widget)
    btn = types.SimpleNamespace(width=lambda: 90)
    f = ui._ArrowFilter.__new__(ui._ArrowFilter)
    f.ctl, f.btn = c, btn
    ev = lambda t, x, b="L": types.SimpleNamespace(type=lambda: t, button=lambda: b, position=lambda: types.SimpleNamespace(x=lambda: x))  # noqa: E731
    assert f.eventFilter(btn, ev("MP", 85)) is True and opened == [btn]
    assert f.eventFilter(btn, ev("MP", 20)) is False and len(opened) == 1       # texto: toggle normal
    assert f.eventFilter(btn, ev("MP", 85, "R")) is False and len(opened) == 1  # botao direito tratado a parte
    assert f.eventFilter(btn, ev("OTHER", 85)) is False


def test_install_wires_provider_button_menu_and_commands(ui, monkeypatch):
    cv = types.ModuleType("cad_viewport")
    cv.OSNAP_LABELS = {}
    cv.OsnapHit = lambda kind, pt, eid: ("hit", kind, eid)
    monkeypatch.setitem(sys.modules, "cad_viewport", cv)
    monkeypatch.setattr(ui, "_Store", Store)
    got, texts = {}, []
    btn = types.SimpleNamespace(setText=texts.append, setToolTip=lambda t: None, setContextMenuPolicy=lambda p: None,
                                customContextMenuRequested=Sig(), installEventFilter=lambda f: got.setdefault("flt", f))
    started = []
    w = types.SimpleNamespace(
        state=State(), cli=Cli(), model=object(),
        viewport=types.SimpleNamespace(set_osnap_provider=lambda f: got.setdefault("prov", f)),
        status=types.SimpleNamespace(buttons={"osnap": btn}),
        menuBar=lambda: types.SimpleNamespace(actions=lambda: []),
        commands=types.SimpleNamespace(start=lambda t: started.append(t)))
    ui.install(w)
    ui.install(w)
    assert callable(got["prov"]) and "flt" in got and texts == ["OSNAP \u25be"]
    assert len(btn.customContextMenuRequested.fns) == 1 and not hasattr(w.status, "insertPermanentWidget")
    assert cv.OSNAP_LABELS["tangent"] == "Tangente" and len(w.state.changed.fns) == 1
    w.commands.start("LINE")
    assert started == ["LINE"]
    w.commands.start("OSNAP END")
    assert w.state.osnap_modes == ("endpoint",) and started == ["LINE"]
    w.commands.start("osmode")
    assert "OSMODE=1" in w.cli.lines[-1]
