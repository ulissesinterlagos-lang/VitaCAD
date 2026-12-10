import sys
import types

from core import dxf_hatch3 as H

EDGE = ["0","HATCH","5","15C","330","153","100","AcDbEntity","8","0","100","AcDbHatch","10","0.0","20","0.0","30","0.0","210","0.0","220","0.0","230","1.0",
"2","SOLID","70","1","71","0","91","1","92","1","93","2","72","1","10","1","20","5","11","11","21","5","72","1","10","11","20","5","11","1","21","5",
"97","0","75","0","76","1","47","1.0","98","1","10","6.0","20","10.0"]
POLY = ["0","HATCH","5","15D","330","153","100","AcDbEntity","8","0","100","AcDbHatch","2","SOLID","70","1","71","0","91","1","92","7","72","0","73","1","93","3",
"10","0","20","0","10","1","20","0","10","1","20","1","97","0","75","0","76","1","98","1","10","0.5","20","0.5"]


def doc(*ents, nl="\n"):
    L = ["0","SECTION","2","ENTITIES"] + [x for e in ents for x in e] + ["0","ENDSEC","0","EOF"]
    return nl.join(L) + nl


def codes(text):
    L = text.replace("\r\n", "\n").split("\n")[:-1]
    return [L[i] for i in range(0, len(L), 2)]


def _mods(monkeypatch, names):
    out = {}
    for n in ["core"] + names:
        out[n] = types.ModuleType(n)
        monkeypatch.setitem(sys.modules, n, out[n])
    return out


def test_edge_path_loses_47_and_is_idempotent():
    out = H.fix_hatches(doc(EDGE))
    c = codes(out)
    i = c.index("97")
    assert c[i:i + 4] == ["97", "75", "76", "98"] and "47" not in c
    assert H.fix_hatches(out) == out


def test_edge_path_with_empty_pattern_data_cleaned():
    e = list(EDGE)
    k = e.index("76")
    e[k + 2:k + 2] = ["52", "0.0", "41", "1.0", "77", "0", "78", "0"]
    assert not set(codes(H.fix_hatches(doc(e)))) & {"52", "41", "77", "78", "47"}


def test_polyline_path_gets_47_and_keeps_existing():
    c = codes(H.fix_hatches(doc(POLY)))
    k = c.index("76")
    assert c[k:k + 3] == ["76", "47", "98"]
    e = list(POLY)
    e[e.index("98"):e.index("98")] = ["47", "2.0"]
    assert H.fix_hatches(doc(e)) == doc(e)


def test_only_hatch_touched_and_crlf_kept():
    other = ["0","LWPOLYLINE","8","X","90","1","10","0","20","0"]
    t = doc(other, EDGE, other, nl="\r\n")
    out = H.fix_hatches(t)
    assert "\r\n" in out and "\n" not in out.replace("\r\n", "")
    a, b = t.replace("\r\n", "\n"), out.replace("\r\n", "\n")
    assert a.split("0\nHATCH")[0] == b.split("0\nHATCH")[0]
    assert a.split("0\nLWPOLYLINE")[-1] == b.split("0\nLWPOLYLINE")[-1]


def test_pattern_mixed_and_garbage_untouched():
    pat = list(EDGE)
    pat[pat.index("70") + 1] = "0"
    assert H.fix_hatches(doc(pat)) == doc(pat)
    mixed = list(POLY)
    k = mixed.index("97")
    mixed[k:k] = ["92", "1", "93", "1", "72", "1", "10", "0", "20", "0", "11", "1", "21", "1"]
    assert H.fix_hatches(doc(mixed)) == doc(mixed)
    for bad in (None, "", "sem hatch", "0\nHATCH\n"):
        assert H.safe(bad) == bad
    assert H.safe("0\nHATCH\n5\n") == "0\nHATCH\n5\n"


def test_install_wraps_dumps_once_and_finds_underscore_names(monkeypatch):
    m = _mods(monkeypatch, ["core.dxf2000", "core.dxf_native"])
    m["core.dxf2000"].dumps = lambda mo: doc(EDGE)
    m["core.dxf_native"].dumps = lambda mo, stylename="X": doc(POLY)
    done = H.install(verbose=False)
    assert "core.dxf2000.dumps" in done and "core.dxf_native.dumps" in done and H.install(verbose=False) == []
    assert "47" not in codes(m["core.dxf2000"].dumps(None))
    assert codes(m["core.dxf_native"].dumps(None, stylename="Y")).count("47") == 1


def test_save_wrapper_fixes_written_file(monkeypatch, tmp_path):
    m = _mods(monkeypatch, ["core.dxfnative"])

    def save(path, model, style="V"):
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(doc(EDGE, nl="\r\n"))
        return {"ok": 1}

    m["core.dxfnative"].save = save
    H.install(verbose=False)
    p = tmp_path / "n.dxf"
    assert m["core.dxfnative"].save(str(p), None) == {"ok": 1}
    raw = p.read_bytes().decode()
    assert "\r\n" in raw and "47" not in codes(raw)
    assert H._fix_file(str(p)) is False and H._fix_file(str(tmp_path / "nao.dxf")) is False


def test_install_ignores_helper_modules_and_prints(monkeypatch, capsys):
    m = _mods(monkeypatch, ["core.dxfhatch", "core.dxfcheck", "core.dxfnative", "core.dxfread"])
    m["core.dxfhatch"].dumps = lambda x: "keep"
    m["core.dxfread"].dumps = lambda x: "keep"
    m["core.dxfnative"].dumps = lambda x: doc(EDGE)
    H.install()
    out = capsys.readouterr().out
    assert "core.dxfnative.dumps" in out and "dxfhatch" not in out and "dxfread.dumps" not in out
    assert not getattr(m["core.dxfhatch"].dumps, "_hatch3", False)
