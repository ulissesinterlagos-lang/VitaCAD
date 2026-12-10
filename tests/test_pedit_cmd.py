import math
import sys
import types

import pytest

from core import pedit_cmd as C
from model.cad_model_ext import CADModelEx as Model


class Pt:
    def __init__(self, x, y): self._x, self._y = float(x), float(y)
    def x(self): return self._x
    def y(self): return self._y
    def __eq__(self, o): return isinstance(o, Pt) and (self._x, self._y) == (o._x, o._y)
    def __hash__(self): return hash((self._x, self._y))


class Sig:
    def __init__(self): self.fns = []
    def connect(self, f): self.fns.append(f)
    def disconnect(self, f):
        if f not in self.fns:
            raise TypeError("nao conectado")
        self.fns.remove(f)
    def emit(self, *a):
        for f in list(self.fns):
            f(*a)


class Cli:
    def __init__(self): self.lines, self.prompts, self.command_submitted, self.cancel_requested = [], [], Sig(), Sig()
    def log(self, s): self.lines.append(s)
    def prompt(self, s): self.prompts.append(s)


class Adapter:
    def __init__(self): self.sel, self.refreshed, self.removed = set(), [], []
    def set_selection(self, ids): self.sel = set(ids)
    def refresh(self, ids): self.refreshed.append(list(ids))
    def remove(self, ids): self.removed.append(list(ids))
    def sync(self): pass


class State:
    def __init__(self): self.base_point, self.active = None, None
    def begin_command(self, n): self.active = n
    def end_command(self): self.active = None


class CM:
    """Imita o contrato do CommandManager real usado pelo PEDIT/MULTIPLE."""

    def __init__(self):
        self.model, self.adapter, self.cli, self.state = Model(), Adapter(), Cli(), State()
        self.viewport = types.SimpleNamespace(units_per_pixel=0.1, point_clicked=Sig(), cancel_command=Sig())
        self._cmd, self._step, self._pts, self._sel = None, 0, [], set()
        self._undo, self.started = [], []
        self.viewport.point_clicked.connect(self.on_point)
        self.viewport.cancel_command.connect(self.cancel)
        self.cli.cancel_requested.connect(self.cancel)
        self.cli.command_submitted.connect(self.submit)
        self.cli.repeat_last_requested = Sig()
        self.cli.repeat_last_requested.connect(self.repeat_last)

    def repeat_last(self): self.started.append("REPEAT")

    def confirm(self):
        self._confirm_command() if self._cmd else self.repeat_last()

    def _push_undo(self): self._undo.append(self.model.snapshot())

    def undo(self):
        if not self._undo:
            self.cli.log("Nothing to undo.")
            return
        self.model.restore(self._undo.pop())
        self.cli.log("Undo.")

    def start(self, token):
        t = (token or "").strip().upper()
        if t in ("LINE", "L", "DIST", "DI", "CIRCLE"):
            self.cancel(silent=True)
            self._cmd = {"L": "LINE", "DI": "DIST"}.get(t, t)
            self._step, self._pts, self._sel = 0, [], set()
            self.state.begin_command(self._cmd)
            self.started.append(self._cmd)
            return
        self.cli.log('Unknown command "%s".' % token)

    def _finish(self, msg=None):
        self._cmd, self._step, self._pts, self._sel = None, 0, [], set()
        self.state.end_command()
        if msg:
            self.cli.log(msg)

    def cancel(self, silent=False): self._finish(None if silent else "*Cancel*")

    def submit(self, text):
        t = (text or "").strip()
        if self._cmd is None:
            if t:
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

    def _confirm_command(self):
        if self._cmd in ("LINE", "DIST"):
            self._finish()

    def on_point(self, p):
        if self._cmd == "DIST":
            if self._step == 0:
                self._pts, self._step = [p], 1
            else:
                a = self._pts[0]
                self._finish("Distance = %.4f" % math.hypot(p.x() - a.x(), p.y() - a.y()))
        elif self._cmd == "LINE":
            if self._step == 0:
                self._pts, self._step = [p], 1
            else:
                self.model.line((self._pts[-1].x(), self._pts[-1].y()), (p.x(), p.y()))
                self._pts.append(p)


class Win:
    def __init__(self):
        self.commands = CM()
        self.viewport, self.cli = self.commands.viewport, self.commands.cli


def canon(t):
    return {"DIST": "DIST", "DI": "DIST", "LINE": "LINE", "L": "LINE"}.get(str(t).upper())


@pytest.fixture
def w():
    win = Win()
    C.install(win, canon, defer=lambda f: f())
    return win


