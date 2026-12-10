"""Rotulos (TEXT) e simbolo dos CogoPoints no DXF R12.

O VitaCAD desenha o nome/cota do ponto so na tela; no DXF saia apenas o POINT (um pontinho no AutoCAD). Este modulo pos-processa o
texto final do DXF R12: acrescenta um TEXT por ponto (camada TOPO_PONTOS_TXT, com a camada registrada na tabela LAYER) e, se pedido,
grava $PDMODE/$PDSIZE no cabecalho. Ao abrir um DXF o gancho remove esses TEXT (o proprio ponto volta a desenhar o rotulo).
Comando: DXFPONTOS. Nao altera DXF R2000/nativo.
"""
from __future__ import annotations
import json
import os
import sys
import traceback

LAYER = "TOPO_PONTOS_TXT"
DEFAULTS = {"rotulos": True, "altura": 2.0, "pdmode": None, "pdsize": None}
_depth = [0]
_state = {"cfg": None}


def config_path():
    return os.path.join(os.path.expanduser("~"), ".vitacad", "dxf_pontos.json")


def get_cfg():
    if _state["cfg"] is None:
        cfg = dict(DEFAULTS)
        try:
            with open(config_path(), "r", encoding="utf-8") as fh:
                cfg.update({k: v for k, v in json.load(fh).items() if k in DEFAULTS})
        except (OSError, ValueError):
            pass
        _state["cfg"] = cfg
    return _state["cfg"]


def save_cfg():
    p = config_path()
    try:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(get_cfg(), fh, indent=1)
        return p
    except OSError:
        return None


def _cogo():
    from core import cogo
    return cogo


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


def _k(ps, i):
    return ps[i][0].strip(), ps[i][1].strip()


def label_text(cp, fields):
    parts = []
    for f in fields:
        if f == "numero" and cp.get("number"):
            parts.append(str(cp["number"]))
        elif f == "nome" and cp.get("name"):
            parts.append(str(cp["name"]))
        elif f == "cota" and cp.get("z") is not None:
            parts.append("%.3f" % float(cp["z"]))
        elif f == "desc" and cp.get("desc"):
            parts.append(str(cp["desc"]))
        elif f == "cod" and cp.get("code"):
            parts.append(str(cp["code"]))
    return " ".join(p for p in parts if p).replace("\r", " ").replace("\n", " ")


def collect(model, cfg=None):
    """[(x, y, altura, texto)] de cada CogoPoint, conforme o estilo de rotulos do COGOSTYLE."""
    cfg = cfg or get_cfg()
    C = _cogo()
    st = C.style(model)
    if str(st.get("labels", "auto")).lower() in ("nao", "no", "off", "false"):
        return []
    fields = [f for f in st.get("fields", ["nome", "cota"]) if f in ("numero", "nome", "cota", "desc", "cod")]
    h = float(cfg.get("altura") or 2.0)
    out = []
    for e in C.point_entities(model):
        cp = getattr(e, "cp", None) or {}
        txt = label_text(cp, fields)
        if txt:
            out.append((float(e.points[0][0]) + 0.5 * h, float(e.points[0][1]) + 0.5 * h, h, txt))
    return out


def text_records(items):
    recs = []
    for x, y, h, txt in items:
        recs += [["0", "TEXT"], ["8", LAYER], ["10", "%.6f" % x], ["20", "%.6f" % y], ["40", "%.6f" % h], ["1", txt], ["50", "0.0"]]
    return recs


def _section_end(ps, name):
    s = next((i for i in range(len(ps) - 1) if _k(ps, i) == ("0", "SECTION") and _k(ps, i + 1) == ("2", name)), None)
    if s is None:
        return None, None
    e = next((i for i in range(s + 2, len(ps)) if _k(ps, i) == ("0", "ENDSEC")), None)
    return s, e


