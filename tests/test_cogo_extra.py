import types
from dataclasses import dataclass, field
from types import SimpleNamespace as NS

import pytest

from core import cogo as C
from ui import cogo_extra as X


@dataclass
class Ent:
    id: int
    kind: str
    points: list = field(default_factory=list)
    layer: str = "0"


class Model:
    def __init__(self, layers=None, with_add_layer=True):
        self.entities, self.survey_points, self.current_layer, self._n = {}, {}, "PAREDES", 0
        self.layers = {"0": 1, "PAREDES": 1} if layers is None else layers
        if with_add_layer:
            def add_layer(name, color, lt, lw):
                self.layers[name] = NS(color=color)
            self.add_layer = add_layer

    def add(self, kind, pts, radius=0.0, closed=False):
        self._n += 1
        self.entities[self._n] = Ent(self._n, kind, [(float(x), float(y)) for x, y in pts], self.current_layer)
        return self._n


def test_resolve_layer_exact_normalized_created_and_impossible():
    m = Model({"0": 1, "TOPO_PONTOS": 1})
    assert C.resolve_layer(m, "TOPO_PONTOS") == "TOPO_PONTOS" and C.resolve_layer(m, "TOPOPONTOS") == "TOPO_PONTOS" and C.resolve_layer(m, "topo_pontos") == "TOPO_PONTOS"
    m2 = Model()
    assert C.resolve_layer(m2, "TOPOPONTOS") == "TOPO_PONTOS" and m2.layers["TOPO_PONTOS"].color == "#FFB020"
    assert C.resolve_layer(m2, "meus pontos") == "MEUS PONTOS" or C.resolve_layer(m2, "x") == "X"
    assert C.resolve_layer(Model(with_add_layer=False), "TOPOPONTOS") is None and C.resolve_layer(m2, "") is None and C.resolve_layer(NS(), "A") is None


def test_create_uses_the_points_layer_not_the_current_one():
    m = Model()
    C.create(m, "A", 1.0, 2.0, 3.0)
    e = next(iter(m.entities.values()))
    assert e.layer == "TOPO_PONTOS" and m.current_layer == "PAREDES" and m.layers["TOPO_PONTOS"].color == "#FFB020"
    m2 = Model({"0": 1, "TOPO_PONTOS": 1})
    C.create(m2, "B", 1.0, 2.0)
    assert next(iter(m2.entities.values())).layer == "TOPO_PONTOS"
    m3 = Model(with_add_layer=False)
    C.create(m3, "C", 1.0, 2.0)
    assert next(iter(m3.entities.values())).layer == "PAREDES"


def test_default_marker_size_is_10():
    assert C.style(NS())["size"] == 10.0 and C.DEFAULT_STYLE["size"] == 10.0


def test_parse_dxf_points_only_from_entities_section():
    t = ("0\nSECTION\n2\nBLOCKS\n0\nBLOCK\n2\nB1\n0\nPOINT\n8\nX\n10\n1\n20\n2\n0\nENDBLK\n0\nENDSEC\n"
         "0\nSECTION\n2\nENTITIES\n0\nPOINT\n8\nTOPO_PONTOS\n10\n5\n20\n6\n30\n7\n0\nPOINT\n8\nY\n10\n8\n20\n9\n0\nENDSEC\n0\nEOF\n")
    pts = C.parse_dxf_points(t)
    assert [(p["layer"], p["x"], p["y"], p["z"]) for p in pts] == [("TOPO_PONTOS", 5.0, 6.0, 7.0), ("Y", 8.0, 9.0, 0.0)]
    assert C.parse_dxf_points(t.replace("\n", "\r\n")) == pts


def test_apply_dxf_points_creates_missing_layer_and_keeps_data():
    m = Model()
    pts = [{"layer": "TOPO_PONTOS", "x": 1.0, "y": 2.0, "z": 3.0, "num": 7, "name": "A", "code": "C", "desc": "d", "zortho": 5.5, "attrs": {"q": 1}},
           {"layer": "OUTRA", "x": 4.0, "y": 5.0, "z": 6.0, "num": None, "name": "", "code": "", "desc": "", "zortho": None, "attrs": {}}]
    assert C.apply_dxf_points(m, pts) == 2
    a = m.survey_points["A"]
    assert a.number == 7 and a.z_ortho == 5.5 and a.attrs == {"q": 1} and m.entities[a.ids[0]].layer == "TOPO_PONTOS"
    assert sorted(e.layer for e in m.entities.values()) == ["OUTRA", "TOPO_PONTOS"]


class Drawing:
    def __init__(self, stats):
        self.stats = stats


def fake_dxf_read():
    M = types.ModuleType("core.dxf_read")

    def parse(text):
        return Drawing({"primitives": 3, "skipped": 4, "kinds": {"POINT": 3, "SPLINE": 1}})

    def apply_drawing(drawing, model):
        return {"imported": 3, "skipped": drawing.stats["skipped"], "layers": 1}
    M.parse, M.apply_drawing = parse, apply_drawing
    return M


DXF = ("0\nSECTION\n2\nENTITIES\n0\nPOINT\n8\nTOPO_PONTOS\n10\n1.5\n20\n2.5\n30\n3.5\n1001\nVITACAD_COGO\n1000\nnum=4\n1000\nname=PPK0001\n1000\ncode=PPK\n"
       "1000\na.q=1\n0\nPOINT\n8\nTOPO_PONTOS\n10\n9\n20\n8\n30\n7\n0\nENDSEC\n0\nEOF\n")


