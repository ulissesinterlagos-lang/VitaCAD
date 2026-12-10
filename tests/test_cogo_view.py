from types import SimpleNamespace as NS

import pytest

from ui import cogo_view as V


def test_max_scale_depends_on_the_visible_coordinate():
    assert V.max_scale_for(7926106.0, 1e4) == pytest.approx(1.8e9 / 7926106.0)
    assert V.max_scale_for(511032.0, 1e4) == pytest.approx(3522.2, rel=1e-3)
    assert V.max_scale_for(0.0, 1e4) == 1e4 and V.max_scale_for(10.0, 1e4) == 1e4
    assert V.max_scale_for(1e12, 1e4) == pytest.approx(0.0018)
    # o que o usuario viu: 1434 px/m em Y=7,9e6 estoura 32 bits; 227 px/m nao
    assert 7926106.0 * 1434 > 2 ** 31 and 7926106.0 * V.max_scale_for(7926106.0, 1e4) < 2 ** 31


def test_finish_cm_uses_whatever_name_the_manager_has():
    calls = []
    cm = NS(_finish=lambda: calls.append("f"), cmd="PAN", step=2, pts=[1], state=NS(end_command=lambda: calls.append("end")))
    assert V.finish_cm(cm) is True and calls == ["f"]
    cm2 = NS(cmd="PAN", step=2, pts=[1], state=NS(end_command=lambda: calls.append("end")))
    assert V.finish_cm(cm2) is False and (cm2.cmd, cm2.step, cm2.pts) == (None, 0, []) and calls[-1] == "end"
    cm3 = NS(cmd="PAN", step=2, pts=[1], state=NS())                         # sem end_command: nao pode levantar
    assert V.finish_cm(cm3) is False and cm3.cmd is None

    def boom():
        raise RuntimeError("x")
    cm4 = NS(finish=boom, cmd="PAN", step=0, pts=[], state=NS())
    assert V.finish_cm(cm4) is False and cm4.cmd is None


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


class P:
    def __init__(self, x, y):
        self.x, self.y = x, y

    def __sub__(self, o):
        return P(self.x - o.x, self.y - o.y)


class FakeVP:
    MAX_SCALE = 1e4

    def __init__(self, scale=1.0, region=(0.0, 0.0, 10.0, 10.0)):
        self.m11, self.region, self.scaled, self.moved, self.commits = scale, region, [], [], 0

    def viewport(self):
        return NS(rect=lambda: None, width=lambda: 800, height=lambda: 600)

    def mapToScene(self, r):
        return NS(boundingRect=lambda: Rect(*self.region))

    def transform(self):
        return NS(m11=lambda: self.m11)

    def _scene_at(self, p):
        return P(p.x, p.y)

    def _to_view(self, p):
        return P(p.x + 1, p.y + 1)

    def translate_pixels(self, d):
        self.moved.append((d.x, d.y))

    def scale(self, a, b):
        self.scaled.append((a, b))
        self.m11 *= a

    def commit_view(self):
        self.commits += 1


def mk(**kw):
    return type("VP", (FakeVP,), {})(**kw)


def test_patch_view_limits_installs_a_dynamic_property_and_clamps_on_commit():
    vp, rep = mk(scale=1434.0, region=(511000.0, 7926100.0, 511001.0, 7926101.0)), []
    win = NS(viewport=vp)
    assert V.patch_view_limits(win, rep, NS(PointF=P)) is True and rep[0].startswith("ok: zoom maximo por coordenada")
    lim = vp.MAX_SCALE
    assert lim == pytest.approx(1.8e9 / 7926101.0) and FakeVP.MAX_SCALE == 1e4
    vp.commit_view()                                        # a escala 1434 > limite: reduz e mantem o centro
    assert vp.commits == 1 and len(vp.scaled) == 1 and abs(vp.m11) == pytest.approx(lim, rel=1e-6) and vp.moved == [(-1.0, -1.0)]
    vp.commit_view()                                        # ja dentro do limite: nada a fazer
    assert len(vp.scaled) == 1 and vp.commits == 2
    vp.region = (0.0, 0.0, 10.0, 10.0)                      # perto da origem o limite volta ao original
    assert vp.MAX_SCALE == 1e4
    rep2 = []
    assert V.patch_view_limits(win, rep2) is True and rep2 == ["ja instalado: zoom maximo por coordenada"]


