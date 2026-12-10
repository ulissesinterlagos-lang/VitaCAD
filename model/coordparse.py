# -*- coding: utf-8 -*-
"""VitaCAD - leitura robusta de coordenadas em texto (memoriais PT-BR). Sem Qt.

Formatos reconhecidos
  UTM/planas : "N 7.930.078,62 m e E 510.000,00 m", "E=510000.00 N=7930078.62", "X 510.000,00 Y 7.930.078,62",
               "7.930.078,62 m N", "coordenadas 510000,00; 7930078,62" (ordem pela magnitude), "Norte/Este/Leste".
  Geograficas: 23°32'51,30" S / 46°38'10,20" W; S 23°32'51,3" W 46°38'10,2"; -23°32'51,3" -46°38'10,2";
               23 32 51,3 S 46 38 10,2 W; 23:32:51.3S; -23,5475 -46,6333; 23,5475° S 46,6333° W;
               Lat -23.5475 Lon -46.6333; latitude/longitude por extenso; Sul/Norte/Leste/Oeste/O/L/W.
Numeros: 7.930.078,62 | 7,930,078.62 | 7 930 078,62 | 7930078.62 | 7930078,62 (milhar ambiguo "510.000" em
coordenada plana = 510000).
Nada e inventado: hemisferio ausente em coordenada geografica dentro do Brasil e assumido (Sul/Oeste) COM AVISO;
geograficas sao convertidas para UTM no datum/fuso informados (ou detectados no texto / 1a coordenada).
"""
from __future__ import annotations

import math
import re

SEP_DEG = "\u00b0\u00ba\u02da"
APOS = "'\u2032\u2019\u00b4`"
QUOT = "\"\u2033\u201d"
MINUS = "-\u2212\u2013"
LET = "A-Za-z\u00c0-\u00ff"

_NUM = (r"(?:\d{1,3}(?:[.\u00a0\u202f ]\d{3})+(?:,\d+)?"
        r"|\d{1,3}(?:,\d{3})+(?:\.\d+)?"
        r"|\d+(?:[.,]\d+)?)")
_SIGNED = r"[" + MINUS + r"+]?\s?" + _NUM
_NOT_ANGLE = r"(?!\s*[" + SEP_DEG + APOS + QUOT + r"])"
_NOT_NEIGH = r"(?![\d" + r"])"


def parse_number(tok, prefer_thousands=True):
    """Converte numero PT-BR/EN para float. None se invalido.

    Ambiguidade 'a.bcd' / 'a,bcd' (1-3 digitos + 3 digitos): milhar se prefer_thousands (coordenadas em metros),
    decimal caso contrario (distancias)."""
    if tok is None:
        return None
    s = str(tok).strip()
    for ch in "\u00a0\u202f '":
        s = s.replace(ch, "")
    for ch in "\u2212\u2013":
        s = s.replace(ch, "-")
    sign = 1.0
    if s and s[0] in "+-":
        sign = -1.0 if s[0] == "-" else 1.0
        s = s[1:].strip()
    if not s or not re.fullmatch(r"[\d.,]+", s) or not s[0].isdigit() or not s[-1].isdigit():
        return None
    dots, commas = s.count("."), s.count(",")
    if dots and commas:
        dec = "." if s.rfind(".") > s.rfind(",") else ","
        th = "," if dec == "." else "."
        if s.rfind(th) > s.rfind(dec) or s.count(dec) != 1:
            return None
        s = s.replace(th, "").replace(dec, ".")
    elif dots + commas > 1:
        sep = "." if dots else ","
        parts = s.split(sep)
        if not (1 <= len(parts[0]) <= 3 and all(len(p) == 3 for p in parts[1:])):
            return None
        s = "".join(parts)
    elif dots + commas == 1:
        sep = "." if dots else ","
        a, b = s.split(sep)
        if prefer_thousands and len(b) == 3 and 1 <= len(a) <= 3 and a != "0":
            s = a + b
        else:
            s = a + "." + b
    try:
        return sign * float(s)
    except ValueError:
        return None


# ---------------------------------------------------------------- UTM / planas
_LBL_L = r"(?P<ax>[NELXY])(?![" + LET + r"])"
_LBL_W = r"(?P<axw>(?i:norte|este|leste|northing|easting|north|east))(?![" + LET + r"])"
_PRE = re.compile(r"(?<![" + LET + r"0-9])(?:" + _LBL_L + r"|" + _LBL_W + r")\s*(?P<eq>[=:])?\s*"
                  r"(?P<num>" + _SIGNED + r")" + _NOT_ANGLE + _NOT_NEIGH)
_POST = re.compile(r"(?<![\d.,])(?P<num>" + _SIGNED + r")(?:\s*m\b)?\s*(?P<ax>[NEL])(?![" + LET + r"0-9])"
                   + _NOT_ANGLE)
