"""Comando HGEOHNOR (altitude ortometrica/normal pelo modelo hgeoHNOR do IBGE) para CogoPoints."""
from __future__ import annotations
import os
import sys
import traceback
from core import cogo as C
from core import cogo_table as T
from core import hnor_grid as G

NAMES = {"HGEOHNOR"}
HELP = [
    "HGEOHNOR CARREGAR <pasta|arquivo> - le as grades hgeoHNOR do IBGE (fatores-conversao, incertezas, polig_*.txt) e guarda o caminho",
    "HGEOHNOR STATUS | DIAG - grades carregadas, regioes e pontos com cota ortometrica",
    "HGEOHNOR CONVERTER <E> <N> <h> [FUSO=23] [HEMI=S|N] [DATUM=SIRGAS2000]  ou  CONVERTER LL <lat> <lon> <h>",
    "HGEOHNOR APLICAR [SEL|filtro] [FUSO=] [HEMI=] [DATUM=] [SIMULAR] - grava z_ortho = cota(h) - fator nos CogoPoints (a cota nao muda)",
    "HGEOHNOR VALIDAR <csv> [TOL=0.05] [LOG=arquivo.csv] - compara com a planilha de residuos do IBGE",
    "HGEOHNOR LIMPAR - esquece as grades e o caminho guardado",
    "Convencao: " + G.CONVENTION + ". A cota do ponto (Z) e tratada como altura elipsoidal h (SIRGAS2000).",
]
_STATE = {"model": None}


def _split(args):
    plain, opts = [], {}
    for a in args:
        k, eq, v = a.partition("=")
        if eq and k.isalpha():
            opts[k.upper()] = v.strip("\"'")
        else:
            plain.append(a)
    return plain, opts


def _model():
    m = _STATE["model"]
    if m is None:
        spec = G.load_config()
        if not spec:
            raise G.HnorError("nenhuma grade carregada; use HGEOHNOR CARREGAR <pasta com os arquivos do IBGE>")
        m = _STATE["model"] = G.build(spec)
    return m


def _crs(win, opts):
    zone, south, datum = 23, True, "SIRGAS2000"
    try:
        cfg = getattr(win, "_basemap_cfg", None)
        if cfg is None:
            from core import basemaps
            cfg = basemaps.BasemapConfig()
        zone, south, datum = int(cfg.zone), bool(cfg.south), str(cfg.datum)
    except Exception:
        pass
    if "FUSO" in opts:
        zone = int(opts["FUSO"])
    if "HEMI" in opts:
        h = opts["HEMI"].upper()
        if h not in ("S", "N"):
            raise ValueError("HEMI deve ser S ou N")
        south = h == "S"
    if "DATUM" in opts:
        datum = opts["DATUM"].upper()
    if not 1 <= zone <= 60:
        raise ValueError("FUSO invalido: %d" % zone)
    return zone, south, datum


def _ll(e, n, crs):
    from model import coordsys
    return coordsys.utm_to_latlon(float(e), float(n), crs[0], crs[1], crs[2])


def _num(s):
    return float(str(s).replace(",", "."))


def cmd_carregar(win, args):
    if not args:
        spec = G.load_config()
        if not spec:
            return HELP[:1]
    else:
        p = args[0]
        folder = p if os.path.isdir(p) else os.path.dirname(os.path.abspath(p))
        if not os.path.isdir(folder):
            return ["HGEOHNOR CARREGAR: caminho nao encontrado: %s" % p]
        spec = G.discover(folder)
        if not spec:
            return ["HGEOHNOR CARREGAR: nenhuma grade '*_<REGIAO>_*fatores*.txt' em %s" % folder]
    m = G.build(spec)
    _STATE["model"] = m
    try:
        cfgp = G.save_config(spec)
    except OSError as exc:
        cfgp = "(nao gravou a configuracao: %s)" % exc
    out = ["hgeoHNOR: %d grade(s) carregada(s)." % len(m.regions)]
    for r in m.regions:
        g = r.grid
        lo = g.stats()
        out.append("  %s: %dx%d nos, passo %.4f, lon %.2f..%.2f lat %.2f..%.2f, fator %.3f..%.3f m%s%s" % (
            r.name, g.nx, g.ny, g.dlon, g.extent()[0], g.extent()[2], g.extent()[1], g.extent()[3], lo[0], lo[1],
            ", incertezas" if r.sigma else "", ", poligono (%d vertices)" % len(r.polygon) if r.polygon else ", grade padrao (fora dos poligonos)"))
    out.append("  config: %s" % cfgp)
    return out


