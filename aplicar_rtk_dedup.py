# -*- coding: utf-8 -*-
"""VitaCAD - patch rtk_dedup (Fase B): filtro de registros duplicados do RINEX no RTK PPK/PPP + comando RTK DEDUP. Exige 2G-2b.

Na raiz do projeto (extraia o ZIP antes):  python aplicar_rtk_dedup.py --check | (sem argumento) | --reverter
Edita core/rtk_async.py (3 ancoras); traz core/rtk_dedup.py, tests/test_rtk_dedup.py e PENDENCIAS_VitaCAD.md.
Compila antes de gravar, .bak.rtk_dedup nunca sobrescrito, gravacao atomica com retorno ao estado anterior, log em aplicar_rtk_dedup.log.
Redundancia de seguranca: o pre-processamento esta em try/except; se falhar, o PPK/PPP roda com os arquivos originais, como antes.
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "rtk_dedup"
NEW_FILES = ['core/rtk_dedup.py', 'tests/test_rtk_dedup.py', 'PENDENCIAS_VitaCAD.md']
NEED = ("core/rtk_async.py", "core/rtk_proc_cmd.py", "core/rtk_tools_cmd.py")
EDITS = [('core/rtk_async.py', '"LACUNAS", "DEDUP")', 'ASYNC_SUBS = ("PPK", "PPP", "CONVERT", "LACUNAS")\n', 'ASYNC_SUBS = ("PPK", "PPP", "CONVERT", "LACUNAS", "DEDUP")\n'), ('core/rtk_async.py', 'preprocess_args', '            from core import rtk_proc_cmd as M\n            M.run_cmd(proxy, sub, args, run)\n', '            from core import rtk_proc_cmd as M\n            try:                                    # Fase B: remove registros repetidos do RINEX (dedup=off desliga)\n                from core import rtk_dedup as DD\n                args = DD.preprocess_args(sub, args, proxy.cli.log)\n            except Exception as exc:                # noqa: BLE001\n                proxy.cli.log("dedup indisponivel (%s); usando os arquivos originais." % exc)\n            M.run_cmd(proxy, sub, args, run)\n'), ('core/rtk_async.py', '"DEDUP": dedup', '    return {"CONVERT": convert, "PPK": proc("PPK"), "PPP": proc("PPP"), "LACUNAS": gaps}\n', '    def dedup(proxy, args, run):\n        from core import rtk_dedup as DD\n        if not args:\n            proxy.cli.log("Uso: RTK DEDUP <arquivo RINEX obs> [saida.obs]")\n            return\n        for ln in DD.dedup_command(args[0].strip(\'"\'), args[1].strip(\'"\') if len(args) > 1 else None):\n            proxy.cli.log(ln)\n    return {"CONVERT": convert, "PPK": proc("PPK"), "PPP": proc("PPP"), "LACUNAS": gaps, "DEDUP": dedup}\n')]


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
    for rel in NEED:
        if not os.path.isfile(_p(rel)):
            log("ERRO: falta %s (aplique antes a 2G-1, 2G-2 e 2G-2b)" % rel)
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
            log("ERRO: ancora aparece %d vez(es) em %s (esperava 1; arquivo diferente do previsto)" % (work.count(old), rel))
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
