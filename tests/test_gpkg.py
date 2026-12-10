import os
import sqlite3
import struct

import pytest

from core import gpkg as G

RING = [(0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0), (0.0, 0.0)]
POLY = {"type": "Polygon", "coordinates": [RING]}


# ---------------------------------------------------------------- geometria
@pytest.mark.parametrize("geom", [
    {"type": "Point", "coordinates": (1.5, -2.5)},
    {"type": "Point", "coordinates": (1.0, 2.0, 3.0)},
    {"type": "LineString", "coordinates": [(0.0, 0.0), (1.0, 1.0), (2.0, 0.0)]},
    {"type": "LineString", "coordinates": [(0.0, 0.0, 1.0), (1.0, 1.0, 2.0)]},
    POLY,
    {"type": "Polygon", "coordinates": [RING, [(2.0, 2.0), (4.0, 2.0), (4.0, 4.0), (2.0, 2.0)]]},
    {"type": "MultiPoint", "coordinates": [(0.0, 0.0), (5.0, 5.0)]},
    {"type": "MultiLineString", "coordinates": [[(0.0, 0.0), (1.0, 1.0)], [(5.0, 5.0), (6.0, 7.0)]]},
    {"type": "MultiPolygon", "coordinates": [[RING], [[(20.0, 20.0), (30.0, 20.0), (30.0, 30.0), (20.0, 20.0)]]]},
])
def test_pack_unpack_roundtrip(geom):
    blob = G.pack_geometry(geom, 31983)
    g, srs = G.unpack_geometry(blob)
    assert srs == 31983 and g["type"] == geom["type"]

    def norm(x):
        return [norm(y) for y in x] if isinstance(x, (list, tuple)) and x and isinstance(x[0], (list, tuple)) else list(x)
    assert norm(g["coordinates"]) == norm(geom["coordinates"])


def test_header_layout_and_envelope():
    blob = G.pack_geometry(POLY, 4326)
    assert blob[:2] == b"GP" and blob[2] == 0 and blob[3] == 0b11
    assert struct.unpack_from("<i", blob, 4)[0] == 4326
    assert struct.unpack_from("<4d", blob, 8) == (0.0, 10.0, 0.0, 10.0)
    assert blob[40] == 1 and struct.unpack_from("<I", blob, 41)[0] == 3                 # WKB little-endian, Polygon
    assert G.blob_envelope(blob) == (0.0, 10.0, 0.0, 10.0)
    z = G.pack_geometry({"type": "Point", "coordinates": (1.0, 2.0, 3.0)}, 0)
    assert struct.unpack_from("<I", z, 41)[0] == 1001                                   # ISO Z


def test_empty_geometry():
    e = {"type": "MultiPolygon", "coordinates": []}
    blob = G.pack_geometry(e, 31983)
    assert blob[3] & 16 and G.unpack_geometry(blob) == (None, 31983) and G.blob_envelope(blob) is None


def test_big_endian_wkb_is_read():
    wkb = struct.pack(">BIdd", 0, 1, 7.0, 8.0)
    blob = b"GP" + bytes([0, 0]) + struct.pack("<i", 0) + wkb
    assert G.unpack_geometry(blob)[0]["coordinates"] == (7.0, 8.0)
    assert G.blob_envelope(blob) == (7.0, 7.0, 8.0, 8.0)                               # sem envelope: calcula


@pytest.mark.parametrize("geom", [
    {"type": "Point", "coordinates": ()}, {"type": "Point", "coordinates": (1.0, float("nan"))},
    {"type": "Point", "coordinates": (1.0,)}, {"type": "Point", "coordinates": (True, 1.0)},
    {"type": "LineString", "coordinates": [(0.0, 0.0)]}, {"type": "Polygon", "coordinates": [[(0, 0), (1, 0), (1, 1)]]},
    {"type": "Polygon", "coordinates": [[(0, 0), (1, 0), (1, 1), (0, 1)]]},                 # anel aberto
    {"type": "LineString", "coordinates": [(0, 0), (1, 1, 5)]}, {"type": "Circle", "coordinates": (0, 0)},
    {"type": "MultiLineString", "coordinates": [[(0, 0)]]},
])
def test_invalid_geometries_rejected(geom):
    with pytest.raises(G.GeometryError):
        G.pack_geometry(geom, 0)


