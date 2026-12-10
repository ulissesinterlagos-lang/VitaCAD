# -*- coding: utf-8 -*-
"""VitaCAD - patch: (1) correcao do roteador LIST x desenho, (2) exemplos no prompt do assistente,
(3) comando BASEMAP (imagens de fundo, rede opt-in), (4) PDF do memorial (PySide6 recente).

Na raiz do projeto (extraia o ZIP la antes):
    python aplicar_prompt_basemaps_pdf.py --check      # simula, nao grava
    python aplicar_prompt_basemaps_pdf.py              # aplica (idempotente, cria .bak)
    python aplicar_prompt_basemaps_pdf.py --reverter   # restaura os .bak criados por este patch

Redundancias: ancora exata (1 ocorrencia) ou "ja aplicado"; compila cada texto antes de gravar; backup .bak
(nunca sobrescrito); gravacao atomica com retorno ao estado anterior se algo falhar; log em
aplicar_prompt_basemaps_pdf.log.
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "prompt_basemaps_pdf"
NEW_FILES = ["core/basemaps.py", "assistant/prompt_examples.py", "ui/basemap_ui.py",
             "tests/test_basemaps.py", "tests/test_prompt_examples.py", "tests/test_basemap_ui_static.py",
             "tests/test_patch_prompt_basemaps_pdf.py"]

# (arquivo, obrigatorio, [(marca_ja_aplicado, ancora_antiga, texto_novo)])
EDITS = [
    ("core/list_ops.py", True, [(
        "_DRAW_VERBS",
        '    t = strip_accents(text).lower()\n    if _EXCLUDE.search(t) and not re.search(',
        '    t = strip_accents(text).lower()\n'
        '    if _DRAW_VERBS.search(t) and not _LIST_VERBS.search(t):      # "desenhe um circulo de raio 5" nao e listagem\n'
        '        return None\n'
        '    if _EXCLUDE.search(t) and not re.search(')]),
    ("core/list_ops.py", True, [(
        "_DRAW_VERBS =",
        'def route_text(text):\n',
        '_DRAW_VERBS = re.compile(r"\\b(desenhe|desenhar|desenha|crie|criar|trace|tracar|insira|inserir)\\b")\n'
        '_LIST_VERBS = re.compile(r"\\b(liste|listar|lista|list|conte|contar|quantos|quantas)\\b")\n\n\n'
        'def route_text(text):\n')]),
    ("ui/legal_panels.py", True, [(
        'getattr(doc, "print_", None)',
        '        doc.print(writer)\n',
        '        _print = getattr(doc, "print_", None) or getattr(doc, "print")   # PySide6 recente: print_()\n'
        '        _print(writer)\n')]),
    ("assistant/boot.py", True, [(
        "prompt_examples",
        '    tools_table.register()\n',
        '    tools_table.register()\n'
        '    try:\n'
        '        from assistant import prompt_examples\n'
        '        prompt_examples.register()\n'
        '    except Exception:                      # noqa: BLE001\n'
        '        pass\n')]),
    ("main.py", True, [(
        "basemap_ui",
        '    win.show()\n    return app.exec()\n',
        '    try:                                    # comando BASEMAP (ui/basemap_ui.py)\n'
        '        from ui import basemap_ui\n'
        '        basemap_ui.install(win)\n'
        '    except Exception as exc:                # noqa: BLE001\n'
        '        print("VitaCAD: BASEMAP indisponivel:", exc)\n'
        '    win.show()\n    return app.exec()\n')]),
]
REQ_LINE = "# Opcional: imagens de fundo (BASEMAP)\nPillow>=10.0\nnumpy>=1.24\n"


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
        with open(_p("aplicar_prompt_basemaps_pdf.log"), "a", encoding="utf-8") as fh:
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
            log(("ERRO: nao achei %s" if required else "aviso: nao achei %s") % rel)
            bad = bad or required
            continue
        eol = "\r\n" if "\r\n" in base else "\n"
        work = base.replace("\r\n", "\n")
        for mark, old, new in edits:
            if mark in work:
                status.append("%s: '%s' ja aplicado" % (rel, mark.strip()[:30]))
                continue
            if work.count(old) != 1:
                log("ERRO: ancora aparece %d vez(es) em %s: %r" % (work.count(old), rel, old[:70]))
                bad = bad or required
                continue
            work = work.replace(old, new)
            status.append("%s: editado (%s)" % (rel, mark.strip()[:30]))
        out = work.replace("\n", eol) if eol == "\r\n" else work
        texts[rel] = out
    rq = _read("requirements-optional.txt")
    if rq is not None and "Pillow" not in rq:
        texts["requirements-optional.txt"] = rq + ("" if rq.endswith("\n") or not rq else "\n") + REQ_LINE
        status.append("requirements-optional.txt: Pillow/numpy adicionados")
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
    for rel in {e[0] for e in EDITS} | {"requirements-optional.txt"}:
        p = _p(rel)
        b = p + ".bak." + TAG
        if os.path.isfile(b):
            with open(b, "rb") as fh:
                data = fh.read()
            with open(p, "wb") as fh:
                fh.write(data)
            log("restaurado: " + rel)
            n += 1
    log("Reversao concluida (%d arquivo(s)). Os arquivos novos nao foram removidos." % n)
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
