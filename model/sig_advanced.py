"""VitaCAD FASE 2 DIMENSOR - indice espacial, busca, relatorios, pacote ONR, vistoria."""
from __future__ import annotations

import json
import math
from xml.sax.saxutils import escape


class SpatialIndex:
    def __init__(self, cell=200.0):
        self.cell = max(1.0, float(cell))
        self.grid = {}
        self.items = {}

    def _keys(self, bbox):
        x0, y0, x1, y1 = bbox
        i0 = int(math.floor(x0 / self.cell))
        i1 = int(math.floor(x1 / self.cell))
        j0 = int(math.floor(y0 / self.cell))
        j1 = int(math.floor(y1 / self.cell))
        for i in range(i0, i1 + 1):
            for j in range(j0, j1 + 1):
                yield (i, j)

    def build(self, parcels):
        self.grid.clear()
        self.items.clear()
        for key, poly in parcels:
            if len(poly) < 3:
                continue
            xs = [p[0] for p in poly]
            ys = [p[1] for p in poly]
            bb = (min(xs), min(ys), max(xs), max(ys))
            self.items[key] = (poly, bb)
            for k in self._keys(bb):
                self.grid.setdefault(k, []).append(key)
        return len(self.items)

    def candidates(self, xy):
        k = (int(math.floor(xy[0] / self.cell)), int(math.floor(xy[1] / self.cell)))
        return self.grid.get(k, [])

    def at(self, xy):
        out = []
        for key in self.candidates(xy):
            poly, bb = self.items[key]
            if bb[0] <= xy[0] <= bb[2] and bb[1] <= xy[1] <= bb[3] and _inside(xy, poly):
                out.append(key)
        return out

    def near(self, bbox):
        out = set()
        for k in self._keys(bbox):
            out.update(self.grid.get(k, []))
        return sorted(out)


def _inside(p, poly):
    x, y = p[0], p[1]
    ins = False
    n = len(poly)
    for i in range(n):
        ax, ay = poly[i][0], poly[i][1]
        bx, by = poly[(i + 1) % n][0], poly[(i + 1) % n][1]
        if (ay > y) != (by > y):
            if x < ax + (y - ay) * (bx - ax) / (by - ay):
                ins = not ins
    return ins


def managerial_report(registry):
    ps = list(registry.parcels.values())
    tot = sum(p.area_m2 for p in ps)
    by_city = {}
    by_owner = {}
    for p in ps:
        c = (p.municipio or "-") + "/" + (p.uf or "-")
        by_city[c] = by_city.get(c, 0) + 1
        by_owner[p.proprietario or "-"] = by_owner.get(p.proprietario or "-", 0.0) + p.area_m2
    L = ["RELATORIO GERENCIAL DO SIG CARTORIAL", "=" * 38, "",
         "Imoveis cadastrados," + str(len(ps)),
         "Area total_m2," + f"{tot:.3f}",
         "Area total_ha," + f"{tot / 10000.0:.6f}", "",
         "Municipio/UF,Quantidade"]
    for c in sorted(by_city):
        L.append(c + "," + str(by_city[c]))
    L.append("")
    L.append("Proprietario,Area_m2")
    for o in sorted(by_owner, key=lambda k: -by_owner[k])[:200]:
        L.append(o.replace(",", " ") + "," + f"{by_owner[o]:.3f}")
    return chr(10).join(L) + chr(10)


def onr_payload(parcel, zone=0, south=True, datum="SIRGAS2000"):
    """Pacote offline para submissao ao RIB/SAEC (nao ha envio automatico)."""
    from model import geodesy
    verts = []
    z = zone or parcel.zone or 23
    for i, p in enumerate(parcel.perimeter):
        lat, lon = geodesy.utm_to_latlon(p[0], p[1], z, south, datum)
        verts.append({"vertice": "V" + str(i + 1), "utm_e": round(p[0], 3),
                      "utm_n": round(p[1], 3), "lat": round(lat, 9),
                      "lon": round(lon, 9), "sigma_m": 0.50,
                      "metodo": "LEVANTAMENTO_GEORREFERENCIADO"})
    return {"produto": "VitaCAD", "versao_pacote": 1,
            "destino": "ONR-RIB/SAEC (submissao manual)",
            "matricula": parcel.matricula, "transcricao": parcel.transcricao,
            "codigo_incra": parcel.codigo_incra, "proprietario": parcel.proprietario,
            "municipio": parcel.municipio, "uf": parcel.uf,
            "natureza": parcel.natureza, "datum": datum, "fuso": z,
            "area_m2": round(parcel.area_m2, 3),
            "area_ha": round(parcel.area_m2 / 10000.0, 6),
            "confrontantes": list(parcel.confrontantes),
            "vertices": verts,
            "aviso": "Gerado offline. Validar schema e certificar antes do envio."}


def save_json(path, obj):
    with open(path, "wb") as fh:
        fh.write(json.dumps(obj, ensure_ascii=False, indent=1).encode("utf-8"))
    return path


def onr_xml(parcel, zone=0, south=True, datum="SIRGAS2000"):
    d = onr_payload(parcel, zone, south, datum)
    L = ['<?xml version="1.0" encoding="UTF-8"?>', "<VitaCADImovel>"]
    for k in ("matricula", "codigo_incra", "proprietario", "municipio", "uf",
              "natureza", "datum", "fuso", "area_m2", "area_ha"):
        L.append("  <" + k + ">" + escape(str(d[k])) + "</" + k + ">")
    L.append("  <Vertices>")
    for v in d["vertices"]:
        L.append('    <Vertice id="' + v["vertice"] + '" lat="' + str(v["lat"])
                 + '" lon="' + str(v["lon"]) + '" e="' + str(v["utm_e"])
                 + '" n="' + str(v["utm_n"]) + '" sigma="' + str(v["sigma_m"]) + '"/>')
    L.append("  </Vertices>")
    L.append("</VitaCADImovel>")
    return chr(10).join(L) + chr(10)


def vistoria_kml(parcel, zone=0, south=True, datum="SIRGAS2000"):
    from model import geodesy
    z = zone or parcel.zone or 23
    coords = []
    for p in list(parcel.perimeter) + [parcel.perimeter[0]]:
        lat, lon = geodesy.utm_to_latlon(p[0], p[1], z, south, datum)
        coords.append(f"{lon:.9f},{lat:.9f},0")
    cx = sum(p[0] for p in parcel.perimeter) / len(parcel.perimeter)
    cy = sum(p[1] for p in parcel.perimeter) / len(parcel.perimeter)
    lat, lon = geodesy.utm_to_latlon(cx, cy, z, south, datum)
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<kml xmlns="http://www.opengis.net/kml/2.2"><Document>',
         "<name>Vistoria " + escape(parcel.label()) + "</name>",
         "<Placemark><name>" + escape(parcel.label()) + "</name>",
         "<Polygon><outerBoundaryIs><LinearRing><coordinates>",
         " ".join(coords),
         "</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>",
         "<Placemark><name>Centroide</name><Point><coordinates>",
         f"{lon:.9f},{lat:.9f},0",
         "</coordinates></Point></Placemark>",
         "</Document></kml>"]
    return chr(10).join(L), lat, lon


def maps_url(lat, lon, zoom=18):
    return "https://www.google.com/maps/search/?api=1&query=" + f"{lat:.8f},{lon:.8f}"


def earth_url(lat, lon, zoom=18):
    return "https://earth.google.com/web/@" + f"{lat:.8f},{lon:.8f},0a,1000d,35y,0h,0t,0r"
