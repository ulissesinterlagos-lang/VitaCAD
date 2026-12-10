"""VitaCAD LEGAL - testes de restituicao, LerMemo, topologia, geodesia e IO."""
import math

import pytest

from core import legal_io, legal_reports
from model import geodesy, memoparse, survey_legal, topology
from model.cad_model_legal import CADModelLegal
from model.legal import (Element, area_gauss, az_to_rumo, azimuth, diagnose, dms,
                         num, parse_angle, restitute, rumo_to_az)
from model.registry import Parcel, Registry

D = chr(176)


def test_num_and_angle():
    assert num("1.234,56") == pytest.approx(1234.56)
    assert num("120,50") == pytest.approx(120.5)
    assert parse_angle("45" + D + "30'00" + chr(34)) == pytest.approx(45.5)
    assert parse_angle("45 30 00") == pytest.approx(45.5)
    assert parse_angle("45,5") == pytest.approx(45.5)
    assert dms(45.5).startswith("45" + D + "30")


def test_rumo_roundtrip():
    for az in (10.0, 100.0, 200.0, 300.0):
        q, a = az_to_rumo(az)
        assert rumo_to_az(q, a) == pytest.approx(az, abs=1e-9)
    assert rumo_to_az("SE", 45.0) == pytest.approx(135.0)
    assert azimuth((0, 0), (10, 0)) == pytest.approx(90.0)


def test_restitute_closed_square_by_azimuth():
    els = [Element("az", angle=90.0, dist=10.0),
           Element("az", angle=0.0, dist=10.0),
           Element("az", angle=270.0, dist=10.0),
           Element("az", angle=180.0, dist=10.0)]
    res = restitute((0.0, 0.0), els, closed=True)
    assert res.perimeter == pytest.approx(40.0)
    assert res.linear_error == pytest.approx(0.0, abs=1e-9)
    assert res.area == pytest.approx(100.0)
    assert diagnose(res)["veredicto"] == "FECHA"


def test_restitute_internal_angles_ccw():
    els = [Element("az", angle=90.0, dist=10.0),
           Element("int", angle=90.0, dist=10.0),
           Element("int", angle=90.0, dist=10.0),
           Element("int", angle=90.0, dist=10.0)]
    res = restitute((0.0, 0.0), els, sense="CCW", closed=True)
    assert res.linear_error == pytest.approx(0.0, abs=1e-7)
    assert res.area == pytest.approx(100.0, rel=1e-6)


def test_restitute_deflection_and_closure_error():
    els = [Element("az", angle=0.0, dist=10.0),
           Element("defl", angle=90.0, dist=10.0, side="D"),
           Element("defl", angle=90.0, dist=10.0, side="D")]
    res = restitute((0.0, 0.0), els, closed=True)
    assert res.linear_error > 1.0
    assert diagnose(res)["veredicto"] == "NAO FECHA"


def test_curve_geometry_quarter():
    from model.legal import curve_geometry
    end, az2, samples, chord, delta = curve_geometry((0.0, 0.0), 0.0, 10.0,
                                                    math.pi * 10.0 / 2.0, "D")
    assert delta == pytest.approx(90.0)
    assert az2 == pytest.approx(90.0)
    assert end[0] == pytest.approx(10.0, abs=1e-6)
    assert end[1] == pytest.approx(10.0, abs=1e-6)
    assert len(samples) >= 5


def test_memoparse_full_text():
    txt = ("Inicia no vertice V1 de coordenadas E=334000,000 N=7395000,000; "
           "dai com azimute de 90" + D + "00'00" + chr(34) + " e distancia de 10,00 m, "
           "confrontando com Joao da Silva, ate o vertice V2; "
           "dai com azimute de 0" + D + "00'00" + chr(34) + " e distancia de 10,00 m, "
           "confrontando com Maria, ate o vertice V3; "
           "dai com azimute de 270" + D + "00'00" + chr(34) + " e distancia de 10,00 m, "
           "confrontando com a Estrada, ate o vertice V4; "
           "dai com azimute de 180" + D + "00'00" + chr(34) + " e distancia de 10,00 m, "
           "fechando o perimetro.")
    start, els, info = memoparse.parse_memo(txt)
    assert start == pytest.approx((334000.0, 7395000.0))
    assert len(els) == 4
    assert all(abs(e.dist - 10.0) < 1e-9 for e in els)
    assert len(info["confrontantes"]) >= 3
    res = restitute(start, els, closed=True)
    assert res.area == pytest.approx(100.0, rel=1e-6)
    assert res.linear_error == pytest.approx(0.0, abs=1e-6)


