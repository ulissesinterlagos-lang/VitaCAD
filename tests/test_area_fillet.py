import math
import types

import pytest

from core import area_fillet_cmd as C
from core import area_fillet_ops as O
from model.cad_model_ext import CADModelEx as Model


def test_poly_area_perimeter_and_intersection():
    sq = [(0, 0), (10, 0), (10, 10), (0, 10)]
    assert O.poly_area(sq) == pytest.approx(100.0) and O.poly_perimeter(sq, True) == pytest.approx(40.0)
    assert O.poly_perimeter(sq, False) == pytest.approx(30.0) and O.poly_area(sq[:2]) == 0.0
    (x, y), t, s = O.line_intersection((0, 0), (4, 0), (7, -3), (7, 3))
    assert (x, y) == pytest.approx((7.0, 0.0)) and t == pytest.approx(7 / 4) and s == pytest.approx(0.5)
    assert O.line_intersection((0, 0), (1, 0), (0, 1), (5, 1)) is None


def test_fillet_zero_extends_both_lines_to_the_corner():
    r = O.fillet_lines(((0, 0), (5, 0)), (2, 0), ((7, 2), (7, 10)), (7, 8), 0.0)
    assert r["corner"] == pytest.approx((7.0, 0.0)) and r["arc"] is None
    assert r["line1"][0] == (0, 0) and r["line1"][1] == pytest.approx((7.0, 0.0))
    assert r["line2"][0] == (7, 10) and r["line2"][1] == pytest.approx((7.0, 0.0))


def test_fillet_zero_trims_crossing_lines_on_the_clicked_side():
    r = O.fillet_lines(((0, 0), (10, 0)), (8, 0), ((5, -5), (5, 5)), (5, 3), 0.0)
    assert r["line1"][0] == (10, 0) and r["line1"][1] == pytest.approx((5.0, 0.0))
    assert r["line2"][0] == (5, 5) and r["line2"][1] == pytest.approx((5.0, 0.0))
    r2 = O.fillet_lines(((0, 0), (10, 0)), (2, 0), ((5, -5), (5, 5)), (5, -3), 0.0)
    assert r2["line1"][0] == (0, 0) and r2["line2"][0] == (5, -5)


def test_fillet_radius_trims_to_tangent_points_and_builds_arc():
    r = O.fillet_lines(((0, 0), (10, 0)), (8, 0), ((0, 0), (0, 10)), (0, 8), 2.0)
    assert r["line1"][0] == (10, 0) and r["line1"][1] == pytest.approx((2.0, 0.0))
    assert r["line2"][0] == (0, 10) and r["line2"][1] == pytest.approx((0.0, 2.0))
    t1, mid, t2 = r["arc"]
    assert t1 == pytest.approx((2.0, 0.0)) and t2 == pytest.approx((0.0, 2.0)) and mid == pytest.approx((2 - math.sqrt(2), 2 - math.sqrt(2)))
    assert r["tangent"] == pytest.approx(2.0) and r["delta_deg"] == pytest.approx(90.0)


def test_fillet_errors():
    assert O.fillet_lines(((0, 0), (5, 0)), (1, 0), ((0, 1), (5, 1)), (1, 1), 0.0)["error"] == "paralelas"
    assert O.fillet_lines(((0, 0), (10, 0)), (8, 0), ((0, 0), (0, 10)), (0, 8), 20.0)["error"] == "grande"
    assert O.fillet_lines(((0, 0), (10, 0)), (10, 0), ((10, 0), (10, 10)), (10, 8), 0.0)["error"] == "degenerada"
    assert "error" not in O.fillet_lines(((0, 0), (10, 0)), (8, 0), ((10, 0), (10, 10)), (10, 8), 0.0)


