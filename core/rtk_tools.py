# -*- coding: utf-8 -*-
"""VitaCAD - Onda 2G-1: integracao com o RTKLIB (RTKLIB-EX 2.5.x): configuracao, deteccao de formato e conversao para RINEX. Sem Qt.

O VitaCAD NAO traz o RTKLIB: voce informa a pasta onde esta o release (RTK SETUP <pasta>) e o programa chama o convbin/rnx2rtkp dela.
Esta etapa cobre: localizar os executaveis, ler do proprio convbin os formatos que o seu release suporta, detectar o formato de um
arquivo (extensao + assinatura binaria) e converter (UBX do F9P, Unicore do UM982, RTCM3, SBF, NovAtel, RT17...) para RINEX.
"""
from __future__ import annotations

import gzip
import json
import os
import re
import shutil
import subprocess
import zipfile

EXT_FORMAT = (("rtcm2", "rtcm2"), ("rtcm3", "rtcm3"), ("gps", "nov"), ("ubx", "ubx"), ("sbp", "sbp"), ("bin", "hemis"),
              ("stq", "stq"), ("jps", "javad"), ("bnx", "binex"), ("binex", "binex"), ("rt17", "rt17"), ("sbf", "sbf"),
              ("unc", "unicore"), ("rnx", "rinex"), ("obs", "rinex"), ("nav", "rinex"))
RINEX_SHORT = re.compile(r"^\d\d[onghlpc]$")                  # .21o, .21n ...
LABELS = {"rtcm2": "RTCM 2", "rtcm3": "RTCM 3", "nov": "NovAtel OEM/4/V/6/7, OEMStar", "ubx": "u-blox LEA-4T/5T/6T/7T/M8T/F9",
          "sbp": "Swift Navigation SBP", "hemis": "Hemisphere Eclipse/Crescent", "stq": "SkyTraq S1315F", "javad": "Javad GREIS",
          "nvs": "NVS NV08C BINR", "binex": "BINEX", "rt17": "Trimble RT17", "sbf": "Septentrio SBF",
          "unicore": "Unicore (binario)", "rinex": "RINEX"}
PROPRIETARY = {"t01": "Trimble", "t02": "Trimble", "t04": "Trimble", "m00": "Leica", "mdb": "Leica", "tps": "Topcon"}
COMPRESSED = (".gz", ".zip")
NAV_SUFFIX = ("obs", "nav", "gnav", "hnav", "qnav", "lnav", "cnav", "inav", "sbs")
WIN = os.name == "nt"


class RtkError(Exception):
    pass


def user_dir():
    try:
        from core.extensions import default_user_dir
        return default_user_dir()
    except Exception:                                   # noqa: BLE001
        return os.path.join(os.path.expanduser("~"), ".vitacad")


def config_path():
    return os.environ.get("VITACAD_RTK_CONFIG") or os.path.join(user_dir(), "rtklib.json")


def load_config(path=None):
    try:
        with open(path or config_path(), encoding="utf-8") as fh:
            d = json.load(fh)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def save_config(cfg, path=None):
    p = path or config_path()
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(cfg, fh, indent=1, ensure_ascii=False)
    os.replace(tmp, p)


def default_run(argv, timeout=900):
    kw = {"creationflags": 0x08000000} if WIN else {}
    p = subprocess.run(argv, capture_output=True, text=True, errors="replace", timeout=timeout, **kw)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


# ------------------------------------------------------------------ executaveis
def locate(bin_dir):
    """Procura convbin, rnx2rtkp, pos2kml e crx2rnx em <pasta>, <pasta>/bin. Devolve {nome: caminho|None}."""
    bin_dir = os.path.expanduser(str(bin_dir).strip().strip('"'))
    dirs = [bin_dir, os.path.join(bin_dir, "bin")]
    out = {}
    for name in ("convbin", "rnx2rtkp", "pos2kml", "crx2rnx"):
        out[name] = None
        for d in dirs:
            for cand in ([name + ".exe", name] if WIN else [name, name + ".exe"]):
                p = os.path.join(d, cand)
                if os.path.isfile(p):
                    out[name] = p
                    break
            if out[name]:
                break
    return out


def parse_formats(help_text):
    """Le do 'convbin -?' os formatos de '-r format' (linhas 'chave = descricao')."""
    fmts, on = {}, False
    for ln in help_text.splitlines():
        if "-r format" in ln:
            on = True
            continue
        if on and re.match(r"^\s*-\w", ln):
            break
        if on:
            m = re.match(r"^\s*(?:-r\s+format\s+)?(\w+)\s*=\s*(.+?)\s*$", ln)
            if m:
                fmts[m.group(1)] = m.group(2)
    return fmts


