# -*- coding: utf-8 -*-
"""VitaCAD - patch gpkg_blocks: blocos (insert) na ponte GeoPackage (opcao A). Exige a 1D (aplicar_gpkg_bridge.py).

Na raiz do projeto (extraia o ZIP antes):  python aplicar_gpkg_blocks.py --check | (sem argumento) | --reverter
Edita so core/gpkg_bridge.py (9 pontos de ancora exata, idempotente) e traz core/gpkg_blocks.py + testes. Compila antes de gravar,
.bak.gpkg_blocks nunca sobrescrito, gravacao atomica com retorno ao estado anterior, log em aplicar_gpkg_blocks.log.
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "gpkg_blocks"
NEW_FILES = ['core/gpkg_blocks.py', 'tests/test_gpkg_blocks.py']
EDITS = [('core/gpkg_bridge.py', 'gpkg_blocks.insert_features', '    rep.skip({"hatch": "hachura", "dimension": "cota", "insert": "bloco (insert)"}.get(k, k))\n    return []\n', '    if k == "insert":\n        from core import gpkg_blocks\n        return gpkg_blocks.insert_features(e, uid, rep)\n    rep.skip({"hatch": "hachura", "dimension": "cota", "insert": "bloco (insert)"}.get(k, k))\n    return []\n'), ('core/gpkg_bridge.py', 'gpkg_blocks.dumps_blocks', '        gp.set_meta("cad_layers", _js(layers_meta(model)))\n', '        gp.set_meta("cad_layers", _js(layers_meta(model)))\n        from core import gpkg_blocks\n        gp.set_meta("blocks", gpkg_blocks.dumps_blocks(model))\n'), ('core/gpkg_bridge.py', 'gpkg_blocks.insert_spec', '    # vc_pontos\n    z = _num(extra.get("z"))\n', '    # vc_pontos\n    if str(p.get("kind") or "") == "insert":\n        from core import gpkg_blocks\n        return gpkg_blocks.insert_spec(base, coords, extra, rep, where)\n    z = _num(extra.get("z"))\n'), ('core/gpkg_bridge.py', 'gpkg_blocks.same_insert', '    return e.layer == s["layer"]\n', '    if s["kind"] == "insert":\n        from core import gpkg_blocks\n        if not gpkg_blocks.same_insert(e, s):\n            return False\n    return e.layer == s["layer"]\n'), ('core/gpkg_bridge.py', 'gpkg_blocks.filter_resolvable', '    specs = read_specs(gp, rep)\n', '    specs = read_specs(gp, rep)\n    from core import gpkg_blocks\n    specs = gpkg_blocks.filter_resolvable(model, specs, rep)\n'), ('core/gpkg_bridge.py', 'gpkg_blocks.loads_blocks', '    specs = []\n    have = {ly["table"] for ly in gp.layers()}\n', '    specs = []\n    from core import gpkg_blocks\n    defs = gpkg_blocks.loads_blocks(gp.get_meta("blocks"), rep)\n    have = {ly["table"] for ly in gp.layers()}\n'), ('core/gpkg_bridge.py', 's["block_defs"] = defs', '            s = _spec(t, f, rep)\n            if s is not None:\n                specs.append(s)\n', '            s = _spec(t, f, rep)\n            if s is not None:\n                if s["kind"] == "insert":\n                    s["block_defs"] = defs\n                specs.append(s)\n'), ('core/gpkg_bridge.py', 'gpkg_blocks.create_insert', '        return model.circle(s["points"][0], s["radius"])\n    return model.text(s["points"][0], s["text"], s["height"], s["rotation"])\n', '        return model.circle(s["points"][0], s["radius"])\n    if k == "insert":\n        from core import gpkg_blocks\n        return gpkg_blocks.create_insert(model, s)\n    return model.text(s["points"][0], s["text"], s["height"], s["rotation"])\n'), ('core/gpkg_bridge.py', 'gpkg_blocks.ensure_block', '            if s["kind"] == "text":\n                e.text, e.height, e.rotation = s["text"], s["height"], s["rotation"]\n            updated.append(e.id)\n', '            if s["kind"] == "text":\n                e.text, e.height, e.rotation = s["text"], s["height"], s["rotation"]\n            if s["kind"] == "insert":\n                from core import gpkg_blocks\n                gpkg_blocks.ensure_block(model, s)\n                e.block_name, e.scale, e.rotation = s["block"], s["scale"], s["rotation"]\n            updated.append(e.id)\n')]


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
                log("ERRO: nao achei %s (aplique antes a 1D: aplicar_gpkg_bridge.py)" % rel)
                return None, None, True
            texts[rel] = ("\r\n" if "\r\n" in raw else "\n", raw.replace("\r\n", "\n"))
        eol, work = texts[rel]
        if mark in work:
            status.append("%s: '%s' ja aplicado" % (rel, mark))
            continue
        if work.count(old) != 1:
            log("ERRO: ancora aparece %d vez(es) em %s para '%s' (arquivo diferente do esperado)" % (work.count(old), rel, mark))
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
        log("Reversao concluida (%d arquivo(s)); arquivos novos nao foram removidos." % n)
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
