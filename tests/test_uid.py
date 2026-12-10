"""Onda 1A/1B - uid, XDATA e proveniencia (logica pura)."""
import json

import pytest

from core import dxf, provenance as prov, uid_ops as U
from core.seed import seed_project
from model.cad_model_ext import CADModelEx as Model


def mk(origin="seed"):
    m = Model()
    U.install_stamping(m, lambda: origin)
    seed_project(m, 0)
    return m


def test_new_entities_get_uid_and_origin():
    m = mk()
    assert all(getattr(e, "uid", None) for e in m.entities.values())
    assert len({e.uid for e in m.entities.values()}) == len(m.entities)
    assert {e.origin for e in m.entities.values()} == {"seed"}


def test_copy_gets_new_uid_original_keeps():
    m = mk()
    eid = next(iter(m.entities))
    u0 = m.entities[eid].uid
    new = m.copy([eid], 5.0, 5.0)
    assert m.entities[new[0]].uid == u0                       # deepcopy herda
    n_new, n_dup = U.ensure_uids(m, lambda: "cmd:COPY")
    assert n_dup == 1 and m.entities[eid].uid == u0
    assert m.entities[new[0]].uid != u0 and m.entities[new[0]].origin == "cmd:COPY"


def test_snapshot_restore_keeps_uids():
    m = mk()
    uids = {i: e.uid for i, e in m.entities.items()}
    snap = m.snapshot()
    m.erase(list(m.entities)[:3])
    m.restore(snap)
    assert {i: e.uid for i, e in m.entities.items()} == uids


def test_find_and_index_and_describe():
    m = mk()
    eid = sorted(m.entities)[5]
    u = m.entities[eid].uid
    assert U.find(m, u[:8]) == [eid] and U.find(m, "{" + u.upper() + "}") == [eid]
    assert U.find(m, "ab") == []
    assert U.index(m)[u] == eid and U.uids_of(m, [eid]) == [u]
    assert any(u in ln for ln in U.describe(m, eid))


def test_xdata_roundtrip_matches_uids_and_loads_in_old_reader():
    from model.cad_model import CADModel
    m = mk()
    m.dimension("aligned", (0, 0), (10, 0), (5, 3), 10.0)
    text = U.dumps_with_xdata(m, dxf)
    assert "VITACAD" in text and text.count("uid:") >= 16
    s_plain = dxf.loads(dxf.dumps(m), CADModel())
    assert dxf.loads(text, CADModel()) == s_plain             # leitor antigo ignora XDATA
    m2 = Model()
    U.install_stamping(m2, lambda: "imp")
    before = set(m2.entities)
    dxf.loads(text, m2)
    new_ids = sorted(set(m2.entities) - before)
    matched, total, with_uid = U.apply_xdata(m2, text, new_ids)
    simple = {e.uid for e in m.entities.values() if e.kind in ("line", "circle", "arc", "text", "polyline")}
    got = {e.uid for e in m2.entities.values()}
    assert simple and simple <= got                       # entidades simples mantem o uid no ciclo salvar/abrir
    assert with_uid > 0 and matched >= len(simple)
    exploded = {e.uid for e in m.entities.values() if e.kind in ("insert", "dimension", "hatch")}
    assert not (exploded & got)                           # blocos/cotas/hachuras saem explodidos no DXF R12


def test_save_with_xdata_writes_valid_file(tmp_path):
    m = mk()
    p = tmp_path / "a.dxf"
    dxf.save(str(p), m)
    U.save_with_xdata(str(p), m, dxf)
    txt = p.read_text(encoding="utf-8")
    assert "APPID" in txt and txt.rstrip().endswith("EOF")


def test_provenance_and_meta_roundtrip(tmp_path):
    m = mk()
    prov.reset(m)
    r1 = prov.add(m, "seed", "seed_project", n=len(m.entities))
    r2 = prov.add(m, "import_dxf", "dxf_read", source=str(tmp_path / "x.dxf"), n=3)
    assert (r1["id"], r2["id"]) == ("P0001", "P0002")
    eid = sorted(m.entities)[0]
    m.entities[eid].origin = "P0002"
    p = tmp_path / "x.dxf"
    p.write_text("0\nEOF\n")
    mp = U.save_meta(m, str(p))
    hist, ents, ok = U.load_meta(str(p))
    assert ok is True and [h["id"] for h in hist] == ["P0001", "P0002"]
    assert ents[m.entities[eid].uid][0] == "P0002"
    p.write_text("0\nSECTION\n")
    assert U.load_meta(str(p))[2] is False                    # DXF editado fora
    m2 = Model()
    U.install_stamping(m2, lambda: "x")
    m2.line((0, 0), (1, 1))
    assert U.apply_meta(m2, {m2.entities[1].uid: ["P0009", "2026-01-01T00:00:00"]}) == 1
    assert m2.entities[1].origin == "P0009"


def test_origins_summary_report_and_csv(tmp_path):
    m = mk()
    prov.reset(m)
    prov.add(m, "seed", "seed_project")
    ids = sorted(m.entities)[:4]
    for i in ids:
        m.entities[i].origin = "P0001"
    summ = dict((o, n) for o, n, _d in U.origins_summary(m))
    assert summ["P0001"] == 4 and U.ids_by_origin(m, "P0001") == ids
    rows = U.report_rows(m)
    assert len(rows) == len(m.entities) and rows[0]["uid"]
    n = U.write_csv(str(tmp_path / "r.csv"), rows)
    head = (tmp_path / "r.csv").read_text(encoding="utf-8-sig").splitlines()[0]
    assert n == len(rows) and head.startswith("uid;id;tipo")


def test_geometry_helpers():
    m = Model()
    U.install_stamping(m, lambda: "t")
    i = m.rect((0, 0), (10, 5))
    ids = i if isinstance(i, list) else [i]
    e = m.entities[ids[0]]
    assert U.geom_area(e) == pytest.approx(50.0) and U.geom_length(e) == pytest.approx(30.0)
