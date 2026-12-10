import os
import sys
import types

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
from ui import edit2d_menu as EM


def src(rel):
    with open(os.path.join(HERE, rel.replace("/", os.sep)), encoding="utf-8") as fh:
        return fh.read()


def mkwin(sg):
    logs, started = [], []
    win = types.SimpleNamespace(
        cmd_suggest=sg, _edit2d_where=["menu CAD Avancado"],
        cli=types.SimpleNamespace(log=logs.append),
        commands=types.SimpleNamespace(start=started.append))
    return win, logs, started


def test_suggester_catalog_is_a_plain_method():
    s = src("ui/cmd_suggest_ui.py")
    i = s.index("    def catalog(self")
    assert "@property" not in s[max(0, i - 40):i]


def test_diag_reads_catalog_when_it_is_a_method():
    cat = {c: 1 for _l, c, _i in EM.COMMANDS}
    win, _l, _s = mkwin(types.SimpleNamespace(catalog=lambda: cat))
    txt = "\n".join(EM.diag_lines(win))
    assert "8/8 comandos no catalogo" in txt


def test_diag_lists_missing_commands_from_method_catalog():
    win, _l, _s = mkwin(types.SimpleNamespace(catalog=lambda: {"BREAK": 1}))
    txt = "\n".join(EM.diag_lines(win))
    assert "1/8" in txt and "faltam" in txt


def test_diag_still_accepts_a_plain_dict_catalog():
    win, _l, _s = mkwin(types.SimpleNamespace(catalog={"BREAK": 1}))
    assert "1/8" in "\n".join(EM.diag_lines(win))


def test_diag_reports_catalog_error_without_crashing():
    def boom():
        raise RuntimeError("x")
    win, logs, started = mkwin(types.SimpleNamespace(catalog=boom))
    EM._hook_diag(win)
    win.commands.start("EDIT2DDIAG")
    assert any("erro ao ler o catalogo" in ln for ln in logs)
    assert not any("erro, veja o console" in ln for ln in logs)
    win.commands.start("JOIN")
    assert started == ["JOIN"]
