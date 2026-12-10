"""HATCH valido para o AutoCAD no DXF R2000/nativo.

Os escritores (`_hatch` em core/dxf2000.py e core/dxf_native.py) gravam o contorno como lista de arestas, mas marcam o caminho com 92=2 (polilinha),
omitem o 330 de 97=1 e deixam um par 10/20 sobrando. O AutoCAD recusa: "Error: expected group code 72 ... in HATCH". Este modulo reescreve, no texto final,
cada HATCH com essa assinatura no formato AutoCAD (92=1, arestas com 72=1, 97=0, 75/76, dados do padrao, 47, 98 e semente). Idempotente; em falha devolve o
original. `check_hatches(texto)` valida a gramatica do HATCH e, instalado, soma esses achados ao DXFCHECK.
"""
from __future__ import annotations
import math
import sys
import traceback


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


def _f(v):
    return "%.6f" % float(v)


def _hatch_spans(ps):
    out, i = [], 0
    while i < len(ps):
        if _k(ps[i]) == ("0", "HATCH"):
            j = i + 1
            while j < len(ps) and _k(ps[j])[0] != "0":
                j += 1
            out.append((i, j))
            i = j
        else:
            i += 1
    return out


def _first(ent, code, default=None):
    for p in ent:
        if _k(p)[0] == code:
            return p[1].strip()
    return default


def _is_broken(ent):
    for n in range(len(ent) - 1):
        c, v = _k(ent[n])
        # 92 com bit 2 (polyline-based mal formado) ou 92=1 seguido de 72 (estrutura antiga invalida)
        if c == "92" and v.lstrip("-").isdigit():
            flag = int(v)
            if flag & 2 and _k(ent[n + 1])[0] != "72":
                return True
            if flag == 1 and _k(ent[n + 1])[0] != "93":
                return True
    return False


def _rebuild(ent):
    h, owner, layer = _first(ent, "5"), _first(ent, "330"), _first(ent, "8", "0")
    pattern = _first(ent, "2", "SOLID")
    solid = _first(ent, "70", "1") == "1"
    n93 = next(i for i, p in enumerate(ent) if _k(p)[0] == "93")
    n97 = next((i for i, p in enumerate(ent) if _k(p)[0] == "97"), len(ent))
    edges, cur = [], {}
    for p in ent[n93 + 1:n97]:
        c, v = _k(p)
        if c in ("10", "20", "11", "21"):
            cur[c] = float(v)
            if len(cur) == 4:
                edges.append((cur["10"], cur["20"], cur["11"], cur["21"]))
                cur = {}
    if not edges:
        return None
    angle = float(_first(ent[n97:], "52", "45.0") or 45.0)
    scale = float(_first(ent[n97:], "41", "1.0") or 1.0)
    xs = [e[0] for e in edges]
    ys = [e[1] for e in edges]
    cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
    out = [("0", "HATCH"), ("5", h), ("330", owner), ("100", "AcDbEntity"), ("8", layer), ("100", "AcDbHatch"),
           ("10", "0.0"), ("20", "0.0"), ("30", "0.0"), ("210", "0.0"), ("220", "0.0"), ("230", "1.0"),
           ("2", "SOLID" if solid else pattern), ("70", "1" if solid else "0"), ("71", "0"), ("91", "1"),
           ("92", "1"), ("93", str(len(edges)))]
    for x1, y1, x2, y2 in edges:
        out += [("72", "1"), ("10", _f(x1)), ("20", _f(y1)), ("11", _f(x2)), ("21", _f(y2))]
    out += [("97", "0"), ("75", "0"), ("76", "1")]
    if solid:
        out += [("52", "0.0"), ("41", "1.0"), ("77", "0"), ("78", "0")]
    else:
        a = math.radians(angle)
        out += [("52", _f(angle)), ("41", "1.0"), ("77", "0"), ("78", "1"), ("53", _f(angle)), ("43", "0.0"), ("44", "0.0"),
                ("45", _f(-scale * math.sin(a))), ("46", _f(scale * math.cos(a))), ("79", "0")]
    out += [("47", "1.0"), ("98", "1"), ("10", _f(cx)), ("20", _f(cy))]
    return [list(p) for p in out if p[1] is not None]


def fix_hatches(text):
    ps, nl, tail = _pairs(text) if isinstance(text, str) else (None, "\n", False)
    if not ps or "HATCH" not in text:
        return text
    spans = [(a, b) for a, b in _hatch_spans(ps) if _is_broken(ps[a:b])]
    if not spans:
        return text
    out, last = [], 0
    for a, b in spans:
        new = _rebuild(ps[a:b])
        out += ps[last:a] + (new if new else ps[a:b])
        last = b
    out += ps[last:]
    return _join(out, nl, tail)


