"""Mapa vivo - ui/live_basemap_ui.py com PySide6 simulado (PySide6 real nao e exigido)."""
import ast
import builtins
import importlib
import os
import sys
import types

import pytest

from core import basemaps as B
from core import live_basemap as L
from core import tiles as T
from model import geodesy

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "ui", "live_basemap_ui.py")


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


def _stub_module(name):
    m = types.ModuleType(name)

    def __getattr__(attr):
        if attr.startswith("__"):
            raise AttributeError(attr)
        return _Meta(attr, (_Any,), {})
    m.__getattr__ = __getattr__
    return m


@pytest.fixture
def lm_mod(monkeypatch, tmp_path):
    for n in ("PySide6", "PySide6.QtCore", "PySide6.QtGui", "PySide6.QtWidgets"):
        monkeypatch.setitem(sys.modules, n, _stub_module(n))
    sys.modules.pop("ui.live_basemap_ui", None)
    mod = importlib.import_module("ui.live_basemap_ui")
    mod._decode = lambda data: ("IMG", len(data))
    cfg = B.BasemapConfig(str(tmp_path / "b.json"))
    cfg.cache_root = str(tmp_path / "cache")
    yield mod, cfg
    sys.modules.pop("ui.live_basemap_ui", None)


class Cli:
    def __init__(self):
        self.lines = []

    def log(self, s):
        self.lines.append(s)


class Rect:
    def __init__(self, x0, y0, x1, y1):
        self.v = (x0, y0, x1, y1)

    def left(self): return self.v[0]
    def top(self): return self.v[1]
    def right(self): return self.v[2]
    def bottom(self): return self.v[3]
    def boundingRect(self): return self


class VP:
    def __init__(self, h=600):
        self.h, self.updates = h, 0

    def rect(self): return None
    def height(self): return self.h
    def update(self): self.updates += 1


class View:
    def __init__(self, vis, scale=2.0):
        self.vis, self.zoom_level, self.vp = vis, scale, VP()

    def mapToScene(self, r): return Rect(*self.vis)
    def viewport(self): return self.vp


class Painter:
    def __init__(self):
        self.calls = []

    def __getattr__(self, name):
        def f(*a, **k):
            self.calls.append((name, a))
        return f


class Win:
    def __init__(self, cfg, vis):
        self.cli, self._basemap_cfg, self.viewport = Cli(), cfg, View(vis)


def _tiles_png():
    return b"\x89PNG\r\n\x1a\n" + b"0" * 20


def _setup(lm_mod, allow=False):
    mod, cfg = lm_mod
    cfg.allow_network = allow
    vis = (510000 - 300, 7930000 - 200, 510000 + 300, 7930000 + 200)
    w = Win(cfg, vis)
    lm = mod.LiveMap(w)
    lm.enabled = True
    lm._ensure_fetcher()
    return mod, cfg, w, lm, vis


def test_paint_draws_cached_tiles_and_requests_missing(lm_mod):
    mod, cfg, w, lm, vis = _setup(lm_mod, allow=True)
    full = L.plan_view(vis, 2.0, 23, True, "SIRGAS2000", (0.0, 0.0), 0, 19)
    have = full["tiles"][:2]
    for t in have:
        lm.fetcher.cache.put(*t, _tiles_png(), "jpg" if cfg.sources()["osm"]["ext"] == "jpg" else "png")
    asked = []
    lm.fetcher.request = lambda tiles: asked.append(list(tiles)) or (len(tiles), "")
    p = Painter()
    lm.paint(p, Rect(*vis))
    draws = [c for c in p.calls if c[0] == "drawImage"]
    cells = sum(len(L.tile_cells(*t, 23, True, "SIRGAS2000")) for t in have)
    assert len(draws) >= cells and any(c[0] == "setTransform" for c in p.calls)
    assert [c[0] for c in p.calls].count("save") == [c[0] for c in p.calls].count("restore")
    assert asked and set(asked[0]) == set(full["tiles"]) - set(have)
    assert any(c[0] == "drawText" for c in p.calls)             # atribuicao