def cmd_status(win, args):
    out = []
    try:
        m = _model()
    except G.HnorError as exc:
        return ["HGEOHNOR: %s" % exc]
    for r in m.regions:
        g = r.grid
        e = g.extent()
        out.append("grade %s: %dx%d, lon %.3f..%.3f lat %.3f..%.3f, %s, %s" % (
            r.name, g.nx, g.ny, e[0], e[2], e[1], e[3], "poligono" if r.polygon else "padrao", os.path.basename(g.path)))
    rs = T.rows(win.model)
    n = sum(1 for r in rs if r["z_ortho"] is not None)
    out.append("CogoPoints: %d ponto(s), %d com cota ortometrica." % (len(rs), n))
    out.append(G.CONVENTION)
    return out


def cmd_converter(win, args):
    plain, opts = _split(args)
    try:
        if plain and plain[0].upper() == "LL":
            lat, lon, h = (_num(x) for x in plain[1:4])
            where = "lat %.6f lon %.6f" % (lat, lon)
        else:
            e, n, h = (_num(x) for x in plain[:3])
            crs = _crs(win, opts)
            lat, lon = _ll(e, n, crs)
            where = "E %.3f N %.3f -> lat %.6f lon %.6f (fuso %d%s %s)" % (e, n, lat, lon, crs[0], "S" if crs[1] else "N", crs[2])
    except (ValueError, IndexError) as exc:
        return ["HGEOHNOR CONVERTER: %s" % (exc if isinstance(exc, ValueError) and "FUSO" in str(exc) else "informe E N h (ou LL lat lon h)"), HELP[2]]
    o = _model().ortho(h, lon, lat)
    s = "" if o["incerteza"] is None else "  incerteza do fator %.3f m" % o["incerteza"]
    return [where, "grade %s: fator %.3f m  h %.4f -> HN %.4f m%s" % (o["grade"], o["fator"], h, o["HN"], s)]


def cmd_aplicar(win, args):
    plain, opts = _split(args)
    simular = any(p.upper() == "SIMULAR" for p in plain)
    plain = [p for p in plain if p.upper() != "SIMULAR"]
    m = _model()
    crs = _crs(win, opts)
    rs = T.rows(win.model)
    if plain and plain[0].upper() == "SEL":
        from core import cogo_cmd as K
        sel = set(K._selected_points(win))
        rs = [r for r in rs if r["id"] in sel]
    elif plain:
        rs = T.filter_rows(rs, " ".join(plain))
    if not rs:
        return ["HGEOHNOR APLICAR: nenhum CogoPoint no alvo (sem argumentos aplica a todos; SEL = selecao; ou um filtro como CPLIST)."]
    plan, fora = [], []
    for r in rs:
        try:
            lat, lon = _ll(r["x"], r["y"], crs)
            o = m.ortho(r["z"], lon, lat)
            plan.append((r, o))
        except G.OutOfGrid as exc:
            fora.append("%s: %s" % (r["name"], exc))
    by = {}
    for r, o in plan:
        by[o["grade"]] = by.get(o["grade"], 0) + 1
    head = "hgeoHNOR (fuso %d%s, %s): %d ponto(s) com grade (%s), %d fora das grades." % (
        crs[0], "S" if crs[1] else "N", crs[2], len(plan), ", ".join("%s %d" % kv for kv in sorted(by.items())) or "-", len(fora))
    out = [head] + ["  fora: " + f for f in fora[:5]] + (["  ... mais %d" % (len(fora) - 5)] if len(fora) > 5 else [])
    if simular or not plan:
        return out + (["SIMULAR: nada foi gravado. Exemplos:"] + ["  %s h %.3f -> HN %.3f (fator %.3f, %s)" % (r["name"], r["z"], o["HN"], o["fator"], o["grade"]) for r, o in plan[:3]] if plan else [])
    cm = win.commands
    cm.push_undo()
    ok_n, msgs = 0, []
    for r, o in plan:
        ok, msg = T.edit_point(win.model, r["id"], z_ortho=round(o["HN"], 4))
        if ok:
            ok_n += 1
        else:
            msgs.append("  %s: %s" % (r["name"], msg))
    if not ok_n:
        getattr(cm, "pop_undo", lambda: None)()
        return out + msgs[:5] + ["HGEOHNOR APLICAR: nada alterado."]
    try:
        win.adapter.refresh([r["id"] for r, _ in plan])
    except Exception:
        pass
    return out + msgs[:5] + ["HGEOHNOR APLICAR: %d ponto(s) com cota ortometrica gravada (UNDO desfaz)." % ok_n]


