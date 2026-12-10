import os
import sys
import time
ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "dxf_layer_fix2"
NEWFILES = ["tests/test_dxf_layer_fix2.py"]
OBJECTS = ('w.p(0, "SECTION"); w.p(2, "OBJECTS")\n'
           '    w.p(0, "DICTIONARY"); w.p(5, "C"); w.p(330, "0"); w.p(100, "AcDbDictionary"); w.p(281, 1)\n'
           '    w.p(3, "ACAD_GROUP"); w.p(350, "D"); w.p(3, "ACAD_PLOTSTYLENAME"); w.p(350, "E")\n'
           '    w.p(0, "DICTIONARY"); w.p(5, "D"); w.p(102, "{ACAD_REACTORS"); w.p(330, "C"); w.p(102, "}")\n'
           '    w.p(330, "C"); w.p(100, "AcDbDictionary"); w.p(281, 1)\n'
           '    w.p(0, "ACDBDICTIONARYWDFLT"); w.p(5, "E"); w.p(102, "{ACAD_REACTORS"); w.p(330, "C"); w.p(102, "}")\n'
           '    w.p(330, "C"); w.p(100, "AcDbDictionary"); w.p(281, 1); w.p(3, "Normal"); w.p(350, "F")\n'
           '    w.p(100, "AcDbDictionaryWithDefault"); w.p(340, "F")\n'
           '    w.p(0, "ACDBPLACEHOLDER"); w.p(5, "F"); w.p(102, "{ACAD_REACTORS"); w.p(330, "E"); w.p(102, "}"); w.p(330, "E")\n'
           '    w.p(0, "ENDSEC")\n'
           '    w.p(0, "EOF")')
EDITS = [
    ("core/dxf2000.py", "w.p(390, \"F\")", 'w.p(2, n); w.p(70, 0); w.p(62, 7); w.p(6, "CONTINUOUS")',
     'w.p(2, n); w.p(70, 0); w.p(62, 7); w.p(6, "CONTINUOUS"); w.p(390, "F")'),
    ("core/dxf2000.py", "ACDBPLACEHOLDER", 'w.p(0, "EOF")', OBJECTS),
    ("core/dxf_native.py", "w.p(390, \"F\")", 'w.p(100, "AcDbLayerTableRecord"); w.p(2, n); w.p(70, 0)',
     'w.p(100, "AcDbLayerTableRecord"); w.p(2, n); w.p(70, 0); w.p(390, "F")'),
    ("core/dxf_native.py", "ACDBPLACEHOLDER", 'w.p(0, "EOF")', OBJECTS),
]
def prel(rel):
    return os.path.join(ROOT, rel.replace("/", os.sep))
def log(msg):
    print(msg)
    try:
        with open(os.path.join(ROOT, "aplicar_%s.log" % TAG), "a", encoding="utf-8") as fh:
            fh.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")
    except OSError:
        pass
def read(rel):
    p = prel(rel)
    if not os.path.isfile(p):
        return None
    with open(p, "rb") as fh:
        raw = fh.read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    text = raw[3:].decode("utf-8") if bom else raw.decode("utf-8")
    return bom, ("\r\n" if "\r\n" in text else "\n"), text.replace("\r\n", "\n")
def plan():
    for rel in NEWFILES:
        if not os.path.isfile(prel(rel)):
            log("ERRO falta %s (extraia o ZIP na raiz do projeto)." % rel)
            return None, None, True
    texts, status, bad = {}, [], False
    for rel, mark, old, new in EDITS:
        if rel not in texts:
            r = read(rel)
            if r is None:
                log("ERRO nao achei %s (raiz errada?)." % rel)
                return None, None, True
            texts[rel] = r
        bom, eol, work = texts[rel]
        if mark in work:
            status.append("%s: ja aplicado (%s)" % (rel, mark))
            continue
        n = work.count(old)
        if n != 1:
            log("ERRO ancora aparece %d vez(es) em %s (esperava 1): %r" % (n, rel, old[:70]))
            bad = True
            continue
        texts[rel] = (bom, eol, work.replace(old, new))
        status.append("%s: editado (%s)" % (rel, mark))
    for rel, (bom, eol, tx) in texts.items():
        if rel.endswith(".py"):
            try:
                compile(tx, rel, "exec")
            except SyntaxError as exc:
                log("ERRO sintaxe invalida em %s apos edicao: %s" % (rel, exc))
                bad = True
    return texts, status, bad
def encode(bom, eol, tx):
    data = (tx.replace("\n", eol) if eol == "\r\n" else tx).encode("utf-8")
    return (b"\xef\xbb\xbf" + data) if bom else data
def reverter():
    n = 0
    for rel in sorted({e[0] for e in EDITS}):
        b = prel(rel) + ".bak." + TAG
        if os.path.isfile(b):
            with open(b, "rb") as fh:
                data = fh.read()
            with open(prel(rel), "wb") as fh:
                fh.write(data)
            log("restaurado " + rel)
            n += 1
    log("Reversao concluida: %d arquivo(s). Os arquivos novos continuam (inativos sem as edicoes)." % n)
    return 0
def main():
    if "--reverter" in sys.argv:
        return reverter()
    texts, status, bad = plan()
    if bad:
        log("Abortado: nenhuma alteracao foi gravada.")
        return 1
    for s in status:
        log(s)
    changed = {}
    for rel, v in texts.items():
        with open(prel(rel), "rb") as fh:
            if encode(*v) != fh.read():
                changed[rel] = v
    if "--check" in sys.argv:
        log("OK --check: %s" % (", ".join(sorted(changed)) or "nada a alterar"))
        return 0
    done = []
    try:
        for rel, v in changed.items():
            p = prel(rel)
            with open(p, "rb") as fh:
                old = fh.read()
            if not os.path.exists(p + ".bak." + TAG):
                with open(p + ".bak." + TAG, "wb") as fh:
                    fh.write(old)
            tmp = p + ".tmp"
            with open(tmp, "wb") as fh:
                fh.write(encode(*v))
            os.replace(tmp, p)
            done.append((p, old))
            log("gravado " + rel)
    except Exception as exc:
        log("FALHA ao gravar (%s); restaurando arquivos ja alterados..." % exc)
        for p, old in done:
            with open(p, "wb") as fh:
                fh.write(old)
        return 1
    log("Concluido. Rode: python -m pytest tests -q")
    return 0
if __name__ == "__main__":
    sys.exit(main())