_KEY = re.compile(r"coordenad|coord\b|coord\.|amarr|utm|ponto\s+de\s+partida|\bplan[ao]s?\b|georref", re.I)
_UNLAB = re.compile(r"(?i:coordenadas?|coord\.?)\s*(?:(?i:planas?|utm|retangulares?)\s*)?[:=(]?\s*\(?\s*"
                    r"(?P<a>" + _NUM + r")\s*(?:m\b)?\s*(?:[;/]|\se\s|,\s|\s)\s*(?P<b>" + _NUM + r")(?:\s*m\b)?")
_AXIS_KIND = {"N": "n", "Y": "n", "E": "e", "L": "e", "X": "e",
              "norte": "n", "northing": "n", "north": "n", "este": "e", "leste": "e", "easting": "e", "east": "e"}


def _intdigits(v):
    return len(str(int(abs(v))))


def find_utm(text):
    """-> lista de dict(start,end,e,n,kind='utm',warnings,raw)."""
    cands = []
    used = []
    for m in _PRE.finditer(text):
        ax = m.group("ax") or m.group("axw")
        v = parse_number(m.group("num"))
        if v is None:
            continue
        cands.append({"s": m.start(), "e": m.end(), "axis": _AXIS_KIND[ax if ax in _AXIS_KIND else ax.lower()],
                      "lab": ax, "v": v, "eq": bool(m.group("eq")), "num_s": m.start("num"), "num_e": m.end("num")})
        used.append((m.start(), m.end()))
    for m in _POST.finditer(text):
        if any(a < m.end() and m.start() < b for a, b in used):
            continue
        v = parse_number(m.group("num"))
        if v is None or _intdigits(v) < 4:
            continue
        cands.append({"s": m.start(), "e": m.end(), "axis": _AXIS_KIND[m.group("ax")], "lab": m.group("ax"),
                      "v": v, "eq": False, "post": True})
    cands.sort(key=lambda c: c["s"])
    out, i = [], 0
    while i < len(cands) - 1:
        a, b = cands[i], cands[i + 1]
        gap = text[a["e"]:b["s"]]
        if a["axis"] != b["axis"] and len(gap) <= 60 and not re.search(r"\d", gap) and not re.search(r"[;.]\s+[A-Z]", gap):
            near = text[max(0, a["s"] - 140):a["s"]]
            big = min(abs(a["v"]), abs(b["v"])) >= 1000
            if big or _KEY.search(near) or (a["eq"] and b["eq"]):
                e_, n_ = (a, b) if a["axis"] == "e" else (b, a)
                w = []
                ev, nv = e_["v"], n_["v"]
                if e_["lab"] in "XY" and n_["lab"] in "XY" and ev > 1_000_000 > nv:
                    ev, nv = nv, ev
                    w.append("X/Y interpretados como N/E pela magnitude (X era maior que 1.000.000).")
                if not (100_000 <= ev <= 900_000) and big:
                    w.append("E=%.2f fora da faixa UTM usual (100.000-900.000)." % ev)
                if big and not (0 <= nv <= 10_000_000):
                    w.append("N=%.2f fora da faixa UTM (0-10.000.000)." % nv)
                out.append({"start": a["s"], "end": b["e"], "e": ev, "n": nv, "kind": "utm", "warnings": w,
                            "raw": text[a["s"]:b["e"]]})
                i += 2
                continue
        i += 1
    taken = [(o["start"], o["end"]) for o in out]
    for m in _UNLAB.finditer(text):
        if any(a < m.end() and m.start() < b for a, b in taken):
            continue
        va, vb = parse_number(m.group("a")), parse_number(m.group("b"))
        if va is None or vb is None or min(abs(va), abs(vb)) < 1000:
            continue
        if max(abs(va), abs(vb)) >= 1_000_000 > min(abs(va), abs(vb)):
            ev, nv = (va, vb) if abs(vb) >= 1_000_000 else (vb, va)
            w = ["Coordenadas sem rotulo: E/N atribuidos pela magnitude."]
        else:
            ev, nv = va, vb
            w = ["Coordenadas sem rotulo e de mesma ordem de grandeza: assumido E; N."]
        out.append({"start": m.start("a"), "end": m.end(), "e": ev, "n": nv, "kind": "utm", "warnings": w,
                    "raw": text[m.start():m.end()]})
    out.sort(key=lambda o: o["start"])
    return out


