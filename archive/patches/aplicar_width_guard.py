# -*- coding: utf-8 -*-
"""Patch: guarda de largura dos paineis laterais. Na raiz do projeto:
    python aplicar_width_guard.py --check   |   python aplicar_width_guard.py     (edita main.py, backup .bak)"""
import os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(ROOT, "main.py")
EDITS = [('    win.show()\n', '    try:                                    # largura dos paineis laterais (ui/width_guard.py)\n        from ui import width_guard\n        width_guard.install(win)\n    except Exception as exc:                # noqa: BLE001\n        print("VitaCAD: guarda de largura indisponivel:", exc)\n    win.show()\n')]


def main():
    if not os.path.isfile(os.path.join(ROOT, "ui", "width_guard.py")):
        print("ERRO: falta ui/width_guard.py (extraia o ZIP na raiz do projeto)")
        return 1
    if not os.path.isfile(TARGET):
        print("ERRO: nao achei main.py")
        return 1
    t = open(TARGET, encoding="utf-8").read()
    if "width_guard" in t:
        print("main.py ja contem a chamada.")
        return 0
    for old, new in EDITS:
        if t.count(old) != 1:
            print("ERRO: ancora aparece %d vez(es). Edicao manual: antes de 'win.show()' acrescente:\n"
                  "    from ui import width_guard\n    width_guard.install(win)" % t.count(old))
            return 1
        t = t.replace(old, new)
    compile(t, TARGET, "exec")
    if "--check" in sys.argv:
        print("OK (--check): 1 edicao em main.py")
        return 0
    if not os.path.exists(TARGET + ".bak2"):
        open(TARGET + ".bak2", "w", encoding="utf-8").write(open(TARGET, encoding="utf-8").read())
    open(TARGET, "w", encoding="utf-8", newline="\n").write(t)
    print("editado: main.py (backup: main.py.bak2)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
