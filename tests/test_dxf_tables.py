import sys
import types
import pytest
from core import dxf2000, dxf_native
from core import dxf_tables as T
from model.cad_model_fase3 import CADModelFase3
from model.cad_model_fase4 import CADModelFase4

MODELS = [(dxf2000, CADModelFase3), (dxf_native, CADModelFase4)]


def pairs(text):
    s = text.replace("\r\n", "\n").split("\n")
    return [(s[i], s[i + 1]) for i in range(0, len(s) - 1, 2)]


def build(mod, cls, appid_extra=False):
    """Saida do escritor; com appid_extra acrescenta um POINT com 2 aplicativos (e a tabela APPID so se o escritor ainda nao a grava)."""
    m = cls()
    m.currentlayer = "PAREDES"
    m.rect((511000.0, 7926000.0), (511050.0, 7926040.0))
    m.circle((511020.0, 7926020.0), 5.0)
    text = mod.dumps(m)
    if appid_extra:
        if "0\nTABLE\n2\nAPPID\n" not in text:
            tb = ["0", "TABLE", "2", "APPID", "5", "EFA1", "100", "AcDbSymbolTable", "70", "1", "0", "APPID", "5", "EFA2",
                  "100", "AcDbSymbolTableRecord", "100", "AcDbRegAppTableRecord", "2", "ACAD", "70", "0", "0", "ENDTAB"]
            anchor = "0\nTABLE\n2\nDIMSTYLE\n" if "0\nTABLE\n2\nDIMSTYLE\n" in text else "0\nTABLE\n2\nBLOCK_RECORD\n"
            text = text.replace(anchor, "\n".join(tb) + "\n" + anchor, 1)
        pt = ["0", "POINT", "5", "EFA3", "100", "AcDbEntity", "8", "TOPO_PONTOS", "100", "AcDbPoint", "10", "1.0", "20", "2.0", "30", "3.0",
              "1001", "VITACAD_COGO", "1000", "num=1", "1001", "OUTRO_APP", "1000", "x=1"]
        k = text.rindex("0\nENDSEC")
        text = text[:k] + "\n".join(pt) + "\n" + text[k:]
    return text


def table_names(text):
    ps = pairs(text)
    return [ps[i + 1][1] for i in range(len(ps) - 1) if ps[i] == ("0", "TABLE")]


def count_records(text, table):
    ps, n, inside = pairs(text), 0, False
    for i, (c, v) in enumerate(ps):
        if (c, v) == ("0", "TABLE"):
            inside = ps[i + 1] == ("2", table)
        elif (c, v) == ("0", "ENDTAB"):
            inside = False
        elif inside and c == "0":
            n += 1
    return n


def handles(text):
    ps = pairs(text)
    return [v for i, (c, v) in enumerate(ps) if c in ("5", "105") and not (i and ps[i - 1] == ("9", "$HANDSEED"))]


@pytest.mark.parametrize("mod,cls", MODELS)
def test_all_nine_tables_in_autocad_order(mod, cls):
    assert table_names(T.fix_r2000(build(mod, cls))) == T.CANON


@pytest.mark.parametrize("mod,cls", MODELS)
def test_counts_handles_and_handseed(mod, cls):
    out = T.fix_r2000(build(mod, cls, appid_extra=True))
    hs = handles(out)
    assert len(hs) == len(set(hs))
    ps = pairs(out)
    seed = int(ps[ps.index(("9", "$HANDSEED")) + 1][1], 16)
    assert seed > max(int(h, 16) for h in hs)
    for name in ("VPORT", "VIEW", "UCS", "LTYPE", "DIMSTYLE", "APPID"):
        i = ps.index(("2", name))
        assert ps[i + 1][0] == "5"
        if name != "DIMSTYLE":
            assert ps[i + 3] == ("70", str(count_records(out, name)))
    assert count_records(out, "VPORT") == 1 and count_records(out, "VIEW") == 0 and count_records(out, "UCS") == 0
    assert count_records(out, "DIMSTYLE") >= 1
    names = []
    for j in range(len(ps)):
        if ps[j] == ("0", "LTYPE"):
            k = j + 1
            while ps[k][0] != "2":
                k += 1
            names.append(ps[k][1].upper())
    assert names[:2] == ["BYBLOCK", "BYLAYER"] and "CONTINUOUS" in names


