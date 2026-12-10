# -*- coding: utf-8 -*-
"""VitaCAD - definicoes de CRS (WKT1) para o GeoPackage, sem pyproj. Sem Qt.

Suportados: 4326 (WGS 84), 4674 (SIRGAS 2000), 4618 (SAD69), UTM sul do Brasil nos tres datums
(SIRGAS 2000: 31978-31985 = zonas 18S-25S; SAD69: 29188-29195 = 18S-25S; WGS 84: 32718-32725 = 18S-25S),
alem de qualquer zona UTM WGS 84 (32601-32660 N, 32701-32760 S). Outros EPSG: register_custom() com o WKT do usuario.
Codigos especiais: -1 (cartesiano indefinido) e 0 (geografico indefinido), exigidos pelo padrao.
"""
from __future__ import annotations

_WGS84 = ('GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",6378137,298.257223563,AUTHORITY["EPSG","7030"]],'
          'AUTHORITY["EPSG","6326"]],PRIMEM["Greenwich",0,AUTHORITY["EPSG","8901"]],'
          'UNIT["degree",0.0174532925199433,AUTHORITY["EPSG","9122"]],AUTHORITY["EPSG","4326"]]')
_SIRGAS = ('GEOGCS["SIRGAS 2000",DATUM["Sistema_de_Referencia_Geocentrico_para_las_AmericaS_2000",'
           'SPHEROID["GRS 1980",6378137,298.257222101,AUTHORITY["EPSG","7019"]],AUTHORITY["EPSG","6674"]],'
           'PRIMEM["Greenwich",0,AUTHORITY["EPSG","8901"]],UNIT["degree",0.0174532925199433,AUTHORITY["EPSG","9122"]],'
           'AUTHORITY["EPSG","4674"]]')
_SAD69 = ('GEOGCS["SAD69",DATUM["South_American_Datum_1969",SPHEROID["GRS 1967 Modified",6378160,298.25,'
          'AUTHORITY["EPSG","7050"]],AUTHORITY["EPSG","6618"]],PRIMEM["Greenwich",0,AUTHORITY["EPSG","8901"]],'
          'UNIT["degree",0.0174532925199433,AUTHORITY["EPSG","9122"]],AUTHORITY["EPSG","4618"]]')
GEOGRAPHIC = {4326: ("WGS 84", _WGS84), 4674: ("SIRGAS 2000", _SIRGAS), 4618: ("SAD69", _SAD69)}
UTM_BRASIL = {}                                    # epsg -> (nome base, geogcs, zona, sul)
for _z in range(18, 26):
    UTM_BRASIL[31978 + _z - 18] = ("SIRGAS 2000", _SIRGAS, _z, True)
    UTM_BRASIL[29188 + _z - 18] = ("SAD69", _SAD69, _z, True)
_custom = {}


def _utm_wkt(code, base, geogcs, zone, south):
    name = "%s / UTM zone %d%s" % (base, zone, "S" if south else "N")
    wkt = ('PROJCS["%s",%s,PROJECTION["Transverse_Mercator"],PARAMETER["latitude_of_origin",0],'
           'PARAMETER["central_meridian",%d],PARAMETER["scale_factor",0.9996],PARAMETER["false_easting",500000],'
           'PARAMETER["false_northing",%d],UNIT["metre",1,AUTHORITY["EPSG","9001"]],AXIS["Easting",EAST],'
           'AXIS["Northing",NORTH],AUTHORITY["EPSG","%d"]]') % (name, geogcs, zone * 6 - 183, 10000000 if south else 0, code)
    return name, wkt


def crs_info(epsg):
    """(nome, organizacao, id, wkt) ou None se desconhecido."""
    e = int(epsg)
    if e == -1:
        return ("Undefined Cartesian SRS", "NONE", -1, "undefined")
    if e == 0:
        return ("Undefined Geographic SRS", "NONE", 0, "undefined")
    if e in _custom:
        name, wkt = _custom[e]
        return (name, "EPSG", e, wkt)
    if e in GEOGRAPHIC:
        name, wkt = GEOGRAPHIC[e]
        return (name, "EPSG", e, wkt)
    if e in UTM_BRASIL:
        name, wkt = _utm_wkt(e, *UTM_BRASIL[e])
        return (name, "EPSG", e, wkt)
    if 32601 <= e <= 32660 or 32701 <= e <= 32760:
        south = e >= 32701
        zone = e - (32700 if south else 32600)
        name, wkt = _utm_wkt(e, "WGS 84", _WGS84, zone, south)
        return (name, "EPSG", e, wkt)
    return None


def register_custom(epsg, name, wkt):
    """Cadastra um CRS fora da lista (o usuario fornece o WKT). Nao sobrescreve os embutidos."""
    e = int(epsg)
    if e in (-1, 0) or crs_info(e) is not None and e not in _custom:
        raise ValueError("EPSG %d ja e conhecido." % e)
    if not str(wkt).strip().startswith(("GEOGCS[", "PROJCS[", "GEODCRS[", "PROJCRS[", "COMPD_CS[", "BOUNDCRS[")):
        raise ValueError("WKT invalido: deve comecar com GEOGCS[, PROJCS[ ou equivalente.")
    _custom[e] = (str(name).strip() or ("EPSG:%d" % e), str(wkt).strip())


def supported():
    """Lista [(epsg, nome)] dos CRS embutidos (inclui os cadastrados)."""
    codes = sorted(set(GEOGRAPHIC) | set(UTM_BRASIL) | set(_custom))
    return [(c, crs_info(c)[0]) for c in codes]
