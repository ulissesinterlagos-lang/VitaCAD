from types import SimpleNamespace as NS

import pytest

PI = pytest.importorskip("core.propsinfo")
pytest.importorskip("core.pos_import")


def model_with_point(attrs_on_point=None, side=None):
    sp = NS(name="PPK0001", x=511015.62, y=7926044.65, z=584.8856, code="PPK", desc="ppk_GE.pos", ids=[10])
    if attrs_on_point is not None:
        sp.attrs = attrs_on_point
    ents = {10: NS(id=10, kind="line", points=[(0, 0), (1, 1)], layer="0", linetype="BYLAYER")}
    return NS(entities=ents, layers={"0": NS(color="#FFFFFF")}, current_layer="0", survey_points={"PPK0001": sp}, point_attrs=side or {})


def test_point_attrs_from_side_registry_and_linetype_text():
    side = {"PPK0001": {"q": 1, "ratio": 8.5, "sd_n": 0.0044, "height_ref": "elipsoidal"}}
    m = model_with_point(None, side)
    secs = dict(PI.build_sections(m, {10}))
    p = dict(secs["Ponto topográfico"])
    assert p["Qualidade (Q)"] == "1 (Fixa)" and p["σ Norte (m)"] == "0.0044" and p["Altitude (Z) elipsoidal"] == "584.8856" and "hgeoHNOR" in p["Pendência"]
    assert dict(secs["Geral"])["Tipo de linha"] == "PorCamada"


def test_attrs_on_point_win_over_registry_and_missing_registry_ok():
    m = model_with_point({"q": 2}, {"PPK0001": {"q": 1}})
    assert dict(dict(PI.build_sections(m, {10}))["Ponto topográfico"])["Qualidade (Q)"] == "2 (Flutuante)"
    m2 = model_with_point(None, None)
    del m2.point_attrs
    assert dict(dict(PI.build_sections(m2, {10}))["Ponto topográfico"])["Referência da altura"] == "não informada"
    m3 = model_with_point(None, {})
    m3.entities[10].linetype = "DASHED"
    assert dict(dict(PI.build_sections(m3, {10}))["Geral"])["Tipo de linha"] == "DASHED"