@pytest.mark.parametrize("mod,cls", MODELS)
def test_appid_gets_every_1001_without_duplicate_table(mod, cls):
    out = T.fix_r2000(build(mod, cls, appid_extra=True))
    assert out.count("0\nTABLE\n2\nAPPID\n") == 1
    ps = pairs(out)
    names = []
    for i in range(len(ps)):
        if ps[i] == ("0", "APPID"):
            j = i + 1
            while ps[j][0] != "2":
                j += 1
            names.append(ps[j][1])
    assert {"ACAD", "VITACAD_COGO", "OUTRO_APP"} <= set(names) and len(names) == len(set(names))
    assert ps[ps.index(("2", "APPID")) + 3] == ("70", str(len(names)))


@pytest.mark.parametrize("mod,cls", MODELS)
def test_idempotent_and_other_sections_untouched(mod, cls):
    raw = build(mod, cls, appid_extra=True)
    out = T.fix_r2000(raw)
    assert T.fix_r2000(out) == out
    assert out[out.index("0\nSECTION\n2\nBLOCKS"):] == raw[raw.index("0\nSECTION\n2\nBLOCKS"):]


@pytest.mark.parametrize("mod,cls", MODELS)
def test_vport_centered_on_drawing(mod, cls):
    ps = pairs(T.fix_r2000(build(mod, cls)))
    i = ps.index(("2", "*ACTIVE"))
    d = {}
    for c, v in ps[i:i + 40]:
        d.setdefault(c, v)
    assert abs(float(d["12"]) - 511025.0) < 30 and abs(float(d["22"]) - 7926020.0) < 30 and float(d["40"]) > 40


def test_duplicate_tables_are_left_alone():
    raw = build(dxf2000, CADModelFase3)
    dup = raw.replace("0\nTABLE\n2\nSTYLE\n", "0\nTABLE\n2\nSTYLE\n5\nEFB0\n100\nAcDbSymbolTable\n70\n0\n0\nENDTAB\n0\nTABLE\n2\nSTYLE\n", 1)
    assert dup != raw and T.fix_r2000(dup) == dup


def test_r12_and_foreign_text_untouched():
    r12 = "0\nSECTION\n2\nHEADER\n9\n$ACADVER\n1\nAC1009\n0\nENDSEC\n0\nEOF\n"
    assert T.fix_r2000(r12) == r12
    assert T.fix_r2000(None) is None and T.fix_r2000("") == ""
    assert T.fix_r2000("0\nSECTION\n2") == "0\nSECTION\n2"


def test_crlf_preserved():
    out = T.fix_r2000(build(dxf2000, CADModelFase3).replace("\n", "\r\n"))
    assert "\r\n" in out and "\n" not in out.replace("\r\n", "")


def test_loader_still_reads_fixed_file():
    m = CADModelFase3()
    m.currentlayer = "PAREDES"
    m.rect((0.0, 0.0), (10.0, 10.0))
    m.circle((5.0, 5.0), 2.0)
    assert dxf2000.loads(T.fix_r2000(dxf2000.dumps(m)), CADModelFase3())["imported"] == 2


def test_failure_returns_original(monkeypatch):
    monkeypatch.setattr(T, "fix_r2000", lambda t: 1 / 0)
    assert T._safe("abc") == "abc"


def test_install_wraps_both_writers_once(monkeypatch):
    core = types.ModuleType("core")
    core.__path__ = []
    a, b = types.ModuleType("core.dxf2000"), types.ModuleType("core.dxf_native")
    a.dumps = lambda m: build(dxf2000, CADModelFase3)
    b.dumps = lambda m, stylename="VITACAD", stylekw=None: build(dxf_native, CADModelFase4)
    for n, mod in (("core", core), ("core.dxf2000", a), ("core.dxf_native", b)):
        monkeypatch.setitem(sys.modules, n, mod)
    monkeypatch.setattr(core, "dxf2000", a, raising=False)
    monkeypatch.setattr(core, "dxf_native", b, raising=False)
    assert len(T.install([])) == 2 and T.install([]) == []
    assert table_names(a.dumps(None)) == T.CANON and table_names(b.dumps(None, stylename="X")) == T.CANON
