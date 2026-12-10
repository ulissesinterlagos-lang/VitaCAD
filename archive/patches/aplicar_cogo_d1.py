# -*- coding: utf-8 -*-
"""VitaCAD - patch cogo_d1 (v2): CogoPoints nativos (D1). v2: o --check acha os arquivos pelo nome REAL (com sublinhado) e corrige as
importacoes de SurveyPoint e Grip (model/cad_model_topo.py, model/cad_model_ext.py).

Na raiz do projeto (extraia o ZIP antes, sobrescrevendo ui/posimport.py e tests/test_pos_import.py):
    python aplicar_cogo_d1.py --check | (sem argumento) | --reverter
Edita main.py, core/propsinfo.py, core/cogo.py e ui/cogo_install.py (ancoras exatas, idempotente). Funciona tanto na primeira aplicacao
quanto sobre a v1 ja aplicada. Compila antes de gravar, .bak.cogo_d1 nunca sobrescrito, gravacao atomica, log em aplicar_cogo_d1.log.
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "cogo_d1"
NEW_FILES = ['core/cogo.py', 'ui/cogo_install.py', 'ui/posimport.py', 'tests/test_cogo.py', 'tests/test_pos_import.py', 'tests/test_cogo_props.py', 'tests/test_cogo_names.py']
EXPECT = ("model/cadmodeltopo.py", "model/cadmodelext.py", "model/cadmodel.py", "adapters/sceneadapter.py", "core/dxf.py", "core/propsinfo.py", "ui/propsboard.py")
EDITS = [('main.py', 'cogo_install.install(win)', '    win.show()\n', '    try:                                    # CogoPoints: pontos nativos (core/cogo.py, ui/cogo_install.py)\n        from ui import cogo_install\n        cogo_install.install(win)\n    except Exception as exc:                # noqa: BLE001\n        print("VitaCAD: CogoPoints indisponivel:", exc)\n    win.show()\n'), ('core/propsinfo.py', '("Número", str(num))', '    if not ref:\n        rows.append(("Referência da altura", "não informada"))\n', '    num, zo = g(p, "number"), g(p, "z_ortho")\n    if num is not None:\n        rows.insert(1, ("Número", str(num)))\n    if zo is not None:\n        rows.append(("Altitude ortométrica", fmt(zo)))\n    if not ref:\n        rows.append(("Referência da altura", "não informada"))\n'), ('core/cogo.py', 'def _real_sp_class(', 'def sp_class():\n    try:\n        from model.cadmodeltopo import SurveyPoint\n        return SurveyPoint\n', 'def _real_sp_class(model=None):\n    """Acha a classe SurveyPoint real (os modulos tem \'_\' no nome: model/cad_model_topo.py)."""\n    import importlib\n    import sys\n    if model is not None:\n        for rec in sp_dict(model).values():\n            if not getattr(rec, "cogo", False):\n                return type(rec)\n    for mod in ("model.cad_model_topo", "model.cadmodeltopo"):\n        try:\n            return importlib.import_module(mod).SurveyPoint\n        except Exception:                                       # noqa: BLE001\n            pass\n    for key, m in list(sys.modules.items()):\n        if norm(key).endswith("cadmodeltopo") and hasattr(m, "SurveyPoint"):\n            return m.SurveyPoint\n    raise ImportError("SurveyPoint")\n\n\ndef sp_class(model=None):\n    try:\n        return _real_sp_class(model)\n'), ('core/cogo.py', 'sp_class(model)', '    cls = sp_cls or sp_class()\n', '    cls = sp_cls or sp_class(model)\n'), ('ui/cogo_install.py', 'def _find_grip(', 'def _qt():\n', 'def _find_grip():\n    """Acha a classe Grip real (model/cad_model_ext.py)."""\n    import importlib\n    for mod in ("model.cad_model_ext", "model.cadmodelext"):\n        try:\n            return importlib.import_module(mod).Grip\n        except Exception:                                       # noqa: BLE001\n            pass\n    for key, m in list(sys.modules.items()):\n        if C.norm(key).endswith("cadmodelext") and hasattr(m, "Grip"):\n            return m.Grip\n    return None\n\n\ndef _qt():\n'), ('ui/cogo_install.py', 'grip_cls = _find_grip()', '                from model.cadmodelext import Grip as grip_cls\n', '                grip_cls = _find_grip()\n                if grip_cls is None:\n                    raise ImportError("Grip")\n')]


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


def _norm(n):
    return n.replace("_", "").lower()


def find_real(rel):
    """Acha o arquivo ignorando sublinhados e caixa (model/cadmodeltopo.py -> model/cad_model_topo.py)."""
    d, f = os.path.split(rel)
    if os.path.isfile(_p(rel)):
        return rel
    try:
        for cand in os.listdir(_p(d) if d else ROOT):
            if _norm(cand) == _norm(f):
                return (d + "/" + cand) if d else cand
    except OSError:
        pass
    return None


def plan():
    for rel in NEW_FILES:
        if not os.path.isfile(_p(rel)):
            log("ERRO: falta %s (extraia o ZIP na raiz do projeto)" % rel)
            return None, None, True
    for rel in EXPECT:
        real = find_real(rel)
        log(("ok: %s" % real) if real else ("aviso: nao achei %s (a instalacao resolve por nome normalizado em tempo de execucao)" % rel))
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
