"""Tabelas obrigatorias do DXF R2000 (AC1015) para o AutoCAD real.

O AutoCAD descarta um R2000 sem todas as tabelas de simbolos ("Missing SymbolTable:VIEW"). `core/dxf2000.py` e `core/dxf_native.py` gravavam
LTYPE, LAYER, STYLE, DIMSTYLE e BLOCK_RECORD (e APPID, desde o D3), mas nao VPORT, VIEW e UCS. Este modulo pos-processa o TEXTO final: acrescenta o que
falta (VPORT *ACTIVE centrada no desenho, VIEW e UCS vazias, DIMSTYLE STANDARD, LTYPE ByBlock/ByLayer, APPID com todo `1001` usado), ordena as tabelas como o AutoCAD,
atribui handles novos sem colisao e eleva $HANDSEED se preciso. Em qualquer falha devolve o texto original.
"""
from __future__ import annotations
import sys
import traceback

CANON = ["VPORT", "LTYPE", "LAYER", "STYLE", "VIEW", "UCS", "APPID", "DIMSTYLE", "BLOCK_RECORD"]


def _pairs(text):
    nl = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(nl)
    tail = lines[-1] == ""
    body = lines[:-1] if tail else lines
    if len(body) % 2:
        return None, nl, tail
    return [[body[i], body[i + 1]] for i in range(0, len(body), 2)], nl, tail


def _join(pairs, nl, tail):
    return nl.join(x for p in pairs for x in p) + (nl if tail else "")


def _k(p):
    return p[0].strip(), p[1].strip()


def _hex(v):
    try:
        return int(v.strip(), 16)
    except ValueError:
        return None


def _handles(ps):
    out = []
    for i, p in enumerate(ps):
        if _k(p)[0] in ("5", "105") and not (i and _k(ps[i - 1]) == ("9", "$HANDSEED")):
            h = _hex(p[1])
            if h is not None:
                out.append(h)
    return out


def _bounds(ps):
    s = next((i for i in range(len(ps) - 1) if _k(ps[i]) == ("0", "SECTION") and _k(ps[i + 1]) == ("2", "ENTITIES")), None)
    if s is None:
        return None
    xs, ys = [], []
    for i in range(s + 2, len(ps) - 1):
        c, v = _k(ps[i])
        if c == "0" and v == "ENDSEC":
            break
        if c == "10" and _k(ps[i + 1])[0] == "20":
            try:
                xs.append(float(v))
                ys.append(float(_k(ps[i + 1])[1]))
            except ValueError:
                pass
    if not xs:
        return None
    return min(xs), min(ys), max(xs), max(ys)


def _vport(h, bounds):
    cx, cy, ht = 0.0, 0.0, 100.0
    if bounds:
        x0, y0, x1, y1 = bounds
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        ht = max(y1 - y0, (x1 - x0) / 1.5, 1.0) * 1.15
    rec = [("0", "VPORT"), ("5", h), ("100", "AcDbSymbolTableRecord"), ("100", "AcDbViewportTableRecord"), ("2", "*ACTIVE"), ("70", "0"),
           ("10", "0.0"), ("20", "0.0"), ("11", "1.0"), ("21", "1.0"), ("12", "%.6f" % cx), ("22", "%.6f" % cy),
           ("13", "0.0"), ("23", "0.0"), ("14", "0.5"), ("24", "0.5"), ("15", "0.5"), ("25", "0.5"),
           ("16", "0.0"), ("26", "0.0"), ("36", "1.0"), ("17", "0.0"), ("27", "0.0"), ("37", "0.0"),
           ("40", "%.6f" % ht), ("41", "1.5"), ("42", "50.0"), ("43", "0.0"), ("44", "0.0"), ("50", "0.0"), ("51", "0.0"),
           ("71", "0"), ("72", "1000"), ("73", "1"), ("74", "3"), ("75", "0"), ("76", "0"), ("77", "0"), ("78", "0")]
    return [list(p) for p in rec]


