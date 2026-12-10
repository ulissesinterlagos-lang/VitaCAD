"""Paper Space - logica pura."""
import pytest

from core import layout_ops as L
from core.seed import seed_project
from model.cad_model_fase4 import CADModelFase4 as Model


def mk():
    m = Model()
    seed_project(m, 0)
    return m


def test_scale_and_rect_units():
    m = mk()
    lay = L.new_layout(m, "L1", umm=1000.0)
    vp = lay.viewports[0]
    vp.scale, vp.center_x, vp.center_y = 1000.0, 300000.0, 7800000.0
    x0, y0, w, h = L.model_rect(vp, 1000.0)
    assert w == pytest.approx(vp.w) and h == pytest.approx(vp.h)       # 1 mm = 1 m
    assert (x0 + w / 2, y0 + h / 2) == pytest.approx((300000.0, 7800000.0))
    assert L.mm_per_unit(vp, 1000.0) == pytest.approx(1.0)
    vp.scale = 100.0
    assert L.model_rect(vp, 10.0)[2] == pytest.approx(vp.w * 10.0)      # cm: 1:100 -> 1 mm = 10 cm


def test_fit_and_capture_standard_scale():
    m = mk()
    lay = L.new_layout(m, "L1", umm=10.0)
    vp = lay.viewports[0]
    L.fit_viewport(vp, (0, 0, 620, 430), 10.0, standard=True)
    assert vp.scale in L.SCALE_PRESETS and vp.center_x == pytest.approx(310.0)
    r = L.model_rect(vp, 10.0)
    assert r[2] >= 620 and r[3] >= 430
    L.capture_view(vp, (100, 100, 50, 30), 10.0, standard=False)
    assert L.model_rect(vp, 10.0)[2] >= 50 - 1e-9 and (vp.center_x, vp.center_y) == pytest.approx((125, 115))


def test_layout_crud_and_order():
    m = mk()
    assert "Layout1" in m.layouts
    L.new_layout(m, None)
    L.new_layout(m, "Planta")
    L.duplicate_layout(m, "Planta")
    assert list(m.layouts) == ["Layout1", "Layout2", "Planta", "Planta2"]
    assert L.rename_layout(m, "Layout2", "Locacao") and list(m.layouts)[1] == "Locacao"
    assert not L.rename_layout(m, "Locacao", "Planta")
    m.current_layout = "Planta2"
    assert L.delete_layout(m, "Planta2") and m.current_layout in m.layouts
    for n in list(m.layouts)[1:]:
        L.delete_layout(m, n)
    assert not L.delete_layout(m, "Layout1")


def test_json_roundtrip(tmp_path):
    m = mk()
    lay = L.new_layout(m, "A", size="A4", landscape=False, umm=10.0)
    lay.title, lay.owner = "PROJETO", "Fulano"
    L.add_viewport(lay)
    lay.viewports[1].frozen = ("COTAS",)
    m.current_layout = "A"
    p = L.save_sidecar(m, str(tmp_path / "x.dxf"))
    assert p.endswith("x.vitalayouts.json")
    m2 = Model()
    assert L.load_sidecar(m2, str(tmp_path / "x.dxf")) == len(m.layouts)
    b = m2.layouts["A"]
    assert b.size == "A4" and not b.landscape and L.unit_mm(b) == 10.0
    assert len(b.viewports) == 2 and b.viewports[1].frozen == ("COTAS",)
    assert m2.current_layout == "A"
    assert L.load_sidecar(Model(), str(tmp_path / "nao.dxf")) == 0


def test_undo_snapshot_keeps_layouts():
    m = mk()
    snap = m.snapshot()
    L.new_layout(m, "Novo")
    assert "Novo" in m.layouts
    m.restore(snap)
    assert "Novo" not in m.layouts


def test_frame_without_viewports_and_report():
    m = mk()
    lay = L.new_layout(m, "L", umm=1000.0)
    pr = L.frame_prims_no_vp(lay)
    assert pr["W"] == 420.0 and all(p[1] != "PAPEL_VIEWPORT" for p in pr["prims"])
    assert "L" in L.report(lay)
    assert L.add_viewport(lay).name != lay.viewports[0].name
