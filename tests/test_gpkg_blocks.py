import json

import pytest

from core import gpkg, gpkg_bridge as B, gpkg_cmd, uid_ops
from model.cad_model import CADModel
from model.cad_model_topo import CADModelTopo


def mk():
    m = CADModelTopo()
    uid_ops.install_stamping(m, lambda: "draw")
    return m


def make_blocks(m):
    m.current_layer = "0"
    a = [m.line((0, 0), (2, 0)), m.line((2, 0), (2, 1)), m.text((0, 1), "A", 0.5)]
    m.define_block("PORTA", a, (0, 0), "porta simples")
    b = [m.line((0, 0), (0, 3)), m.insert("PORTA", (0, 3), 2.0, 90.0)]
    m.define_block("CONJ", b, (0, 0))
    from model.cad_model_ext import EntityEx                                   # define_block achata inserts; o aninhado vem de DXF/arquivos
    m.blocks["CONJ"].entities.append(EntityEx(id=-9, kind="insert", points=[(0.0, 3.0)], block_name="PORTA", scale=2.0, rotation=90.0))
    m.define_block("SOBRA", [m.line((9, 9), (10, 10))], (9, 9))
    m.current_layer = "PAREDES"


@pytest.fixture
def gp(tmp_path):
    g = gpkg_cmd.create_project(str(tmp_path / "t.gpkg"), 31983)
    yield g
    g.close()


def feats(gp, t):
    return list(gp.iter_features(t))


def geom_of(m, e):
    return [(t.kind, [tuple(round(c, 9) for c in p) for p in t.points], round(t.radius, 9), t.layer, t.text) for t in m.resolve(e)]


def test_export_inserts_as_points_with_block_definitions(gp):
    m = mk()
    make_blocks(m)
    i1 = m.insert("PORTA", (10, 20), 1.5, 30.0)
    i2 = m.insert("CONJ", (50, 0), 1.0, 0.0)
    rep = B.export_model(m, gp)
    pts = {f["props"]["uid"]: f for f in feats(gp, "vc_pontos")}
    f1 = pts[m.entities[i1].uid]
    assert f1["geom"]["coordinates"] == (10.0, 20.0) and f1["props"]["kind"] == "insert" and f1["props"]["layer_cad"] == "PAREDES"
    assert json.loads(f1["props"]["props"]) == {"block": "PORTA", "scale": 1.5, "rotation": 30.0}
    defs = json.loads(gp.get_meta("blocks"))
    assert set(defs) == {"PORTA", "CONJ"}                                   # SOBRA nao e usado; PORTA entra tambem como aninhado de CONJ
    assert defs["PORTA"]["description"] == "porta simples" and len(defs["PORTA"]["entities"]) == 3 and defs["PORTA"]["base"] == [0.0, 0.0]
    assert any(t["kind"] == "insert" and t["block_name"] == "PORTA" for t in defs["CONJ"]["entities"])
    assert "pontos de insercao" in rep.text() and "bloco (insert)" not in rep.skipped


def test_export_only_nested_use_still_exports_dependency(gp):
    m = mk()
    make_blocks(m)
    m.insert("CONJ", (0, 0))
    B.export_model(m, gp)
    assert set(json.loads(gp.get_meta("blocks"))) == {"PORTA", "CONJ"}


def test_roundtrip_into_empty_model_recreates_blocks_and_inserts(gp):
    a = mk()
    make_blocks(a)
    i1 = a.insert("PORTA", (10, 20), 1.5, 30.0)
    i2 = a.insert("CONJ", (50, 0), 2.0, 45.0)
    a.entities[i2].layer = "PORTAS"
    B.export_model(a, gp)
    b = mk()
    items, rep = B.plan_import(b, gp)
    ins = [i for i in items if i["spec"]["kind"] == "insert"]
    assert len(ins) == 2 and all(i["action"] == "new" for i in ins)
    res = B.apply_import(b, items, "merge", json.loads(gp.get_meta("cad_layers")))
    assert set(b.blocks) == {"PORTA", "CONJ"} and len(res["created"]) == 2
    from core.gpkg_blocks import block_signature
    for n in ("PORTA", "CONJ"):
        assert block_signature(b.blocks[n]) == block_signature(a.blocks[n]) and b.blocks[n].description == a.blocks[n].description
    by = {e.uid: e for e in b.entities.values()}
    for src in (i1, i2):
        ea = a.entities[src]
        eb = by[ea.uid]
        assert (eb.kind, eb.block_name, eb.scale, eb.rotation, eb.layer, eb.points) == ("insert", ea.block_name, ea.scale, ea.rotation, ea.layer, ea.points)
        assert geom_of(b, eb) == geom_of(a, ea)                              # a geometria resolvida e identica
    items2, _r = B.plan_import(b, gp)
    assert all(i["action"] == "unchanged" for i in items2)


