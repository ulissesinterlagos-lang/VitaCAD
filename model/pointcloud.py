"""VitaCAD FASE 4 - nuvem de pontos: XYZ/PTS/CSV e LAS 1.2/1.4 (fmt 0-3).

Decimacao por celula (mantem o ponto de maior cota em cada celula) para
permitir TIN e desenho sem estourar memoria/entidades.
"""
from __future__ import annotations

import math
import struct

MAX_READ = 2000000


def parse_xyz(text, delim=None, skip_header=True):
    pts = []
    errs = 0
    for ln, raw in enumerate(text.splitlines(), start=1):
        s = raw.strip()
        if not s or s.startswith("#") or s.startswith("//"):
            continue
        parts = s.replace(",", " ").replace(";", " ").split() if delim is None \
            else [p.strip() for p in s.split(delim)]
        if len(parts) < 3:
            errs += 1
            continue
        try:
            x, y, z = float(parts[0]), float(parts[1]), float(parts[2])
        except ValueError:
            if ln == 1 and skip_header:
                continue
            errs += 1
            continue
        inten = 0.0
        if len(parts) > 3:
            try:
                inten = float(parts[3])
            except ValueError:
                inten = 0.0
        pts.append((x, y, z, inten))
        if len(pts) >= MAX_READ:
            break
    return pts, errs


def read_las(path, max_points=MAX_READ):
    with open(path, "rb") as fh:
        head = fh.read(375)
        if len(head) < 227 or head[:4] != b"LASF":
            raise ValueError("Arquivo LAS invalido (assinatura LASF ausente).")
        major = head[24]
        minor = head[25]
        off = struct.unpack_from("<I", head, 96)[0]
        fmt = head[104] & 0x0F
        reclen = struct.unpack_from("<H", head, 105)[0]
        npts = struct.unpack_from("<I", head, 107)[0]
        sx, sy, sz = struct.unpack_from("<3d", head, 131)
        ox, oy, oz = struct.unpack_from("<3d", head, 155)
        if major == 1 and minor >= 4 and len(head) >= 255:
            n64 = struct.unpack_from("<Q", head, 247)[0]
            if n64:
                npts = n64
        if fmt > 3:
            raise ValueError("Formato de ponto LAS " + str(fmt)
                             + " nao suportado (use 0-3).")
        if reclen < 20:
            raise ValueError("Tamanho de registro LAS invalido.")
        fh.seek(off)
        pts = []
        total = min(int(npts or max_points), max_points)
        for _ in range(total):
            rec = fh.read(reclen)
            if len(rec) < 20:
                break
            xi, yi, zi = struct.unpack_from("<3i", rec, 0)
            inten = struct.unpack_from("<H", rec, 12)[0]
            pts.append((xi * sx + ox, yi * sy + oy, zi * sz + oz, float(inten)))
    return pts, {"versao": f"{major}.{minor}", "formato": fmt,
                 "registro_bytes": reclen, "declarados": int(npts)}


def bbox(pts):
    if not pts:
        return None
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    zs = [p[2] for p in pts]
    return (min(xs), min(ys), min(zs), max(xs), max(ys), max(zs))


def decimate(pts, cell=1.0, keep="high"):
    """Um ponto por celula XY; keep = high | low | first."""
    cell = max(1e-6, float(cell))
    bucket = {}
    for p in pts:
        k = (int(math.floor(p[0] / cell)), int(math.floor(p[1] / cell)))
        cur = bucket.get(k)
        if cur is None:
            bucket[k] = p
        elif keep == "high" and p[2] > cur[2]:
            bucket[k] = p
        elif keep == "low" and p[2] < cur[2]:
            bucket[k] = p
    return list(bucket.values())


def thin(pts, max_points=20000):
    if len(pts) <= max_points:
        return list(pts)
    step = len(pts) / float(max_points)
    return [pts[int(i * step)] for i in range(max_points)]


def to_xyz(pts):
    return [(p[0], p[1], p[2]) for p in pts]


def export_xyz(pts, delim=" ", decimals=3):
    fmt = "." + str(int(decimals)) + "f"
    lines = []
    for p in pts:
        lines.append(delim.join(format(v, fmt) for v in p[:3]))
    return chr(10).join(lines) + chr(10)


def cloud_report(pts, meta=None):
    b = bbox(pts)
    L = ["NUVEM DE PONTOS", "=" * 16, "Pontos," + str(len(pts))]
    if meta:
        for k, v in meta.items():
            L.append(str(k) + "," + str(v))
    if b:
        L += ["X_min," + f"{b[0]:.3f}", "X_max," + f"{b[3]:.3f}",
              "Y_min," + f"{b[1]:.3f}", "Y_max," + f"{b[4]:.3f}",
              "Z_min," + f"{b[2]:.3f}", "Z_max," + f"{b[5]:.3f}"]
    return chr(10).join(L) + chr(10)
