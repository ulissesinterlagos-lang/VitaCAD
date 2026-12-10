import os
import types

import pytest

from core import cogo as C
from core import point_style as PS
from model.cad_model_topo import CADModelTopo
from ui import cogo_install as CI
from ui import point_style_layers as L


def model():
    class M(CADModelTopo):
        pass
    CI.patch_model(M, [], None)
    return M()


class QPath:
    def __init__(self):
        self.ops = []

    def moveTo(self, x, y):
        self.ops.append(("M", x, y))

    def lineTo(self, x, y):
        self.ops.append(("L", x, y))

    def addEllipse(self, *a):
        self.ops.append(("E",) + a)

    def addRect(self, *a):
        self.ops.append(("R",) + a)


class QFont:
    def __init__(self, f=None):
        pass

    def setFamily(self, f):
        pass

    def setBold(self, b):
        pass

    def setPixelSize(self, n):
        pass


class Item:
    def __init__(self, kind):
        self.kind = kind

    def setFlag(self, f, v):
        pass

    def setPos(self, x, y):
        pass

    def setBrush(self, b):
        pass

    def setTransform(self, t):
        pass

    def setData(self, k, v):
        pass

    def setZValue(self, z):
        pass


class Scene:
    def addPath(self, path, pen, brush=None):
        return Item("path")

    def addSimpleText(self, text, font):
        return Item("text")

    def removeItem(self, it):
        pass


QT = types.SimpleNamespace(Path=QPath, Brush=lambda c: c, Color=lambda c: c, Font=QFont,
                           Transform=types.SimpleNamespace(fromTranslate=lambda dx, dy: (dx, dy)), IGNORE_FLAG="IGN")


class Adapter:
    # imita o SceneAdapter real; a cadeia de ganchos "quebrada" devolve [] para pontos.
    def __init__(self, m):
        self.model, self.items, self.selected, self.scene, self.font = m, {}, set(), Scene(), QFont()

    def _pen(self, e, locked=False):
        return "pen", "#FFB020"

    def _build_one(self, e, pen, color):
        return ["linha"] if e.kind == "line" else []

    def _build(self, e):
        if not self.model.is_visible(e):
            return []
        pen, color = self._pen(e, False)
        return self._build_one(e, pen, color)

    def add(self, eid):
        if eid in self.model.entities:
            self.remove([eid])
            self.items[eid] = self._build(self.model.entities[eid])

    def remove(self, ids):
        for i in list(ids):
            self.items.pop(i, None)

    def refresh(self, ids=None):
        for i in (list(ids) if ids is not None else list(self.items)):
            self.add(i)


def make(hide=None):
    m = model()
    ids = [C.sp_dict(m)[C.create(m, "P%d" % i, i, i, 1.0)].ids[0] for i in range(1, 4)]
    lid = m.line((0, 0), (1, 1))
    layer = m.entities[ids[0]].layer
    if hide:
        lay = m.layers[layer]
        lay.visible, lay.frozen = hide
    ad = Adapter(m)
    logs, started = [], []
    cm = types.SimpleNamespace(cancelled=0)
    cm.start = lambda t: started.append(t)
    cm.cancel = lambda silent=False: setattr(cm, "cancelled", cm.cancelled + 1)
    mgr = types.SimpleNamespace(report=lambda: ["Point Style: X aplicado a 3 ponto(s).", "Simbolo medido na cena: 17x17 | esperado ~16px."],
                                diag=lambda: ["POINTSTYLE DIAG:", "  estilo"],
                                refresh_points=lambda: ad.refresh([e.id for e in C.point_entities(m)]))
    win = types.SimpleNamespace(model=m, adapter=ad, commands=cm, cli=types.SimpleNamespace(log=logs.append), point_style=mgr,
                                viewport=types.SimpleNamespace(viewport=lambda: types.SimpleNamespace(update=lambda: None)))
    return win, ids, lid, layer, logs, started


@pytest.fixture(autouse=True)
def fake_qt(monkeypatch):
    monkeypatch.setattr(CI, "_qt", lambda: QT)


