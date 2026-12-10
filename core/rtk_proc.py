# -*- coding: utf-8 -*-
"""VitaCAD - Onda 2G-2: PPK/PPP com o rnx2rtkp (RTKLIB-EX/demo5) + diagnosticos compactos. Sem Qt. Exige a 2G-1 (core/rtk_tools.py).

Usa os SEUS arquivos .conf (f9p_ppk.conf, f9p_ppp_kin.conf...) como modelo: o VitaCAD nao os altera; gera uma copia por execucao,
com so o que voce pediu mudado (modo, base, mascara, sistemas, antena ATX, produtos precisos) e a saida forcada para lat/lon/altura
elipsoidal (o que a importacao e o hgeoHNOR vao usar). Cada execucao grava <saida>.pos, <saida>.conf e <saida>.log.txt.
Diagnosticos para colar em conversa quando nao se pode enviar o dado bruto: RESUMO (RINEX) e POSSTATS (.pos).
"""
from __future__ import annotations

import glob
import gzip
import math
import os
import re
import shutil

from core import rtk_tools as T

MODES = {"cinematico": "kinematic", "estatico": "static", "estatico-inicial": "static-start",
         "ppp-cin": "ppp-kine", "ppp-est": "ppp-static"}      # modos 'fixo' (exigem coordenada do rover) ficam para depois
PPK_MODES = ("cinematico", "estatico", "estatico-inicial")
PPP_MODES = ("ppp-cin", "ppp-est")
NAVSYS_BITS = {"G": 1, "S": 2, "R": 4, "E": 8, "J": 16, "C": 32, "I": 64}
FREQS = ("l1", "l1+l2", "l1+l2+l5")
KEY_SUMMARY = ("pos1-posmode", "pos1-frequency", "pos1-soltype", "pos1-elmask", "pos1-navsys", "pos1-ionoopt", "pos1-tropopt",
               "pos1-sateph", "pos2-armode", "pos2-gloarmode", "pos2-bdsarmode", "ant2-postype", "out-solformat", "out-height")
PATH_KEYS = ("file-satantfile", "file-rcvantfile", "file-dcbfile", "file-geoidfile", "file-ionofile", "file-eopfile", "file-blqfile", "file-staposfile")
PROD_PATTERNS = ("*.sp3", "*.SP3", "*.eph", "*.EPH", "*.clk", "*.CLK", "*.clk_30s", "*.CLK_30S")
Q_NAMES = {1: "fixa", 2: "flutuante", 3: "SBAS", 4: "DGPS", 5: "simples", 6: "PPP"}
_KV = re.compile(r"^(\s*)([\w\-]+)\s*=([^#\n]*)(#.*)?$")


# ------------------------------------------------------------------ arquivo .conf
def parse_conf(text):
    """-> lista de linhas: ('kv', chave, valor, comentario) ou ('raw', texto)."""
    out = []
    for ln in text.replace("\r\n", "\n").split("\n"):
        m = _KV.match(ln)
        out.append(("kv", m.group(2), m.group(3).strip(), (m.group(4) or "").strip()) if m else ("raw", ln))
    while out and out[-1] == ("raw", ""):
        out.pop()
    return out


def conf_dict(lines):
    return {x[1]: x[2] for x in lines if x[0] == "kv"}


def set_conf(lines, updates):
    done, out = set(), []
    for x in lines:
        if x[0] == "kv" and x[1] in updates:
            out.append(("kv", x[1], str(updates[x[1]]), x[3]))
            done.add(x[1])
        else:
            out.append(x)
    for k, v in updates.items():
        if k not in done:
            out.append(("kv", k, str(v), ""))
    return out


def render_conf(lines):
    rows = []
    for x in lines:
        if x[0] == "raw":
            rows.append(x[1])
        else:
            core = "%-18s =%s" % (x[1], x[2])
            rows.append(core + (" " * max(1, 24 - len(x[2])) + x[3] if x[3] else ""))
    return "\n".join(rows) + "\n"


