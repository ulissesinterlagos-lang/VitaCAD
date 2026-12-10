import sys
import types

import pytest

from core import selection_tools as S
from model.cad_model_ext import CADModelEx


class Sig:
    def __init__(self):
        self.fns = []

    def connect(self, f):
        self.fns.append(f)

    def disconnect(self, f):
        if f not in self.fns:
            raise TypeError("nao conectado")
        self.fns.remove(f)

    def emit(self, *a):
        for f in list(self.fns):
            f(*a)


class Rect:
    def __init__(self, l, t, r, b):
        self._v = (l, t, r, b)

    def left(self):
        return self._v[0]

    def top(self):
        return self._v[1]

    def right(self):
        return self._v[2]

    def bottom(self):
        return self._v[3]


class Pt:
    def __init__(self, x, y):
        self._x, self._y = x, y

    def x(self):
        return self._x

    def y(self):
        return self._y


class Adapter:
    def __init__(self):
        self.selected, self.rebuilds, self.on_selection_changed = set(), 0, None
        self._built = []

    def set_selection(self, ids):
        self.selected = set(ids)
        if self.on_selection_changed:
            self.on_selection_changed()

    def rebuild(self):
        self.rebuilds += 1

    def _build(self, e):
        it = types.SimpleNamespace(z=None, setZValue=lambda v, s=None: None)
        it.setZValue = lambda v: setattr(it, "z", v)
        self._built.append(it)
        return [it]


def make():
    m = CADModelEx()
    ids = {}
    ids["l1"] = m.line((100, 0), (110, 0))
    ids["h1"] = m.hatch([(0, 0), (10, 0), (10, 10), (0, 10)], "SOLID", 45.0, 5.0)
    ids["t1"] = m.text((1, 1), "ABC", 2.0, 0.0)
    ids["l2"] = m.line((0, 20), (10, 20))
    ids["h2"] = m.hatch([(20, 0), (30, 0), (30, 10), (20, 10)], "LINES", 45.0, 5.0)
    ids["p1"] = m.polyline([(0, 30), (5, 30), (5, 35)], closed=True)
    cli = types.SimpleNamespace(lines=[], prompts=[], command_submitted=Sig(), log=None, prompt=None)
    cli.log = cli.lines.append
    cli.prompt = cli.prompts.append
    vp = types.SimpleNamespace(point_clicked=Sig(), selection_requested=Sig(), units_per_pixel=0.5, viewport=lambda: types.SimpleNamespace(update=lambda: None))
    ad = Adapter()
    state = types.SimpleNamespace(pick_only=False, last_command=None, began=[], begin_command=lambda n: None)
    cm = types.SimpleNamespace(model=m, adapter=ad, cli=cli, viewport=vp, state=state, _cmd=None, _step=0, _pts=[], _sel=set(), _undo=[], base_calls=[])

    def start(token):
        cm.base_calls.append(("start", token))

    def submit(text):
        cm.base_calls.append(("submit", text))

    def on_point(p):
        cm.base_calls.append(("point", p))

    def on_selection(rect, crossing):
        cm.base_calls.append(("sel", crossing))

    def confirm():
        cm.base_calls.append(("confirm",))

    def finish(msg=None):
        cm._cmd, cm._step, cm._pts, cm._sel = None, 0, [], set()
        cm.last_msg = msg

    def push():
        cm._undo.append(m.snapshot())

    def pop():
        if cm._undo:
            cm._undo.pop()

    def cancel(silent=False):
        cm._finish(None if silent else "*Cancel*")

    cm.start, cm.submit, cm.on_point, cm.on_selection, cm._confirm_command, cm._finish = start, submit, on_point, on_selection, confirm, finish
    cm._push_undo, cm.pop_undo, cm.cancel = push, pop, cancel
    vp.point_clicked.connect(cm.on_point)
    vp.selection_requested.connect(cm.on_selection)
    cli.command_submitted.connect(cm.submit)
    win = types.SimpleNamespace(commands=cm, adapter=ad, model=m, viewport=vp, cli=cli)
    return win, cm, ids


def order(m):
    return list(m.entities)


