"""ui/dimstyle_ui.py com PySide6 simulado (PySide6 real nao e exigido)."""
import ast
import builtins
import importlib
import os
import sys
import types

import pytest

from core import dimstyle_mgr as M
from model.cad_model_fase3 import CADModelFase3

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "ui", "dimstyle_ui.py")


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
    def __getattr__(cls, name): return _Any()


class _Any(metaclass=_Meta):
    def __init__(self, *a, **k): pass
    def __getattr__(self, name): return _Any()
    def __call__(self, *a, **k): return _Any()
    def __iter__(self): return iter(())
    def __bool__(self): return True
    def __or__(self, o): return _Any()
    __ror__ = __or__
    def reject(self): self.rejected = True
    def __ge__(self, o): return True
    def __le__(self, o): return True
    def __gt__(self, o): return True
    def __lt__(self, o): return True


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
    sys.modules.pop("ui.dimstyle_ui", None)
    mod = importlib.import_module("ui.dimstyle_ui")
    yield mod
    sys.modules.pop("ui.dimstyle_ui", None)


class Cli:
    def __init__(self): self.lines = []
    def log(self, s): self.lines.append(s)


class Scene:
    def __init__(self): self.calls = []
    def addLine(self, *a): self.calls.append(("line", a)); return ("L", a)
    def addPath(self, *a): self.calls.append(("path", a)); return ("P", a)
    def addSimpleText(self, text, font): self.calls.append(("text", text)); return TextItem()


class TextItem:
    def boundingRect(self): return types.SimpleNamespace(height=lambda: 10.0, width=lambda: 40.0)
    def setTransform(self, t): self.t = t
    def setBrush(self, b): self.b = b


class Adapter:
    def __init__(self):
        self.scene, self.selected, self._font = Scene(), set(), None
        self.refreshed = []
        self._build_one = lambda e, pen, color: ["ORIG"]

    def _path(self, pts, close): return ("path", tuple(pts))
    def refresh(self, ids): self.refreshed.append(list(ids))


class CM:
    def __init__(self, model):
        self.adapter, self.model, self.undo, self.started, self.cancelled = Adapter(), model, [], [], 0
    def push_undo(self): self.undo.append(1)
    def pop_undo(self): self.undo.pop()
    def start(self, t): self.started.append(t)
    def cancel(self, silent=False): self.cancelled += 1


class Menu:
    def __init__(self): self.items = []
    def addSeparator(self): self.items.append("--")
    def addAction(self, label):
        act = types.SimpleNamespace(label=label, fn=None)
        act.triggered = types.SimpleNamespace(connect=lambda f: setattr(act, "fn", f))
        self.items.append(act)
        return act


def make_win(menu=True):
    m = CADModelFase3()
    cm = CM(m)
    dim_menu = Menu()
    w = types.SimpleNamespace(model=m, commands=cm, adapter=cm.adapter, cli=Cli(),
                              viewport=types.SimpleNamespace(viewport=lambda: types.SimpleNamespace(update=lambda: None)),
                              menuBar=lambda: types.SimpleNamespace(actions=lambda: (
                                  [types.SimpleNamespace(text=lambda: "&Dimension", menu=lambda: dim_menu)] if menu else [])))
    w.dim_menu = dim_menu
    return w


def test_install_needs_phase_5a(ui, capsys):
    w = make_win()
    from model.dimstyle import StyleBook
    w.model.dimstyles = StyleBook()
    ui.install(w)
    assert getattr(w, "dimstyle_ui", None) is None and "fase 5a" in capsys.readouterr().out


def test_install_menu_commands_and_idempotent(ui, monkeypatch):
    w = make_win()
    opened = []
    monkeypatch.setattr(ui, "open_dialog", lambda win, mgr: opened.append(mgr))
    monkeypatch.setattr(ui, "_Store", M._MemSettings)
    ui.install(w)
    ui.install(w)
    mgr = w.dimstyle_ui
    assert isinstance(mgr, M.ManagerModel) and w.dim_menu.items[-1].label.startswith("Dimension Style Manager")
    w.dim_menu.items[-1].fn()
    assert opened == [mgr]
    for t in ("DIMSTYLE", "estilocota", "DDIM"):
        w.commands.start(t)
    assert len(opened) == 4 and w.commands.cancelled == 3
    w.commands.start("LINE")
    w.commands.start("DSTYLE LIST")
    assert w.commands.started == ["LINE", "DSTYLE LIST"]
    w.commands.start("DSTYLE NOVAS OFF")
    assert mgr.new_dims_enabled() is False and "NAO" in w.cli.lines[-1]
    w.commands.start("dstyle novas")
    assert "NAO" in w.cli.lines[-1]
    w.commands.start("DSTYLE NOVAS ON")
    assert mgr.new_dims_enabled() is True and "SIM" in w.cli.lines[-1]