def summarize_conf(text):
    """-> (lista de 'chave = valor', lista de avisos sobre caminhos que nao existem)."""
    d = conf_dict(parse_conf(text))
    rows = ["%s = %s" % (k, d[k]) for k in KEY_SUMMARY if k in d]
    warns = []
    for k in PATH_KEYS:
        v = d.get(k, "").strip()
        if v and not glob.glob(v):
            warns.append("%s aponta para um caminho que nao existe: %s" % (k, v))
    return rows, warns


def navsys_value(letters):
    letters = str(letters).upper().replace(",", "").replace("+", "")
    if not letters or any(c not in NAVSYS_BITS for c in letters):
        raise T.RtkError("sys= deve usar as letras G R E C J S I (ex.: GREC); recebido '%s'" % letters)
    return sum(NAVSYS_BITS[c] for c in set(letters))


# ------------------------------------------------------------------ opcoes
OPT_KEYS = ("modelo", "modo", "base", "basexyz", "hbase", "hrover", "el", "sys", "freq", "atx", "bia", "nav", "prod", "sateph",
            "iono", "trop", "ts", "te", "ti", "dir", "nome", "stat")


def _floats(v, n, what):
    try:
        x = [float(t) for t in v.split(",")]
    except ValueError:
        raise T.RtkError("%s: use numeros separados por virgula" % what)
    if len(x) != n:
        raise T.RtkError("%s deve ter %d valores separados por virgula (recebido %d)" % (what, n, len(x)))
    return x


def parse_options(tokens):
    o = {}
    for tok in tokens:
        if "=" not in tok:
            raise T.RtkError("opcao invalida (use chave=valor): %s" % tok)
        k, v = tok.split("=", 1)
        k, v = k.strip().lower(), v.strip().strip('"')
        if k not in OPT_KEYS:
            raise T.RtkError("opcao desconhecida: %s (validas: %s)" % (k, ", ".join(OPT_KEYS)))
        if k == "modo":
            if v.lower() not in MODES:
                raise T.RtkError("modo invalido: %s (use %s)" % (v, ", ".join(MODES)))
            v = v.lower()
        elif k == "base":
            lat, lon, h = _floats(v, 3, "base=lat,lon,h")
            if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                raise T.RtkError("base=lat,lon,h: latitude/longitude fora da faixa (graus decimais, ex.: -23.55,-46.63,760.12)")
            v = (lat, lon, h)
        elif k == "basexyz":
            v = tuple(_floats(v, 3, "basexyz=x,y,z"))
        elif k in ("hbase", "hrover", "el"):
            try:
                v = float(v)
            except ValueError:
                raise T.RtkError("%s deve ser numero" % k)
        elif k == "sys":
            navsys_value(v)
        elif k == "freq":
            if v.lower() not in FREQS:
                raise T.RtkError("freq invalida: %s (use %s)" % (v, ", ".join(FREQS)))
            v = v.lower()
        elif k in ("ts", "te"):
            v = v.replace("_", " ")
            if not re.match(r"^\d{4}/\d{1,2}/\d{1,2} \d{1,2}:\d{2}:\d{2}$", v):
                raise T.RtkError("%s deve ser AAAA/MM/DD_hh:mm:ss" % k)
        elif k == "ti":
            try:
                float(v)
            except ValueError:
                raise T.RtkError("ti deve ser numero (segundos)")
        elif k == "stat":
            v = v.lower() in ("1", "on", "sim", "s")
        o[k] = v
    return o


# ------------------------------------------------------------------ planejamento da execucao
def _find_models(bin_dir):
    return sorted(glob.glob(os.path.join(bin_dir, "*.conf")))


def list_models(bin_dir):
    out = []
    for p in _find_models(bin_dir):
        with open(p, encoding="utf-8", errors="replace") as fh:
            d = conf_dict(parse_conf(fh.read()))
        out.append((os.path.basename(p), d.get("pos1-posmode", "?"), d.get("pos1-frequency", "?"), d.get("pos1-navsys", "?"),
                    d.get("pos1-sateph", "?")))
    return out