def test_area_of_entities():
    m = Model()
    p = m.polyline([(0, 0), (10, 0), (10, 10), (0, 10)], closed=True)
    c = m.circle((0, 0), 1.0)
    o = m.polyline([(0, 0), (5, 0), (5, 5)], closed=False)
    a, per, n = O.area_of_entities(m, {p, c, o, 9999})
    assert n == 2 and a == pytest.approx(100.0 + math.pi) and per == pytest.approx(40.0 + 2 * math.pi + 10.0)


class Sig:
    def __init__(self):
        self.fns = []

    def connect(self, f):
        self.fns.append(f)

    def disconnect(self, f):
        if f not in self.fns:
            raise TypeError("nao conectado")
        self.fns.remove(f)


class Pt:
    def __init__(self, x, y):
        self._x, self._y = float(x), float(y)

    def x(self):
        return self._x

    def y(self):
        return self._y


class Cli:
    def __init__(self):
        self.lines, self.prompts = [], []
        self.command_submitted, self.cancel_requested = Sig(), Sig()

    def log(self, s):
        self.lines.append(s)

    def prompt(self, s):
        self.prompts.append(s)


class Adapter:
    def __init__(self):
        self.sel, self.added = set(), []

    def set_selection(self, ids):
        self.sel = set(ids)

    def add(self, i):
        self.added.append(i)


class State:
    def __init__(self):
        self.base_point, self.active_command = None, None

    def begin_command(self, n):
        self.active_command = n

    def end_command(self):
        self.active_command = None


class CM:
    def __init__(self):
        self.model, self.adapter, self.cli, self.state = Model(), Adapter(), Cli(), State()
        self.viewport = types.SimpleNamespace(units_per_pixel=0.1, point_clicked=Sig(), cancel_command=Sig(), selection_requested=Sig())
        self._cmd, self._step, self._pts, self._sel = None, 0, [], set()
        self.undo, self.original_points, self.original_start, self.selections = 0, [], [], []
        self.viewport.point_clicked.connect(self.on_point)
        self.viewport.selection_requested.connect(self.on_selection)
        self.cli.command_submitted.connect(self.submit)

    def start(self, token):
        self.original_start.append(token)

    def submit(self, text):
        t = (text or "").strip()
        if self._cmd is None:
            self.start(t)
            return
        if not t:
            self._confirm_command()
            return
        try:
            x, y = [float(v) for v in t.split(",")]
        except ValueError:
            self.cli.log("coordenada invalida")
            return
        self.on_point(Pt(x, y))

    def on_point(self, p):
        self.original_points.append((p.x(), p.y()))

    def on_selection(self, rect, crossing):
        self.selections.append((rect, crossing))

    def push_undo(self):
        self.undo += 1

    def _confirm_command(self):
        pass

    def cancel(self, silent=False):
        self._finish(None if silent else "*Cancel*")

    def _finish(self, msg=None):
        self._cmd, self._step, self._pts, self._sel = None, 0, [], set()
        self.state.end_command()
        if msg:
            self.cli.log(msg)


def make(monkeypatch=None):
    from core import preview_shapes as PS
    if monkeypatch is not None:
        monkeypatch.setattr(PS, "shapes", PS.shapes)
        monkeypatch.setattr(PS, "_afc_patched", False, raising=False)
    cm = CM()
    C.install(types.SimpleNamespace(commands=cm, viewport=cm.viewport, cli=cm.cli, state=cm.state))
    return cm


def click(cm, x, y):
    cm.viewport.point_clicked.fns[-1](Pt(x, y))


def typ(cm, text):
    cm.cli.command_submitted.fns[-1](text)


def enter(cm):
    cm._confirm_command()


def last(cm):
    return cm.cli.lines[-1]


