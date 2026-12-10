import os

import aplicar_hatch3 as A

MAIN = "import sys\n\ndef main():\n    app = 1\n    win = 2\n    try:\n        pass\n    except Exception as exc:\n        print(exc)\n\n    win.show()\n    return app.exec()\n"


def mk(tmp_path, text=MAIN, newline=None):
    (tmp_path / "core").mkdir()
    (tmp_path / "core" / "dxf_hatch3.py").write_text("x=1")
    p = tmp_path / "main.py"
    p.write_bytes(text.encode())
    return p


def test_apply_idempotent_revert(tmp_path, monkeypatch):
    p = mk(tmp_path)
    monkeypatch.chdir(tmp_path)
    assert A.main(["x", "--check"]) == 0 and p.read_text() == MAIN
    assert A.main(["x"]) == 0
    t = p.read_text()
    assert t.index("dxf_hatch3.install()") < t.index("win.show()") and "# hatch3" in t
    compile(t, "m", "exec")
    assert A.main(["x"]) == 0 and p.read_text() == t
    assert A.main(["x", "--reverter"]) == 0 and p.read_text() == MAIN


def test_crlf_and_anchor_errors(tmp_path, monkeypatch):
    crlf = MAIN.replace("\n", "\r\n")
    p = mk(tmp_path, crlf)
    monkeypatch.chdir(tmp_path)
    assert A.main(["x"]) == 0
    b = p.read_bytes()
    assert b"\r\n" in b and b"\n" not in b.replace(b"\r\n", b"")
    q = tmp_path / "sub"
    q.mkdir()
    (q / "main.py").write_text("print(1)\n")
    (q / "core").mkdir()
    (q / "core" / "dxf_hatch3.py").write_text("x=1")
    monkeypatch.chdir(q)
    assert A.main(["x"]) == 1
    r = tmp_path / "vazio"
    r.mkdir()
    monkeypatch.chdir(r)
    assert A.main(["x"]) == 2
