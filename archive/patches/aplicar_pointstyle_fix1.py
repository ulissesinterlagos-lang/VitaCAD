#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Correcao do Point Style e da D2: o painel Propriedades era procurado com um nome que nao existe
(propsboard.find_panel); o nome real e win._vc_props_panel / propsboard._find_panel. Edita so ui/cogo_table_ui.py.
Antes: extraia o ZIP na raiz do projeto (sobrescreve core/point_style.py, ui/point_style_ui.py e tests/test_point_style.py).
Uso: python aplicar_pointstyle_fix1.py --check | (sem argumento aplica) | --reverter
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "pointstyle_fix1"
NEWFILES = ["core/point_style.py", "ui/point_style_ui.py", "tests/test_point_style.py"]
EDITS = [
    ("ui/cogo_table_ui.py", "_vc_props_panel", "panel = propsboard.find_panel(win)",
     'panel = getattr(win, "_vc_props_panel", None) or propsboard._find_panel(win)'),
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
            log("ERRO ancora aparece %d vez(es) em %s (esperava 1): %r%s" % (
                n, rel, old[:70], "  -> aplique antes a D2 do CogoPoints" if rel == "main.py" else ""))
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
