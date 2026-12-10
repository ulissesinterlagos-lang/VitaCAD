import pytest

from core import gpkg_crs as C


def test_special_and_geographic():
    assert C.crs_info(-1)[3] == "undefined" and C.crs_info(0)[3] == "undefined"
    n, org, i, wkt = C.crs_info(4674)
    assert (n, org, i) == ("SIRGAS 2000", "EPSG", 4674) and wkt.startswith("GEOGCS[") and "6378137,298.257222101" in wkt
    assert "298.25," in C.crs_info(4618)[3] and "6378160" in C.crs_info(4618)[3]
    assert C.crs_info(4326)[0] == "WGS 84"


@pytest.mark.parametrize("code,name,cm,fn", [
    (31978, "SIRGAS 2000 / UTM zone 18S", -75, 10000000), (31983, "SIRGAS 2000 / UTM zone 23S", -45, 10000000),
    (31985, "SIRGAS 2000 / UTM zone 25S", -33, 10000000), (29193, "SAD69 / UTM zone 23S", -45, 10000000),
    (32723, "WGS 84 / UTM zone 23S", -45, 10000000), (32633, "WGS 84 / UTM zone 33N", 15, 0),
])
def test_utm_definitions(code, name, cm, fn):
    n, org, i, wkt = C.crs_info(code)
    assert n == name and i == code and org == "EPSG"
    assert wkt.startswith('PROJCS["%s"' % name) and 'PARAMETER["central_meridian",%d]' % cm in wkt
    assert 'PARAMETER["false_northing",%d]' % fn in wkt and wkt.endswith('AUTHORITY["EPSG","%d"]]' % code)


def test_unknown_and_custom():
    assert C.crs_info(5880) is None and C.crs_info(99999) is None
    wkt = 'PROJCS["Teste",GEOGCS["x"]]'
    C.register_custom(5880, "SIRGAS 2000 / Brazil Polyconic", wkt)
    try:
        assert C.crs_info(5880)[3] == wkt and (5880, "SIRGAS 2000 / Brazil Polyconic") in C.supported()
        C.register_custom(5880, "outro", wkt)                                   # recadastrar o proprio custom pode
    finally:
        C._custom.pop(5880, None)
    with pytest.raises(ValueError):
        C.register_custom(31983, "x", wkt)                                       # nao sobrescreve embutidos
    with pytest.raises(ValueError):
        C.register_custom(5881, "x", "lixo")
    with pytest.raises(ValueError):
        C.register_custom(0, "x", wkt)


def test_supported_list_has_brazil_sets():
    codes = [c for c, _n in C.supported()]
    assert {4326, 4674, 4618} <= set(codes) and set(range(31978, 31986)) <= set(codes) and set(range(29188, 29196)) <= set(codes)