def test_paint_uses_ancestor_while_child_missing(lm_mod):
    mod, cfg, w, lm, vis = _setup(lm_mod, allow=False)
    full = L.plan_view(vis, 2.0, 23, True, "SIRGAS2000", (0.0, 0.0), 0, 19)
    x, y, z = full["tiles"][0]
    xa, ya, za = x >> 1, y >> 1, z - 1
    lm.fetcher.cache.put(xa, ya, za, _tiles_png(), cfg.sources()["osm"]["ext"])
    p = Painter()
    lm.paint(p, Rect(*vis))
    assert any(c[0] == "drawImage" for c in p.calls)
    assert any("download bloqueado" in l for l in w.cli.lines) and "rede" in w.cli.lines[-1]


def test_paint_disabled_or_out_of_zone_draws_nothing(lm_mod):
    mod, cfg, w, lm, vis = _setup(lm_mod)
    lm.enabled = False
    p = Painter()
    lm.paint(p, Rect(*vis))
    assert p.calls == []
    lm.enabled = True
    w.viewport.vis = (1, 1, 5, 5)
    p = Painter()
    lm.paint(p, Rect(1, 1, 5, 5))
    assert not any(c[0] == "drawImage" for c in p.calls)


class Box:
    answer = True

    class StandardButton:
        Yes = "Y"
        No = "N"

    @classmethod
    def question(cls, *a, **k):
        return "Y" if cls.answer else "N"


def test_set_enabled_confirms_network_and_license(lm_mod):
    mod, cfg = lm_mod
    mod.QMessageBox = Box
    w = Win(cfg, (0, 0, 1, 1))
    lm = mod.LiveMap(w)
    Box.answer = False
    assert lm.set_enabled(True) is False and cfg.allow_network is False and lm.enabled is False
    Box.answer = True
    assert lm.set_enabled(True) is True and cfg.allow_network is True and lm.fetcher is not None
    assert any("ON" in l for l in w.cli.lines)
    assert lm.set_enabled(False) is False and lm.fetcher is None
    cfg.set_active("google_sat")
    assert lm.set_enabled(True) is True and "google_sat" in cfg.acknowledged
    lm.set_enabled(False)


def test_enable_without_prompt_when_already_allowed(lm_mod):
    mod, cfg = lm_mod
    cfg.allow_network = True
    Box.answer = False
    mod.QMessageBox = Box
    lm = mod.LiveMap(Win(cfg, (0, 0, 1, 1)))
    assert lm.set_enabled(True) is True
    lm.set_enabled(False)


def test_commands(lm_mod):
    mod, cfg = lm_mod
    cfg.allow_network = True
    w = Win(cfg, (0, 0, 1, 1))
    lm = mod.LiveMap(w)
    lm.command("ON")
    assert lm.enabled
    lm.command("STATUS")
    assert "provedor=osm" in w.cli.lines[-1] and "ON" in w.cli.lines[-1]
    lm.command("OPACIDADE 60")
    assert lm.opacity == 0.6
    lm.command("OPACIDADE 5")
    assert lm.opacity == 0.1
    lm.command("QUALIDADE 9")
    assert lm.bias == 2
    lm.command("OPACIDADE abc")
    assert "invalido" in w.cli.lines[-1]
    lm.command("xyz")
    assert "uso" in w.cli.lines[-1]
    lm.command("")
    assert lm.enabled is False
    lm.command("OFF")


def test_install_wraps_commands_and_sets_hook(lm_mod):
    mod, cfg = lm_mod
    w = Win(cfg, (0, 0, 1, 1))
    got = []
    w.commands = types.SimpleNamespace(start=lambda t: got.append(t))
    w.status = types.SimpleNamespace(insertPermanentWidget=lambda i, b: got.append(("btn", i)))
    mod.install(w)
    mod.install(w)
    assert w.viewport.background_hook == w.live_map.paint
    w.commands.start("LINE")
    w.commands.start("MAP STATUS")
    assert got[0] == ("btn", 5) and got.count(("btn", 5)) == 1 and "LINE" in got and "MAP STATUS" not in got
    assert "provedor" in w.cli.lines[-1]
