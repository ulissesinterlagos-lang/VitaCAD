import math
from types import SimpleNamespace as NS

import pytest

from core import propsinfo as P


def E(i, kind, pts, **kw):
    d = dict(id=i, kind=kind, points=pts, layer="0", radius=0.0, closed=False, text="", height=0.0, rotation=0.0)
    d.update(kw)
    return NS(**d)


def model(*ents, points=None, layers=None):
    return NS(entities={e.id: e for e in ents}, layers=layers or {"0": NS(color="#FFFFFF")}, current_layer="0", survey_points=points or {})


def sec(secs, title):
    return dict(next(r for t, r in secs if t == title))


def test_line_rows():
    m = model(E(1, "line", [(0, 0), (30, 40)], layer="L1", uid="U-1"))
    s = P.build_sections(m, {1})
    g, geo = sec(s, "Geral"), sec(s, "Geometria")
    assert g["Tipo"] == "LINE" and g["Camada"] == "L1" and g["UID"] == "U-1" and g["Cor"] == "PorCamada" and g["ID"] == "1" and g["Espessura"] == "PorCamada"
    assert geo["Ponto inicial"] == "0.0000 ; 0.0000" and geo["Ponto final"] == "30.0000 ; 40.0000" and geo["Comprimento"] == "50.0000"
    assert geo["Δ X ; Δ Y"] == "30.0000 ; 40.0000" and geo["Ângulo no plano XY"] == "53.1301°"
    assert geo["Azimute (do Norte)"] == "36°52'11.63\""


def test_polyline_closed_open_and_hatch():
    sq = [(0, 0), (10, 0), (10, 10), (0, 10)]
    m = model(E(1, "polyline", sq, closed=True), E(2, "polyline", sq, closed=False), E(3, "hatch", sq, pattern="ANSI31", hatch_angle=45.0, hatch_spacing=2.0))
    c = sec(P.build_sections(m, {1}), "Geometria")
    assert c["Vértices"] == "4" and c["Fechada"] == "Sim" and c["Perímetro total"] == "40.0000" and c["Área total"] == "100.0000" and c["Centróide"] == "5.0000 ; 5.0000"
    assert c["Primeiro vértice"] == "0.0000 ; 0.0000" and c["Último vértice"] == "0.0000 ; 10.0000" and "Comprimento total" not in c
    assert c["Menor segmento"] == "10.0000" and c["Extensão (X ; Y)"] == "10.0000 ; 10.0000"
    o = sec(P.build_sections(m, {2}), "Geometria")
    assert o["Fechada"] == "Não" and o["Comprimento total"] == "30.0000" and "Área total" not in o and "Perímetro total" not in o
    h = sec(P.build_sections(m, {3}), "Geometria")
    assert h["Padrão"] == "ANSI31" and h["Ângulo da hachura"] == "45.0000" and h["Área total"] == "100.0000"


def test_circle_arc_text_insert_dimension():
    q = 10 * math.sqrt(0.5)
    m = model(E(1, "circle", [(5, 5)], radius=2.0), E(2, "arc", [(10, 0), (q, q), (0, 10)]), E(3, "arc", [(0, 10), (q, q), (10, 0)]),
              E(4, "text", [(1, 2)], text="Olá\nmundo", height=3.0, rotation=15.0), E(5, "insert", [(7, 8)], blockname="POSTE", scale=2.0, rotation=90.0),
              E(6, "dimension", [(0, 0), (5, 0), (2, 3)], dimkind="aligned", text="5.00"))
    c = sec(P.build_sections(m, {1}), "Geometria")
    assert c["Raio"] == "2.0000" and c["Diâmetro"] == "4.0000" and c["Circunferência"] == "12.5664" and c["Área"] == "12.5664" and c["Extensão (X ; Y)"] == "4.0000 ; 4.0000"
    a = sec(P.build_sections(m, {2}), "Geometria")
    assert a["Centro"] == "0.0000 ; 0.0000" and a["Raio"] == "10.0000" and a["Ângulo inicial"] == "0.0000°" and a["Ângulo final"] == "90.0000°"
    assert a["Abertura"] == "90.0000°" and a["Comprimento do arco"] == "15.7080" and a["Corda"] == "14.1421"
    b = sec(P.build_sections(m, {3}), "Geometria")
    assert b["Ângulo inicial"] == "0.0000°" and b["Abertura"] == "90.0000°" and b["Ponto inicial"] == "0.0000 ; 10.0000"
    t = sec(P.build_sections(m, {4}), "Geometria")
    assert t["Conteúdo"] == "Olá mundo" and t["Altura do texto"] == "3.0000" and t["Rotação"] == "15.0000°"
    i = sec(P.build_sections(m, {5}), "Geometria")
    assert i["Bloco"] == "POSTE" and i["Escala"] == "2.0000" and i["Rotação"] == "90.0000°" and i["Posição"] == "7.0000 ; 8.0000"
    d = sec(P.build_sections(m, {6}), "Geometria")
    assert d["Tipo de cota"] == "aligned" and d["Valor/Texto"] == "5.00" and d["Ponto 3"] == "2.0000 ; 3.0000"


def test_colinear_arc_and_degenerate_entities_do_not_raise():
    m = model(E(1, "arc", [(0, 0), (1, 1), (2, 2)]), E(2, "polyline", []), E(3, "line", [(1, 1)]), E(4, "circle", []), E(5, "weird", [("a", "b")]),
              E(6, "text", [(0, 0)], text=None))
    for i in range(1, 7):
        s = P.build_sections(m, {i})
        assert s and P.sections_text(s)
    assert sec(P.build_sections(m, {1}), "Geometria")["Pontos"].count(";") == 5