def _model_path(bin_dir, kind, opts):
    if opts.get("modelo"):
        p = opts["modelo"] if os.path.isfile(opts["modelo"]) else os.path.join(bin_dir, opts["modelo"])
        if not os.path.isfile(p):
            raise T.RtkError("modelo nao encontrado: %s (RTK MODELOS lista os da pasta do RTKLIB)" % opts["modelo"])
        return p
    want = "ppp" if kind == "PPP" else "ppk"
    cands = [p for p in _find_models(bin_dir) if want in os.path.basename(p).lower() and "f9p" in os.path.basename(p).lower()] or \
            [p for p in _find_models(bin_dir) if want in os.path.basename(p).lower()]
    if not cands:
        raise T.RtkError("nao ha .conf '*%s*' em %s; use modelo=<arquivo.conf>" % (want, bin_dir))
    return cands[0]


def _sibling_nav(obs):
    stem = os.path.splitext(obs)[0]
    return [p for p in (stem + ".nav", stem + ".gnav", stem + ".hnav", stem + ".qnav", stem + ".lnav", stem + ".cnav", stem + ".inav")
            if os.path.isfile(p) and os.path.getsize(p) > 0]


def _products(folder, work):
    out = []
    for pat in PROD_PATTERNS:
        out += glob.glob(os.path.join(folder, pat))
    gz = glob.glob(os.path.join(folder, "*.gz"))
    for g in gz:
        inner = os.path.basename(g)[:-3]
        if re.search(r"\.(sp3|eph|clk)", inner, re.I):
            os.makedirs(work, exist_ok=True)
            dst = os.path.join(work, inner)
            if not os.path.isfile(dst):
                with gzip.open(g, "rb") as a, open(dst, "wb") as b:
                    shutil.copyfileobj(a, b)
            out.append(dst)
    return sorted(set(out))


