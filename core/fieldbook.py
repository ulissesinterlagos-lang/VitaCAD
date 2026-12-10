"""VitaCAD FASE 3 - cadernetas eletronicas: SDR33, Topcon GTS-7, Nikon RAW,
Trimble JobXML e LandXML. Sem Qt. Sem hardware.

Convencao VitaCAD: x = Este (E), y = Norte (N), z = Cota.
"""
from __future__ import annotations

import re
from xml.sax.saxutils import escape

NL = chr(10)


def _f(tok, default=0.0):
    try:
        return float(str(tok).strip().replace(",", "."))
    except (TypeError, ValueError):
        return default


def _rec(name, e, n, z, code="", desc=""):
    return {"name": str(name).strip(), "x": float(e), "y": float(n),
            "z": float(z), "code": str(code).strip(), "desc": str(desc).strip()}


def detect(text, filename=""):
    low = filename.lower()
    head = text[:600]
    if "<LandXML" in head or "<CgPoints" in head:
        return "LANDXML"
    if "<JobFile" in head or "<FieldBook" in head or "JobXML" in head:
        return "JOBXML"
    if head.startswith("00NM") or "SDR33" in head[:80] or "SDR2" in head[:80]:
        return "SDR33"
    if low.endswith(".gsi") or "110" in head[:40] and "81.." in head[:400]:
        return "GSI"
    if re.search(r"^STN,", head, re.M):
        return "GTS7"
    if re.search(r"^(MP|ST|SS|CO|CP),", head, re.M):
        return "NIKON"
    if re.search(r"^(STN|SS|FS|BS|COORD|CONTROL)", head, re.M):
        return "GTS7"
    return "CSV"


def parse_sdr33(text):
    """Sokkia SDR33/SDR2x: campos de 16 caracteres apos o cabecalho de 4."""
    pts, obs, errs = [], [], []
    station = ""
    hi = 0.0
    for ln, raw in enumerate(text.splitlines(), start=1):
        s = raw.rstrip()
        if len(s) < 4:
            continue
        hdr = s[:4]
        body = s[4:]
        fields = [body[i:i + 16].strip() for i in range(0, len(body), 16)]
        fields = [f for f in fields if f != ""]
        if not fields:
            continue
        kind = hdr[2:]
        try:
            if hdr[:2] == "02":
                station = fields[0]
                hi = _f(fields[4]) if len(fields) > 4 else 0.0
            elif hdr[:2] == "08":
                nm = fields[0]
                n, e, z = _f(fields[1]), _f(fields[2]), _f(fields[3])
                desc = fields[4] if len(fields) > 4 else ""
                pts.append(_rec(nm, e, n, z, desc, desc))
            elif hdr[:2] == "09":
                obs.append({"station": station, "hi": hi, "target": fields[0],
                            "slope": _f(fields[1]) if len(fields) > 1 else 0.0,
                            "v_angle": _f(fields[2]) if len(fields) > 2 else 0.0,
                            "h_angle": _f(fields[3]) if len(fields) > 3 else 0.0,
                            "desc": fields[4] if len(fields) > 4 else "",
                            "kind": kind})
            elif hdr[:2] == "13":
                pts.append(_rec(fields[0], _f(fields[2]), _f(fields[1]),
                                _f(fields[3]) if len(fields) > 3 else 0.0))
        except (IndexError, ValueError) as exc:
            errs.append((ln, str(exc)))
    return pts, obs, errs


