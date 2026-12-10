# -*- coding: utf-8 -*-
"""VitaCAD - patch mundo_utm: model space cobrindo o planeta em UTM/Mercator.

Na raiz do projeto (extraia o ZIP antes):
    python aplicar_mundo_utm.py --check | (sem argumento = aplica) | --reverter
Redundancias: ancora exata ou "ja aplicado"; compila antes de gravar; .bak.mundo_utm nunca sobrescrito;
gravacao atomica com retorno ao estado anterior; log em aplicar_mundo_utm.log.
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "mundo_utm"
NEW_FILES = ['tests/test_mundo_utm.py']
# (arquivo, obrigatorio, [(marca_ja_aplicado, ancora_antiga, texto_novo)])
EDITS = [('core/doc_ops.py', True, [('WORLD_HALF =', '_DOC_ATTRS = ("dxf_units",)\n', '_DOC_ATTRS = ("dxf_units",)\n\n# Espaco de modelo: cobre o planeta em UTM/Mercator (Alasca <-> Russia, polo a polo) com folga.\nWORLD_MERCATOR_HALF = 20037508.342789244        # metade da circunferencia equatorial (m)\nWORLD_HALF = 5.0e7                              # meia-largura minima do sceneRect (m)\n'), ('half=WORLD_HALF):\n    """(x, y, w, h): mesma', 'def scene_rect_around(cx, cy, half=1.0e6):\n', 'def scene_rect_around(cx, cy, half=WORLD_HALF):\n'), ('def scene_rect_covering', 'def display_name(path):\n', 'def scene_rect_covering(x, y, w, h, min_half=WORLD_HALF):\n    """(x, y, w, h) de um sceneRect quadrado centrado no retangulo dado e que o cobre com folga.\n    Cobre o planeta em UTM/Mercator; evita enquadrar desenhos distantes da origem fora do sceneRect."""\n    cx, cy = x + w / 2.0, y + h / 2.0\n    half = max(float(min_half), 8.0 * max(abs(w), abs(h), 1.0))\n    return (cx - half, cy - half, 2.0 * half, 2.0 * half)\n\n\ndef display_name(path):\n'), ('min_half=WORLD_HALF', 'def scene_rect_covering(x, y, w, h, min_half=1.0e6):\n', 'def scene_rect_covering(x, y, w, h, min_half=WORLD_HALF):\n')]), ('cad_viewport.py', True, [('scene_rect_covering', '        self._push_view()\n        self.fitInView(rect, Qt.AspectRatioMode.KeepAspectRatio)\n', '        self._push_view()\n        sc = self.scene()\n        if sc is not None and not sc.sceneRect().contains(rect):    # desenho longe da origem (UTM)\n            from core import doc_ops\n            sc.setSceneRect(QRectF(*doc_ops.scene_rect_covering(rect.x(), rect.y(), rect.width(), rect.height())))\n        self.fitInView(rect, Qt.AspectRatioMode.KeepAspectRatio)\n'), ('MIN_SCALE = 1e-6', '    MIN_SCALE = 1e-4\n', '    MIN_SCALE = 1e-6                    # enquadra o planeta inteiro (~4e7 m) em ~1000 px\n')]), ('ui/main_window.py', True, [('QGraphicsScene(-5e7', '        self.scene = QGraphicsScene(-1e6, -1e6, 2e6, 2e6)\n', '        self.scene = QGraphicsScene(-5e7, -5e7, 1e8, 1e8)      # planeta inteiro em UTM/Mercator\n')]), ('ui/panels.py', True, [('lo=-1e9, hi=1e9', 'def _spin(value, lo=-1e6, hi=1e6, step=1.0, dec=3):\n', 'def _spin(value, lo=-1e9, hi=1e9, step=1.0, dec=3):\n')]), ('ui/file_ops.py', False, [('> 5e7 or', '    if ext and (abs(ext[2] - ext[0]) > 1e7 or abs(ext[3] - ext[1]) > 1e7):\n', '    if ext and (abs(ext[2] - ext[0]) > 5e7 or abs(ext[3] - ext[1]) > 5e7):\n')])]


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