def cmd_validar(win, args):
    plain, opts = _split(args)
    if not plain:
        return [HELP[4]]
    try:
        tol = float(opts.get("TOL", "0.05").replace(",", "."))
        rows = G.parse_validation_csv(plain[0])
    except (OSError, ValueError) as exc:
        return ["HGEOHNOR VALIDAR: %s" % exc]
    rep = G.validate(_model(), rows, tol)
    out = ["VALIDAR %s: %d estacao(oes); fora das grades: %d; por grade: %s" % (
        os.path.basename(plain[0]), rep["n"], rep["fora_grade"], ", ".join("%s %d" % kv for kv in sorted(rep["por_grade"].items())) or "-")]
    if "rms_fator" in rep:
        out.append("fator calculado - fator IBGE: RMS %.3f m, p95 %.3f m, max %.3f m; acima de %.3f m: %d de %d" % (
            rep["rms_fator"], rep["p95_fator"], rep["max_fator"], tol, rep["acima_tol"], rep["n_fator"]))
    if "rms_dHN" in rep:
        out.append("HN calculada - HN nivelada: media %.3f m, desvio %.3f m (inclui o residuo real do modelo)" % (rep["media_dHN"], rep["std_dHN"]))
    worst = sorted((r for r in rep["linhas"] if r.get("d_fator") is not None), key=lambda r: -abs(r["d_fator"]))[:3]
    out += ["  pior: %s (%s) dif. fator %+.3f m" % (r["id"], r.get("uf", ""), r["d_fator"]) for r in worst]
    if "LOG" in opts:
        import csv
        with open(opts["LOG"], "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.writer(fh, delimiter=";", lineterminator="\n")
            w.writerow(["id", "uf", "lat", "lon", "h", "HN_ibge", "fator_ibge", "grade", "fator_calc", "HN_calc", "d_fator", "d_HN", "incerteza"])
            for r in rep["linhas"]:
                f = lambda v: "" if v is None else ("%.4f" % v).replace(".", ",")
                w.writerow([r["id"], r.get("uf", ""), f(r["lat"]), f(r["lon"]), f(r["h"]), f(r.get("HN")), f(r.get("fator")), r.get("grade", r.get("erro", "")),
                            f(r.get("f_calc")), f(r.get("HN_calc")), f(r.get("d_fator")), f(r.get("d_HN")), f(r.get("incerteza"))])
        out.append("relatorio gravado em %s" % opts["LOG"])
    return out


def cmd_limpar(win, args):
    _STATE["model"] = None
    try:
        os.remove(G.config_path())
    except OSError:
        pass
    return ["hgeoHNOR: grades descarregadas e configuracao removida."]


SUBS = {"CARREGAR": cmd_carregar, "STATUS": cmd_status, "DIAG": cmd_status, "CONVERTER": cmd_converter, "APLICAR": cmd_aplicar,
        "VALIDAR": cmd_validar, "LIMPAR": cmd_limpar}


def run(win, args):
    if not args:
        return list(HELP)
    fn = SUBS.get(args[0].upper())
    if fn is None:
        return ["HGEOHNOR: subcomando invalido '%s'." % args[0]] + HELP[:6]
    try:
        return fn(win, args[1:])
    except G.HnorError as exc:
        return ["HGEOHNOR %s: %s" % (args[0].upper(), exc)]


def install(win):
    try:
        cm = win.commands
        if getattr(cm, "_hnor_cmd_installed", False):
            return
        cm._hnor_cmd_installed = True
        o_start = cm.start
        try:
            from core import space_rules as R
            R.ARG_COMMANDS.update(NAMES)
        except Exception:
            pass

        def start(token):
            parts = T.split_args(token)
            if not parts or parts[0].upper() not in NAMES:
                o_start(token)
                return
            try:
                lines = run(win, parts[1:])
            except Exception as exc:
                sys.stderr.write(traceback.format_exc())
                lines = ["HGEOHNOR: erro inesperado (%s: %s); veja o console." % (type(exc).__name__, exc)]
            cm.cancel(silent=True)
            for ln in lines:
                win.cli.log(ln)
        cm.start = start
    except Exception:
        sys.stderr.write(traceback.format_exc())
