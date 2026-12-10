"""Fase 1 - ui/basemap_menu.py: analise estatica + execucao com PySide6 simulado (PySide6 real nao e exigido)."""
import ast
import builtins
import importlib
import os
import sys
import types

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "ui", "basemap_menu.py")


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


# ---- PySide6 simulado -------------------------------------------------------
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
def bm(monkeypatch, tmp_path):
    for n in ("PySide6", "PySide6.QtCore", "PySide6.QtGui", "PySide6.QtWidgets"):
        monkeypatch.setitem(sys.modules, n, _stub_module(n))
    sys.modules.pop("ui.basemap_menu", None)
    mod = importlib.import_module("ui.basemap_menu")
    from core import basemaps as B
    cfg = B.BasemapConfig(str(tmp_path / "b.json"))
    mod._pixel = lambda win: 2.5
    yield mod, cfg
    sys.modules.pop("ui.basemap_menu", None)


class Cli:
    def __init__(self):
        self.lines = []

    def log(self, s):
        self.lines.append(s)


class Win:
    def __init__(self, cfg):
        self.cli, self._basemap_cfg, self.cmds = Cli(), cfg, []
        self.run_basemap = lambda a="": self.cmds.append(a)


def test_dispatch_net_provider_load_cancel_status(bm):
    mod, cfg = bm
    w = Win(cfg)
    mod.dispatch(w, "net", checked=True)
    assert cfg.allow_network is True and any("LIGADA" in l for l in w.cli.lines)
    mod.dispatch(w, "net", checked=False)
    assert cfg.allow_network is False
    mod.dispatch(w, "provider", "esri_imagery")
    assert cfg.active == "esri_imagery"
    mod._ask_license = lambda parent, row: False
    mod.dispatch(w, "provider", "google_sat")
    assert cfg.active == "esri_imagery" and "google_sat" not in cfg.acknowledged
    mod._ask_license = lambda parent, row: True
    mod.dispatch(w, "provider", "google_sat")
    assert cfg.active == "google_sat" and "google_sat" in cfg.acknowledged
    mod.dispatch(w, "load")
    mod.dispatch(w, "cancel")
    assert w.cmds == ["CARREGAR 2.5", "CANCELAR"]
    n = len(w.cli.lines)
    mod.dispatch(w, "status")
    assert len(w.cli.lines) > n + 2
    mod.dispatch(w, "inexistente")
    assert "desconhecida" in w.cli.lines[-1]


def test_dispatch_without_basemap_command_is_safe(bm):
    mod, cfg = bm
    w = Win(cfg)
    del w.run_basemap
    mod.dispatch(w, "load")
    assert "indisponivel" in w.cli.lines[-1]


def test_dispatch_swallows_errors(bm, monkeypatch):
    mod, cfg = bm
    w = Win(cfg)

    def boom(*a, **k):
        raise RuntimeError("falha")
    monkeypatch.setattr(mod.O, "set_network", boom)
    mod.dispatch(w, "net", checked=True)
    assert "erro" in w.cli.lines[-1]


class FakeAction:
    def __init__(self, label):
        self.label, self.checkable, self.checked, self.enabled, self.fn = label, False, False, True, None
        self.triggered = types.SimpleNamespace(connect=lambda f: setattr(self, "fn", f))

    def setCheckable(self, v):
        self.checkable = v

    def setChecked(self, v):
        self.checked = v

    def setEnabled(self, v):
        self.enabled = v


class FakeMenu:
    def __init__(self):
        self.items = []

    def clear(self):
        self.items = []

    def addSeparator(self):
        self.items.append("--")

    def addAction(self, label):
        a = FakeAction(label)
        self.items.append(a)
        return a


