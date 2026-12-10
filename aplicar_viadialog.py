"""python aplicar_viadialog.py [--check] [--reverter] -- instala ui/via_dialog.py no main.py (antes de win.show(), depois do command_sync).
Backup .bak.viadialog, idempotente, gravacao atomica, CRLF preservado."""
import os
import re
import sys

TAG = "# viadialog"
BLOCK = ("{i}try:  " + TAG + "\n{i}    from ui import via_dialog\n{i}    via_dialog.install(win)\n{i}except Exception as exc:\n"
         "{i}    print(\"VitaCAD janela de vias indisponivel:\", exc)\n")


def wr(path, data):
    with open(path + ".tmp", "wb") as fh:
        fh.write(data)
    os.replace(path + ".tmp", path)


def main(argv):
    mp = os.path.join(os.getcwd(), "main.py")
    bak = mp + ".bak.viadialog"
    if not os.path.isfile(mp):
        print("main.py nao encontrado: rode na raiz do projeto.")
        return 2
    if "--reverter" in argv:
        if not os.path.isfile(bak):
            print("sem backup para reverter.")
            return 1
        with open(bak, "rb") as fh:
            wr(mp, fh.read())
        print("main.py restaurado.")
        return 0
    if not os.path.isfile(os.path.join(os.getcwd(), "ui", "via_dialog.py")):
        print("ui/via_dialog.py ausente.")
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
    new = text[:ms[0].start()] + BLOCK.format(i=ms[0].group(1)).replace("\n", nl) + text[ms[0].start():]
    try:
        compile(new, "main.py", "exec")
    except SyntaxError as exc:
        print("resultado nao compila (%s). Nada alterado." % exc)
        return 1
    if "--check" in argv:
        print("OK: aplicaria 1 bloco antes de win.show().")
        return 0
    if not os.path.exists(bak):
        wr(bak, raw)
    wr(mp, new.encode("utf-8"))
    print("aplicado. Reverter: python aplicar_viadialog.py --reverter")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
