# -*- coding: utf-8 -*-
"""VitaCAD - patch gpkg_1e: GeoPackage 1E (camadas genericas do QGIS, pontos topograficos com atributos extras) + PTINFO.

Na raiz do projeto (extraia o ZIP antes):  python aplicar_gpkg_1e.py --check | (sem argumento) | --reverter
Edita so main.py (1 ancora exata, idempotente) e traz core/gpkg_generic.py, core/gpkg_generic_cmd.py e tests/test_gpkg_generic.py.
Compila antes de gravar, .bak.gpkg_1e nunca sobrescrito, gravacao atomica com retorno ao estado anterior, log em aplicar_gpkg_1e.log.
Redundancia de seguranca: o install em main.py fica em try/except (se falhar, o app abre sem os comandos novos) e o patch nao toca
no codigo das ondas 1C/1D: GPKG IMPORT/EXPORT/PREVIA continuam como estavam.
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "gpkg_1e"
NEW_FILES = ['core/gpkg_generic.py', 'core/gpkg_generic_cmd.py', 'tests/test_gpkg_generic.py']
EDITS = [('main.py', 'gpkg_generic_cmd.install(win)', '    win.show()\n', '    try:                                    # GeoPackage 1E: camadas genericas + PTINFO (core/gpkg_generic_cmd.py)\n        from core import gpkg_generic_cmd\n        gpkg_generic_cmd.install(win)\n    except Exception as exc:                # noqa: BLE001\n        print("VitaCAD: GPKG 1E indisponivel:", exc)\n    win.show()\n')]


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
    for rel in ("core/gpkg.py", "core/gpkg_cmd.py"):
        if not os.path.isfile(_p(rel)):
            log("ERRO: falta %s (aplique antes a Onda 1C)" % rel)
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
        log("Reversao concluida (%d arquivo(s)); os arquivos novos nao foram removidos (ficam inativos sem o main.py editado)." % n)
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