def test_memoparse_rumo_and_deflection():
    txt = ("rumo NE 45" + D + "00'00" + chr(34) + ", distancia de 14,142 m; "
           "deflexao a direita de 90" + D + "00'00" + chr(34) + ", distancia de 10,00 m;")
    _s, els, _i = memoparse.parse_memo(txt)
    assert els[0].kind == "rumo" and els[0].quad == "NE"
    assert els[1].kind == "defl" and els[1].side == "D"


def test_topology_overlap_and_gaps():
    a = [(0, 0), (10, 0), (10, 10), (0, 10)]
    b = [(5, 0), (15, 0), (15, 10), (5, 10)]
    ov = topology.overlap(a, b)
    assert ov.intersects and ov.area == pytest.approx(50.0, rel=1e-6)
    assert "exata" in ov.method
    c = [(20, 20), (30, 20), (30, 30), (20, 30)]
    assert not topology.overlap(a, c).intersects
    mosaic = [(0, 0), (20, 0), (20, 10), (0, 10)]
    g = topology.gaps(mosaic, [a, b], step=0.25)
    assert g["area"] == pytest.approx(50.0, rel=0.06)
    assert len(topology.vertex_coincidence(a, [(10, 0), (20, 0), (20, 10), (10, 10)], 0.01)) == 2
    assert not topology.vertex_coincidence(a, b, 0.01)


def test_topology_concave_grid():
    a = [(0, 0), (10, 0), (10, 10), (5, 5), (0, 10)]
    b = [(2, 2), (8, 2), (8, 8), (5, 5.5), (2, 8)]
    ov = topology.overlap(a, b, step=0.05)
    assert ov.intersects and ov.area > 0.0


def test_subdivision_ok_and_divergent():
    m = [(0, 0), (20, 0), (20, 10), (0, 10)]
    p1 = [(0, 0), (10, 0), (10, 10), (0, 10)]
    p2 = [(10, 0), (20, 0), (20, 10), (10, 10)]
    chk = topology.check_subdivision(m, [p1, p2], step=0.2)
    assert chk["ok_area"] and not chk["sobreposicoes_internas"]
    assert chk["veredicto"] == "COMPATIVEL"
    bad = topology.check_subdivision(m, [p1], step=0.2)
    assert bad["veredicto"] == "DIVERGENTE"


def test_geodesy_roundtrip_and_zone():
    lat, lon = -23.5505, -46.6333
    e, n, z = geodesy.latlon_to_utm(lat, lon)
    assert z == 23
    la2, lo2 = geodesy.utm_to_latlon(e, n, z)
    assert la2 == pytest.approx(lat, abs=1e-6)
    assert lo2 == pytest.approx(lon, abs=1e-6)
    t = geodesy.transpose_zone([(e, n)], 23, 22)
    back = geodesy.transpose_zone(t, 22, 23)
    assert back[0][0] == pytest.approx(e, abs=1e-2)
    assert back[0][1] == pytest.approx(n, abs=1e-2)


def test_sgl_roundtrip():
    lat0, lon0 = -23.55, -46.63
    e0, n0, z0 = geodesy.latlon_to_utm(lat0, lon0)
    loc = geodesy.utm_to_sgl([(e0, n0), (e0 + 100, n0 + 50)], lat0, lon0, 0.0, True, "WGS84", z0)
    assert loc[0][0] == pytest.approx(0.0, abs=1e-3)
    assert loc[0][1] == pytest.approx(0.0, abs=1e-3)
    back = geodesy.sgl_to_utm(loc, lat0, lon0, 0.0, True, "WGS84")
    assert back[1][0] == pytest.approx(e0 + 100, abs=0.05)
    assert back[1][1] == pytest.approx(n0 + 50, abs=0.05)