def test_bad_blobs():
    for blob in (b"", b"XX" + bytes(10), b"GP" + bytes([0, 0x20]) + bytes(20), b"GP" + bytes([0, 0b1110]) + bytes(20)):
        with pytest.raises(G.GeometryError):
            G.unpack_geometry(blob)
    with pytest.raises(G.GeometryError):
        G.unpack_geometry(b"GP" + bytes([0, 0]) + struct.pack("<i", 0) + struct.pack("<BI", 1, 2001) + bytes(16))   # M


# ---------------------------------------------------------------- arquivo
@pytest.fixture
def gp(tmp_path):
    g = G.GeoPackage.create(str(tmp_path / "t.gpkg"), srs_id=31983, meta={"projeto": "Obra X"})
    yield g
    g.close()


def test_create_standard_structure(tmp_path):
    p = str(tmp_path / "n" / "a.gpkg")
    with G.GeoPackage.create(p, srs_id=31983) as g:
        assert g.conn.execute("PRAGMA application_id").fetchone()[0] == 0x47504B47
        assert g.conn.execute("PRAGMA user_version").fetchone()[0] == 10300
        assert [c["srs_id"] for c in g.crs_list()] == [-1, 0, 4326, 31983]
        assert g.get_meta("default_srs_id") == "31983" and g.get_meta("schema_version") == "1" and g.get_meta("nada", "x") == "x"
        assert g.check() == [] and g.layers() == []
    assert not os.path.exists(p + ".tmp") and open(p, "rb").read(16) == b"SQLite format 3\x00"
    with pytest.raises(G.GeoPackageError):
        G.GeoPackage.create(p)
    G.GeoPackage.create(p, overwrite=True).close()
    with pytest.raises(G.GeoPackageError):
        G.GeoPackage.create(str(tmp_path / "b.gpkg"), srs_id=5880)
    assert not os.path.exists(str(tmp_path / "b.gpkg")) and not os.path.exists(str(tmp_path / "b.gpkg.tmp"))


def test_open_rejects_non_gpkg(tmp_path):
    (tmp_path / "x.gpkg").write_bytes(b"isto nao e sqlite")
    with pytest.raises(G.GeoPackageError):
        G.GeoPackage.open(str(tmp_path / "x.gpkg"))
    with pytest.raises(G.GeoPackageError):
        G.GeoPackage.open(str(tmp_path / "nao.gpkg"))
    c = sqlite3.connect(str(tmp_path / "s.sqlite"))
    c.execute("create table t(a)")
    c.commit()
    c.close()
    with pytest.raises(G.GeoPackageError):
        G.GeoPackage.open(str(tmp_path / "s.sqlite"))