def test_hidden_layers_detected_for_off_and_frozen():
    for hide in ((False, False), (True, True)):
        win, ids, lid, layer, *_ = make(hide)
        h = L.hidden_layers(win.model)
        assert list(h) == [layer] and sorted(h[layer]["ids"]) == sorted(ids)
    win, *_ = make()
    assert L.hidden_layers(win.model) == {}


def test_route_points_draws_points_directly_and_delegates_other_kinds():
    win, ids, lid, layer, logs, _ = make()
    win.adapter.refresh(ids + [lid])
    assert L.drawn_count(win) == (0, 3) and win.adapter.items[lid] == ["linha"]
    before = PS.STATS["renders"]
    assert L.route_points(win) is True and L.route_points(win) is True
    win.adapter.refresh(ids + [lid])
    assert L.drawn_count(win) == (3, 3) and win.adapter.items[lid] == ["linha"] and PS.STATS["renders"] - before == 3
    assert [it.kind for it in win.adapter.items[ids[0]]][0] == "path"
    win.adapter.rebuild = None
    win.adapter.add(ids[1])
    assert win.adapter.items[ids[1]]


def test_install_routes_wraps_report_diag_trace_and_layer_command():
    win, ids, lid, layer, logs, started = make((False, False))
    orig_start = win.commands.start
    assert L.install(win) is True and L.install(win) is True and win.commands.start is not orig_start
    assert any(l.startswith("ATENCAO: 3 ponto(s) estao em camada desligada/congelada (%s)" % layer) for l in logs)
    rep = win.point_style.report()
    assert rep[0].startswith("Point Style: X aplicado") and rep[1].startswith("ATENCAO") and rep[2].startswith("Simbolo medido")
    d = win.point_style.diag()
    assert d[0] == "POINTSTYLE DIAG:" and any("DESLIGADA" in l for l in d) and any("TRACE do primeiro ponto" in l for l in d)
    assert any("is_visible: False" in l for l in d) and any("_build devolveu 0 item(ns)" in l for l in d)
    win.commands.start("pointstyle layer")
    assert win.commands.cancelled == 1 and logs[-1] == "POINTSTYLE LAYER: camada(s) %s ligada(s); 3 de 3 ponto(s) desenhados agora." % layer
    assert L.hidden_layers(win.model) == {} and any(("_build devolveu" in l and "devolveu 0" not in l) for l in L.trace(win))
    assert win.point_style.report() == ["Point Style: X aplicado a 3 ponto(s).", "Simbolo medido na cena: 17x17 | esperado ~16px."]
    win.commands.start("DDPTYPE CAMADAS")
    assert "ja estao visiveis" in logs[-1]
    win.commands.start("POINTSTYLE LIST")
    win.commands.start("LINE")
    assert started == ["POINTSTYLE LIST", "LINE"]


def test_install_logs_direct_drawing_and_trace_reports_failures():
    win, ids, lid, layer, logs, _ = make()
    L.install(win)
    assert logs[-1] == "Point Style: desenho direto dos pontos ligado (3 de 3 ponto(s) com simbolo na cena)."
    assert any("instancia roteada: True" in l for l in L.trace(win))
    win.adapter._build = None
    assert any("ERRO no trace" in l or "devolveu None" in l for l in L.trace(win))


def test_install_survives_route_failure_and_missing_manager(monkeypatch, capsys):
    win, ids, lid, layer, logs, _ = make()

    def boom():
        raise ImportError("sem Qt")
    monkeypatch.setattr(CI, "_qt", boom)
    assert L.install(win) is True and not any("desenho direto" in l for l in logs)
    assert "sem Qt" in capsys.readouterr().err
    assert L.install(types.SimpleNamespace()) is False


def test_wired_in_main():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    m = open(os.path.join(here, "main.py"), encoding="utf-8").read()
    assert "point_style_layers.install(win)" in m and m.index("point_style_layers.install(win)") < m.index("win.show()")
    assert m.index("point_style_ui.install(win)") < m.index("point_style_layers.install(win)")
