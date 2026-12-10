import hatch_variantes as V

BLOCK = ["0","HATCH","5","15C","330","153","100","AcDbEntity","8","0","100","AcDbHatch","10","0.0","20","0.0","30","0.0","210","0.0","220","0.0","230","1.0",
"2","SOLID","70","1","71","0","91","1","92","1","93","4",
"72","1","10","1.0","20","5.0","11","11.0","21","5.0","72","1","10","11.0","20","5.0","11","11.0","21","15.0",
"72","1","10","11.0","20","15.0","11","1.0","21","15.0","72","1","10","1.0","20","15.0","11","1.0","21","5.0",
"97","0","75","0","76","1","47","1.0","98","1","10","6.0","20","10.0"]


def doc(nl="\n"):
    L = ["0","SECTION","2","ENTITIES"] + BLOCK + ["0","ENDSEC","0","EOF"]
    return nl.join(L) + nl


def tags(text):
    L = text.replace("\r\n", "\n").split("\n")[:-1]
    return [L[i] for i in range(0, len(L), 2)], [L[i + 1] for i in range(0, len(L), 2)]


def test_variants_have_expected_tails():
    for var, want in {"A": ["75","76","52","41","77","78","47","98"], "B": ["75","76","52","41","77","78","98"], "C": ["75","76","98"], "D": ["75","76","47","98"], "E": ["75","76","98"]}.items():
        ps, nl, tr = V.pairs_of(doc())
        c, v = tags(V.join(V.rewrite(ps, var), nl, tr))
        i = c.index("97")
        assert c[i + 1:i + 1 + len(want)] == want, var
        k = c.index("98")
        assert v[k] == "1" and (c[k + 1], v[k + 1], c[k + 2], v[k + 2]) == ("10", "6.0", "20", "10.0")
        assert c[-2:] == ["0", "0"] and v[-2:] == ["ENDSEC", "EOF"]


def test_polyline_variants_have_4_vertices_and_edges_variants_keep_them():
    ps, nl, tr = V.pairs_of(doc())
    c, v = tags(V.join(V.rewrite(ps, "D"), nl, tr))
    k = c.index("92")
    assert v[k] == "7" and c[k + 1:k + 4] == ["72", "73", "93"] and v[k + 3] == "4"
    assert [(v[k + 4 + 2 * n], v[k + 5 + 2 * n]) for n in range(4)] == [("1.0", "5.0"), ("11.0", "5.0"), ("11.0", "15.0"), ("1.0", "15.0")]
    ps, nl, tr = V.pairs_of(doc())
    c2, v2 = tags(V.join(V.rewrite(ps, "B"), nl, tr))
    assert c2.count("72") == 4 and v2[c2.index("92")] == "1"


def test_crlf_preserved_and_main(tmp_path, capsys):
    p = tmp_path / "h.dxf"
    p.write_bytes(doc("\r\n").encode())
    assert V.main(["x", str(p)]) == 0
    b = (tmp_path / "var_C.dxf").read_bytes()
    assert b"\r\n" in b and b"\n" not in b.replace(b"\r\n", b"")
    assert all((tmp_path / ("var_%s.dxf" % x)).exists() for x in "ABCDE")
    q = tmp_path / "n.dxf"
    q.write_text("0\nEOF\n")
    assert V.main(["x", str(q)]) == 1 and V.main(["x"]) == 2
