# -*- coding: utf-8 -*-
"""VitaCAD - RTK Fase C: leitura de .pos do RTKLIB (LLH), filtros de qualidade, decimacao e UTM SIRGAS 2000. Logica pura, sem Qt.

Padrao: so solucoes fixas (Q=1) com ratio >= 3; se passarem de 'max' (2000) pontos, decimacao automatica por tempo.
Altura: elipsoidal (a do .pos), marcada em cada ponto (height_ref) para conversao posterior (hgeoHNOR).
UTM: serie de Kruger (Karney, 6a ordem) no elipsoide GRS80 (SIRGAS 2000); fuso automatico pela longitude mediana.
"""
from __future__ import annotations

import datetime as dt
import math
import os
import re
import statistics

QNAME = {1: "fixa", 2: "flutuante", 3: "SBAS", 4: "DGPS", 5: "single", 6: "PPP"}
A_GRS80, F_GRS80 = 6378137.0, 1 / 298.257222101
K0 = 0.9996


class PosError(Exception):
    pass


def _alpha(n):
    return [n / 2 - 2 * n**2 / 3 + 5 * n**3 / 16 + 41 * n**4 / 180 - 127 * n**5 / 288 + 7891 * n**6 / 37800,
            13 * n**2 / 48 - 3 * n**3 / 5 + 557 * n**4 / 1440 + 281 * n**5 / 630 - 1983433 * n**6 / 1935360,
            61 * n**3 / 240 - 103 * n**4 / 140 + 15061 * n**5 / 26880 + 167603 * n**6 / 181440,
            49561 * n**4 / 161280 - 179 * n**5 / 168 + 6601661 * n**6 / 7257600,
            34729 * n**5 / 80640 - 3418889 * n**6 / 1995840,
            212378941 * n**6 / 319334400]