# ---------------------------------------------------------------- geograficas
_HEMW = r"(?i:sul|norte|leste|oeste|este|south|north|east|west)"
_HEM = r"(?:[NSEWOL](?![" + LET + r"])|" + _HEMW + r"(?![" + LET + r"]))"
_LABG = r"(?P<lab>(?i:latitude|longitude|lat|lon|long|lng))\.?\s*[:=]?\s*"
_DMS = (r"(?P<d>\d{1,3}(?:[.,]\d+)?)\s*[" + SEP_DEG + r"]"
        r"(?:\s*(?P<m>\d{1,2}(?:[.,]\d+)?)\s*[" + APOS + r"]"
        r"(?:\s*(?P<s>\d{1,2}(?:[.,]\d+)?)\s*(?:[" + QUOT + r"]|[" + APOS + r"]{2})?)?)?")
_T1 = re.compile(r"(?:" + _LABG + r")?(?:(?P<pre>" + _HEM + r")\s*)?(?P<sg>[" + MINUS + r"+])?\s*" + _DMS +
                 r"(?:\s*(?P<suf>" + _HEM + r"))?")
_T2 = re.compile(r"(?:" + _LABG + r")?(?:(?P<pre>" + _HEM + r")\s*(?P<sg>[" + MINUS + r"+])?\s*"
                 r"(?P<d>\d{1,3})[\s:]+(?P<m>\d{1,2})[\s:]+(?P<s>\d{1,2}(?:[.,]\d+)?)(?![\d.,]|\s*[" + SEP_DEG + APOS + QUOT + r"])"
                 r"|(?P<sg2>[" + MINUS + r"+])?\s*(?P<d2>\d{1,3})[\s:]+(?P<m2>\d{1,2})[\s:]+(?P<s2>\d{1,2}(?:[.,]\d+)?)\s*"
                 r"(?P<suf>" + _HEM + r"))")
_T3 = re.compile(r"(?<![\d.,])(?:" + _LABG + r")?(?:(?P<pre>" + _HEM + r")\s*)?(?P<sg>[" + MINUS + r"+])?\s*"
                 r"(?P<d>\d{1,3}[.,]\d{3,})(?!\d|[.,]\d)(?:\s*[" + SEP_DEG + r"])?(?:\s*(?P<suf>" + _HEM + r"))?")
_EXCL = re.compile(r"(?i)(azimute|\baz\b\.?|rumo|[\u00e2a]ngulo|deflex|interno|externo|bearing|dist[\u00e2a]ncia)[^\d]{0,14}$")
_HEMVAL = {"n": "N", "s": "S", "e": "E", "w": "W", "o": "W", "l": "E", "sul": "S", "norte": "N", "leste": "E",
           "oeste": "W", "este": "E", "south": "S", "north": "N", "east": "E", "west": "W"}


def _f(x, dflt=0.0):
    if x is None or x == "":
        return dflt
    v = parse_number(x, prefer_thousands=False)
    return dflt if v is None else v


def _geo_tokens(text):
    toks = []
    for rx, kind in ((_T1, "dms"), (_T2, "sp"), (_T3, "dec")):
        for m in rx.finditer(text):
            gd = m.groupdict()
            d = gd.get("d") or gd.get("d2")
            if d is None:
                continue
            mm, ss = gd.get("m") or gd.get("m2"), gd.get("s") or gd.get("s2")
            hem = gd.get("pre") or gd.get("suf")
            sg = gd.get("sg") or gd.get("sg2")
            lab = (gd.get("lab") or "").lower()
            deg = _f(d) + _f(mm) / 60.0 + _f(ss) / 3600.0
            if (mm and _f(mm) >= 60) or (ss and _f(ss) >= 60):
                continue
            if kind == "dec" and not (sg or hem or lab or "\u00b0" in m.group(0) or "\u00ba" in m.group(0)):
                continue
            if _EXCL.search(text[max(0, m.start() - 24):m.start()]):
                continue
            h = _HEMVAL.get(hem.lower()) if hem else None
            role = "lat" if h in ("N", "S") else "lon" if h in ("E", "W") else None
            if lab.startswith("lat"):
                role = role or "lat"
            elif lab:
                role = role or "lon"
            neg = (sg in tuple(MINUS)) or h in ("S", "W")
            toks.append({"s": m.start(), "e": m.end(), "deg": deg, "neg": bool(neg), "signed": bool(sg or h),
                         "hem": h, "role": role, "kind": kind, "raw": m.group(0).strip()})
    toks.sort(key=lambda t: (t["s"], -(t["e"] - t["s"])))
    out, last = [], -1
    for t in toks:
        if t["s"] >= last:
            out.append(t)
            last = t["e"]
    return out