def test_install_without_dimension_menu_still_works(ui, monkeypatch):
    w = make_win(menu=False)
    monkeypatch.setattr(ui, "_Store", M._MemSettings)
    ui.install(w)
    assert w.dimstyle_ui is not None


def test_new_dimensions_get_current_style_when_enabled(ui, monkeypatch):
    w = make_win()
    monkeypatch.setattr(ui, "_Store", M._MemSettings)
    ui.install(w)
    m = w.model
    m.dimstyles.set_current("TOPO_BR")
    a = m.dimension("aligned", (0, 0), (1234.5, 0), (5, 3), 1234.5)
    assert m.entities[a].dim_style == "TOPO_BR" and m.entities[a].text == "1.234,50 m" and m.entities[a].height == 2.0
    r = m.dimension_radial((0, 0), (5, 5), 5.0)
    assert m.entities[r].dim_style == "TOPO_BR"
    w.dimstyle_ui.set_new_dims_enabled(False)
    b = m.dimension("aligned", (0, 0), (100, 0), (5, 3), 100.0)
    assert getattr(m.entities[b], "dim_style", "") == "" and m.entities[b].text == "100.00" and m.entities[b].height == 5.0
    ui.install_new_dims(w, w.dimstyle_ui)                                  # idempotente: nao embrulha duas vezes
    c = m.dimension("aligned", (0, 0), (100, 0), (5, 3), 100.0)
    assert getattr(m.entities[c], "dim_style", "") == ""


def test_render_hook_uses_styled_primitives_only_for_styled_dims(ui, monkeypatch):
    import model as model_pkg
    w = make_win()
    monkeypatch.setattr(ui, "_Store", M._MemSettings)
    ui.install(w)
    ad = w.adapter
    m = w.model
    styled = m.dimension("aligned", (0, 0), (20, 0), (10, 6), 20.0)
    plain = m.dimension("aligned", (0, 0), (20, 0), (10, 6), 20.0)
    m.dimstyles.apply_to_entity(m.entities[styled], "TOPO_BR")
    m.entities[plain].dim_style = ""
    assert ad._build_one(m.entities[plain], "pen", "#fff") == ["ORIG"]
    fake_prims = [types.SimpleNamespace(kind="line", points=[(0, 0), (1, 1)], color="BYLAYER", filled=True)]
    called = []
    dr = types.ModuleType("model.dim_render")
    dr.styled_primitives = lambda e, st: called.append((e.id, st.name)) or fake_prims
    monkeypatch.setitem(sys.modules, "model.dim_render", dr)
    monkeypatch.setattr(model_pkg, "dim_render", dr, raising=False)
    monkeypatch.setattr(ui, "draw_styled", lambda a, prims, pen, color, selected=False: ["STYLED", prims is fake_prims, selected])
    out = ad._build_one(m.entities[styled], "pen", "#fff")
    assert out == ["STYLED", True, False] and called == [(styled, "TOPO_BR")]
    ad.selected = {styled}
    assert ad._build_one(m.entities[styled], "pen", "#fff")[2] is True
    dr.styled_primitives = lambda e, st: None                                # tipo nao tratado: volta ao desenho antigo
    assert ad._build_one(m.entities[styled], "pen", "#fff") == ["ORIG"]
    m.entities[styled].dim_style = "NaoExiste"
    assert ad._build_one(m.entities[styled], "pen", "#fff") == ["ORIG"]
    dr.styled_primitives = lambda e, st: (_ for _ in ()).throw(RuntimeError("x"))
    m.entities[styled].dim_style = "TOPO_BR"
    assert ad._build_one(m.entities[styled], "pen", "#fff") == ["ORIG"]      # erro no estilo nunca derruba o desenho


def test_draw_styled_creates_items_for_each_primitive_kind(ui):
    ad = Adapter()
    P = types.SimpleNamespace
    prims = [P(kind="line", points=[(0, 0), (1, 0)], color="BYLAYER", filled=True),
             P(kind="poly", points=[(0, 0), (1, 0), (1, 1)], color="#FF0000", filled=True),
             P(kind="poly", points=[(0, 0), (1, 0), (1, 1)], color="BYLAYER", filled=False),
             P(kind="text", points=[(5, 5)], text="12,00 m", height=2.0, rotation=30.0, align="center", font="Tahoma",
               bold=True, italic=False, color="BYLAYER")]
    items = ui.draw_styled(ad, prims, "PEN", "#ABCDEF")
    assert len(items) == 4 and [c[0] for c in ad.scene.calls] == ["line", "path", "path", "text"]
    ad2 = Adapter()
    assert len(ui.draw_styled(ad2, prims, "PEN", "#ABCDEF", selected=True)) == 4