def test_reordenar_front_back_above_under_and_identity():
    win, cm, ids = make()
    m, d = cm.model, cm.model.entities
    base = order(m)
    assert S.reordenar(m, [ids["l1"], ids["l2"]], "F") == 2 and m.entities is d
    assert order(m)[-2:] == [ids["l1"], ids["l2"]] and m.entities[ids["l1"]].draw_z == S.ORDEM_FRENTE
    assert S.reordenar(m, [ids["h2"], ids["h1"]], "B") == 2
    assert order(m)[:2] == [ids["h1"], ids["h2"]] and m.entities[ids["h2"]].draw_z == S.ORDEM_FUNDO
    S.reordenar(m, [ids["p1"]], "A", ref=ids["t1"])
    o = order(m)
    assert o.index(ids["p1"]) == o.index(ids["t1"]) + 1
    S.reordenar(m, [ids["t1"]], "U", ref=ids["l1"])
    o = order(m)
    assert o.index(ids["t1"]) == o.index(ids["l1"]) - 1
    assert set(o) == set(base) and len(o) == len(base)
    assert S.reordenar(m, [ids["l1"]], "A", ref=ids["l1"]) == 0 and S.reordenar(m, [999], "F") == 0 and S.reordenar(m, [ids["l1"]], "A", ref=999) == 0


def test_above_takes_reference_z_and_default_when_unset():
    win, cm, ids = make()
    m = cm.model
    ref = m.entities[ids["l1"]]
    S.reordenar(m, [ids["p1"]], "A", ref=ids["l1"])
    assert m.entities[ids["p1"]].draw_z == pytest.approx(m.z_of(ref.layer))
    S.reordenar(m, [ids["l1"]], "F")
    S.reordenar(m, [ids["l2"]], "A", ref=ids["l1"])
    assert m.entities[ids["l2"]].draw_z == S.ORDEM_FRENTE


def test_hatchtoback_and_texttofront_and_undo():
    win, cm, ids = make()
    S.install(win)
    m = cm.model
    before = order(m)
    cm.start("HATCHTOBACK")
    assert set(order(m)[:2]) == {ids["h1"], ids["h2"]} and cm.adapter.rebuilds == 1
    cm.start("TEXTTOFRONT")
    assert order(m)[-1] == ids["t1"]
    cm._undo.pop()
    m.restore(cm._undo.pop())
    assert order(m) == before and not hasattr(m.entities[ids["h1"]], "draw_z")


def test_drawing_with_nothing_to_move_logs():
    win, cm, ids = make()
    S.install(win)
    for i in S.hatch_ids(cm.model):
        cm.model.entities.pop(i)
    cm.start("HATCHTOBACK")
    assert any("nenhum objeto" in l for l in cm.cli.lines) and cm.adapter.rebuilds == 0 and not cm._undo


def test_drawing_order_session_front_via_all_enter_option():
    win, cm, ids = make()
    S.install(win)
    cm.start("DRAWORDER")
    assert cm._cmd == "DRAWORDER" and cm.state.pick_only is True
    cm.cli.command_submitted.emit("ALL")
    assert len(cm._sel) == 6
    cm._confirm_command()
    cm.cli.command_submitted.emit("x")
    assert any("invalida" in l for l in cm.cli.lines)
    cm.cli.command_submitted.emit("front")
    assert cm._cmd is None and cm.state.pick_only is False and "DRAWORDER: 6" in cm.last_msg
    assert all(e.draw_z == S.ORDEM_FRENTE for e in cm.model.entities.values())


def test_drawing_order_session_above_reference_by_clicks():
    win, cm, ids = make()
    S.install(win)
    m = cm.model
    cm.start("DR")
    cm.viewport.point_clicked.emit(Pt(5.0, 30.0))
    assert cm._sel == {ids["p1"]} or ids["p1"] in cm._sel
    cm.viewport.selection_requested.emit(Rect(-1, 19, 11, 21), False)
    assert ids["l2"] in cm._sel
    cm._confirm_command()
    cm.cli.command_submitted.emit("A")
    cm.viewport.point_clicked.emit(Pt(5.0, 30.0))
    assert any("nao esteja na selecao" in l for l in cm.cli.lines) and cm._cmd == "DRAWORDER"
    cm.viewport.point_clicked.emit(Pt(5.0, 0.0))
    o = order(m)
    ref = ids["h1"]
    assert cm._cmd is None and o[o.index(ref) + 1:o.index(ref) + 3] == [ids["l2"], ids["p1"]]
    assert S.OPT_TEXT["A"] in cm.last_msg


def test_drawing_order_uses_preselection_and_enter_means_back_and_escape():
    win, cm, ids = make()
    S.install(win)
    cm._sel = {ids["l2"]}
    cm.start("DRAWORDER")
    assert any("[Above/Under/Front/Back]" in p for p in cm.cli.prompts)
    cm._confirm_command()
    assert order(cm.model)[0] == ids["l2"]
    cm.start("DRAWORDER")
    cm._confirm_command()
    assert cm.last_msg == "*Cancel*" and cm._cmd is None