def ids_of(cm, kind): return [i for i, e in cm.model.entities.items() if e.kind == kind]


def clk(w, x, y): w.viewport.point_clicked.emit(Pt(x, y))
def typ(w, t): w.cli.command_submitted.emit(t)


def test_install_idempotent_and_rewires_signals(w):
    cm = w.commands
    assert cm.on_point in w.viewport.point_clicked.fns and cm.cancel in w.viewport.cancel_command.fns
    assert cm.submit in w.cli.command_submitted.fns and cm.cancel in w.cli.cancel_requested.fns
    before = (cm.start, cm.on_point)
    C.install(w, canon, defer=lambda f: f())
    assert (cm.start, cm.on_point) == before
    assert len(w.viewport.point_clicked.fns) == 1


def test_pedit_convert_line_close_and_summary(w):
    cm = w.commands
    cm.model.line((0, 0), (10, 0))
    cm.model.line((10, 0), (10, 10))
    typ(w, "PEDIT")
    assert cm._cmd == "PEDIT" and "Select polyline" in cm.cli.prompts[-1]
    clk(w, 5, 0.1)
    assert "Convert to polyline" in cm.cli.prompts[-1]
    typ(w, "")
    e = cm.model.entities[1]
    assert e.kind == "polyline" and "Convertido" in " ".join(cm.cli.lines)
    assert "Enter an option [Close/" in cm.cli.prompts[-1]
    typ(w, "j")
    assert "Select objects to join" in cm.cli.prompts[-1]
    clk(w, 10, 5)
    typ(w, "")
    assert len(ids_of(cm, "polyline")) == 1 and 2 not in cm.model.entities
    assert cm.model.entities[1].points == [(0.0, 0.0), (10.0, 0.0), (10.0, 10.0)]
    typ(w, "c")
    assert cm.model.entities[1].closed and "Open" in cm.cli.prompts[-1]
    typ(w, "c")
    assert "Ja esta fechada" in " | ".join(cm.cli.lines[-3:])
    typ(w, "u")                                                  # desfaz o fechamento
    assert not cm.model.entities[1].closed
    typ(w, "x")
    assert cm._cmd is None and cm._pe is None


def test_pedit_decline_convert_exits(w):
    cm = w.commands
    cm.model.line((0, 0), (10, 0))
    typ(w, "PE")
    clk(w, 5, 0)
    typ(w, "n")
    assert cm._cmd is None and cm.model.entities[1].kind == "line"


def test_pedit_arc_conversion_notes_approximation(w):
    cm = w.commands
    cm.model.arc((0, 0), (5, 5), (10, 0))
    typ(w, "PEDIT")
    clk(w, 5, 5)
    typ(w, "y")
    assert cm.model.entities[1].kind == "polyline" and any("aproximado" in l for l in cm.cli.lines)


def test_pedit_closed_loop_join_all_with_tolerance(w):
    cm = w.commands
    cm.model.polyline([(0, 0), (10, 0)])
    cm.model.line((10, 0), (10, 10))
    cm.model.arc((10, 10), (5, 15), (0, 10))
    cm.model.line((0, 10), (0, 0.0004))
    typ(w, "PEDIT")
    clk(w, 5, 0)
    typ(w, "J")
    typ(w, "T 0,001")
    assert "Tolerancia de uniao = 0.001" in cm.cli.lines[-1]
    typ(w, "ALL")
    e = cm.model.entities[1]
    assert e.closed and len(ids_of(cm, "line")) == 0 and len(ids_of(cm, "arc")) == 0
    assert any("FECHADA" in l and "aproximados" in l for l in cm.cli.lines)
    typ(w, "x")


def test_pedit_join_nothing_touches(w):
    cm = w.commands
    cm.model.polyline([(0, 0), (10, 0)])
    cm.model.line((50, 50), (60, 60))
    typ(w, "PEDIT")
    clk(w, 5, 0)
    typ(w, "J")
    clk(w, 55, 55)
    typ(w, "")
    assert "Nenhum objeto toca" in " | ".join(cm.cli.lines[-3:]) and len(cm.model.entities) == 2 and cm._cmd == "PEDIT"
    typ(w, "x")


