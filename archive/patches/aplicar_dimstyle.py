# -*- coding: utf-8 -*-
"""VitaCAD - patch dimstyle: estilos de cota - modelo, formatacao, renderizacao e persistencia (fase 5a).

Na raiz do projeto (extraia o ZIP antes):
    python aplicar_dimstyle.py --check | (sem argumento = aplica) | --reverter
Redundancias: ancora exata ou "ja aplicado"; compila antes de gravar; .bak.dimstyle nunca sobrescrito;
gravacao atomica com retorno ao estado anterior; log em aplicar_dimstyle.log.
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "dimstyle"
NEW_FILES = ['model/dimstyle_ext.py', 'model/dim_render.py', 'core/dimstyle_store.py', 'core/dimstyle_cmd.py', 'tests/test_dimstyle_ext.py', 'tests/test_dim_render.py', 'tests/test_dimstyle_store.py', 'tests/test_dimstyle_cmd.py', 'tests/test_dimstyle_model.py']
EDITS = [('model/dimstyle.py', True, [('arrow_first', '    force_text_inside: bool = False\n    scale: float = 1.0\n\n\nDEFAULT_STYLES = {\n', '    force_text_inside: bool = False\n    scale: float = 1.0\n    # --- parte 1 do Dimension Style Manager (model/dimstyle_ext.py valida e descreve estes campos)\n    description: str = ""\n    font: str = "Arial"\n    text_bold: bool = False\n    text_italic: bool = False\n    text_color: str = "BYLAYER"\n    text_placement: str = "above"\n    line_color: str = "BYLAYER"\n    arrow_first: str = "closed"\n    arrow_second: str = "closed"\n    arrow_leader: str = "closed"\n    suppress_ext1: bool = False\n    suppress_ext2: bool = False\n    decimal_sep: str = "."\n    thousands_sep: str = ""\n    rounding: float = 0.0\n    zero_suppress: str = "none"\n    angle_unit: str = "deg"\n    angle_decimals: int = 1\n\n\nDEFAULT_STYLES = {\n'), ('TOPO_BR', '    "MECANICA": DimStyle("MECANICA", 3.5, 3.0, 1.2, 2.0, 1.0, 1, "", " mm", 1.0, "COTAS", True, 1.0),\n}\n', '    "MECANICA": DimStyle("MECANICA", 3.5, 3.0, 1.2, 2.0, 1.0, 1, "", " mm", 1.0, "COTAS", True, 1.0),\n    "TOPO_BR": DimStyle(name="TOPO_BR", text_height=2.0, arrow_size=2.0, gap=0.6, decimals=2, suffix=" m",\n                        decimal_sep=",", thousands_sep=".", description="Topografia - formato brasileiro"),\n    "ARQ_TICK": DimStyle(name="ARQ_TICK", text_height=0.12, arrow_size=0.10, ext_offset=0.05, ext_overshoot=0.08,\n                         gap=0.04, decimals=2, suffix=" m", decimal_sep=",", arrow_first="tick", arrow_second="tick",\n                         text_placement="centered", description="Arquitetura - tracos obliquos"),\n}\n')]), ('model/cad_model_fase3.py', True, [('dimstyle_ext', 'from model.dimstyle import StyleBook\n', 'from model.dimstyle_ext import StyleBookEx as StyleBook\n')]), ('main.py', True, [('dimstyle_store', '    win.show()\n    return app.exec()\n', '    try:                                    # estilos de cota: biblioteca + comando DSTYLE (core/dimstyle_store.py, dimstyle_cmd.py)\n        from core import dimstyle_cmd, dimstyle_store\n        dimstyle_store.install(win)\n        dimstyle_cmd.install(win)\n    except Exception as exc:                # noqa: BLE001\n        print("VitaCAD: estilos de cota indisponiveis:", exc)\n    win.show()\n    return app.exec()\n')])]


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