def zone_for(lon):
    return int((lon + 180.0) // 6.0) % 60 + 1


def latlon_to_utm(lat, lon, zone=None, a=A_GRS80, f=F_GRS80):
    """(lat, lon) em graus -> (E, N, zona, hemisferio_sul)."""
    zone = zone or zone_for(lon)
    lam = math.radians(lon - ((zone - 1) * 6 - 180 + 3))
    phi = math.radians(lat)
    n = f / (2 - f)
    big_a = a / (1 + n) * (1 + n**2 / 4 + n**4 / 64 + n**6 / 256)
    c = 2 * math.sqrt(n) / (1 + n)
    t = math.sinh(math.atanh(math.sin(phi)) - c * math.atanh(c * math.sin(phi)))
    xi0 = math.atan2(t, math.cos(lam))
    eta0 = math.asinh(math.sin(lam) / math.hypot(t, math.cos(lam)))
    al = _alpha(n)
    xi = xi0 + sum(al[j - 1] * math.sin(2 * j * xi0) * math.cosh(2 * j * eta0) for j in range(1, 7))
    eta = eta0 + sum(al[j - 1] * math.cos(2 * j * xi0) * math.sinh(2 * j * eta0) for j in range(1, 7))
    south = lat < 0
    return 500000.0 + K0 * big_a * eta, (10000000.0 if south else 0.0) + K0 * big_a * xi, zone, south


def _tsec(date, clock):
    d = date.replace("-", "/")
    y, m, dd = (int(x) for x in d.split("/"))
    h, mi, s = clock.split(":")
    return (dt.datetime(y, m, dd, int(h), int(mi)) - dt.datetime(1970, 1, 1)).total_seconds() + float(s)


def _f(tok):
    try:
        return float(tok)
    except (TypeError, ValueError):
        return None


def parse_pos(path):
    """Le um .pos LLH do RTKLIB. Devolve (linhas, meta). Levanta PosError se o formato nao servir."""
    if not os.path.isfile(path):
        raise PosError("arquivo nao encontrado: %s" % path)
    rows, bad, header, tsys = [], 0, "", "GPST"
    with open(path, encoding="utf-8", errors="replace") as fh:
        for ln in fh:
            if ln.startswith("%"):
                low = ln.lower()
                if "latitude" in low or "x-ecef" in low or "e-baseline" in low:
                    header = ln
                m = re.match(r"^%\s+(GPST|UTC|JST|GLONASST|GST|BDT)\b", ln)
                if m:
                    tsys = m.group(1)
                continue
            tok = ln.split()
            if len(tok) < 10:
                if tok:
                    bad += 1
                continue
            if header:
                hl = header.lower()
                if "x-ecef" in hl:
                    raise PosError("o .pos esta em XYZ (ECEF); gere em LLH (out-solformat = llh)")
                if "e-baseline" in hl:
                    raise PosError("o .pos esta em ENU relativo; gere em LLH (out-solformat = llh)")
                if "latitude(d'" in hl or "latitude(dms" in hl:
                    raise PosError("o .pos esta em graus-minutos-segundos; gere em graus decimais (out-deg = deg)")
            try:
                r = {"time": tok[0] + " " + tok[1], "t": _tsec(tok[0], tok[1]), "lat": float(tok[2]), "lon": float(tok[3]), "h": float(tok[4]),
                     "q": int(tok[5]), "ns": int(tok[6]), "sdn": _f(tok[7]), "sde": _f(tok[8]), "sdu": _f(tok[9]),
                     "sdne": _f(tok[10]) if len(tok) > 10 else None, "sdeu": _f(tok[11]) if len(tok) > 11 else None,
                     "sdun": _f(tok[12]) if len(tok) > 12 else None, "age": _f(tok[13]) if len(tok) > 13 else None,
                     "ratio": _f(tok[14]) if len(tok) > 14 else None}
            except (ValueError, IndexError):
                bad += 1
                continue
            if not (-90 <= r["lat"] <= 90 and -180 <= r["lon"] <= 360):
                bad += 1
                continue
            rows.append(r)
    if not rows:
        raise PosError("nenhuma epoca valida no .pos (%d linhas ilegiveis)" % bad)
    return rows, {"bad": bad, "tsys": tsys, "file": os.path.basename(path)}


def select(rows, q=(1,), ratio=3.0, sdmax=None, step=None, maxpts=2000):
    qc = {}
    for r in rows:
        qc[r["q"]] = qc.get(r["q"], 0) + 1
    ok = []
    for r in rows:
        if r["q"] not in q:
            continue
        if r["q"] == 1 and ratio and r["ratio"] is not None and r["ratio"] < ratio:
            continue
        if sdmax is not None and r["sdn"] is not None and r["sde"] is not None and max(r["sdn"], r["sde"]) > sdmax:
            continue
        ok.append(r)
    info = {"qcount": qc, "passed": len(ok), "step": None, "capped": False}

    def thin(lst, s):
        out, last = [], None
        for r in lst:
            if last is None or r["t"] - last >= s - 1e-9:
                out.append(r)
                last = r["t"]
        return out
    if step:
        ok = thin(ok, step)
        info["step"] = step
    elif maxpts and len(ok) > maxpts and len(ok) > 1:
        span = ok[-1]["t"] - ok[0]["t"]
        s = max(0.5, math.ceil(span / maxpts * 2) / 2.0)
        out = thin(ok, s)
        while len(out) > maxpts:
            s += 0.5
            out = thin(ok, s)
        ok, info["step"], info["capped"] = out, s, True
    info["kept"] = len(ok)
    return ok, info


def next_index(existing, prefix):
    rx = re.compile("^" + re.escape(prefix) + r"(\d+)$")
    best = 0
    for n in existing:
        m = rx.match(str(n))
        if m:
            best = max(best, int(m.group(1)))
    return best + 1


def plan_points(rows, prefix, start, zone=None, source=""):
    """Converte para UTM e monta os atributos de cada ponto. Todos no mesmo fuso."""
    if zone is None:
        zone = zone_for(statistics.median(((r["lon"] + 180) % 360) - 180 for r in rows))
    out = []
    for i, r in enumerate(rows):
        lon = ((r["lon"] + 180) % 360) - 180
        e, n, z, south = latlon_to_utm(r["lat"], lon, zone)
        attrs = {"q": r["q"], "ratio": r["ratio"], "ns": r["ns"], "sd_n": r["sdn"], "sd_e": r["sde"], "sd_u": r["sdu"], "sd_ne": r["sdne"],
                 "sd_eu": r["sdeu"], "sd_un": r["sdun"], "age": r["age"], "time": r["time"], "lat": r["lat"], "lon": lon,
                 "height_ref": "elipsoidal", "source": source}
        out.append({"name": "%s%04d" % (prefix, start + i), "x": e, "y": n, "z": r["h"], "attrs": {k: v for k, v in attrs.items() if v is not None}})
    return out, zone, rows and rows[0]["lat"] < 0


def parse_options(tokens):
    o = {"q": (1,), "ratio": 3.0, "sdmax": None, "step": None, "maxpts": 2000, "prefix": "PPK", "zone": None, "traj": True, "labels": "auto", "test": False}
    for t in tokens:
        low = t.lower()
        if low in ("teste", "simular", "test"):
            o["test"] = True
            continue
        if "=" not in t:
            raise PosError("opcao desconhecida: %s" % t)
        k, v = low.split("=", 1)
        try:
            if k == "q":
                o["q"] = tuple(int(x) for x in v.split(",") if x)
                if not o["q"]:
                    raise ValueError
            elif k == "ratio":
                o["ratio"] = float(v)
            elif k == "sdmax":
                o["sdmax"] = float(v)
            elif k == "passo":
                o["step"] = float(v)
                if o["step"] <= 0:
                    raise ValueError
            elif k == "max":
                o["maxpts"] = int(v)
            elif k in ("prefixo", "prefix"):
                o["prefix"] = t.split("=", 1)[1]
                if not o["prefix"]:
                    raise ValueError
            elif k == "fuso":
                o["zone"] = int(v)
                if not 1 <= o["zone"] <= 60:
                    raise ValueError
            elif k == "traj":
                o["traj"] = v in ("sim", "s", "1", "on")
            elif k == "rotulos":
                if v not in ("auto", "sim", "nao"):
                    raise ValueError
                o["labels"] = v
            else:
                raise PosError("opcao desconhecida: %s" % k)
        except ValueError:
            raise PosError("valor invalido em %s" % t)
    return o
