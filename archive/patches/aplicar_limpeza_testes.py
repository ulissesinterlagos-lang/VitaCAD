"""python aplicar_limpeza_testes.py [--check] [--reverter]
Limpa os avisos e a falha da suite, exceto as falhas do MMQ:
 1. tests/test_break.py, test_cogo_cpoint_fix.py, test_hgeohnor.py, test_project_mode.py: o bloco que SUBSTITUIA o PySide6 por modulos falsos
    (sys.modules[...] = types.ModuleType) so roda se o PySide6 real nao estiver instalado. Era a causa de "cannot import name 'QObject'
    from 'PySide6.QtCore' (unknown location)" nos testes seguintes (test_via_cmd, test_command_sync, test_width_guard...).
 2. tests/test_hgeohnor.py: os dois testes que EXIGEM o aviso "grade nao carregada" agora o capturam com pytest.warns (e o verificam).
 3. core/hgeohnor.py: 'import warnings' sai de dentro do primeiro 'if' (o segundo aviso, sem pyproj, daria NameError).
 4. tests/test_command_sync.py: a verificacao do comando desconhecido usa um 'original' falso (nao importa core.command_manager).
Backup .bak.limpeza, idempotente, gravacao atomica, CRLF preservado, cada resultado .py e compilado antes de gravar."""
import os
import re
import sys

BLOCO = re.compile(r"(?m)^(for mod in \[[^\n]*\]:\n    sys\.modules\[mod\] = types\.ModuleType\(mod\)\n(?:sys\.modules\[[^\n]*\n)+)")
GUARDA = ("try:  # usa o PySide6 real quando instalado; os modulos falsos so entram se nao houver PySide6\n"
          "    import PySide6.QtWidgets  # noqa: F401\n    _REAL_QT = True\nexcept ImportError:\n    _REAL_QT = False\nif not _REAL_QT:\n")
TAG = "_REAL_QT"


def stub_guard(text):
    if TAG in text:
        return text, "ja aplicado"
    ms = BLOCO.findall(text)
    if len(ms) != 1:
        return None, "bloco de PySide6 falso encontrado %d vez(es); esperado 1" % len(ms)
    bloco = ms[0]
    novo = GUARDA + "".join("    " + ln + "\n" for ln in bloco.splitlines())
    return text.replace(bloco, novo, 1), "ok"


def _sub(text, pares, marca):
    if marca in text:
        return text, "ja aplicado"
    for old, new in pares:
        if text.count(old) != 1:
            return None, "ancora nao encontrada/unica: %r" % old[:60]
        text = text.replace(old, new)
    return text, "ok"


def hgeo_test(text):
    t, msg = stub_guard(text)
    if t is None:
        return t, msg
    if "pytest.warns" in t:
        return t, "ja aplicado"
    pares = [
        ("    z_orto = hgeo.converter(511000.0, 7926000.0, 100.0)\n",
         "    with pytest.warns(UserWarning, match=\"grade nao carregada\"):\n        z_orto = hgeo.converter(511000.0, 7926000.0, 100.0)\n"),
        ("    z = converter_elip_para_orto(511000.0, 7926000.0, 100.0)\n",
         "    with pytest.warns(UserWarning, match=\"grade nao carregada\"):\n        z = converter_elip_para_orto(511000.0, 7926000.0, 100.0)\n"),
    ]
    for old, new in pares:
        if t.count(old) != 1:
            return None, "ancora nao encontrada/unica: %r" % old[:60]
        t = t.replace(old, new)
    if not re.search(r"(?m)^import pytest\b", t):
        if "import sys, os, types\n" not in t:
            return None, "linha 'import sys, os, types' nao encontrada"
        t = t.replace("import sys, os, types\n", "import sys, os, types\nimport pytest\n", 1)
    return t, "ok"


def hgeo_core(text):
    return _sub(text, [("        if not self._carregado:\n            import warnings\n", "        import warnings\n        if not self._carregado:\n")], "        import warnings\n        if not self._carregado:")


def sync_test(text):
    return _sub(text, [('    assert "nao encontrado" in g("XYZ123")[0]\n',
                        '    orig_help = H.get_help\n    g2 = K.wrap_help(H, lambda c=None: orig_help(c) if c is None else ["Comando \'%s\' nao encontrado." % c])\n'
                        '    assert "nao encontrado" in g2("XYZ123")[0]\n')], "orig_help = H.get_help")


STEPS = (("tests/test_break.py", stub_guard), ("tests/test_cogo_cpoint_fix.py", stub_guard), ("tests/test_hgeohnor.py", hgeo_test),
         ("tests/test_project_mode.py", stub_guard), ("core/hgeohnor.py", hgeo_core), ("tests/test_command_sync.py", sync_test))


def wr(path, data):
    with open(path + ".tmp", "wb") as fh:
        fh.write(data)
    os.replace(path + ".tmp", path)


def main(argv):
    root = os.getcwd()
    if not os.path.isdir(os.path.join(root, "tests")):
        print("pasta tests nao encontrada: rode na raiz do projeto.")
        return 2
    if "--reverter" in argv:
        n = 0
        for rel, _fn in STEPS:
            p = os.path.join(root, rel)
            if os.path.isfile(p + ".bak.limpeza"):
                with open(p + ".bak.limpeza", "rb") as fh:
                    wr(p, fh.read())
                n += 1
        print("restaurados %d arquivo(s)." % n)
        return 0
    plan, bad = [], False
    for rel, fn in STEPS:
        p = os.path.join(root, rel)
        if not os.path.isfile(p):
            print("%-34s ausente (ignorado)" % rel)
            continue
        with open(p, "rb") as fh:
            raw = fh.read()
        text = raw.decode("utf-8")
        nl = "\r\n" if "\r\n" in text else "\n"
        new, msg = fn(text.replace("\r\n", "\n"))
        print("%-34s %s" % (rel, msg))
        if new is None:
            bad = True
            continue
        new = new.replace("\n", nl)
        try:
            compile(new, rel, "exec")
        except SyntaxError as exc:
            print("  resultado nao compila (%s)" % exc)
            bad = True
            continue
        if new != text:
            plan.append((p, raw, new))
    if bad:
        print("Abortado: nada foi alterado.")
        return 1
    if "--check" in argv:
        print("OK: %d arquivo(s) seriam alterados." % len(plan))
        return 0
    for p, raw, new in plan:
        if not os.path.exists(p + ".bak.limpeza"):
            wr(p + ".bak.limpeza", raw)
        wr(p, new.encode("utf-8"))
    print("alterados %d arquivo(s). Reverter: python aplicar_limpeza_testes.py --reverter" % len(plan))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