def test_rebuild_menu_and_triggers(bm):
    mod, cfg = bm
    w = Win(cfg)
    m = FakeMenu()
    mod._rebuild(w, m)
    acts = [i for i in m.items if i != "--"]
    assert acts[0].label.startswith("Permitir") and acts[0].checkable and acts[0].checked is False
    radios = [a for a in acts if a.checkable and a is not acts[0]]
    assert sum(a.checked for a in radios) == 1
    assert [a.label for a in acts][-6:] == ["Configurar imagens de mapa...", "Adicionar provedor...",
                                           "Carregar imagem na area do desenho", "Cancelar download",
                                           "Abrir pasta de cache", "Mostrar status no console"]
    acts[0].fn(True)
    assert cfg.allow_network is True
    esri = next(a for a in radios if "Esri" in a.label)
    esri.fn()
    assert cfg.active == "esri_imagery"
    mod._rebuild(w, m)
    acts = [i for i in m.items if i != "--"]
    assert acts[0].checked is True and next(a for a in acts if "Esri" in a.label).checked is True


class FakeTarget(FakeMenu):
    def addAction(self, a):
        self.items.append(a)


class FakeMenuAction:
    def __init__(self, text, menu=None):
        self._t, self._m = text, menu

    def text(self):
        return self._t

    def menu(self):
        return self._m


class FakeBar:
    def __init__(self, acts):
        self._a = acts

    def actions(self):
        return self._a


def test_find_targets_and_attach_once(bm):
    mod, cfg = bm
    sig_menu, other = FakeTarget(), FakeTarget()
    legal = types.SimpleNamespace(actions=lambda: [FakeMenuAction("Documentos", other), FakeMenuAction("SIG e interc\u00e2mbio", sig_menu)])
    btn = types.SimpleNamespace(text=lambda: "SIG e intercambio", menu=lambda: FakeTarget())
    w = Win(cfg)
    w.menuBar = lambda: FakeBar([FakeMenuAction("&Dimensor / Legal", legal), FakeMenuAction("&File", None)])
    w.findChildren = lambda cls: [btn, types.SimpleNamespace(text=lambda: "Outro", menu=lambda: FakeTarget())]
    targets = mod._find_targets(w)
    assert len(targets) == 2 and sig_menu in targets
    menu = types.SimpleNamespace(menuAction=lambda: "ACTION")
    mod._attach(w, menu)
    assert w._basemap_menu_attached is True
    assert sig_menu.items == ["--", "ACTION"] and other.items == []
    mod._attach(w, menu)
    assert sig_menu.items == ["--", "ACTION"]


def test_attach_fallback_creates_top_menu(bm):
    mod, cfg = bm
    w = Win(cfg)
    w.menuBar = lambda: FakeBar([])
    w.findChildren = lambda cls: []
    inserted = []
    w._insert_before_help = lambda m: inserted.append(m)
    mod._attach(w, types.SimpleNamespace(menuAction=lambda: "A"), final=True)
    assert inserted and w._basemap_menu_attached is True and "criado o menu" in w.cli.lines[-1]


def test_add_provider_dialog_ok_path(bm):
    mod, cfg = bm
    w = Win(cfg)
    d = mod.AddProviderDialog(w)

    class F:
        def __init__(self, v):
            self.v = v
        def text(self): return self.v
        def currentText(self): return self.v
        def value(self): return self.v
    d.e_id, d.e_name, d.e_url = F("meu"), F("Meu"), F("https://x/{z}/{x}/{y}.png")
    d.c_scheme, d.c_ext, d.s_min, d.s_max, d.e_attr, d.e_key = F("xyz"), F("png"), F(0), F(19), F("a"), F("")
    d.msg = types.SimpleNamespace(setText=lambda t: setattr(d, "shown", t))
    d.accept = lambda: setattr(d, "accepted", True)
    d._ok()
    assert "meu" in cfg.sources() and getattr(d, "accepted", False) and "cadastrado" in d.shown
    d.e_id = F("osm")
    d.accepted = False
    d._ok()
    assert not d.accepted and "reservado" in d.shown