def test_area_by_points_ghost_and_report(monkeypatch):
    cm = make(monkeypatch)
    cm.start("AREA")
    assert cm._cmd == "AREACALC" and "Specify first corner point" in cm.cli.prompts[-1] and cm.state.pick_only is False
    for p in ((0, 0), (10, 0), (10, 10), (0, 10)):
        click(cm, *p)
    assert len(cm._pts) == 4 and "next corner point" in cm.cli.prompts[-1] and cm.original_points == []
    from core import preview_shapes as PS
    pr = PS.shapes("AREACALC", 1, [(0, 0), (10, 0), (10, 10)], (0, 10))
    assert ("poly", [(0, 0), (10, 0), (10, 10)], "fixed") in pr and ("line", (10, 10), (0, 10), "rubber") in pr and ("line", (0, 10), (0, 0), "aux") in pr
    assert [p for p in pr if p[0] == "label"][0][2] == "A = 100 m2   P = 40 m"
    enter(cm)
    assert cm._cmd is None and "Area = 100 m2 (0.01 ha)  |  Perimetro = 40 m  |  vertices: 4" in last(cm)
    assert cm.state.pick_only is False


def test_area_needs_three_points_and_undo(monkeypatch):
    cm = make(monkeypatch)
    cm.start("AA")
    click(cm, 0, 0)
    click(cm, 5, 0)
    enter(cm)
    assert cm._cmd == "AREACALC" and "pelo menos 3" in last(cm)
    click(cm, 5, 5)
    typ(cm, "u")
    assert len(cm._pts) == 2 and "removido" in last(cm)
    typ(cm, "U")
    typ(cm, "U")
    assert cm._ar.phase == "start" and cm._pts == []
    click(cm, 0, 0)
    click(cm, 4, 0)
    click(cm, 4, 3)
    typ(cm, "c")
    assert cm._cmd is None and "Area = 6 m2" in last(cm)


def test_area_typed_coordinates_and_relative_base_point(monkeypatch):
    cm = make(monkeypatch)
    cm.start("AREA")
    typ(cm, "0,0")
    typ(cm, "3,0")
    typ(cm, "3,4")
    assert [(p.x(), p.y()) for p in cm._pts] == [(0, 0), (3, 0), (3, 4)] and (cm.state.base_point.x(), cm.state.base_point.y()) == (3, 4)
    enter(cm)
    assert "Area = 6 m2" in last(cm)
    cm.start("AREA")
    typ(cm, "lixo")
    assert "coordenada invalida" in last(cm) and cm._cmd == "AREACALC"


def test_area_add_and_subtract_accumulate(monkeypatch):
    cm = make(monkeypatch)
    cm.start("AREA")
    typ(cm, "a")
    assert "(ADD)" in cm.cli.prompts[-1] and "Subtract" in cm.cli.prompts[-1]
    for p in ((0, 0), (10, 0), (10, 10), (0, 10)):
        click(cm, *p)
    enter(cm)
    assert cm._cmd == "AREACALC" and "Area total acumulada = 100 m2" in last(cm) and cm._ar.phase == "start" and cm._pts == []
    typ(cm, "S")
    assert "(SUBTRACT)" in cm.cli.prompts[-1]
    for p in ((2, 2), (4, 2), (4, 4), (2, 4)):
        click(cm, *p)
    enter(cm)
    assert "Area total acumulada = 96 m2" in last(cm)
    enter(cm)
    assert cm._cmd is None and "Area total acumulada = 96 m2" in last(cm) and "2 medicao" in last(cm)


def test_area_object_mode_all_circle_and_polyline(monkeypatch):
    cm = make(monkeypatch)
    cm.model.polyline([(0, 0), (10, 0), (10, 10), (0, 10)], closed=True)
    cm.model.circle((50, 50), 1.0)
    cm.model.line((0, 0), (1, 1))
    cm.start("AREA O")
    assert cm._ar.phase == "object" and cm.state.pick_only is True and cm._step == 0 and "Select objects" in cm.cli.prompts[-1]
    click(cm, 1, 1)
    assert cm.original_points == [(1, 1)]
    typ(cm, "all")
    assert len(cm._sel) == 2 and cm.adapter.sel == cm._sel
    cm.on_selection("rect", True)
    assert cm.selections == [("rect", True)]
    enter(cm)
    assert cm._cmd is None and "Area = %s m2" % C.fmt(100.0 + math.pi) in last(cm) and "objetos fechados: 2" in last(cm) and cm.state.pick_only is False


