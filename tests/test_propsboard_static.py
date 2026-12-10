import ast
import builtins
import os

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ui", "propsboard.py")


def _tree():
    with open(SRC, encoding="utf-8") as fh:
        return ast.parse(fh.read())


def test_module_compiles_and_has_entry_points():
    names = {n.name for n in _tree().body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    assert {"Board", "install", "refresh", "_fix_labels", "_command_lines", "_signature", "_find_panel"} <= names


def test_no_undefined_names():
    tree = _tree()
    defined = set(dir(builtins))
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            defined.add(n.name)
            if isinstance(n, ast.FunctionDef):
                a = n.args
                defined.update(x.arg for x in a.args + a.kwonlyargs + a.posonlyargs)
                defined.update(x.arg for x in (a.vararg, a.kwarg) if x)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            defined.update((x.asname or x.name).split(".")[0] for x in n.names)
        elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
            defined.add(n.id)
        elif isinstance(n, ast.ExceptHandler) and n.name:
            defined.add(n.name)
        elif isinstance(n, ast.Lambda):
            defined.update(x.arg for x in n.args.args)
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    assert not (used - defined), used - defined


def test_install_does_not_depend_on_one_attribute_name():
    src = open(SRC, encoding="utf-8").read()
    assert '"props_panel"' in src and '"propspanel"' in src and "PropertiesPanel" in src and "_vc_props_panel" in src
    assert "nao encontrado" in src and "falha ao instalar" in src
