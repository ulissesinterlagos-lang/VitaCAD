import aplicar_viahatch as A

MAIN = "def main():\n    app = 1\n    win = 2\n\n    win.show()\n    return app.exec()\n"


def mk(tp, text=MAIN):
    (tp / "core").mkdir()
    (tp / "core" / "via_hatch_faixas.py").write_text("x=1")
    p = tp / "main.py"
    p.write_bytes(text.encode())
    return p


def test_apply_idempotent_revert(tmp_path, monkeypatch):
    p = mk(tmp_path)
    monkeypatch.chdir(tmp_path)
    assert A.main(["x", "--check"]) == 0 and p.read_text() == MAIN
    assert A.main(["x"]) == 0
    t = p.read_text()
    assert t.index("via_hatch_faixas.install()") < t.index("win.show()")
    compile(t, "m", "exec")
    assert A.main(["x"]) == 0 and p.read_text() == t
    assert A.main(["x", "--reverter"]) == 0 and p.read_text() == MAIN


def test_crlf_and_errors(tmp_path, monkeypatch):
    p = mk(tmp_path, MAIN.replace("\n", "\r\n"))
    monkeypatch.chdir(tmp_path)
    assert A.main(["x"]) == 0
    b = p.read_bytes()
    assert b"\r\n" in b and b"\n" not in b.replace(b"\r\n", b"")
    q = tmp_path / "s"
    q.mkdir()
    (q / "main.py").write_text("print(1)\n")
    (q / "core").mkdir()
    (q / "core" / "via_hatch_faixas.py").write_text("x=1")
    monkeypatch.chdir(q)
    assert A.main(["x"]) == 1
    r = tmp_path / "v"
    r.mkdir()
    monkeypatch.chdir(r)
    assert A.main(["x"]) == 2