def test_patch_view_limits_reports_missing_constant_and_survives_bad_geometry():
    class NoConst:
        pass
    rep = []
    assert V.patch_view_limits(NS(viewport=NoConst()), rep) is False and rep[0].startswith("aviso: constante MAX_SCALE")

    class BadVP(FakeVP):
        def mapToScene(self, r):
            raise RuntimeError("sem cena")
    bad = BadVP()
    V.patch_view_limits(NS(viewport=bad), [], NS(PointF=P))
    assert bad.MAX_SCALE == 1e4                              # geometria ilegivel: usa o limite original


def test_clamp_now_noop_without_helpers():
    class Bare:
        MAX_SCALE = 5.0

        def transform(self):
            return NS(m11=lambda: 100.0)

        def viewport(self):
            return NS(width=lambda: 1, height=lambda: 1)
    assert V.clamp_now(Bare(), "MAX_SCALE", NS(PointF=P)) is False


def test_view_lines_flags_scrollbar_values_near_32_bits():
    vp = mk(scale=1434.0, region=(511000.0, 7926100.0, 511001.0, 7926101.0))
    vp.viewportTransform = lambda: NS(dx=lambda: -7.3e8, dy=lambda: -1.1e10)
    vp.transform = lambda: NS(m11=lambda: 1434.0, m22=lambda: -1434.0, dx=lambda: 0.0, dy=lambda: 0.0)
    vp.sceneRect = lambda: NS(x=lambda: 511000.0, y=lambda: 7926100.0, width=lambda: 1.0, height=lambda: 1.0)

    def bar(v, lo, hi):
        return NS(value=lambda: v, minimum=lambda: lo, maximum=lambda: hi)
    vp.horizontalScrollBar = lambda: bar(730000000, 729999000, 730000900)
    vp.verticalScrollBar = lambda: bar(2147483647, -2147483648, 2147483647)
    out = V.view_lines(NS(viewport=vp))
    assert out[0].startswith("COGOVIEW: escala m11=1434 m22=-1434") and "maior |coord| visivel=7.9261e+06" in out[1]
    assert "perto do limite de 32 bits" in out[2] and out[3].startswith("zoom maximo atual:")


def test_mouse_toggle_logs_and_removes_filter():
    log, installed, removed = [], [], []

    class QObject:
        def __init__(self, *a):
            pass
    app = NS(installEventFilter=installed.append, removeEventFilter=removed.append)
    qt = NS(QObject=QObject, app=app, types={"P": "press"}, buttons={"M": "MEIO", "L": "esquerdo"})
    vp = NS(is_panning=True)
    win = NS(cli=NS(log=log.append), viewport=vp)
    assert V.mouse_toggle(win, qt)[0].startswith("COGOMOUSE: registro LIGADO") and len(installed) == 1
    f = installed[0]

    class Ev:
        def __init__(self, t, b):
            self._t, self._b = t, b

        def type(self):
            return self._t

        def button(self):
            return self._b
    obj = NS(objectName=lambda: "viewport")
    assert f.eventFilter(obj, Ev("P", "M")) is False
    assert log == ["mouse: press MEIO em SimpleNamespace/viewport", "   is_panning=True"]
    assert f.eventFilter(obj, Ev("X", "M")) is False and len(log) == 2
    assert V.mouse_toggle(win, qt)[0].startswith("COGOMOUSE: registro DESLIGADO") and removed == [f] and win._vc_mouse_filter is None
