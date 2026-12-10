import re

import aplicar_limpeza_testes as A

BLOCO_TESTE = ("import sys, os, types\nclass _Qt: pass\n"
               "for mod in ['PySide6', 'PySide6.QtCore']:\n    sys.modules[mod] = types.ModuleType(mod)\n"
               "sys.modules['PySide6.QtCore'].Qt = _Qt\nvalor = 1\n")


def test_guard_wraps_block_once_keeps_rest_and_is_idempotent():
    novo, msg = A.stub_guard(BLOCO_TESTE)
    assert msg == "ok" and "if not _REAL_QT:\n    for mod in" in novo and "    sys.modules['PySide6.QtCore'].Qt = _Qt\n" in novo and novo.endswith("valor = 1\n")
    compile(novo, "t", "exec")
    again, msg2 = A.stub_guard(novo)
    assert msg2 == "ja aplicado" and again == novo
    assert A.stub_guard("x = 1\n")[0] is None


def test_hgeo_edits_and_pytest_import():
    base = ("import sys, os, types\n" + BLOCO_TESTE.split("\n", 1)[1] +
            "def test_a():\n    hgeo = 1\n    z_orto = hgeo.converter(511000.0, 7926000.0, 100.0)\n    assert z_orto\n"
            "def test_b():\n    z = converter_elip_para_orto(511000.0, 7926000.0, 100.0)\n    assert z\n")
    novo, msg = A.hgeo_test(base)
    assert msg == "ok" and novo.count("pytest.warns(UserWarning") == 2 and "import pytest\n" in novo
    compile(novo, "t", "exec")
    assert A.hgeo_test(novo)[1] == "ja aplicado"


def test_core_and_sync_edits():
    core = "    def converter(self):\n        if not self._carregado:\n            import warnings\n            warnings.warn('x')\n"
    n, m = A.hgeo_core(core)
    assert m == "ok" and n.index("import warnings") < n.index("if not self._carregado") and A.hgeo_core(n)[1] == "ja aplicado"
    s = '    assert "nao encontrado" in g("XYZ123")[0]\n'
    n2, m2 = A.sync_test(s)
    assert m2 == "ok" and "g2(" in n2 and A.sync_test(n2)[1] == "ja aplicado"


def test_main_check_apply_revert_and_crlf(tmp_path, monkeypatch):
    (tmp_path / "tests").mkdir()
    (tmp_path / "core").mkdir()
    f = tmp_path / "tests" / "test_break.py"
    f.write_bytes(BLOCO_TESTE.replace("\n", "\r\n").encode())
    monkeypatch.chdir(tmp_path)
    assert A.main(["x", "--check"]) == 0 and "_REAL_QT" not in f.read_text()
    assert A.main(["x"]) == 0
    b = f.read_bytes()
    assert b"_REAL_QT" in b and b"\r\n" in b and b"\n" not in b.replace(b"\r\n", b"")
    assert A.main(["x", "--reverter"]) == 0 and "_REAL_QT" not in f.read_text()