def find_geographic(text):
    """-> lista de dict(start,end,lat,lon,kind='geo',warnings,raw) (graus decimais, sinal aplicado)."""
    toks = _geo_tokens(text)
    out, i = [], 0
    while i < len(toks) - 1:
        a, b = toks[i], toks[i + 1]
        gap = text[a["e"]:b["s"]]
        ok = len(gap) <= 60 and not re.search(r"\d", gap) and re.fullmatch(r"[\s,;/()\u2013\-]*(?:(?i:e|and|m)\b\s*)?[\s,;/()]*", gap.replace("\n", " ")) is not None
        if not ok:
            i += 1
            continue
        ra, rb = a["role"], b["role"]
        if ra is None and rb is None:
            ra, rb = "lat", "lon"
        elif ra is None:
            ra = "lon" if rb == "lat" else "lat"
        elif rb is None:
            rb = "lon" if ra == "lat" else "lat"
        if ra == rb:
            i += 1
            continue
        la, lo = (a, b) if ra == "lat" else (b, a)
        near = text[max(0, a["s"] - 120):a["s"]]
        evidence = any(t["signed"] or t["role"] for t in (a, b)) or _KEY.search(near) or re.search(r"(?i)geogr|latitude|posi[cç][aã]o", near)
        if not evidence and not (a["kind"] == "dms" and b["kind"] == "dms" and _KEY.search(near)):
            i += 1
            continue
        w = []
        lat, lon = la["deg"], lo["deg"]
        if lat > 90 or lon > 180:
            i += 1
            continue
        lat_neg, lon_neg = la["neg"], lo["neg"]
        if not la["signed"] and 0 < lat <= 34:
            lat_neg = True
            w.append("Latitude sem hemisferio/sinal: assumido SUL (Brasil).")
        if not lo["signed"] and 34 <= lon <= 74:
            lon_neg = True
            w.append("Longitude sem hemisferio/sinal: assumido OESTE (Brasil).")
        out.append({"start": a["s"], "end": b["e"], "lat": -lat if lat_neg else lat, "lon": -lon if lon_neg else lon,
                    "kind": "geo", "warnings": w, "raw": text[a["s"]:b["e"]]})
        i += 2
    return out


# ---------------------------------------------------------------- contexto (fuso) + conversao
_ZONE = re.compile(r"(?i)(?:\bfuso|\bzona)\s*(?:utm\s*)?(\d{1,2})\b|\butm\s*(?:zona|fuso)?\s*(\d{1,2})\s*[A-Za-z]?\b")
_MC = re.compile(r"(?i)\b(?:MC|meridiano\s+central)[^\d]{0,20}(\d{1,3})\s*[" + SEP_DEG + r"]?\s*(?:W\s*Gr|W|O|Oeste)?")


def detect_zone(text):
    m = _ZONE.search(text)
    if m:
        z = int(m.group(1) or m.group(2))
        if 1 <= z <= 60:
            return z
    m = _MC.search(text)
    if m:
        mc = int(m.group(1))
        if 3 <= mc <= 177:
            z = int(round((-mc + 183) / 6.0))
            if 1 <= z <= 60:
                return z
    return None


def find_coordinates(text, datum="SIRGAS2000", zone=None):
    """Retorna (coords, info). coords: dicts ordenados por posicao com e/n (UTM; geograficas convertidas).

    info: zone, datum, formatos (conjunto), avisos (lista)."""
    from model import geodesy
    s = str(text)
    utm = find_utm(s)
    geo = [g for g in find_geographic(s) if not any(u["start"] < g["end"] and g["start"] < u["end"] for u in utm)]
    allc = sorted(utm + geo, key=lambda c: c["start"])
    z = zone or detect_zone(s)
    info = {"zone": z, "datum": datum, "formatos": set(), "avisos": []}
    for c in allc:
        info["formatos"].add(c["kind"])
        info["avisos"].extend(c["warnings"])
        if c["kind"] != "geo":
            continue
        south = c["lat"] < 0
        try:
            e, n, zz = geodesy.latlon_to_utm(c["lat"], c["lon"], info["zone"], south, datum)
        except Exception as exc:                    # noqa: BLE001
            c["e"] = c["n"] = None
            info["avisos"].append("Falha ao converter geografica %s: %s" % (c["raw"], exc))
            continue
        if info["zone"] is None:
            info["zone"] = zz
            info["avisos"].append("Fuso UTM %d deduzido da primeira coordenada geografica." % zz)
        elif abs(c["lon"] - (info["zone"] * 6.0 - 183.0)) > 3.5:
            info["avisos"].append("Coordenada %s fora do fuso %d (distorcao maior)." % (c["raw"][:40], info["zone"]))
        c["e"], c["n"] = e, n
    allc = [c for c in allc if c.get("e") is not None]
    if "geo" in info["formatos"]:
        info["avisos"].append("Geograficas convertidas para UTM (datum %s, fuso %s)." % (datum, info["zone"]))
    info["formatos"] = sorted(info["formatos"])
    return allc, info
