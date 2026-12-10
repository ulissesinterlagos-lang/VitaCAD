import pytest
from core import cogo as C
from core import cogo_d3 as D3
from core import dxf2000
from model.cad_model_topo import CADModelTopo
from ui import cogo_install as CI


def fresh():
    class M(CADModelTopo):
        pass
    CI.patch_model(M, [], None)
    return M()


def sample():
    m = fresh()
    i1 = C.sp_dict(m)[C.create(m, "P1", 100.0, 200.0, 612.345, "MARCO", "marco um")].ids[0]
    C.create(m, "P2", 110.0, 205.0, 600.0)
    cp = m.entities[i1].cp
    cp["z_ortho"] = 590.125
    cp["attrs"].update({"material": "concreto", "ano": 2024})
    m.line((0, 0), (5, 5))
    return m


@pytest.fixture
def orig_loads(monkeypatch):
    orig = dxf2000.loads
    monkeypatch.setattr(dxf2000, "loads", orig)
    yield orig


def test_r2000_loader_alone_skips_points(orig_loads):
    text = dxf2000.dumps(sample())
    m2 = fresh()
    if getattr(orig_loads, "_vc_cogo", False):
        pytest.skip("loads ja esta com o gancho do CogoPoints")
    st = dxf2000.loads(text, m2)
    assert not C.point_entities(m2) and st["skipped"] >= 2


def test_patch_restores_points_from_r2000(orig_loads):
    text = dxf2000.dumps(sample())
    assert D3.patch_dxf2000() is True and dxf2000.loads._vc_cogo is True
    m2 = fresh()
    st = dxf2000.loads(text, m2)
    assert st["cogo_points"] == 2 and st["imported"] >= 3
    cps = {e.cp["name"]: e.cp for e in C.point_entities(m2)}
    assert set(cps) == {"P1", "P2"}
    assert cps["P1"]["z"] == 612.345 and cps["P1"]["z_ortho"] == 590.125 and cps["P1"]["attrs"] == {"material": "concreto", "ano": 2024}
    assert cps["P1"]["code"] == "MARCO" and cps["P2"]["z_ortho"] is None
    assert any(e.kind == "line" for e in m2.entities.values())


def test_patch_is_idempotent_and_load_path_uses_it(orig_loads, tmp_path):
    assert D3.patch_dxf2000() and D3.patch_dxf2000()
    p = tmp_path / "a.dxf"
    dxf2000.save(str(p), sample())
    m2 = fresh()
    st = dxf2000.load(str(p), m2)
    assert st["cogo_points"] == 2 and len(C.point_entities(m2)) == 2


def test_patch_without_points_changes_nothing(orig_loads):
    m = CADModelTopo()
    m.line((0, 0), (5, 5))
    text = dxf2000.dumps(m)
    D3.patch_dxf2000()
    st = dxf2000.loads(text, CADModelTopo())
    assert "cogo_points" not in st and st["imported"] == 1
