import pytest

from core import osnap_ops as O


def test_bits_roundtrip_autocad_values():
    assert O.modes_to_osmode(("endpoint", "midpoint", "center", "intersection")) == 1 + 2 + 4 + 32
    assert O.modes_to_osmode(O.KEYS) == 1023
    assert O.modes_to_osmode(("endpoint",), osnap_on=False) == 1 + 16384
    modes, on = O.osmode_to_modes(16384 + 1 + 512)
    assert modes == ("endpoint", "nearest") and on is False
    assert O.osmode_to_modes(0) == ((), True)
    for n in (0, 1, 37, 1023, 16384 + 63):
        m, on = O.osmode_to_modes(n)
        assert O.modes_to_osmode(m, on) == n


def test_normalize_orders_and_filters():
    assert O.normalize(["nearest", "endpoint", "xx", "endpoint"]) == ("endpoint", "nearest")
    assert O.normalize(None) == ()


@pytest.mark.parametrize("words,exp", [
    (["END", "mid"], ("endpoint", "midpoint")),
    (["intersecao", "Perpendicular"], ("intersection", "perpendicular")),
    (["all"], O.KEYS), (["TODOS"], O.KEYS), (["none"], ()), (["padrao"], O.DEFAULT),
    (["ALL", "NONE", "END"], ("endpoint",)), (["topografia"], O.normalize(O.PRESETS["topografia"])),
    (["Ponto final", "tan"], ("endpoint", "tangent")),
])
def test_parse_words(words, exp):
    assert O.parse_words(words) == exp


def test_parse_words_invalid():
    with pytest.raises(ValueError):
        O.parse_words(["xyz"])


def test_describe_and_persistence():
    d = O.describe(("endpoint", "center"), True)
    assert "LIGADO" in d and "Ponto final" in d and "OSMODE=5" in d
    assert "desligado" in O.describe((), False) and "nenhum" in O.describe((), False)
    assert O.loads(O.dumps(("nearest", "endpoint"))) == ("endpoint", "nearest")
    assert O.loads("lixo") == O.DEFAULT and O.loads(None) == O.DEFAULT and O.loads("5") == O.DEFAULT


def test_every_mode_has_label_and_base_flag():
    for k, b, pt, en, ab, needs, desc in O.MODES:
        assert O.label(k) == pt and O.label(k, False) == en and len(ab) == 3 and desc
    assert {m[0] for m in O.MODES if m[5]} == {"perpendicular", "tangent"}
