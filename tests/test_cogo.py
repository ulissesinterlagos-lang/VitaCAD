import copy
import math
from dataclasses import dataclass, field
from types import SimpleNamespace as NS

import pytest

from core import cogo as C
from ui import cogo_install as CI


@dataclass
class Ent:
    id: int
    kind: str
    points: list = field(default_factory=list)
    radius: float = 0.0
    closed: bool = False
    layer: str = "0"
    text: str = ""


@dataclass
class Grip:
    kind: str
    index: int
    point: tuple


@dataclass
class SP:
    name: str
    x: float
    y: float
    z: float = 0.0
    code: str = ""
    desc: str = ""
    ids: list = field(default_factory=list)


class Model:
    def __init__(self):
        self.entities, self.survey_points, self.layers, self.current_layer, self._id = {}, {}, {"0": 1, "TOPOPONTOS": 1}, "0", 0

    def add(self, kind, pts, radius=0.0, closed=False):
        self._id += 1
        self.entities[self._id] = Ent(self._id, kind, [(float(x), float(y)) for x, y in pts], radius, closed, self.current_layer)
        return self._id

    def add_survey_point(self, name, x, y, z=0.0, code="", desc="", marker=None):                  # modo antigo: cruz + texto
        ids = [self.add("line", [(x - 1, y), (x + 1, y)]), self.add("text", [(x, y)])]
        self.survey_points[name] = SP(name, x, y, z, code, desc, ids)
        return name

    def remove_survey_point(self, name):
        p = self.survey_points.pop(name, None)
        for i in (p.ids if p else []):
            self.entities.pop(i, None)

    def move_survey_point(self, name, x, y, z=None):
        p = self.survey_points[name]
        self.add_survey_point(name, x, y, p.z if z is None else z, p.code, p.desc)

    def point_list(self):
        return [self.survey_points[k] for k in sorted(self.survey_points)]

    def points_xyz(self, names=None):
        return [(p.x, p.y, p.z) for p in self.point_list()]

    def copy(self, ids, dx, dy):
        new = []
        for i in ids:
            e = self.entities.get(i)
            if e:
                n = copy.deepcopy(e)
                self._id += 1
                n.id = self._id
                n.points = [(x + dx, y + dy) for x, y in e.points]
                self.entities[n.id] = n
                new.append(n.id)
        return new

    def mirror(self, ids, p1, p2, erase_source=False):
        return self.copy(ids, 0, 0)

    def erase(self, ids):
        for i in list(ids):
            self.entities.pop(i, None)

    def translate(self, ids, dx, dy):
        for i in ids:
            e = self.entities.get(i)
            if e:
                e.points = [(x + dx, y + dy) for x, y in e.points]

    def rotate(self, ids, base, deg):
        pass

    def explode(self, eid):
        return []

    def snapshot(self):
        return copy.deepcopy((self.entities, self.survey_points))

    def restore(self, snap):
        self.entities, self.survey_points = copy.deepcopy(snap)

    def distance(self, e, p):
        return 1e18

    def snap_points(self, e):
        if e.kind == "line":
            yield ("endpoint", e.points[0][0], e.points[0][1])

    def grips(self, e):
        return ()


def fresh():
    class M(Model):
        pass
    m = M()
    rep = []
    CI.patch_model(M, rep, Grip)
    return m, M, rep


