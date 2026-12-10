# -*- coding: utf-8 -*-
"""VitaCAD - patch polish_1d: (1) esconde o aviso inofensivo 'QFont::setPointSize: Point size <= 0' do terminal;
(2) relatorio do GPKG: tabela vazia aparece como (vazia); (3) GPKG IMPORT nao repete as contagens.
Na raiz do projeto:  python aplicar_polish_1d.py --check | (sem argumento) | --reverter
Ancoras exatas, idempotente, compila antes de gravar, .bak.polish_1d nunca sobrescrito, gravacao atomica com retorno ao estado anterior.
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "polish_1d"
EDITS = [('ui/qt_messages.py', '"QFont::setPointSize', '    "QWindowsWindow::setGeometry: Unable to set geometry",\n)', '    "QWindowsWindow::setGeometry: Unable to set geometry",\n    "QFont::setPointSize: Point size <= 0",\n)'), ('core/gpkg_bridge.py', '(vazia)', '        for t in ALL_TABLES:\n            if t in self.tables:\n                out.append("  %-12s %s" % (t, ", ".join("%s %d" % (k, v) for k, v in self.tables[t].items() if v)))\n', '        for t in ALL_TABLES:\n            if t in self.tables:\n                parts = ", ".join("%s %d" % (k, v) for k, v in self.tables[t].items() if v)\n                out.append("  %-12s %s" % (t, parts or "(vazia)"))\n'), ('core/gpkg_bridge_cmd.py', 'if not line.startswith("  vc_")', '        self.logs(rep)\n        self.logs(res["report"])\n', '        self.logs(rep)\n        for line in res["report"].lines():                       # so avisos/perdas novos (as contagens ja estao acima)\n            if not line.startswith("  vc_"):\n                self.log(line)\n')]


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
        base = texts.get(rel)
        if base is None:
            raw = _read(rel)
            if raw is None:
                log("aviso: nao achei %s (edicao ignorada)" % rel)
                continue
            texts[rel] = ("\r\n" if "\r\n" in raw else "\n", raw.replace("\r\n", "\n"))
        eol, work = texts[rel]
        if mark in work:
            status.append("%s: ja aplicado" % rel)
            continue
        if work.count(old) != 1:
            log("ERRO: ancora aparece %d vez(es) em %s" % (work.count(old), rel))
            bad = True
            continue
        texts[rel] = (eol, work.replace(old, new))
        status.append("%s: editado" % rel)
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
