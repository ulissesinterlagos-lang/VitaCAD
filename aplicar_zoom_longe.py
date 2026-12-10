# -*- coding: utf-8 -*-
"""VitaCAD - patch zoom_longe: enquadramento de desenhos distantes da origem (UTM).

Na raiz do projeto (extraia o ZIP antes):
    python aplicar_zoom_longe.py --check | (sem argumento = aplica) | --reverter
Redundancias: ancora exata ou "ja aplicado"; compila antes de gravar; .bak.zoom_longe nunca sobrescrito;
gravacao atomica com retorno ao estado anterior; log em aplicar_zoom_longe.log.
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "zoom_longe"
NEW_FILES = ['tests/test_zoom_longe.py']
# (arquivo, obrigatorio, [(marca_ja_aplicado, ancora_antiga, texto_novo)])
EDITS = [('core/doc_ops.py', True, [('def scene_rect_covering', 'def display_name(path):\n', 'def scene_rect_covering(x, y, w, h, min_half=1.0e6):\n    """(x, y, w, h) de um sceneRect quadrado centrado no retangulo dado e que o cobre com folga.\n    Evita enquadrar desenhos distantes da origem (UTM ~ 7.9e6) fora do sceneRect fixo de +-1e6."""\n    cx, cy = x + w / 2.0, y + h / 2.0\n    half = max(float(min_half), 8.0 * max(abs(w), abs(h), 1.0))\n    return (cx - half, cy - half, 2.0 * half, 2.0 * half)\n\n\ndef display_name(path):\n')]), ('cad_viewport.py', True, [('scene_rect_covering', '        self._push_view()\n        self.fitInView(rect, Qt.AspectRatioMode.KeepAspectRatio)\n', '        self._push_view()\n        sc = self.scene()\n        if sc is not None and not sc.sceneRect().contains(rect):    # desenho longe da origem (UTM)\n            from core import doc_ops\n            sc.setSceneRect(QRectF(*doc_ops.scene_rect_covering(rect.x(), rect.y(), rect.width(), rect.height())))\n        self.fitInView(rect, Qt.AspectRatioMode.KeepAspectRatio)\n')])]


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
