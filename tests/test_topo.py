"""VitaCAD Topo - testes de topografia, terreno, coordenadas e quantitativos."""
import math

import pytest

from core import importers, reports
from model import coordsys, quantities, roadway, survey, terrain
from model.area_ops import (area_gauss, centroid, divide_by_direction,
                            divide_parallel_to_side, perimeter)
from model.cad_model_topo import CADModelTopo


def test_azimute_and_rumo():
    assert survey.azimute((0, 0), (0, 10)) == pytest.approx(0.0)
    assert survey.azimute((0, 0), (10, 0)) == pytest.approx(90.0)
    assert survey.azimute((0, 0), (0, -10)) == pytest.approx(180.0)
    assert survey.azimute((0, 0), (-10, 0)) == pytest.approx(270.0)
    q, a = survey.rumo(135.0)
    assert q == "SE" and a == pytest.approx(45.0)


def test_horizontal_distance():
    assert survey.horizontal_distance(100.0, dz=30.0) == pytest.approx(math.sqrt(9100.0))
    assert survey.horizontal_distance(100.0, vert_deg=60.0) == pytest.approx(50.0)


def test_traverse_closed_square():
    legs = [survey.Leg("P1", 0.0, 100.0), survey.Leg("P2", 90.0, 100.0),
            survey.Leg("P3", 90.0, 100.0), survey.Leg("P4", 90.0, 100.0)]
    res = survey.traverse_angles((0.0, 0.0, 10.0), 0.0, legs, closed=True)
    assert res.perimeter == pytest.approx(400.0)
    assert res.linear_error == pytest.approx(0.0, abs=1e-6)
    assert res.adjusted[0][1] == pytest.approx(0.0, abs=1e-6)


def test_bowditch_distributes_error():
    coords = [(0.0, 0.0), (100.0, 0.0), (100.0, 100.0)]
    adj = survey.bowditch(coords, (0.2, 0.0), 200.0)
    assert adj[0][0] == pytest.approx(0.0)
    assert adj[1][0] == pytest.approx(99.9)
    assert adj[2][0] == pytest.approx(99.8)


def test_irradiation():
    pts = survey.irradiation((100.0, 100.0, 5.0), 0.0, [("R1", 90.0, 50.0, 1.0)])
    assert pts[0][1] == pytest.approx(150.0, abs=1e-6)
    assert pts[0][2] == pytest.approx(100.0, abs=1e-6)
    assert pts[0][3] == pytest.approx(6.0)


def test_level_run_closure():
    sights = [survey.Sight("RN1", bs=1.5), survey.Sight("P1", fs=0.5),
              survey.Sight("P1", bs=2.0), survey.Sight("RN2", fs=1.0)]
    res = survey.level_run(100.0, sights, close_z=102.0)
    assert res.rows[-1][1] == pytest.approx(102.0)
    assert res.error == pytest.approx(0.0, abs=1e-9)


def test_level_run_error_adjusted():
    sights = [survey.Sight("RN1", bs=1.0), survey.Sight("P1", fs=1.0),
              survey.Sight("P1", bs=1.0), survey.Sight("RN2", fs=1.02)]
    res = survey.level_run(100.0, sights, close_z=100.0)
    assert res.error == pytest.approx(-0.02)
    assert res.adjusted[-1][1] == pytest.approx(100.0, abs=1e-9)


def test_area_perimeter_centroid():
    sq = [(0, 0), (10, 0), (10, 10), (0, 10)]
    assert abs(area_gauss(sq)) == pytest.approx(100.0)
    assert perimeter(sq) == pytest.approx(40.0)
    assert centroid(sq) == pytest.approx((5.0, 5.0))


def test_division_half():
    sq = [(0, 0), (10, 0), (10, 10), (0, 10)]
    pa, pb, seg = divide_parallel_to_side(sq, 50.0, 0)
    assert abs(area_gauss(pa)) == pytest.approx(50.0, abs=1e-4)
    assert abs(area_gauss(pb)) == pytest.approx(50.0, abs=1e-4)
    assert seg is not None


def test_division_by_direction():
    sq = [(0, 0), (20, 0), (20, 10), (0, 10)]
    pa, pb, _seg = divide_by_direction(sq, 100.0, 90.0)
    assert abs(area_gauss(pa)) == pytest.approx(100.0, abs=1e-3)


def test_tin_and_contours():
    pts = [(0, 0, 0), (10, 0, 10), (10, 10, 20), (0, 10, 10), (5, 5, 12)]
    tin = terrain.TIN(pts)
    assert len(tin.tris) >= 3
    z = tin.elevation(5.0, 5.0)
    assert z is not None and 5.0 < z < 20.0
    levels = terrain.contours(tin, 5.0)
    assert levels and all(len(pl) >= 1 for _lv, pl in levels)


def test_section_areas_and_volume():
    samples = [(-10.0, 12.0), (0.0, 10.0), (10.0, 8.0)]
    cut, fill = terrain.section_areas(samples, 10.0)
    assert cut == pytest.approx(10.0)
    assert fill == pytest.approx(10.0)
    vol = terrain.volume_sections([(0.0, 10.0, 10.0), (20.0, 10.0, 10.0)])
    assert vol["corte"] == pytest.approx(200.0)
    assert vol["aterro"] == pytest.approx(200.0)


