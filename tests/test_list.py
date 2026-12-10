"""LIST (core/list_ops) e a ferramenta list_entities do assistente."""
import math

import pytest

from assistant import runtime, tools, tools_list
from core import list_ops as LO
from model.cad_model_ext import CADModelEx as Model


class _Ad:
    def __init__(self):
        self.selected = set()

    def add(self, eid):
        pass


class _Cm:
    def push_undo(self):
        pass

    def pop_undo(self):
        pass


class _VP:
    class _V:
        def update(self):
            pass

    def viewport(self):
        return self._V()


class _St:
    active_command = None


def mk():
    m = Model()
    c1 = m.circle((100.0, 50.0), 25.0)
    c2 = m.circle((-10.5, 3.25), 2.0)
    c3 = m.circle((0.0, 0.0), 1.0)
    ln = m.line((0, 0), (30, 40))
    pl = m.rect((0, 0), (10, 5))
    ar = m.arc((10, 0), (0, 10), (-10, 0))
    tx = m.text((5, 5), "ABC", 2.0, 0.0)
    return m, dict(c1=c1, c2=c2, c3=c3, ln=ln, pl=pl, ar=ar, tx=tx)


def test_entity_data_values():
    m, i = mk()
    d = LO.entity_data(m, i["c1"])
    assert d["center"] == [100.0, 50.0] and d["radius"] == 25.0 and d["diameter"] == 50.0
    assert d["area"] == pytest.approx(math.pi * 625, abs=1e-3)
    ln = LO.entity_data(m, i["ln"])
    assert ln["length"] == 50.0 and ln["angle_deg"] == pytest.approx(53.1301, abs=1e-3) and ln["delta"] == [30.0, 40.0]
    pl = LO.entity_data(m, i["pl"])
    assert pl["closed"] and pl["area"] == 50.0 and pl["length"] == 30.0 and len(pl["vertices"]) == 4
    ar = LO.entity_data(m, i["ar"])
    assert ar["center"] == [0.0, 0.0] and ar["radius"] == 10.0 and ar["length"] == pytest.approx(math.pi * 10, abs=1e-3)
    assert ar["start_angle"] == pytest.approx(0.0, abs=1e-3) and ar["end_angle"] == pytest.approx(180.0, abs=1e-3)
    tx = LO.entity_data(m, i["tx"])
    assert tx["text"] == "ABC" and tx["position"] == [5.0, 5.0]
    assert LO.entity_data(m, 999) is None


def test_format_entity_autocad_style():
    m, i = mk()
    txt = "\n".join(LO.format_entity(m, i["c1"]))
    assert txt.startswith("CIRCLE") and "Center point:" in txt and "X=     100.0000" in txt and "Radius:" in txt
    pl = "\n".join(LO.format_entity(m, i["pl"], vertex_limit=2))
    assert "Closed, 4 vertices" in pl and "Vertex 2:" in pl and "+2 vertices" in pl
    assert "LINE" in LO.format_entity(m, i["ln"])[0] and "Length:" in "\n".join(LO.format_entity(m, i["ln"]))


def test_select_and_summary_and_kinds():
    m, i = mk()
    circ = LO.select_ids(m, kind="circle")
    assert circ == sorted([i["c1"], i["c2"], i["c3"]])
    assert LO.select_ids(m, kind="circulos") == circ and LO.select_ids(m, kind="polilinha") == [i["pl"]]
    assert LO.select_ids(m, ids={i["c1"], i["ln"]}, kind="circle") == [i["c1"]]
    assert LO.select_ids(m, layer=m.current_layer.upper()) and LO.select_ids(m, layer="inexistente") == []
    assert LO.summary(m, LO.select_ids(m))["circle"] == 3
    assert "3 CIRCLE" in LO.summary_text(m, LO.select_ids(m))
    assert LO.normalize_kind("Círculos") == "circle" and LO.normalize_kind("hachura") == "hatch" and LO.normalize_kind("xyz") is None


def test_route_text_pt_br():
    r = LO.route_text("Conte quantos círculos tem na tela e a coordenada do ponto central de cada um")
    assert r == {"kind": "circle", "selection_only": False}
    assert LO.route_text("liste as linhas selecionadas")["selection_only"] is True
    assert LO.route_text("liste os objetos do desenho")["kind"] == "any"
    assert LO.route_text("gere a tabela de segmentos da polilinha") is None
    assert LO.route_text("quantas camadas existem") is None


def test_tool_registered_and_consistent():
    assert "list_entities" in tools.BY_NAME and "list_entities" in tools.HANDLERS
    names = [t.name for t in tools.TOOLS]
    assert len(names) == len(set(names)) and set(names) == set(tools.HANDLERS)
    tools_list.register()
    assert [t.name for t in tools.TOOLS].count("list_entities") == 1          # idempotente


def test_assistant_lists_circle_centers():
    m, i = mk()
    a = runtime.Assistant(m, _Ad(), _Cm(), _VP(), _St())
    d = a.ask("Conte quantos circulos tem na tela e a coordenada do ponto central de cada um")
    assert d.tool == "list_entities" and d.ok
    res = d.result
    assert res["count"] == 3 and res["by_kind"] == {"circle": 3}
    centers = sorted(tuple(e["center"]) for e in res["entities"])
    assert centers == sorted([(100.0, 50.0), (-10.5, 3.25), (0.0, 0.0)])
    assert any("center" in t for kind, t in a.transcript if kind == "resultado")


def test_assistant_selection_only():
    m, i = mk()
    ad = _Ad()
    ad.selected = {i["c2"], i["ln"]}
    a = runtime.Assistant(m, ad, _Cm(), _VP(), _St())
    d = a.ask("liste os circulos selecionados com raio")
    assert d.ok and d.result["count"] == 1 and d.result["entities"][0]["radius"] == 2.0