def probe(exes, run=default_run):
    """Roda convbin -? e rnx2rtkp --version. Devolve {'formats': {...}, 'version': str}."""
    info = {"formats": {}, "version": ""}
    if exes.get("convbin"):
        _rc, txt = run([exes["convbin"], "-?"], 30)
        info["formats"] = parse_formats(txt)
    if exes.get("rnx2rtkp"):
        _rc, txt = run([exes["rnx2rtkp"], "--version"], 30)
        info["version"] = next((x.strip() for x in txt.splitlines() if x.strip()), "")
    return info


# ------------------------------------------------------------------ deteccao de formato
def _sniff(head):
    t = head[:4096]
    if b"RINEX VERSION / TYPE" in t[:200]:
        return "rinex", "cabecalho RINEX"
    if t[:2] == b"\xb5\x62":
        return "ubx", "assinatura u-blox (B5 62)"
    if t[:2] == b"$@":
        return "sbf", "assinatura Septentrio SBF ($@)"
    if t[:3] == b"\xaa\x44\x12":
        return "nov", "assinatura NovAtel (AA 44 12)"
    if t[:3] == b"\xaa\x44\xb5":
        return "unicore", "assinatura Unicore (AA 44 B5) - provavel"
    if len(t) >= 3 and t[0] == 0xD3 and (t[1] & 0xFC) == 0:
        return "rtcm3", "assinatura RTCM 3 (D3) - provavel"
    if t[:1] == b"#" or t[:1] == b"$":
        return None, "arquivo em texto (ASCII): o convbin le so binario; grave o log binario do receptor"
    return None, "assinatura desconhecida"


def strip_compression(name):
    low = name.lower()
    for s in COMPRESSED:
        if low.endswith(s):
            return name[:-len(s)], s
    return name, ""


def detect_format(path, formats=None):
    """-> (formato|None, como, nota). `formats` (de parse_formats) restringe aos formatos que o seu convbin diz suportar."""
    base, comp = strip_compression(os.path.basename(path))
    ext = os.path.splitext(base)[1].lower().lstrip(".")
    fmt, how = None, ""
    for e, f in EXT_FORMAT:
        if ext == e:
            fmt, how = f, "extensao .%s" % ext
            break
    if fmt is None and RINEX_SHORT.match(ext):
        fmt, how = "rinex", "extensao .%s (RINEX 2)" % ext
    if fmt is None and ext in PROPRIETARY:
        return None, "extensao .%s" % ext, "formato proprietario %s: converta para RINEX com o software do fabricante e use RTK CONVERT no .obs" % PROPRIETARY[ext]
    if fmt is None and ext in ("crx", "d") or (fmt is None and re.match(r"^\d\dd$", ext)):
        return None, "extensao .%s" % ext, "RINEX compactado (Hatanaka): descompacte com o crx2rnx antes (RTK CONVERT faz isso se o crx2rnx estiver na pasta do RTKLIB)"
    if fmt is None and not comp and os.path.isfile(path):
        with open(path, "rb") as fh:
            fmt, how = _sniff(fh.read(4096))
        if fmt is None:
            return None, "", how
    if fmt is None:
        return None, "", "nao foi possivel identificar o formato; informe fmt=<formato> (RTK FORMATOS lista os validos)"
    note = ""
    if formats and fmt not in formats:
        note = "o seu convbin nao lista o formato '%s'; verifique a versao do RTKLIB (RTK INFO)" % fmt
    return fmt, how, note


# ------------------------------------------------------------------ conversao
OPT_KEYS = ("fmt", "ver", "freq", "ts", "te", "ti", "tr", "dir", "ro", "excluir", "hm")


def parse_options(tokens):
    o = {}
    for tok in tokens:
        if "=" not in tok:
            raise RtkError("opcao invalida (use chave=valor): %s" % tok)
        k, v = tok.split("=", 1)
        k, v = k.strip().lower(), v.strip().strip('"')
        if k not in OPT_KEYS:
            raise RtkError("opcao desconhecida: %s (validas: %s)" % (k, ", ".join(OPT_KEYS)))
        if k == "freq":
            if not v.isdigit() or not 1 <= int(v) <= 5:
                raise RtkError("freq deve ser um numero de 1 a 5")
            v = int(v)
        if k == "ver" and not re.match(r"^\d\.\d\d$", v):
            raise RtkError("ver deve ser como 3.04 ou 2.11")
        if k in ("ts", "te", "tr"):
            v = v.replace("_", " ")
            if not re.match(r"^\d{4}/\d{1,2}/\d{1,2} \d{1,2}:\d{2}:\d{2}$", v):
                raise RtkError("%s deve ser AAAA/MM/DD_hh:mm:ss (ex.: 2026/12/04_10:00:00)" % k)
        if k == "ti":
            try:
                float(v)
            except ValueError:
                raise RtkError("ti deve ser numero (segundos)")
        o[k] = v
    return o


