import ast
import pathlib
import re

from ui import ui_groups as G

UI = pathlib.Path(__file__).resolve().parent.parent / "ui"
FILES = {"main_window_topo.py": "TOPO_TOOLS", "main_window_legal.py": "LEGAL_TOOLS",
         "main_window_topo2.py": "T2_TOOLS", "main_window_dim2.py": "D2_TOOLS",
         "main_window_fase3.py": "F3_TOOLS", "main_window_fase4.py": "F4_TOOLS"}


def registry():
    reg = {}
    for fn, var in FILES.items():
        tree = ast.parse((UI / fn).read_text(encoding="utf-8"))
        for node in tree.body:
            if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == var:
                for e in node.value.elts:
                    label, ic, cmd = (x.value for x in e.elts)
                    reg[cmd] = (label, ic)
    return reg


def test_registry_is_complete():
    assert len(registry()) == 77


def test_every_command_is_listed_exactly_once_or_superseded():
    reg = registry()
    assigned = G.assigned_commands()
    assert len(assigned) == len(set(assigned)), "comando repetido em dois grupos"
    assert not (set(reg) - set(assigned) - set(G.SUPERSEDED))
    assert not (set(assigned) - set(reg))


def test_layout_has_no_duplicates_and_hides_superseded():
    lay = G.build_layout(registry())
    seen = []
    for g in lay:
        for _t, items in g["sections"]:
            seen += [c for c, _l, _i in items]
    assert len(seen) == len(set(seen)) == 76
    assert "DXF2000" not in seen and "DXFNATIVE" in seen
    assert [g["key"] for g in lay] == ["topo", "legal", "cad"]


def test_unassigned_goes_to_outros():
    reg = registry()
    reg["NOVO"] = ("Novo", "line")
    lay = G.build_layout(reg)
    assert lay[0]["sections"][-1][0] == "Outros"
    assert lay[0]["sections"][-1][1][0][0] == "NOVO"


def test_old_menu_and_toolbar_names_match_patch_sources():
    titles, bars = set(), set()
    for fn in FILES:
        t = (UI / fn).read_text(encoding="utf-8")
        titles |= {m.replace("&", "") for m in re.findall(r'addMenu\("([^"]+)"\)', t)}
        bars |= set(re.findall(r'QToolBar\("([^"]+)"', t))
    assert titles == G.OLD_MENUS, titles
    assert bars == G.OLD_TOOLBARS, bars


def test_calculator_key_tables_are_consistent():
    tree = ast.parse((UI / "calculator.py").read_text(encoding="utf-8"))
    ids, fns, special = [], set(), {"shift", "alpha", "left", "right", "mode", "hyp"}
    act = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "ROWS":
            for row in node.value.elts:
                for k in row.elts:
                    ids.append(k.elts[0].value)
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "ACT":
            for k, v in zip(node.value.keys, node.value.values):
                act[k.value] = v
    assert len(ids) == len(set(ids)) == 45
    for kid in ids:
        assert kid.isdigit() or kid in special or kid in act, kid
    for v in act.values():
        for item in v.elts:
            if isinstance(item, ast.Tuple):
                fns.add(item.elts[1].value)
    methods = {n.name for c in tree.body if isinstance(c, ast.ClassDef) for n in c.body
               if isinstance(n, ast.FunctionDef)}
    for f in fns:
        assert "_fn_" + f in methods, f
