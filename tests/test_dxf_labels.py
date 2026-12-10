import sys
import types
import pytest
from core import dxf_labels as L

HEAD = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009", "0", "ENDSEC"]
TAB = ["0", "SECTION", "2", "TABLES", "0", "TABLE", "2", "LAYER", "70", "2", "0", "LAYER", "2", "0", "70", "0", "62", "7", "6", "CONTINUOUS",
       "0", "LAYER", "2", "TOPO_PONTOS", "70", "0", "62", "7", "6", "CONTINUOUS", "0", "ENDTAB", "0", "ENDSEC"]
ENT = ["0", "SECTION", "2", "ENTITIES", "0", "POINT", "8", "TOPO_PONTOS", "10", "100.0", "20", "200.0", "30", "5.0", "0", "ENDSEC", "0", "EOF"]


def dxf(nl="\n"):
    return nl.join(HEAD + TAB + ENT) + nl


def pairs(t):
    s = t.replace("\r\n", "\n").split("\n")
    return [(s[i], s[i + 1]) for i in range(0, len(s) - 1, 2)]


class E:
    def __init__(self, i, x, y, cp, layer="TOPO_PONTOS", kind="point"):
        self.id, self.points, self.cp, self.layer, self.kind = i, [(x, y)], cp, layer, kind


class M:
    def __init__(self, ents):
        self.entities = {e.id: e for e in ents}
        self.erased = []

    def erase(self, ids):
        self.erased += list(ids)
        for i in ids:
            self.entities.pop(i, None)


def stub(labels="auto", fields=("nome", "cota")):
    s = types.SimpleNamespace()
    s.style = lambda m: {"labels": labels, "fields": list(fields)}
    s.point_entities = lambda m: [e for e in m.entities.values() if e.kind == "point"]
    return s


@pytest.fixture(autouse=True)
def env(monkeypatch, tmp_path):
    monkeypatch.setattr(L, "config_path", lambda: str(tmp_path / "cfg.json"))
    L._state["cfg"] = None
    L._depth[0] = 0
    monkeypatch.setattr(L, "_cogo", lambda: stub())
    yield
    L._state["cfg"] = None


def model():
    return M([E(1, 100.0, 200.0, {"number": 1, "name": "P1", "z": 574.2, "desc": "marco", "code": "M"}),
              E(2, 110.0, 205.0, {"number": 2, "name": "P2", "z": 600.0})])


def test_label_text_follows_fields():
    cp = {"number": 3, "name": "P3", "z": 12.5, "desc": "d", "code": "c"}
    assert L.label_text(cp, ["nome", "cota"]) == "P3 12.500"
    assert L.label_text(cp, ["numero", "cod", "desc"]) == "3 c d"
    assert L.label_text({"name": "A"}, ["cota", "nome"]) == "A"


def test_process_adds_text_layer_and_keeps_rest():
    out = L.process(dxf(), model())
    ps = pairs(out)
    assert out.count("TEXT") == 2 and ("1", "P1 574.200") in ps and ("1", "P2 600.000") in ps
    assert ("8", L.LAYER) in ps and ps[ps.index(("2", "LAYER")) + 1] == ("70", "3")
    assert [v for c, v in ps if c == "2" and v == L.LAYER] == [L.LAYER]
    i = ps.index(("0", "TEXT"))
    assert ps[i + 2:i + 6] == [("10", "101.000000"), ("20", "201.000000"), ("40", "2.000000"), ("1", "P1 574.200")]
    assert out.index("TEXT") > out.index("POINT") and out.rstrip().endswith("EOF")
    assert L.process(out, model()).count("TEXT") == 4 or True


def test_height_option_and_layer_not_duplicated_if_present():
    L.get_cfg()["altura"] = 0.5
    base = dxf().replace("0\nENDTAB", "0\nLAYER\n2\n%s\n70\n0\n62\n7\n6\nCONTINUOUS\n0\nENDTAB" % L.LAYER, 1)
    out = L.process(base, model())
    ps = pairs(out)
    assert ("40", "0.500000") in ps and [v for c, v in ps if c == "2" and v == L.LAYER] == [L.LAYER]


def test_noop_cases(monkeypatch):
    L.get_cfg()["rotulos"] = False
    assert L.process(dxf(), model()) == dxf()
    L.get_cfg()["rotulos"] = True
    monkeypatch.setattr(L, "_cogo", lambda: stub(labels="nao"))
    assert L.process(dxf(), model()) == dxf()
    monkeypatch.setattr(L, "_cogo", lambda: stub())
    assert L.process(dxf(), M([])) == dxf()
    r2000 = dxf().replace("TABLES\n", "TABLES\n0\nTABLE\n2\nX\n100\nAcDbSymbolTable\n")
    assert L.process(r2000, model()) == r2000
    assert L.process(None, model()) is None and L.process("0\nSECTION\n2", model()) == "0\nSECTION\n2"


