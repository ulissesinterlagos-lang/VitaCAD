from __future__ import annotations

import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "bloco1_fixes"
NEW_FILES = [
    "ui/form_labels.py",
    "tests/test_bloco1_fixes.py",
]

EDITS = [
    (
        "core/cogo_cmd.py",
        "if pre not in used:",
        '        while "%s%d" % (pre, i) in used:',
        '        if pre not in used:\n            return pre\n        while "%s%d" % (pre, i) in used:',
        True,
    ),
    (
        "tests/test_cogo_d2.py",
        '{"PT", "PT1", "PT2"}',
        'assert set(rs) == {"PT1", "PT2", "PT3"} and rs["PT1"]["z"] == 590.0 and rs["PT2"]["z"] == 5.5 and rs["PT2"]["code"] == "POSTE"',
        'assert set(rs) == {"PT", "PT1", "PT2"} and rs["PT"]["z"] == 590.0 and rs["PT1"]["z"] == 5.5 and rs["PT1"]["code"] == "POSTE"',
        False,
    ),
    (
        "tests/test_cogo_d2.py",
        'rs["PT2"]["desc"]',
        'assert rs["PT3"]["desc"] == "marco novo" and rs["PT3"]["z"] == 590.0',
        'assert rs["PT2"]["desc"] == "marco novo" and rs["PT2"]["z"] == 590.0',
        False,
    ),
    (
        "main.py",
        "form_labels.install(win)",
        "    win.show()",
        "    try:\n        from ui import form_labels\n        form_labels.install(win)\n    except Exception as exc:\n        print(\"VitaCAD form_labels indisponivel:\", exc)\n    win.show()",
        True,
    ),
]


def _p(rel: str) -> str:
    return os.path.join(ROOT, rel.replace("/", os.sep))


def _log(msg: str) -> None:
    print(msg)
    try:
        with open(os.path.join(ROOT, "aplicar_%s.log" % TAG), "a", encoding="utf-8") as fh:
            fh.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")
    except OSError:
        pass


def _read(rel: str):
    p = _p(rel)
    if not os.path.isfile(p):
        return None
    with open(p, "rb") as fh:
        raw = fh.read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    text = (raw[3:] if bom else raw).decode("utf-8")
    eol = "\r\n" if "\r\n" in text else "\n"
    return bom, eol, text.replace("\r\n", "\n")


def _encode(bom: bool, eol: str, tx: str) -> bytes:
    data = (tx.replace("\n", eol) if eol != "\n" else tx).encode("utf-8")
    return (b"\xef\xbb\xbf" + data) if bom else data


def plan():
    for rel in NEW_FILES:
        if not os.path.isfile(_p(rel)):
            _log("ERRO: falta %s (extraia o ZIP na raiz do projeto)." % rel)
            return None, None, True
    texts, status, bad = {}, [], False
    for rel, mark, old, new, required in EDITS:
        if rel not in texts:
            r = _read(rel)
            if r is None:
                if required:
                    _log("ERRO: nao achei %s (raiz errada?)." % rel)
                    return None, None, True
                status.append("aviso: nao achei %s (opcional)" % rel)
                continue
            texts[rel] = r
        bom, eol, work = texts[rel]
        if mark in work:
            status.append("%s: ja aplicado (%s)" % (rel, mark))
            continue
        n = work.count(old)
        if n != 1:
            if required:
                _log("ERRO: ancora aparece %d vezes em %s (esperava 1): %r" % (n, rel, old[:70]))
                bad = True
            else:
                status.append("aviso: ancora nao encontrada em %s (opcional)" % rel)
            continue
        texts[rel] = (bom, eol, work.replace(old, new, 1))
        status.append("%s: editado (%s)" % (rel, mark))
    for rel, (bom, eol, tx) in texts.items():
        if rel.endswith(".py"):
            try:
                compile(tx, rel, "exec")
            except SyntaxError as exc:
                _log("ERRO: sintaxe invalida em %s apos edicao: %s" % (rel, exc))
                bad = True
    return texts, status, bad


def reverter() -> int:
    n = 0
    for rel in sorted({e[0] for e in EDITS}):
        b = _p(rel) + ".bak." + TAG
        if os.path.isfile(b):
            with open(b, "rb") as fh:
                data = fh.read()
            with open(_p(rel), "wb") as fh:
                fh.write(data)
            _log("restaurado: %s" % rel)
            n += 1
    _log("Reversao concluida (%d arquivos). Arquivos novos ficam inativos sem main.py." % n)
    return 0


def main() -> int:
    if "--reverter" in sys.argv:
        return reverter()
    texts, status, bad = plan()
    if bad:
        _log("Abortado: nenhuma alteracao foi gravada.")
        return 1
    for s in status:
        _log(s)
    changed = {}
    for rel, v in texts.items():
        with open(_p(rel), "rb") as fh:
            if _encode(*v) != fh.read():
                changed[rel] = v
    if "--check" in sys.argv:
        _log("OK (--check): %s" % (", ".join(sorted(changed)) or "nada a alterar"))
        return 0
    done = []
    try:
        for rel, v in changed.items():
            p = _p(rel)
            with open(p, "rb") as fh:
                old = fh.read()
            bak = p + ".bak." + TAG
            if not os.path.exists(bak):
                with open(bak, "wb") as fh:
                    fh.write(old)
            tmp = p + ".tmp"
            with open(tmp, "wb") as fh:
                fh.write(_encode(*v))
            os.replace(tmp, p)
            done.append((p, old))
            _log("gravado: %s" % rel)
    except Exception as exc:
        _log("FALHA ao gravar (%s); restaurando..." % exc)
        for p, old in done:
            with open(p, "wb") as fh:
                fh.write(old)
        return 1
    _log("Concluido. Rode: python -m pytest tests -q")
    return 0


if __name__ == "__main__":
    sys.exit(main())
