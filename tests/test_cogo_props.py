from types import SimpleNamespace as NS

import pytest

PI = pytest.importorskip("core.propsinfo")


def test_cogo_number_and_ortho_rows_in_point_section():
    sp = NS(name="PPK0001", x=1.0, y=2.0, z=584.8856, code="PPK", desc="a.pos", ids=[7], number=12, z_ortho=591.25, attrs={"q": 1, "height_ref": "elipsoidal"})
    e = NS(id=7, kind="point", points=[(1.0, 2.0)], layer="TOPOPONTOS")
    m = NS(entities={7: e}, layers={"TOPOPONTOS": NS(color="#FFB020")}, current_layer="0", survey_points={"PPK0001": sp})
    secs = dict(PI.build_sections(m, {7}))
    p = dict(secs["Ponto topográfico"])
    assert p["Número"] == "12" and p["Altitude ortométrica"] == "591.2500" and p["Altitude (Z) elipsoidal"] == "584.8856" and "hgeoHNOR" in p["Pendência"]
    assert secs["Geral"] and dict(secs["Geral"])["Tipo"] == "POINT"
    sp.number = None
    del sp.z_ortho
    q = dict(dict(PI.build_sections(m, {7}))["Ponto topográfico"])
    assert "Número" not in q and "Altitude ortométrica" not in q
