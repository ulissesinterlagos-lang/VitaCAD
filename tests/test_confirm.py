"""Confirmacao por texto das acoes pendentes do assistente."""
import pytest

from assistant import boot, confirm, runtime  # noqa: F401
from model.cad_model_ext import CADModelEx as Model


class _Ad:
    selected = set()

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
    return m, runtime.Assistant(m, _Ad(), _Cm(), _VP(), _St())


@pytest.mark.parametrize("t,exp", [("continue", "apply"), ("Continuar", "apply"), ("sim", "apply"), ("OK!", "apply"),
                                   ("pode aplicar", "apply"), ("aplicar", "apply"), ("confirmo", "apply"),
                                   ("descartar", "discard"), ("Não", "discard"), ("cancele isso", "discard"),
                                   ("desenhe um quadrado de 10", None), ("continue o desenho do quadrado de 10 na origem", None),
                                   ("", None)])
def test_classify(t, exp):
    assert confirm.classify(t) == exp


def test_continue_applies_pending_square():
    m, a = mk()
    d = a.ask("desenhe um quadrado de 10,10 com origem no ponto 1000,1000")
    assert d.tool == "draw_rectangle" and d.preview["canto_superior_direito"] == [1010.0, 1010.0]
    n0 = len(m.entities)
    r = a.ask("continue")
    assert r.ok and r.tool == "draw_rectangle" and len(m.entities) == n0 + 1 and a.pending is None
    e = m.entities[max(m.entities)]
    assert sorted(e.points) == [(1000, 1000), (1000, 1010), (1010, 1000), (1010, 1010)]


def test_discard_and_no_pending():
    m, a = mk()
    a.ask("desenhe um circulo de raio 5 em 0,0")
    n0 = len(m.entities)
    r = a.ask("descartar")
    assert r.ok and a.pending is None and len(m.entities) == n0
    r2 = a.ask("continue")
    assert not r2.ok and "pendente" in r2.message and len(m.entities) == n0
