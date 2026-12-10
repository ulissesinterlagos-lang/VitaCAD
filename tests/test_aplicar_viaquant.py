import aplicar_viaquant as A

MAIN = "def main():\n    app = 1\n    win = 2\n\n    win.show()\n    return app.exec()\n"


def mk(tp, text=MAIN):
    for rel in ("ui/via_quant_ui.py", "model/via_quant.py", "model/orcamento.py"):
        (tp / rel).parent.mkdir(exist_ok=True)
        (tp / rel).write_text("x=1")
    p = tp / "main.py"
    p.write_bytes(text.encode())
    return p


def test_apply_idempotent_revert_crlf_and_errors(tmp_path, monkeypatch):
    p = mk(tmp_path)
    monkeypatch.chdir(tmp_path)
    assert A.main(["x", "--check"]) == 0 and p.read_text() == MAIN
    assert A.main(["x"]) == 0
    t = p.read_text()
    assert t.index("via_quant_ui.install(win)") < t.index("win.show()")
    compile(t, "m", "exec")
    assert A.main(["x"]) == 0 and p.read_text() == t
    assert A.main(["x", "--reverter"]) == 0 and p.read_text() == MAIN
    q = tmp_path / "crlf"
    q.mkdir()
    pc = mk(q, MAIN.replace("\n", "\r\n"))
    monkeypatch.chdir(q)
    assert A.main(["x"]) == 0
    b = pc.read_bytes()
    assert b"\r\n" in b and b"\n" not in b.replace(b"\r\n", b"")
    r = tmp_path / "vazio"
    r.mkdir()
    (r / "main.py").write_text("print(1)\n")
    monkeypatch.chdir(r)
    assert A.main(["x"]) == 2