def plan_run(kind, rover, base, cfg, opts, bin_dir=None):
    """kind: PPK|PPP. Devolve dict(argv, conf_text, conf_path, pos_path, log_path, notes, warns). Nao executa nada."""
    opts = dict(opts or {})
    notes, warns = [], []
    bin_dir = bin_dir or cfg.get("bin_dir")
    exes = T.locate(bin_dir) if bin_dir else {}
    if not exes.get("rnx2rtkp"):
        raise T.RtkError("rnx2rtkp nao encontrado: use RTK SETUP <pasta do RTKLIB>")
    if not os.path.isfile(rover):
        raise T.RtkError("arquivo do rover nao encontrado: %s" % rover)
    if kind == "PPK" and (not base or not os.path.isfile(base)):
        raise T.RtkError("PPK precisa do arquivo de observacao da base: RTK PPK <rover.obs> <base.obs> [opcoes]")
    modo = opts.get("modo") or ("cinematico" if kind == "PPK" else "ppp-cin")
    if modo not in (PPK_MODES if kind == "PPK" else PPP_MODES):
        raise T.RtkError("modo '%s' nao serve para %s (use %s)" % (modo, kind, ", ".join(PPK_MODES if kind == "PPK" else PPP_MODES)))
    model = _model_path(os.path.dirname(exes["rnx2rtkp"]), kind, opts)
    with open(model, encoding="utf-8", errors="replace") as fh:
        lines = parse_conf(fh.read())
    up = {"pos1-posmode": MODES[modo], "out-solformat": "llh", "out-timesys": "gpst", "out-timeform": "hms", "out-timendec": 3,
          "out-degform": "deg", "out-height": "ellipsoidal", "out-outhead": "on", "out-outopt": "on", "out-outvel": "off",
          "out-outstat": "residual" if opts.get("stat") else "off"}
    if opts.get("freq"):
        up["pos1-frequency"] = opts["freq"]
    if opts.get("el") is not None:
        up["pos1-elmask"] = opts["el"]
    if opts.get("sys"):
        up["pos1-navsys"] = navsys_value(opts["sys"])
    for k, key in (("sateph", "pos1-sateph"), ("iono", "pos1-ionoopt"), ("trop", "pos1-tropopt")):
        if opts.get(k):
            up[key] = opts[k]
    d0 = conf_dict(lines)
    if kind == "PPK":
        if opts.get("base"):
            la, lo, h = opts["base"]
            up.update({"ant2-postype": "llh", "ant2-pos1": la, "ant2-pos2": lo, "ant2-pos3": h})
        elif opts.get("basexyz"):
            x, y, z = opts["basexyz"]
            up.update({"ant2-postype": "xyz", "ant2-pos1": x, "ant2-pos2": y, "ant2-pos3": z})
        else:
            warns.append("sem base= nem basexyz=: a posicao da base vem do cabecalho do RINEX (aproximada, ate dezenas de metros). "
                         "O PPK sera preciso so em relacao a base; as coordenadas absolutas herdam esse erro")
        if opts.get("hbase") is not None:
            up["ant2-antdelu"] = opts["hbase"]
    if opts.get("hrover") is not None:
        up["ant1-antdelu"] = opts["hrover"]
    atx = opts.get("atx")
    if not atx:
        found = sorted(glob.glob(os.path.join(bin_dir, "*.atx")))
        atx = found[-1] if found else ""
    if atx:
        up["file-satantfile"] = atx
        notes.append("antenas: %s" % os.path.basename(atx))
    if opts.get("bia"):
        up["file-dcbfile"] = opts["bia"]
    elif kind == "PPP" and d0.get("file-dcbfile") and not glob.glob(d0["file-dcbfile"]):
        up["file-dcbfile"] = ""
        warns.append("o modelo apontava file-dcbfile para um caminho inexistente (%s); limpo nesta execucao. Use bia=<arquivo> para informar vieses" % d0["file-dcbfile"])
    out_dir = opts.get("dir") or os.path.dirname(os.path.abspath(rover))
    stem = opts.get("nome") or "%s_%s" % (os.path.splitext(os.path.basename(rover))[0], modo)
    pos_path, conf_path, log_path = (os.path.join(out_dir, stem + e) for e in (".pos", ".conf", ".log.txt"))
    navs = []
    if opts.get("nav"):
        navs = [p for p in re.split(r"[;|]", opts["nav"]) if p]
        for p in navs:
            if not os.path.isfile(p):
                raise T.RtkError("nav= nao encontrado: %s" % p)
    else:
        navs = _sibling_nav(rover) + (_sibling_nav(base) if base else [])
    if not navs:
        raise T.RtkError("nao achei arquivo de navegacao (.nav) ao lado do rover; gere com RTK CONVERT ou informe nav=<arquivo>")
    prods = []
    sateph = up.get("pos1-sateph", d0.get("pos1-sateph", "brdc"))
    if kind == "PPP" or sateph == "precise":
        if opts.get("prod"):
            prods = _products(opts["prod"], os.path.join(out_dir, "_produtos"))
        if sateph == "precise":
            if not any(re.search(r"\.(sp3|eph)", p, re.I) for p in prods):
                raise T.RtkError("PPP com orbitas precisas precisa de arquivos .sp3 (e de preferencia .clk): informe prod=<pasta> "
                                 "ou use sateph=brdc (muito menos preciso)")
            if not any(p.lower().endswith(("clk", "clk_30s")) for p in prods):
                warns.append("nenhum .clk nos produtos: o relogio dos satelites vira o do .sp3 (5 min); o PPP perde precisao")
    argv = [exes["rnx2rtkp"], "-k", conf_path, "-o", pos_path]
    if opts.get("ts"):
        argv += ["-ts"] + opts["ts"].split(" ")
    if opts.get("te"):
        argv += ["-te"] + opts["te"].split(" ")
    if opts.get("ti"):
        argv += ["-ti", str(opts["ti"])]
    argv += [rover] + ([base] if kind == "PPK" else []) + navs + prods
    return {"argv": argv, "conf_text": render_conf(set_conf(lines, up)), "conf_path": conf_path, "pos_path": pos_path,
            "log_path": log_path, "model": model, "notes": notes, "warns": warns, "kind": kind, "modo": modo, "out_dir": out_dir}


