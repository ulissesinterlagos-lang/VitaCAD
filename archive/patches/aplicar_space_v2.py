# -*- coding: utf-8 -*-
"""VitaCAD - patch space_v2: barra de espaco v2 (corrige acao dupla com o list_ui e o aviso de disconnect).

Na raiz do projeto (extraia o ZIP antes):  python aplicar_space_v2.py --check | (sem argumento) | --reverter
Substitui ui/space_key.py e tests/test_space_key.py pelas versoes de space_v2/. Backup .bak.space_v2 (nunca sobrescrito),
compila antes de gravar, gravacao atomica com retorno ao estado anterior, log em aplicar_space_v2.log.
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "space_v2"
FILES = ["ui/space_key.py", "tests/test_space_key.py"]


def _p(rel, base=ROOT):
    return os.path.join(base, rel.replace("/", os.sep))


def log(msg):
    print(msg)
    try:
        with open(_p("aplicar_" + TAG + ".log"), "a", encoding="utf-8") as fh:
            fh.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")
    except OSError:
        pass


def _rb(path):
    with open(path, "rb") as fh:
        return fh.read()


def main():
    if "--reverter" in sys.argv:
        n = 0
        for rel in FILES:
            b = _p(rel) + ".bak." + TAG
            if os.path.isfile(b):
                with open(_p(rel), "wb") as fh:
                    fh.write(_rb(b))
                log("restaurado: " + rel)
                n += 1
        log("Reversao concluida (%d arquivo(s))." % n)
        return 0
    src = {}
    for rel in FILES:
        sp = _p(rel, _p(TAG))
        if not os.path.isfile(sp):
            log("ERRO: falta %s (extraia o ZIP na raiz do projeto)" % os.path.join(TAG, rel))
            return 1
        data = _rb(sp)
        if rel.endswith(".py"):
            try:
                compile(data.decode("utf-8"), rel, "exec")
            except SyntaxError as exc:
                log("ERRO: sintaxe invalida em %s: %s" % (rel, exc))
                return 1
        src[rel] = data
    if not os.path.isdir(_p("ui")) or not os.path.isdir(_p("tests")):
        log("ERRO: execute na raiz do projeto (pastas ui/ e tests/ nao encontradas).")
        return 1
    for rel in FILES:
        tp = _p(rel)
        log("%s: %s" % (rel, "novo" if not os.path.isfile(tp) else ("ja atualizado" if _rb(tp) == src[rel] else "sera substituido")))
    if "--check" in sys.argv:
        log("OK (--check)")
        return 0
    done = []
    try:
        for rel in FILES:
            tp = _p(rel)
            old = _rb(tp) if os.path.isfile(tp) else None
            if old == src[rel]:
                continue
            if old is not None and not os.path.exists(tp + ".bak." + TAG):
                with open(tp + ".bak." + TAG, "wb") as fh:
                    fh.write(old)
            tmp = tp + ".tmp"
            with open(tmp, "wb") as fh:
                fh.write(src[rel])
            os.replace(tmp, tp)
            done.append((tp, old))
            log("gravado: " + rel)
    except Exception as exc:                    # noqa: BLE001
        log("FALHA ao gravar (%s); restaurando..." % exc)
        for tp, old in done:
            if old is None:
                os.remove(tp)
            else:
                with open(tp, "wb") as fh:
                    fh.write(old)
        return 1
    log("Concluido. Rode: python -m pytest tests -q   e depois: python main.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
