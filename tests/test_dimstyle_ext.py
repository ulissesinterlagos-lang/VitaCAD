import types

import pytest

from model import dimstyle_ext as X
from model.cad_model_ext import CADModelEx as Model
from model.dimstyle import DimStyle


def dim_entities(n=2, style=""):
    m = Model()
    out = []
    for i in range(n):
        eid = m.dimension("aligned", (0, 0), (10 + i, 0), (5, 3), 10.0 + i)
        if style:
            m.entities[eid].dim_style = style
        out.append(m.entities[eid])
    return m, out


def test_new_fields_have_defaults_and_old_positional_construction_still_works():
    s = DimStyle()
    assert (s.font, s.arrow_first, s.arrow_second, s.arrow_leader, s.text_placement) == ("Arial", "closed", "closed", "closed", "above")
    assert (s.decimal_sep, s.thousands_sep, s.zero_suppress, s.rounding, s.angle_unit) == (".", "", "none", 0.0, "deg")
    old = DimStyle("X", 2.0, 2.0, 1.0, 1.5, 0.6, 3, "", " m", 1.0, "COTAS", False, 1.0)
    assert old.decimals == 3 and old.suffix == " m" and old.scale == 1.0 and old.font == "Arial"


def test_builtins_include_new_br_styles():
    b = X.StyleBookEx()
    assert {"PADRAO", "TOPO_1000", "ARQ_50", "MECANICA", "TOPO_BR", "ARQ_TICK"} <= set(b.names())
    assert b.get("TOPO_BR").decimal_sep == "," and b.get("ARQ_TICK").arrow_first == "tick"
    assert b.current == "PADRAO" and b.is_builtin("topo_br") and not b.is_builtin("zzz")


@pytest.mark.parametrize("field,val,exp", [
    ("text_height", "2,5", 2.5), ("decimals", "3", 3), ("decimals", 2.0, 2), ("arrow_first", " TICK ", "tick"),
    ("text_bold", "sim", True), ("text_bold", "nao", False), ("text_color", "#ff0000", "#FF0000"),
    ("line_color", "bylayer", "BYLAYER"), ("decimal_sep", ",", ","), ("thousands_sep", " ", " "),
    ("font", "Segoe UI", "Segoe UI"), ("prefix", "~", "~"), ("layer", "COTAS_2", "COTAS_2"),
    ("angle_unit", "dms", "dms"), ("text_placement", "centered", "centered"),
])
def test_validate_field_ok(field, val, exp):
    assert X.validate_field(field, val) == exp


@pytest.mark.parametrize("field,val", [
    ("text_height", 0), ("text_height", "abc"), ("text_height", float("nan")), ("text_height", True), ("decimals", 9),
    ("decimals", 1.5), ("arrow_first", "seta"), ("text_bold", "talvez"), ("text_color", "red"), ("decimal_sep", ";"),
    ("thousands_sep", "ab"), ("font", "  "), ("prefix", "x" * 21), ("layer", "A:B"), ("layer", ""), ("zero_suppress", "x"),
    ("unit_scale", 0), ("scale", 0), ("nope", 1), ("angle_decimals", -1),
])
def test_validate_field_rejects(field, val):
    with pytest.raises(ValueError):
        X.validate_field(field, val)


@pytest.mark.parametrize("name", ["", "  ", "a" * 41, "a:b", "a,b", 'a"b', "a<b", "a=b", "a\tb"])
def test_validate_name_rejects(name):
    with pytest.raises(ValueError):
        X.validate_name(name)


def test_style_from_dict_tolerant():
    st, w = X.style_from_dict({"name": " Meu ", "text_height": 3, "arrow_first": "tick", "decimals": "x", "foo": 1})
    assert st.name == "Meu" and st.text_height == 3.0 and st.arrow_first == "tick" and st.decimals == 2
    assert any("decimals" in x for x in w) and any("foo" in x for x in w)
    with pytest.raises(ValueError):
        X.style_from_dict({"text_height": 3})


def test_new_copy_modify_atomic():
    b = X.StyleBookEx()
    st = b.new("Meu", base="TOPO_BR", text_height="3")
    assert st.name == "Meu" and st.text_height == 3.0 and st.decimal_sep == ","
    with pytest.raises(ValueError):
        b.new("meu")                                                    # nome repetido sem diferenciar caixa
    with pytest.raises(ValueError):
        b.new("Outro", base="naoexiste")
    assert b.duplicate("Meu", "Meu2").text_height == 3.0
    assert b.modify("Meu", text_height=4, arrow_first="open") == ["text_height", "arrow_first"]
    assert b.modify("MEU", text_height=4) == []
    before = b.get("Meu").text_height
    with pytest.raises(ValueError):
        b.modify("Meu", text_height=9, decimals=99)                    # tudo ou nada
    assert b.get("Meu").text_height == before
    with pytest.raises(ValueError):
        b.modify("Meu", name="X")


def test_current_and_get_fallbacks():
    b = X.StyleBookEx()
    assert b.set_current("topo_br") == "TOPO_BR" and b.get().name == "TOPO_BR"
    with pytest.raises(ValueError):
        b.set_current("zzz")
    b.current = "sumiu"
    assert b.get().name == "PADRAO"


def test_rename_updates_entities_and_current():
    b = X.StyleBookEx()
    m, ents = dim_entities(3, style="Meu")
    b.new("Meu")
    b.set_current("Meu")
    assert b.rename("meu", "Novo", ents) == 3
    assert all(e.dim_style == "Novo" for e in ents) and b.current == "Novo" and b.find("Meu") is None
    with pytest.raises(ValueError):
        b.rename("PADRAO", "X")
    with pytest.raises(ValueError):
        b.rename("Novo", "TOPO_1000")
    assert b.rename("Novo", "NOVO", ents) == 3                                # so troca a caixa