def ensure_layer(ps, name=LAYER):
    s, e = _section_end(ps, "TABLES")
    if s is None or e is None:
        return ps
    t = next((i for i in range(s + 2, e - 1) if _k(ps, i) == ("0", "TABLE") and _k(ps, i + 1) == ("2", "LAYER")), None)
    rec = [["0", "LAYER"], ["2", name], ["70", "0"], ["62", "7"], ["6", "CONTINUOUS"]]
    if t is None:
        new = [["0", "TABLE"], ["2", "LAYER"], ["70", "1"]] + rec + [["0", "ENDTAB"]]
        return ps[:e] + new + ps[e:]
    et = next((i for i in range(t + 2, e) if _k(ps, i) == ("0", "ENDTAB")), None)
    if et is None:
        return ps
    have = [ps[i + 1][1].strip() for i in range(t + 2, et - 1) if _k(ps, i) == ("0", "LAYER") and _k(ps, i + 1)[0] == "2"]
    if name in have:
        return ps
    out = ps[:et] + rec + ps[et:]
    for i in range(t + 2, et):
        if _k(out, i)[0] == "0":
            break
        if _k(out, i)[0] == "70":
            out[i][1] = str(len(have) + 1)
            break
    return out


def set_header(ps, var, code, value):
    s, e = _section_end(ps, "HEADER")
    if s is None or e is None:
        return ps
    for i in range(s + 2, e - 1):
        if _k(ps, i) == ("9", var):
            ps[i + 1] = [str(code), str(value)]
            return ps
    return ps[:e] + [["9", var], [str(code), str(value)]] + ps[e:]


def process(text, model, cfg=None):
    """Pos-processa o texto de um DXF R12 (nunca levanta excecao: em falha devolve o original)."""
    try:
        cfg = cfg or get_cfg()
        if not isinstance(text, str) or "AcDbSymbolTable" in text:
            return text
        items = collect(model, cfg) if cfg.get("rotulos") else []
        want_pd = cfg.get("pdmode") is not None or cfg.get("pdsize") is not None
        if not items and not want_pd:
            return text
        ps, nl, tail = _pairs(text)
        if not ps:
            return text
        if items:
            ps = ensure_layer(ps)
            s, e = _section_end(ps, "ENTITIES")
            if s is None or e is None:
                return text
            ps = ps[:e] + text_records(items) + ps[e:]
        if cfg.get("pdmode") is not None:
            ps = set_header(ps, "$PDMODE", 70, int(cfg["pdmode"]))
        if cfg.get("pdsize") is not None:
            ps = set_header(ps, "$PDSIZE", 40, "%.6f" % float(cfg["pdsize"]))
        return _join(ps, nl, tail)
    except Exception:
        sys.stderr.write(traceback.format_exc())
        return text


def _find(obj, *targets):
    norm = lambda s: str(s).replace("_", "").lower()
    for t in targets:
        for n in dir(obj):
            if norm(n) == t:
                return n
    return None


def cleanup_on_import(model):
    """Remove os TEXT de rotulo (camada TOPO_PONTOS_TXT) que o proprio ponto ja desenha na tela."""
    ids = [i for i, e in list(model.entities.items()) if getattr(e, "layer", None) == LAYER and getattr(e, "kind", None) == "text"]
    if ids:
        model.erase(ids)
    return len(ids)


def install(report=None):
    """Embrulha dxf.dumps, uid_ops.dumps_with_xdata e cogo.apply_dxf_points. Instalar DEPOIS do dxf_appid."""
    rep = report if report is not None else []
    import importlib
    try:
        D = importlib.import_module("core.dxf")
    except Exception as exc:
        rep.append("dxf_labels: core.dxf indisponivel (%s)" % exc)
        return rep
    od = getattr(D, "dumps", None)
    if od is not None and not getattr(od, "_vc_labels", False):
        def dumps(model, *a, _o=od, **k):
            text = _o(model, *a, **k)
            return text if _depth[0] else process(text, model)
        dumps._vc_labels = True
        D.dumps = dumps
        rep.append("ok: dxf.dumps (rotulos)")
    U = None
    for name in ("core.uid_ops", "core.uidops"):
        try:
            U = importlib.import_module(name)
            break
        except Exception:
            continue
    n = _find(U, "dumpswithxdata") if U is not None else None
    ow = getattr(U, n, None) if n else None
    if ow is not None and not getattr(ow, "_vc_labels", False):
        def dumps_x(model, *a, _o=ow, **k):
            _depth[0] += 1
            try:
                text = _o(model, *a, **k)
            finally:
                _depth[0] -= 1
            return process(text, model)
        dumps_x._vc_labels = True
        setattr(U, n, dumps_x)
        rep.append("ok: %s (rotulos)" % n)
    try:
        C = _cogo()
        oa = getattr(C, "apply_dxf_points", None)
        if oa is not None and not getattr(oa, "_vc_labels", False):
            def apply_dxf_points(model, pts, _o=oa):
                n_ = _o(model, pts)
                if n_:
                    try:
                        cleanup_on_import(model)
                    except Exception:
                        sys.stderr.write(traceback.format_exc())
                return n_
            apply_dxf_points._vc_labels = True
            C.apply_dxf_points = apply_dxf_points
            rep.append("ok: cogo.apply_dxf_points (remove rotulos ao abrir)")
    except Exception:
        sys.stderr.write(traceback.format_exc())
    return rep