def test_create_native_point_numbers_names_and_view():
    C.SurveyPoint = None
    m, _M, rep = fresh()
    assert all(r.startswith("ok") for r in rep), rep
    assert m.add_survey_point("A", 10.0, 20.0, 5.5, "POSTE", "poste 1") == "A"
    m.add_survey_point("B", 11.0, 21.0, 6.5)
    m.add_survey_point("", 12.0, 22.0)
    pts = C.point_entities(m)
    assert [e.kind for e in pts] == ["point"] * 3 and [e.cp["number"] for e in pts] == [1, 2, 3] and [e.cp["name"] for e in pts] == ["A", "B", "P1"]
    assert not [e for e in m.entities.values() if e.kind in ("line", "text")] and all(e.layer == "TOPOPONTOS" for e in pts)
    a = m.survey_points["A"]
    assert (a.x, a.y, a.z, a.code, a.desc, a.ids, a.number, a.cogo) == (10.0, 20.0, 5.5, "POSTE", "poste 1", [pts[0].id], 1, True)
    m.add_survey_point("A", 1.0, 2.0, 9.0)                                       # substitui o mesmo nome; numero continua
    assert len(C.point_entities(m)) == 3 and m.survey_points["A"].z == 9.0 and m.survey_points["A"].number == 4
    m.move_survey_point("B", 50.0, 60.0)
    assert m.survey_points["B"].x == 50.0 and len(C.point_entities(m)) == 3
    assert [p.name for p in m.point_list()] == ["A", "B", "P1"] and m.points_xyz()[1] == (50.0, 60.0, 6.5)


def test_copy_mirror_erase_translate_keep_view_consistent():
    m, _M, _r = fresh()
    m.add_survey_point("A", 0.0, 0.0, 1.0)
    m.add_survey_point("B", 5.0, 5.0, 2.0)
    eid = m.survey_points["A"].ids[0]
    new = m.copy([eid], 100.0, 0.0)
    names = sorted(p.name for p in m.survey_points.values())
    assert len(names) == 3 and len(set(names)) == 3 and len({e.cp["number"] for e in C.point_entities(m)}) == 3
    copy_rec = next(p for p in m.survey_points.values() if p.ids == new)
    assert copy_rec.x == 100.0 and copy_rec.z == 1.0
    m.mirror([eid], (0, 0), (1, 0))
    assert len(m.survey_points) == 4 and len({p.name for p in m.survey_points.values()}) == 4
    m.translate([eid], 3.0, 4.0)
    assert (m.survey_points["A"].x, m.survey_points["A"].y) == (3.0, 4.0)
    m.erase([eid])
    assert "A" not in m.survey_points and len(m.survey_points) == 3
    snap = m.snapshot()
    m.erase([e.id for e in C.point_entities(m)])
    assert not m.survey_points
    m.restore(snap)
    assert len(m.survey_points) == 3 and all(p.cogo for p in m.survey_points.values())


def test_legacy_records_survive_and_missing_cp_is_repaired():
    m, M, _r = fresh()
    legacy = SP("OLD", 1, 2, 3, ids=[m.add("line", [(0, 0), (1, 1)])])
    m.survey_points["OLD"] = legacy
    eid = m.add("point", [(7.0, 8.0)])                                           # entidade criada por outro caminho, sem cp
    C.ensure(m)
    assert "OLD" in m.survey_points and not getattr(m.survey_points["OLD"], "cogo", False)
    e = m.entities[eid]
    assert e.cp["name"].startswith("P") and e.cp["number"] == 1 and m.survey_points[e.cp["name"]].x == 7.0
    assert C.ensure(m) == 0


def test_distance_snap_grips_for_points_and_passthrough():
    m, M, _r = fresh()
    m.add_survey_point("A", 10.0, 10.0, 1.0)
    e = C.point_entities(m)[0]
    assert m.distance(e, (13.0, 14.0)) == pytest.approx(5.0)
    assert list(m.snap_points(e)) == [("node", 10.0, 10.0)]
    g = m.grips(e)
    assert len(g) == 1 and g[0].kind == "move" and g[0].point == (10.0, 10.0)
    ln = Ent(99, "line", [(0, 0), (1, 1)])
    assert m.distance(ln, (0, 0)) == 1e18 and list(m.snap_points(ln)) == [("endpoint", 0, 0)] and m.grips(ln) == ()


def test_cogo_off_returns_to_legacy_behavior():
    m, _M, _r = fresh()
    CI.State.enabled = False
    try:
        m.add_survey_point("A", 1.0, 2.0, 3.0)
        assert [e.kind for e in m.entities.values()] == ["line", "text"] and not getattr(m.survey_points["A"], "cogo", False)
    finally:
        CI.State.enabled = True


