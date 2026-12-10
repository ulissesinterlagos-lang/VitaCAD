import types

import pytest

from core import cmd_suggest as S

BASE = {"L": "LINE", "LINE": "LINE", "PL": "PLINE", "PLINE": "PLINE", "C": "CIRCLE", "CIRCLE": "CIRCLE",
        "REC": "RECTANG", "RECTANG": "RECTANG", "DI": "DIST", "DIST": "DIST", "Z": "ZOOM", "ZOOM": "ZOOM",
        "E": "ERASE", "ERASE": "ERASE", "DEL": "ERASE", "M": "MOVE", "MOVE": "MOVE"}
F3 = {"FASE3": "PANEL", "ESPIRAL": "ESPIRAL", "CLOTHOID": "ESPIRAL", "MOSAICO": "MOSAICO", "TILES": "MOSAICO"}
LISTS = {"LIST", "LI", "LS"}
REG = {"LAYER": ("Camadas", "i"), "LAYOUT": ("Layout", "i"), "LERMEMO": ("Ler memorial", "x"), "PERIMAZ": ("Perimetro por azimute", "y"), "DXF2000": ("DXF R2000", "z")}


@pytest.fixture
def cat():
    return S.build_catalog([("F3_ALIASES", F3), ("LIST_ALIASES", LISTS)], REG, BASE, hidden=("DXF2000",))


def names(rows):
    return [r["name"] for r in rows]


def test_catalog_groups_aliases_and_hides(cat):
    assert cat["LINE"]["aliases"] == {"L"} and cat["ERASE"]["aliases"] == {"E", "DEL"}
    assert cat["ESPIRAL"]["aliases"] == {"CLOTHOID"} and cat["MOSAICO"]["aliases"] == {"TILES"}
    assert "FASE3" in cat and "PANEL" not in cat and "DXF2000" not in cat
    assert "LERMEMO" in cat and cat["LERMEMO"]["desc"] == "Ler memorial"
    assert "L" not in cat and "PL" not in cat
    assert cat["LIST"]["aliases"] == {"LI", "LS"} and "LI" not in cat and "LS" not in cat
    pr = S.build_catalog([("P", {"PRINT", "IMPRIMIR", "PLOTAR"})])
    assert list(pr) == ["PRINT"] and pr["PRINT"]["aliases"] == {"IMPRIMIR", "PLOTAR"}


def test_prefix_filter_examples(cat):
    r = names(S.suggest(cat, "P"))
    assert r[0] == "PLINE" or "PLINE" in r[:3]
    assert all("P" in n or any("P" in a for a in cat[n]["aliases"]) or "p" in S._norm(cat[n]["desc"]) for n in r)
    r = names(S.suggest(cat, "L"))
    assert r[0] == "LINE"                                   # alias exato
    assert "PLINE" in r and "CIRCLE" in r                  # contem L
    assert r.index("PLINE") > r.index("LINE") and r.index("CIRCLE") > r.index("LIST")
    pref = [n for n in r if n.startswith("L")]
    assert r[:len(pref)] == pref                           # prefixo antes de "contem"


def test_exact_alias_and_case(cat):
    assert names(S.suggest(cat, "rec"))[0] == "RECTANG"
    assert names(S.suggest(cat, "li"))[0] == "LIST"
    assert names(S.suggest(cat, "Pl"))[0] == "PLINE"


def test_description_search_accents(cat):
    assert "LINE" in names(S.suggest(cat, "linha"))
    assert "PERIMAZ" in names(S.suggest(cat, "perimetro"))
    assert "CIRCLE" in names(S.suggest(cat, "circ"))


def test_history_boost(cat):
    base = names(S.suggest(cat, "LA"))
    assert base[0] in ("LAYER", "LAYOUT")
    boosted = names(S.suggest(cat, "LA", history=["LAYOUT", "LINE"]))
    assert boosted[0] == "LAYOUT"


@pytest.mark.parametrize("txt", ["", " ", "10,20", "@5<30", "#1,2", "list circle", "1", "-5", "(", "A B", "\u00e7"])
def test_not_applicable(cat, txt):
    assert S.applicable(txt) is None and S.suggest(cat, txt) == []


def test_limit_and_unknown(cat):
    assert len(S.suggest(cat, "E", limit=3)) == 3
    assert S.suggest(cat, "QQQQ") == []


def test_collect_from_modules_filters_namespaces():
    good = types.SimpleNamespace(F3_ALIASES={"A": "B"}, OTHER=1, LIST_ALIASES={"X"})
    bad = types.SimpleNamespace(ALIASES={"EVIL": "EVIL"})
    mods = {"core.fase3_commands": good, "numpy": bad, "ui.list_ui": types.SimpleNamespace(LIST_ALIASES={"LIST"}),
            "cad_viewport": types.SimpleNamespace(), "ui.x": 5}
    tabs = S.collect_from_modules(mods)
    assert sorted(t[0] for t in tabs) == ["core.fase3_commands.F3_ALIASES", "core.fase3_commands.LIST_ALIASES",
                                          "ui.list_ui.LIST_ALIASES"]


def test_invalid_names_ignored():
    c = S.build_catalog([("T", {"ok": "OK", "OKAY": "OKAY", "bad name": "X", "9X": "9X"})], {"cmd": ("x", "y"), "CMD": ("Rotulo", "i")})
    assert "OKAY" in c and "CMD" in c and "9X" not in c and "BAD NAME" not in c


def test_label_format(cat):
    r = S.suggest(cat, "ERASE")[0]
    assert S.label(r).startswith("ERASE  (E, DEL)") and "Apagar" in S.label(r)


def test_core_commands_rank_first(cat):
    assert names(S.suggest(cat, "P"))[0] == "PLINE"
    assert names(S.suggest(cat, "C"))[0] == "CIRCLE"
    assert names(S.suggest(cat, "E"))[0] == "ERASE"
