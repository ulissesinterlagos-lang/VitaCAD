"""Entrega 1-3: Novo / Abrir (DXF) / Imprimir - logica pura (sem Qt)."""
import pytest

from core import doc_ops, dxf_read, plot_setup as PS
from core.seed import seed_project
from model.cad_model_fase4 import CADModelFase4 as Model


def fresh():
    m = Model()
    seed_project(m, 0)
    return m


def P(*pairs):
    out = []
    for c, v in pairs:
        out += [str(c), str(v)]
    return out


def dxf(entities, blocks=(), layers=()):
    L = []
    if layers:
        L += P((0, "SECTION"), (2, "TABLES"), (0, "TABLE"), (2, "LAYER"))
        for nm, aci in layers:
            L += P((0, "LAYER"), (2, nm), (70, 0), (62, aci), (6, "CONTINUOUS"))
        L += P((0, "ENDTAB"), (0, "ENDSEC"))
    if blocks:
        L += P((0, "SECTION"), (2, "BLOCKS"))
        for nm, base, ents in blocks:
            L += P((0, "BLOCK"), (2, nm), (10, base[0]), (20, base[1])) + ents + P((0, "ENDBLK"))
        L += P((0, "ENDSEC"))
    L += P((0, "SECTION"), (2, "ENTITIES")) + sum(entities, []) + P((0, "ENDSEC"), (0, "EOF"))
    return "\n".join(L) + "\n"


def line(x1, y1, x2, y2, layer="0"):
    return P((0, "LINE"), (8, layer), (10, x1), (20, y1), (11, x2), (21, y2))


def test_blank_model_keeps_identity_and_clears():
    m = fresh()
    m.some_external = 123
    doc_ops.blank_model(m)
    assert not m.entities and not m.blocks and m.current_layer == "0" and "0" in m.layers
    assert m.some_external == 123
    assert m.line((0, 0), (1, 1)) == 1


def test_fingerprint_and_bounds():
    m = fresh()
    a = doc_ops.fingerprint(m)
    assert a == doc_ops.fingerprint(m)
    m.line((0, 0), (5, 5))
    assert a != doc_ops.fingerprint(m)
    m2 = Model()
    assert doc_ops.drawing_bounds(m2) is None
    m2.line((10, 20), (30, 5))
    m2.circle((0, 0), 4)
    assert doc_ops.drawing_bounds(m2) == (-4, -4, 30, 20)
    x, y, w, h = doc_ops.scene_rect_around(300000, 7800000)
    assert (x + w / 2, y + h / 2) == (300000, 7800000)


def test_utm_import_layers_and_extent():
    E, N = 300000.0, 7800000.0
    txt = dxf([line(E, N, E + 100, N + 50, "Lote 1"),
               P((0, "CIRCLE"), (8, "Lote 1"), (10, E + 10), (20, N + 10), (40, 5)),
               P((0, "TEXT"), (8, "Textos"), (10, E), (20, N), (40, 2.5), (1, "V1 %%d"), (50, 0)),
               P((0, "HATCH"), (8, "0")), P((0, "POINT"), (8, "0"), (10, 1), (20, 2))],
              layers=[("Lote 1", 3), ("Textos", 2)])
    d = dxf_read.parse(txt)
    assert d.stats["kinds"] == {"HATCH": 1, "POINT": 1}
    m = Model()
    st = dxf_read.apply(d, m)
    assert st["imported"] == 3
    assert "LOTE_1" in m.layers and m.layers["LOTE_1"].color == "#00FF00"
    assert all(e.layer in m.layers for e in m.entities.values())
    assert [e for e in m.entities.values() if e.kind == "text"][0].text.endswith("\u00b0")
    assert doc_ops.drawing_bounds(m)[0] >= E - 5


def test_bulge():
    ent = P((0, "LWPOLYLINE"), (8, "0"), (70, 1), (90, 4), (10, 0), (20, 0), (10, 10), (20, 0), (42, 1.0),
            (10, 10), (20, 10), (10, 0), (20, 10))
    pr = dxf_read.parse(dxf([ent])).prims[0]
    assert pr.closed and len(pr.pts) > 6
    assert max(p[0] for p in pr.pts) == pytest.approx(15.0, abs=1e-6)