def test_set_attrs_and_remove():
    m, _M, _r = fresh()
    m.add_survey_point("A", 1.0, 2.0, 3.0)
    assert C.set_attrs(m, "A", attrs={"q": 1, "ratio": 8.5}, z_ortho=591.2, desc="x") is True
    r = m.survey_points["A"]
    assert r.attrs == {"q": 1, "ratio": 8.5} and r.z_ortho == 591.2 and r.desc == "x"
    assert C.set_attrs(m, "NAO", attrs={"q": 1}) is False
    legacy = CI.State.enabled
    m.remove_survey_point("A")
    assert not m.survey_points and not C.point_entities(m) and legacy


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


class Item:
    def __init__(self, kind, **kw):
        self.kind, self.flags, self.pos, self.kw, self.tr = kind, [], None, kw, None

    def setFlag(self, f, v):
        self.flags.append((f, v))

    def setPos(self, x, y):
        self.pos = (x, y)

    def setBrush(self, b):
        self.brush = b

    def setTransform(self, t):
        self.tr = t


class Scene:
    def __init__(self):
        self.items = []

    def addPath(self, path, pen, brush=None):
        it = Item("path", path=path, pen=pen, brush=brush)
        self.items.append(it)
        return it

    def addSimpleText(self, text, font):
        it = Item("text", text=text, font=font)
        self.items.append(it)
        return it


class QFont:
    def __init__(self, f=None):
        self.px = None

    def setPixelSize(self, n):
        self.px = n


QT = NS(Path=QPath, Brush=lambda c: ("brush", c), Color=lambda c: ("color", c), Font=QFont, Transform=NS(fromTranslate=lambda dx, dy: ("tr", dx, dy)), IGNORE_FLAG="IGN")


def test_render_markers_flags_and_labels():
    m, _M, _r = fresh()
    for i in range(3):
        m.add_survey_point("N%d" % i, float(i), 0.0, 10.0 + i)
    adapter = NS(scene=Scene(), model=m, font=object())
    e = C.point_entities(m)[0]
    C.style(m).update(marker="cruz", size=10.0, labels="auto")
    out = C.render_point(adapter, e, "PEN", "#FF0000", QT)
    assert len(out) == 2 and out[0].kind == "path" and out[0].pos == (0.0, 0.0) and ("IGN", True) in out[0].flags
    assert out[0].kw["path"].ops == [("M", -5.0, 0.0), ("L", 5.0, 0.0), ("M", 0.0, -5.0), ("L", 0.0, 5.0)] and out[0].kw["pen"] == "PEN" and out[0].kw["brush"] is None
    assert out[1].kw["text"] == "N0\n10.000" and out[1].kw["font"].px == 11 and out[1].tr == ("tr", 8.0, -24.0) and out[1].brush == ("brush", ("color", "#FF0000"))
    for kind, first in (("x", ("M", -5.0, -5.0)), ("quadrado", ("R", -5.0, -5.0, 10.0, 10.0)), ("circulo", ("E", -5.0, -5.0, 10.0, 10.0))):
        C.style(m)["marker"] = kind
        assert C.render_point(adapter, e, "P", "#fff", QT)[0].kw["path"].ops[0] == first
    C.style(m)["marker"] = "ponto"
    d = C.render_point(adapter, e, "P", "#00ff00", QT)[0]
    assert d.kw["brush"] == ("brush", ("color", "#00ff00")) and d.kw["path"].ops == [("E", -2.5, -2.5, 5.0, 5.0)]
    C.style(m)["marker"] = "cruzcirculo"
    assert len(C.render_point(adapter, e, "P", "#fff", QT)[0].kw["path"].ops) == 5
    C.style(m).update(labels="nao")
    assert len(C.render_point(adapter, e, "P", "#fff", QT)) == 1
    C.style(m).update(labels="auto", auto_limit=2)
    assert len(C.render_point(adapter, e, "P", "#fff", QT)) == 1                  # 3 pontos > limite 2: sem rotulos
    C.style(m).update(labels="sim", fields=["numero", "desc", "cod"])
    m.survey_points["N0"]
    C.set_attrs(m, "N0", desc="d0", code="c0")
    assert C.render_point(adapter, e, "P", "#fff", QT)[1].kw["text"] == "1\nd0\nc0"


