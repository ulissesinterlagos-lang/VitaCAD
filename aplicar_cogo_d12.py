# -*- coding: utf-8 -*-
"""VitaCAD - patch cogo_d12: (1) pontos na camada TOPO_PONTOS (achada por nome normalizado; antes caiam na camada atual), marcador padrao 10 px;
(2) ABRIR DXF le POINT pelo importador do projeto (core/dxf_read.py), so da secao ENTITIES; (3) fundo da grade em cache (menos travamento);
(4) COGOPERF (diagnostico de desempenho) e COGOCAMADA (move os CogoPoints para a camada de pontos).
Na raiz do projeto (extraia o ZIP antes):  python aplicar_cogo_d12.py --check | (sem argumento) | --reverter
Edita core/cogo.py (5 ancoras) e ui/cogo_install.py (3), idempotente, compila antes de gravar, .bak.cogo_d12, gravacao atomica, log proprio.
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "cogo_d12"
NEW_FILES = ["ui/cogo_extra.py", "tests/test_cogo_extra.py"]
EDITS = [('core/cogo.py', 'def resolve_layer(', 'def create(model, name, x, y, z=0.0, code="", desc="", layer=LAYER_DEFAULT, sp_cls=None):\n', 'def resolve_layer(model, name):\n    """Acha a camada ignorando \'_\' e caixa (TOPOPONTOS -> TOPO_PONTOS); se nao existir, cria (ambar para a de pontos)."""\n    layers = getattr(model, "layers", None)\n    if layers is None:\n        return None\n    name = str(name or "")\n    if name in layers:\n        return name\n    n = norm(name)\n    for k in layers:\n        if norm(k) == n:\n            return k\n    if not name:\n        return None\n    add = call(model, "addlayer")\n    if add is None:\n        return None\n    topo = n == "topopontos"\n    key = "TOPO_PONTOS" if topo else name.upper()\n    try:\n        add(key, "#FFB020" if topo else "#FFFFFF", "CONTINUOUS", 0.25)\n    except Exception:                                           # noqa: BLE001\n        return None\n    return key if key in layers else None\n\n\ndef create(model, name, x, y, z=0.0, code="", desc="", layer=LAYER_DEFAULT, sp_cls=None):\n'), ('core/cogo.py', 'layer = resolve_layer(model, layer)', '    layers = getattr(model, "layers", {}) or {}\n    if layer in layers:\n        setattr(model, cl, layer)\n', '    layer = resolve_layer(model, layer)\n    if layer:\n        setattr(model, cl, layer)\n'), ('core/cogo.py', '"size": 10.0,', '"marker": "cruz", "size": 8.0,', '"marker": "cruz", "size": 10.0,'), ('core/cogo.py', 'sect, last0 = "", ""', '    out, cur, in_ent = [], None, False\n    for code, val in pairs:\n', '    out, cur, in_ent = [], None, False\n    sect, last0 = "", ""\n    for code, val in pairs:\n        if code == 2 and last0 == "SECTION":\n            sect = val.upper()\n        if code == 0:\n            last0 = val\n'), ('core/cogo.py', 'sect == "ENTITIES"', '            if val == "POINT":\n', '            if val == "POINT" and sect == "ENTITIES":\n'), ('core/cogo.py', 'lay = resolve_layer(model, p["layer"] or LAYER_DEFAULT)', '        if p["layer"] in (getattr(model, "layers", {}) or {}):\n            e.layer = p["layer"]\n', '        lay = resolve_layer(model, p["layer"] or LAYER_DEFAULT)\n        if lay:\n            e.layer = lay\n'), ('ui/cogo_install.py', 'from ui import cogo_extra as X', 'from core import cogo as C\n', 'from core import cogo as C\nfrom ui import cogo_extra as X\n'), ('ui/cogo_install.py', 'X.patch_dxf_read(report)', '        patch_dxf(D, report)\n', '        patch_dxf(D, report)\n        X.patch_dxf_read(report)\n        X.patch_viewport(win, report)\n'), ('ui/cogo_install.py', 'X.perf_lines(win)', '            elif cmd == "COGODIAG":\n                lines = _cmd_diag(win, report, D)\n', '            elif cmd == "COGODIAG":\n                lines = _cmd_diag(win, report, D)\n            elif cmd == "COGOPERF":\n                lines = X.perf_lines(win)\n            elif cmd in ("COGOCAMADA", "COGOLAYER"):\n                lines = X.layer_lines(win, parts[1:])\n')]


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
            log("ERRO: ancora aparece %d vez(es) em %s (esperava 1): %r" % (work.count(old), rel, old[:60]))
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
