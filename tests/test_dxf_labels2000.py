import sys
import types
import pytest
from core import dxf2000, dxf_native
from core import dxf_labels2000 as L
from model.cad_model_fase3 import CADModelFase3
from model.cad_model_fase4 import CADModelFase4

MODELS = [(dxf2000, CADModelFase3), (dxf_native, CADModelFase4)]
ITEMS = [(511001.0, 7926001.0, 2.0, "P1 574.200"), (511011.0, 7926011.0, 2.0, "P2 600.000")]


class StubDL(types.SimpleNamespace):
    pass


@pytest.fixture(autouse=True)
def stub(monkeypatch):
    cfg = {"rotulos": True, "altura": 2.0, "pdmode": None, "pdsize": None}
    dl = StubDL(LAYER="TOPO_PONTOS_TXT", get_cfg=lambda: cfg, collect=lambda model, c=None: list(ITEMS), cfg=cfg)
    monkeypatch.setattr(L, "_DL", lambda: dl)
    return dl


def pairs(text):
    s = text.replace("\r\n", "\n").split("\n")
    return [(s[i], s[i + 1]) for i in range(0, len(s) - 1, 2)]


def model(cls):
    m = cls()
    m.currentlayer = "PAREDES"
    m.rect((511000.0, 7926000.0), (511050.0, 7926040.0))
    return m


def with_plotstyle(text):
    """Garante o 390 nos LAYER (o escritor atual do projeto ja o grava; o antigo nao)."""
    if "\n390\n" in text:
        return text
    return text.replace("6\nCONTINUOUS\n0\nLAYER", "6\nCONTINUOUS\n390\nF\n0\nLAYER").replace("6\nCONTINUOUS\n0\nENDTAB", "6\nCONTINUOUS\n390\nF\n0\nENDTAB")


def records(ps, name):
    out = []
    for i, p in enumerate(ps):
        if p == ("0", name):
            j = i + 1
            while ps[j][0] != "0":
                j += 1
            out.append(ps[i:j])
    return out


def entities_end(ps):
    s = ps.index(("2", "ENTITIES"))
    return s, next(i for i in range(s, len(ps)) if ps[i] == ("0", "ENDSEC"))


@pytest.mark.parametrize("mod,cls", MODELS)
def test_text_entities_layer_owner_and_handles(mod, cls):
    m = model(cls)
    raw = with_plotstyle(mod.dumps(m))
    ps = pairs(L.process_r2000(raw, m))
    texts = [r for r in records(ps, "TEXT") if ("8", "TOPO_PONTOS_TXT") in r]
    assert [dict(r)["1"] for r in texts] == ["P1 574.200", "P2 600.000"]
    ms = [r for r in records(pairs(raw), "BLOCK_RECORD") if ("2", "*Model_Space") in r][0]
    owner = dict(ms)["5"]
    assert all(dict(r)["330"] == owner for r in texts)
    hs = [v for i, (c, v) in enumerate(ps) if c in ("5", "105") and not (i and ps[i - 1] == ("9", "$HANDSEED"))]
    assert len(hs) == len(set(hs))
    seed = int(ps[ps.index(("9", "$HANDSEED")) + 1][1], 16)
    assert seed > max(int(h, 16) for h in hs)
    d = dict(texts[0])
    assert d["10"] == "511001.000000" and d["20"] == "7926001.000000" and d["40"] == "2.000000" and ("100", "AcDbText") in texts[0]


@pytest.mark.parametrize("mod,cls", MODELS)
def test_layer_registered_with_plotstyle_and_count(mod, cls):
    m = model(cls)
    raw = with_plotstyle(mod.dumps(m))
    ps = pairs(L.process_r2000(raw, m))
    lay = [r for r in records(ps, "LAYER") if ("2", "TOPO_PONTOS_TXT") in r]
    assert len(lay) == 1 and ("390", "F") in lay[0] and ("100", "AcDbLayerTableRecord") in lay[0]
    n_before = len(records(pairs(raw), "LAYER"))
    i = ps.index(("2", "LAYER"))
    assert ps[i + 3] == ("70", str(n_before + 1)) and len(records(ps, "LAYER")) == n_before + 1


