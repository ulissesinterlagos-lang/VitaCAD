import pathlib
import re

TESTS = pathlib.Path(__file__).resolve().parent
PADRAO = re.compile(r"^(sys\.modules\[.*PySide6.*\]\s*=|for mod in \[.*PySide6)", re.M)


def test_no_test_file_replaces_pyside6_unconditionally():
    """Um sys.modules['PySide6...'] = ModuleType(...) no nivel do modulo contamina todos os testes seguintes
    ("cannot import name 'QObject' from 'PySide6.QtCore' (unknown location)"). Dentro de 'if not _REAL_QT:' (indentado) e aceitavel."""
    ruins = []
    for p in sorted(TESTS.glob("test_*.py")):
        if p.name == pathlib.Path(__file__).name:
            continue
        txt = p.read_text(encoding="utf-8", errors="replace")
        for m in PADRAO.finditer(txt):
            ruins.append("%s: %s" % (p.name, m.group(0)[:60]))
    assert not ruins, ruins