def execute(plan, run=T.default_run):
    os.makedirs(plan["out_dir"], exist_ok=True)
    with open(plan["conf_path"], "w", encoding="utf-8", newline="\n") as fh:
        fh.write(plan["conf_text"])
    if os.path.isfile(plan["pos_path"]):
        os.replace(plan["pos_path"], plan["pos_path"] + ".bak")
    rc, text = run(plan["argv"], 7200)
    ok = os.path.isfile(plan["pos_path"]) and any(ln.strip() and not ln.startswith("%") for ln in open(plan["pos_path"], encoding="utf-8", errors="replace"))
    st = pos_stats(plan["pos_path"]) if ok else None
    with open(plan["log_path"], "w", encoding="utf-8", newline="\n") as fh:
        fh.write("modelo: %s\ncomando: %s\ncodigo de saida: %s\n--- saida do rnx2rtkp ---\n%s\n" % (plan["model"], " ".join(plan["argv"]), rc, text))
        if st:
            fh.write("--- estatisticas ---\n" + "\n".join(stats_lines(st)) + "\n")
    if not ok:
        tail = " | ".join([x.strip() for x in text.splitlines() if x.strip()][-3:])
        raise T.RtkError("o rnx2rtkp nao gerou solucoes (codigo %s). %s (detalhes em %s)" % (rc, tail or "sem mensagem", plan["log_path"]))
    return {"stats": st, "rc": rc}


# ------------------------------------------------------------------ estatisticas do .pos
_DT = re.compile(r"^\d{4}/\d{2}/\d{2}$")


def read_pos(path):
    rows = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for ln in fh:
            if not ln.strip() or ln.startswith("%"):
                continue
            t = ln.split()
            try:
                if _DT.match(t[0]):
                    when, k = t[0] + " " + t[1], 2
                else:
                    when, k = "sem %s s" % t[1], 2
                lat, lon, h, q, ns = float(t[k]), float(t[k + 1]), float(t[k + 2]), int(t[k + 3]), int(t[k + 4])
                sd = [float(x) for x in t[k + 5:k + 11]]
                age, ratio = float(t[k + 11]), float(t[k + 12])
            except (ValueError, IndexError):
                continue
            rows.append({"t": when, "lat": lat, "lon": lon, "h": h, "q": q, "ns": ns, "sdn": sd[0], "sde": sd[1], "sdu": sd[2],
                         "age": age, "ratio": ratio})
    return rows


def _pct(v, p):
    v = sorted(v)
    if not v:
        return float("nan")
    k = (len(v) - 1) * p / 100.0
    a = int(math.floor(k))
    b = min(a + 1, len(v) - 1)
    return v[a] + (v[b] - v[a]) * (k - a)


