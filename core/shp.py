"""VitaCAD FASE 2 DIMENSOR - ESRI Shapefile (Polygon/PolyLine/Point) + DBF.
Biblioteca padrao apenas. Escreve .shp .shx .dbf ; le .shp (+ .dbf se existir)."""
from __future__ import annotations

import os
import struct

SHP_POINT = 1
SHP_POLYLINE = 3
SHP_POLYGON = 5


def _header(file_len_words, shape_type, bbox):
    h = bytearray(100)
    struct.pack_into(">i", h, 0, 9994)
    struct.pack_into(">i", h, 24, file_len_words)
    struct.pack_into("<i", h, 28, 1000)
    struct.pack_into("<i", h, 32, shape_type)
    x0, y0, x1, y1 = bbox
    struct.pack_into("<4d", h, 36, x0, y0, x1, y1)
    struct.pack_into("<4d", h, 68, 0.0, 0.0, 0.0, 0.0)
    return bytes(h)


def _bbox_all(polys):
    xs = [p[0] for poly in polys for p in poly] or [0.0]
    ys = [p[1] for poly in polys for p in poly] or [0.0]
    return min(xs), min(ys), max(xs), max(ys)


def _ring_bbox(poly):
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    return min(xs), min(ys), max(xs), max(ys)


def write_shp(path, polygons, records=None, shape_type=SHP_POLYGON):
    """polygons: lista de aneis (cada um lista de (x,y)). records: lista de dicts."""
    base = os.path.splitext(str(path))[0]
    polys = [list(p) for p in polygons if len(p) >= (1 if shape_type == SHP_POINT else 3)]
    if not polys:
        raise ValueError("Nenhuma geometria valida para exportar.")
    body = bytearray()
    index = []
    for i, poly in enumerate(polys, start=1):
        if shape_type == SHP_POINT:
            content = struct.pack("<i", shape_type) + struct.pack("<2d", poly[0][0], poly[0][1])
        else:
            ring = list(poly)
            if ring[0] != ring[-1]:
                ring.append(ring[0])
            x0, y0, x1, y1 = _ring_bbox(ring)
            content = struct.pack("<i", shape_type)
            content += struct.pack("<4d", x0, y0, x1, y1)
            content += struct.pack("<2i", 1, len(ring))
            content += struct.pack("<i", 0)
            for x, y in ring:
                content += struct.pack("<2d", x, y)
        offset_words = (100 + len(body)) // 2
        length_words = len(content) // 2
        index.append((offset_words, length_words))
        body += struct.pack(">2i", i, length_words) + content
    bbox = _bbox_all(polys)
    shp = _header((100 + len(body)) // 2, shape_type, bbox) + bytes(body)
    with open(base + ".shp", "wb") as fh:
        fh.write(shp)
    shx = _header((100 + 8 * len(index)) // 2, shape_type, bbox)
    shx += b"".join(struct.pack(">2i", o, l) for o, l in index)
    with open(base + ".shx", "wb") as fh:
        fh.write(shx)
    write_dbf(base + ".dbf", records or [{} for _ in polys])
    prj = ('GEOGCS["GCS_SIRGAS_2000",DATUM["D_SIRGAS_2000",'
           'SPHEROID["GRS_1980",6378137.0,298.257222101]],'
           'PRIMEM["Greenwich",0.0],UNIT["Degree",0.0174532925199433]]')
    with open(base + ".prj", "wb") as fh:
        fh.write(prj.encode("utf-8"))
    return len(polys)


DBF_FIELDS = [("MATRICULA", "C", 40, 0), ("AREA_M2", "N", 18, 3),
              ("PROPRIET", "C", 60, 0), ("MUNICIPIO", "C", 40, 0),
              ("UF", "C", 2, 0), ("DATUM", "C", 20, 0), ("FUSO", "N", 4, 0)]


def write_dbf(path, records):
    n = len(records)
    hlen = 32 + 32 * len(DBF_FIELDS) + 1
    rlen = 1 + sum(f[2] for f in DBF_FIELDS)
    head = bytearray(hlen)
    head[0] = 3
    head[1] = 125
    head[2] = 1
    head[3] = 1
    struct.pack_into("<i", head, 4, n)
    struct.pack_into("<h", head, 8, hlen)
    struct.pack_into("<h", head, 10, rlen)
    for i, (name, typ, ln, dec) in enumerate(DBF_FIELDS):
        off = 32 + i * 32
        nm = name.encode("ascii")[:11]
        head[off:off + len(nm)] = nm
        head[off + 11] = ord(typ)
        head[off + 16] = ln
        head[off + 17] = dec
    head[hlen - 1] = 13
    out = bytearray(head)
    for rec in records:
        row = bytearray(b" ")
        for name, typ, ln, dec in DBF_FIELDS:
            v = rec.get(name, "")
            if typ == "N":
                try:
                    s = format(float(v), "." + str(dec) + "f")
                except (TypeError, ValueError):
                    s = ""
                s = s.rjust(ln)[:ln]
            else:
                s = str(v).ljust(ln)[:ln]
            row += s.encode("latin-1", "replace")
        out += row
    out += b"\x1a"
    with open(path, "wb") as fh:
        fh.write(bytes(out))
    return n


def read_dbf(path):
    if not os.path.isfile(path):
        return []
    with open(path, "rb") as fh:
        data = fh.read()
    if len(data) < 32:
        return []
    n = struct.unpack_from("<i", data, 4)[0]
    hlen = struct.unpack_from("<h", data, 8)[0]
    rlen = struct.unpack_from("<h", data, 10)[0]
    fields = []
    off = 32
    while off < hlen - 1 and data[off] != 13:
        name = data[off:off + 11].split(b"\x00")[0].decode("latin-1")
        typ = chr(data[off + 11])
        ln = data[off + 16]
        dec = data[off + 17]
        fields.append((name, typ, ln, dec))
        off += 32
    out = []
    for i in range(n):
        base = hlen + i * rlen
        if base + rlen > len(data):
            break
        pos = base + 1
        rec = {}
        for name, typ, ln, dec in fields:
            raw = data[pos:pos + ln].decode("latin-1").strip()
            pos += ln
            if typ == "N":
                try:
                    rec[name] = float(raw) if raw else 0.0
                except ValueError:
                    rec[name] = 0.0
            else:
                rec[name] = raw
        out.append(rec)
    return out


def read_shp(path):
    base = os.path.splitext(str(path))[0]
    with open(base + ".shp", "rb") as fh:
        data = fh.read()
    if len(data) < 100 or struct.unpack_from(">i", data, 0)[0] != 9994:
        raise ValueError("Shapefile invalido.")
    stype = struct.unpack_from("<i", data, 32)[0]
    pos = 100
    geoms = []
    while pos + 8 <= len(data):
        _num, length = struct.unpack_from(">2i", data, pos)
        pos += 8
        end = pos + length * 2
        if end > len(data):
            break
        t = struct.unpack_from("<i", data, pos)[0]
        if t == SHP_POINT:
            x, y = struct.unpack_from("<2d", data, pos + 4)
            geoms.append([[(x, y)]])
        elif t in (SHP_POLYGON, SHP_POLYLINE):
            nparts, npoints = struct.unpack_from("<2i", data, pos + 36)
            pstart = pos + 44
            parts = list(struct.unpack_from("<" + str(nparts) + "i", data, pstart))
            pts_start = pstart + 4 * nparts
            pts = [struct.unpack_from("<2d", data, pts_start + 16 * k) for k in range(npoints)]
            parts.append(npoints)
            rings = []
            for k in range(nparts):
                ring = pts[parts[k]:parts[k + 1]]
                if len(ring) >= 3:
                    if ring[0] == ring[-1]:
                        ring = ring[:-1]
                    rings.append(ring)
            geoms.append(rings)
        pos = end
    attrs = read_dbf(base + ".dbf")
    return {"type": stype, "geoms": geoms, "attrs": attrs}
