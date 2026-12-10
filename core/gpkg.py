# -*- coding: utf-8 -*-
"""VitaCAD - GeoPackage minimo so com sqlite3 (sem shapely/GDAL). Sem Qt. (Onda 1C)

- Cria/abre arquivos .gpkg (OGC GeoPackage 1.3: application_id 'GPKG', user_version 10300), tabelas padrao
  gpkg_spatial_ref_sys / gpkg_contents / gpkg_geometry_columns e camadas de feicoes (POINT, LINESTRING, POLYGON, MULTI*).
- Geometria: dicts estilo GeoJSON {"type": "Point|LineString|Polygon|MultiPoint|MultiLineString|MultiPolygon",
  "coordinates": ...} em 2D ou com Z; codificacao WKB ISO + cabecalho GeoPackage com envelope.
- Transacoes (with gp.transaction()): tudo ou nada; criacao do arquivo e atomica (arquivo temporario + os.replace).
- CRS por camada (srs_id); para CRS diferentes na mesma area use uma camada por CRS.
- Compativel com arquivos criados pelo GDAL/QGIS: registra ST_MinX/ST_MaxX/ST_MinY/ST_MaxY/ST_IsEmpty para que os
  gatilhos do indice espacial (R-tree) continuem funcionando ao gravar. Nao cria indice espacial (fica para depois).
"""
from __future__ import annotations

import math
import os
import re
import sqlite3
import struct
import time
from contextlib import contextmanager

from core import gpkg_crs

APPLICATION_ID = 0x47504B47
USER_VERSION = 10300
SCHEMA_VERSION = 1                                   # esquema proprio do VitaCAD (tabela vitacad_meta)
GEOM_TYPES = ("POINT", "LINESTRING", "POLYGON", "MULTIPOINT", "MULTILINESTRING", "MULTIPOLYGON")
COL_TYPES = {"TEXT": "TEXT", "INTEGER": "INTEGER", "REAL": "REAL", "BOOLEAN": "BOOLEAN", "DATETIME": "DATETIME"}
NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,62}$")
RESERVED_PREFIX = ("gpkg_", "sqlite_", "rtree_", "vitacad_")
_WKB = {"Point": 1, "LineString": 2, "Polygon": 3, "MultiPoint": 4, "MultiLineString": 5, "MultiPolygon": 6}
_WKB_NAME = {v: k for k, v in _WKB.items()}
_ENV_SIZE = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}


class GeoPackageError(Exception):
    pass


class GeometryError(GeoPackageError):
    pass


# ------------------------------------------------------------------ geometria (WKB + cabecalho GeoPackage)
def _coords_ok(c):
    if not isinstance(c, (tuple, list)) or len(c) not in (2, 3):
        raise GeometryError("coordenada deve ter 2 ou 3 valores: %r" % (c,))
    for v in c:
        if not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v):
            raise GeometryError("coordenada invalida: %r" % (c,))
    return len(c)


def _dim_of(geom):
    t, c = geom.get("type"), geom.get("coordinates")
    if t not in _WKB:
        raise GeometryError("tipo de geometria nao suportado: %r" % (t,))
    dims = set()

    def walk(x, depth):
        if depth == 0:
            dims.add(_coords_ok(x))
        else:
            for y in x:
                walk(y, depth - 1)
    depth = {"Point": 0, "LineString": 1, "MultiPoint": 1, "Polygon": 2, "MultiLineString": 2, "MultiPolygon": 3}[t]
    if t == "Point":
        if not c:
            raise GeometryError("Point vazio nao e suportado")
        walk(c, 0)
    else:
        walk(c, depth) if c else None
    if len(dims) > 1:
        raise GeometryError("coordenadas 2D e 3D misturadas")
    return dims.pop() if dims else 2