def test_parse_style():
    st = C.parse_style(["marcador=x", "tamanho=12", "rotulos=sim", "campos=nome,cota,desc", "texto=14", "limite=50"])
    assert st == {"marker": "x", "size": 12.0, "labels": "sim", "fields": ["nome", "cota", "desc"], "text": 14, "auto_limit": 50}
    assert C.parse_style(["marcador=+circulo"]) == {"marker": "circulo"}
    for bad in (["marcador=zzz"], ["tamanho=1"], ["tamanho=99"], ["rotulos=talvez"], ["campos=foo"], ["texto=2"], ["x"], ["foo=1"]):
        with pytest.raises(ValueError):
            C.parse_style(bad)


def test_dxf_records_inject_parse_roundtrip():
    m, _M, _r = fresh()
    m.add_survey_point("PPK0001", 511015.6216, 7926044.6517, 584.8856, "PPK", "ppk_GE.pos")
    m.add_survey_point("B", 1.5, 2.5, 3.5)
    C.set_attrs(m, "PPK0001", attrs={"q": 1, "ratio": 8.5, "height_ref": "elipsoidal", "time": "2026/07/04 16:56:13.800"}, z_ortho=591.25)
    recs = C.dxf_records(m)
    base = "0\nSECTION\n2\nENTITIES\n0\nLINE\n8\n0\n0\nENDSEC\n0\nEOF\n"
    text = C.dxf_inject("0\nSECTION\n2\nHEADER\n0\nENDSEC\n" + base, recs)
    assert text.count("0\nPOINT\n") == 2 and text.index("0\nPOINT") > text.index("0\nLINE") and text.index("0\nPOINT") < text.rindex("0\nENDSEC")
    assert C.dxf_inject("sem fim", recs) == "sem fim" and C.dxf_inject(base, "") == base
    pts = C.parse_dxf_points(text.replace("\n", "\r\n"))
    assert len(pts) == 2
    p = pts[0]
    assert (p["layer"], p["name"], p["code"], p["desc"], p["num"], p["zortho"]) == ("TOPOPONTOS", "PPK0001", "PPK", "ppk_GE.pos", 1, 591.25)
    assert p["x"] == pytest.approx(511015.6216) and p["y"] == pytest.approx(7926044.6517) and p["z"] == pytest.approx(584.8856)
    assert p["attrs"] == {"q": 1, "ratio": 8.5, "height_ref": "elipsoidal", "time": "2026/07/04 16:56:13.800"} and isinstance(p["attrs"]["q"], int)
    m2, _M2, _r2 = fresh()
    assert C.apply_dxf_points(m2, pts) == 2
    r = m2.survey_points["PPK0001"]
    assert r.number == 1 and r.attrs["q"] == 1 and r.z_ortho == 591.25 and r.z == pytest.approx(584.8856) and m2.survey_points["B"].number == 2
    assert C.parse_dxf_points("0\nSECTION\n2\nENTITIES\n0\nPOINT\n8\nX\n10\nabc\n20\n2\n0\nENDSEC\n")[0]["x"] == 0.0
    assert C.parse_dxf_points("lixo") == []


class FakeDxf:
    def dumps(model):
        return "0\nSECTION\n2\nENTITIES\n0\nENDSEC\n0\nEOF\n"

    def loads(text, model):
        return {"imported": 0, "skipped": 0}


