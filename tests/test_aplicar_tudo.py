import aplicar_tudo as A

MAIN = "def main():\n    app = 1\n    win = 2\n\n    win.show()\n    return app.exec()\n"
SEL = "class X:\n    def f(self):\n        def mudou(*a, **k):\n            r = antigo(*a, **k) if callable(antigo) else None\n            return r\n"
TEST = ('import pytest\n\ndef test_a():\n    assert 1\n\ndef test_command_manager_names_exist_in_real_source():\n    pytest.importorskip("PySide6")\n'
        '    from core import command_manager as CM\n    for n in ("push_undo", "cancel", "start"):\n        assert hasattr(CM.CommandManager, n), n\n\ndef test_b():\n    assert 2\n')


def mk(tp, main=MAIN, crlf=False):
    (tp / "core").mkdir(exist_ok=True)
    (tp / "tests").mkdir(exist_ok=True)
    (tp / "core" / "command_sync.py").write_text("x=1")
    conv = (lambda s: s.replace("\n", "\r\n")) if crlf else (lambda s: s)
    (tp / "main.py").write_bytes(conv(main).encode())
    (tp / "core" / "selection_tools.py").write_bytes(conv(SEL).encode())
    (tp / "tests" / "test_via_cmd.py").write_bytes(conv(TEST).encode())


def test_apply_check_idempotent_revert(tmp_path, monkeypatch):
    mk(tmp_path)
    monkeypatch.chdir(tmp_path)
    assert A.main(["x", "--check"]) == 0 and (tmp_path / "main.py").read_text() == MAIN
    assert A.main(["x"]) == 0
    assert "command_sync.install(win)" in (tmp_path / "main.py").read_text()
    assert "(a or k)" in (tmp_path / "core" / "selection_tools.py").read_text()
    t = (tmp_path / "tests" / "test_via_cmd.py").read_text()
    compile(t, "t", "exec")
    assert "importorskip" not in t and "def test_a" in t and "def test_b" in t and "pathlib" in t
    snap = {p: (tmp_path / p).read_bytes() for p in ("main.py", "core/selection_tools.py", "tests/test_via_cmd.py")}
    assert A.main(["x"]) == 0 and all((tmp_path / p).read_bytes() == b for p, b in snap.items())
    assert A.main(["x", "--reverter"]) == 0
    assert (tmp_path / "main.py").read_text() == MAIN and (tmp_path / "core" / "selection_tools.py").read_text() == SEL and (tmp_path / "tests" / "test_via_cmd.py").read_text() == TEST


def test_crlf_preserved_and_errors(tmp_path, monkeypatch):
    mk(tmp_path, crlf=True)
    monkeypatch.chdir(tmp_path)
    assert A.main(["x"]) == 0
    for p in ("main.py", "core/selection_tools.py", "tests/test_via_cmd.py"):
        b = (tmp_path / p).read_bytes()
        assert b"\r\n" in b and b"\n" not in b.replace(b"\r\n", b"")
    q = tmp_path / "s"
    q.mkdir()
    (q / "main.py").write_text("print(1)\n")
    (q / "core").mkdir()
    (q / "core" / "command_sync.py").write_text("x=1")
    monkeypatch.chdir(q)
    assert A.main(["x"]) == 1
    r = tmp_path / "v"
    r.mkdir()
    monkeypatch.chdir(r)
    assert A.main(["x"]) == 2
