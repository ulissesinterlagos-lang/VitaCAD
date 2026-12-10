import math
import os
import textwrap
import types

import pytest

from core.extensions import ExtensionError, ExtensionHost


class FakeCli:
    def __init__(self):
        self.lines = []

    def log(self, m):
        self.lines.append(str(m))

    prompt = log


class FakeEnt:
    def __init__(self, i, kind, pts, layer, r=0.0, closed=False, text="", h=0.0):
        self.id, self.kind, self.points, self.layer = i, kind, pts, layer
        self.radius, self.closed, self.text, self.height, self.rotation = r, closed, text, h, 0.0


class FakeModel:
    def __init__(self):
        self.entities, self.layers, self.current_layer, self._n = {}, ["0"], "0", 0

    def _add(self, kind, pts, **k):
        self._n += 1
        self.entities[self._n] = FakeEnt(self._n, kind, pts, self.current_layer, **k)
        return self._n

    def line(self, a, b):
        return self._add("line", [a, b])

    def circle(self, c, r):
        return self._add("circle", [c], r=r)

    def polyline(self, pts, closed=False):
        return self._add("polyline", list(pts), closed=closed)

    def rect(self, a, b):
        return self._add("rect", [a, b])

    def text(self, pos, s, h=5.0, rot=0.0):
        return self._add("text", [pos], text=s, h=h)

    def add_layer(self, n):
        self.layers.append(n)

    def erase(self, ids):
        for i in ids:
            self.entities.pop(i, None)

    def pick(self, p, tol):
        for e in self.entities.values():
            for q in e.points:
                if math.hypot(q[0] - p[0], q[1] - p[1]) <= tol:
                    return e.id
        return None


class FakeManager:
    def __init__(self):
        self.macros, self.started = [], []

    def begin_macro(self, n):
        self.macros.append(("b", n))

    def end_macro(self):
        self.macros.append(("e",))

    def start(self, n):
        self.started.append(n)


def make(tmp_path, builtin=("LINE", "ZOOM")):
    cli, model, mgr = FakeCli(), FakeModel(), FakeManager()
    st = types.SimpleNamespace(base_point=None, grid=True)
    h = ExtensionHost(model, st, cli, refresh=lambda: None, manager=mgr, builtin_names=builtin,
                      app_dir=str(tmp_path / "app"), user_dir=str(tmp_path / "user"))
    return h, cli, model, mgr, st


def write(path, code):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(textwrap.dedent(code))
    return str(path)


EXT = """
def register(ext):
    @ext.command("LINHA2", alias="L2")
    def linha2(api):
        # Desenha uma linha entre dois pontos.
        p1 = yield api.getpoint("P1: ")
        if p1 is None:
            return
        p2 = yield api.getpoint("P2: ", base=p1)
        if p2 is None:
            return
        api.add_line(p1, p2, layer="EXT")
        api.princ("L=" + api.rtos(api.distance(p1, p2), 2))
    ext.menu_item("Linha 2", "LINHA2", "Extensoes/Teste")
"""


def test_load_run_with_points_and_layer(tmp_path):
    h, cli, model, mgr, st = make(tmp_path)
    f = write(tmp_path / "e1.py", EXT)
    assert h.load_file(f)
    assert h.has_command("linha2") and h.has_command("L2")
    assert h.run("L2")
    assert h.active and h.pending.kind == "point"
    h.feed_point((0, 0))
    assert st.base_point is not None
    h.feed_text("3,4")
    assert not h.active
    e = list(model.entities.values())[0]
    assert e.kind == "line" and e.layer == "EXT" and "EXT" in model.layers
    assert model.current_layer == "0"
    assert any("L=5.00" in x for x in cli.lines)
    assert mgr.macros == [("b", "LINHA2"), ("e",)]
    assert st.base_point is None
    assert h.menu_items() == [("Extensoes/Teste", "Linha 2", "LINHA2", "e1")]


def test_relative_and_polar_points(tmp_path):
    h, *_ = make(tmp_path)
    assert h._parse_point("@10,5", (1, 1)) == (11, 6)
    p = h._parse_point("@10<90", (0, 0))
    assert p[0] == pytest.approx(0, abs=1e-9) and p[1] == pytest.approx(10)
    assert h._parse_point("3 4", None) == (3, 4)
    with pytest.raises(ValueError):
        h._parse_point("abc", None)


def test_cancel_and_invalid_input(tmp_path):
    h, cli, model, mgr, st = make(tmp_path)
    h.load_file(write(tmp_path / "e1.py", EXT))
    h.run("LINHA2")
    h.feed_text("xx")
    assert h.active and any("invalida" in x for x in cli.lines)
    h.cancel()
    assert not h.active and not model.entities
    assert mgr.macros[-1] == ("e",)