def parse_gts7(text):
    """Topcon GTS-7 / FC-5: registros CSV com tipo no primeiro campo."""
    pts, obs, errs = [], [], []
    station, hi = "", 0.0
    for ln, raw in enumerate(text.splitlines(), start=1):
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        p = [x.strip() for x in s.split(",")]
        t = p[0].upper()
        try:
            if t in ("STN", "STNPT"):
                station = p[1] if len(p) > 1 else ""
                hi = _f(p[2]) if len(p) > 2 else 0.0
            elif t in ("COORD", "NEZ", "PT"):
                if t == "COORD" and len(p) >= 5:
                    pts.append(_rec(p[1], _f(p[3]), _f(p[2]), _f(p[4]),
                                    p[5] if len(p) > 5 else ""))
                elif len(p) >= 4:
                    pts.append(_rec(p[1], _f(p[3]), _f(p[2]),
                                    _f(p[4]) if len(p) > 4 else 0.0))
            elif t in ("SS", "FS", "TR"):
                obs.append({"station": station, "hi": hi,
                            "target": p[1] if len(p) > 1 else "",
                            "th": _f(p[2]) if len(p) > 2 else 0.0,
                            "slope": _f(p[3]) if len(p) > 3 else 0.0,
                            "v_angle": _f(p[4]) if len(p) > 4 else 0.0,
                            "h_angle": _f(p[5]) if len(p) > 5 else 0.0,
                            "desc": p[6] if len(p) > 6 else "", "kind": t})
        except (IndexError, ValueError) as exc:
            errs.append((ln, str(exc)))
    return pts, obs, errs


def parse_nikon(text):
    pts, obs, errs = [], [], []
    station, hi = "", 0.0
    for ln, raw in enumerate(text.splitlines(), start=1):
        s = raw.strip()
        if not s:
            continue
        p = [x.strip() for x in s.split(",")]
        t = p[0].upper()
        try:
            if t == "MP" and len(p) >= 5:
                pts.append(_rec(p[1], _f(p[3]), _f(p[2]), _f(p[4]),
                                p[5] if len(p) > 5 else "", p[5] if len(p) > 5 else ""))
            elif t == "ST":
                station = p[1] if len(p) > 1 else ""
                hi = _f(p[3]) if len(p) > 3 else 0.0
            elif t in ("SS", "F1", "F2") and len(p) >= 5:
                obs.append({"station": station, "hi": hi, "target": p[1],
                            "th": _f(p[2]), "slope": _f(p[3]),
                            "v_angle": _f(p[4]),
                            "h_angle": _f(p[5]) if len(p) > 5 else 0.0,
                            "desc": p[6] if len(p) > 6 else "", "kind": t})
            elif t == "CO" and len(p) >= 2:
                obs.append({"kind": "CO", "text": ",".join(p[1:])})
        except (IndexError, ValueError) as exc:
            errs.append((ln, str(exc)))
    return pts, obs, errs


def parse_jobxml(text):
    pts, obs, errs = [], [], []
    blocks = re.findall(r"<PointRecord[^>]*>(.*?)</PointRecord>", text, re.S)
    blocks += re.findall(r"<ComputedPoint[^>]*>(.*?)</ComputedPoint>", text, re.S)
    for b in blocks:
        def tag(t):
            m = re.search(r"<" + t + r"[^>]*>(.*?)</" + t + r">", b, re.S)
            return m.group(1).strip() if m else ""
        nm = tag("Name") or tag("ID")
        if not nm:
            continue
        n, e, z = _f(tag("North")), _f(tag("East")), _f(tag("Elevation"))
        if e == 0.0 and n == 0.0:
            continue
        pts.append(_rec(nm, e, n, z, tag("Code"), tag("Description")))
    if not pts:
        errs.append((0, "nenhum PointRecord reconhecido"))
    return pts, obs, errs


def parse_landxml(text):
    pts, obs, errs = [], [], []
    for m in re.finditer(r"<CgPoint(\s[^>]*)>(.*?)</CgPoint>", text, re.S):
        attrs, body = m.group(1), m.group(2)
        nm = re.search(r'name="([^"]*)"', attrs)
        vals = body.split()
        if len(vals) < 2:
            continue
        n, e = _f(vals[0]), _f(vals[1])
        z = _f(vals[2]) if len(vals) > 2 else 0.0
        code = re.search(r'code="([^"]*)"', attrs)
        desc = re.search(r'desc="([^"]*)"', attrs)
        pts.append(_rec(nm.group(1) if nm else ("P" + str(len(pts) + 1)),
                        e, n, z, code.group(1) if code else "",
                        desc.group(1) if desc else ""))
    faces = re.findall(r"<F[^>]*>([\d\s]+)</F>", text)
    if faces:
        obs.append({"kind": "TIN_FACES", "count": len(faces)})
    if not pts:
        errs.append((0, "nenhum CgPoint reconhecido"))
    return pts, obs, errs


