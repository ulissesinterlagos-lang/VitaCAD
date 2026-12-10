"""VitaCAD FASE 4 - hachura, cotas avancadas, paper space, nuvem, texto, DXF."""
import math

import pytest

from core import dxf_native
from core.undo_named import NamedHistory
from model import dim_advanced, hatch_patterns, paperspace, pointcloud, text_table
from model.cad_model_fase4 import CADModelFase4


def test_pattern_lines_and_islands():
    outer = [(0, 0), (100, 0), (100, 100), (0, 100)]
    hole = [(40, 40), (60, 40), (60, 60), (40, 60)]
    solid = hatch_patterns.pattern_lines([outer], "ANSI31", 4.0)
    with_hole = hatch_patterns.pattern_lines([outer, hole], "ANSI31", 4.0)
    assert len(solid) > 5
    assert len(with_hole) > 3
    assert len(with_hole) != len(solid)
    for a, b in with_hole:
        mx, my = (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0
        inside_hole = 40.01 < mx < 59.99 and 40.01 < my < 59.99
        assert not inside_hole
    assert hatch_patterns.pattern_lines([outer], "NAO_EXISTE", 4.0)
    assert len(hatch_patterns.names()) >= 18


def test_angular_and_ordinate():
    el = dim_advanced.angular_elements((0, 0), (10, 0), (0, 10), 5.0)
    assert el["value"] == pytest.approx(90.0)
    assert len(el["arc"]) >= 8
    o = dim_advanced.ordinate_elements((0, 0), (30, 40), "X", 10.0)
    assert o["value"] == pytest.approx(30.0)
    assert o["axis"] == "X"
    o2 = dim_advanced.ordinate_elements((0, 0), (30, 40), "Y", 10.0)
    assert o2["value"] == pytest.approx(40.0)


def test_continue_and_baseline():
    pts = [(0, 0), (10, 0), (25, 0), (40, 0)]
    chain = dim_advanced.continue_chain(pts, 12.0, "horizontal")
    assert len(chain) == 3
    assert [round(c["value"], 3) for c in chain] == [10.0, 15.0, 15.0]
    base = dim_advanced.baseline_stack(pts[0], pts[1:], 12.0, 8.0, "horizontal")
    assert [round(b["value"], 3) for b in base] == [10.0, 25.0, 40.0]
    assert base[1]["q"][1] - base[0]["q"][1] == pytest.approx(8.0)


def test_paperspace_viewport_scale():
    lay = paperspace.Layout(size="A3", landscape=True)
    W, H = lay.paper_size()
    assert (W, H) == (420.0, 297.0)
    vp = paperspace.Viewport(w=200.0, h=100.0, scale=1000.0,
                             center_x=500.0, center_y=500.0)
    x0, y0, mw, mh = vp.model_rect()
    assert mw == pytest.approx(200.0) and mh == pytest.approx(100.0)
    assert x0 == pytest.approx(400.0) and y0 == pytest.approx(450.0)
    assert paperspace.fit_viewport(vp, (0, 0, 1000, 500), 1.0,
                                   paperspace.SCALE_PRESETS)
    assert vp.scale >= 5000.0
    assert len(paperspace.frame_prims(lay)["prims"]) > 8


def test_pointcloud_xyz_and_decimate():
    txt = "X Y Z I" + chr(10) + "0 0 10 5" + chr(10) + "0.4 0.4 12 6" + chr(10) + "10 10 8 1"
    pts, errs = pointcloud.parse_xyz(txt)
    assert len(pts) == 3 and errs == 0
    dec = pointcloud.decimate(pts, 1.0, "high")
    assert len(dec) == 2
    assert max(p[2] for p in dec if p[0] < 1) == pytest.approx(12.0)
    assert pointcloud.bbox(pts)[5] == pytest.approx(12.0)
    out = pointcloud.export_xyz(dec)
    assert len(out.strip().splitlines()) == 2
    thin = pointcloud.thin(list(range(1000)) and [(i, i, i) for i in range(1000)], 100)
    assert len(thin) == 100


def test_las_invalid(tmp_path):
    p = tmp_path / "bad.las"
    p.write_bytes(b"NOPE" + bytes(400))
    with pytest.raises(ValueError):
        pointcloud.read_las(str(p))


def test_mtext_and_table():
    lines = text_table.wrap("uma duas tres quatro cinco seis sete oito", 20.0, 2.0)
    assert len(lines) >= 2
    assert text_table.strip_codes("{\\fArial; Ola\\P Mundo}") .startswith(" Ola")
    prims = text_table.mtext_prims("linha1\\Plinha2", (0, 0), 60.0, 3.0)
    assert len(prims) >= 2
    tb = text_table.table_prims([["A", "B"], ["1", "2"]], (0, 0))
    assert len(tb) >= 6


def test_named_history_and_macro():
    h = NamedHistory()
    h.push("LINE")
    h.push("CIRCLE")
    assert len(h.undo_labels) == 2
    h.begin_macro("LOTE")
    h.push("LOTE-1")
    h.push("LOTE-2")
    h.end_macro()
    assert len(h.undo_labels) == 2
    e = h.take_undo()
    assert e.label == "CIRCLE"
    assert len(h.redo_labels) == 1
    assert h.take_redo().label == "CIRCLE"
    assert "HISTORICO" in h.report()


def test_model_fase4_hatch_assoc_and_undo():
    m = CADModelFase4()
    assert "PAPEL_MOLDURA" in m.layers and "PAREDES" in m.layers
    snap = m.snapshot()
    m.current_layer = "0"
    bid = m.rect((0, 0), (100, 100))
    hid = m.add_pattern_hatch([[(0, 0), (100, 0), (100, 100), (0, 100)]],
                              "ANSI31", 5.0, 0.0, [bid])
    assert hid is not None and hid in m.hatch_assoc
    n0 = len(m.entities)
    m.entities[bid].points = [(0, 0), (200, 0), (200, 200), (0, 200)]
    assert m.regen_hatch(hid) is True
    assert len(m.entities) != n0
    ids = m.add_angular_dim((0, 0), (10, 0), (0, 10), 8.0)["ids"]
    assert all(i in m.entities for i in ids)
    m.restore(snap)
    assert not m.hatch_meta and not m.groups
    m.restore({"entities": {}})
    assert isinstance(m.entities, dict)


def test_model_fase4_table_cloud_layout():
    m = CADModelFase4()
    ids = m.add_table([["A", "B"], ["1", "2"]], (0, 0))
    assert ids
    m.store_cloud("C1", [(0, 0, 1), (1, 1, 2), (2, 2, 3), (3, 3, 4)])
    dec = m.cloud_surface("C1", 0.5, 100)
    assert dec and len(dec) >= 3
    lay = m.layout("L2")
    lay.viewports.append(paperspace.Viewport())
    assert m.draw_layout_frame("L2", (0, -500))


def test_dxf_native_roundtrip(tmp_path):
    m = CADModelFase4()
    m.current_layer = "COTAS"
    m.dimension("aligned", (0, 0), (30, 40), (0, 20), 50.0)
    m.dimension("horizontal", (0, 0), (100, 0), (50, -20), 100.0)
    m.dimension("vertical", (0, 0), (0, 60), (-20, 30), 60.0)
    m.dimension_radial((200, 200), (210, 200), 10.0)
    m.current_layer = "PAREDES"
    m.rect((0, 0), (10, 10))
    p = tmp_path / "native.dxf"
    dxf_native.save(str(p), m, "VITACAD", {"txt": 2.5, "arrow": 2.5, "dec": 2})
    txt = p.read_text(encoding="utf-8")
    assert "AC1015" in txt and "DIMSTYLE" in txt
    assert "AcDbAlignedDimension" in txt and "AcDbRotatedDimension" in txt
    assert "AcDbRadialDimension" in txt and "*D1" in txt
    m2 = CADModelFase4()
    st = dxf_native.load_dimensions(str(p), m2)
    assert st["dimensions"] == 4
    assert "VITACAD" in st["dimstyles"]
    kinds = sorted(e.dim_kind for e in m2.entities.values() if e.kind == "dimension")
    assert kinds == ["aligned", "horizontal", "radius", "vertical"]
