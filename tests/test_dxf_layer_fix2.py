import pytest
from core import dxf2000, dxf_native
from model.cad_model_fase3 import CADModelFase3
from model.cad_model_fase4 import CADModelFase4


def pairs(txt):
    L = txt.replace("\r", "").split("\n")
    return [(L[i], L[i + 1]) for i in range(0, len(L) - 1, 2)]


def layer_records(txt):
    out, cur, in_layer = [], None, False
    ps = pairs(txt)
    for i, (c, v) in enumerate(ps):
        if c == "0" and v == "TABLE":
            in_layer = i + 1 < len(ps) and ps[i + 1] == ("2", "LAYER")
            cur = None
            continue
        if not in_layer:
            continue
        if c == "0" and v == "LAYER":
            cur = []
            out.append(cur)
        elif c == "0":
            in_layer, cur = False, None
        elif cur is not None:
            cur.append((c, v))
    return out


MODELS = [(dxf2000, CADModelFase3), (dxf_native, CADModelFase4)]


@pytest.mark.parametrize("mod,cls", MODELS)
def test_every_layer_record_has_plotstyle_handle(mod, cls):
    m = cls()
    m.currentlayer = "PAREDES"
    m.rect((0, 0), (10, 10))
    layers = layer_records(mod.dumps(m))
    assert len(layers) >= 3
    for rec in layers:
        assert ("390", "F") in rec and any(c == "2" for c, _ in rec)


@pytest.mark.parametrize("mod,cls", MODELS)
def test_objects_section_defines_plotstyle_placeholder(mod, cls):
    ps = pairs(mod.dumps(cls()))
    names = [ps[i + 1][1] for i, (c, v) in enumerate(ps[:-1]) if c == "0" and v == "SECTION"]
    assert names == ["HEADER", "TABLES", "BLOCKS", "ENTITIES", "OBJECTS"]
    assert [v for c, v in ps if c == "5"].count("F") == 1
    k = ps.index(("0", "ACDBPLACEHOLDER"))
    assert ps[k + 1] == ("5", "F") and ps[-1] == ("0", "EOF")
    assert ("350", "F") in ps and ("340", "F") in ps and ("3", "ACAD_PLOTSTYLENAME") in ps


@pytest.mark.parametrize("mod,cls", MODELS)
def test_handles_stay_unique(mod, cls):
    m = cls()
    m.rect((0, 0), (10, 10))
    m.circle((5, 5), 2.0)
    handles = [v for c, v in pairs(mod.dumps(m)) if c == "5"]
    assert len(handles) == len(set(handles))


def test_r2000_still_reads_back():
    m = CADModelFase3()
    m.currentlayer = "PAREDES"
    m.rect((0, 0), (10, 10))
    m.circle((20, 20), 5.0)
    st = dxf2000.loads(dxf2000.dumps(m), CADModelFase3())
    assert st["imported"] == 2