def test_patch_dxf_read_creates_cogopoints_and_fixes_stats():
    M, rep = fake_dxf_read(), []
    assert X.patch_dxf_read(rep, M) is True and rep == ["ok: dxf_read.parse/apply_drawing (POINT)"]
    d = M.parse(DXF)
    assert len(d.cogo_points) == 2 and d.stats["kinds"] == {"SPLINE": 1} and d.stats["skipped"] == 1
    m = Model()
    out = M.apply_drawing(d, m)
    assert out["imported"] == 5 and out["cogo_points"] == 2 and out["skipped"] == 1
    assert m.survey_points["PPK0001"].number == 4 and m.survey_points["PPK0001"].attrs == {"q": 1} and len(C.point_entities(m)) == 2
    rep2 = []
    assert X.patch_dxf_read(rep2, M) is True and rep2 == ["ja instalado: dxf_read.parse"]
    assert M.parse("0\nSECTION\n2\nENTITIES\n0\nENDSEC\n").stats["skipped"] == 4                 # sem POINT: estatistica intacta
    assert M.apply_drawing(Drawing({"skipped": 0}), Model()) == {"imported": 3, "skipped": 0, "layers": 1}


def test_patch_dxf_read_reports_missing_things():
    rep = []
    assert X.patch_dxf_read(rep, types.ModuleType("x")) is False and rep[0].startswith("FALTA em dxf_read: parse, apply_drawing")
    rep = []
    assert X.patch_dxf_read(rep, None) is False and rep[0].startswith("FALTA core.dxf_read")


class FakeVP:
    def __init__(self):
        self.mode, self.resets, self.themes = None, 0, 0

    def setCacheMode(self, m):
        self.mode = m

    def resetCachedContent(self):
        self.resets += 1

    def apply_theme(self, theme):
        self.themes += 1


class Sig:
    def __init__(self):
        self.cb = []

    def connect(self, f):
        self.cb.append(f)

    def emit(self, *a):
        for f in self.cb:
            f(*a)


def test_patch_viewport_caches_background_and_resets_on_state_or_theme():
    vp, st, rep = FakeVP(), NS(changed=Sig()), []
    win = NS(viewport=vp, state=st)
    assert X.patch_viewport(win, rep, NS(CACHE_BACKGROUND="CB")) is True and vp.mode == "CB" and rep == ["ok: fundo da grade em cache (CacheBackground)"]
    st.changed.emit("grid", False)
    assert vp.resets == 1
    vp.apply_theme("escuro")
    assert vp.themes == 1 and vp.resets == 2
    bad = NS(viewport=NS(setCacheMode=lambda m: (_ for _ in ()).throw(RuntimeError("x"))), state=st)
    rep2 = []
    assert X.patch_viewport(bad, rep2, NS(CACHE_BACKGROUND=1)) is False and rep2[0].startswith("FALHA cache")


def test_layer_lines_moves_points():
    m = Model()
    for i in range(3):
        C.create(m, "A%d" % i, i, i)
    for e in m.entities.values():
        e.layer = "PAREDES"
    refreshed = []
    win = NS(model=m, adapter=NS(refresh=lambda ids: refreshed.append(list(ids))))
    out = X.layer_lines(win, [])
    assert out == ["3 ponto(s) movido(s) para a camada TOPO_PONTOS."] and all(e.layer == "TOPO_PONTOS" for e in m.entities.values()) and len(refreshed[0]) == 3
    assert X.layer_lines(NS(model=Model(), adapter=None), []) == ["COGOCAMADA: nao ha CogoPoints."]
    assert X.layer_lines(NS(model=m, adapter=NS(refresh=lambda ids: 1)), ["MINHA"]) == ["3 ponto(s) movido(s) para a camada MINHA."]


class FakeItem:
    def __init__(self):
        self.visible = True

    def setVisible(self, v):
        self.visible = v


class FakeView:
    def __init__(self, vp):
        self.vp = vp

    def width(self):
        return 1000

    def height(self):
        return 600

    def rect(self):
        return NS()

    def grab(self):
        self.vp.grabs.append(self.vp.state.grid)

    def update(self):
        pass


def test_perf_lines_reports_and_restores_everything():
    m = Model()
    for i in range(3):
        C.create(m, "P%d" % i, i, i)
    other = FakeItem()
    items = {e.id: [FakeItem()] for e in C.point_entities(m)}
    m.entities[99] = Ent(99, "line", [(0, 0), (1, 1)])
    items[99] = [other]
    st = NS(grid=True, grid_style="dots")
    vp = NS(grabs=[], state=st, zoom_level=250.0, units_per_pixel=0.004, osnap_provider=lambda pos, r: None, resetCachedContent=lambda: None)
    vp.viewport = lambda: FakeView(vp)
    vp.grid_step = lambda s: 0.05
    vp.mapToScene = lambda r: NS(boundingRect=lambda: NS(left=lambda: 0.0, right=lambda: 4.0, top=lambda: 0.0, bottom=lambda: 2.4))
    vp.scene_at = lambda p: p
    vp.constrain = lambda p: p
    win = NS(viewport=vp, state=st, model=m, adapter=NS(items=items))
    ticks = iter(range(0, 10000, 3))
    lines = X.perf_lines(win, NS(PointF=lambda x, y: (x, y)), clock=lambda: next(ticks) / 1000.0, n=2)
    txt = "\n".join(lines)
    assert "vista 1000x600 px" in txt and "3 ponto(s)" in txt and "~" in txt and "OSNAP: provider" in txt
    for label in ("grade LIGADA", "grade desligada", "sem os pontos", "so os pontos"):
        assert label in txt
    assert st.grid is True and other.visible and all(it.visible for v in items.values() for it in v)
    assert True in vp.grabs and False in vp.grabs