def make_win(model_cls=None):
    m = (model_cls or fresh()[1])()
    log = []
    cm = NS(started=[], cancel=lambda silent=False: None)
    cm.start = lambda t: cm.started.append(t)
    refreshed = []
    win = NS(model=m, commands=cm, cli=NS(log=log.append), adapter=NS(refresh=lambda ids=None: refreshed.append(list(ids or [])), scene=Scene(), font=object()),
             state=NS(osnap_modes={"endpoint", "midpoint"}))

    class Ad:
        def _build_one(self, e, pen, color):
            return ["orig"]
    win.adapter = Ad()
    win.adapter.refresh = lambda ids=None: refreshed.append(list(ids or []))
    win.adapter.scene, win.adapter.font, win.adapter.model = Scene(), object(), m
    return win, log, refreshed


def test_install_end_to_end_with_fakes(monkeypatch):
    class D:
        dumps = staticmethod(FakeDxf.dumps)
        loads = staticmethod(FakeDxf.loads)
    CI.State.enabled = True
    from ui import cogo_extra as _X
    _fake_read = NS(parse=lambda t: NS(stats={}), apply=lambda d, m: {})
    monkeypatch.setattr(_X, "_find_dxf_read", lambda: _fake_read)
    m_cls = type("Mx", (Model,), {})
    win, log, refreshed = make_win(m_cls)
    assert CI.install(win, qt=QT, dxf_module=D, grip_cls=Grip) is True
    rep = win._vc_cogo_report
    assert not [r for r in rep if r.startswith(("FALTA", "FALHA"))], rep
    assert "node" in win.state.osnap_modes and log[0].startswith("CogoPoints ativo")
    m = win.model
    m.add_survey_point("A", 1.0, 2.0, 3.0, "C", "d")
    e = C.point_entities(m)[0]
    ad = type(win.adapter)
    assert len(ad._build_one(win.adapter, e, "PEN", "#fff")) in (1, 2) and ad._build_one(win.adapter, Ent(5, "line", []), "p", "c") == ["orig"]
    txt = D.dumps(m)
    assert "0\nPOINT\n" in txt and txt.index("0\nPOINT") < txt.rindex("0\nENDSEC")
    m2 = m_cls()
    D.loads(txt, m2)
    assert m2.survey_points["A"].z == 3.0 and D._vc_calls == {"dumps": 1, "loads": 1}
    win.commands.start("COGOSTYLE marcador=x tamanho=10")
    assert log[-1] == "Estilo aplicado a 1 ponto(s)." and C.style(m)["marker"] == "x" and refreshed[-1] == [e.id]
    win.commands.start("cogostyle marcador=zzz")
    assert log[-1].startswith("COGOSTYLE: marcador invalido")
    win.commands.start("COGOSTYLE")
    assert log[-2].startswith("Estilo atual")
    win.commands.start("COGODIAG")
    assert any("CogoPoints: 1 entidade" in ln for ln in log[-8:]) and any("DXF: chamadas dumps=1 loads=1" in ln for ln in log[-8:])
    win.commands.start("COGO OFF")
    assert "DESLIGADO" in log[-1] and CI.State.enabled is False
    win.commands.start("COGO ON")
    assert CI.State.enabled is True
    win.commands.start("L")
    assert win.commands.started == ["L"]
    CI.install(win, qt=QT, dxf_module=D, grip_cls=Grip)
    assert sum(1 for r in win._vc_cogo_report if r.startswith("ja instalado")) >= 14 and D._vc_calls == {"dumps": 1, "loads": 1}


def test_install_reports_missing_hooks_and_survives_garbage(monkeypatch):
    from ui import cogo_extra as _X
    monkeypatch.setattr(_X, "_find_dxf_read", lambda: None)
    class Bare:
        entities = {}
    win = NS(model=Bare(), adapter=NS(), commands=NS(start=lambda t: None, cancel=lambda silent=False: None), cli=NS(log=lambda s: None), state=NS())
    assert CI.install(win, qt=QT, dxf_module=None, grip_cls=None) in (True, False)
    win2, log, _r = make_win()
    win2.adapter = NS()
    rep = []
    CI.patch_dxf(None, rep)
    assert rep == ["DXF: modulo core.dxf indisponivel"]
