import ast
import os

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def src(rel):
    with open(os.path.join(HERE, rel), encoding="utf-8") as fh:
        return fh.read()


def node_of(rel, name):
    for n in ast.parse(src(rel)).body:
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in n.targets):
            return n.value
    raise AssertionError("%s sem %s" % (rel, name))


def dict_of(rel, name):
    node = node_of(rel, name)
    assert isinstance(node, ast.Dict)
    return [k.value for k in node.keys], ast.literal_eval(node)


NEW = {
    ("core/topo2_commands.py", "T2_ALIASES"): {"S": "STRETCH", "F": "FILLET", "ML": "MLINE"},
    ("core/commands_ext.py", "EXT_ALIASES"): {"B": "BLOCK"},
    ("core/survey_commands.py", "TOPO_ALIASES"): {"AA": "AREACALC"},
    ("core/fase4_commands.py", "F4_ALIASES"): {"MT": "TEXT", "DT": "TEXT", "PC": "CLOUD", "LO": "LAYOUT"},
}
TABLES = [("core/command_manager.py", "ALIASES"), ("core/commands_ext.py", "EXT_ALIASES"), ("core/fase3_commands.py", "F3_ALIASES"),
          ("core/fase4_commands.py", "F4_ALIASES"), ("core/survey_commands.py", "TOPO_ALIASES"), ("core/topo2_commands.py", "T2_ALIASES"),
          ("core/dimensor2_commands.py", "D2_ALIASES"), ("core/legal_commands.py", "LEGAL_ALIASES")]


@pytest.mark.parametrize("key,expected", list(NEW.items()))
def test_new_aliases_point_to_the_autocad_commands(key, expected):
    _keys, d = dict_of(*key)
    for a, c in expected.items():
        assert d[a] == c, (key, a)


def test_old_st_and_fi_removed_and_other_topo2_aliases_kept():
    _keys, d = dict_of("core/topo2_commands.py", "T2_ALIASES")
    assert "ST" not in d and "FI" not in d
    for a, c in {"STRETCH": "STRETCH", "ESTICAR": "STRETCH", "FILLET": "FILLET", "CONCORD": "FILLET", "SC": "SCALE", "MA": "MATCHPROP", "AL": "ALIGN",
                 "MLINE": "MLINE", "MULTILINE": "MLINE"}.items():
        assert d[a] == c, a


def test_alias_dicts_have_no_duplicate_keys():
    for rel, name in TABLES:
        if os.path.isfile(os.path.join(HERE, rel)):
            keys, _ = dict_of(rel, name)
            assert not {k for k in keys if keys.count(k) > 1}, (rel, name)


def test_each_new_alias_lives_in_exactly_one_command_table():
    for a in sorted({a for v in NEW.values() for a in v}):
        found = []
        for rel, name in TABLES:
            if os.path.isfile(os.path.join(HERE, rel)) and a in dict_of(rel, name)[0]:
                found.append(rel)
        assert len(found) == 1, (a, found)


def test_set_based_aliases_osnap_paper_space_dimstyle_appload():
    assert {"OS", "OSNAP"} <= ast.literal_eval(node_of("ui/osnap_ui.py", "ALIASES"))
    assert {"PS", "PSPACE"} <= ast.literal_eval(node_of("ui/paper_space.py", "PS_ALIASES"))
    assert {"MS", "MSPACE"} <= ast.literal_eval(node_of("ui/paper_space.py", "MS_ALIASES"))
    assert {"D", "DIMSTYLE", "DDIM"} <= ast.literal_eval(node_of("ui/dimstyle_ui.py", "OPEN_NAMES"))
    assert 'up in ("APPLOAD", "AP")' in src("core/ext_commands.py")
    assert '"APPLOAD", "AP",' in src("ui/main_window_ext.py")


def test_save_aliases_untouched():
    _k, d = dict_of("core/command_manager.py", "ALIASES")
    assert d["SAVE"] == "DXFOUT" and d["SAVEAS"] == "DXFOUT" and d["DXFOUT"] == "DXFOUT"
    # QSAVE agora registrado como alias (decisao do usuario)
    assert d.get("QSAVE") == "QSAVE"


def test_suggest_ui_passes_extra_catalog_and_main_installs_qsave_before_show():
    s = src("ui/cmd_suggest_ui.py")
    assert "cmd_catalog_extra" in s and "extra=extra" in s
    m = src("main.py")
    assert "qsave.install(win)" in m and m.index("qsave.install(win)") < m.index("win.show()")


def test_extra_catalog_names_are_valid_and_searchable():
    S = pytest.importorskip("core.cmd_suggest")
    E = pytest.importorskip("core.cmd_catalog_extra")
    assert all(S.NAME_RE.match(k) for k in E.EXTRA_COMMANDS)
    cat = S.build_catalog([], {}, {}, extra=E.EXTRA_COMMANDS)
    for k in ("COGO", "COGOSTYLE", "RTK", "UID", "APPLOAD", "QSAVE"):
        assert k in cat and cat[k]["desc"]
    names = [r["name"] for r in S.suggest(cat, "cogo")]
    assert names[0] == "COGO" and "COGOSTYLE" in names
    assert S.suggest(cat, "rtk")[0]["name"] == "RTK" and "PPK" in cat["RTK"]["desc"]
