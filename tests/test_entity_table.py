"""draw_entity_table, origem ao lado do desenho, estilo condensado e confirmacao com origem."""
import pytest

from assistant import confirm, runtime, tools, tools_table
from model.cad_model_ext import CADModelEx as Model

tools_table.register()
confirm.register()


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
    c = m.circle((10.0, 20.0), 5.0)
    p = m.rect((0, 0), (10, 5))
    ln = m.line((0, 0), (3, 4))
    for i, eid in enumerate((c, p, ln)):
        m.entities[eid].uid = "uid-%d-aaaa-bbbb" % i
    return m, runtime.Assistant(m, _Ad(), _Cm(), _VP(), _St()), (c, p, ln)


def test_route_table_examples():
    r = tools_table.route_table("desenhe uma tabele com a lista de uuid dos itens do projeto")
    assert r == {"tool": "draw_entity_table", "args": {}}
    assert tools_table.route_table("crie uma tabela de uid dos circulos")["args"] == {"kind": "circle"}
    assert tools_table.route_table("tabela dos objetos selecionados")["args"] == {"selection_only": True}
    assert tools_table.route_table("faca uma lista condensada")["args"] == {"style": "condensada"}
    assert tools_table.route_table("tabela de uid na origem de coordenada 1000,1000")["args"] == {"origin_x": 1000.0, "origin_y": 1000.0}
    assert tools_table.route_table("desenhar tabela com nomes coordenadas azimutes e distancias dos segmentos") is None
    assert tools_table.route_table("tabela de pontos") is None
    assert tools_table.route_table("quantos circulos") is None


def test_table_goes_beside_the_drawing_not_on_top_of_it():
    m, a, _ = mk()
    d = a.ask("desenhe uma tabela com a lista de uuid dos itens do projeto")
    assert d.ok and d.preview["origem"][0] >= 10.0 + 40.0 - 1e-6          # limite direito + 40
    assert d.preview["linhas"] == 3 and d.preview["colunas"] == ["N", "ID", "TIPO", "CAMADA", "UID", "DADOS"]
    n0 = len(m.entities)
    r = a.ask("continue desenhe na tela")
    assert r.ok and len(m.entities) > n0 + 6
    texts = [e.text for e in m.entities.values() if e.kind == "text"]
    assert "uid-0-aaaa-bbbb" in texts and "CIRCULO" in texts and "C(10.000; 20.000) R=5.000" in texts
    assert "4v P=30.000 A=50.000" in texts


def test_tables_do_not_list_themselves_and_condensed_style():
    m, a, (c, p, ln) = mk()
    m.entities[ln].layer = "TABELA_TEXTO"
    h, rows = tools_table._rows(a.ex, {})
    assert len(rows) == 2 and all(r[2] != "LINHA" for r in rows)
    h, rows = tools_table._rows(a.ex, {"include_tables": True})
    assert len(rows) == 3
    h, rows = tools_table._rows(a.ex, {"style": "condensada"})
    assert h == ["N", "TIPO", "UID"] and rows[0] == ["1", "CIRCULO", "uid-0-aa"]


def test_origin_in_text_moves_pending_before_applying():
    m, a, _ = mk()
    a.ask("faca uma lista condensada")
    assert a.pending is not None and a.pending.args["style"] == "condensada"
    r = a.ask("continue desenhe na tela na origem de coordenada 1000,1000")
    assert r.ok and a.pending is None
    xs = [e.points[0][0] for e in m.entities.values() if e.kind == "text"]
    assert xs and min(xs) >= 1000.0


def test_redraw_without_pending_repeats_last_request_at_origin():
    m, a, _ = mk()
    a.ask("desenhe uma tabela de uid")
    a.ask("descartar")
    assert a.pending is None
    a.ask("desenhe na origem 500,500")
    assert a.pending is not None and a.pending.preview["origem"] == [500.0, 500.0]


def test_filters_short_uid_and_errors():
    m, a, (c, p, ln) = mk()
    h, rows = tools_table._rows(a.ex, {"kind": "circle", "uid_chars": 5, "with_layer": False, "with_data": False})
    assert h == ["N", "ID", "TIPO", "UID"] and rows == [["1", str(c), "CIRCULO", "uid-0"]]
    a.ex.adapter.selected = {ln}
    h, rows = tools_table._rows(a.ex, {"selection_only": True})
    assert len(rows) == 1 and rows[0][2] == "LINHA"
    assert "error" in tools.dispatch("draw_entity_table", {"layer": "NAOEXISTE"}, a.ex, dry=True)


def test_redraw_without_pending_repeats_last_request():
    m, a, _ = mk()
    a.ask("estatistica do desenho")
    r = a.ask("continue desenhe na tela")
    assert r.tool == "drawing_stats" and r.ok
    b = runtime.Assistant(Model(), _Ad(), _Cm(), _VP(), _St())
    r2 = b.ask("desenhe")
    assert not r2.ok and "pendente" in r2.message


@pytest.mark.parametrize("t,exp", [("continue desenhe na tela", "redraw"), ("desenhe isso", "apply"), ("desenhe", "redraw"),
                                   ("agora desenhe no desenho", "redraw"), ("continue", "apply"),
                                   ("continue desenhe na tela na origem de coordenada 1000,1000", "redraw"),
                                   ("desenhe um quadrado de 10 na origem 5,5", None), ("desenhe um quadrado de 10", None),
                                   ("nao", "discard")])
def test_classify(t, exp):
    assert confirm.classify(t) == exp