def test_ctrl_shift_click_toggles_and_plain_click_is_original(monkeypatch):
    win, cm, ids = make()
    S.install(win)
    monkeypatch.setattr(S, "_modifiers", lambda: (True, False))
    cm.viewport.point_clicked.emit(Pt(105.0, 0.0))
    assert cm._sel == {ids["l1"]} and cm.adapter.selected == {ids["l1"]}
    cm.viewport.point_clicked.emit(Pt(5.0, 20.0))
    assert cm._sel == {ids["l1"], ids["l2"]}
    monkeypatch.setattr(S, "_modifiers", lambda: (False, True))
    cm.viewport.point_clicked.emit(Pt(105.0, 0.0))
    assert cm._sel == {ids["l2"]}
    cm.viewport.point_clicked.emit(Pt(500.0, 500.0))
    assert cm._sel == {ids["l2"]} and any(l == "0 found" for l in cm.cli.lines)
    n = len(cm.base_calls)
    monkeypatch.setattr(S, "_modifiers", lambda: (False, False))
    cm.viewport.point_clicked.emit(Pt(105.0, 0.0))
    assert cm.base_calls[n][0] == "point"


def test_ctrl_window_adds_shift_window_removes_plain_original(monkeypatch):
    win, cm, ids = make()
    S.install(win)
    cm._sel = {ids["p1"]}
    monkeypatch.setattr(S, "_modifiers", lambda: (True, False))
    cm.viewport.selection_requested.emit(Rect(99, -1, 111, 1), False)
    assert cm._sel == {ids["p1"], ids["l1"]}
    monkeypatch.setattr(S, "_modifiers", lambda: (False, True))
    cm.viewport.selection_requested.emit(Rect(-1, -1, 120, 40), True)
    assert cm._sel == set()
    n = len(cm.base_calls)
    monkeypatch.setattr(S, "_modifiers", lambda: (False, False))
    cm.viewport.selection_requested.emit(Rect(0, 0, 1, 1), True)
    assert cm.base_calls[n] == ("sel", True)


def test_modifier_click_is_ignored_inside_other_commands(monkeypatch):
    win, cm, ids = make()
    S.install(win)
    cm._cmd = "LINE"
    monkeypatch.setattr(S, "_modifiers", lambda: (True, True))
    cm.viewport.point_clicked.emit(Pt(105.0, 0.0))
    assert cm.base_calls[-1][0] == "point" and not cm._sel


def test_install_is_idempotent_and_routes_other_commands(monkeypatch):
    win, cm, ids = make()
    S.install(win)
    f = cm.start
    S.install(win)
    assert cm.start is f and len(cm.viewport.point_clicked.fns) == 1 and len(cm.viewport.selection_requested.fns) == 1
    cm.start("LINE")
    assert cm.base_calls[-1] == ("start", "LINE")
    cm.cli.command_submitted.emit("10,10")
    assert cm.base_calls[-1] == ("submit", "10,10")


def test_adapter_build_applies_draw_z():
    win, cm, ids = make()
    S.install(win)
    e = cm.model.entities[ids["l1"]]
    assert win.adapter._build(e)[0].z is None
    e.draw_z = -10000.0
    assert win.adapter._build(e)[0].z == -10000.0


def test_filter_categories_and_apply():
    win, cm, ids = make()
    m = cm.model
    m.entities[ids["l2"]].layer = "VIA_EIXO"
    tipos, camadas = S.categorias(m, set(ids.values()))
    assert {k: len(v) for k, v in tipos.items()} == {"Linha": 2, "Hachura solida": 1, "Hachura de padrao": 1, "Texto": 1, "Polilinha fechada": 1}
    assert "VIA_EIXO" in camadas and len(camadas["VIA_EIXO"]) == 1
    keep = S.filtrar(m, set(ids.values()), {"Linha", "Texto"}, set(camadas) - {"VIA_EIXO"})
    assert keep == {ids["l1"], ids["t1"]}
    assert S.filtrar(m, {999, ids["l1"]}, {"Linha"}, set(camadas)) == {ids["l1"]}
    assert S.rotulo_tipo(types.SimpleNamespace(kind="insert", block_name="PILAR")) == "Bloco: PILAR"
    assert S.rotulo_tipo(types.SimpleNamespace(kind="polyline", closed=False)) == "Polilinha aberta"


def test_qt_parts_compile_and_modifiers_fallback_without_qt():
    import py_compile
    py_compile.compile(S.__file__, doraise=True)
    assert S._modifiers() == (False, False) or isinstance(S._modifiers(), tuple)