def test_area_object_mode_errors_and_window_selection_ignored_in_point_mode(monkeypatch):
    cm = make(monkeypatch)
    cm.model.line((0, 0), (1, 1))
    cm.start("AREA")
    typ(cm, "O")
    enter(cm)
    assert "Nothing selected" in last(cm)
    cm._sel = {1}
    enter(cm)
    assert "Nenhum objeto fechado" in last(cm)
    typ(cm, "xyz")
    assert "Selecione por clique" in last(cm)
    cm.start("AREA")
    cm.on_selection("r", False)
    assert "so no modo Object" in last(cm) and cm.selections == []


def two_lines(cm, a=((0, 0), (5, 0)), b=((7, 2), (7, 10))):
    return cm.model.line(*a), cm.model.line(*b)


def test_fillet_pick_cursor_ghost_selection_and_radius_zero_joins(monkeypatch):
    cm = make(monkeypatch)
    i1, i2 = two_lines(cm)
    cm.start("F")
    assert cm._cmd == "FILLET" and cm.state.pick_only is True and "Select first line" in cm.cli.prompts[-1]
    click(cm, 2, 0)
    assert cm.adapter.sel == {i1} and len(cm._pts) == 2 and "Select second line" in cm.cli.prompts[-1] and cm.state.pick_only is True
    from core import preview_shapes as PS
    assert PS.shapes("FILLET", 1, [(0, 0), (5, 0)], (1, 1)) == [("line", (0, 0), (5, 0), "rubber")]
    click(cm, 7, 8)
    assert cm.adapter.sel == {i1, i2} and "Specify fillet radius <0>" in cm.cli.prompts[-1] and cm.state.pick_only is False
    typ(cm, "0")
    assert cm._cmd is None and cm.undo == 1 and cm._fillet_radius == 0.0
    e1, e2 = cm.model.entities[i1], cm.model.entities[i2]
    assert e1.points[0] == (0, 0) and e1.points[1] == pytest.approx((7.0, 0.0)) and e2.points[0] == (7, 10) and e2.points[1] == pytest.approx((7.0, 0.0))
    assert "linhas unidas no canto" in last(cm) and set(cm.adapter.added) == {i1, i2} and cm.state.pick_only is False


def test_fillet_remembers_radius_and_builds_real_arc_on_line_layer(monkeypatch):
    cm = make(monkeypatch)
    if hasattr(cm.model, "add_layer"):
        cm.model.add_layer("PAREDES", "FFFFFF", "CONTINUOUS", 0.25)
    i1, i2 = two_lines(cm, ((0, 0), (10, 0)), ((0, 0), (0, 10)))
    cm.model.entities[i1].layer = "PAREDES"
    cm.start("FILLET")
    click(cm, 8, 0)
    click(cm, 0, 8)
    typ(cm, "2")
    arcs = [e for e in cm.model.entities.values() if e.kind == "arc"]
    assert len(arcs) == 1 and arcs[0].layer == "PAREDES" and arcs[0].points[0] == pytest.approx((2.0, 0.0)) and arcs[0].points[2] == pytest.approx((0.0, 2.0))
    assert cm.model.entities[i1].points[1] == pytest.approx((2.0, 0.0)) and "FILLET R=2" in last(cm) and "delta=90.00" in last(cm)
    two_lines(cm, ((20, 0), (30, 0)), ((20, 0), (20, 10)))
    cm.start("FILLET")
    assert "<R=2>" in cm.cli.prompts[-1]
    click(cm, 28, 0)
    click(cm, 20, 8)
    assert cm._cmd is None and cm.undo == 2 and sum(1 for e in cm.model.entities.values() if e.kind == "arc") == 2