def test_layer_creation_rules(gp):
    ly = gp.create_layer("vc_parcelas", "polygon", columns={"uid": "TEXT", "area": "REAL", "ativo": "BOOLEAN", "n": "INTEGER", "quando": "DATETIME"})
    assert ly["geom_type"] == "POLYGON" and ly["srs_id"] == 31983 and ly["count"] == 0 and ly["z"] == 0
    assert [c[0] for c in ly["columns"]] == ["uid", "area", "ativo", "n", "quando"]
    for bad_name in ("1abc", "a b", "gpkg_x", "rtree_x", "sqlite_x", "vitacad_x", "a-b", "x" * 64, ""):
        with pytest.raises(G.GeoPackageError):
            gp.create_layer(bad_name, "POINT")
    with pytest.raises(G.GeoPackageError):
        gp.create_layer("VC_PARCELAS", "POINT")                                           # duplicada sem diferenciar caixa
    with pytest.raises(G.GeoPackageError):
        gp.create_layer("outra", "CIRCLE")
    with pytest.raises(G.GeoPackageError):
        gp.create_layer("outra", "POINT", columns={"geom": "TEXT"})
    with pytest.raises(G.GeoPackageError):
        gp.create_layer("outra", "POINT", columns={"x": "BLOBX"})
    with pytest.raises(G.GeoPackageError):
        gp.create_layer("outra", "POINT", srs_id=99999)
    assert [x["table"] for x in gp.layers()] == ["vc_parcelas"]                          # falhas nao deixam lixo
    other = gp.create_layer("lat", "POINT", srs_id=4326)
    assert other["srs_id"] == 4326 and 4326 in [c["srs_id"] for c in gp.crs_list()]


def test_feature_crud_and_extent(gp):
    gp.create_layer("p", "POLYGON", columns={"uid": "TEXT", "area": "REAL", "ativo": "BOOLEAN"})
    fids = gp.add_features("p", [(POLY, {"uid": "a", "area": 100.0, "ativo": True}),
                                 ({"type": "Polygon", "coordinates": [[(20.0, 20.0), (30.0, 20.0), (30.0, 25.0), (20.0, 20.0)]]}, {"uid": "b", "ativo": False}),
                                 (None, {"uid": "sem-geom"})])
    assert fids == [1, 2, 3] and gp.count("p") == 3
    assert gp.layer("p")["extent"] == (0.0, 0.0, 30.0, 25.0)
    f = gp.get_feature("p", 1)
    assert f["props"] == {"uid": "a", "area": 100.0, "ativo": True} and f["geom"]["type"] == "Polygon"
    assert gp.get_feature("p", 2)["props"]["ativo"] is False and gp.get_feature("p", 3)["geom"] is None
    assert gp.get_feature("p", 99) is None
    assert gp.update_feature("p", 1, props={"area": 99.5}) and gp.get_feature("p", 1)["props"]["area"] == 99.5
    assert gp.get_feature("p", 1)["geom"] is not False
    assert gp.update_feature("p", 2, geom=None) and gp.get_feature("p", 2)["geom"] is None
    assert gp.layer("p")["extent"] == (0.0, 0.0, 10.0, 10.0)                              # extensao encolhe
    assert gp.update_feature("p", 3, geom=POLY) and gp.update_feature("p", 1) is False
    assert gp.update_feature("p", 777, props={"uid": "x"}) is False
    assert gp.delete_feature("p", 3) and not gp.delete_feature("p", 3) and gp.count("p") == 2
    assert [f["fid"] for f in gp.iter_features("p", where="uid=?", params=("a",))] == [1]
    assert [f["fid"] for f in gp.iter_features("p", bbox=(5, 5, 6, 6))] == [1]
    assert [f["fid"] for f in gp.iter_features("p", bbox=(100, 100, 200, 200))] == []
    assert gp.check() == []


def test_type_and_dimension_enforced(gp):
    gp.create_layer("pt", "POINT")
    gp.create_layer("pz", "POINT", z=True)
    with pytest.raises(G.GeometryError):
        gp.add_features("pt", [(POLY, {})])
    with pytest.raises(G.GeometryError):
        gp.add_features("pt", [({"type": "Point", "coordinates": (1.0, 2.0, 3.0)}, {})])
    with pytest.raises(G.GeometryError):
        gp.add_features("pz", [({"type": "Point", "coordinates": (1.0, 2.0)}, {})])
    gp.add_features("pz", [({"type": "Point", "coordinates": (1.0, 2.0, 3.0)}, {})])
    with pytest.raises(G.GeoPackageError):
        gp.add_features("pt", [({"type": "Point", "coordinates": (1.0, 2.0)}, {"nao_existe": 1})])
    with pytest.raises(G.GeoPackageError):
        gp.add_features("inexistente", [])
    gp.create_layer("pa", "POINT", columns={"x": "TEXT"})
    with pytest.raises(G.GeoPackageError):
        gp.add_features("pa", [({"type": "Point", "coordinates": (1.0, 2.0)}, {"x": object()})])
    assert gp.count("pa") == 0
    assert gp.count("pt") == 0 and gp.count("pz") == 1


