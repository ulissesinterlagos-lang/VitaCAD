# -*- coding: utf-8 -*-
"""VitaCAD - patch cogo_fix5 (v2): (1) COGOPERF seguro: cada medida aparece na hora, com perfil Python de 1 quadro, acha os metodos privados do viewport
(_scene_at, _grid_step, _constrain) e nunca congela de vez; (2) COGOCACHE ON|OFF; (3) comando PAN (alias P) no estilo AutoCAD: arrastar com o botao
esquerdo, Enter/Espaco/Esc/botao direito saem, botao do meio continua valendo; (4) tira chamadas duplicadas do install e torna o cache idempotente.
Na raiz do projeto (extraia o ZIP antes):  python aplicar_cogo_fix5.py --check | (sem argumento) | --reverter
Edita ui/cogo_install.py (4 ancoras, 1 opcional) e ui/cogo_extra.py (2); idempotente; compila antes de gravar; .bak.cogo_fix5; log proprio.
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "cogo_fix5"
NEW_FILES = ["ui/cogo_tools.py", "tests/test_cogo_tools.py"]
EDITS = [('ui/cogo_install.py', None, '        X.patch_dxf_read(report)\n        X.patch_viewport(win, report)\n', '        # (chamadas extras ja feitas no laco acima)\n'), ('ui/cogo_install.py', 'cogo_tools as T', 'from ui import cogo_extra as X\n', 'from ui import cogo_extra as X\nfrom ui import cogo_tools as T\n'), ('ui/cogo_install.py', 'T.perf_safe(win)', '                lines = X.perf_lines(win)\n', '                lines = T.perf_safe(win)\n            elif cmd == "COGOCACHE":\n                lines = T.cache_lines(win, parts[1:])\n'), ('ui/cogo_install.py', 'T.pan_start(win)', '            lines = None\n            if cmd == "COGOSTYLE":\n', '            if cmd in ("PAN", "P"):\n                return T.pan_start(win)\n            lines = None\n            if cmd == "COGOSTYLE":\n'), ('ui/cogo_extra.py', '_vc_cogo_cache', '    try:\n        vp.setCacheMode((qt or _qt()).CACHE_BACKGROUND)\n', '    if getattr(vp, "_vc_cogo_cache", False):\n        report.append("ja instalado: fundo da grade em cache")\n        return True\n    try:\n        vp.setCacheMode((qt or _qt()).CACHE_BACKGROUND)\n'), ('ui/cogo_extra.py', 'vp._vc_cogo_cache = True', '    report.append("ok: fundo da grade em cache (CacheBackground)")\n', '    vp._vc_cogo_cache = True\n    report.append("ok: fundo da grade em cache (CacheBackground)")\n')]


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
        if mark is None:                                   # edicao opcional: so age se o trecho existir
            if old not in work:
                status.append("%s: nada a remover (opcional)" % rel)
                continue
            texts[rel] = (eol, work.replace(old, new))
            status.append("%s: duplicata removida" % rel)
            continue
        if mark in work:
            status.append("%s: '%s' ja aplicado" % (rel, mark))
            continue
        if work.count(old) != 1:
            log("ERRO: ancora aparece %d vez(es) em %s (esperava 1): %r" % (work.count(old), rel, old[:70]))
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