def check_hatches(text):
    """[(gravidade, linha, mensagem)] para HATCH fora da gramatica que o AutoCAD le.
    Aceita dois formatos validos:
    - Edge-based: 92=1, 72=1, 93=n_edges, edges(10/20/11/21), 97=0, 75, 76, (47), 98, seed
    - Polyline-based: 92=1, 93=n_vertices, 72=1, 73=0, vertices(10/20), 97=n, 330..., 75, 76, (47/52...), 98, seed
    """
    ps, _, _ = _pairs(text) if isinstance(text, str) else (None, "\n", False)
    res = []
    if not ps:
        return res
    for a, b in _hatch_spans(ps):
        ent = ps[a:b]
        line = 2 * a + 1
        codes = [_k(p)[0] for p in ent]
        if "92" not in codes:
            res.append(("ERRO", line, "HATCH sem caminho de contorno (92)"))
            continue
        n = codes.index("92")
        flag = int(_k(ent[n])[1]) if _k(ent[n])[1].lstrip("-").isdigit() else 0
        # Verifica se e edge-based (93 logo apos 92) ou polyline-based (72/73 logo apos 93)
        if n + 1 < len(codes):
            next_code = codes[n + 1]
            if next_code == "93":
                # Edge-based: 92, 93, [72=1, 10/20/11/21] * n, 97=0
                if "97" not in codes:
                    res.append(("ERRO", line, "HATCH sem 97 (objetos de origem do contorno)"))
                else:
                    k = codes.index("97")
                    cnt = int(_k(ent[k])[1]) if _k(ent[k])[1].isdigit() else 0
                    if cnt != 0:
                        res.append(("ERRO", line, "HATCH edge-based 97=%d (deve ser 0)" % cnt))
            elif next_code == "72":
                # Polyline-based: 92, 72, 93, 73, vertices, 97=n, 330...
                if "93" not in codes:
                    res.append(("ERRO", line, "HATCH polyline-based sem 93 (num vertices)"))
                if "72" not in codes or "73" not in codes:
                    res.append(("ERRO", line, "HATCH polyline-based sem 72/73"))
                if "97" not in codes:
                    res.append(("ERRO", line, "HATCH sem 97 (objetos de origem do contorno)"))
                else:
                    k = codes.index("97")
                    cnt = int(_k(ent[k])[1]) if _k(ent[k])[1].isdigit() else 0
                    if codes[k + 1:k + 1 + cnt] != ["330"] * cnt:
                        res.append(("ERRO", 2 * (a + k) + 1, "HATCH: 97=%d exige %d grupo(s) 330 logo depois" % (cnt, cnt)))
            else:
                res.append(("ERRO", 2 * (a + n + 1) + 1, "HATCH: apos 92=%d esperava 93 (edge) ou 72 (polyline), veio %s" % (flag, next_code)))
        # Verifica grupos obrigatorios apos 97
        if "97" in codes:
            k = codes.index("97")
            for need in ("75", "76", "98"):
                if need not in codes[k:]:
                    res.append(("ERRO", line, "HATCH sem o grupo %s" % need))
    return res


def _safe(text):
    try:
        return fix_hatches(text)
    except Exception:
        sys.stderr.write(traceback.format_exc())
        return text


def install(report=None):
    """Embrulha dumps de core.dxf2000 e core.dxf_native e acrescenta a regra de HATCH ao DXFCHECK. Idempotente."""
    rep = report if report is not None else []
    import importlib
    for name in ("core.dxf2000", "core.dxf_native"):
        try:
            M = importlib.import_module(name)
        except Exception as exc:
            rep.append("dxf_hatch: %s indisponivel (%s)" % (name, exc))
            continue
        od = getattr(M, "dumps", None)
        if od is None or getattr(od, "_vc_hatch", False):
            continue

        def dumps(*a, _o=od, **k):
            return _safe(_o(*a, **k))
        dumps._vc_hatch = True
        M.dumps = dumps
        rep.append("ok: %s.dumps (HATCH)" % name.split(".")[-1])
    try:
        K = importlib.import_module("core.dxf_check")
        oc = getattr(K, "check_text", None)
        if oc is not None and not getattr(oc, "_vc_hatch", False):
            def check_text(text, _o=oc):
                res = list(_o(text))
                try:
                    res += check_hatches(text)
                except Exception:
                    sys.stderr.write(traceback.format_exc())
                return res
            check_text._vc_hatch = True
            K.check_text = check_text
            rep.append("ok: dxf_check.check_text (HATCH)")
    except Exception:
        pass
    return rep