def test_pedit_reverse_vertex_insert_move_delete(w):
    cm = w.commands
    cm.model.polyline([(0, 0), (10, 0), (10, 10)])
    typ(w, "PEDIT")
    clk(w, 5, 0)
    typ(w, "R")
    assert cm.model.entities[1].points[0] == (10.0, 10.0)
    typ(w, "R")
    typ(w, "I")
    clk(w, 5, 0.3)
    assert cm.model.entities[1].points[1] == (5.0, 0.3)
    typ(w, "")                                                   # Enter volta as opcoes
    assert cm._cmd == "PEDIT" and cm._pe.stage == "options"
    typ(w, "M")
    clk(w, 10, 0)                                                # escolhe o vertice
    assert "new location" in cm.cli.prompts[-1]
    typ(w, "12,-1")                                              # coordenada digitada cai no on_point
    assert cm.model.entities[1].points[2] == (12.0, -1.0)
    typ(w, "")
    typ(w, "D")
    clk(w, 5, 0.3)
    assert len(cm.model.entities[1].points) == 3
    clk(w, 50, 50)
    assert "Nenhum vertice" in cm.cli.lines[-1]
    typ(w, "")
    typ(w, "L")
    assert "comprimento" in cm.cli.lines[-1]
    typ(w, "x")


def test_pedit_delete_blocked_when_too_few(w):
    cm = w.commands
    cm.model.polyline([(0, 0), (10, 0)])
    typ(w, "PEDIT")
    clk(w, 5, 0)
    typ(w, "D")
    clk(w, 0, 0)
    assert len(cm.model.entities[1].points) == 2 and "Nao da para remover" in cm.cli.lines[-1]


def test_pedit_unsupported_and_invalid_options(w):
    cm = w.commands
    cm.model.polyline([(0, 0), (10, 0)])
    typ(w, "PEDIT")
    clk(w, 5, 0)
    typ(w, "W")
    assert "nao suportada" in cm.cli.lines[-1]
    typ(w, "zzz")
    assert "invalida" in cm.cli.lines[-1]
    typ(w, "x")


def test_pedit_preselection_and_multiple_mode(w):
    cm = w.commands
    cm.model.line((0, 0), (10, 0))
    cm.model.line((10, 0), (10, 10))
    cm.model.circle((50, 50), 3)
    cm._sel = {1, 2}                                             # selecionado antes (noun-verb)
    typ(w, "PEDIT")
    assert cm._pe.multiple and "Close/Open/Join/Reverse" in cm.cli.prompts[-1]
    assert {e.kind for i, e in cm.model.entities.items() if i in (1, 2)} == {"polyline"}
    typ(w, "J")
    assert len(ids_of(cm, "polyline")) == 1 and cm.model.entities[1].points == [(0.0, 0.0), (10.0, 0.0), (10.0, 10.0)]
    typ(w, "x")


def test_pedit_multiple_click_toggle_and_close(w):
    cm = w.commands
    cm.model.polyline([(0, 0), (10, 0), (10, 10)])
    cm.model.polyline([(20, 0), (30, 0), (30, 10)])
    typ(w, "PEDIT M")
    clk(w, 5, 0)
    clk(w, 25, 0)
    clk(w, 25, 0)                                                # alterna: remove
    assert cm._pe.ids == [1]
    clk(w, 25, 0)
    typ(w, "")
    typ(w, "C")
    assert cm.model.entities[1].closed and cm.model.entities[2].closed
    typ(w, "I")
    assert "invalida" in cm.cli.lines[-1]                        # vertices so em modo unico
    typ(w, "x")


def test_pedit_all_rejects_unsupported_and_locked(w):
    cm = w.commands
    cm.model.circle((0, 0), 3)
    typ(w, "PEDIT")
    typ(w, "ALL")
    assert "Nenhuma linha" in cm.cli.lines[-1]
    clk(w, 3, 0)
    assert "nao suportado" in cm.cli.lines[-1]
    clk(w, 99, 99)
    assert cm.cli.lines[-1] == "0 found"
    cm.cancel()
    assert cm._cmd is None and cm._pe is None


def test_pedit_esc_cancels_and_undo_chain(w):
    cm = w.commands
    cm.model.polyline([(0, 0), (10, 0), (10, 10)])
    typ(w, "PEDIT")
    clk(w, 5, 0)
    typ(w, "C")
    w.viewport.cancel_command.emit()
    assert cm._cmd is None and cm.model.entities[1].closed