def test_trig_leveling_and_stakeout():
    z, dh, dz = survey_legal.trig_leveling(100.0, 1.5, 100.0, 0.0, 1.5)
    assert z == pytest.approx(100.0)
    assert dh == pytest.approx(100.0)
    rows = survey_legal.stakeout((0.0, 0.0), 0.0, [("P1", 10.0, 0.0, 5.0)])
    assert rows[0]["angulo_hz"] == pytest.approx(90.0)
    assert rows[0]["dist_hz"] == pytest.approx(10.0)
    assert "PONTO" in survey_legal.stakeout_ascii(rows)


def test_framed_traverse_and_transito():
    legs = [("P1", 0.0, 10.0), ("P2", 90.0, 10.0), ("P3", 90.0, 10.0), ("P4", 90.0, 10.0)]
    r = survey_legal.framed_traverse((0, 0), (0, 0), 90.0, 180.0, legs, "TRANSITO")
    assert r.method == "TRANSITO"
    assert r.perimeter == pytest.approx(40.0)
    adj = survey_legal.transito([(0, 0), (10, 0), (10, 10)], (0.2, 0.2))
    assert adj[-1][0] == pytest.approx(9.8)
    assert adj[-1][1] == pytest.approx(9.8)


def test_registry_and_model_legal(tmp_path):
    m = CADModelLegal()
    assert "LEGAL_PERIMETRO" in m.layers
    assert "PAREDES" in m.layers
    snap = m.snapshot()
    pts = [(0, 0), (10, 0), (10, 10), (0, 10)]
    key, ids = m.register_polygon(pts, "MAT-1", proprietario="Joao")
    assert key == "MAT-1" and ids
    assert m.registry.get("MAT-1").area_m2 == pytest.approx(100.0)
    p = tmp_path / "sig.json"
    m.registry.save(str(p))
    r2 = Registry()
    assert r2.load(str(p)) == 1
    m.restore(snap)
    assert not m.registry.parcels
    m.restore({"entities": {}})
    assert isinstance(m.entities, dict)


def test_io_ods_kml_docx_rtf(tmp_path):
    p = Parcel(matricula="M1", proprietario="Joao", datum="SIRGAS2000", zone=23,
               perimeter=[(334000.0, 7395000.0), (334010.0, 7395000.0),
                          (334010.0, 7395010.0), (334000.0, 7395010.0)],
               area_m2=100.0, confrontantes=["A", "B", "C", "D"])
    ods = tmp_path / "s.ods"
    legal_io.write_ods(str(ods), legal_io.sigef_sheets(p))
    sheets = legal_io.read_ods(str(ods))
    assert any(n == "Vertices" for n, _r in sheets)
    kml = tmp_path / "s.kml"
    legal_io.write_kml(str(kml), [p], 23)
    got = legal_io.read_kml(str(kml))
    assert got and len(got[0][1]) >= 4
    kmz = tmp_path / "s.kmz"
    legal_io.write_kml(str(kmz), [p], 23, kmz=True)
    assert legal_io.read_kml(str(kmz))
    dx = tmp_path / "m.docx"
    legal_io.write_docx(str(dx), "LINHA 1" + chr(10) + "LINHA 2")
    assert "LINHA 2" in legal_io.read_docx(str(dx))
    rt = tmp_path / "m.rtf"
    legal_io.write_rtf(str(rt), "MEMORIAL")
    assert "MEMORIAL" in legal_io.read_any_text(str(rt))


def test_reports():
    p = Parcel(matricula="M1", perimeter=[(0, 0), (10, 0), (10, 10), (0, 10)],
               area_m2=100.0, confrontantes=["A", "B", "C", "D"])
    txt = legal_reports.memorial(p)
    assert "MEMORIAL DESCRITIVO" in txt and "confrontando" in txt
    assert "Vertice" in legal_reports.memorial(p, tabular=True)
    assert "ROTEIRO" in legal_reports.roteiro(p)
    laudo = legal_reports.comparative_report("A", p.perimeter, "B",
                                             [(0, 0), (11, 0), (11, 10), (0, 10)])
    assert "LAUDO" in laudo and "Diferenca de area" in laudo
