"""Correcao da gramatica GBNF, protecao do backend e ferramentas de desenho do assistente."""
import pytest

from assistant import backend, boot, llm_safety, prompts, runtime, tools, tools_draw  # noqa: F401
from assistant.contract import Ledger
from model.cad_model_ext import CADModelEx as Model


class _Ad:
    def __init__(self):
        self.selected = set()
        self.added = []

    def add(self, eid):
        self.added.append(eid)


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
    return m, runtime.Assistant(m, _Ad(), _Cm(), _VP(), _St())


def test_grammar_is_valid_for_llama_cpp():
    g = prompts.build_grammar(tools.TOOLS)
    assert llm_safety.validate_gbnf(g) == []
    for ln in g.splitlines():
        name = ln.split("::=")[0].strip()
        assert llm_safety.NAME_RX.match(name), name           # sem '_' nos nomes das regras
    assert "{0,31}" not in g and "call-drawing-stats ::=" in g and "call-draw-rectangle ::=" in g
    assert '"\\"drawing_stats\\""' in g                         # o nome da ferramenta (literal) mantem '_'


def test_validator_catches_the_original_bug():
    bad = 'root ::= call_a | clarify\ncall_a ::= "x"\nclarify ::= "y"\n'
    probs = llm_safety.validate_gbnf(bad)
    assert any("nome de regra invalido" in p for p in probs)
    assert any("regra indefinida" in p for p in llm_safety.validate_gbnf('root ::= foo\n'))
    assert any("sem regra root" in p for p in llm_safety.validate_gbnf('a ::= "x"\n'))


def test_run_in_thread_without_qt_app_is_direct():
    assert llm_safety.run_in_thread(lambda: 41 + 1) == 42
    with pytest.raises(ValueError):
        llm_safety.run_in_thread(lambda: (_ for _ in ()).throw(ValueError("x")))


def test_decide_falls_back_without_grammar_when_invalid(monkeypatch):
    be = backend.LlamaBackend()
    seen = {}

    class _Llm:
        def create_completion(self, **kw):
            seen["grammar"] = "grammar" in kw
            return {"choices": [{"text": '{"tool": "drawing_stats", "args": {}}'}]}

    be.llm = _Llm()
    be.profile["use_grammar"] = True
    monkeypatch.setattr(prompts, "build_grammar", lambda t: "root ::= call_x\ncall_x ::= \"a\"\n")
    call, err = be.decide("s", "u", tools.TOOLS)
    assert err is None and call["tool"] == "drawing_stats" and seen["grammar"] is False
    assert "gramatica invalida" in be.last_error and be.profile["use_grammar"] is True


def test_ledger_accepts_both_numbers_of_a_comma_pair():
    L = Ledger()
    L.add_text("quadrado com 30,30 na origem 0,0", "user_text")
    assert L.allows(30) and L.allows(0)


def test_route_draw_examples():
    r = tools_draw.route_draw("desenhe um quadrado com 30,30 na origem 0,0")
    assert r == {"tool": "draw_rectangle", "args": {"width": 30.0, "height": 30.0, "x": 0.0, "y": 0.0}}
    assert tools_draw.route_draw("crie um quadrado de lado 12 em 5,6")["args"] == {"width": 12.0, "height": 12.0, "x": 5.0, "y": 6.0}
    assert tools_draw.route_draw("desenhe um retangulo 30x20")["args"] == {"width": 30.0, "height": 20.0}
    assert tools_draw.route_draw("desenhe um retangulo centrado em 0,0 de 10x4")["args"]["centered"] is True
    assert tools_draw.route_draw("desenhe um circulo de raio 5 em 10,20")["args"] == {"radius": 5.0, "x": 10.0, "y": 20.0}
    assert tools_draw.route_draw("desenhe um circulo de diametro 8 na origem")["args"] == {"diameter": 8.0, "x": 0.0, "y": 0.0}
    assert tools_draw.route_draw("desenhe uma linha de 0,0 a 10,10")["args"] == {"x1": 0.0, "y1": 0.0, "x2": 10.0, "y2": 10.0}
    assert tools_draw.route_draw("desenhe um quadrado")["tool"] == "_clarify"
    assert tools_draw.route_draw("quantos circulos existem") is None
    assert tools_draw.route_draw("gere a tabela de segmentos") is None


def test_ask_square_end_to_end_without_calling_the_model():
    m, a = mk()

    def boom(*_a, **_k):
        raise AssertionError("o modelo nao deveria ser chamado")

    a.backend.llm = object()                    # 'carregado'
    a.backend.decide = boom
    d = a.ask("desenhe um quadrado com 30,30 na origem 0,0")
    assert d.tool == "draw_rectangle" and d.ok and a.pending is not None
    assert d.preview["area"] == 900.0 and d.preview["canto_superior_direito"] == [30.0, 30.0]
    n0 = len(m.entities)
    a.apply_pending()
    assert len(m.entities) == n0 + 1
    e = m.entities[max(m.entities)]
    assert e.kind == "polyline" and e.closed and sorted(e.points) == [(0, 0), (0, 30), (30, 0), (30, 30)]


def test_ask_circle_and_line_and_layer_error():
    m, a = mk()
    a.ask("desenhe um circulo de raio 5 em 10,20")
    a.apply_pending()
    c = m.entities[max(m.entities)]
    assert c.kind == "circle" and c.radius == 5.0 and tuple(c.points[0]) == (10.0, 20.0)
    d = a.ask("desenhe uma linha de 0,0 a 10,10")
    assert d.ok
    a.apply_pending()
    assert m.entities[max(m.entities)].kind == "line"
    r = tools.dispatch("draw_rectangle", {"width": 1.0, "height": 1.0, "layer": "NAO_EXISTE"}, a.ex, dry=True)
    assert "error" in r


def test_catalog_consistent_and_idempotent():
    boot.install()
    names = [t.name for t in tools.TOOLS]
    assert len(names) == len(set(names)) and set(names) == set(tools.HANDLERS)
    assert names.count("draw_rectangle") == 1