def _table(name, th, count, records=()):
    out = [["0", "TABLE"], ["2", name], ["5", th], ["100", "AcDbSymbolTable"], ["70", str(count)]]
    for r in records:
        out += [list(p) for p in r]
    out.append(["0", "ENDTAB"])
    return out


def _ltype(h, name):
    return [list(p) for p in [("0", "LTYPE"), ("5", h), ("100", "AcDbSymbolTableRecord"), ("100", "AcDbLinetypeTableRecord"), ("2", name),
                              ("70", "0"), ("3", ""), ("72", "65"), ("73", "0"), ("40", "0.0")]]


def _appid(h, name):
    return [list(p) for p in [("0", "APPID"), ("5", h), ("100", "AcDbSymbolTableRecord"), ("100", "AcDbRegAppTableRecord"), ("2", name), ("70", "0")]]


def _dimstyle_table(th, rh):
    rec = [("0", "DIMSTYLE"), ("105", rh), ("100", "AcDbSymbolTableRecord"), ("100", "AcDbDimStyleTableRecord"), ("2", "STANDARD"), ("70", "0"),
           ("40", "1.0"), ("41", "2.5"), ("42", "0.625"), ("43", "3.75"), ("44", "1.25"), ("45", "0.0"), ("46", "0.0"), ("47", "0.0"), ("48", "0.0"),
           ("140", "2.5"), ("141", "2.5"), ("142", "0.0"), ("143", "25.4"), ("144", "1.0"), ("145", "0.0"), ("146", "1.0"), ("147", "0.625"),
           ("71", "0"), ("72", "0"), ("73", "0"), ("74", "0"), ("75", "0"), ("76", "0"), ("77", "1"), ("78", "0"),
            # Terminadores (DAN, DCO, DBA, DOR) - campos 170-178 do DIMSTYLE
            ("170", "0"), ("171", "0"), ("171", "0"), ("171", "0"),
            ("172", "0"), ("172", "0"), ("172", "0"), ("172", "0"),
            ("173", "0"), ("173", "0"), ("173", "0"), ("173", "0"),
            ("174", "0"), ("174", "0"), ("174", "0"), ("174", "0"),
            ("175", "0"), ("175", "0"), ("175", "0"), ("175", "0"),
            ("176", "0"), ("176", "0"), ("176", "0"), ("176", "0"),
            ("177", "0"), ("177", "0"), ("177", "0"), ("177", "0"),
            ("178", "0"), ("178", "0"), ("178", "0"), ("178", "0")]
    return ([["0", "TABLE"], ["2", "DIMSTYLE"], ["5", th], ["100", "AcDbSymbolTable"], ["70", "1"], ["100", "AcDbDimStyleTable"], ["71", "1"]]
            + [list(p) for p in rec] + [["0", "ENDTAB"]])


