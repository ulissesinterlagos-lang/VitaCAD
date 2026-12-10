# -*- coding: utf-8 -*-
"""VitaCAD - patch rtk_2g2: RTKLIB 2G-2 (RTK PPK/PPP/RESUMO/POSSTATS/MODELOS/CONF). Exige a 2G-1 (aplicar_rtk_2g1.py).

Na raiz do projeto (extraia o ZIP antes):  python aplicar_rtk_2g2.py --check | (sem argumento) | --reverter
Edita so main.py (1 ancora exata, idempotente) e traz core/rtk_proc.py, core/rtk_proc_cmd.py e tests/test_rtk_proc.py.
Compila antes de gravar, .bak.rtk_2g2 nunca sobrescrito, gravacao atomica com retorno ao estado anterior, log em aplicar_rtk_2g2.log.
Redundancia de seguranca: o install fica em try/except em main.py; os seus .conf nao sao alterados (o VitaCAD grava uma copia por execucao).
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "rtk_2g2"
NEW_FILES = ['core/rtk_proc.py', 'core/rtk_proc_cmd.py', 'tests/test_rtk_proc.py']
NEED = ("core/rtk_tools.py", "core/rtk_tools_cmd.py")
EDITS = [('main.py', 'rtk_proc_cmd.install(win)', '    win.show()\n', '    try:                                    # RTKLIB 2G-2: PPK/PPP e diagnosticos (core/rtk_proc_cmd.py)\n        from core import rtk_proc_cmd\n        rtk_proc_cmd.install(win)\n    except Exception as exc:                # noqa: BLE001\n        print("VitaCAD: RTK 2G-2 indisponivel:", exc)\n    win.show()\n')]


def _p(rel):
    return os.path.join(ROOT, rel.replace("/", os.sep))


def _read(rel):
    p = _p(rel)
    if not os.path.isfile(p):
        return None
    with open(p, encoding="utf-8", newline="") as fh:
        return fh.read()


def log(msg):
    print(msg)
    try:
        with open(_p("aplicar_" + TAG + ".log"), "a", encoding="utf-8") as fh:
            fh.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")
    except OSError:
        pass


def plan():
    for rel in NEW_FILES:
        if not os.path.isfile(_p(rel)):
            log("ERRO: falta %s (extraia o ZIP na raiz do projeto)" % rel)
            return None, None, True
    for rel in NEED:
        if not os.path.isfile(_p(rel)):
            log("ERRO: falta %s (aplique antes a 2G-1: aplicar_rtk_2g1.py)" % rel)
            return None, None, True
    texts, status, bad = {}, [], False
    for rel, mark, old, new in EDITS:
        if rel not in texts:
            raw = _read(rel)
            if raw is None:
                log("ERRO: nao achei %s" % rel)
                return None, None, True
            texts[rel] = ("\r\n" if "\r\n" in raw else "\n", raw.replace("\r\n", "\n"))
        eol, work = texts[rel]
        if mark in work:
            status.append("%s: '%s' ja aplicado" % (rel, mark))
            continue
        if work.count(old) != 1:
            log("ERRO: ancora aparece %d vez(es) em %s (esperava 1; arquivo diferente do previsto)" % (work.count(old), rel))
            bad = True
            continue
        texts[rel] = (eol, work.replace(old, new))
        status.append("%s: editado (%s)" % (rel, mark))
    out = {}
    for rel, (eol, tx) in texts.items():
        final = tx.replace("\n", "\r\n") if eol == "\r\n" else tx
        try:
            compile(final, rel, "exec")
        except SyntaxError as exc:
            log("ERRO: sintaxe invalida em %s apos edicao: %s" % (rel, exc))
            bad = True
        out[rel] = final
    return out, status, bad


def main():
    if "--reverter" in sys.argv:
        n = 0
        for rel in {e[0] for e in EDITS}:
            b = _p(rel) + ".bak." + TAG
            if os.path.isfile(b):
                with open(b, "rb") as fh:
                    data = fh.read()
                with open(_p(rel), "wb") as fh:
                    fh.write(data)
                log("restaurado: " + rel)
                n += 1
        log("Reversao concluida (%d arquivo(s)); os arquivos novos ficam inativos sem o main.py editado." % n)
        return 0
    texts, status, bad = plan()
    if bad:
        log("Abortado: nenhuma alteracao foi gravada.")
        return 1
    for s in status:
        log(s)
    changed = {rel: tx for rel, tx in texts.items() if tx != _read(rel)}
    if "--check" in sys.argv:
        log("OK (--check): %s" % (", ".join(sorted(changed)) or "nada a alterar"))
        return 0
    done = []
    try:
        for rel, tx in changed.items():
            p = _p(rel)
            old = open(p, "rb").read()
            if not os.path.exists(p + ".bak." + TAG):
                with open(p + ".bak." + TAG, "wb") as fh:
                    fh.write(old)
            tmp = p + ".tmp"
            with open(tmp, "w", encoding="utf-8", newline="") as fh:
                fh.write(tx)
            os.replace(tmp, p)
            done.append((p, old))
            log("editado: " + rel)
    except Exception as exc:                    # noqa: BLE001
        log("FALHA ao gravar (%s); restaurando..." % exc)
        for p, old in done:
            with open(p, "wb") as fh:
                fh.write(old)
        return 1
    log("Concluido. Rode: python -m pytest tests -q")
    return 0


if __name__ == "__main__":
    sys.exit(main())