def test_merge_updates_insert_by_uid_and_unchanged_detection(gp):
    m = mk()
    make_blocks(m)
    i1 = m.insert("PORTA", (10, 20), 1.0, 0.0)
    B.export_model(m, gp)
    f = next(f for f in feats(gp, "vc_pontos") if f["props"]["kind"] == "insert")
    gp.update_feature("vc_pontos", f["fid"], geom={"type": "Point", "coordinates": (11.0, 22.0)},
                      props={"props": json.dumps({"block": "PORTA", "scale": 3.0, "rotation": 90.0})})
    items, rep = B.plan_import(m, gp)
    assert [i["action"] for i in items if i["spec"]["kind"] == "insert"] == ["update"]
    res = B.apply_import(m, items, "merge")
    e = m.entities[i1]
    assert res["updated"] == [i1] and e.points == [(11.0, 22.0)] and (e.scale, e.rotation) == (3.0, 90.0)
    assert all(i["action"] == "unchanged" for i in B.plan_import(m, gp)[0])


def test_existing_block_with_different_definition_is_kept_with_warning(gp):
    a = mk()
    make_blocks(a)
    a.insert("PORTA", (0, 0))
    B.export_model(a, gp)
    b = mk()
    b.current_layer = "0"
    b.define_block("PORTA", [b.line((0, 0), (5, 5))], (0, 0))
    items, rep = B.plan_import(b, gp)
    assert "difere da do desenho" in rep.text()
    res = B.apply_import(b, items, "merge")
    assert len(b.blocks["PORTA"].entities) == 1 and len(res["created"]) == 1                 # definicao do desenho mantida


def test_unknown_block_and_model_without_blocks_are_skipped(gp):
    a = mk()
    make_blocks(a)
    a.insert("PORTA", (0, 0))
    B.export_model(a, gp)
    meta = json.loads(gp.get_meta("blocks"))
    gp.set_meta("blocks", json.dumps({k: v for k, v in meta.items() if k != "PORTA"}))
    items, rep = B.plan_import(mk(), gp)
    assert not [i for i in items if i["spec"]["kind"] == "insert"] and rep.skipped["bloco (insert) sem definicao"] == 1 and "sem definicao" in rep.text()
    gp.set_meta("blocks", "{lixo")
    items, rep = B.plan_import(mk(), gp)
    assert "ilegiveis" in rep.text() and rep.skipped["bloco (insert) sem definicao"] == 1
    gp.set_meta("blocks", json.dumps(meta))
    items, rep = B.plan_import(CADModel(), gp)
    assert not [i for i in items if i["spec"]["kind"] == "insert"] and "modelo sem blocos" in "".join(rep.skipped)


def test_replace_when_uid_kind_changes_and_bad_props(gp):
    m = mk()
    make_blocks(m)
    ln = m.line((0, 0), (1, 1))
    B.export_model(m, gp)
    uid = m.entities[ln].uid
    gp.conn.execute("DELETE FROM vc_limites WHERE uid=?", (uid,))                      # a feicao agora e so o insert, com o mesmo uid
    gp.add_features("vc_pontos", [({"type": "Point", "coordinates": (3.0, 4.0)}, {"uid": uid, "kind": "insert", "layer_cad": "0",
                                                                               "props": json.dumps({"block": "PORTA", "scale": 0, "rotation": "x"})})])
    gp.add_features("vc_pontos", [({"type": "Point", "coordinates": (5.0, 6.0)}, {"uid": "sem-bloco", "kind": "insert", "layer_cad": "0", "props": "{}"})])
    gp.set_meta("blocks", json.dumps({"PORTA": {"base": [0, 0], "description": "", "entities": [{"kind": "line", "points": [[0, 0], [1, 0]]}]}}))
    items, rep = B.plan_import(m, gp)
    acts = {i["spec"]["uid"]: i["action"] for i in items if i["spec"]["kind"] == "insert"}
    assert acts == {uid: "replace"} and "escala/rotacao do insert ilegiveis" in rep.text()
    assert rep.skipped["bloco (insert) invalido"] == 1
    res = B.apply_import(m, items, "merge")
    assert ln in res["removed"] and m.entities[res["created"][0]].kind == "insert" and m.entities[res["created"][0]].scale == 1.0
    assert sum(1 for e in m.entities.values() if getattr(e, "uid", None) == uid) == 1
