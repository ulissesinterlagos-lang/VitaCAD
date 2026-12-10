"""Correcao do HATCH solido no DXF R2000/nativo: AutoCAD 'expected group code 98'.

Causa (DXF Reference, HATCH): os grupos 52 (angulo), 41 (escala), 77 (duplo), 78 (numero de linhas do padrao) e os de definicao de linhas (79, 53, 43-46)
valem so para preenchimento por PADRAO (70 = 0). No preenchimento SOLIDO (70 = 1) o AutoCAD espera, depois de 75/76, direto 47 (tamanho do pixel) e 98 (sementes).
O pacote dxf_hatch gravava 52/41/77/78 tambem no solido. Este modulo pos-processa o TEXTO final: remove esses grupos dos HATCH solidos (entre 76 e 98) e garante o 47.
Idempotente; em qualquer falha devolve o texto original. Deve ser instalado DEPOIS de dxf_hatch/dxf_labels2000 (embrulho mais externo).
"""
from __future__ import annotations

import sys
import traceback

PATTERN_ONLY = {"52", "41", "77", "78", "79", "53", "43", "44", "45", "46"}


def _pairs(text):
    nl = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(nl)
    tail = bool(lines) and lines[-1] == ""
    body = lines[:-1] if tail else lines
    if len(body) % 2:
        return None, nl, tail
    return [(body[i].strip(), body[i + 1]) for i in range(0, len(body), 2)], nl, tail


def _join(ps, nl, tail):
    flat = [x for p in ps for x in p]
    return nl.join(flat) + (nl if tail else "")


def fix_solid(text):
    if not isinstance(text, str) or "HATCH" not in text or "AcDbSymbolTable" not in text and "AcDbHatch" not in text:
        return text
    ps, nl, tail = _pairs(text)
    if not ps:
        return text
    out, i, changed = [], 0, False
    while i < len(ps):
        if ps[i] == ("0", "HATCH") or (ps[i][0] == "0" and ps[i][1].strip() == "HATCH"):
            j = i + 1
            while j < len(ps) and ps[j][0] != "0":
                j += 1
            ent = ps[i:j]
            new = _fix_entity(ent)
            changed = changed or new != ent
            out.extend(new)
            i = j
        else:
            out.append(ps[i])
            i += 1
    return _join(out, nl, tail) if changed else text


def _fix_entity(ent):
    codes = [c for c, _ in ent]
    if "70" not in codes or ent[codes.index("70")][1].strip() != "1":
        return ent
    if "76" not in codes or "98" not in codes:
        return ent
    k76, k98 = codes.index("76"), len(codes) - 1 - codes[::-1].index("98")
    if k98 < k76:
        return ent
    mid = [p for p in ent[k76 + 1:k98] if p[0] not in PATTERN_ONLY]
    # Edge-based (92=1, 72=1): AutoCAD aceita 75,76,98 sem 47; 47 antes de 98
    # causa "expected group code 98". Nao adiciona nem mantem o 47 nesse caso.
    edge_based = ("92" in codes and "72" in codes and codes.index("92") < codes.index("72"))
    if edge_based:
        mid = [p for p in mid if p[0] != "47"]
    elif not any(c == "47" for c, _ in mid):
        mid.append(("47", "1.0"))
    return ent[:k76 + 1] + mid + ent[k98:]


def check_solid(text):
    """[(severidade, linha, msg)] para HATCH solido com grupos exclusivos de padrao."""
    res = []
    if not isinstance(text, str):
        return res
    lines = text.replace("\r\n", "\n").split("\n")
    i = 0
    while i + 1 < len(lines):
        if lines[i].strip() == "0" and lines[i + 1].strip() == "HATCH":
            j = i + 2
            ent = []
            while j + 1 < len(lines) and lines[j].strip() != "0":
                ent.append((lines[j].strip(), lines[j + 1].strip(), j + 1))
                j += 2
            d = {c: v for c, v, _ in ent}
            if d.get("70") == "1":
                for c, v, ln in ent:
                    if c in PATTERN_ONLY:
                        res.append(("ERRO", ln, "HATCH solido com grupo %s (so vale para padrao); AutoCAD acusa 'expected group code 98'" % c))
                        break
            i = j
        else:
            i += 1
    return res


def safe(text):
    try:
        return fix_solid(text)
    except Exception:
        sys.stderr.write(traceback.format_exc())
        return text


def install(report=None):
    rep = report if report is not None else []
    import importlib
    for name in ("core.dxf2000", "core.dxf_native"):
        try:
            M = importlib.import_module(name)
        except Exception as exc:
            rep.append("dxf_hatch2 %s indisponivel (%s)" % (name, exc))
            continue
        old = getattr(M, "dumps", None)
        if old is None or getattr(old, "_vc_hatch2", False):
            continue

        def dumps(*a, _o=old, **k):
            return safe(_o(*a, **k))
        dumps._vc_hatch2 = True
        M.dumps = dumps
        rep.append("ok %s.dumps HATCH solido" % name.split(".")[-1])
    try:
        K = importlib.import_module("core.dxf_check")
        oc = getattr(K, "check_text", None)
        if oc is not None and not getattr(oc, "_vc_hatch2", False):
            def check_text(text, _o=oc):
                res = list(_o(text))
                try:
                    res.extend(check_solid(text))
                except Exception:
                    sys.stderr.write(traceback.format_exc())
                return res
            check_text._vc_hatch2 = True
            K.check_text = check_text
            rep.append("ok dxf_check.check_text HATCH solido")
    except Exception:
        pass
    return rep
