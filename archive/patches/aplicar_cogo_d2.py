#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Aplica a D2 do CogoPoints: tabela de pontos editavel, grupos, comandos CPOINT/CPEDIT/CPLIST/CPGROUP/CPCONV/CPTABLE,
conversao de pontos antigos (cruz+texto) e edicao no quadro de Propriedades.
Requer os blocos 1 e 2 aplicados (usa a ancora do AREA/FILLET em main.py).
Uso (na raiz do projeto, onde esta main.py):
    python aplicar_cogo_d2.py --check
    python aplicar_cogo_d2.py
    python aplicar_cogo_d2.py --reverter     # restaura .bak.cogo_d2 (arquivos novos ficam inativos)
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "cogo_d2"
NEWFILES = ["core/cogo_table.py", "core/cogo_cmd.py", "ui/cogo_table_ui.py", "tests/test_cogo_d2.py"]
CAT = ('    "QSAVE": "Salvar no arquivo atual (Ctrl+S)",\n'
       '    "CPOINT": "CogoPoints: criar pontos (clique ou x,y,z)",\n'
       '    "CPEDIT": "CogoPoints: editar ponto (nome, cota, cod, desc, grupos)",\n'
       '    "CPLIST": "CogoPoints: listar, filtrar e exportar CSV",\n'
       '    "CPGROUP": "CogoPoints: grupos de pontos",\n'
       '    "CPCONV": "CogoPoints: converter pontos antigos (cruz+texto)",\n'
       '    "CPTABLE": "CogoPoints: tabela de pontos editavel",')
EDITS = [
    ("core/cmd_catalog_extra.py", '"CPGROUP"', '    "QSAVE": "Salvar no arquivo atual (Ctrl+S)",', CAT),
    ("main.py", "cogo_cmd.install(win)", 'print("VitaCAD: AREA/FILLET indisponivel:", exc)',
     'print("VitaCAD: AREA/FILLET indisponivel:", exc)\n'
     "    try:\n"
     "        from core import cogo_cmd\n"
     "        cogo_cmd.install(win)\n"
     "        from ui import cogo_table_ui\n"
     "        cogo_table_ui.install(win)\n"
     "    except Exception as exc:\n"
     '        print("VitaCAD: CogoPoints D2 indisponivel:", exc)'),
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
                n, rel, old[:70], "  -> aplique antes os blocos 1 e 2 (aplicar_bloco1.py, aplicar_bloco2.py)" if rel == "main.py" else ""))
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