def test_input_kinds_keyword_real_string_select(tmp_path):
    h, cli, model, mgr, st = make(tmp_path)
    f = write(tmp_path / "e2.py", """
        def register(ext):
            @ext.command("ENTRADAS")
            def ent(api):
                k = yield api.getkword("Modo", ["Aberto", "Fechado"], default="Aberto")
                r = yield api.getreal("Raio", default=2.5)
                n = yield api.getint("Qtd")
                s = yield api.getstring("Texto")
                a = yield api.entsel("Objeto")
                ids = yield api.ssget("Objetos")
                api.princ("RES %s %s %s %s %s %s" % (k, r, n, s, a, sorted(ids)))
    """)
    assert h.load_file(f)
    model.line((0, 0), (10, 0))
    model.line((50, 50), (60, 60))
    h.run("ENTRADAS")
    h.feed_text("f")
    h.feed_text("")
    h.feed_text("3,0")
    h.feed_text("ola mundo")
    h.feed_point((0, 0))
    h.feed_point((50, 50))
    h.feed_point((60, 60))
    h.feed_point((60, 60))
    h.feed_point((0, 0))
    h.feed_text("")
    assert not h.active
    assert any("RES Fechado 2.5 3 ola mundo 1 [1, 2]" in x for x in cli.lines), cli.lines[-5:]


def test_builtin_conflict_and_bad_extension(tmp_path):
    h, cli, *_ = make(tmp_path)
    ok = write(tmp_path / "ok.py", EXT)
    bad1 = write(tmp_path / "b1.py", "def register(ext):\n    @ext.command('LINE')\n    def f(api):\n        pass\n")
    bad2 = write(tmp_path / "b2.py", "raise RuntimeError('boom')\n")
    bad3 = write(tmp_path / "b3.py", "x = 1\n")
    assert h.load_file(ok)
    assert not h.load_file(bad1)
    assert not h.load_file(bad2)
    assert not h.load_file(bad3)
    assert not h.has_command("LINE")
    assert any("nativo" in x for x in cli.lines)
    assert h.has_command("LINHA2")


def test_runtime_error_does_not_crash(tmp_path):
    h, cli, model, mgr, st = make(tmp_path)
    f = write(tmp_path / "e3.py", """
        def register(ext):
            @ext.command("QUEBRA")
            def q(api):
                yield api.getpoint("p")
                raise ValueError("falha")
            @ext.command("SIMPLES")
            def s(api):
                api.add_circle((0, 0), 3)
    """)
    h.load_file(f)
    h.run("QUEBRA")
    h.feed_point((1, 1))
    assert not h.active and any("Erro na extensao QUEBRA" in x for x in cli.lines)
    assert h.run("SIMPLES") and len(model.entities) == 1


def test_startup_autoload_unload_reload(tmp_path):
    h, cli, model, mgr, st = make(tmp_path)
    write(tmp_path / "app" / "extensions" / "startup.py", "def register(ext):\n    pass\n")
    p = write(tmp_path / "user" / "minha.py", EXT)
    assert h.add_autoload(p) and not h.add_autoload(p)
    n = h.load_startup()
    assert n == 2 and h.has_command("LINHA2")
    assert h.reload_all() == 2 and h.has_command("L2")
    assert h.unload("minha") and not h.has_command("LINHA2") and not h.has_command("L2")
    assert h.remove_autoload(p)
    h2, *_ = make(tmp_path)
    assert h2.load_startup() == 1


def test_api_helpers_and_vars(tmp_path):
    h, cli, model, mgr, st = make(tmp_path)
    a = h.api
    assert a.distance((0, 0), (3, 4)) == 5
    assert a.angle((0, 0), (0, 1)) == pytest.approx(math.pi / 2)
    assert a.polar((1, 1), 0, 2) == (3, 1)
    assert a.inters((0, 0), (10, 10), (0, 10), (10, 0)) == pytest.approx((5, 5))
    assert a.inters((0, 0), (1, 1), (5, 0), (6, 1)) is None
    assert a.midpoint((0, 0), (2, 4)) == (1, 2)
    a.setvar("grid", False)
    assert a.getvar("grid") is False
    with pytest.raises(ExtensionError):
        a.setvar("model", 1)
    i = a.add_text((1, 1), "x", 2.0)
    j = a.add_polyline([(0, 0), (1, 1), (2, 0)], True)
    assert a.entget(j)["closed"] and a.entget(i)["text"] == "x"
    assert a.entities("polyline") == [j] and a.entlast() == j
    a.erase([i])
    assert a.entget(i) is None


def test_deferred_native_command(tmp_path):
    h, cli, model, mgr, st = make(tmp_path)
    f = write(tmp_path / "e4.py", """
        def register(ext):
            @ext.command("ZOOMX")
            def z(api):
                api.command("ZOOM")
    """)
    h.load_file(f)
    h.run("ZOOMX")
    assert mgr.started == ["ZOOM"]