def test_delete_rules():
    b = X.StyleBookEx()
    m, ents = dim_entities(2, style="Meu")
    b.new("Meu")
    with pytest.raises(ValueError):
        b.delete("PADRAO")
    b.set_current("Meu")
    with pytest.raises(ValueError):
        b.delete("Meu")
    b.set_current("PADRAO")
    with pytest.raises(ValueError) as ei:
        b.delete("Meu", ents)
    assert "2 cota" in str(ei.value)
    with pytest.raises(ValueError):
        b.delete("Meu", ents, replace_with="Meu")
    assert b.delete("Meu", ents, replace_with="TOPO_BR") == 2
    assert all(e.dim_style == "TOPO_BR" for e in ents) and b.find("Meu") is None
    assert b.delete("ARQ_50") == 0 and b.find("ARQ_50") is None


def test_reset_builtin_and_usage_and_diff():
    b = X.StyleBookEx()
    b.modify("TOPO_1000", text_height=9)
    assert b.reset_to_builtin("topo_1000").text_height == 2.0
    with pytest.raises(ValueError):
        b.new("Meu") and b.reset_to_builtin("Meu")
    m, ents = dim_entities(2)
    ents[0].dim_style = "TOPO_BR"
    assert b.usage(ents) == {"TOPO_BR": 1, "": 1}
    d = dict((f, (x, y)) for f, x, y in b.diff("PADRAO", "TOPO_BR"))
    assert d["decimal_sep"] == (".", ",") and "name" not in d


def test_merge_modes():
    b = X.StyleBookEx()
    a, _ = X.style_from_dict({"name": "PADRAO", "text_height": 7})
    n, _ = X.style_from_dict({"name": "Novo"})
    assert b.merge([a, n], "skip") == [("PADRAO", "ignorado"), ("Novo", "novo")]
    assert b.get("PADRAO").text_height == 2.5
    a2, _ = X.style_from_dict({"name": "padrao", "text_height": 7})
    assert b.merge([a2], "overwrite") == [("PADRAO", "substituido")] and b.get("PADRAO").text_height == 7.0
    a3, _ = X.style_from_dict({"name": "novo"})
    assert b.merge([a3], "rename") == [("novo_2", "renomeado")] and b.find("novo_2")


@pytest.mark.parametrize("kw,val,exp", [
    (dict(), 1234.5, "1234.50"),
    (dict(decimals=3, suffix=" m"), 12.3456, "12.346 m"),
    (dict(decimal_sep=",", thousands_sep=".", suffix=" m"), 1234567.891, "1.234.567,89 m"),
    (dict(zero_suppress="trailing", decimals=3), 2.5, "2.5"),
    (dict(zero_suppress="trailing", decimals=3), 2.0, "2"),
    (dict(zero_suppress="leading"), 0.5, ".50"),
    (dict(zero_suppress="both", decimals=3), 0.5, ".5"),
    (dict(rounding=0.05, decimals=2), 1.23, "1.25"),
    (dict(rounding=5, decimals=0), 12.0, "10"),
    (dict(unit_scale=1000, decimals=0, suffix=" mm"), 1.2346, "1235 mm"),
    (dict(prefix="~", decimals=1), -3.14, "~-3.1"),
    (dict(decimals=2), -0.001, "0.00"),
    (dict(decimals=0, thousands_sep=" "), 1500000, "1 500 000"),
])
def test_format_number(kw, val, exp):
    b = X.StyleBookEx()
    st = b.new("T", **kw)
    assert b.format_value(val, "T") == exp


def test_format_angle():
    b = X.StyleBookEx()
    st = b.new("A", angle_decimals=2)
    assert b.format_angle(45.5, "A") == "45.50\u00b0"
    b.modify("A", angle_unit="dms", angle_decimals=0)
    assert b.format_angle(30.5083333, "A") == "30\u00b030'30\""
    assert b.format_angle(59.99999, "A") == "60\u00b000'00\""
    b.modify("A", angle_unit="grad", angle_decimals=1, decimal_sep=",")
    assert b.format_angle(90, "A") == "100,0g"


def test_apply_to_entity_sets_style_name_and_uses_formatting():
    b = X.StyleBookEx()
    m, ents = dim_entities(1)
    e = ents[0]
    assert b.apply_to_entity(e, "topo_br") is True
    assert e.dim_style == "TOPO_BR" and e.text == "10,00 m" and e.height == pytest.approx(2.0)
    assert b.apply_to_entity(types.SimpleNamespace(kind="line"), "TOPO_BR") is False


def test_from_book_keeps_styles_and_new_fields():
    from model.dimstyle import StyleBook
    old = StyleBook()
    old.styles["X"] = DimStyle(name="X", font="Tahoma")
    old.current = "X"
    new = X.StyleBookEx.from_book(old)
    assert new.get("X").font == "Tahoma" and new.current == "X" and isinstance(new, X.StyleBookEx)


def test_fields_table_consistent_with_dataclass():
    names = [f[0] for f in X.FIELDS]
    assert len(names) == len(set(names))
    assert set(names) | {"name"} == set(DimStyle.__dataclass_fields__)
    d = DimStyle()
    for f in X.FIELDS:
        assert X.validate_field(f[0], getattr(d, f[0])) == getattr(d, f[0])
