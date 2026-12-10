# -*- coding: utf-8 -*-
"""Patch: filtro de avisos inofensivos do Qt. Na raiz do projeto:
    python aplicar_qt_msgs.py --check   |   python aplicar_qt_msgs.py     (edita main.py, backup .bak3)"""
import os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(ROOT, "main.py")
EDITS = [('    app = QApplication(sys.argv)\n', '    try:                                    # silencia avisos inofensivos do Qt (ui/qt_messages.py)\n        from ui import qt_messages\n        qt_messages.install()\n    except Exception as exc:                # noqa: BLE001\n        print("VitaCAD: filtro de mensagens indisponivel:", exc)\n    app = QApplication(sys.argv)\n')]


def main():
    if not os.path.isfile(os.path.join(ROOT, "ui", "qt_messages.py")):
        print("ERRO: falta ui/qt_messages.py (extraia o ZIP na raiz do projeto)")
        return 1
    t = open(TARGET, encoding="utf-8").read()
    if "qt_messages" in t:
        print("main.py ja contem a chamada.")
        return 0
    for old, new in EDITS:
        if t.count(old) != 1:
            print("ERRO: ancora aparece %d vez(es). Edicao manual: antes de 'app = QApplication(sys.argv)' acrescente:\n"
                  "    from ui import qt_messages\n    qt_messages.install()" % t.count(old))
            return 1
        t = t.replace(old, new)
    compile(t, TARGET, "exec")
    if "--check" in sys.argv:
        print("OK (--check): 1 edicao em main.py")
        return 0
    if not os.path.exists(TARGET + ".bak3"):
        open(TARGET + ".bak3", "w", encoding="utf-8").write(open(TARGET, encoding="utf-8").read())
    open(TARGET, "w", encoding="utf-8", newline="\n").write(t)
    print("editado: main.py (backup: main.py.bak3)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
