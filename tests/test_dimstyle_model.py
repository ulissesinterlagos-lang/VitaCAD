"""Integracao com o modelo real: CADModelFase3 usa StyleBookEx e o undo/snapshot preserva os campos novos."""
from model import dimstyle_ext as X
from model.cad_model_fase3 import CADModelFase3


def test_model_uses_extended_book_and_snapshot_roundtrip():
    m = CADModelFase3()
    assert isinstance(m.dimstyles, X.StyleBookEx)
    m.dimstyles.new("Meu", base="TOPO_BR", arrow_first="tick", font="Tahoma", text_height=3)
    snap = m.snapshot()
    m.dimstyles.modify("Meu", arrow_first="dot", font="Arial")
    m.dimstyles.set_current("Meu")
    m.restore(snap)
    st = m.dimstyles.get("Meu")
    assert (st.arrow_first, st.font, st.decimal_sep, st.text_height) == ("tick", "Tahoma", ",", 3.0)
    assert m.dimstyles.current == "PADRAO" and isinstance(m.dimstyles, X.StyleBookEx)


def test_apply_dimstyle_records_style_and_formats():
    m = CADModelFase3()
    eid = m.dimension("aligned", (0, 0), (1234.5, 0), (5, 3), 1234.5)
    assert m.apply_dimstyle([eid], "TOPO_BR") == 1
    e = m.entities[eid]
    assert e.dim_style == "TOPO_BR" and e.text == "1.234,50 m"