def test_transaction_all_or_nothing(gp):
    gp.create_layer("pt", "POINT", columns={"n": "INTEGER"})
    good = {"type": "Point", "coordinates": (1.0, 2.0)}
    with pytest.raises(G.GeometryError):
        gp.add_features("pt", [(good, {"n": 1}), (good, {"n": 2}), ({"type": "Point", "coordinates": ()}, {"n": 3})])
    assert gp.count("pt") == 0                                                            # lote inteiro revertido
    with pytest.raises(RuntimeError):
        with gp.transaction():
            gp.create_layer("outra", "POINT")
            gp.add_features("pt", [(good, {"n": 9})])
            raise RuntimeError("falha no meio")
    assert gp.count("pt") == 0 and [x["table"] for x in gp.layers()] == ["pt"]
    with gp.transaction():                                                                # aninhada: so a externa grava
        gp.add_features("pt", [(good, {"n": 1})])
        with pytest.raises(G.GeometryError):
            gp.add_features("pt", [({"type": "Point", "coordinates": ()}, {})])
    assert gp.conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1


def test_readonly_and_reopen(tmp_path):
    p = str(tmp_path / "r.gpkg")
    with G.GeoPackage.create(p, srs_id=4674) as g:
        g.create_layer("pt", "POINT", columns={"uid": "TEXT"})
        g.add_features("pt", [({"type": "Point", "coordinates": (1.0, 2.0)}, {"uid": "u"})])
    with G.GeoPackage.open(p, readonly=True) as g:
        assert g.count("pt") == 1 and g.layer("pt")["srs_id"] == 4674 and g.info()["meta"]["default_srs_id"] == "4674"
        with pytest.raises(G.GeoPackageError):
            g.add_features("pt", [({"type": "Point", "coordinates": (3.0, 4.0)}, {"uid": "v"})])
    with G.GeoPackage.open(p) as g:
        g.add_features("pt", [({"type": "Point", "coordinates": (3.0, 4.0)}, {"uid": "v"})])
        assert g.count("pt") == 2 and g.info()["size"] > 0


def test_check_detects_problems(tmp_path):
    p = str(tmp_path / "c.gpkg")
    with G.GeoPackage.create(p, srs_id=31983) as g:
        g.create_layer("pt", "POINT")
        g.add_features("pt", [({"type": "Point", "coordinates": (1.0, 2.0)}, {})])
        g.conn.execute("UPDATE pt SET geom=? WHERE fid=1", (b"lixo-lixo-lixo",))
        g.conn.execute("INSERT INTO pt(geom) VALUES (?)", (G.pack_geometry({"type": "Point", "coordinates": (1.0, 2.0)}, 4326),))
        g.conn.execute("INSERT INTO pt(geom) VALUES (?)", (G.pack_geometry(POLY, 31983),))
        probs = g.check()
        assert any("fid 1" in x for x in probs) and any("srs_id 4326" in x for x in probs) and any("difere de POINT" in x or "tipo Polygon" in x for x in probs)
        g.conn.execute("DELETE FROM gpkg_geometry_columns")
        assert any("sem linha em gpkg_geometry_columns" in x for x in g.check())
        g.conn.execute("DROP TABLE pt")
        assert any("tabela inexistente" in x for x in g.check())


# ---------------------------------------------------------------- compatibilidade com GDAL/QGIS (so se houver geopandas)
gpd = pytest.importorskip("geopandas")
shapely = pytest.importorskip("shapely")
pytest.importorskip("pyogrio")