def test_fillet_change_radius_with_r_and_errors_keep_geometry(monkeypatch):
    cm = make(monkeypatch)
    i1, i2 = two_lines(cm, ((0, 0), (5, 0)), ((0, 1), (5, 1)))
    cm.start("F")
    typ(cm, "r")
    assert "Specify fillet radius" in cm.cli.prompts[-1]
    typ(cm, "1,5")
    assert cm._fillet_radius == 1.5 and "Select first line" in cm.cli.prompts[-1] and "Raio = 1.5" in last(cm)
    click(cm, 1, 0)
    click(cm, 1, 1)
    assert cm._cmd is None and "paralelas" in last(cm) and cm.undo == 0 and cm.model.entities[i1].points == [(0.0, 0.0), (5.0, 0.0)]
    cm.start("F")
    typ(cm, "-1")
    assert "negativo" in last(cm)
    typ(cm, "abc")
    assert "Selecione uma LINE" in last(cm)
    enter(cm)
    assert cm._cmd is None


def test_fillet_rejects_non_lines_same_line_and_window(monkeypatch):
    cm = make(monkeypatch)
    i1 = cm.model.line((0, 0), (5, 0))
    cm.model.circle((50, 50), 2)
    cm.start("F")
    click(cm, 50, 52)
    assert "Selecione uma LINE" in last(cm) and cm._fi.ids == []
    click(cm, 1, 0)
    click(cm, 2, 0)
    assert "diferente" in last(cm) and cm._fi.ids == [i1]
    cm.on_selection("r", True)
    assert "por clique" in last(cm) and cm.selections == []
    click(cm, 900, 900)
    assert "Selecione uma LINE" in last(cm)


def test_fillet_inline_radius_argument_and_enter_at_radius_prompt(monkeypatch):
    cm = make(monkeypatch)
    cm.start("FILLET 3")
    assert cm._fillet_radius == 3.0 and "Select first line" in cm.cli.prompts[-1]
    cm._fillet_radius = None
    cm._finish()
    two_lines(cm, ((0, 0), (10, 0)), ((0, 0), (0, 10)))
    cm.start("F")
    click(cm, 8, 0)
    click(cm, 0, 8)
    assert cm._fi.phase == "radius"
    enter(cm)
    assert cm._cmd is None and cm._fillet_radius == 0.0 and "R=0" in last(cm)


def test_install_is_idempotent_rewires_signals_and_passes_other_commands(monkeypatch):
    cm = make(monkeypatch)
    vp, cli = cm.viewport, cm.cli
    assert len(vp.point_clicked.fns) == 1 and cm.on_point in vp.point_clicked.fns and cm.submit in cli.command_submitted.fns and cm.on_selection in vp.selection_requested.fns
    before = (cm.start, cm.on_point)
    C.install(types.SimpleNamespace(commands=cm, viewport=vp, cli=cli, state=cm.state))
    assert (cm.start, cm.on_point) == before and len(vp.point_clicked.fns) == 1
    cm.start("LINE")
    assert cm.original_start == ["LINE"] and cm._cmd is None
    click(cm, 1, 1)
    assert cm.original_points == [(1, 1)]
    cm.start("AREA")
    cm.start("F")
    assert cm._cmd == "FILLET" and cm._ar is None and cm._fi is not None
    cm.cancel()
    assert cm._fi is None and cm.state.pick_only is False and last(cm) == "*Cancel*"


def test_install_survives_broken_window(capsys):
    C.install(types.SimpleNamespace())
    assert "AREA/FILLET indisponivel" in capsys.readouterr().out


def test_viewport_and_main_are_patched():
    import os
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    vp = open(os.path.join(here, "cad_viewport.py"), encoding="utf-8").read()
    assert 'getattr(self.state, "pick_only", False)' in vp and vp.index("pick_only") < vp.index("for deg in self.state.isoplane.angles")
    m = open(os.path.join(here, "main.py"), encoding="utf-8").read()
    assert "area_fillet_cmd.install(win)" in m and m.index("area_fillet_cmd.install(win)") < m.index("win.show()")
