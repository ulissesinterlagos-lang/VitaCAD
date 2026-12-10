import types
import pytest
from core import dxf_hatch2 as H


def mk(solid=True, extra_pattern=True):
    g = [("0", "HATCH"), ("5", "A1"), ("330", "1F"), ("100", "AcDbEntity"), ("8", "VIA_PAVIMENTO"), ("100", "AcDbHatch"), ("10", "0.0"), ("20", "0.0"), ("30", "0.0"),
         ("210", "0.0"), ("220", "0.0"), ("230", "1.0"), ("2", "SOLID" if solid else "ANSI31"), ("70", "1" if solid else "0"), ("71", "0"), ("91", "1"), ("92", "1"),
         ("93", "2"), ("72", "1"), ("10", "0"), ("20", "0"), ("11", "5"), ("21", "0"), ("72", "1"), ("10", "5"), ("20", "0"), ("11", "0"), ("21", "0"),
         ("97", "0"), ("75", "0"), ("76", "1" if solid else "1")]
    if extra_pattern:
        g += [("52", "0.0"), ("41", "1.0"), ("77", "0"), ("78", "0" if solid else "1")]
        if not solid:
            g += [("53", "45.0"), ("43", "0.0"), ("44", "0.0"), ("45", "-1.0"), ("46", "1.0"), ("79", "0")]
    g += [("47", "1.0"), ("98", "1"), ("10", "2.5"), ("20", "0.0")]
    return g


def txt(groups, nl="\n", tail=True):
    body = nl.join(x for p in groups for x in p)
    return ("0" + nl + "SECTION" + nl + "2" + nl + "ENTITIES" + nl + body + nl + "0" + nl + "ENDSEC" + nl + "0" + nl + "EOF") + (nl if tail else "")


def codes(t, which="HATCH"):
    L = t.replace("\r\n", "\n").split("\n")
    ps = [(L[i].strip(), L[i + 1]) for i in range(0, len(L) - 1, 2)]
    i = [k for k, p in enumerate(ps) if p == ("0", which)][0]
    j = i + 1
    while ps[j][0] != "0":
        j += 1
    return [c for c, _ in ps[i + 1:j]]


def test_solid_loses_pattern_only_groups_and_keeps_47_98():
    t = txt(mk())
    out = H.fix_solid(t)
    c = codes(out)
    # Edge-based (92=1, 72=1): nao deve haver grupos de padrao (52/41/77/78)
    # nem 47 entre 76 e 98; o AutoCAD aceita 75,76,98 sem 47.
    assert not {"52", "41", "77", "78"} & set(c[c.index("76"):])
    assert "47" not in c[c.index("76"):c.index("98")]
    assert c[c.index("76") + 1:c.index("76") + 3] == ["98", "10"]
    assert H.fix_solid(out) == out
    assert H.check_solid(out) == []


def test_solid_without_47_gets_it():
    # Edge-based solido: nunca deve adicionar 47 (AutoCAD rejeita).
    g = [p for p in mk() if p[0] != "47"]
    c = codes(H.fix_solid(txt(g)))
    assert "47" not in c[c.index("76"):c.index("98")]
    assert c[c.index("76") + 1] == "98"


def test_pattern_hatch_and_other_text_untouched():
    t = txt(mk(solid=False))
    assert H.fix_solid(t) == t
    assert H.fix_solid(None) is None and H.fix_solid("abc") == "abc" and H.fix_solid("0\nEOF\n") == "0\nEOF\n"
    clean = txt([p for p in mk(extra_pattern=False) if p[0] != "47"])
    assert H.fix_solid(clean) == clean


def test_crlf_and_no_trailing_newline_preserved():
    t = txt(mk(), nl="\r\n", tail=False)
    out = H.fix_solid(t)
    assert "\r\n" in out and not out.endswith("\r\n") and "\n" not in out.replace("\r\n", "")
    assert "52" not in codes(out)[codes(out).index("76"):]


def test_two_hatches_and_everything_else_unchanged():
    g = mk() + mk()
    t = txt(g)
    out = H.fix_solid(t)
    assert out.count("HATCH") == 2 and "ENDSEC" in out and out.endswith("EOF\n")
    assert len(out.split("\n")) == len(t.split("\n")) - 2 * 10  # 8 (padrao) + 2 (47) por hatch edge-based


def test_failure_returns_original(monkeypatch):
    monkeypatch.setattr(H, "fix_solid", lambda t: 1 / 0)
    assert H.safe("abc HATCH") == "abc HATCH"


def test_install_wraps_writers_and_check(monkeypatch):
    import sys
    raw = txt(mk())
    a, b, k = types.ModuleType("core.dxf2000"), types.ModuleType("core.dxf_native"), types.ModuleType("core.dxf_check")
    a.dumps = lambda m: raw
    b.dumps = lambda m, style_name="X": raw
    k.check_text = lambda t: [("AVISO", 0, "x")]
    core = types.ModuleType("core")
    for n, mod in (("core", core), ("core.dxf2000", a), ("core.dxf_native", b), ("core.dxf_check", k)):
        monkeypatch.setitem(sys.modules, n, mod)
    rep = H.install()
    assert len(rep) == 3 and "52" not in codes(a.dumps(None))[codes(a.dumps(None)).index("76"):]
    assert "52" not in codes(b.dumps(None, style_name="Y"))[codes(b.dumps(None)).index("76"):]
    assert k.check_text(raw)[0] == ("AVISO", 0, "x") and any(x[0] == "ERRO" for x in k.check_text(raw))
    assert H.install() == []
