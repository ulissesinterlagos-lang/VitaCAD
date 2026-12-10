"""VitaCAD LEGAL - interoperabilidade: ODS (SIGEF), KML/KMZ, DOCX, RTF, TXT.
Somente biblioteca padrao. Sem Qt."""
from __future__ import annotations

import re
import zipfile
from xml.sax.saxutils import escape

from model import geodesy
from model.legal import az_to_rumo, dms

NL = chr(10)


def _zip_write(path, entries, first_stored=None):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        if first_stored:
            name, data = first_stored
            zi = zipfile.ZipInfo(name)
            zi.compress_type = zipfile.ZIP_STORED
            z.writestr(zi, data)
        for name, data in entries:
            z.writestr(name, data)


# ------------------------------------------------------------------ ODS
_ODS_MANIFEST = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    '<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0">'
    '<manifest:file-entry manifest:full-path="/" manifest:media-type='
    '"application/vnd.oasis.opendocument.spreadsheet"/>'
    '<manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/>'
    '</manifest:manifest>')


def write_ods(path, sheets):
    """sheets = [(nome, [[celula,...],...]), ...] -> planilha ODS valida."""
    parts = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<office:document-content '
             'xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
             'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" '
             'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" '
             'office:version="1.2"><office:body><office:spreadsheet>']
    for name, rows in sheets:
        parts.append('<table:table table:name="' + escape(str(name)) + '">')
        parts.append('<table:table-column/>')
        for row in rows:
            parts.append("<table:table-row>")
            for cell in row:
                if isinstance(cell, (int, float)) and not isinstance(cell, bool):
                    parts.append('<table:table-cell office:value-type="float" office:value="'
                                 + str(cell) + '"><text:p>' + str(cell) + "</text:p></table:table-cell>")
                else:
                    parts.append('<table:table-cell office:value-type="string"><text:p>'
                                 + escape("" if cell is None else str(cell))
                                 + "</text:p></table:table-cell>")
            parts.append("</table:table-row>")
        parts.append("</table:table>")
    parts.append("</office:spreadsheet></office:body></office:document-content>")
    _zip_write(path, [("content.xml", "".join(parts).encode("utf-8")),
                      ("META-INF/manifest.xml", _ODS_MANIFEST.encode("utf-8"))],
               first_stored=("mimetype",
                             b"application/vnd.oasis.opendocument.spreadsheet"))
    return sum(len(r) for _n, r in sheets)


def read_ods(path):
    with zipfile.ZipFile(path) as z:
        xml = z.read("content.xml").decode("utf-8", "replace")
    sheets = []
    for tname, tbody in re.findall(r'<table:table[^>]*table:name="([^"]*)"[^>]*>(.*?)</table:table>',
                                   xml, re.S):
        rows = []
        for rbody in re.findall(r"<table:table-row[^>]*>(.*?)</table:table-row>", tbody, re.S):
            cells = []
            for cbody in re.findall(r"<table:table-cell([^>]*)>(.*?)</table:table-cell>", rbody, re.S):
                attrs, inner = cbody
                mv = re.search(r'office:value="([^"]*)"', attrs)
                txt = "".join(re.findall(r"<text:p[^>]*>(.*?)</text:p>", inner, re.S))
                txt = re.sub(r"<[^>]+>", "", txt)
                if mv:
                    try:
                        cells.append(float(mv.group(1)))
                        continue
                    except ValueError:
                        pass
                cells.append(txt.strip())
            if cells:
                rows.append(cells)
        sheets.append((tname, rows))
    return sheets


def sigef_sheets(parcel, res=None):
    """Abas no espirito da planilha SIGEF: identificacao, perimetro, vertices."""
    ident = [["Campo", "Valor"],
             ["Matricula", parcel.matricula], ["Codigo INCRA", parcel.codigo_incra],
             ["Proprietario", parcel.proprietario], ["Municipio", parcel.municipio],
             ["UF", parcel.uf], ["Natureza", parcel.natureza],
             ["Datum", parcel.datum], ["Fuso", parcel.zone],
             ["Area_m2", round(parcel.area_m2, 3)],
             ["Area_ha", round(parcel.area_m2 / 10000.0, 6)]]
    verts = [["Vertice", "Este_E", "Norte_N", "Sigma_m", "Metodo", "Tipo", "Confrontante"]]
    for i, p in enumerate(parcel.perimeter):
        cf = parcel.confrontantes[i] if i < len(parcel.confrontantes) else ""
        verts.append(["V" + str(i + 1), round(p[0], 3), round(p[1], 3), 0.50,
                      "LEVANTAMENTO", "M", cf])
    per = [["De", "Para", "Azimute", "Distancia_m", "Confrontante"]]
    n = len(parcel.perimeter)
    for i in range(n):
        j = (i + 1) % n
        a = parcel.perimeter[i]
        b = parcel.perimeter[j]
        from model.legal import azimuth
        per.append(["V" + str(i + 1), "V" + str(j + 1),
                    dms(azimuth(a, b)),
                    round(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5, 3),
                    parcel.confrontantes[i] if i < len(parcel.confrontantes) else ""])
    return [("Identificacao", ident), ("Vertices", verts), ("Perimetro", per)]