def _check_shapes(t, c):
    if t == "LineString" and c and len(c) < 2:
        raise GeometryError("LineString precisa de 2 ou mais pontos")
    rings = []
    if t == "Polygon":
        rings = c
    elif t == "MultiPolygon":
        rings = [r for poly in c for r in poly]
    elif t == "MultiLineString":
        for ln in c:
            if len(ln) < 2:
                raise GeometryError("LineString precisa de 2 ou mais pontos")
    for r in rings:
        if len(r) < 4 or tuple(r[0]) != tuple(r[-1]):
            raise GeometryError("anel de poligono precisa ter 4+ pontos e estar fechado (primeiro = ultimo)")


def _wkb(geom, dim):
    t, c = geom["type"], geom["coordinates"]
    code = _WKB[t] + (1000 if dim == 3 else 0)
    out = [struct.pack("<BI", 1, code)]
    fmt = "<%dd" % dim

    def pt(p):
        out.append(struct.pack(fmt, *[float(v) for v in p]))

    def ring_list(rings):
        out.append(struct.pack("<I", len(rings)))
        for r in rings:
            out.append(struct.pack("<I", len(r)))
            for p in r:
                pt(p)
    if t == "Point":
        pt(c)
    elif t == "LineString":
        out.append(struct.pack("<I", len(c)))
        for p in c:
            pt(p)
    elif t == "Polygon":
        ring_list(c)
    elif t == "MultiPoint":
        out.append(struct.pack("<I", len(c)))
        for p in c:
            out.append(_wkb({"type": "Point", "coordinates": p}, dim))
    elif t == "MultiLineString":
        out.append(struct.pack("<I", len(c)))
        for ln in c:
            out.append(_wkb({"type": "LineString", "coordinates": ln}, dim))
    else:
        out.append(struct.pack("<I", len(c)))
        for poly in c:
            out.append(_wkb({"type": "Polygon", "coordinates": poly}, dim))
    return b"".join(out)


def _all_xy(geom):
    t, c = geom["type"], geom["coordinates"]
    if t == "Point":
        yield c[0], c[1]
        return

    def walk(x, depth):
        if depth == 0:
            yield x[0], x[1]
        else:
            for y in x:
                yield from walk(y, depth - 1)
    yield from walk(c, {"LineString": 1, "MultiPoint": 1, "Polygon": 2, "MultiLineString": 2, "MultiPolygon": 3}[t])


def is_empty(geom):
    return geom["type"] != "Point" and not geom["coordinates"]


def pack_geometry(geom, srs_id):
    """Geometria -> BLOB GeoPackage (cabecalho 'GP' + envelope + WKB ISO little-endian)."""
    if not isinstance(geom, dict):
        raise GeometryError("geometria deve ser um dict")
    dim = _dim_of(geom)
    _check_shapes(geom["type"], geom["coordinates"])
    if is_empty(geom):
        return b"GP" + bytes([0, 1 | 16]) + struct.pack("<i", int(srs_id)) + _wkb(geom, dim)
    xs, ys = zip(*_all_xy(geom))
    head = b"GP" + bytes([0, 1 | (1 << 1)]) + struct.pack("<i", int(srs_id)) + struct.pack("<4d", min(xs), max(xs), min(ys), max(ys))
    return head + _wkb(geom, dim)