def test_insert_nested():
    inner = ("IN", (0, 0), line(0, 0, 1, 0))
    outer = ("OUT", (0, 0), P((0, "INSERT"), (8, "0"), (2, "IN"), (10, 2), (20, 0)))
    ins = P((0, "INSERT"), (8, "Pecas"), (2, "OUT"), (10, 100), (20, 100), (41, 2), (42, 2), (50, 90))
    d = dxf_read.parse(dxf([ins], blocks=[inner, outer]))
    pr = d.prims[0]
    assert len(d.prims) == 1 and d.stats["inserts"] == 2 and pr.layer == "Pecas"
    assert pr.pts[0] == pytest.approx((100, 104)) and pr.pts[1] == pytest.approx((100, 106))


def test_dimension_mtext_arc_unknown():
    blk = ("*D1", (0, 0), line(0, 0, 10, 0))
    ents = [P((0, "DIMENSION"), (8, "COTAS"), (2, "*D1")),
            P((0, "MTEXT"), (8, "T"), (10, 5), (20, 5), (40, 2), (71, 1), (1, "Linha A\\PLinha B")),
            P((0, "ARC"), (8, "0"), (10, 0), (20, 0), (40, 10), (50, 0), (51, 90)),
            P((0, "MLEADER"), (8, "0"))]
    d = dxf_read.parse(dxf(ents, blocks=[blk]))
    kinds = [p.kind for p in d.prims]
    assert kinds.count("line") == 1 and kinds.count("text") == 2 and kinds.count("arc") == 1
    assert d.stats["kinds"] == {"MLEADER": 1}


def test_old_polyline_and_errors():
    ents = [P((0, "POLYLINE"), (8, "0"), (70, 1)), P((0, "VERTEX"), (10, 0), (20, 0)),
            P((0, "VERTEX"), (10, 4), (20, 0)), P((0, "VERTEX"), (10, 4), (20, 3)), P((0, "SEQEND"))]
    d = dxf_read.parse(dxf(ents))
    assert d.prims[0].closed and len(d.prims[0].pts) == 3
    with pytest.raises(dxf_read.DxfReadError):
        dxf_read.parse("lixo")
    with pytest.raises(dxf_read.DxfReadError):
        dxf_read.decode_bytes(b"AutoCAD Binary DXF\r\n\x1a\x00")


def test_roundtrip_with_existing_writer(tmp_path):
    from core import dxf as old
    m = fresh()
    p = tmp_path / "t.dxf"
    old.save(str(p), m)
    m2 = Model()
    assert dxf_read.apply(dxf_read.parse_file(str(p)), m2)["imported"] > 20


def test_plot_layout():
    s = PS.PlotSetup(paper="A3", landscape=True, margin=10, unit="m")
    b = (300000.0, 7800000.0, 300500.0, 7800300.0)
    lay = PS.compute_layout(s, b)
    assert lay.fits and lay.n in PS.STD_SCALES and lay.k == pytest.approx(1000.0 / lay.n)
    assert PS.to_paper(lay, b, b[0], b[3]) == pytest.approx((lay.ox, lay.oy))
    s.scale_mode, s.scale_n = "fixed", 100
    assert not PS.compute_layout(s, b).fits
    s.scale_mode = "fit"
    assert PS.compute_layout(s, b).fits
    assert PS.paper_size(PS.PlotSetup(paper="A4", landscape=False)) == (210.0, 297.0)
    assert PS.scale_label(50) == "1:50"


def test_print_colors():
    assert PS.print_color("#FFFFFF") == "#000000"
    assert PS.print_color("#FF3B30") == "#FF3B30"
    assert PS.print_color("#FF3B30", "mono") == "#000000"
    g = PS.print_color("#2D7FF9", "gray")
    assert g[1:3] == g[3:5] == g[5:7]