def test_dialog_builds_edits_and_saves(ui, monkeypatch):
    w = make_win()
    monkeypatch.setattr(ui, "_Store", M._MemSettings)
    ui.install(w)
    mgr = w.dimstyle_ui
    mgr._saver = lambda book: None
    dlg = ui.DimStyleDialog(w, mgr)
    assert dlg.rows == mgr.names() and set(dlg.editors) == {f[0] for f in ui.X.FIELDS}
    dlg._select("TOPO_BR")
    assert dlg.cur == "TOPO_BR"
    dlg._edited("text_height", 3.5)
    assert mgr.is_dirty("TOPO_BR")
    dlg._edited("decimals", 99)                                              # invalido: nao fica pendente
    assert mgr.style_for_edit("TOPO_BR").decimals == 2
    assert dlg._save() is True and mgr.book.get("TOPO_BR").text_height == 3.5 and not mgr.is_dirty()
    dlg._loading = True
    dlg._edited("text_height", 9)                                            # carregando o formulario: ignora
    dlg._loading = False
    assert not mgr.is_dirty()


def test_dialog_actions(ui, monkeypatch):
    w = make_win()
    monkeypatch.setattr(ui, "_Store", M._MemSettings)
    ui.install(w)
    mgr = w.dimstyle_ui
    mgr._saver = lambda book: None
    warns = []
    monkeypatch.setattr(ui, "QMessageBox", types.SimpleNamespace(
        warning=lambda parent, title, msg: warns.append(msg), question=lambda *a, **k: "Y",
        StandardButton=types.SimpleNamespace(Yes="Y", No="N")))
    answers = {}
    monkeypatch.setattr(ui, "QInputDialog", types.SimpleNamespace(
        getText=lambda *a, **k: (answers["name"], True), getItem=lambda *a, **k: (answers["item"], True)))
    dlg = ui.DimStyleDialog(w, mgr)
    dlg._select("TOPO_BR")
    answers["name"] = "Meu"
    dlg._new()
    assert mgr.book.find("Meu") and dlg.cur == "Meu" and mgr.book.get("Meu").decimal_sep == ","
    answers["name"] = "Meu"
    dlg._new()
    assert "Ja existe" in warns[-1]
    answers["name"] = "Outro"
    dlg._rename()
    assert mgr.book.find("Outro") and mgr.book.find("Meu") is None and dlg.cur == "Outro"
    dlg._cur()
    assert mgr.book.current == "Outro"
    dlg._select("TOPO_BR")
    eid = w.model.dimension("aligned", (0, 0), (10, 0), (5, 3), 10.0)
    w.model.dimstyles.apply_to_entity(w.model.entities[eid], "Outro")
    dlg._select("Outro")
    mgr.set_current("PADRAO")
    answers["item"] = "TOPO_1000"
    dlg._delete()
    assert mgr.book.find("Outro") is None and w.model.entities[eid].dim_style == "TOPO_1000"
    dlg._select("PADRAO")
    dlg._delete()
    assert "nao pode ser excluido" in warns[-1]
    dlg._select("TOPO_1000")
    mgr.set_field("TOPO_1000", "text_height", 9)
    dlg._reset()
    assert not mgr.is_dirty() and mgr.book.get("TOPO_1000").text_height == 2.0
    dlg._select("PADRAO")
    mgr.set_field("PADRAO", "text_height", 4)
    dlg._apply_all()                                                          # salva antes de aplicar
    assert mgr.book.get("PADRAO").text_height == 4.0 and w.model.entities[eid].dim_style == "PADRAO"
    mgr.set_field("PADRAO", "text_height", 5)
    dlg.reject()                                                              # pergunta salvar -> Sim
    assert mgr.book.get("PADRAO").text_height == 5.0 and not mgr.is_dirty()


def test_open_dialog_never_raises(ui, monkeypatch):
    w = make_win()
    monkeypatch.setattr(ui, "_Store", M._MemSettings)
    ui.install(w)
    monkeypatch.setattr(ui, "DimStyleDialog", lambda win, mgr: (_ for _ in ()).throw(RuntimeError("boom")))
    ui.open_dialog(w, w.dimstyle_ui)
    assert "erro ao abrir" in w.cli.lines[-1]
