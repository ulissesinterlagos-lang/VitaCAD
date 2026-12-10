import dxf_hatch_diag as D


def tbl(ms="1F"):
    return [("0", "SECTION"), ("2", "TABLES"), ("0", "TABLE"), ("2", "BLOCK_RECORD"), ("5", "1"), ("100", "AcDbSymbolTableRecord"), ("70", "1"),
            ("0", "BLOCK_RECORD"), ("5", ms), ("100", "AcDbSymbolTableRecord"), ("100", "AcDbBlockTableRecord"), ("2", "*Model_Space"), ("0", "ENDTAB"), ("0", "ENDSEC")]


def edges(pts, close=True):
    n = len(pts) if close else len(pts) - 1
    out = [("93", str(n))]
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        out += [("72", "1"), ("10", str(a[0])), ("20", str(a[1])), ("11", str(b[0])), ("21", str(b[1]))]
    return out


def hatch(pts, owner="1F", solid=True, close=True, extra=False, with47=False):
    g = [("0", "HATCH"), ("5", "A1"), ("330", owner), ("100", "AcDbEntity"), ("8", "VIA_PAVIMENTO"), ("100", "AcDbHatch"), ("10", "0"), ("20", "0"), ("30", "0"),
         ("210", "0"), ("220", "0"), ("230", "1"), ("2", "SOLID"), ("70", "1" if solid else "0"), ("71", "0"), ("91", "1"), ("92", "1")] + edges(pts, close) + \
        [("97", "0"), ("75", "0"), ("76", "1")]
    if extra:
        g += [("52", "0"), ("41", "1"), ("77", "0"), ("78", "0")]
    if with47:
        g += [("47", "1.0")]
    return g + [("98", "1"), ("10", "1"), ("20", "1")]


def poly_hatch(with47=True):
    g = [("0", "HATCH"), ("5", "A"), ("330", "1F"), ("8", "L"), ("2", "SOLID"), ("70", "1"), ("91", "1"), ("92", "7"), ("72", "0"), ("73", "1"), ("93", "4")]
    for x, y in SQ:
        g += [("10", str(x)), ("20", str(y))]
    g += [("97", "0"), ("75", "0"), ("76", "1")] + ([("47", "1")] if with47 else []) + [("98", "1"), ("10", "1"), ("20", "1")]
    return g


def doc(ents, ms="1F"):
    ps = tbl(ms) + [("0", "SECTION"), ("2", "ENTITIES")] + [p for e in ents for p in e] + [("0", "ENDSEC"), ("0", "EOF")]
    return "\n".join(x for p in ps for x in p) + "\n"


SQ = [(0, 0), (10, 0), (10, 10), (0, 10)]


def test_good_edge_hatch_and_good_polyline_hatch_have_no_findings():
    rep, bad = D.analyze(doc([hatch(SQ)]))
    assert bad == [] and any("HATCH no arquivo: 1" in r for r in rep)
    rep, bad = D.analyze(doc([poly_hatch(True)]).replace("\n", "\r\n"))
    assert bad == [] and any("vertices=4" in r for r in rep)


def test_47_rule_measured_in_autocad():
    assert any("nao pode ter o grupo 47" in b for b in D.analyze(doc([hatch(SQ, with47=True)]))[1])
    assert any("exige o grupo 47" in b for b in D.analyze(doc([poly_hatch(False)]))[1])


def test_no_hatch_open_boundary_owner_pattern_groups_and_98():
    ln = [("0", "LWPOLYLINE"), ("8", "VIA_PISTA"), ("90", "2"), ("10", "0"), ("20", "0"), ("10", "1"), ("20", "1")]
    assert any("NENHUM HATCH" in b for b in D.analyze(doc([ln]))[1])
    assert any("NAO fecha" in b for b in D.analyze(doc([hatch(SQ, close=False)]))[1])
    assert any("dono 330" in b for b in D.analyze(doc([hatch(SQ, owner="ZZ")]))[1])
    assert any("grupos de padrao" in b for b in D.analyze(doc([hatch(SQ, extra=True)]))[1])
    g = [p for p in hatch(SQ) if p[0] != "98"]
    assert any("falta o grupo 98" in b for b in D.analyze(doc([g]))[1])


def test_self_intersection_detected():
    bow = [(0, 0), (10, 10), (10, 0), (0, 10)]
    assert any("auto-intersecta" in b for b in D.analyze(doc([hatch(bow)]))[1])


def test_r12_has_no_block_record_complaint():
    r12 = "0\nSECTION\n2\nHEADER\n9\n$ACADVER\n1\nAC1009\n0\nENDSEC\n0\nSECTION\n2\nENTITIES\n0\nLINE\n8\n0\n0\nENDSEC\n0\nEOF\n"
    rep, bad = D.analyze(r12)
    assert not any("BLOCK_RECORD" in b for b in bad) and any("R12" in x for x in rep)


def test_main_exit_codes(tmp_path, capsys):
    p = tmp_path / "a.dxf"
    p.write_text(doc([hatch(SQ)]), encoding="utf-8")
    assert D.main(["x", str(p)]) == 0 and "HATCH no arquivo: 1" in capsys.readouterr().out
    q = tmp_path / "b.dxf"
    q.write_text(doc([hatch(SQ, owner="ZZ")]), encoding="utf-8")
    assert D.main(["x", str(q)]) == 1 and D.main(["x"]) == 2