def _read_wkb(buf, off):
    bo = buf[off]
    e = "<" if bo == 1 else ">"
    code = struct.unpack_from(e + "I", buf, off + 1)[0]
    off += 5
    z = False
    if code & 0x80000000:
        z, code = True, code & 0x0FFFFFFF
    base = code % 1000
    flavor = code // 1000
    if flavor in (1, 3):
        z = True
    if flavor in (2, 3) or (code & 0x40000000):
        raise GeometryError("coordenadas M nao sao suportadas")
    t = _WKB_NAME.get(base)
    if t is None:
        raise GeometryError("tipo WKB nao suportado: %d" % code)
    d = 3 if z else 2

    def pt(o):
        return tuple(struct.unpack_from(e + "%dd" % d, buf, o)), o + 8 * d

    def line(o):
        n = struct.unpack_from(e + "I", buf, o)[0]
        o += 4
        pts = []
        for _ in range(n):
            p, o = pt(o)
            pts.append(p)
        return pts, o
    if t == "Point":
        p, off = pt(off)
        return {"type": t, "coordinates": p}, off
    if t == "LineString":
        pts, off = line(off)
        return {"type": t, "coordinates": pts}, off
    if t == "Polygon":
        n = struct.unpack_from(e + "I", buf, off)[0]
        off += 4
        rings = []
        for _ in range(n):
            r, off = line(off)
            rings.append(r)
        return {"type": t, "coordinates": rings}, off
    n = struct.unpack_from(e + "I", buf, off)[0]
    off += 4
    parts = []
    for _ in range(n):
        g, off = _read_wkb(buf, off)
        parts.append(g["coordinates"])
    return {"type": t, "coordinates": parts}, off


def _header(blob):
    if len(blob) < 8 or blob[:2] != b"GP":
        raise GeometryError("BLOB sem cabecalho GeoPackage ('GP')")
    flags = blob[3]
    if flags & 0x20:
        raise GeometryError("ExtendedGeoPackageBinary nao suportado")
    e = "<" if flags & 1 else ">"
    code = (flags >> 1) & 7
    if code not in _ENV_SIZE:
        raise GeometryError("indicador de envelope invalido: %d" % code)
    srs = struct.unpack_from(e + "i", blob, 4)[0]
    env = None
    if code:
        n = _ENV_SIZE[code] // 8
        vals = struct.unpack_from(e + "%dd" % n, blob, 8)
        env = vals[:4]
    return srs, bool(flags & 16), env, 8 + _ENV_SIZE[code]


def unpack_geometry(blob):
    """BLOB GeoPackage -> (geom ou None se vazia, srs_id)."""
    blob = bytes(blob)
    srs, empty, _env, off = _header(blob)
    if empty:
        try:
            g, _ = _read_wkb(blob, off)
        except Exception:                                   # noqa: BLE001
            return None, srs
        return (None if is_empty(g) or g["type"] == "Point" else g), srs
    g, _ = _read_wkb(blob, off)
    return g, srs


def blob_envelope(blob):
    """(minx, maxx, miny, maxy) ou None se vazia."""
    blob = bytes(blob)
    _srs, empty, env, off = _header(blob)
    if empty:
        return None
    if env is not None:
        return tuple(env)
    g, _ = _read_wkb(blob, off)
    xs, ys = zip(*_all_xy(g))
    return (min(xs), max(xs), min(ys), max(ys))


def _st(idx):
    def f(blob):
        if blob is None:
            return None
        try:
            env = blob_envelope(blob)
        except Exception:                                   # noqa: BLE001
            return None
        return None if env is None else env[idx]
    return f


def _st_is_empty(blob):
    if blob is None:
        return None
    try:
        return 1 if blob_envelope(blob) is None else 0
    except Exception:                                       # noqa: BLE001
        return None


# ------------------------------------------------------------------ banco
def _now():
    t = time.time()
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(t)) + ".%03dZ" % int((t % 1) * 1000)


def _check_name(name, what="nome"):
    if not isinstance(name, str) or not NAME_RE.match(name):
        raise GeoPackageError("%s invalido: %r (use letras, numeros e _; comecando por letra ou _; ate 63 caracteres)" % (what, name))
    if name.lower().startswith(RESERVED_PREFIX):
        raise GeoPackageError("%s reservado: %r" % (what, name))
    return name


def _q(name):
    return '"' + name.replace('"', '""') + '"'


