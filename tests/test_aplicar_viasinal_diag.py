import aplicar_viasinal_diag as A

MAIN = "def main():\n    win = 2\n    win.show()\n    return 0\n"


def test_apply_idempotent_revert_crlf_missing(tmp_path, monkeypatch):
    (tmp_path / "core").mkdir()
    (tmp_path / "core" / "via_sinal_diag.py").write_text("x=1")
    p = tmp_path / "main.py"
    p.write_bytes(MAIN.encode())
    monkeypatch.chdir(tmp_path)
    assert A.main(["x", "--check"]) == 0 and p.read_text() == MAIN
    assert A.main(["x"]) == 0
    t = p.read_text()
    assert t.index("via_sinal_diag.install(win)") < t.index("win.show()")
    compile(t, "m", "exec")
    assert A.main(["x"]) == 0 and p.read_text() == t
    assert A.main(["x", "--reverter"]) == 0 and p.read_text() == MAIN
    p.write_bytes(MAIN.replace("\n", "\r\n").encode())
    assert A.main(["x"]) == 0
    b = p.read_bytes()
    assert b"\r\n" in b and b"\n" not in b.replace(b"\r\n", b"")
    (tmp_path / "core" / "via_sinal_diag.py").unlink()
    p.write_bytes(MAIN.encode())
    assert A.main(["x", "--check"]) == 2