def _sd(v):
    if len(v) < 2:
        return 0.0
    m = sum(v) / len(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def pos_stats(path):
    rows = read_pos(path)
    if not rows:
        raise T.RtkError("nenhuma solucao no arquivo: %s" % path)
    st = {"n": len(rows), "t0": rows[0]["t"], "t1": rows[-1]["t"], "q": {}}
    for r in rows:
        st["q"][r["q"]] = st["q"].get(r["q"], 0) + 1
    fx = [r for r in rows if r["q"] == 1]
    st["ratio"] = [_pct([r["ratio"] for r in rows], p) for p in (10, 50, 90)]
    st["ns"] = (min(r["ns"] for r in rows), _pct([r["ns"] for r in rows], 50), max(r["ns"] for r in rows))
    for k in ("sdn", "sde", "sdu"):
        st[k] = (_pct([r[k] for r in rows], 50), _pct([r[k] for r in rows], 95), max(r[k] for r in rows))
    st["age_max"] = max(r["age"] for r in rows)
    ref = fx or rows
    la0 = sum(r["lat"] for r in ref) / len(ref)
    lo0 = sum(r["lon"] for r in ref) / len(ref)
    h0 = sum(r["h"] for r in ref) / len(ref)
    mlat = 111132.92 - 559.82 * math.cos(2 * math.radians(la0))
    mlon = 111412.84 * math.cos(math.radians(la0))
    st["mean"] = (la0, lo0, h0, "fixas" if fx else "todas")
    st["scatter"] = (_sd([(r["lon"] - lo0) * mlon for r in ref]), _sd([(r["lat"] - la0) * mlat for r in ref]), _sd([r["h"] for r in ref]))
    return st


def stats_lines(st):
    n = st["n"]
    q = ", ".join("%s %d (%.1f%%)" % (Q_NAMES.get(k, "Q%d" % k), v, 100.0 * v / n) for k, v in sorted(st["q"].items()))
    return ["epocas: %d  de %s a %s" % (n, st["t0"], st["t1"]),
            "qualidade: %s" % q,
            "ratio (p10/mediana/p90): %.1f / %.1f / %.1f" % tuple(st["ratio"]),
            "satelites (min/mediana/max): %d / %.0f / %d" % st["ns"],
            "sd N (mediana/p95/max): %.4f / %.4f / %.4f m" % st["sdn"],
            "sd E (mediana/p95/max): %.4f / %.4f / %.4f m" % st["sde"],
            "sd U (mediana/p95/max): %.4f / %.4f / %.4f m" % st["sdu"],
            "idade maxima da correcao: %.1f s" % st["age_max"],
            "posicao media (%s): lat %.9f lon %.9f h %.4f m" % (st["mean"][3], st["mean"][0], st["mean"][1], st["mean"][2]),
            "dispersao E/N/U (%s): %.4f / %.4f / %.4f m" % (st["mean"][3], st["scatter"][0], st["scatter"][1], st["scatter"][2])]


# ------------------------------------------------------------------ resumo de RINEX
def ecef_to_geodetic(x, y, z):
    a, f = 6378137.0, 1 / 298.257222101                      # GRS80 (SIRGAS 2000) ~ WGS84 para esta finalidade
    e2 = f * (2 - f)
    lon = math.atan2(y, x)
    p = math.hypot(x, y)
    lat = math.atan2(z, p * (1 - e2))
    h = 0.0
    for _ in range(8):
        n = a / math.sqrt(1 - e2 * math.sin(lat) ** 2)
        h = p / math.cos(lat) - n if abs(math.cos(lat)) > 1e-9 else abs(z) / abs(math.sin(lat)) - n * (1 - e2)
        lat = math.atan2(z, p * (1 - e2 * n / (n + h)))
    return math.degrees(lat), math.degrees(lon), h


def rinex_summary(path):
    """Le o cabecalho e varre as epocas de um RINEX de observacao (2 ou 3). Devolve dict."""
    hdr, obs_types, sys_obs, epochs, first, last = {}, {}, {}, 0, None, None
    ver, cur_sys = 0.0, None
    nsat_sum, per_sys, cnt_sys = 0, {}, 0
    with open(path, encoding="utf-8", errors="replace") as fh:
        for ln in fh:
            lab = ln[60:].strip() if len(ln) > 60 else ""
            if lab == "END OF HEADER":
                break
            if lab == "RINEX VERSION / TYPE":
                ver = float(ln[:9])
                hdr["tipo"] = ln[20:21]
            elif lab == "MARKER NAME":
                hdr["marcador"] = ln[:60].strip()
            elif lab == "REC # / TYPE / VERS":
                hdr["receptor"] = ln[20:40].strip() + " " + ln[40:60].strip()
            elif lab == "ANT # / TYPE":
                hdr["antena"] = ln[20:40].strip()
            elif lab == "APPROX POSITION XYZ":
                hdr["xyz"] = tuple(float(v) for v in ln[:60].split()[:3])
            elif lab == "ANTENNA: DELTA H/E/N":
                hdr["hen"] = tuple(float(v) for v in ln[:60].split()[:3])
            elif lab == "INTERVAL":
                hdr["intervalo"] = float(ln[:10])
            elif lab == "TIME OF FIRST OBS":
                hdr["first"] = " ".join(ln[:43].split()[:6])
            elif lab == "TIME OF LAST OBS":
                hdr["last"] = " ".join(ln[:43].split()[:6])
            elif lab == "SYS / # / OBS TYPES":
                if ln[0] != " ":
                    cur_sys = ln[0]
                    sys_obs[cur_sys] = []
                sys_obs[cur_sys] += ln[7:60].split()
            elif lab == "# / TYPES OF OBSERV":
                obs_types.setdefault("v2", [])
                obs_types["v2"] += ln[6:60].split()
        for ln in fh:
            if ver >= 3:
                if ln.startswith(">"):
                    epochs += 1
                    p = ln[1:].split()
                    stamp = " ".join(p[:6])
                    first = first or stamp
                    last = stamp
                    nsat_sum += int(p[7]) if len(p) > 7 and p[7].isdigit() else 0
                elif ln[:1] in "GRECJIS" and len(ln) > 3 and ln[1:3].isdigit():
                    per_sys[ln[0]] = per_sys.get(ln[0], 0) + 1
            else:
                if re.match(r"^ \d\d [ \d]\d [ \d]\d [ \d]\d [ \d]\d", ln):
                    epochs += 1
                    p = ln.split()
                    stamp = "20%s %s %s %s %s %s" % tuple(p[:6]) if len(p) >= 6 else ""
                    first = first or stamp
                    last = stamp
    return {"ver": ver, "hdr": hdr, "sys_obs": sys_obs, "v2": obs_types.get("v2"), "epochs": epochs,
            "first": hdr.get("first") or first, "last": last or hdr.get("last"), "per_sys": per_sys}


def summary_lines(path):
    s = rinex_summary(path)
    h = s["hdr"]
    out = ["arquivo: %s  RINEX %.2f" % (os.path.basename(path), s["ver"]),
           "marcador: %s   receptor: %s   antena: %s" % (h.get("marcador") or "-", h.get("receptor") or "-", h.get("antena") or "-")]
    if h.get("hen"):
        out.append("altura da antena (H/E/N do cabecalho): %.4f / %.4f / %.4f m" % h["hen"])
    if h.get("xyz") and any(h["xyz"]):
        la, lo, hh = ecef_to_geodetic(*h["xyz"])
        out.append("posicao aproximada do cabecalho: lat %.6f lon %.6f h %.1f m" % (la, lo, hh))
    out.append("epocas: %d   intervalo: %s s   de %s a %s" % (s["epochs"], h.get("intervalo", "?"), s["first"], s["last"]))
    for sy, codes in sorted(s["sys_obs"].items()):
        ph = [c for c in codes if c.startswith("L")]
        cd = [c for c in codes if c.startswith("C")]
        sn = [c for c in codes if c.startswith("S")]
        avg = ("   media %.1f sat/epoca" % (s["per_sys"].get(sy, 0) / float(s["epochs"]))) if s["epochs"] and s["per_sys"] else ""
        out.append("  %s: fase %s | codigo %s | SNR %s%s" % (sy, " ".join(ph) or "-", " ".join(cd) or "-", "sim" if sn else "nao", avg))
    if s["v2"]:
        out.append("  tipos de observacao (RINEX 2): %s" % " ".join(s["v2"]))
    return out