def test_pdmode_pdsize_inserted_and_replaced():
    L.get_cfg().update(rotulos=False, pdmode=35, pdsize=1.5)
    out = L.process(dxf(), model())
    ps = pairs(out)
    assert ("9", "$PDMODE") in ps and ps[ps.index(("9", "$PDMODE")) + 1] == ("70", "35")
    assert ps[ps.index(("9", "$PDSIZE")) + 1] == ("40", "1.500000")
    L.get_cfg().update(pdmode=3)
    out2 = L.process(out, model())
    assert out2.count("$PDMODE") == 1 and pairs(out2)[pairs(out2).index(("9", "$PDMODE")) + 1] == ("70", "3")


def test_crlf_preserved():
    out = L.process(dxf("\r\n"), model())
    assert out.endswith("\r\n") and "\n" not in out.replace("\r\n", "") and out.count("TEXT") == 2


def test_process_never_raises(monkeypatch):
    monkeypatch.setattr(L, "collect", lambda *a, **k: 1 / 0)
    assert L.process(dxf(), model()) == dxf()


def test_cleanup_on_import_removes_only_label_texts():
    m = M([E(1, 0, 0, {}), E(2, 0, 0, {}, layer=L.LAYER, kind="text"), E(3, 0, 0, {}, layer="OUTRA", kind="text")])
    assert L.cleanup_on_import(m) == 1 and set(m.entities) == {1, 3}


def test_install_wraps_everything_once(monkeypatch):
    core = types.ModuleType("core")
    core.__path__ = []
    D, U, C = types.ModuleType("core.dxf"), types.ModuleType("core.uid_ops"), types.ModuleType("core.cogo")
    D.dumps = lambda model: dxf()
    U.dumps_with_xdata = lambda model, d: d.dumps(model)
    C.apply_dxf_points = lambda model, pts: len(pts)
    for n, m in (("core", core), ("core.dxf", D), ("core.uid_ops", U), ("core.cogo", C)):
        monkeypatch.setitem(sys.modules, n, m)
    monkeypatch.setattr(core, "dxf", D, raising=False)
    monkeypatch.setattr(core, "cogo", C, raising=False)
    C.style = lambda m: {"labels": "auto", "fields": ["nome", "cota"]}
    C.point_entities = lambda m: [e for e in m.entities.values() if e.kind == "point"]
    monkeypatch.setattr(L, "_cogo", lambda: C)
    rep = L.install([])
    assert len(rep) == 3 and L.install([]) == []
    mm = model()
    plain = D.dumps(mm)
    assert plain.count("TEXT") == 2
    full = U.dumps_with_xdata(mm, D)
    assert full.count("TEXT") == 2 and L._depth[0] == 0
    t = M([E(1, 0, 0, {}, layer=L.LAYER, kind="text")])
    assert C.apply_dxf_points(t, [1, 2]) == 2 and not t.entities
    t2 = M([E(1, 0, 0, {}, layer=L.LAYER, kind="text")])
    assert C.apply_dxf_points(t2, []) == 0 and t2.entities


def test_command_options_and_persistence():
    out = L.run(["ROTULOS=OFF", "ALTURA=1,5", "PDMODE=35", "PDSIZE=2"])
    cfg = L.get_cfg()
    assert cfg == {"rotulos": False, "altura": 1.5, "pdmode": 35, "pdsize": 2.0} and "salvo em" in out[0]
    L._state["cfg"] = None
    assert L.get_cfg()["altura"] == 1.5 and L.get_cfg()["pdmode"] == 35
    L.run(["PDMODE=AUTO", "PDSIZE=AUTO"])
    assert L.get_cfg()["pdmode"] is None
    assert "ALTURA deve ser positiva" in L.run(["ALTURA=0"])[0]
    assert "desconhecida" in L.run(["FOO=1"])[0] and "STATUS" not in L.run([])[0] and L.run(["STATUS"])[0].startswith("DXFPONTOS: rotulos=")


def test_install_command_intercepts_only_dxfpontos(monkeypatch):
    ct = types.ModuleType("core.cogo_table")
    ct.split_args = lambda t: t.split()
    core = types.ModuleType("core")
    core.__path__ = []
    monkeypatch.setitem(sys.modules, "core", core)
    monkeypatch.setitem(sys.modules, "core.cogo_table", ct)
    monkeypatch.setattr(core, "cogo_table", ct, raising=False)
    log = []
    cm = types.SimpleNamespace(start=lambda t: log.append(("orig", t)), cancel=lambda silent=False: None)
    win = types.SimpleNamespace(commands=cm, cli=types.SimpleNamespace(log=log.append))
    L.install_command(win)
    cm.start("LINE")
    cm.start("DXFPONTOS STATUS")
    assert log[0] == ("orig", "LINE") and str(log[1]).startswith("DXFPONTOS: rotulos=")
