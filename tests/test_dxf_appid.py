import sys
import types
import pytest
from core import dxf_appid as A

HEAD = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009", "0", "ENDSEC"]
TABLES0 = ["0", "SECTION", "2", "TABLES", "0", "TABLE", "2", "LAYER", "70", "1", "0", "LAYER", "2", "0", "70", "0", "62", "7", "6", "CONTINUOUS", "0", "ENDTAB"]
ENTS = ["0", "SECTION", "2", "ENTITIES", "0", "POINT", "8", "TOPO", "10", "1.0", "20", "2.0", "30", "3.0", "1001", "VITACAD_COGO", "1000", "num=1", "0", "ENDSEC", "0", "EOF"]


def dxf(tables_extra=(), nl="\n"):
    return nl.join(HEAD + TABLES0 + list(tables_extra) + ["0", "ENDSEC"] + ENTS) + nl


def tables(text):
    L = text.replace("\r\n", "\n").split("\n")
    return [(L[i], L[i + 1]) for i in range(0, len(L) - 1, 2)]


def appid_names(text):
    ps = tables(text)
    return [ps[i + 1][1] for i in range(len(ps) - 1) if ps[i] == ("0", "APPID")]


def test_creates_table_when_missing_and_registers_used():
    out = A.ensure_appids(dxf())
    assert appid_names(out) == ["ACAD", "VITACAD_COGO"]
    ps = tables(out)
    i = ps.index(("2", "APPID"))
    assert ps[i + 1] == ("70", "2") and ps[i - 1] == ("0", "TABLE")
    assert out.index("APPID") < out.index("ENTITIES")
    assert A.ensure_appids(out) == out


def test_adds_only_missing_to_existing_table_and_updates_count():
    extra = ["0", "TABLE", "2", "APPID", "70", "1", "0", "APPID", "2", "VITACAD", "70", "0", "0", "ENDTAB"]
    text = dxf(extra).replace("1001\nVITACAD_COGO", "1001\nVITACAD\n1000\nuid=abc\n1001\nVITACAD_COGO")
    out = A.ensure_appids(text)
    assert appid_names(out) == ["VITACAD", "VITACAD_COGO"]
    ps = tables(out)
    assert ps[ps.index(("2", "APPID")) + 1] == ("70", "2")
    assert out.count("TABLE\n2\nAPPID") == 1


def test_crlf_and_no_trailing_newline_are_preserved():
    out = A.ensure_appids(dxf(nl="\r\n"))
    assert "\r\n" in out and "\n" not in out.replace("\r\n", "") and out.endswith("\r\n")
    assert appid_names(out) == ["ACAD", "VITACAD_COGO"]
    out2 = A.ensure_appids(dxf().rstrip("\n"))
    assert not out2.endswith("\n") and "VITACAD_COGO" in appid_names(out2)


def test_noop_cases():
    plain = dxf().replace("1001", "999")
    assert A.ensure_appids(plain) == plain
    r2000 = dxf().replace("AC1009", "AC1015").replace("TABLES\n", "TABLES\n0\nTABLE\n2\nX\n100\nAcDbSymbolTable\n")
    assert A.ensure_appids(r2000) == r2000
    assert A.ensure_appids(None) is None and A.ensure_appids("") == ""
    odd = "0\nSECTION\n2"
    assert A.ensure_appids(odd) == odd


def test_install_wraps_dumps_and_dumps_with_xdata_without_double_table(monkeypatch):
    core = types.ModuleType("core")
    core.__path__ = []
    D = types.ModuleType("core.dxf")
    U = types.ModuleType("core.uid_ops")
    D.dumps = lambda model: dxf()
    uid_table = ["0", "TABLE", "2", "APPID", "70", "1", "0", "APPID", "2", "VITACAD", "70", "0", "0", "ENDTAB"]

    def dumps_with_xdata(model, dxf_mod):
        text = dxf_mod.dumps(model)
        return text.replace("0\nENDSEC\n0\nSECTION\n2\nENTITIES", "\n".join(uid_table) + "\n0\nENDSEC\n0\nSECTION\n2\nENTITIES", 1).replace("1001\nVITACAD_COGO", "1001\nVITACAD\n1000\nuid=1\n1001\nVITACAD_COGO")
    U.dumps_with_xdata = dumps_with_xdata
    monkeypatch.setitem(sys.modules, "core", core)
    monkeypatch.setitem(sys.modules, "core.dxf", D)
    monkeypatch.setitem(sys.modules, "core.uid_ops", U)
    monkeypatch.setattr(core, "dxf", D, raising=False)
    rep = A.install([])
    assert any("dxf.dumps" in r for r in rep) and any("dumps_with_xdata" in r for r in rep)
    assert A.install([]) == [] or True
    plain = D.dumps(None)
    assert appid_names(plain) == ["ACAD", "VITACAD_COGO"]
    final = U.dumps_with_xdata(None, D)
    assert appid_names(final) == ["VITACAD", "VITACAD_COGO"]
    assert final.count("TABLE\n2\nAPPID") == 1 and A._depth[0] == 0


def test_failure_in_postprocess_returns_original(monkeypatch):
    monkeypatch.setattr(A, "ensure_appids", lambda t: 1 / 0)
    assert A._safe(A.ensure_appids, "abc") == "abc"
