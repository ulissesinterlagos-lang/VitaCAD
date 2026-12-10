from dataclasses import dataclass, field

import pytest

from core import cogo as C


@dataclass
class Ent:
    id: int
    kind: str
    points: list = field(default_factory=list)
    layer: str = "0"


class PrivateAddModel:
    """Como o CADModel real: o criador de entidades se chama _add (nao add)."""
    def __init__(self):
        self.entities, self.survey_points, self.layers, self.current_layer, self._n = {}, {}, {"0": 1, "TOPOPONTOS": 1}, "0", 0

    def _add(self, kind, pts, radius=0.0, closed=False):
        self._n += 1
        self.entities[self._n] = Ent(self._n, kind, [(float(x), float(y)) for x, y in pts], self.current_layer)
        return self._n


def test_create_works_when_the_adder_is_private():
    m = PrivateAddModel()
    assert C.create(m, "A", 10.0, 20.0, 5.0, "C", "d") == "A"
    e = next(iter(m.entities.values()))
    assert e.kind == "point" and e.layer == "TOPOPONTOS" and e.cp["number"] == 1 and m.current_layer == "0"
    assert m.survey_points["A"].z == 5.0 and m.survey_points["A"].ids == [e.id]


def test_create_reports_candidates_when_no_adder():
    class Bad:
        entities, survey_points, layers, current_layer = {}, {}, {}, "0"

        def add_layer(self):
            pass
    with pytest.raises(AttributeError, match="candidatos: add_layer"):
        C.create(Bad(), "A", 1.0, 2.0)