HELP = [
    "DXFPONTOS [STATUS] | ROTULOS=ON|OFF | ALTURA=<unid> | PDMODE=<0-4,32,64 somados|AUTO> | PDSIZE=<n|AUTO>",
    "  ROTULOS: grava um TEXT (nome/cota conforme COGOSTYLE campos=) por ponto no DXF R12, camada %s." % LAYER,
    "  ALTURA do texto em unidades do desenho (padrao 2.0). PDMODE/PDSIZE: simbolo do POINT no AutoCAD (ex.: PDMODE=35 PDSIZE=1.5).",
]


def run(args):
    cfg = get_cfg()
    if not args or args[0].upper() == "STATUS":
        return ["DXFPONTOS: rotulos=%s altura=%s pdmode=%s pdsize=%s camada=%s" % (
            "ON" if cfg["rotulos"] else "OFF", cfg["altura"], cfg["pdmode"] if cfg["pdmode"] is not None else "AUTO",
            cfg["pdsize"] if cfg["pdsize"] is not None else "AUTO", LAYER)] + HELP
    out = []
    for a in args:
        k, eq, v = a.partition("=")
        k, v = k.upper(), v.strip()
        try:
            if k == "ROTULOS" and eq:
                if v.upper() not in ("ON", "OFF", "SIM", "NAO"):
                    raise ValueError("ROTULOS deve ser ON ou OFF")
                cfg["rotulos"] = v.upper() in ("ON", "SIM")
            elif k == "ALTURA" and eq:
                h = float(v.replace(",", "."))
                if h <= 0:
                    raise ValueError("ALTURA deve ser positiva")
                cfg["altura"] = h
            elif k == "PDMODE" and eq:
                cfg["pdmode"] = None if v.upper() == "AUTO" else int(v)
            elif k == "PDSIZE" and eq:
                cfg["pdsize"] = None if v.upper() == "AUTO" else float(v.replace(",", "."))
            else:
                raise ValueError("opcao desconhecida: %s" % a)
        except ValueError as exc:
            return ["DXFPONTOS: %s" % exc] + HELP[:1]
    p = save_cfg()
    return ["DXFPONTOS: rotulos=%s altura=%s pdmode=%s pdsize=%s%s" % (
        "ON" if cfg["rotulos"] else "OFF", cfg["altura"], cfg["pdmode"] if cfg["pdmode"] is not None else "AUTO",
        cfg["pdsize"] if cfg["pdsize"] is not None else "AUTO", " (salvo em %s)" % p if p else "")]


def install_command(win):
    try:
        cm = win.commands
        if getattr(cm, "_dxfpontos_installed", False):
            return
        cm._dxfpontos_installed = True
        o_start = cm.start
        try:
            from core import space_rules as R
            R.ARG_COMMANDS.update({"DXFPONTOS"})
        except Exception:
            pass

        def start(token):
            from core import cogo_table as T
            parts = T.split_args(token)
            if not parts or parts[0].upper() != "DXFPONTOS":
                o_start(token)
                return
            try:
                lines = run(parts[1:])
            except Exception as exc:
                sys.stderr.write(traceback.format_exc())
                lines = ["DXFPONTOS: erro inesperado (%s: %s)" % (type(exc).__name__, exc)]
            cm.cancel(silent=True)
            for ln in lines:
                win.cli.log(ln)
        cm.start = start
    except Exception:
        sys.stderr.write(traceback.format_exc())