def build_convbin_cmd(exe, src, fmt, out_dir, opts=None):
    o = opts or {}
    cmd = [exe, "-r", fmt, "-v", str(o.get("ver", "3.04")), "-od", "-os", "-oi", "-ot", "-ol", "-d", out_dir]
    if o.get("freq"):
        cmd += ["-f", str(o["freq"])]
    for key, flag in (("ts", "-ts"), ("te", "-te"), ("tr", "-tr")):
        if o.get(key):
            cmd += [flag] + o[key].split(" ")
    if o.get("ti"):
        cmd += ["-ti", str(o["ti"])]
    if o.get("excluir"):
        cmd += ["-y", o["excluir"]]
    if o.get("hm"):
        cmd += ["-hm", o["hm"]]
    if o.get("ro"):
        cmd += ["-ro", o["ro"]]
    return cmd + [src]


def _decompress(path, out_dir):
    base, comp = strip_compression(os.path.basename(path))
    if not comp:
        return path
    os.makedirs(out_dir, exist_ok=True)
    if comp == ".gz":
        dst = os.path.join(out_dir, base)
        with gzip.open(path, "rb") as a, open(dst, "wb") as b:
            shutil.copyfileobj(a, b)
        return dst
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if not n.endswith("/")]
        if not names:
            raise RtkError("o ZIP esta vazio: %s" % path)
        pick = next((n for n in names if detect_format(n)[0]), names[0])
        dst = os.path.join(out_dir, os.path.basename(pick))
        with z.open(pick) as a, open(dst, "wb") as b:
            shutil.copyfileobj(a, b)
        return dst


def convert(path, cfg=None, opts=None, run=default_run):
    """Converte `path` para RINEX. Devolve {'files': [(caminho, bytes)], 'format', 'cmd', 'log', 'notes'}."""
    cfg = cfg if cfg is not None else load_config()
    opts = dict(opts or {})
    exes = locate(cfg["bin_dir"]) if cfg.get("bin_dir") else {}
    if not exes.get("convbin"):
        raise RtkError("convbin nao encontrado: use RTK SETUP <pasta do RTKLIB> (a pasta que contem o convbin)")
    if not os.path.isfile(path):
        raise RtkError("arquivo nao encontrado: %s" % path)
    out_dir = opts.get("dir") or os.path.dirname(os.path.abspath(path))
    os.makedirs(out_dir, exist_ok=True)
    notes = []
    src = _decompress(path, out_dir)
    if src != path:
        notes.append("descompactado em %s" % src)
    info = probe(exes, run)
    fmt, how, note = detect_format(src, info["formats"])
    if opts.get("fmt"):
        fmt, how = opts["fmt"], "informado (fmt=)"
        note = "" if not info["formats"] or fmt in info["formats"] else "o seu convbin nao lista o formato '%s'" % fmt
    if fmt is None:
        raise RtkError(note or "formato nao identificado")
    if note:
        notes.append(note)
    if fmt == "rinex":
        raise RtkError("o arquivo ja e RINEX; nao precisa converter")
    if fmt == "rtcm3" and not opts.get("tr"):
        notes.append("RTCM3 nao traz a semana GPS: sem tr= o convbin usa a data de modificacao do arquivo (use tr=AAAA/MM/DD_hh:mm:ss se ela nao for a da gravacao)")
    cmd = build_convbin_cmd(exes["convbin"], src, fmt, out_dir, opts)
    stem = os.path.splitext(os.path.basename(src))[0]
    for s in NAV_SUFFIX:
        p = os.path.join(out_dir, "%s.%s" % (stem, s))
        if os.path.isfile(p):
            os.replace(p, p + ".bak")                   # nunca mistura com resultado antigo
    rc, text = run(cmd, 1800)
    files = []
    for s in NAV_SUFFIX:
        p = os.path.join(out_dir, "%s.%s" % (stem, s))
        if os.path.isfile(p) and os.path.getsize(p) > 0:
            files.append((p, os.path.getsize(p)))
    if not any(p.endswith(".obs") for p, _n in files):
        tail = " | ".join([x.strip() for x in text.splitlines() if x.strip()][-3:])
        raise RtkError("o convbin nao gerou o arquivo .obs (codigo %s). %s" % (rc, tail or "sem mensagem"))
    return {"files": files, "format": fmt, "how": how, "cmd": cmd, "log": text, "notes": notes, "out_dir": out_dir}
