"""python aplicar_selecao.py [--check] [--reverter] -- instala core/selection_tools.py no main.py (antes de win.show()), depois dos outros comandos.
Backup .bak.selecao, idempotente, gravacao atomica."""
import os
import re
import sys

TAG = "# selecao"
BLOCK = ("{i}try:  " + TAG + "\n{i}    from core import selection_tools\n{i}    selection_tools.install(win)\n{i}except Exception as exc:\n"
         "{i}    print(\"VitaCAD selecao/DRAWORDER/filtro indisponivel:\", exc)\n")


def main(argv):
    mp = os.path.join(os.getcwd(), "main.py")
    bak = mp + ".bak.selecao"
    if not os.path.isfile(mp):
        print("main.py nao encontrado: rode na raiz do projeto.")
        return 2
    if "--reverter" in argv:
        if not os.path.isfile(bak):
            print("sem backup para reverter.")
            return 1
        with open(bak, "rb") as fh:
            data = fh.read()
        with open(mp + ".tmp", "wb") as fh:
            fh.write(data)
        os.replace(mp + ".tmp", mp)
        print("main.py restaurado.")
        return 0
    if not os.path.isfile(os.path.join(os.getcwd(), "core", "selection_tools.py")):
        print("core/selection_tools.py ausente.")
        return 2
    with open(mp, "rb") as fh:
        raw = fh.read()
    text = raw.decode("utf-8")
    if TAG in text:
        print("ja aplicado (nada a fazer).")
        return 0
    nl = "\r\n" if "\r\n" in text else "\n"
    ms = list(re.finditer(r"^([ \t]*)win\.show\(\)[ \t]*\r?$", text, re.M))
    if len(ms) != 1:
        print("ancora win.show() encontrada %d vez(es); esperado 1. Nada alterado." % len(ms))
        return 1
    blk = BLOCK.format(i=ms[0].group(1)).replace("\n", nl)
    new = text[:ms[0].start()] + blk + text[ms[0].start():]
    try:
        compile(new, "main.py", "exec")
    except SyntaxError as exc:
        print("resultado nao compila (%s). Nada alterado." % exc)
        return 1
    if "--check" in argv:
        print("OK: aplicaria 1 bloco antes de win.show().")
        return 0
    if not os.path.exists(bak):
        with open(bak, "wb") as fh:
            fh.write(raw)
    with open(mp + ".tmp", "wb") as fh:
        fh.write(new.encode("utf-8"))
    os.replace(mp + ".tmp", mp)
    print("aplicado. Reverter: python aplicar_selecao.py --reverter")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