def test_gdal_reads_our_file(tmp_path):
    p = str(tmp_path / "ours.gpkg")
    with G.GeoPackage.create(p, srs_id=31983) as g:
        g.create_layer("vc_parcelas", "POLYGON", columns={"uid": "TEXT", "area": "REAL", "ativo": "BOOLEAN", "n": "INTEGER"})
        g.create_layer("vc_limites", "LINESTRING", columns={"uid": "TEXT"})
        g.create_layer("vc_pontos", "POINT", srs_id=4326, columns={"uid": "TEXT"})
        g.create_layer("vc_z", "POINT", z=True)
        g.add_features("vc_parcelas", [(POLY, {"uid": "u1", "area": 100.0, "ativo": True, "n": 3})])
        g.add_features("vc_limites", [({"type": "LineString", "coordinates": [(0.0, 0.0), (5.0, 5.0), (9.0, 1.0)]}, {"uid": "l1"})])
        g.add_features("vc_pontos", [({"type": "Point", "coordinates": (-46.6, -23.5)}, {"uid": "p1"})])
        g.add_features("vc_z", [({"type": "Point", "coordinates": (1.0, 2.0, 3.0)}, {})])
        assert g.check() == []
    df = gpd.read_file(p, layer="vc_parcelas")
    assert df.crs.to_epsg() == 31983 and df.geometry.iloc[0].equals(shapely.Polygon(RING)) and df.geometry.iloc[0].area == 100.0
    assert df.drop(columns="geometry").to_dict("records") == [{"uid": "u1", "area": 100.0, "ativo": True, "n": 3}]
    assert gpd.read_file(p, layer="vc_pontos").crs.to_epsg() == 4326
    assert gpd.read_file(p, layer="vc_limites").geometry.iloc[0].length == pytest.approx(9.0 * 0 + shapely.LineString([(0, 0), (5, 5), (9, 1)]).length)
    z = gpd.read_file(p, layer="vc_z").geometry.iloc[0]
    assert z.has_z and z.z == 3.0


def test_we_read_and_edit_gdal_file_with_spatial_index(tmp_path):
    p = str(tmp_path / "gdal.gpkg")
    df = gpd.GeoDataFrame({"nome": ["a", "b"], "v": [1.5, 2.5]},
                          geometry=[shapely.Polygon(RING), shapely.MultiPolygon([shapely.Polygon(RING)])], crs=31983)
    df.to_file(p, layer="g", driver="GPKG")
    with G.GeoPackage.open(p) as g:
        assert g.check() == []
        ly = g.layer("g")
        assert ly["geom_type"] == "MULTIPOLYGON" and ly["srs_id"] == 31983 and ly["count"] == 2 and ly["extent"] == (0.0, 0.0, 10.0, 10.0)
        assert [f["props"]["nome"] for f in g.iter_features("g")] == ["a", "b"]
        assert any(r[0].startswith("rtree_g_") for r in g.conn.execute("SELECT name FROM sqlite_master WHERE name LIKE 'rtree_%'"))
        mp = {"type": "MultiPolygon", "coordinates": [[[(50.0, 50.0), (60.0, 50.0), (60.0, 60.0), (50.0, 50.0)]]]}
        (fid,) = g.add_features("g", [(mp, {"nome": "c", "v": 3.5})])          # gatilhos do R-tree chamam ST_* (registradas)
        g.update_feature("g", fid, props={"v": 9.0})
        g.delete_feature("g", 1)
        assert g.check() == [] and g.count("g") == 2
    out = gpd.read_file(p, layer="g")
    assert sorted(out["nome"]) == ["b", "c"] and out.loc[out["nome"] == "c", "v"].iloc[0] == 9.0
    assert out.total_bounds.tolist() == [0.0, 0.0, 60.0, 60.0]
    import sqlite3 as s3
    c = s3.connect(p)
    assert c.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    c.close()