def test_volume_platform_flat():
    pts = [(0, 0, 12), (100, 0, 12), (100, 100, 12), (0, 100, 12)]
    tin = terrain.TIN(pts)
    vol = terrain.volume_platform(tin, pts, 10.0, 10.0)
    assert vol["corte"] == pytest.approx(20000.0, rel=0.05)
    assert vol["aterro"] == pytest.approx(0.0, abs=1e-6)


def test_utm_roundtrip():
    lat, lon = -23.5505, -46.6333
    e, n, z = coordsys.latlon_to_utm(lat, lon)
    assert z == 23
    la2, lo2 = coordsys.utm_to_latlon(e, n, z)
    assert la2 == pytest.approx(lat, abs=1e-6)
    assert lo2 == pytest.approx(lon, abs=1e-6)


def test_helmert_identity_and_shift():
    src = [(0, 0), (10, 0), (0, 10)]
    dst = [(100, 100), (110, 100), (100, 110)]
    par = coordsys.helmert2d(src, dst)
    assert par["escala"] == pytest.approx(1.0)
    assert par["tx"] == pytest.approx(100.0)
    assert par["ty"] == pytest.approx(100.0)
    assert par["rms"] == pytest.approx(0.0, abs=1e-9)


def test_circular_curve_elements():
    c = roadway.circular_curve(90.0, 100.0)
    assert c["T"] == pytest.approx(100.0)
    assert c["L"] == pytest.approx(math.pi * 100.0 / 2.0)
    st = roadway.curve_stations(1000.0, c)
    assert st["PC"] == pytest.approx(900.0)
    assert st["PT"] == pytest.approx(900.0 + c["L"])


def test_vertical_curve_extreme():
    vc = roadway.vertical_curve(1000.0, 100.0, -2.0, 2.0, 200.0)
    assert vc["PVC"] == pytest.approx(900.0)
    assert vc["PVT"] == pytest.approx(1100.0)
    assert vc["extremo"]["tipo"] == "BAIXO"
    assert vc["extremo"]["estaca"] == pytest.approx(1000.0)
    assert vc["elev"](900.0) == pytest.approx(102.0)


def test_importers_csv_and_gsi():
    txt = "P,N,E,Z,D" + chr(10) + "P1,100.0,200.0,10.0,MARCO" + chr(10)
    rows, errs = importers.parse_points(txt, "PNEZD", ",")
    assert len(rows) == 1 and not errs
    assert rows[0]["x"] == pytest.approx(200.0)
    assert rows[0]["y"] == pytest.approx(100.0)
    gsi = "110001+0000000000000001 81..00+0000000000200000 82..00+0000000000100000 83..00+0000000000010000"
    grows, _e = importers.parse_gsi(gsi)
    assert len(grows) == 1
    assert grows[0]["x"] == pytest.approx(200.0, rel=1e-6)


def test_model_topo_points_and_undo_compat():
    m = CADModelTopo()
    assert "TOPO_PONTOS" in m.layers
    assert "PAREDES" in m.layers
    snap = m.snapshot()
    n = m.add_survey_point("M1", 10.0, 20.0, 5.0, "MARCO")
    assert n == "M1" and len(m.survey_points["M1"].ids) >= 3
    assert all(i in m.entities for i in m.survey_points["M1"].ids)
    m.restore(snap)
    assert not m.survey_points
    legacy = {"entities": {}}
    m.restore(legacy)
    assert isinstance(m.entities, dict)


def test_model_topo_contours_and_takeoff():
    m = CADModelTopo()
    for i, (x, y, z) in enumerate([(0, 0, 0), (100, 0, 10), (100, 100, 20), (0, 100, 10)]):
        m.add_survey_point("P" + str(i), x, y, z)
    tin = m.build_surface("MDT")
    assert tin is not None
    levels = terrain.contours(tin, 5.0)
    ids = m.draw_contours(levels, 5)
    assert ids and all(i in m.entities for i in ids)
    m.current_layer = "PAREDES"
    m.rect((0, 0), (10, 10))
    t = quantities.takeoff(m)
    assert t["por_camada"]["PAREDES"]["area"] == pytest.approx(100.0)
    assert "CURVAS_NIVEL" in t["por_camada"] or "CURVAS_MESTRAS" in t["por_camada"]


def test_reports_and_memorial():
    m = CADModelTopo()
    for i, (x, y) in enumerate([(0, 0), (100, 0), (100, 100), (0, 100)]):
        m.add_survey_point("V" + str(i + 1), x, y, 0.0)
    txt = quantities.memorial(m.point_list())
    assert "MEMORIAL DESCRITIVO" in txt
    assert "10000.000" in txt
    rows = quantities.coordinate_table(m.point_list())
    rep = reports.coordinate_report(rows)
    assert "QUADRO DE COORDENADAS" in rep
    assert "<pre>" in reports.to_html(rep)
