import sys
import types

from core import dxf_hatch_read as R

NL = "\n"


def block(pairs):
    return [x for p in pairs for x in p]


USER_EDGE = [("0", "HATCH"), ("5", "15C"), ("330", "153"), ("100", "AcDbEntity"), ("8", "VIA_PAVIMENTO"), ("100", "AcDbHatch"), ("10", "0.0"), ("20", "0.0"), ("30", "0.0"),
             ("210", "0.0"), ("220", "0.0"), ("230", "1.0"), ("2", "SOLID"), ("70", "1"), ("71", "0"), ("91", "1"), ("92", "1"), ("93", "4"),
             ("72", "1"), ("10", "1.8"), ("20", "5.2"), ("11", "11.8"), ("21", "5.2"),
             ("72", "1"), ("10", "11.8"), ("20", "5.2"), ("11", "11.8"), ("21", "15.2"),
             ("72", "1"), ("10", "11.8"), ("20", "15.2"), ("11", "1.8"), ("21", "15.2"),
             ("72", "1"), ("10", "1.8"), ("20", "15.2"), ("11", "1.8"), ("21", "5.2"),
             ("97", "0"), ("75", "0"), ("76", "1"), ("98", "1"), ("10", "6.8"), ("20", "10.2")]
POLY = [("0", "HATCH"), ("8", "L2"), ("2", "SOLID"), ("70", "1"), ("91", "1"), ("92", "7"), ("72", "0"), ("73", "1"), ("93", "3"),
        ("10", "0"), ("20", "0"), ("10", "4"), ("20", "0"), ("10", "4"), ("20", "3"), ("97", "0"), ("75", "0"), ("76", "1"), ("47", "1"), ("98", "1"), ("10", "1"), ("20", "1")]
PATTERN = [("0", "HATCH"), ("8", "P"), ("2", "ANSI31"), ("70", "0"), ("91", "1"), ("92", "1"), ("93", "3"),
           ("72", "1"), ("10", "0"), ("20", "0"), ("11", "10"), ("21", "0"), ("72", "1"), ("10", "10"), ("20", "0"), ("11", "10"), ("21", "10"),
           ("72", "1"), ("10", "10"), ("20", "10"), ("11", "0"), ("21", "0"), ("97", "0"), ("75", "0"), ("76", "1"), ("52", "45.0"), ("41", "3.0"),
           ("77", "0"), ("78", "1"), ("53", "45"), ("43", "0"), ("44", "0"), ("45", "0"), ("46", "3"), ("79", "0"), ("47", "1"), ("98", "1"), ("10", "1"), ("20", "1")]
ARC = [("0", "HATCH"), ("8", "A"), ("2", "SOLID"), ("70", "1"), ("91", "1"), ("92", "1"), ("93", "2"),
       ("72", "2"), ("10", "0"), ("20", "0"), ("40", "5"), ("50", "0"), ("51", "180"), ("73", "1"),
       ("72", "1"), ("10", "-5"), ("20", "0"), ("11", "5"), ("21", "0"), ("97", "0"), ("75", "0"), ("76", "1"), ("98", "1"), ("10", "0"), ("20", "1")]
ISLAND = USER_EDGE[:-6] + [("92", "1"), ("93", "3"), ("72", "1"), ("10", "3"), ("20", "7"), ("11", "5"), ("21", "7"), ("72", "1"), ("10", "5"), ("20", "7"), ("11", "5"), ("21", "9"),
                           ("72", "1"), ("10", "5"), ("20", "9"), ("11", "3"), ("21", "7")] + USER_EDGE[-6:]
ISLAND[ISLAND.index(("91", "1"))] = ("91", "2")


def doc(*ents):
    L = [("0", "SECTION"), ("2", "ENTITIES")] + [p for e in ents for p in e] + [("0", "ENDSEC"), ("0", "EOF")]
    return NL.join(x for p in L for x in p) + NL


def pairs_of(e):
    return [(c, v) for c, v in e]


def test_parse_user_edge_block_ignores_elevation_and_seed():
    h = R.parse_hatches(doc(USER_EDGE))[0]
    assert h["layer"] == "VIA_PAVIMENTO" and h["solid"] and h["name"] == "SOLID"
    assert h["rings"] == [[(1.8, 5.2), (11.8, 5.2), (11.8, 15.2), (1.8, 15.2)]]


def test_polyline_path_pattern_arc_and_island():
    assert R.parse_hatches(doc(POLY))[0]["rings"] == [[(0.0, 0.0), (4.0, 0.0), (4.0, 3.0)]]
    p = R.parse_hatches(doc(PATTERN))[0]
    assert (p["solid"], p["name"], p["angle"], p["scale"]) == (False, "ANSI31", 45.0, 3.0) and len(p["rings"][0]) == 3
    a = R.parse_hatches(doc(ARC))[0]["rings"][0]
    assert len(a) == 25 and a[0] == (5.0, 0.0)
    assert abs(a[12][0]) < 1e-9
    assert abs(a[12][1] - 5.0) < 1e-9 and a[-1] == (-5.0, 0.0)
    i = R.parse_hatches(doc(ISLAND))[0]
    assert len(i["rings"]) == 2 and len(i["rings"][1]) == 3


def test_garbage_and_non_entities_hatch_ignored():
    assert R.parse_hatches("") == [] and R.parse_hatches("0\nHATCH\n") == [] and R.parse_hatches(doc([("0", "LINE"), ("8", "0")])) == []
    blocks = "0\nSECTION\n2\nBLOCKS\n" + NL.join(x for p in USER_EDGE for x in p) + "\n0\nENDSEC\n0\nEOF\n"
    assert R.parse_hatches(blocks) == []


