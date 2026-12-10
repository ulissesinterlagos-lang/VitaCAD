#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Aplica o BLOCO 1 do VitaCAD: alias do AutoCAD, remocao de ST/FI, Ctrl+S/QSAVE e catalogo de comandos.
Uso (na raiz do projeto, onde esta main.py):
    python aplicar_bloco1.py --check       # simula, nao grava
    python aplicar_bloco1.py               # aplica (backup .bak.bloco1 de cada arquivo editado)
    python aplicar_bloco1.py --reverter    # restaura os backups (os arquivos novos nao sao removidos)
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "bloco1"
NEWFILES = ["core/qsave_ops.py", "ui/qsave.py", "core/cmd_catalog_extra.py", "tests/test_bloco1_alias.py", "tests/test_qsave.py"]

# (arquivo, marca de "ja aplicado", trecho antigo (deve aparecer 1 vez), trecho novo)
EDITS = [
    ("core/topo2_commands.py", '"F": "FILLET"', '"FI": "FILLET", ', '"F": "FILLET", '),
    ("core/topo2_commands.py", '"S": "STRETCH"', '"ST": "STRETCH", ', '"S": "STRETCH", '),
    ("core/topo2_commands.py", '"ML": "MLINE"', '"MLINE": "MLINE", "MULTILINE": "MLINE", ', '"MLINE": "MLINE", "ML": "MLINE", "MULTILINE": "MLINE", '),
    ("core/commands_ext.py", '"B": "BLOCK"', '"BLOCK": "BLOCK", "-BLOCK": "BLOCK",', '"B": "BLOCK", "BLOCK": "BLOCK", "-BLOCK": "BLOCK",'),
    ("core/survey_commands.py", '"AA": "AREACALC"', '"AREA": "AREACALC", ', '"AA": "AREACALC", "AREA": "AREACALC", '),
    ("core/fase4_commands.py", '"MT": "TEXT"', '"MTEXT": "TEXT", "T": "TEXT", ', '"MTEXT": "TEXT", "MT": "TEXT", "DT": "TEXT", "T": "TEXT", '),
    ("core/fase4_commands.py", '"PC": "CLOUD"', '"POINTCLOUD": "CLOUD", ', '"POINTCLOUD": "CLOUD", "PC": "CLOUD", '),
    ("core/fase4_commands.py", '"LO": "LAYOUT"', '"LAYOUT": "LAYOUT", "PLOT": "LAYOUT", ', '"LAYOUT": "LAYOUT", "LO": "LAYOUT", "PLOT": "LAYOUT", '),
    ("ui/osnap_ui.py", '{"OSNAP", "OS"}', 'ALIASES = {"OSNAP"}', 'ALIASES = {"OSNAP", "OS"}'),
    ("ui/paper_space.py", '{"PSPACE", "PS",', 'PS_ALIASES = {"PSPACE", "PAPER", "PAPERSPACE", "LAYOUTS"}',
     'PS_ALIASES = {"PSPACE", "PS", "PAPER", "PAPERSPACE", "LAYOUTS"}'),
    ("ui/paper_space.py", '{"MSPACE", "MS",', 'MS_ALIASES = {"MSPACE", "MODELO", "MODEL"}', 'MS_ALIASES = {"MSPACE", "MS", "MODELO", "MODEL"}'),
    ("ui/dimstyle_ui.py", '"DDIM", "D"}', 'OPEN_NAMES = {"DIMSTYLE", "ESTILOCOTA", "DDIM"}', 'OPEN_NAMES = {"DIMSTYLE", "ESTILOCOTA", "DDIM", "D"}'),
    ("core/ext_commands.py", '("APPLOAD", "AP")', 'if up == "APPLOAD":', 'if up in ("APPLOAD", "AP"):'),
    ("ui/main_window_ext.py", '"APPLOAD", "AP",', '"CAL", "APPLOAD", ', '"CAL", "APPLOAD", "AP", '),
    ("ui/cmd_suggest_ui.py", "cmd_catalog_extra", "self._catalog = S.build_catalog(tables, reg, BASE, hidden=hidden)",
     "extra = {}\n"
     "                try:\n"
     "                    from core.cmd_catalog_extra import EXTRA_COMMANDS as extra\n"
     "                except Exception:\n"
     "                    extra = {}\n"
     "                self._catalog = S.build_catalog(tables, reg, BASE, hidden=hidden, extra=extra)"),
    ("main.py", "qsave.install(win)", "win.show()",
     "try:\n"
     "        from ui import qsave\n"
     "        qsave.install(win)\n"
     "    except Exception as exc:\n"
     "        print(\"VitaCAD: QSAVE indisponivel:\", exc)\n"
     "    win.show()"),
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
