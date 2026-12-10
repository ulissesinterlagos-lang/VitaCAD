from __future__ import annotations

import ast
import builtins
import os
import sys
import types
import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_cogo_cmd_next_name_source_has_no_conflict_check():
    p = os.path.join(HERE, "core", "cogo_cmd.py")
    if not os.path.isfile(p):
        pytest.skip("core/cogo_cmd.py ausente neste ambiente")
    src = open(p, encoding="utf-8").read()
    assert "if pre not in used:" in src
    ast.parse(src)


def test_cogo_cmd_next_name_exact_when_unused():
    try:
        from core import cogo_cmd as K
    except Exception:
        pytest.skip("core.cogo_cmd indisponivel")
    sp = {}
    win = types.SimpleNamespace(model=types.SimpleNamespace(survey_points=sp, entities={}))
    sess = object.__new__(K.PointSession)
    sess.win = win
    sess.opts = {"prefix": "PT001"}
    assert sess._next_name() == "PT001"
    sp["PT001"] = True
    assert sess._next_name() == "PT0011"
    sp["PT0011"] = True
    assert sess._next_name() == "PT0012"
    sess.opts = {"prefix": ""}
    assert sess._next_name() == ""


class _FakeLabel:
    def __init__(self, text, width=0, visible=True):
        self._text = text
        self._w = width
        self._min_w = 0
        self._vis = visible
        self.policy = None
        self.shown = False

    def text(self):
        return self._text

    def width(self):
        return self._w

    def minimumWidth(self):
        return self._min_w

    def setMinimumWidth(self, v):
        self._min_w = v
        if self._w < v:
            self._w = v

    def setSizePolicy(self, h, v):
        self.policy = (h, v)

    def isVisible(self):
        return self._vis

    def show(self):
        self._vis = True
        self.shown = True


class _FakeItem:
    def __init__(self, w):
        self._w = w

    def widget(self):
        return self._w


class _FakeForm:
    ItemRole = types.SimpleNamespace(LabelRole=0, FieldRole=1)
    RowWrapPolicy = types.SimpleNamespace(DontWrapRows=1)
    FieldGrowthPolicy = types.SimpleNamespace(ExpandingFieldsGrow=2)

    def __init__(self, labels, parent=None):
        self._labels = labels
        self._parent = parent
        self.wrap = None
        self.growth = None

    def rowCount(self):
        return len(self._labels)

    def itemAt(self, row, role):
        if role == 0 and 0 <= row < len(self._labels):
            return _FakeItem(self._labels[row])
        return None

    def parentWidget(self):
        return self._parent

    def setRowWrapPolicy(self, p):
        self.wrap = p

    def setFieldGrowthPolicy(self, p):
        self.growth = p


class _FakeSizePolicy:
    Policy = types.SimpleNamespace(Preferred=5)


class _FakeSignal:
    def __init__(self):
        self.fns = []

    def connect(self, fn):
        self.fns.append(fn)

    def emit(self, *a):
        for f in list(self.fns):
            f(*a)


class _FakeTab:
    def __init__(self):
        self.currentChanged = _FakeSignal()


def test_fix_form_sets_min_width_and_skips_empty_labels():
    from ui import form_labels as FL
    l1 = _FakeLabel("Nome", width=0, visible=False)
    l2 = _FakeLabel("", width=0, visible=True)
    l3 = _FakeLabel("Cota Z", width=20, visible=True)
    form = _FakeForm([l1, l2, l3], parent=types.SimpleNamespace())
    n = FL.fix_form(form, min_w=96, qform_cls=_FakeForm, qsizepolicy_cls=_FakeSizePolicy)
    assert n == 2
    assert l1.minimumWidth() == 96 and l1.shown is True and l1.policy == (5, 5)
    assert l2.minimumWidth() == 0
    assert l3.minimumWidth() == 96
    assert form.wrap == 1 and form.growth == 2


def test_diag_lines_reports_forms_and_zero_width():
    from ui import form_labels as FL
    l1 = _FakeLabel("Raio (m)", width=0, visible=False)
    form = _FakeForm([l1], parent=types.SimpleNamespace())
    win = types.SimpleNamespace(findChildren=lambda cls: [form] if cls is _FakeForm else [])
    lines = FL.diag_lines(win, qform_cls=_FakeForm)
    assert "1 QFormLayout" in lines[0]
    assert "larg0=1" in lines[1] and "ocultos=1" in lines[1]
    assert "1 rotulos com largura 0" in lines[-1]


def test_install_wires_commands_tabs_and_is_idempotent(monkeypatch):
    from ui import form_labels as FL

    timers = []
    qcore = types.ModuleType("PySide6.QtCore")
    qcore.QTimer = types.SimpleNamespace(singleShot=lambda ms, fn: timers.append((ms, fn)))
    qwidgets = types.ModuleType("PySide6.QtWidgets")
    qwidgets.QFormLayout = _FakeForm
    qwidgets.QSizePolicy = _FakeSizePolicy
    qwidgets.QTabWidget = _FakeTab
    pyside = types.ModuleType("PySide6")
    pyside.QtCore = qcore
    pyside.QtWidgets = qwidgets

    monkeypatch.setitem(sys.modules, "PySide6", pyside)
    monkeypatch.setitem(sys.modules, "PySide6.QtCore", qcore)
    monkeypatch.setitem(sys.modules, "PySide6.QtWidgets", qwidgets)

    l1 = _FakeLabel("Azimute", width=0, visible=False)
    form = _FakeForm([l1])
    tab = _FakeTab()
    logs = []
    started = []
    cm = types.SimpleNamespace(
        start=lambda t: started.append(t),
        cancel=lambda silent=False: None,
    )
    win = types.SimpleNamespace(
        findChildren=lambda cls: [form] if cls is _FakeForm else ([tab] if cls is _FakeTab else []),
        commands=cm,
        cli=types.SimpleNamespace(log=logs.append),
    )

    assert FL.install(win) is True
    assert FL.install(win) is True
    assert l1.minimumWidth() == 96
    assert len(timers) == 2
    assert len(tab.currentChanged.fns) == 1

    win.commands.start("FORMDIAG")
    assert any("FORMDIAG:" in ln for ln in logs)
    win.commands.start("FORMFIX")
    assert any("FORMFIX:" in ln for ln in logs)
    win.commands.start("LINE")
    assert started == ["LINE"]


def test_form_labels_ast_no_undefined_names():
    p = os.path.join(HERE, "ui", "form_labels.py")
    tree = ast.parse(open(p, encoding="utf-8").read())
    defined = set(dir(builtins))
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            defined.add(n.name)
            if isinstance(n, ast.FunctionDef):
                a = n.args
                defined.update(x.arg for x in a.args + a.kwonlyargs + a.posonlyargs)
                defined.update(x.arg for x in (a.vararg, a.kwarg) if x)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            defined.update(x.asname or x.name.split(".")[0] for x in n.names)
        elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
            defined.add(n.id)
        elif isinstance(n, ast.ExceptHandler) and n.name:
            defined.add(n.name)
        elif isinstance(n, ast.Lambda):
            defined.update(x.arg for x in n.args.args)
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    assert not (used - defined), used - defined