def test_dist_multiple_sums_and_total(w):
    cm = w.commands
    typ(w, "DIST")
    clk(w, 0, 0)
    typ(w, "M")
    assert cm._chain is not None and "Undo/Close/Total" in cm.cli.prompts[-1]
    clk(w, 3, 4)
    clk(w, 3, 14)
    clk(w, 3, 14)                                                # repetido: ignorado
    assert cm._chain.total == pytest.approx(15.0) and "acumulado 15.0000" in cm.cli.lines[-2]
    typ(w, "U")
    assert cm._chain.total == pytest.approx(5.0) and cm._pts == [Pt(3, 4)]
    typ(w, "3,14")                                               # coordenada digitada
    assert cm._chain.total == pytest.approx(15.0)
    typ(w, "")
    assert cm._cmd is None and "Distancia total = 15.0000 em 2 trecho(s)" in cm.cli.lines[-1]
    assert "dX = 3.0000, dY = 14.0000" in cm.cli.lines[-1]


def test_dist_multiple_command_and_option_forms(w):
    cm = w.commands
    typ(w, "MULTIPLE DIST")
    clk(w, 0, 0)
    assert cm._chain is not None
    clk(w, 10, 0)
    clk(w, 10, 10)
    typ(w, "C")                                                  # fecha no primeiro ponto
    assert "Distancia total = 34.1421 em 3 trecho(s)" in cm.cli.lines[-1] and cm._cmd is None
    typ(w, "DI M")
    clk(w, 0, 0)
    clk(w, 1, 0)
    typ(w, "T")
    assert "Distancia total = 1.0000 em 1 trecho(s)" in cm.cli.lines[-1]


def test_dist_plain_unchanged(w):
    cm = w.commands
    typ(w, "DIST")
    clk(w, 0, 0)
    clk(w, 3, 4)
    assert cm._cmd is None and cm.cli.lines[-1] == "Distance = 5.0000" and cm._chain is None


def test_dist_prompt_mentions_multiple(monkeypatch):
    import core
    cmm = types.ModuleType("core.command_manager")
    cmm.PROMPTS = {("DIST", 1): "x"}
    cmm.ALIASES = {"DIST": "DIST"}
    # install() faz "from core import command_manager": isso le o atributo do pacote `core`,
    # entao o modulo falso precisa ser trocado nos dois lugares (monkeypatch desfaz ao final).
    monkeypatch.setitem(sys.modules, "core.command_manager", cmm)
    monkeypatch.setattr(core, "command_manager", cmm, raising=False)
    win = Win()
    C.install(win, canon, defer=lambda f: f())
    assert "Multiple" in cmm.PROMPTS[("DIST", 1)]


def test_multiple_repeats_command_until_esc(w):
    cm = w.commands
    typ(w, "MULTIPLE LINE")
    assert cm._cmd == "LINE" and cm._multi
    clk(w, 0, 0)
    clk(w, 5, 0)
    typ(w, "")                                                   # Enter encerra a LINE -> reinicia sozinho
    assert cm._cmd == "LINE" and cm._step == 0 and cm.started.count("LINE") >= 2
    clk(w, 0, 5)
    clk(w, 5, 5)
    typ(w, "")
    assert len(ids_of(cm, "line")) == 2 and cm._cmd == "LINE"
    w.cli.cancel_requested.emit()                                # Esc encerra
    assert cm._cmd is None and cm._multi is None
    typ(w, "")
    assert cm._cmd is None


def test_multiple_stops_when_other_command_started_or_invalid(w):
    cm = w.commands
    cm.start("MULT LINE")                                        # menus/barras chamam cm.start direto
    cm.start("CIRCLE")
    assert cm._multi is None and cm._cmd == "CIRCLE"
    cm.start("MULTIPLE bogus")
    assert cm._multi is None and "nao pode ser repetido" in cm.cli.lines[-1]
    cm.start("MULTIPLE")
    assert "Uso: MULTIPLE" in cm.cli.lines[-1]


def test_aliases_exported_for_suggestions():
    assert C.PEDIT_ALIASES["PE"] == "PEDIT" and C.MULTIPLE_ALIASES["MULT"] == "MULTIPLE"


def test_space_on_empty_line_acts_as_enter_in_chain_and_pedit_only(w):
    cm = w.commands
    cm.model.polyline([(0, 0), (10, 0)])
    typ(w, "MULTIPLE DIST")
    clk(w, 0, 0)
    clk(w, 3, 4)
    w.cli.repeat_last_requested.emit()
    assert cm._cmd is None and "Distancia total = 5.0000" in cm.cli.lines[-1] and "REPEAT" not in cm.started
    typ(w, "PEDIT")
    w.cli.repeat_last_requested.emit()                           # Enter na selecao vazia encerra
    assert cm._cmd is None and "REPEAT" not in cm.started
    w.cli.repeat_last_requested.emit()                           # ocioso: comportamento original
    assert cm.started[-1] == "REPEAT"
