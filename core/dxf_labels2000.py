"""Rotulos (TEXT) dos CogoPoints e $PDMODE/$PDSIZE no DXF R2000 e no nativo.

Complemento do `core/dxf_labels.py` (que cobre o R12): pos-processa o texto final do DXF R2000, acrescenta um TEXT por CogoPoint na camada TOPO_PONTOS_TXT
(registrada na tabela LAYER, com handle, dono = *Model_Space e o mesmo 390 das demais camadas) e grava $PDMODE/$PDSIZE se configurados com DXFPONTOS.
Usa a configuracao e a coleta de rotulos do dxf_labels (campos do COGOSTYLE, ALTURA, ROTULOS=ON/OFF). Ao abrir um DXF a remocao desses TEXT ja e feita
pelo gancho de `cogo.apply_dxf_points` instalado pelo dxf_labels. Em qualquer falha devolve o texto original.
"""
from __future__ import annotations
import sys
import traceback


def _DL():
    from core import dxf_labels
    return dxf_labels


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


def _section(ps, name):
    s = next((i for i in range(len(ps) - 1) if _k(ps[i]) == ("0", "SECTION") and _k(ps[i + 1]) == ("2", name)), None)
    if s is None:
        return None, None
    e = next((i for i in range(s + 2, len(ps)) if _k(ps[i]) == ("0", "ENDSEC")), None)
    return s, e


def _model_space_handle(ps):
    for i in range(len(ps)):
        if _k(ps[i]) == ("0", "BLOCK_RECORD"):
            j = i + 1
            h = nm = None
            while j < len(ps) and _k(ps[j])[0] != "0":
                if _k(ps[j])[0] == "5" and h is None:
                    h = ps[j][1].strip()
                if _k(ps[j])[0] == "2" and nm is None:
                    nm = ps[j][1].strip()
                j += 1
            if nm and nm.upper().replace("_", "") == "*MODELSPACE":
                return h
    return None


def _layer_table(ps):
    s, e = _section(ps, "TABLES")
    if s is None or e is None:
        return None
    t = next((i for i in range(s + 2, e - 1) if _k(ps[i]) == ("0", "TABLE") and _k(ps[i + 1]) == ("2", "LAYER")), None)
    if t is None:
        return None
    et = next((i for i in range(t + 2, e) if _k(ps[i]) == ("0", "ENDTAB")), None)
    return (t, et) if et is not None else None


def process_r2000(text, model, cfg=None):
    try:
        DL = _DL()
        cfg = cfg or DL.get_cfg()
        ps, nl, tail = _pairs(text) if isinstance(text, str) else (None, "\n", False)
        if not ps or not any(_k(p) == ("1", "AC1015") for p in ps):
            return text
        layer = DL.LAYER
        items = DL.collect(model, cfg) if cfg.get("rotulos") else []
        want_pd = cfg.get("pdmode") is not None or cfg.get("pdsize") is not None
        s_ent, e_ent = _section(ps, "ENTITIES")
        if s_ent is None or e_ent is None:
            return text
        if any(_k(ps[i]) == ("8", layer) for i in range(s_ent, e_ent)):
            items = []
        if not items and not want_pd:
            return text
        top = max(_handles(ps) + [0x100])
        state = {"next": top + 1}

        def newh():
            h = "%X" % state["next"]
            state["next"] += 1
            return h

        if items:
            owner = _model_space_handle(ps)
            lt = _layer_table(ps)
            if owner is None or lt is None:
                return text
            t, et = lt
            names = []
            plot = None
            for i in range(t + 2, et):
                if _k(ps[i]) == ("0", "LAYER"):
                    j = i + 1
                    while j < et and _k(ps[j])[0] != "0":
                        if _k(ps[j])[0] == "2":
                            names.append(ps[j][1].strip())
                        if _k(ps[j])[0] == "390" and plot is None:
                            plot = ps[j][1].strip()
                        j += 1
            ents = []
            for x, y, h, txt in items:
                ents += [["0", "TEXT"], ["5", newh()], ["330", owner], ["100", "AcDbEntity"], ["8", layer], ["100", "AcDbText"],
                         ["10", "%.6f" % x], ["20", "%.6f" % y], ["30", "0.000000"], ["40", "%.6f" % h], ["1", txt], ["50", "0.000000"],
                         ["7", "STANDARD"], ["100", "AcDbText"]]
            ps = ps[:e_ent] + ents + ps[e_ent:]
            if layer not in names:
                rec = [["0", "LAYER"], ["5", newh()], ["100", "AcDbSymbolTableRecord"], ["100", "AcDbLayerTableRecord"], ["2", layer],
                       ["70", "0"], ["62", "7"], ["6", "CONTINUOUS"]]
                if plot:
                    rec.append(["390", plot])
                ps = ps[:et] + rec + ps[et:]
                for i in range(t + 2, et):
                    if _k(ps[i])[0] == "0":
                        break
                    if _k(ps[i])[0] == "70":
                        ps[i][1] = str(len(names) + 1)
                        break
        if want_pd:
            s_h, e_h = _section(ps, "HEADER")
            if s_h is not None and e_h is not None:
                add = []
                # Tenta obter PDMODE/PDSIZE do estilo de ponto atual (se disponivel)
                pdmode = cfg.get("pdmode")
                pdsize = cfg.get("pdsize")
                try:
                    from core.point_style import get_pdmode_pdsize, load_library
                    lib = load_library()
                    current_style = lib.get(lib.current) if lib.current in lib.styles else None
                    if current_style:
                        spm, sps = get_pdmode_pdsize(current_style)
                        if spm is not None and pdmode is None:
                            pdmode = spm
                        if sps is not None and pdsize is None:
                            pdsize = sps
                except Exception:
                    pass
                for var, code, val in (("$PDMODE", "70", pdmode), ("$PDSIZE", "40", pdsize)):
                    if val is None:
                        continue
                    sval = str(int(val)) if var == "$PDMODE" else "%.6f" % float(val)
                    hit = next((i for i in range(s_h + 2, e_h - 1) if _k(ps[i]) == ("9", var)), None)
                    if hit is not None:
                        ps[hit + 1] = [code, sval]
                    else:
                        add += [["9", var], [code, sval]]
                ps = ps[:e_h] + add + ps[e_h:]
        mx = max(_handles(ps) + [0])
        for i in range(len(ps) - 1):
            if _k(ps[i]) == ("9", "$HANDSEED") and _k(ps[i + 1])[0] == "5":
                cur = _hex(ps[i + 1][1])
                if cur is None or cur <= mx:
                    ps[i + 1][1] = "%X" % (mx + 1)
                break
        return _join(ps, nl, tail)
    except Exception:
        sys.stderr.write(traceback.format_exc())
        return text


def install(report=None):
    """Embrulha dumps de core.dxf2000 e core.dxf_native (instalar DEPOIS do dxf_tables e do dxf_hatch). Idempotente."""
    rep = report if report is not None else []
    import importlib
    for name in ("core.dxf2000", "core.dxf_native"):
        try:
            M = importlib.import_module(name)
        except Exception as exc:
            rep.append("dxf_labels2000: %s indisponivel (%s)" % (name, exc))
            continue
        od = getattr(M, "dumps", None)
        if od is None or getattr(od, "_vc_labels2000", False):
            continue

        def dumps(model, *a, _o=od, **k):
            return process_r2000(_o(model, *a, **k), model)
        dumps._vc_labels2000 = True
        M.dumps = dumps
        rep.append("ok: %s.dumps (rotulos R2000)" % name.split(".")[-1])
    return rep
