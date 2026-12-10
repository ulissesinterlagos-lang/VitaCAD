# -*- coding: utf-8 -*-
"""VitaCAD - patch dimstyle_ui: Dimension Style Manager (janela) + estilos no desenho + barra de espaco inteligente (fase 5b).

Na raiz do projeto (extraia o ZIP antes):
    python aplicar_dimstyle_ui.py --check | (sem argumento = aplica) | --reverter
Redundancias: ancora exata ou "ja aplicado"; compila antes de gravar; .bak.dimstyle_ui nunca sobrescrito;
gravacao atomica com retorno ao estado anterior; log em aplicar_dimstyle_ui.log.
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "dimstyle_ui"
NEW_FILES = ['core/space_rules.py', 'ui/space_key.py', 'core/dimstyle_mgr.py', 'ui/dimstyle_ui.py', 'tests/test_space_rules.py', 'tests/test_space_key.py', 'tests/test_dimstyle_mgr.py', 'tests/test_dimstyle_ui.py']
EDITS = [('main.py', True, [('space_key', '    win.show()\n    return app.exec()\n', '    try:                                    # barra de espaco inteligente (ui/space_key.py)\n        from ui import space_key\n        space_key.install(win)\n    except Exception as exc:                # noqa: BLE001\n        print("VitaCAD: barra de espaco inteligente indisponivel:", exc)\n    win.show()\n    return app.exec()\n'), ('dimstyle_ui', '    win.show()\n    return app.exec()\n', '    try:                                    # Dimension Style Manager (ui/dimstyle_ui.py; exige a fase 5a)\n        from ui import dimstyle_ui\n        dimstyle_ui.install(win)\n    except Exception as exc:                # noqa: BLE001\n        print("VitaCAD: Dimension Style Manager indisponivel:", exc)\n    win.show()\n    return app.exec()\n')])]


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
    texts, status, bad = {}, [], False
    for rel in NEW_FILES:
        if not os.path.isfile(_p(rel)):
            log("ERRO: falta %s (extraia o ZIP na raiz do projeto)" % rel)
            return None, None, True
    for rel, required, edits in EDITS:
        base = texts.get(rel)
        if base is None:
            base = _read(rel)
        if base is None:
            log(("ERRO: nao achei %s" if required else "aviso: nao achei %s (edicao opcional ignorada)") % rel)
            bad = bad or required
            continue
        eol = "\r\n" if "\r\n" in base else "\n"
        work = base.replace("\r\n", "\n")
        for mark, old, new in edits:
            if mark in work:
                status.append("%s: '%s' ja aplicado" % (rel, mark.strip()[:30]))
                continue
            if work.count(old) != 1:
                log(("ERRO" if required else "aviso") + ": ancora aparece %d vez(es) em %s: %r" % (work.count(old), rel, old[:70]))
                bad = bad or required
                continue
            work = work.replace(old, new)
            status.append("%s: editado (%s)" % (rel, mark.strip()[:30]))
        texts[rel] = work.replace("\n", eol) if eol == "\r\n" else work
    for rel, tx in texts.items():
        if rel.endswith(".py"):
            try:
                compile(tx, rel, "exec")
            except SyntaxError as exc:
                log("ERRO: sintaxe invalida em %s apos edicao: %s" % (rel, exc))
                bad = True
    return texts, status, bad


def reverter():
    n = 0
    for rel in {e[0] for e in EDITS}:
        p = _p(rel)
        b = p + ".bak." + TAG
        if os.path.isfile(b):
            with open(b, "rb") as fh:
                data = fh.read()
            with open(p, "wb") as fh:
                fh.write(data)
            log("restaurado: " + rel)
            n += 1
    log("Reversao concluida (%d arquivo(s)). Arquivos novos nao foram removidos." % n)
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
    changed = {rel: tx for rel, tx in texts.items() if tx != _read(rel)}
    if "--check" in sys.argv:
        log("OK (--check): %s" % (", ".join(sorted(changed)) or "nada a alterar"))
        return 0
    done = []
    try:
        for rel, tx in changed.items():
            p = _p(rel)
            old = open(p, "rb").read()
            bak = p + ".bak." + TAG
            if not os.path.exists(bak):
                with open(bak, "wb") as fh:
                    fh.write(old)
            tmp = p + ".tmp"
            with open(tmp, "w", encoding="utf-8", newline="") as fh:
                fh.write(tx)
            os.replace(tmp, p)
            done.append((p, old))
            log("editado: " + rel)
    except Exception as exc:                    # noqa: BLE001
        log("FALHA ao gravar (%s); restaurando arquivos ja alterados..." % exc)
        for p, old in done:
            with open(p, "wb") as fh:
                fh.write(old)
        return 1
    log("Concluido. Rode: python -m pytest tests -q")
    return 0


if __name__ == "__main__":
    sys.exit(main())
