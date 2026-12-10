# -*- coding: utf-8 -*-
"""VitaCAD - patch rtk_2g2b: RTK em SEGUNDO PLANO (a interface nao trava) + RTK LACUNAS + RTK CANCELAR. Exige 2G-1 e 2G-2.

Na raiz do projeto (extraia o ZIP antes):  python aplicar_rtk_2g2b.py --check | (sem argumento) | --reverter
Edita main.py (1 ancora) e core/rtk_proc_cmd.py (1 texto de mensagem); traz core/rtk_async.py e tests/test_rtk_async.py.
Compila antes de gravar, .bak.rtk_2g2b nunca sobrescrito, gravacao atomica com retorno ao estado anterior, log em aplicar_rtk_2g2b.log.
Redundancia de seguranca: install em try/except; se falhar o app abre e os comandos RTK seguem sincronos como na 2G-2.
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "rtk_2g2b"
NEW_FILES = ['core/rtk_async.py', 'tests/test_rtk_async.py']
NEED = ("core/rtk_tools.py", "core/rtk_tools_cmd.py", "core/rtk_proc.py", "core/rtk_proc_cmd.py")
EDITS = [('main.py', 'rtk_async.install(win)', '    win.show()\n', '    try:                                    # RTK 2G-2b: processamento em segundo plano (core/rtk_async.py)\n        from core import rtk_async\n        rtk_async.install(win)\n    except Exception as exc:                # noqa: BLE001\n        print("VitaCAD: RTK em segundo plano indisponivel:", exc)\n    win.show()\n'), ('core/rtk_proc_cmd.py', 'Processando em segundo plano', 'Processando (pode demorar; a janela pode ficar sem resposta) ...', 'Processando em segundo plano (RTK CANCELAR interrompe) ...')]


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
            log("ERRO: falta %s (aplique antes a 2G-1 e a 2G-2)" % rel)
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
