"""Aplica o dxf_hatch3 no main.py.   python aplicar_hatch3.py [--check] [--reverter]
Insere, antes de win.show(), a instalacao do core/dxf_hatch3.py (ultima na cadeia, depois de dxf_hatch e hatch2).
Backup: main.py.bak.hatch3 ; gravacao atomica ; idempotente ; compila o resultado antes de gravar."""
import os
import re
import sys

TAG = "# hatch3"
BLOCK = ("{i}try:  " + TAG + "\n{i}    from core import dxf_hatch3\n{i}    dxf_hatch3.install()\n{i}except Exception as exc:\n"
         "{i}    print(\"VitaCAD HATCH3 indisponivel:\", exc)\n")


def main(argv):
    root = os.getcwd()
    mp = os.path.join(root, "main.py")
    bak = mp + ".bak.hatch3"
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
    if not os.path.isfile(os.path.join(root, "core", "dxf_hatch3.py")):
        print("core/dxf_hatch3.py ausente.")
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
    ind = ms[0].group(1)
    blk = BLOCK.format(i=ind).replace("\n", nl)
    new = text[:ms[0].start()] + blk + text[ms[0].start():]
    try:
        compile(new, "main.py", "exec")
    except SyntaxError as exc:
        print("resultado nao compila (%s). Nada alterado." % exc)
        return 1
    if "--check" in argv:
        print("OK: aplicaria 1 bloco antes de win.show() (indent %d)." % len(ind))
        return 0
    if not os.path.exists(bak):
        with open(bak, "wb") as fh:
            fh.write(raw)
    with open(mp + ".tmp", "wb") as fh:
        fh.write(new.encode("utf-8"))
    os.replace(mp + ".tmp", mp)
    print("aplicado. Reverter: python aplicar_hatch3.py --reverter")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