# ------------------------------------------------------------------ KML
def write_kml(path, parcels, zone=0, south=True, datum="SIRGAS2000", kmz=False):
    parts = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<kml xmlns="http://www.opengis.net/kml/2.2"><Document>',
             "<name>VitaCAD - Mosaico Registral</name>"]
    for p in parcels:
        if len(p.perimeter) < 3:
            continue
        z = zone or p.zone or 23
        coords = []
        for q in list(p.perimeter) + [p.perimeter[0]]:
            lat, lon = geodesy.utm_to_latlon(q[0], q[1], z, south, datum)
            coords.append(format(lon, ".9f") + "," + format(lat, ".9f") + ",0")
        parts.append("<Placemark><name>" + escape(p.label()) + "</name>")
        parts.append("<description>" + escape(p.proprietario + " | area "
                                              + format(p.area_m2, ".3f") + " m2") + "</description>")
        parts.append("<Polygon><outerBoundaryIs><LinearRing><coordinates>"
                     + " ".join(coords) + "</coordinates></LinearRing></outerBoundaryIs></Polygon>")
        parts.append("</Placemark>")
    parts.append("</Document></kml>")
    data = "".join(parts).encode("utf-8")
    if kmz:
        _zip_write(path, [("doc.kml", data)])
    else:
        with open(path, "wb") as fh:
            fh.write(data)
    return len(parcels)


def read_kml(path):
    if str(path).lower().endswith(".kmz"):
        with zipfile.ZipFile(path) as z:
            name = next((n for n in z.namelist() if n.lower().endswith(".kml")), None)
            if name is None:
                return []
            xml = z.read(name).decode("utf-8", "replace")
    else:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            xml = fh.read()
    out = []
    for body in re.findall(r"<Placemark[^>]*>(.*?)</Placemark>", xml, re.S):
        nm = re.search(r"<name[^>]*>(.*?)</name>", body, re.S)
        co = re.search(r"<coordinates[^>]*>(.*?)</coordinates>", body, re.S)
        if not co:
            continue
        pts = []
        for tok in co.group(1).split():
            v = tok.split(",")
            if len(v) >= 2:
                try:
                    pts.append((float(v[0]), float(v[1])))
                except ValueError:
                    pass
        if len(pts) >= 3:
            out.append(((nm.group(1).strip() if nm else "KML"), pts))
    return out


# ------------------------------------------------------------ DOCX / RTF
_DOCX_CT = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-'
    'officedocument.wordprocessingml.document.main+xml"/></Types>')
_DOCX_RELS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
    'relationships/officeDocument" Target="word/document.xml"/></Relationships>')


def write_docx(path, text):
    body = []
    for line in text.splitlines():
        body.append("<w:p><w:r><w:t xml:space=" + chr(34) + "preserve" + chr(34) + ">"
                    + escape(line) + "</w:t></w:r></w:p>")
    doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
           "<w:body>" + "".join(body) + "</w:body></w:document>")
    _zip_write(path, [("[Content_Types].xml", _DOCX_CT.encode("utf-8")),
                      ("_rels/.rels", _DOCX_RELS.encode("utf-8")),
                      ("word/document.xml", doc.encode("utf-8"))])
    return len(text)


def read_docx(path):
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8", "replace")
    xml = xml.replace("</w:p>", NL)
    txt = re.sub(r"<[^>]+>", "", xml)
    return txt


def write_rtf(path, text):
    out = ["{\\rtf1\\ansi\\deff0{\\fonttbl{\\f0 Courier New;}}\\fs20"]
    for line in text.splitlines():
        safe = line.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")
        safe = "".join(ch if ord(ch) < 128 else "\\u" + str(ord(ch)) + "?" for ch in safe)
        out.append(safe + "\\par")
    out.append("}")
    with open(path, "wb") as fh:
        fh.write(NL.join(out).encode("ascii", "replace"))
    return len(text)


def read_any_text(path):
    low = str(path).lower()
    if low.endswith(".docx"):
        return read_docx(path)
    if low.endswith(".rtf"):
        with open(path, "r", encoding="ascii", errors="replace") as fh:
            raw = fh.read()
        raw = re.sub(r"\\par[d]?", NL, raw)
        raw = re.sub(r"\\[a-zA-Z]+-?\d* ?", "", raw)
        return raw.replace("{", "").replace("}", "")
    if low.endswith(".doc"):
        with open(path, "rb") as fh:
            raw = fh.read()
        txt = raw.decode("latin-1", "replace")
        return " ".join(re.findall(r"[\x20-\x7E\xC0-\xFF]{4,}", txt))
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        return fh.read()


def write_text(path, text):
    with open(path, "wb") as fh:
        fh.write(text.encode("utf-8"))
    return len(text)