def fix_r2000(text):
    """Completa as tabelas do DXF R2000/nativo. Idempotente."""
    ps, nl, tail = _pairs(text) if isinstance(text, str) else (None, "\n", False)
    if not ps or not any(_k(p) == ("1", "AC1015") for p in ps) or not any(_k(p)[1] == "AcDbSymbolTable" for p in ps):
        return text
    state = {"next": max(_handles(ps) + [0x100]) + 1}

    def newh():
        h = "%X" % state["next"]
        state["next"] += 1
        return h

    s = next((i for i in range(len(ps) - 1) if _k(ps[i]) == ("0", "SECTION") and _k(ps[i + 1]) == ("2", "TABLES")), None)
    if s is None:
        return text
    e = next((i for i in range(s + 2, len(ps)) if _k(ps[i]) == ("0", "ENDSEC")), None)
    if e is None:
        return text
    tables, order, i = {}, [], s + 2
    while i < e:
        if _k(ps[i]) != ("0", "TABLE") or _k(ps[i + 1])[0] != "2":
            return text
        j = next((x for x in range(i + 2, e) if _k(ps[x]) == ("0", "ENDTAB")), None)
        if j is None:
            return text
        name = _k(ps[i + 1])[1].upper()
        if name in tables:
            return text
        tables[name] = ps[i:j + 1]
        order.append(name)
        i = j + 1

    def names_in(tb, rec):
        out = []
        for x in range(len(tb)):
            if _k(tb[x]) == ("0", rec):
                for y in range(x + 1, len(tb)):
                    if _k(tb[y])[0] == "0":
                        break
                    if _k(tb[y])[0] == "2":
                        out.append(tb[y][1].strip())
                        break
        return out

    def set_count(tb, n):
        for x in range(2, len(tb)):
            if _k(tb[x])[0] == "0":
                break
            if _k(tb[x])[0] == "70":
                tb[x][1] = str(n)
                return

    used = []
    for p in ps:
        if _k(p)[0] == "1001" and _k(p)[1] not in used:
            used.append(_k(p)[1])
    if "LTYPE" in tables:
        tb = tables["LTYPE"]
        have = [n.upper() for n in names_in(tb, "LTYPE")]
        new = []
        if "BYBLOCK" not in have:
            new += _ltype(newh(), "ByBlock")
        if "BYLAYER" not in have:
            new += _ltype(newh(), "ByLayer")
        if new:
            at = next(x for x in range(2, len(tb)) if _k(tb[x])[0] == "0")
            tables["LTYPE"] = tb[:at] + new + tb[at:]
            set_count(tables["LTYPE"], len(have) + sum(1 for p in new if _k(p) == ("0", "LTYPE")))
    if "VPORT" not in tables:
        tables["VPORT"] = _table("VPORT", newh(), 1, [_vport(newh(), _bounds(ps))])
    for nm in ("VIEW", "UCS"):
        if nm not in tables:
            tables[nm] = _table(nm, newh(), 0)
    if "DIMSTYLE" not in tables:
        tables["DIMSTYLE"] = _dimstyle_table(newh(), newh())
    if "APPID" not in tables:
        want = ["ACAD"] + [u for u in used if u.upper() != "ACAD"]
        tables["APPID"] = _table("APPID", newh(), len(want), [_appid(newh(), n) for n in want])
    else:
        tb = tables["APPID"]
        have = names_in(tb, "APPID")
        miss = [u for u in used if u not in have]
        if miss:
            new = [p for n in miss for p in _appid(newh(), n)]
            tables["APPID"] = tb[:-1] + new + tb[-1:]
            set_count(tables["APPID"], len(have) + len(miss))
    final = [n for n in CANON if n in tables] + [n for n in order if n not in CANON]
    out = ps[:s + 2] + [p for n in final for p in tables[n]] + ps[e:]
    top = max(_handles(out) + [0])
    for x in range(len(out) - 1):
        if _k(out[x]) == ("9", "$HANDSEED") and _k(out[x + 1])[0] == "5":
            cur = _hex(out[x + 1][1])
            if cur is None or cur <= top:
                out[x + 1][1] = "%X" % (top + 1)
            break
    return _join(out, nl, tail)


def _safe(text):
    try:
        return fix_r2000(text)
    except Exception:
        sys.stderr.write(traceback.format_exc())
        return text


def install(report=None):
    """Embrulha dumps de core.dxf2000 e core.dxf_native. Idempotente."""
    rep = report if report is not None else []
    import importlib
    for name in ("core.dxf2000", "core.dxf_native"):
        try:
            M = importlib.import_module(name)
        except Exception as exc:
            rep.append("dxf_tables: %s indisponivel (%s)" % (name, exc))
            continue
        od = getattr(M, "dumps", None)
        if od is None or getattr(od, "_vc_tables", False):
            continue

        def dumps(*a, _o=od, **k):
            return _safe(_o(*a, **k))
        dumps._vc_tables = True
        M.dumps = dumps
        rep.append("ok: %s.dumps (tabelas R2000)" % name.split(".")[-1])
    return rep