@pytest.mark.parametrize("mod,cls", MODELS)
def test_entities_and_later_sections_unchanged_and_idempotent(mod, cls):
    m = model(cls)
    raw = mod.dumps(m)
    out = L.process_r2000(raw, m)
    ra, fa = pairs(raw), pairs(out)
    s_ra, e_ra = entities_end(ra)
    s_fa, e_fa = entities_end(fa)
    n = e_ra - s_ra
    assert fa[s_fa:s_fa + n] == ra[s_ra:e_ra]
    assert e_fa - (s_fa + n) == 28 and len(records(fa[s_fa + n:e_fa] + [("0", "X")], "TEXT")) == 2
    assert fa[e_fa:] == ra[e_ra:]
    assert fa[-1] == ("0", "EOF") and fa[-2] == ("0", "ENDSEC")
    assert L.process_r2000(out, m) == out


def test_switches_pdmode_and_off(stub):
    m = model(CADModelFase3)
    raw = dxf2000.dumps(m)
    stub.cfg["rotulos"] = False
    assert L.process_r2000(raw, m) == raw
    stub.cfg.update(pdmode=35, pdsize=1.5)
    ps = pairs(L.process_r2000(raw, m))
    assert ps[ps.index(("9", "$PDMODE")) + 1] == ("70", "35") and ps[ps.index(("9", "$PDSIZE")) + 1] == ("40", "1.500000")
    assert ("8", "TOPO_PONTOS_TXT") not in ps
    stub.cfg.update(rotulos=True, pdmode=3)
    again = pairs(L.process_r2000(L.process_r2000(raw, m), m))
    assert len([1 for p in again if p == ("9", "$PDMODE")]) == 1


def test_untouched_and_failures(stub, monkeypatch):
    r12 = "0\nSECTION\n2\nHEADER\n9\n$ACADVER\n1\nAC1009\n0\nENDSEC\n0\nEOF\n"
    assert L.process_r2000(r12, None) == r12
    assert L.process_r2000(None, None) is None and L.process_r2000("0\nSECTION\n2", None) == "0\nSECTION\n2"
    m = model(CADModelFase3)
    raw = dxf2000.dumps(m)
    monkeypatch.setattr(stub, "collect", lambda *a, **k: 1 / 0)
    assert L.process_r2000(raw, m) == raw


def test_loader_reads_labeled_file(stub):
    m = model(CADModelFase3)
    raw = dxf2000.dumps(m)
    n_raw = dxf2000.loads(raw, CADModelFase3())["imported"]
    n_lab = dxf2000.loads(L.process_r2000(raw, m), CADModelFase3())["imported"]
    assert n_lab == n_raw + 2


def test_install_wraps_both_writers_once(monkeypatch, stub):
    core = types.ModuleType("core")
    core.__path__ = []
    a, b = types.ModuleType("core.dxf2000"), types.ModuleType("core.dxf_native")
    m2, m4 = model(CADModelFase3), model(CADModelFase4)
    a.dumps = lambda mdl: dxf2000.dumps(m2)
    b.dumps = lambda mdl, stylename="VITACAD", stylekw=None: dxf_native.dumps(m4)
    for n, mod in (("core", core), ("core.dxf2000", a), ("core.dxf_native", b)):
        monkeypatch.setitem(sys.modules, n, mod)
    monkeypatch.setattr(core, "dxf2000", a, raising=False)
    monkeypatch.setattr(core, "dxf_native", b, raising=False)
    assert len(L.install([])) == 2 and L.install([]) == []
    assert "P1 574.200" in a.dumps(m2) and "P2 600.000" in b.dumps(m4, stylename="X")


def test_real_dxf_labels_names_exist():
    DL = pytest.importorskip("core.dxf_labels")
    for name in ("LAYER", "get_cfg", "collect"):
        assert hasattr(DL, name)
