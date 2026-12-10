# -*- coding: utf-8 -*-
"""VitaCAD - patch fantasma: fantasma dos comandos preso ao cursor + seta junto ao botao OSNAP (fase 4).

Na raiz do projeto (extraia o ZIP ANTES, sobrescrevendo ui/osnap_ui.py e tests/test_osnap_ui.py):
    python aplicar_fantasma.py --check | (sem argumento = aplica) | --reverter
Redundancias: ancora exata ou "ja aplicado"; compila antes de gravar; .bak.fantasma nunca sobrescrito;
gravacao atomica com retorno ao estado anterior; log em aplicar_fantasma.log.
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "fantasma"
NEW_FILES = ['core/preview_shapes.py', 'ui/preview_ui.py', 'ui/osnap_ui.py', 'tests/test_preview_shapes.py', 'tests/test_preview_ui.py', 'tests/test_osnap_ui.py', 'tests/test_preview_hook.py']
REQUIRES = ['core/osnap_ops.py', 'core/osnap_ext.py']
EDITS = [('cad_viewport.py', True, [('foreground_hook', '        self._draw_tracking(painter)\n        self._draw_crosshair(painter)\n', '        self._draw_tracking(painter)\n        hook = getattr(self, "foreground_hook", None)          # fantasma dos comandos (ui/preview_ui.py)\n        if hook is not None:\n            try:\n                hook(painter)\n            except Exception:                                  # noqa: BLE001\n                self.foreground_hook = None                    # nunca derruba a pintura\n        self._draw_crosshair(painter)\n')]), ('main.py', True, [('preview_ui', '    win.show()\n    return app.exec()\n', '    try:                                    # fantasma dos comandos (ui/preview_ui.py)\n        from ui import preview_ui\n        preview_ui.install(win)\n    except Exception as exc:                # noqa: BLE001\n        print("VitaCAD: fantasma dos comandos indisponivel:", exc)\n    win.show()\n    return app.exec()\n')])]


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
    for rel in REQUIRES:
        if not os.path.isfile(_p(rel)):
            log("ERRO: falta %s - aplique antes a Fase 3 (aplicar_osnap.py)" % rel)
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
