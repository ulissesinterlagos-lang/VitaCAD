"""VitaCAD FASE 2 DIMENSOR - testes."""
import math

import pytest

from core import shp
from model import rectify, sig_advanced
from model.cad_model_dim2 import CADModelDim2


def test_shp_roundtrip(tmp_path):
    polys = [[(0, 0), (10, 0), (10, 10), (0, 10)],
             [(20, 0), (30, 0), (30, 10), (20, 10)]]
    recs = [{"MATRICULA": "M1", "AREA_M2": 100.0, "PROPRIET": "Joao"},
            {"MATRICULA": "M2", "AREA_M2": 100.0, "PROPRIET": "Maria"}]
    p = tmp_path / "m.shp"
    assert shp.write_shp(str(p), polys, recs) == 2
    assert (tmp_path / "m.shx").exists() and (tmp_path / "m.dbf").exists()
    data = shp.read_shp(str(p))
    assert len(data["geoms"]) == 2
    assert len(data["geoms"][0][0]) == 4
    assert data["attrs"][0]["MATRICULA"] == "M1"
    assert data["attrs"][1]["AREA_M2"] == pytest.approx(100.0)


def test_rectify_compare_and_fit():
    desc = [(0, 0), (10, 0), (10, 10), (0, 10)]
    surv = [(5, 5), (15, 5), (15, 15), (5, 15)]
    cmp_res = rectify.compare_perimeters(desc, surv)
    assert cmp_res["worst_dist"] == pytest.approx(0.0, abs=1e-9)
    assert cmp_res["verdict"] == "COMPATIVEL"
    fit = rectify.fit_vertices(desc, surv, tol=10.0)
    assert fit is not None
    assert fit["tx"] == pytest.approx(5.0, abs=1e-6)
    moved = rectify.apply_fit(desc, fit)
    assert moved[0] == pytest.approx((5.0, 5.0), abs=1e-6)
    rep = rectify.rectification_report(cmp_res, fit)
    assert "RETIFICACAO" in rep and "AJUSTE GEOMETRICO" in rep


def test_rectify_divergent():
    desc = [(0, 0), (10, 0), (10, 10), (0, 10)]
    surv = [(0, 0), (12, 0), (12, 10), (0, 10)]
    c = rectify.compare_perimeters(desc, surv, 0.1, 0.05)
    assert c["verdict"] == "DIVERGENTE"
    assert c["delta_area"] == pytest.approx(20.0)


def test_spatial_index_and_report():
    class P:
        def __init__(s, k, poly, a):
            s.matricula = k
            s.perimeter = poly
            s.area_m2 = a
            s.proprietario = "X"
            s.municipio = "C"
            s.uf = "MG"
            s.transcricao = ""
            s.codigo_incra = ""
            s.natureza = "URBANO"
            s.datum = "SIRGAS2000"
            s.zone = 23
            s.confrontantes = []

        def label(s):
            return s.matricula

    class R:
        def __init__(s):
            s.parcels = {"A": P("A", [(0, 0), (10, 0), (10, 10), (0, 10)], 100.0)}

    idx = sig_advanced.SpatialIndex(5.0)
    assert idx.build([("A", [(0, 0), (10, 0), (10, 10), (0, 10)])]) == 1
    assert idx.at((5, 5)) == ["A"]
    assert idx.at((50, 50)) == []
    assert "RELATORIO GERENCIAL" in sig_advanced.managerial_report(R())


def test_onr_and_vistoria():
    class P:
        matricula = "M1"
        transcricao = ""
        codigo_incra = "123"
        proprietario = "Joao"
        municipio = "Contagem"
        uf = "MG"
        natureza = "URBANO"
        datum = "SIRGAS2000"
        zone = 23
        area_m2 = 100.0
        confrontantes = ["A"]
        perimeter = [(334000.0, 7395000.0), (334010.0, 7395000.0),
                     (334010.0, 7395010.0), (334000.0, 7395010.0)]

        def label(self):
            return self.matricula

    d = sig_advanced.onr_payload(P(), 23)
    assert len(d["vertices"]) == 4 and d["area_ha"] == pytest.approx(0.01)
    assert "<VitaCADImovel>" in sig_advanced.onr_xml(P(), 23)
    kml, lat, lon = sig_advanced.vistoria_kml(P(), 23)
    assert "<kml" in kml and -25 < lat < -20
    assert "google.com/maps" in sig_advanced.maps_url(lat, lon)


def test_model_dim2_croqui_and_undo():
    m = CADModelDim2()
    assert "CROQUI_SETA" in m.layers and "PAREDES" in m.layers
    snap = m.snapshot()
    ids = m.arrow((0, 0), (10, 10), 2.0)
    ids += m.area_table([("M1", 100.0), ("M2", 200.0)], (0, -20), 4.0)
    ids += m.mark_divergence((5, 5))
    assert ids and all(i in m.entities for i in ids)
    m.restore(snap)
    assert not m.croquis
    m.restore({"entities": {}})
    assert isinstance(m.entities, dict)
