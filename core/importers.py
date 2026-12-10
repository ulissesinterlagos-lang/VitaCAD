"""VitaCAD Topo - caderneta de campo / pontos (sem Qt).

Convencao: N = Norte = Y do VitaCAD ; E = Este = X do VitaCAD.
"""
from __future__ import annotations

ORDERS = {
    "PNEZD": ("name", "n", "e", "z", "desc"),
    "PENZD": ("name", "e", "n", "z", "desc"),
    "PNEZ": ("name", "n", "e", "z"),
    "PENZ": ("name", "e", "n", "z"),
    "NEZD": ("n", "e", "z", "desc"),
    "XYZ": ("e", "n", "z"),
    "PXYZ": ("name", "e", "n", "z"),
}


def _num(tok, default=0.0):
    try:
        return float(str(tok).strip().replace(",", "."))
    except (TypeError, ValueError):
        return default


def parse_points(text, order="PNEZD", delim=",", skip_header=True):
    fields = ORDERS.get(order.upper(), ORDERS["PNEZD"])
    rows = []
    errors = []
    for ln, raw in enumerate(text.splitlines(), start=1):
        s = raw.strip()
        if not s or s.startswith("#") or s.startswith("//"):
            continue
        parts = [p.strip() for p in s.split(delim)] if delim != " " else s.split()
        if skip_header and ln == 1:
            probe = parts[1] if len(parts) > 1 else parts[0]
            try:
                float(probe.replace(",", "."))
            except ValueError:
                continue
        if len(parts) < 2:
            errors.append((ln, "campos insuficientes"))
            continue
        rec = {}
        for i, key in enumerate(fields):
            if i < len(parts):
                rec[key] = parts[i]
        if "e" not in rec or "n" not in rec:
            errors.append((ln, "sem coordenadas"))
            continue
        rows.append({"name": str(rec.get("name", "")).strip(),
                     "x": _num(rec["e"]), "y": _num(rec["n"]),
                     "z": _num(rec.get("z", 0.0)),
                     "code": str(rec.get("code", "")).strip(),
                     "desc": str(rec.get("desc", "")).strip()})
    return rows, errors


def parse_gsi(text):
    """Leica GSI8 / GSI16 (WI 11=nome, 81=Este, 82=Norte, 83=Cota)."""
    rows = []
    errors = []
    for ln, raw in enumerate(text.splitlines(), start=1):
        s = raw.strip()
        if not s or s.startswith("*"):
            continue
        words = s.split()
        rec = {}
        for w in words:
            if len(w) < 8:
                continue
            wi = w[:2]
            sign = -1.0 if w[6:7] == "-" else 1.0
            body = w[7:]
            if not body:
                continue
            unit = w[5:6]
            digits = body
            try:
                val = float(digits)
            except ValueError:
                continue
            scale = {"0": 1000.0, "1": 1000.0, "6": 10000.0, "7": 100000.0,
                     "8": 100000.0}.get(unit, 1000.0)
            rec[wi] = sign * val / scale
            if wi == "11":
                rec["name"] = str(int(abs(sign * val)))
        if "81" in rec and "82" in rec:
            rows.append({"name": rec.get("name", ""), "x": rec["81"], "y": rec["82"],
                         "z": rec.get("83", 0.0), "code": "", "desc": "GSI"})
        else:
            errors.append((ln, "sem 81/82"))
    return rows, errors


def export_points(points, order="PNEZD", delim=",", decimals=3):
    fields = ORDERS.get(order.upper(), ORDERS["PNEZD"])
    out = [delim.join(fields)]
    for p in points:
        vals = {"name": p.name, "n": f"{p.y:.{decimals}f}", "e": f"{p.x:.{decimals}f}",
                "z": f"{p.z:.{decimals}f}", "code": p.code, "desc": p.desc}
        out.append(delim.join(str(vals.get(k, "")) for k in fields))
    return chr(10).join(out) + chr(10)


def detect_format(text, filename=""):
    low = filename.lower()
    if low.endswith(".gsi") or "11.." in text[:400] or "81.." in text[:400]:
        return "GSI"
    return "CSV"
