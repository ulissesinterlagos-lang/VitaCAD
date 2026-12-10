import math
import pytest

from model import coordparse as C


@pytest.mark.parametrize("tok,exp", [
    ("7.930.078,62", 7930078.62), ("7,930,078.62", 7930078.62), ("7 930 078,62", 7930078.62),
    ("7930078.62", 7930078.62), ("7930078,62", 7930078.62), ("510.000,00", 510000.0), ("510.000", 510000.0),
    ("510,000", 510000.0), ("-23,5475", -23.5475), ("\u221223.5475", -23.5475), ("0,500", 0.5), ("12,5", 12.5),
    ("7.930.078", 7930078.0), ("1.2.3", None), ("abc", None), ("", None), ("1,234.567,8", None)])
def test_parse_number(tok, exp):
    v = C.parse_number(tok)
    assert (v is None) if exp is None else v == pytest.approx(exp)


def test_parse_number_distance_not_thousands():
    assert C.parse_number("7.300", prefer_thousands=False) == pytest.approx(7.3)


def _one(txt, **kw):
    cs, info = C.find_coordinates(txt, **kw)
    assert len(cs) == 1, (txt, cs)
    return cs[0], info


@pytest.mark.parametrize("txt", [
    "marco M-01, de coordenadas N 7.930.078,62 m e E 510.000,00 m, cravado",
    "coordenadas E 510.000,00 m e N 7.930.078,62 m",
    "E=510000.00 N=7930078.62",
    "E: 510.000,00; N: 7.930.078,62",
    "Este 510.000,00 m, Norte 7.930.078,62 m",
    "N=7,930,078.62 m E=510,000.00 m",
    "N 7 930 078,62 E 510 000,00",
    "coordenadas 7.930.078,62 m N e 510.000,00 m E",
    "coordenadas X 510.000,00 Y 7.930.078,62",
    "coordenadas Y 7.930.078,62 X 510.000,00",
    "coordenadas UTM (510.000,00; 7.930.078,62)",
    "coordenadas planas 7930078,62 ; 510000,00",
    "coord. L 510.000,00 m N 7.930.078,62 m",
])
def test_utm_formats(txt):
    c, _ = _one(txt)
    assert c["kind"] == "utm" and c["e"] == pytest.approx(510000.0) and c["n"] == pytest.approx(7930078.62)


def test_xy_swapped_by_magnitude_warns():
    c, _ = _one("coordenadas X 7.930.078,62 Y 510.000,00")
    assert c["e"] == pytest.approx(510000.0) and c["n"] == pytest.approx(7930078.62) and c["warnings"]


@pytest.mark.parametrize("txt", [
    "rumo de N 45\u00b030' E e distancia de 12,50 m",
    "azimute de 55\u00b056'24\" e distancia de 7,30 m, ate o marco M-02",
    "Matricula n\u00ba 4.112, de propriedade de Maria, N 12 e E 7",
    "area de 30.000,00 m2 e perimetro de 683,09 m",
])
def test_no_false_positive(txt):
    cs, _ = C.find_coordinates(txt)
    assert cs == []


LAT, LON = -23.5475, -46.6333
GEO_OK = [
    "coordenadas geogr\u00e1ficas 23\u00b032'51,00\" S e 46\u00b037'59,88\" W",
    "latitude 23\u00b032'51,00\" S longitude 46\u00b037'59,88\" W",
    "S 23\u00b032'51,00\" W 46\u00b037'59,88\"",
    "-23\u00b032'51,00\" -46\u00b037'59,88\"",
    "coordenadas 23 32 51,00 S 46 37 59,88 W",
    "coordenadas 23:32:51.00S 46:37:59.88W",
    "Lat -23,5475 Lon -46,6333",
    "latitude: -23.5475 longitude: -46.6333",
    "coordenadas -23.5475, -46.6333",
    "23,5475\u00b0 S; 46,6333\u00b0 W",
    "23.5475\u00b0S 46.6333\u00b0O",
    "coordenadas 23\u00ba32\u203251,00\u2033 Sul / 46\u00ba37\u203259,88\u2033 Oeste",
    "coordenadas 23\u00b032'51,00\" 46\u00b037'59,88\"",
    "longitude 46\u00b037'59,88\" W latitude 23\u00b032'51,00\" S",
]


@pytest.mark.parametrize("txt", GEO_OK)
def test_geo_formats(txt):
    c, info = _one(txt)
    assert c["kind"] == "geo"
    assert c["lat"] == pytest.approx(LAT, abs=2e-5) and c["lon"] == pytest.approx(LON, abs=2e-5)
    assert info["zone"] == 23 and c["e"] and c["n"]
    from model import geodesy
    e, n, _ = geodesy.latlon_to_utm(c["lat"], c["lon"], 23, True, "SIRGAS2000")
    assert (c["e"], c["n"]) == (pytest.approx(e), pytest.approx(n))


def test_geo_assumed_hemisphere_warns_only_when_missing():
    c, _ = _one("coordenadas 23\u00b032'51,00\" 46\u00b037'59,88\"")
    assert any("SUL" in w for w in c["warnings"]) and any("OESTE" in w for w in c["warnings"])
    c, _ = _one("coordenadas 23\u00b032'51,00\" S 46\u00b037'59,88\" W")
    assert not c["warnings"]


def test_geo_north_east_positive():
    c, _ = _one("coordenadas 10\u00b030'00\" N 20\u00b015'00\" E")
    assert c["lat"] == pytest.approx(10.5) and c["lon"] == pytest.approx(20.25)


def test_zone_detection_and_datum():
    assert C.detect_zone("no fuso 22, coordenadas") == 22
    assert C.detect_zone("MC 51\u00b0 W") == 22
    assert C.detect_zone("meridiano central 45\u00b0 WGr") == 23
    c, info = _one("fuso 22 coordenadas -23.5475, -46.6333")
    assert info["zone"] == 22 and any("fora do fuso" in w for w in info["avisos"])
    c1, _ = _one("coordenadas -23.5475, -46.6333", datum="SAD69")
    c2, _ = _one("coordenadas -23.5475, -46.6333", datum="SIRGAS2000")
    assert math.hypot(c1["e"] - c2["e"], c1["n"] - c2["n"]) > 1.0 or c1["e"] != c2["e"]


def test_multiple_in_one_text_keep_order():
    txt = ("marco M-01, coordenadas N 7.930.078,62 m e E 510.000,00 m; deste ... marco M-02, de coordenadas "
           "N 7.930.082,71 m e E 510.006,05 m")
    cs, _ = C.find_coordinates(txt)
    assert [round(c["e"], 2) for c in cs] == [510000.0, 510006.05]
