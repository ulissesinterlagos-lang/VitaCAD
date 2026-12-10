# -*- coding: utf-8 -*-
"""VitaCAD - patch cogo_fix6: (1) zoom maximo por coordenada: o QGraphicsView guarda o deslocamento da vista em inteiros de 32 bits e, em UTM com zoom
grande (Y ~ 7,9e6 x 1434 px/m = 1,1e10), estoura: o pan so andava em X. Agora |coord| x escala <= 1,8e9 (~227 px/m em Y=7,9e6); (2) o PAN encerra com o nome
real do finish do gerenciador de comandos (o erro 'no attribute finish'); (3) COGOVIEW (estado da vista e barras) e COGOMOUSE (registra cliques do mouse
no programa todo, para achar quem engole o clique da rodinha).
Na raiz do projeto (extraia o ZIP antes):  python aplicar_cogo_fix6.py --check | (sem argumento) | --reverter
Edita ui/cogo_tools.py (2 ancoras) e ui/cogo_install.py (3); exige o fix5 aplicado; idempotente; compila antes de gravar; .bak.cogo_fix6; log proprio.
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "cogo_fix6"
NEW_FILES = ["ui/cogo_view.py", "tests/test_cogo_view.py"]
EDITS = [('ui/cogo_tools.py', 'cogo_view as V', 'from core import cogo as C\n', 'from core import cogo as C\nfrom ui import cogo_view as V\n'), ('ui/cogo_tools.py', 'V.finish_cm(cm)', '            cm.finish()\n', '            V.finish_cm(cm)\n'), ('ui/cogo_install.py', 'cogo_view as V', 'from ui import cogo_tools as T\n', 'from ui import cogo_tools as T\nfrom ui import cogo_view as V\n'), ('ui/cogo_install.py', 'V.view_lines(win)', '                lines = T.cache_lines(win, parts[1:])\n', '                lines = T.cache_lines(win, parts[1:])\n            elif cmd == "COGOVIEW":\n                lines = V.view_lines(win)\n            elif cmd == "COGOMOUSE":\n                lines = V.mouse_toggle(win)\n'), ('ui/cogo_install.py', 'V.patch_view_limits(win, report)', '        cm = win.commands\n        prev = cm.start\n', '        try:\n            V.patch_view_limits(win, report)\n        except Exception as exc:                                # noqa: BLE001\n            report.append("FALHA em patch_view_limits: %s" % exc)\n        cm = win.commands\n        prev = cm.start\n')]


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
            log("ERRO: ancora aparece %d vez(es) em %s (esperava 1; o fix5 esta aplicado?): %r" % (work.count(old), rel, old[:70]))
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
        log("Reversao concluida (%d arquivo(s))." % n)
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