def test_survey_point_section_with_attrs_and_height_flag():
    sp = NS(name="P7", x=500000.0, y=7924000.0, z=590.6456, code="PPK", desc="", ids=[10, 11, 12],
            attrs={"q": 1, "ratio": 8.5, "sd_n": 0.0057, "sd_e": 0.0056, "sd_u": 0.0167, "ns": 13, "height_ref": "elipsoidal", "time": "2026/07/04 16:56:13.800", "xtra": "k"})
    m = model(E(10, "line", [(0, 0), (1, 1)]), E(12, "text", [(1, 1)], text="P7"), E(20, "line", [(0, 0), (2, 2)]), points={"P7": sp})
    s = P.build_sections(m, {12})
    assert [t for t, _ in s] == ["Geral", "Ponto topográfico", "Geometria"]
    p = sec(s, "Ponto topográfico")
    assert p["Nome"] == "P7" and p["X (Este)"] == "500000.0000" and p["Altitude (Z) elipsoidal"] == "590.6456" and p["Código"] == "PPK"
    assert p["Qualidade (Q)"] == "1 (Fixa)" and p["Ratio (AR)"] == "8.5000" and p["σ Norte (m)"] == "0.0057" and p["σ Altura (m)"] == "0.0167" and p["Nº de satélites"] == "13"
    assert p["Hora (GPST)"].startswith("2026/07/04") and p["xtra"] == "k" and "hgeoHNOR" in p["Pendência"] and "Referência da altura" in p
    assert not [t for t, _ in P.build_sections(m, {20}) if t == "Ponto topográfico"]
    sp.attrs.pop("height_ref")
    q = sec(P.build_sections(m, {12}), "Ponto topográfico")
    assert q["Altitude (Z)"] == "590.6456" and q["Referência da altura"] == "não informada" and "Pendência" not in q
    sp.attrs = None
    assert sec(P.build_sections(m, {12}), "Ponto topográfico")["Nome"] == "P7"


def test_multi_selection_and_empty_selection():
    sq = [(0, 0), (10, 0), (10, 10), (0, 10)]
    sp = NS(name="A", x=1, y=2, z=100.0, code="", desc="", ids=[3], attrs={})
    sp2 = NS(name="B", x=1, y=2, z=104.0, code="", desc="", ids=[4], attrs={})
    m = model(E(1, "line", [(0, 0), (3, 4)]), E(2, "polyline", sq, closed=True, layer="B"), E(3, "text", [(0, 0)], text="a"), E(4, "circle", [(20, 20)], radius=1.0),
              points={"A": sp, "B": sp2})
    s = P.build_sections(m, {1, 2, 4})
    r = sec(s, "Resumo da seleção")
    assert r["Objetos selecionados"] == "3" and r["Camada"].startswith("*VÁRIAS*") and r["Comprimento total (linhas, polilinhas, arcos)"] == "45.0000"
    assert r["Área total (fechados, círculos, hachuras)"] == "103.1416" and r["Canto inferior esquerdo"] == "0.0000 ; 0.0000" and r["Canto superior direito"] == "21.0000 ; 21.0000"
    pts = sec(P.build_sections(m, {3, 4}), "Pontos topográficos na seleção")
    assert pts["Quantidade"] == "2" and pts["Altitude mín. ; máx."] == "100.0000 ; 104.0000"
    e = sec(P.build_sections(m, set()), "Desenho (nada selecionado)")
    assert e["Objetos"] == "4" and e["Pontos topográficos"] == "2" and e["  text"] == "1" and e["Camada corrente"] == "0"
    assert P.build_sections(m, {999})[0][0] == "Desenho (nada selecionado)"
    same = sec(P.build_sections(m, {1, 4}), "Resumo da seleção")
    assert same["Camada"] == "0"


def test_underscore_variants_color_and_weights():
    e = NS(id=1, kind="insert", points=[(0, 0)], layer="X", block_name="B1", scale=1.5, rotation=0.0, color="#FF0000", line_weight=0.35, line_type="DASHED")
    m = model(e, layers={"X": NS(color="#00FF00")})
    g = sec(P.build_sections(m, {1}), "Geral")
    assert g["Cor"] == "#FF0000" and g["Espessura"] == "0.35 mm" and g["Tipo de linha"] == "DASHED"
    assert sec(P.build_sections(m, {1}), "Geometria")["Bloco"] == "B1"
    e2 = NS(id=2, kind="line", points=[(0, 0), (1, 0)], layer="X")
    m2 = model(e2, layers={"X": NS(color="#00FF00")})
    assert sec(P.build_sections(m2, {2}), "Geral")["Cor"] == "PorCamada (#00FF00)"


def test_helpers():
    assert P.dms(36.869897) == "36°52'11.63\"" and P.dms(359.99999999) == "0°00'00.00\"" and P.dms(-90) == "270°00'00.00\""
    assert P.fmt("x") == "x" and P.fmt(1) == "1.0000" and P.fmt(1.23456, 2) == "1.23"
    assert P.arc_from3((0, 0), (1, 0), (2, 0)) is None
    assert P.poly_area([(0, 0), (1, 0)]) == 0.0 and P.centroid([]) is None and P.centroid([(0, 0), (2, 0)]) == (1.0, 0.0)
    assert "Geral" in P.sections_text([("Geral", [("a", "1")])])
