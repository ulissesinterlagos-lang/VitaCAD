import sys
import types

from core import via_hatch_faixas as V


class Layer:
    def __init__(self, c):
        self.color = c


class Model:
    def __init__(self):
        self.entities, self.layers, self.current_layer, self.n = {}, {"0": Layer("FFF")}, "0", 0

    def add_layer(self, name, color="FFFFFF", lt="CONTINUOUS", lw=0.25):
        self.layers[name] = Layer(color)

    def hatch(self, pts, pattern="LINES", angle=45.0, spacing=5.0):
        self.n += 1
        self.entities[self.n] = types.SimpleNamespace(kind="hatch", points=list(pts), pattern=pattern, layer=self.current_layer)
        return self.n


def res():
    sq = lambda x: [(x, 0), (x + 10, 0), (x + 10, 1), (x, 1)]
    return types.SimpleNamespace(poligonos={"PAVIMENTO": sq(0), "SARJETA_D": sq(20), "SARJETA_E": sq(30), "MEIO_FIO_D": sq(40), "MEIO_FIO_E": sq(50),
                                            "PASSEIO_D": sq(60), "CANTEIRO": sq(70), "MEIO_FIO_X": [(0, 0), (1, 1)]})


def fake_mod(monkeypatch):
    m = types.ModuleType("core.via_cmd")

    def _camada(model, nome, cor):
        nm = "VIA_" + nome
        if nm not in model.layers:
            model.add_layer(nm, cor)
        return nm

    def _desenhar(win, r, opts):
        ids = [101, 102]
        if opts.get("hatch"):
            for pn, pts in r.poligonos.items():
                if pn in ("PAVIMENTO", "CANTEIRO") or pn.startswith("PASSEIO"):
                    ids.append(win.model.hatch(pts, "SOLID"))
        return ids

    def _sincronizar(win, ids):
        raise RuntimeError("original quebrado")

    m._camada, m._desenhar, m._sincronizar = _camada, _desenhar, _sincronizar
    monkeypatch.setitem(sys.modules, "core", types.ModuleType("core"))
    monkeypatch.setitem(sys.modules, "core.via_cmd", m)
    return m


def mkwin():
    lines = []
    return types.SimpleNamespace(model=Model(), cli=types.SimpleNamespace(log=lines.append, lines=lines))


def test_real_key_with_underscore_meio_fio_gets_hatch_with_hash_colors(monkeypatch):
    m = fake_mod(monkeypatch)
    assert V.install(verbose=False) == ["core.via_cmd._desenhar", "core.via_cmd._sincronizar"] and V.install(verbose=False) == []
    win = mkwin()
    ids = m._desenhar(win, res(), {"hatch": True})
    by = {}
    for e in win.model.entities.values():
        by.setdefault(e.layer, []).append(e)
    assert len(by["VIA_MEIOFIO_HACH"]) == 2 and len(by["VIA_SARJETA_HACH"]) == 2 and len(win.model.entities) == 7
    assert win.model.layers["VIA_MEIOFIO_HACH"].color == "#FF3B30" and win.model.layers["VIA_SARJETA_HACH"].color == "#00D3E0"
    assert len(ids) == 9 and win.model.current_layer == "0"
    assert any("meio-fio 2, sarjeta 2" in x and "MEIO_FIO_D" in x for x in win.cli.lines)


def test_off_failure_and_sincronizar(monkeypatch):
    m = fake_mod(monkeypatch)
    V.install(verbose=False)
    win = mkwin()
    assert m._desenhar(win, res(), {"hatch": False}) == [101, 102] and not win.cli.lines
    win2 = mkwin()
    orig = win2.model.hatch

    def boom(*a, **k):
        if win2.model.current_layer.endswith("HACH"):
            raise RuntimeError("x")
        return orig(*a, **k)

    win2.model.hatch = boom
    ids = m._desenhar(win2, res(), {"hatch": True})
    assert len(ids) == 5 and win2.model.current_layer == "0" and any("falhou" in x for x in win2.cli.lines)
    calls = []
    w3 = types.SimpleNamespace(adapter=types.SimpleNamespace(add=calls.append),
                               viewport=types.SimpleNamespace(viewport=lambda: types.SimpleNamespace(update=lambda: calls.append("upd"))))
    m._sincronizar(w3, [1, 2])
    assert calls == [1, 2, "upd"]