def loads_like_dxf2000(text):
    """replica da logica de vertices do dxf2000.loads (CODIGO_01): todos os 10/20 da entidade"""
    L = text.replace("\r\n", "\n").split("\n")
    ps = [(L[i].strip(), L[i + 1].strip()) for i in range(0, len(L) - 1, 2)]
    out, i = [], 0
    while i < len(ps):
        if ps[i] == ("0", "HATCH"):
            j, verts = i + 1, []
            while j < len(ps) and ps[j][0] != "0":
                if ps[j][0] in ("10", "20"):
                    verts.append(ps[j])
                j += 1
            xs, ys, pts = [], [], []
            for cc, vv in verts:
                if cc == "10":
                    if xs and ys:
                        pts.append((xs.pop(0), ys.pop(0)))
                    xs.append(float(vv))
                else:
                    ys.append(float(vv))
            if xs and ys:
                pts.append((xs[0], ys[0]))
            out.append(pts)
            i = j
        else:
            i += 1
    return out


def test_sanitize_fixes_the_loads_bug():
    raw = loads_like_dxf2000(doc(USER_EDGE))[0]
    assert (0.0, 0.0) in raw and len(raw) != 4
    fixed = loads_like_dxf2000(R.sanitize_for_loads(doc(USER_EDGE)))[0]
    assert fixed == [(1.8, 5.2), (11.8, 5.2), (11.8, 15.2), (1.8, 15.2)]
    t = doc(USER_EDGE, [("0", "LINE"), ("8", "X")]).replace("\n", "\r\n")
    s = R.sanitize_for_loads(t)
    assert "\r\n" in s and "LINE" in s and R.sanitize_for_loads("sem nada") == "sem nada"
    bad = doc([("0", "HATCH"), ("8", "Z"), ("91", "1"), ("92", "1"), ("93", "1"), ("72", "9")])
    assert R.sanitize_for_loads(bad) == bad


class FakeLayer:
    def __init__(self, c="FFF"):
        self.color = c


class FakeModel:
    def __init__(self):
        self.entities, self.layers, self.currentlayer, self.n = {}, {"0": FakeLayer()}, "0", 0

    def add_layer(self, name, color="FFFFFF", lt="CONTINUOUS", lw=0.25):
        self.layers[name] = FakeLayer(color)

    def hatch(self, pts, pattern="LINES", angle=45.0, spacing=5.0):
        self.n += 1
        self.entities[self.n] = types.SimpleNamespace(kind="hatch", points=list(pts), pattern=pattern, hatchangle=angle, hatchspacing=spacing, layer=self.currentlayer)
        return self.n


def fake_dxfread(monkeypatch):
    m = types.ModuleType("core.dxfread")
    m.acitohex = lambda n: {3: "00FF00"}.get(n, "FFFFFF")

    def parse(text):
        return types.SimpleNamespace(layers={"VIA_PAVIMENTO": {"aci": 3, "linetype": "CONTINUOUS"}}, stats={"kinds": {"HATCH": 2, "MLEADER": 1}, "skipped": 3})

    def apply(drawing, model):
        return {"imported": 10, "skipped": 3, "kinds": dict(drawing.stats["kinds"])}

    m.parse, m.apply = parse, apply
    c = types.ModuleType("core")
    monkeypatch.setitem(sys.modules, "core", c)
    monkeypatch.setitem(sys.modules, "core.dxfread", m)
    return m


def test_install_and_apply_create_hatches_and_fix_stats(monkeypatch):
    m = fake_dxfread(monkeypatch)
    done = R.install(verbose=False)
    assert "core.dxfread.parse" in done and "core.dxfread.apply" in done and R.install(verbose=False) == []
    d = m.parse(doc(USER_EDGE, PATTERN))
    mod = FakeModel()
    res = m.apply(d, mod)
    assert len(mod.entities) == 2 and mod.currentlayer == "0"
    e1, e2 = mod.entities[1], mod.entities[2]
    assert (e1.layer, e1.pattern, len(e1.points)) == ("VIA_PAVIMENTO", "SOLID", 4) and mod.layers["VIA_PAVIMENTO"].color == "00FF00"
    assert (e2.layer, e2.pattern, e2.hatchangle, e2.hatchspacing) == ("P", "LINES", 45.0, 3.0)
    assert res["imported"] == 12 and res["skipped"] == 1 and res["kinds"] == {"MLEADER": 1} and res["hatches"] == 2


def test_failures_do_not_break_import(monkeypatch):
    m = fake_dxfread(monkeypatch)
    R.install(verbose=False)
    d = m.parse("lixo")
    assert d.vc_hatches == []
    d = m.parse(doc(USER_EDGE))
    mod = FakeModel()

    def boom(*a, **k):
        raise RuntimeError("x")

    mod.hatch = boom
    res = m.apply(d, mod)
    assert res["imported"] == 10 and "hatches" not in res and mod.currentlayer == "0"


def test_dxf2000_loads_receives_sanitized_text(monkeypatch):
    c = types.ModuleType("core")
    d2 = types.ModuleType("core.dxf2000")
    seen = []
    d2.loads = lambda text, model: seen.append(text) or {"imported": 1}
    monkeypatch.setitem(sys.modules, "core", c)
    monkeypatch.setitem(sys.modules, "core.dxf2000", d2)
    assert "core.dxf2000.loads" in R.install(verbose=False)
    assert d2.loads(doc(USER_EDGE), None) == {"imported": 1}
    assert loads_like_dxf2000(seen[0])[0] == [(1.8, 5.2), (11.8, 5.2), (11.8, 15.2), (1.8, 15.2)]
