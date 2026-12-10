from types import SimpleNamespace as NS

from ui import cogo_tools as T


class Item:
    def __init__(self):
        self.visible = True

    def setVisible(self, v):
        self.visible = v


class View:
    def __init__(self, vp):
        self.vp = vp

    def width(self):
        return 1000

    def height(self):
        return 600

    def rect(self):
        return NS()

    def grab(self):
        if self.vp.fail:
            raise RuntimeError("grab falhou")
        self.vp.grabs.append((self.vp.state.grid, tuple(i.visible for i in self.vp.watch)))

    def update(self):
        pass

    def installEventFilter(self, f):
        self.vp.filters.append(f)

    def removeEventFilter(self, f):
        if f in self.vp.filters:
            self.vp.filters.remove(f)


QT = NS(PointF=lambda x, y: NS(x=lambda: x, y=lambda: y), pump=lambda: None, CACHE_BACKGROUND="CB", CACHE_NONE="CN")


class FakeVP:
    """Como o CADViewport real: metodos privados (_scene_at, _grid_step, _constrain) e propriedades zoom_level/units_per_pixel."""
    def __init__(self, st, watch, fail=False):
        self.state, self.fail, self.watch, self.grabs, self.resets = st, fail, watch, [], 0
        self.zoom_level, self.units_per_pixel = 250.0, 0.004
        self.osnap_provider = lambda pos, r: None
        self.filters, self.log = [], []

    def viewport(self):
        return self._v

    def _grid_step(self, s):
        return 0.05

    def _scene_at(self, p):
        return p

    def _constrain(self, p):
        return p

    def mapToScene(self, r):
        return NS(boundingRect=lambda: NS(left=lambda: 0.0, right=lambda: 4.0, top=lambda: 0.0, bottom=lambda: 2.4))

    def resetCachedContent(self):
        self.resets += 1

    def cacheMode(self):
        return "CN"

    def installEventFilter(self, f):
        self.filters.append(f)

    def removeEventFilter(self, f):
        if f in self.filters:
            self.filters.remove(f)

    def mousePressEvent(self, me):
        self.log.append(("press", me))

    def mouseReleaseEvent(self, me):
        self.log.append(("release", me))


def make_win(fail=False):
    pts = [NS(id=i, kind="point", points=[(i, i)]) for i in (1, 2, 3)]
    line = NS(id=9, kind="line", points=[(0, 0), (1, 1)])
    model = NS(entities={e.id: e for e in pts + [line]}, survey_points={})
    items = {e.id: [Item()] for e in pts}
    items[9] = [Item()]
    st = NS(grid=True, grid_style="dots")
    log = []
    vp = FakeVP(st, [items[1][0], items[9][0]], fail)
    vp._v = View(vp)
    win = NS(viewport=vp, state=st, model=model, adapter=NS(items=items), cli=NS(log=log.append, prompt=log.append))
    return win, log, items


def test_cache_lines_toggle_and_status():
    win, log, items = make_win()
    modes = []
    win.viewport.setCacheMode = modes.append
    assert T.cache_lines(win, [], QT)[0].startswith("Cache do fundo da grade: desligado")
    assert T.cache_lines(win, ["on"], QT) == ["Cache do fundo da grade: LIGADO."] and modes == ["CB"] and win.viewport.resets == 1
    assert T.cache_lines(win, ["OFF"], QT) == ["Cache do fundo da grade: DESLIGADO."] and modes == ["CB", "CN"]
    win.viewport.cacheMode = lambda: "CB"
    assert T.cache_lines(win, ["x"], QT)[0].startswith("Cache do fundo da grade: LIGADO. Uso")


def test_perf_safe_finds_private_viewport_methods_logs_progressively_and_restores():
    win, log, items = make_win()
    ticks = iter(range(0, 100000, 7))
    assert T.perf_safe(win, QT, clock=lambda: next(ticks) / 1000.0) == []
    txt = "\n".join(log)
    assert "vista 1000x600 px" in txt and "3 ponto(s)" in txt and "grade: passo 0.05" in txt and "OSNAP: provider" in txt
    assert "nao medida" not in txt and "nao medido" not in txt
    assert "repintura completa:" in txt and "sem a grade" in txt and "sem os pontos" in txt and "so os pontos" in txt and "Leitura:" in txt
    assert win.state.grid is True and all(it.visible for v in items.values() for it in v)
    assert any(g is False for g, _ in win.viewport.grabs) and any(v[0] is False for _, v in win.viewport.grabs)


def test_perf_reports_missing_methods_instead_of_crashing():
    win, log, items = make_win()
    del FakeVP._scene_at
    try:
        T.perf_safe(win, QT)
    finally:
        FakeVP._scene_at = lambda self, p: p
    assert any(ln.startswith("OSNAP: nao medido (FakeVP sem metodo 'sceneat'") for ln in log) and any("repintura completa:" in ln for ln in log)


