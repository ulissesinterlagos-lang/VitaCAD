# -*- coding: utf-8 -*-
"""VitaCAD - patch da exibicao adaptativa. Na raiz do projeto:
    python aplicar_exibicao.py --check
    python aplicar_exibicao.py          (edita main.py; cria main.py.bak)
Arquivos novos (no ZIP): core/display_ops.py, ui/display_settings.py, tests/test_display.py"""
import os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(ROOT, "main.py")
NEW_FILES = ["core/display_ops.py", "ui/display_settings.py"]
EDITS = [('    win = VitaCADMainWindow()\n    win.show()\n', '    win = VitaCADMainWindow()\n    try:                                    # exibicao adaptativa por monitor (ui/display_settings.py)\n        from ui import display_settings\n        display_settings.install(win, app)\n    except Exception as exc:                # noqa: BLE001\n        print("VitaCAD: exibicao adaptativa indisponivel:", exc)\n    win.show()\n')]


def main():
    check = "--check" in sys.argv
    for rel in NEW_FILES:
        if not os.path.isfile(os.path.join(ROOT, rel.replace("/", os.sep))):
            print("ERRO: falta", rel, "(extraia o ZIP na raiz do projeto)")
            return 1
    if not os.path.isfile(TARGET):
        print("ERRO: nao achei", TARGET)
        return 1
    t = open(TARGET, encoding="utf-8").read()
    if "display_settings" in t:
        print("main.py ja contem a chamada (nada a fazer).")
        return 0
    for i, (old, new) in enumerate(EDITS, 1):
        if t.count(old) != 1:
            print("ERRO: ancora %d aparece %d vez(es). Edicao manual: depois de 'win = VitaCADMainWindow()' e "
                  "antes de 'win.show()' acrescente:\n    from ui import display_settings\n"
                  "    display_settings.install(win, app)" % (i, t.count(old)))
            return 1
        t = t.replace(old, new)
    compile(t, TARGET, "exec")
    if check:
        print("OK (--check): 1 edicao em main.py")
        return 0
    if not os.path.exists(TARGET + ".bak"):
        open(TARGET + ".bak", "w", encoding="utf-8").write(open(TARGET, encoding="utf-8").read())
    open(TARGET, "w", encoding="utf-8", newline="\n").write(t)
    print("editado: main.py (backup: main.py.bak)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
