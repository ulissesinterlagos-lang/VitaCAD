"""ui/basemap_ui.py: verificacao estatica + execucao com PySide6 simulado (PySide6 real nao e exigido)."""
import ast
import os
import sys
import types

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "ui", "basemap_ui.py")


def test_ast_and_undefined_names():
    tree = ast.parse(open(SRC, encoding="utf-8").read())
    assert tree
    import builtins
    defined = set(dir(builtins))
    for n in ast.walk(tree):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            for a in n.names:
                defined.add((a.asname or a.name).split(".")[0])
        elif isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            defined.add(n.name)
            if isinstance(n, ast.FunctionDef):
                for a in n.args.args + n.args.kwonlyargs:
                    defined.add(a.arg)
        elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
            defined.add(n.id)
        elif isinstance(n, ast.arg):
            defined.add(n.arg)
        elif isinstance(n, ast.ExceptHandler) and n.name:
            defined.add(n.name)
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    assert not (used - defined), used - defined


@pytest.fixture
def ui(monkeypatch):
    qc = types.ModuleType("PySide6.QtCore")

    class QTimer:
        def __init__(self, *a): pass
        def setInterval(self, *a): pass
        def start(self): pass
        def stop(self): pass
        timeout = types.SimpleNamespace(connect=lambda f: None)

    qc.QTimer = QTimer
    monkeypatch.setitem(sys.modules, "PySide6", types.ModuleType("PySide6"))
    monkeypatch.setitem(sys.modules, "PySide6.QtCore", qc)
    sys.modules.pop("ui.basemap_ui", None)
    import importlib
    return importlib.import_module("ui.basemap_ui")


class _Cli:
    def __init__(self): self.lines = []
    def log(self, s): self.lines.append(s)


class _Cm:
    def __init__(self): self.got = []
    def start(self, t): self.got.append(t)


class _Win:
    def __init__(self):
        self.cli, self.commands = _Cli(), _Cm()
        from model.cad_model_ext import CADModelEx
        self.model = CADModelEx()


def test_commands_without_network(ui, tmp_path, monkeypatch):
    from core import basemaps as B
    monkeypatch.setattr(B, "default_config_path", lambda: str(tmp_path / "b.json"))
    w = _Win()
    ui.install(w)
    ui.install(w)
    w.commands.start("LINE")
    assert w.commands.got == ["LINE"]
    w.commands.start("BASEMAP STATUS")
    assert "rede=OFF" in w.cli.lines[-1]
    w.commands.start("BASEMAP DATUM SAD69")
    w.commands.start("BASEMAP FUSO 22")
    w.commands.start("BASEMAP CRS")
    assert "29192" in w.cli.lines[-1]
    w.commands.start("BASEMAP ALT 100 -3.2")
    assert "96.800" in w.cli.lines[-1]
    w.commands.start("BASEMAP ALT 100")
    assert "insuficientes" in w.cli.lines[-1]
    w.commands.start("BASEMAP USAR inexistente")
    assert "desconhecida" in w.cli.lines[-1]
    w.commands.start("BASEMAP CARREGAR")
    assert "vazio" in w.cli.lines[-1]
    w.model.circle((1000.0, 1000.0), 50.0) if hasattr(w.model, "circle") else None
    w.commands.start("BASEMAP REDE ON")
    w.commands.start("BASEMAP USAR google_sat")
    w.commands.start("BASEMAP LISTA")
    assert any("google_sat" in s and "restrita" in s for s in w.cli.lines)