def test_perf_safe_survives_a_failing_paint_and_skips_slow_variants():
    win, log, items = make_win(fail=True)
    assert T.perf_safe(win, QT) == [] and any(ln.startswith("COGOPERF: erro RuntimeError: grab falhou") for ln in log)
    win2, log2, _i = make_win()
    ticks = iter([0, 0.001, 0.002, 1.0, 2.0] + [3.0] * 20)
    T.perf_safe(win2, QT, clock=lambda: next(ticks), budget_ms=1.0)
    assert any("variantes puladas" in ln for ln in log2) and win2.state.grid is True


def test_pan_logic_follows_autocad():
    on = {"v": True}
    lg = T.PanLogic(lambda: on["v"])
    assert lg.decide("press", "left") == "pan_press" and lg.decide("release", "left") == "pan_release"
    assert lg.decide("press", "right") == "exit" and lg.decide("press", "middle") is None and lg.decide("release", "middle") is None
    for k in ("enter", "return", "space", "escape"):
        assert lg.decide("key", key=k) == "exit"
    assert lg.decide("key", key="a") is None and lg.decide("move") is None
    on["v"] = False
    assert lg.decide("press", "left") == "detach"


class FakeEv:
    def __init__(self, t, button=None, key=None, obj_pos=(10.0, 20.0)):
        self._t, self._b, self._k = t, button, key
        self.pos = obj_pos

    def type(self):
        return self._t

    def button(self):
        return self._b

    def key(self):
        return self._k

    def position(self):
        return self.pos

    def globalPosition(self):
        return (100.0, 200.0)

    def modifiers(self):
        return "mods"


class FakeQ:
    class QObject:
        def __init__(self, *a):
            pass
    EV_PRESS, EV_RELEASE, EV_KEY = "P", "R", "K"
    MIDDLE, NO_BUTTON, NO_MOD = "MID", "NOBTN", "NOMOD"
    key_name = staticmethod(lambda k: k)
    button_name = staticmethod(lambda b: b)
    QMouseEvent = staticmethod(lambda t, lp, gp, btn, btns, mods: ("QME", t, lp, gp, btn, btns, mods))


def make_pan():
    win, log, items = make_win()
    finished = []
    win.commands = NS(cmd=None, step=0, pts=None, cancel=lambda silent=False: None, cli=win.cli,
                      state=NS(begin_command=lambda n: log.append("begin " + n)))

    def finish():
        finished.append(1)
        win.commands.cmd = None
    win.commands.finish = finish
    return win, log, finished


def test_pan_start_translates_left_drag_into_middle_button_and_exits_like_autocad():
    win, log, finished = make_pan()
    T.pan_start(win, FakeQ)
    vp = win.viewport
    assert win.commands.cmd == "PAN" and len(vp.filters) == 2 and log[-1].startswith("Press Esc or Enter to exit") and "Command: PAN" in log
    f = vp.filters[0]
    assert f.eventFilter(vp.viewport(), FakeEv("P", "left")) is True
    kind, q = vp.log[-1]
    assert kind == "press" and q == ("QME", "P", (10.0, 20.0), (100.0, 200.0), "MID", "MID", "mods")
    assert f.eventFilter(vp.viewport(), FakeEv("R", "left")) is True
    kind, q = vp.log[-1]
    assert kind == "release" and q[1] == "R" and q[4] == "MID" and q[5] == "NOBTN"
    assert f.eventFilter(vp.viewport(), FakeEv("P", "middle")) is False and len(vp.log) == 2           # o meio segue o viewport
    assert f.eventFilter(object(), FakeEv("P", "left")) is False                                      # so o widget do viewport
    assert f.eventFilter(vp, FakeEv("K", key="x")) is False and win.commands.cmd == "PAN"
    assert f.eventFilter(vp, FakeEv("K", key="enter")) is True
    assert finished == [1] and win.commands.cmd is None and vp.filters == []


def test_pan_right_click_and_escape_exit_and_detach_when_command_changes():
    win, log, finished = make_pan()
    T.pan_start(win, FakeQ)
    vp = win.viewport
    f = vp.filters[0]
    assert f.eventFilter(vp.viewport(), FakeEv("P", "right")) is True and finished == [1] and vp.filters == []
    win2, log2, finished2 = make_pan()
    T.pan_start(win2, FakeQ)
    vp2 = win2.viewport
    f2 = vp2.filters[0]
    win2.commands.cmd = None                                    # ESC tratado pelo programa ou outro comando
    assert f2.eventFilter(vp2.viewport(), FakeEv("P", "left")) is False and vp2.filters == [] and not vp2.log and not finished2


def test_pan_survives_a_failing_synthetic_event():
    win, log, finished = make_pan()
    T.pan_start(win, FakeQ)
    vp = win.viewport
    vp.mousePressEvent = lambda me: (_ for _ in ()).throw(RuntimeError("sem QMouseEvent"))
    assert vp.filters[0].eventFilter(vp.viewport(), FakeEv("P", "left")) is False
    assert any(ln.startswith("PAN: erro (RuntimeError: sem QMouseEvent)") for ln in log) and finished == [1]