_SCHEMA = [
    "CREATE TABLE gpkg_spatial_ref_sys (srs_name TEXT NOT NULL, srs_id INTEGER PRIMARY KEY, organization TEXT NOT NULL, "
    "organization_coordsys_id INTEGER NOT NULL, definition TEXT NOT NULL, description TEXT)",
    "CREATE TABLE gpkg_contents (table_name TEXT NOT NULL PRIMARY KEY, data_type TEXT NOT NULL, identifier TEXT UNIQUE, "
    "description TEXT DEFAULT '', last_change DATETIME NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')), "
    "min_x DOUBLE, min_y DOUBLE, max_x DOUBLE, max_y DOUBLE, srs_id INTEGER, "
    "CONSTRAINT fk_gc_r_srs_id FOREIGN KEY (srs_id) REFERENCES gpkg_spatial_ref_sys(srs_id))",
    "CREATE TABLE gpkg_geometry_columns (table_name TEXT NOT NULL, column_name TEXT NOT NULL, geometry_type_name TEXT NOT NULL, "
    "srs_id INTEGER NOT NULL, z TINYINT NOT NULL, m TINYINT NOT NULL, CONSTRAINT pk_geom_cols PRIMARY KEY (table_name, column_name), "
    "CONSTRAINT uk_gc_table_name UNIQUE (table_name), CONSTRAINT fk_gc_tn FOREIGN KEY (table_name) REFERENCES gpkg_contents(table_name), "
    "CONSTRAINT fk_gc_srs FOREIGN KEY (srs_id) REFERENCES gpkg_spatial_ref_sys (srs_id))",
    "CREATE TABLE vitacad_meta (key TEXT NOT NULL PRIMARY KEY, value TEXT)",
]


