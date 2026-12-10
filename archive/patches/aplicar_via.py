import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "via"
NEWFILES = ["model/via_param.py", "core/via_cmd.py", "tests/test_via_param.py", "tests/test_via_cmd.py"]
OLD = "win.show()"
NEW = ("try:\n        from core import via_cmd\n        via_cmd.install(win)\n"
       "    except Exception as exc:\n        print(\"VitaCAD VIA indisponivel:\", exc)\n    win.show()")
MARK = "via_cmd.install(win)"


def p(rel):
    return os.path.join(ROOT, rel.replace("/", os.sep))


def log(msg):
    print(msg)
    try:
        with open(os.path.join(ROOT, "aplicar_%s.log" % TAG), "a", encoding="utf-8") as fh:
            fh.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")
    except OSError:
        pass


def encode(bom, eol, tx):
    data = tx.replace("\n", eol).encode("utf-8") if eol != "\n" else tx.encode("utf-8")
    return b"\xef\xbb\xbf" + data if bom else data


def plan():
    for rel in NEWFILES:
        if not os.path.isfile(p(rel)):
            log("ERRO falta %s - extraia o ZIP na raiz do projeto." % rel)
            return None
    if not os.path.isfile(p("main.py")):
        log("ERRO nao achei main.py - raiz errada?")
        return None
    raw = open(p("main.py"), "rb").read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    tx = (raw[3:] if bom else raw).decode("utf-8")
    eol = "\r\n" if "\r\n" in tx else "\n"
    tx = tx.replace("\r\n", "\n")
    if MARK in tx:
        return bom, eol, tx, "ja aplicado"
    n = tx.count(OLD)
    if n != 1:
        log("ERRO ancora %r aparece %d vezes em main.py (esperava 1)" % (OLD, n))
        return None
    new = tx.replace(OLD, NEW)
    try:
        compile(new, "main.py", "exec")
    except SyntaxError as exc:
        log("ERRO sintaxe invalida em main.py apos edicao: %s" % exc)
        return None
    return bom, eol, new, "editado"


def reverter():
    b = p("main.py") + ".bak." + TAG
    if os.path.isfile(b):
        with open(b, "rb") as fh:
            data = fh.read()
        with open(p("main.py"), "wb") as fh:
            fh.write(data)
        log("restaurado main.py")
    log("Reversao concluida. Os arquivos novos continuam inativos sem a edicao do main.py.")
    return 0


def main():
    if "--reverter" in sys.argv:
        return reverter()
    r = plan()
    if r is None:
        log("Abortado: nenhuma alteracao foi gravada.")
        return 1
    bom, eol, tx, status = r
    log("main.py: " + status)
    if "--check" in sys.argv:
        log("OK --check")
        return 0
    if status == "ja aplicado":
        return 0
    b = p("main.py") + ".bak." + TAG
    old = open(p("main.py"), "rb").read()
    try:
        if not os.path.exists(b):
            with open(b, "wb") as fh:
                fh.write(old)
        tmp = p("main.py") + ".tmp"
        with open(tmp, "wb") as fh:
            fh.write(encode(bom, eol, tx))
        os.replace(tmp, p("main.py"))
        log("gravado main.py")
    except Exception as exc:
        log("FALHA ao gravar (%s); restaurando..." % exc)
        with open(p("main.py"), "wb") as fh:
            fh.write(old)
        return 1
    log("Concluido. Rode: python -m pytest tests -q   e depois no VitaCAD: VIA")
    return 0


if __name__ == "__main__":
    sys.exit(main())