def parse_any(text, filename="", fmt=None):
    fmt = (fmt or detect(text, filename)).upper()
    if fmt == "SDR33":
        p, o, e = parse_sdr33(text)
    elif fmt == "GTS7":
        p, o, e = parse_gts7(text)
    elif fmt == "NIKON":
        p, o, e = parse_nikon(text)
    elif fmt == "JOBXML":
        p, o, e = parse_jobxml(text)
    elif fmt == "LANDXML":
        p, o, e = parse_landxml(text)
    elif fmt == "GSI":
        from core.importers import parse_gsi
        p, e = parse_gsi(text)
        o = []
    else:
        from core.importers import parse_points
        p, e = parse_points(text)
        o = []
    return {"format": fmt, "points": p, "obs": o, "errors": e}


def export_landxml(points, name="VitaCAD", datum="SIRGAS2000"):
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<LandXML xmlns="http://www.landxml.org/schema/LandXML-1.2" version="1.2">',
         '<Application name="VitaCAD" version="1.0"/>',
         '<Units><Metric areaUnit="squareMeter" linearUnit="meter"/></Units>',
         '<CoordinateSystem desc="' + escape(datum) + '"/>',
         '<CgPoints>']
    for p in points:
        nm = p.get("name") or getattr(p, "name", "")
        x = p.get("x") if isinstance(p, dict) else p.x
        y = p.get("y") if isinstance(p, dict) else p.y
        z = p.get("z", 0.0) if isinstance(p, dict) else p.z
        code = p.get("code", "") if isinstance(p, dict) else getattr(p, "code", "")
        L.append('<CgPoint name="' + escape(str(nm)) + '" code="' + escape(str(code))
                 + '">' + f"{y:.4f} {x:.4f} {z:.4f}" + "</CgPoint>")
    L.append("</CgPoints>")
    L.append("</LandXML>")
    return NL.join(L) + NL


def export_sdr33(points):
    L = ["00NMSDR33 V04-04.02 VitaCAD"]
    for p in points:
        nm = str(p.get("name", ""))[:16].ljust(16)
        n = f"{p.get('y', 0.0):.4f}"[:16].ljust(16)
        e = f"{p.get('x', 0.0):.4f}"[:16].ljust(16)
        z = f"{p.get('z', 0.0):.4f}"[:16].ljust(16)
        d = str(p.get("desc", ""))[:16].ljust(16)
        L.append("08TP" + nm + n + e + z + d)
    return NL.join(L) + NL


def observations_to_points(res, station_xy=None, station_z=0.0, orient_az=0.0):
    """Reduz observacoes polares a coordenadas (estacao + orientacao conhecidas)."""
    import math
    if station_xy is None:
        return []
    out = []
    for o in res.get("obs", []):
        if "slope" not in o:
            continue
        sd = float(o.get("slope", 0.0))
        va = float(o.get("v_angle", 0.0))
        ha = float(o.get("h_angle", 0.0))
        if sd <= 0:
            continue
        zenith = va if va > 0 else 90.0
        dh = sd * math.sin(math.radians(zenith))
        dz = sd * math.cos(math.radians(zenith))
        az = (orient_az + ha) % 360.0
        a = math.radians(az)
        out.append(_rec(o.get("target", "OBS"),
                        station_xy[0] + dh * math.sin(a),
                        station_xy[1] + dh * math.cos(a),
                        station_z + float(o.get("hi", 0.0)) + dz
                        - float(o.get("th", 0.0)),
                        o.get("desc", ""), o.get("desc", "")))
    return out