class GeoPackage:
    def __init__(self, conn, path, readonly=False):
        self.conn, self.path, self.readonly = conn, path, readonly
        self._depth = 0

    # ---- abrir / criar / fechar
    @staticmethod
    def _connect(path, readonly):
        if readonly:
            uri = "file:" + os.path.abspath(path).replace("\\", "/").replace("?", "%3f").replace("#", "%23") + "?mode=ro"
            conn = sqlite3.connect(uri, uri=True, isolation_level=None)
        else:
            conn = sqlite3.connect(path, isolation_level=None)
        conn.row_factory = sqlite3.Row
        for nm, idx in (("ST_MinX", 0), ("ST_MaxX", 1), ("ST_MinY", 2), ("ST_MaxY", 3)):
            conn.create_function(nm, 1, _st(idx), deterministic=True)
        conn.create_function("ST_IsEmpty", 1, _st_is_empty, deterministic=True)
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    @classmethod
    def create(cls, path, srs_id=-1, overwrite=False, meta=None):
        """Cria um GeoPackage novo (atomico). srs_id e o CRS padrao registrado no arquivo (-1 = indefinido)."""
        path = os.fspath(path)
        if os.path.exists(path) and not overwrite:
            raise GeoPackageError("o arquivo ja existe: %s" % path)
        if gpkg_crs.crs_info(srs_id) is None:
            raise GeoPackageError("EPSG %s desconhecido: use gpkg_crs.register_custom() ou um dos suportados" % srs_id)
        folder = os.path.dirname(os.path.abspath(path))
        os.makedirs(folder, exist_ok=True)
        tmp = path + ".tmp"
        if os.path.exists(tmp):
            os.remove(tmp)
        conn = cls._connect(tmp, False)
        try:
            conn.execute("PRAGMA application_id=%d" % APPLICATION_ID)
            conn.execute("PRAGMA user_version=%d" % USER_VERSION)
            conn.execute("BEGIN")
            for sql in _SCHEMA:
                conn.execute(sql)
            gp = cls(conn, tmp)
            for code in sorted({-1, 0, 4326, int(srs_id)}):
                gp.ensure_crs(code)
            gp.set_meta("schema_version", str(SCHEMA_VERSION))
            gp.set_meta("created", _now())
            gp.set_meta("default_srs_id", str(int(srs_id)))
            for k, v in (meta or {}).items():
                gp.set_meta(str(k), str(v))
            conn.execute("COMMIT")
            conn.close()
            os.replace(tmp, path)
        except Exception:
            try:
                conn.execute("ROLLBACK")
            except sqlite3.Error:
                pass
            conn.close()
            if os.path.exists(tmp):
                os.remove(tmp)
            raise
        return cls.open(path)

    @classmethod
    def open(cls, path, readonly=False):
        path = os.fspath(path)
        if not os.path.isfile(path):
            raise GeoPackageError("arquivo nao encontrado: %s" % path)
        with open(path, "rb") as fh:
            if fh.read(16) != b"SQLite format 3\x00":
                raise GeoPackageError("nao e um banco SQLite/GeoPackage: %s" % path)
        conn = cls._connect(path, readonly)
        try:
            if conn.execute("PRAGMA application_id").fetchone()[0] != APPLICATION_ID:
                raise GeoPackageError("application_id nao e 'GPKG': nao e um GeoPackage")
            conn.execute("SELECT 1 FROM gpkg_contents LIMIT 1")
        except sqlite3.Error as exc:
            conn.close()
            raise GeoPackageError("GeoPackage invalido: %s" % exc)
        except GeoPackageError:
            conn.close()
            raise
        return cls(conn, path, readonly)

    def close(self):
        if self.conn is not None:
            if self._depth:
                try:
                    self.conn.execute("ROLLBACK")
                except sqlite3.Error:
                    pass
                self._depth = 0
            self.conn.close()
            self.conn = None

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()

    # ---- transacoes (aninhadas contam; so a externa faz COMMIT/ROLLBACK)
    @contextmanager
    def transaction(self):
        if self.readonly:
            raise GeoPackageError("GeoPackage aberto somente para leitura")
        outer = self._depth == 0
        if outer:
            self.conn.execute("BEGIN")
        self._depth += 1
        try:
            yield self
        except BaseException:
            self._depth -= 1
            if outer:
                self.conn.execute("ROLLBACK")
            raise
        self._depth -= 1
        if outer:
            self.conn.execute("COMMIT")

    # ---- metadados proprios e CRS
    def set_meta(self, key, value):
        self.conn.execute("INSERT INTO vitacad_meta(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, value))

    def get_meta(self, key, default=None):
        try:
            r = self.conn.execute("SELECT value FROM vitacad_meta WHERE key=?", (key,)).fetchone()
        except sqlite3.Error:
            return default
        return r[0] if r else default

    def ensure_crs(self, epsg):
        info = gpkg_crs.crs_info(epsg)
        if info is None:
            raise GeoPackageError("EPSG %s desconhecido" % epsg)
        name, org, org_id, wkt = info
        self.conn.execute("INSERT OR IGNORE INTO gpkg_spatial_ref_sys(srs_name,srs_id,organization,organization_coordsys_id,definition,description) "
                          "VALUES(?,?,?,?,?,?)", (name, int(epsg), org, org_id, wkt, None))
        return int(epsg)

    def crs_list(self):
        return [dict(r) for r in self.conn.execute("SELECT srs_id, srs_name, organization, organization_coordsys_id FROM gpkg_spatial_ref_sys ORDER BY srs_id")]

    # ---- camadas
    def layers(self):
        out = []
        for r in self.conn.execute("SELECT c.table_name, c.identifier, c.description, c.min_x, c.min_y, c.max_x, c.max_y, c.srs_id, "
                                   "g.column_name, g.geometry_type_name, g.z FROM gpkg_contents c JOIN gpkg_geometry_columns g "
                                   "ON g.table_name=c.table_name WHERE c.data_type='features' ORDER BY c.table_name"):
            t = r["table_name"]
            out.append({"table": t, "identifier": r["identifier"], "description": r["description"], "geom_column": r["column_name"],
                        "geom_type": r["geometry_type_name"], "z": r["z"], "srs_id": r["srs_id"],
                        "extent": None if r["min_x"] is None else (r["min_x"], r["min_y"], r["max_x"], r["max_y"]),
                        "count": self.conn.execute("SELECT COUNT(*) FROM %s" % _q(t)).fetchone()[0],
                        "columns": self.columns(t, r["column_name"])})
        return out

    def columns(self, table, geom_column="geom"):
        return [(r["name"], r["type"]) for r in self.conn.execute("PRAGMA table_info(%s)" % _q(table))
                if r["name"] not in ("fid", geom_column)]

    def layer(self, name):
        for ly in self.layers():
            if ly["table"] == name:
                return ly
        raise GeoPackageError("camada inexistente: %s" % name)

    def create_layer(self, name, geom_type, srs_id=None, columns=None, description="", z=False, identifier=None):
        _check_name(name, "nome da camada")
        gt = str(geom_type).upper()
        if gt not in GEOM_TYPES:
            raise GeoPackageError("tipo de geometria invalido: %s (use %s)" % (geom_type, ", ".join(GEOM_TYPES)))
        if srs_id is None:
            srs_id = int(self.get_meta("default_srs_id", "-1"))
        cols = []
        for cn, ct in (columns or {}).items():
            _check_name(cn, "nome da coluna")
            if cn.lower() in ("fid", "geom"):
                raise GeoPackageError("coluna reservada: %s" % cn)
            if str(ct).upper() not in COL_TYPES:
                raise GeoPackageError("tipo de coluna invalido: %s (use %s)" % (ct, ", ".join(COL_TYPES)))
            cols.append("%s %s" % (_q(cn), COL_TYPES[str(ct).upper()]))
        with self.transaction():
            if self.conn.execute("SELECT 1 FROM gpkg_contents WHERE lower(table_name)=lower(?)", (name,)).fetchone():
                raise GeoPackageError("a camada ja existe: %s" % name)
            if self.conn.execute("SELECT 1 FROM sqlite_master WHERE lower(name)=lower(?)", (name,)).fetchone():
                raise GeoPackageError("ja existe uma tabela com esse nome: %s" % name)
            self.ensure_crs(srs_id)
            ident = identifier or name
            self.conn.execute("CREATE TABLE %s (fid INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL, geom %s%s)"
                              % (_q(name), gt, "".join(", " + c for c in cols)))
            self.conn.execute("INSERT INTO gpkg_contents(table_name,data_type,identifier,description,last_change,srs_id) VALUES(?,?,?,?,?,?)",
                              (name, "features", ident, description or "", _now(), int(srs_id)))
            self.conn.execute("INSERT INTO gpkg_geometry_columns VALUES(?,?,?,?,?,0)", (name, "geom", gt, int(srs_id), 1 if z else 0))
        return self.layer(name)

    # ---- feicoes
    def _layer_meta(self, layer):
        r = self.conn.execute("SELECT g.geometry_type_name, g.srs_id, g.z, g.column_name FROM gpkg_geometry_columns g "
                              "JOIN gpkg_contents c ON c.table_name=g.table_name WHERE g.table_name=?", (layer,)).fetchone()
        if r is None:
            raise GeoPackageError("camada inexistente: %s" % layer)
        return r["geometry_type_name"], r["srs_id"], r["z"], r["column_name"]

    def _prepare(self, layer, geom, meta):
        gt, srs, z, _col = meta
        if geom is None:
            return None
        blob = pack_geometry(geom, srs)
        got = geom["type"].upper()
        if got != gt:
            raise GeometryError("a camada %s e %s, recebeu %s" % (layer, gt, got))
        if not is_empty(geom) and (3 if z else 2) != _dim_of(geom):
            raise GeometryError("a camada %s e %s: coordenadas devem ser %s" % (layer, "3D" if z else "2D", "3D" if z else "2D"))
        return blob

    def _prop_cols(self, layer):
        return {n for n, _t in self.columns(layer)}

    def add_features(self, layer, features):
        """features: iteravel de (geom|None, props dict). Retorna a lista de fids. Tudo ou nada."""
        meta = self._layer_meta(layer)
        known = self._prop_cols(layer)
        fids = []
        with self.transaction():
            for geom, props in features:
                props = props or {}
                bad = set(props) - known
                if bad:
                    raise GeoPackageError("coluna(s) inexistente(s) em %s: %s" % (layer, ", ".join(sorted(bad))))
                names = ["geom"] + list(props)
                vals = [self._prepare(layer, geom, meta)] + [self._val(v) for v in props.values()]
                cur = self.conn.execute("INSERT INTO %s (%s) VALUES (%s)" % (_q(layer), ",".join(_q(n) for n in names), ",".join("?" * len(names))), vals)
                fids.append(cur.lastrowid)
            self._touch(layer)
        return fids

    @staticmethod
    def _val(v):
        if isinstance(v, bool):
            return 1 if v else 0
        if isinstance(v, (int, float, str, bytes)) or v is None:
            return v
        raise GeoPackageError("valor de atributo nao suportado: %r" % (v,))

    def update_feature(self, layer, fid, geom=False, props=None):
        """geom=False mantem a geometria; geom=None grava NULL. props: so os campos informados mudam."""
        meta = self._layer_meta(layer)
        known = self._prop_cols(layer)
        props = props or {}
        bad = set(props) - known
        if bad:
            raise GeoPackageError("coluna(s) inexistente(s) em %s: %s" % (layer, ", ".join(sorted(bad))))
        sets, vals = [], []
        if geom is not False:
            sets.append('"geom"=?')
            vals.append(self._prepare(layer, geom, meta))
        for k, v in props.items():
            sets.append("%s=?" % _q(k))
            vals.append(self._val(v))
        if not sets:
            return False
        with self.transaction():
            n = self.conn.execute("UPDATE %s SET %s WHERE fid=?" % (_q(layer), ",".join(sets)), vals + [int(fid)]).rowcount
            self._touch(layer)
        return n > 0

    def delete_feature(self, layer, fid):
        self._layer_meta(layer)
        with self.transaction():
            n = self.conn.execute("DELETE FROM %s WHERE fid=?" % _q(layer), (int(fid),)).rowcount
            self._touch(layer)
        return n > 0

    def _row(self, r):
        d = dict(r)
        blob = d.pop("geom", None)
        fid = d.pop("fid")
        g = unpack_geometry(blob)[0] if blob is not None else None
        for k, v in list(d.items()):
            if v is not None and isinstance(v, int) and k in self._bool_cols:
                d[k] = bool(v)
        return {"fid": fid, "geom": g, "props": d}

    def _load_bool_cols(self, layer):
        self._bool_cols = {n for n, t in self.columns(layer) if str(t).upper() == "BOOLEAN"}

    def get_feature(self, layer, fid):
        self._layer_meta(layer)
        self._load_bool_cols(layer)
        r = self.conn.execute("SELECT * FROM %s WHERE fid=?" % _q(layer), (int(fid),)).fetchone()
        return self._row(r) if r else None

    def iter_features(self, layer, bbox=None, where=None, params=()):
        """Itera feicoes; bbox=(minx,miny,maxx,maxy) filtra pelo envelope; where = SQL (use ? e params)."""
        self._layer_meta(layer)
        self._load_bool_cols(layer)
        cur = self.conn.execute("SELECT * FROM %s%s ORDER BY fid" % (_q(layer), " WHERE " + where if where else ""), tuple(params))
        for r in cur:
            if bbox is not None:
                env = blob_envelope(r["geom"]) if r["geom"] is not None else None
                if env is None or env[1] < bbox[0] or env[0] > bbox[2] or env[3] < bbox[1] or env[2] > bbox[3]:
                    continue
            yield self._row(r)

    def count(self, layer):
        self._layer_meta(layer)
        return self.conn.execute("SELECT COUNT(*) FROM %s" % _q(layer)).fetchone()[0]

    def _touch(self, layer):
        """Atualiza extensao e data da camada (dentro da transacao)."""
        minx = miny = maxx = maxy = None
        for (blob,) in self.conn.execute("SELECT geom FROM %s WHERE geom IS NOT NULL" % _q(layer)):
            env = blob_envelope(blob)
            if env is None:
                continue
            minx = env[0] if minx is None else min(minx, env[0])
            maxx = env[1] if maxx is None else max(maxx, env[1])
            miny = env[2] if miny is None else min(miny, env[2])
            maxy = env[3] if maxy is None else max(maxy, env[3])
        self.conn.execute("UPDATE gpkg_contents SET min_x=?,min_y=?,max_x=?,max_y=?,last_change=? WHERE table_name=?",
                          (minx, miny, maxx, maxy, _now(), layer))

    # ---- verificacao e resumo
    def check(self):
        """Lista de problemas encontrados (vazia = OK)."""
        probs = []
        c = self.conn
        if c.execute("PRAGMA application_id").fetchone()[0] != APPLICATION_ID:
            probs.append("application_id diferente de 'GPKG'")
        uv = c.execute("PRAGMA user_version").fetchone()[0]
        if uv < 10200:
            probs.append("user_version %d (esperado >= 10200)" % uv)
        res = c.execute("PRAGMA integrity_check").fetchall()
        if [r[0] for r in res] != ["ok"]:
            probs += ["integrity_check: %s" % r[0] for r in res[:5]]
        for r in c.execute("PRAGMA foreign_key_check").fetchall():
            probs.append("foreign_key_check: tabela %s linha %s -> %s" % (r[0], r[1], r[2]))
        srs = {r[0] for r in c.execute("SELECT srs_id FROM gpkg_spatial_ref_sys")}
        for need in (-1, 0, 4326):
            if need not in srs:
                probs.append("gpkg_spatial_ref_sys sem srs_id %d" % need)
        tables = {r[0].lower() for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        for row in c.execute("SELECT table_name, data_type, srs_id FROM gpkg_contents"):
            t = row["table_name"]
            if t.lower() not in tables:
                probs.append("gpkg_contents cita a tabela inexistente %s" % t)
                continue
            if row["srs_id"] is not None and row["srs_id"] not in srs:
                probs.append("%s: srs_id %s nao cadastrado" % (t, row["srs_id"]))
            if row["data_type"] != "features":
                continue
            g = c.execute("SELECT column_name, geometry_type_name, srs_id FROM gpkg_geometry_columns WHERE table_name=?", (t,)).fetchone()
            if g is None:
                probs.append("%s: sem linha em gpkg_geometry_columns" % t)
                continue
            bad = 0
            for fid, blob in c.execute("SELECT fid, %s FROM %s" % (_q(g["column_name"]), _q(t))):
                if blob is None:
                    continue
                try:
                    geom, s = unpack_geometry(blob)
                    if s != g["srs_id"]:
                        raise GeometryError("srs_id %s difere da camada (%s)" % (s, g["srs_id"]))
                    if geom is not None and geom["type"].upper() != g["geometry_type_name"].upper() and g["geometry_type_name"].upper() != "GEOMETRY":
                        raise GeometryError("tipo %s difere de %s" % (geom["type"], g["geometry_type_name"]))
                except (GeoPackageError, struct.error) as exc:
                    bad += 1
                    if bad <= 3:
                        probs.append("%s fid %s: %s" % (t, fid, exc))
            if bad > 3:
                probs.append("%s: mais %d feicao(oes) com geometria invalida" % (t, bad - 3))
        return probs

    def info(self):
        size = os.path.getsize(self.path) if os.path.exists(self.path) else 0
        return {"path": self.path, "size": size, "layers": self.layers(), "crs": self.crs_list(),
                "meta": {r[0]: r[1] for r in self.conn.execute("SELECT key,value FROM vitacad_meta")} if "vitacad_meta" in
                {x[0] for x in self.conn.execute("SELECT name FROM sqlite_master WHERE type='table'")} else {}}
