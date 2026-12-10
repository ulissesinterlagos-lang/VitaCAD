"""ui/preview_ui.py com PySide6 simulado."""
import ast
import builtins
import importlib
import os
import sys
import types

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "ui", "preview_ui.py")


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
    sys.modules.pop("ui.preview_ui", None)
    mod = importlib.import_module("ui.preview_ui")
    mod.QPointF = P
    yield mod
    sys.modules.pop("ui.preview_ui", None)


class P:
    def __init__(self, x, y): self._x, self._y = x, y
    def x(self): return self._x
    def y(self): return self._y


class Cli:
    def __init__(self): self.lines = []
    def log(self, s): self.lines.append(s)


class Painter:
    def __init__(self): self.calls = []

    def __getattr__(self, name):
        def f(*a, **k):
            self.calls.append(name)
            return types.SimpleNamespace(horizontalAdvance=lambda t: 40, height=lambda: 12)
        return f


class Vp:
    def __init__(self): self.updates = 0
    def update(self): self.updates += 1


class View:
    def __init__(self):
        self.cursor_scene_pos, self.zoom_level, self._is_panning = P(5, 5), 2.0, False
        self.vp, self.foreground_hook = Vp(), None
    def viewport(self): return self.vp
    def _to_view(self, pt): return pt


class CM:
    def __init__(self):
        self._cmd, self._step, self._pts = None, 0, []
        self.old_updates = self.old_clears = 0
        self.started = []

    def _update_preview(self): self.old_updates += 1
    def _clear_preview(self): self.old_clears += 1
    def start(self, t): self.started.append(t)


def make(ui):
    w = types.SimpleNamespace(viewport=View(), commands=CM(), cli=Cli(), state=types.SimpleNamespace(base_point=None))
    ui.install(w)
    return w


def test_install_wires_hook_and_is_idempotent(ui):
    w = make(ui)
    first = w.commands._update_preview
    ui.install(w)
    assert w.commands._update_preview is first and w.viewport.foreground_hook == w.ghost.paint


def test_line_ghost_computed_and_repaint_only_on_change(ui):
    w = make(ui)
    cm = w.commands
    cm._cmd, cm._step, cm._pts = "LINE", 1, [P(0, 0)]
    cm._update_preview()
    assert w.ghost.prims == [("line", (0.0, 0.0), (5.0, 5.0), "rubber")] and w.viewport.vp.updates == 1
    assert cm.old_updates == 0                                   # nao usa o fantasma antigo (itens na cena)
    cm._update_preview()
    assert w.viewport.vp.updates == 1                            # mesma forma: nao repinta
    w.viewport.cursor_scene_pos = P(6, 5)
    cm._update_preview()
    assert w.viewport.vp.updates == 2


def test_unhandled_command_uses_old_preview(ui):
    w = make(ui)
    cm = w.commands
    cm._cmd, cm._step, cm._pts = "DIMLINEAR", 2, [P(0, 0), P(1, 1)]
    cm._update_preview()
    assert cm.old_updates == 1 and w.ghost.prims == []


def test_no_command_clears(ui):
    w = make(ui)
    cm = w.commands
    cm._cmd, cm._step, cm._pts = "DIST", 1, [P(0, 0)]
    cm._update_preview()
    assert w.ghost.prims and "d = " in w.ghost.prims[1][2]
    cm._cmd = None
    cm._clear_preview()
    assert w.ghost.prims == [] and cm.old_clears >= 1
    cm._update_preview()
    assert w.ghost.prims == []


def test_move_uses_state_base_point(ui):
    w = make(ui)
    w.state.base_point = P(1, 1)
    cm = w.commands
    cm._cmd, cm._step, cm._pts = "MOVE", 2, []
    cm._update_preview()
    assert w.ghost.prims[0][1] == (1.0, 1.0)


def test_toggle_command_and_old_fallback(ui):
    w = make(ui)
    cm = w.commands
    cm.start("LINE")
    assert cm.started == ["LINE"]
    cm.start("FANTASMA OFF")
    assert w.ghost.enabled is False and "OFF" in w.cli.lines[-1] and cm.started == ["LINE"]
    cm._cmd, cm._step, cm._pts = "LINE", 1, [P(0, 0)]
    cm._update_preview()
    assert cm.old_updates == 1 and w.ghost.prims == []
    cm.start("ghost on")
    assert w.ghost.enabled is True


def test_paint_draws_each_primitive_and_skips_when_panning(ui):
    w = make(ui)
    g = w.ghost
    g.prims = [("line", (0, 0), (1, 1), "rubber"), ("poly", [(0, 0), (1, 0), (1, 1)], "fixed"),
               ("rect", (0, 0), (2, 2), "rubber"), ("circle", (0, 0), 5.0, "rubber"), ("label", (1, 1), "oi")]
    p = Painter()
    g.paint(p)
    for name in ("drawLine", "drawPolyline", "drawRect", "drawEllipse", "drawText"):
        assert name in p.calls
    assert p.calls.count("save") == p.calls.count("restore") == 1
    w.viewport._is_panning = True
    p2 = Painter()
    g.paint(p2)
    assert p2.calls == []
    w.viewport._is_panning = False
    g.prims = [("circle", (0, 0), 1e9, "rubber")]
    p3 = Painter()
    g.paint(p3)
    assert "drawEllipse" not in p3.calls                          # raio absurdo em pixels e ignorado


def test_signature_cheap_for_long_polyline(ui):
    big = [("poly", [(i, i) for i in range(50000)], "fixed"), ("line", (0, 0), (1, 1), "rubber")]
    sig = ui.GhostOverlay.signature(big)
    assert sig[0] == ("poly", 50000, (0, 0), (49999, 49999), "fixed")
