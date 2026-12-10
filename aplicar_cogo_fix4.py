# -*- coding: utf-8 -*-
"""VitaCAD - patch cogo_fix4: os testes de instalacao do CogoPoints trocavam o core/dxf_read.py REAL (efeito global no processo do pytest), o que
fazia um teste antigo (test_entrega123) ver POINT como CogoPoint. Aqui os testes passam a usar um dxf_read falso (monkeypatch). O programa nao muda.
Na raiz do projeto:  python aplicar_cogo_fix4.py --check | (sem argumento) | --reverter
Edita tests/test_cogo.py (3 ancoras), idempotente, compila antes de gravar, .bak.cogo_fix4, log proprio.
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "cogo_fix4"
EDITS = [('tests/test_cogo.py', 'def test_install_end_to_end_with_fakes(monkeypatch):', 'def test_install_end_to_end_with_fakes():\n', 'def test_install_end_to_end_with_fakes(monkeypatch):\n'), ('tests/test_cogo.py', '_fake_read = NS(', '    CI.State.enabled = True\n    m_cls = type("Mx", (Model,), {})\n', '    CI.State.enabled = True\n    from ui import cogo_extra as _X\n    _fake_read = NS(parse=lambda t: NS(stats={}), apply=lambda d, m: {})\n    monkeypatch.setattr(_X, "_find_dxf_read", lambda: _fake_read)\n    m_cls = type("Mx", (Model,), {})\n'), ('tests/test_cogo.py', 'survives_garbage(monkeypatch)', 'def test_install_reports_missing_hooks_and_survives_garbage():\n', 'def test_install_reports_missing_hooks_and_survives_garbage(monkeypatch):\n    from ui import cogo_extra as _X\n    monkeypatch.setattr(_X, "_find_dxf_read", lambda: None)\n')]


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
