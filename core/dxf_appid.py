"""Registro de aplicativos (APPID) em DXF R12 para todo XDATA gravado (VITACAD_COGO, VITACAD...).

O AutoCAD recusa um DXF cujo grupo 1001 cite um aplicativo que nao esteja na tabela APPID
("Invalid application name in 1001 group"). Este modulo pos-processa o TEXTO final do DXF R12 (sem handles):
acrescenta as entradas que faltam a uma tabela APPID existente ou cria a tabela. DXF R2000/nativo ja a gravam.
"""
from __future__ import annotations
import sys
import traceback

_depth = [0]


def _pairs(text):
    nl = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(nl)
    tail = lines[-1] == ""
    body = lines[:-1] if tail else lines
    if len(body) % 2:
        return None, nl, tail
    return [[body[i], body[i + 1]] for i in range(0, len(body), 2)], nl, tail


def _join(pairs, nl, tail):
    flat = [x for p in pairs for x in p]
    return nl.join(flat) + (nl if tail else "")


def appids_used(text):
    ps, _, _ = _pairs(text)
    out = []
    for c, v in ps or []:
        if c.strip() == "1001" and v.strip() not in out:
            out.append(v.strip())
    return out


def ensure_appids(text):
    """Devolve o texto com todos os aplicativos citados em 1001 registrados na tabela APPID (R12)."""
    if not isinstance(text, str) or "1001" not in text or "AcDbSymbolTable" in text:
        return text
    ps, nl, tail = _pairs(text)
    if not ps:
        return text
    used = []
    for c, v in ps:
        if c.strip() == "1001" and v.strip() not in used:
            used.append(v.strip())
    if not used:
        return text
    key = lambda i: (ps[i][0].strip(), ps[i][1].strip())
    sec = next((i for i in range(len(ps) - 1) if key(i) == ("0", "SECTION") and key(i + 1) == ("2", "TABLES")), None)
    if sec is None:
        return text
    end_sec = next((i for i in range(sec + 2, len(ps)) if key(i) == ("0", "ENDSEC")), None)
    if end_sec is None:
        return text
    tbl = next((i for i in range(sec + 2, end_sec - 1) if key(i) == ("0", "TABLE") and key(i + 1) == ("2", "APPID")), None)
    if tbl is None:
        names = ["ACAD"] + [u for u in used if u != "ACAD"]
        new = [["0", "TABLE"], ["2", "APPID"], ["70", str(len(names))]]
        for n in names:
            new += [["0", "APPID"], ["2", n], ["70", "0"]]
        new.append(["0", "ENDTAB"])
        return _join(ps[:end_sec] + new + ps[end_sec:], nl, tail)
    end_tbl = next((i for i in range(tbl + 2, end_sec) if key(i) == ("0", "ENDTAB")), None)
    if end_tbl is None:
        return text
    have = [ps[i + 1][1].strip() for i in range(tbl + 2, end_tbl - 1) if key(i) == ("0", "APPID") and key(i + 1)[0] == "2"]
    missing = [u for u in used if u not in have]
    if not missing:
        return text
    new = []
    for n in missing:
        new += [["0", "APPID"], ["2", n], ["70", "0"]]
    out = ps[:end_tbl] + new + ps[end_tbl:]
    for i in range(tbl + 2, end_tbl):
        if key(i)[0] == "0":
            break
        if key(i)[0] == "70":
            out[i][1] = str(len(have) + len(missing))
            break
    return _join(out, nl, tail)


def _safe(fn, text):
    try:
        return fn(text)
    except Exception:
        sys.stderr.write(traceback.format_exc())
        return text


def _find(obj, *targets):
    """Mesmo criterio do cogo.find_attr: ignora sublinhados e caixa."""
    norm = lambda s: str(s).replace("_", "").lower()
    for t in targets:
        for n in dir(obj):
            if norm(n) == t:
                return n
    return None


def install(report=None):
    """Embrulha dxf.dumps (salvamento simples) e uid_ops.dumps_with_xdata (salvamento com UID). Idempotente."""
    rep = report if report is not None else []
    import importlib
    try:
        D = importlib.import_module("core.dxf")
    except Exception as exc:
        rep.append("dxf_appid: core.dxf indisponivel (%s)" % exc)
        return rep
    od = getattr(D, "dumps", None)
    if od is not None and not getattr(od, "_vc_appid", False):
        def dumps(*a, _o=od, **k):
            text = _o(*a, **k)
            return text if _depth[0] else _safe(ensure_appids, text)
        dumps._vc_appid = True
        D.dumps = dumps
        rep.append("ok: dxf.dumps (APPID)")
    U = None
    for name in ("core.uid_ops", "core.uidops"):
        try:
            U = importlib.import_module(name)
            break
        except Exception:
            continue
    n = _find(U, "dumpswithxdata") if U is not None else None
    ow = getattr(U, n, None) if n else None
    if ow is not None and not getattr(ow, "_vc_appid", False):
        def dumps_x(*a, _o=ow, **k):
            _depth[0] += 1
            try:
                text = _o(*a, **k)
            finally:
                _depth[0] -= 1
            return _safe(ensure_appids, text)
        dumps_x._vc_appid = True
        setattr(U, n, dumps_x)
        rep.append("ok: %s (APPID)" % n)
    elif ow is None:
        rep.append("dxf_appid: dumps_with_xdata nao encontrado (so o salvamento simples fica coberto)")
    return rep
