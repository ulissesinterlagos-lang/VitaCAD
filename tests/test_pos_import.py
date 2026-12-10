import math
import os
from types import SimpleNamespace as NS

import pytest

from core import pos_import as P
from ui import posimport as PI

HEAD = """% program   : RTKLIB ver.demo5
% inp file  : Rover.obs
% obs start : 2026/07/04 16:56:13.8 GPST
%  GPST                  latitude(deg) longitude(deg)  height(m)   Q  ns   sdn(m)   sde(m)   sdu(m)  sdne(m)  sdeu(m)  sdun(m) age(s)  ratio
"""


def pos_line(sec, q=1, ratio=8.5, lat=-18.757106496, lon=-44.895489763, h=584.8856, ns=13, sd=0.0044):
    s = int(sec)
    return "2026/07/04 16:%02d:%02d.%03d  %.9f  %.9f  %.4f  %d  %d  %.4f  %.4f  %.4f  0.0001  0.0002  0.0003  0.80  %.1f\n" % (
        56 + s // 60, s % 60, round((sec - s) * 1000), lat, lon, h, q, ns, sd, sd, sd * 2.5, ratio)


def write(tmp, rows, head=HEAD, name="ppk_GE.pos"):
    p = tmp / name
    p.write_text(head + "".join(rows))
    return str(p)


def test_utm_central_meridian_and_known_values():
    e, n, z, south = P.latlon_to_utm(-18.757106496, -45.0)
    assert (z, south) == (23, True) and abs(e - 500000.0) < 1e-6
    e0, n0, _z, _s = P.latlon_to_utm(0.0, -45.0)
    assert abs(e0 - 500000.0) < 1e-6 and abs(n0) < 1e-6 or abs(n0 - 10000000.0) < 1e-6
    e3, n3, _z3, _s3 = P.latlon_to_utm(-23.0, -45.0)
    assert abs(e3 - 500000.0) < 1e-6 and abs(n3 - 7456480.236) < 0.01
    e1, n1, z1, s1 = P.latlon_to_utm(45.0, 9.0)
    assert (z1, s1) == (32, False) and abs(e1 - 500000.0) < 1e-6 and abs(n1 - 4982950.400) < 0.01


def test_utm_against_pyproj_when_available():
    pyproj = pytest.importorskip("pyproj")
    tr = pyproj.Transformer.from_crs("EPSG:4674", "EPSG:31983", always_xy=True)
    for lat, lon in [(-18.757106496, -44.895489763), (-23.55052, -46.633308), (-15.793889, -47.882778), (-22.9, -43.2)]:
        e, n, z, s = P.latlon_to_utm(lat, lon, 23)
        e2, n2 = tr.transform(lon, lat)
        assert abs(e - e2) < 0.001 and abs(n - n2) < 0.001


def test_zone_and_nonstandard_longitude():
    assert P.zone_for(-44.9) == 23 and P.zone_for(-47.99) == 23 and P.zone_for(-48.01) == 22
    assert P.zone_for(-43.0) == 23 and P.zone_for(-41.9) == 24 and P.zone_for(0.1) == 31 and P.zone_for(179.9) == 60 and P.zone_for(-179.9) == 1


def test_parse_pos_and_errors(tmp_path):
    p = write(tmp_path, [pos_line(0), pos_line(1, q=2, ratio=1.2), "lixo sem formato\n", pos_line(2, q=5, ratio=0.0)])
    rows, meta = P.parse_pos(p)
    assert len(rows) == 3 and meta["bad"] == 1 and meta["tsys"] == "GPST" and meta["file"] == "ppk_GE.pos"
    r = rows[0]
    assert r["q"] == 1 and r["ns"] == 13 and r["ratio"] == 8.5 and r["sdn"] == 0.0044 and r["sdu"] == 0.011 and r["h"] == 584.8856 and r["time"] == "2026/07/04 16:56:00.000"
    assert rows[1]["t"] - rows[0]["t"] == 1.0
    with pytest.raises(P.PosError, match="XYZ"):
        P.parse_pos(write(tmp_path, [pos_line(0)], "%  GPST x-ecef(m) y-ecef(m) z-ecef(m) Q ns\n", "x.pos"))
    with pytest.raises(P.PosError, match="graus-minutos"):
        P.parse_pos(write(tmp_path, [pos_line(0)], "%  GPST latitude(d'\\\") longitude(d'\\\")  height(m)\n", "d.pos"))
    with pytest.raises(P.PosError, match="nenhuma epoca"):
        P.parse_pos(write(tmp_path, ["abc\n"], name="v.pos"))
    with pytest.raises(P.PosError, match="nao encontrado"):
        P.parse_pos(str(tmp_path / "nao.pos"))


def test_select_default_filter_step_and_cap():
    rows = [{"q": 1 if i % 4 else 2, "ratio": 8.0 if i % 10 else 2.0, "t": float(i), "sdn": 0.01, "sde": 0.02} for i in range(100)]
    kept, info = P.select(rows)
    assert info["passed"] == len([r for r in rows if r["q"] == 1 and r["ratio"] >= 3]) and info["step"] is None and not info["capped"]
    assert all(r["q"] == 1 and r["ratio"] >= 3 for r in kept)
    k2, i2 = P.select(rows, q=(1, 2), ratio=0)
    assert i2["passed"] == 100
    k3, i3 = P.select(rows, q=(1, 2), ratio=0, step=5)
    assert len(k3) == 20 and i3["step"] == 5 and k3[1]["t"] == 5.0
    k4, i4 = P.select(rows, q=(1, 2), ratio=0, maxpts=30)
    assert i4["capped"] and len(k4) <= 30 and i4["step"] >= 3.5
    k5, i5 = P.select(rows, q=(1, 2), ratio=0, maxpts=0)
    assert len(k5) == 100 and not i5["capped"]
    k6, _ = P.select(rows, q=(1, 2), ratio=0, sdmax=0.015)
    assert k6 == []
    assert P.select([], )[0] == []


def test_names_and_plan():
    assert P.next_index(["PPK0001", "PPK0007", "XPPK0100", "P1"], "PPK") == 8 and P.next_index([], "PPK") == 1
    rows = [{"lat": -18.757106496, "lon": -44.895489763, "h": 584.8856, "q": 1, "ns": 13, "sdn": 0.004, "sde": 0.005, "sdu": 0.01, "sdne": None, "sdeu": None,
             "sdun": None, "age": 0.8, "ratio": 8.5, "time": "2026/07/04 16:56:13.800", "t": 0.0}] * 2
    plan, zone, south = P.plan_points(rows, "PPK", 8, None, "a.pos")
    assert zone == 23 and south is True and plan[0]["name"] == "PPK0008" and plan[1]["name"] == "PPK0009"
    a = plan[0]["attrs"]
    assert a["height_ref"] == "elipsoidal" and a["q"] == 1 and a["sd_n"] == 0.004 and a["source"] == "a.pos" and "sd_ne" not in a and plan[0]["z"] == 584.8856
    assert 100000 < plan[0]["x"] < 900000 and 7e6 < plan[0]["y"] < 9e6
    assert P.plan_points(rows, "X", 1, 22)[1] == 22


def test_parse_options():
    o = P.parse_options(["q=1,2", "ratio=2.5", "passo=5", "max=500", "prefixo=T", "fuso=23", "traj=nao", "rotulos=sim", "sdmax=0.05", "teste"])
    assert o["q"] == (1, 2) and o["ratio"] == 2.5 and o["step"] == 5 and o["maxpts"] == 500 and o["prefix"] == "T" and o["zone"] == 23 and o["traj"] is False
    assert o["labels"] == "sim" and o["sdmax"] == 0.05 and o["test"] is True
    assert P.parse_options([])["q"] == (1,)
    for bad in (["xyz"], ["q=a"], ["passo=0"], ["fuso=99"], ["rotulos=talvez"], ["foo=1"], ["prefixo="]):
        with pytest.raises(P.PosError):
            P.parse_options(bad)


class FakeModel:
    """Modelo no modo ANTIGO (cruz + textos): so para provar o recuo do POSIMP quando o CogoPoints nao esta instalado."""
    def __init__(self):
        self.entities, self.survey_points, self.layers, self.current_layer, self._id = {}, {}, {"0": 1}, "0", 100
        self.fail_at = None

    def _new(self, kind, **kw):
        self._id += 1
        self.entities[self._id] = NS(id=self._id, kind=kind, **kw)
        return self._id

    def add_survey_point(self, name, x, y, z=0.0, code="", desc="", marker=None):
        if self.fail_at and name == self.fail_at:
            raise RuntimeError("boom")
        ids = [self._new("line", points=[(x - 1, y), (x + 1, y)]), self._new("line", points=[(x, y - 1), (x, y + 1)]),
               self._new("text", points=[(x, y)], text=name), self._new("text", points=[(x, y)], text="%.3f" % z)]
        self.survey_points[name] = NS(name=name, x=x, y=y, z=z, code=code, desc=desc, ids=ids)
        return name

    def remove_survey_point(self, name):
        p = self.survey_points.pop(name, None)
        for i in (p.ids if p else []):
            self.entities.pop(i, None)

    def add_layer(self, name, color, lt, lw):
        self.layers[name] = NS(color=color)

    def draw_polyline_on(self, layer, pts, closed=False):
        return self._new("polyline", points=list(pts), layer=layer, closed=closed)


def make_win(model=None):
    log, calls = [], []
    cm = NS(started=[], cancel=lambda silent=False: None, push_undo=lambda: calls.append("push"), pop_undo=lambda: calls.append("pop"))
    cm.start = lambda t: cm.started.append(t)
    win = NS(model=model or FakeModel(), commands=cm, cli=NS(log=log.append), adapter=NS(sync=lambda: calls.append("sync")),
             viewport=NS(zoom_extents=lambda: calls.append("zoom")), after_model_change=lambda: calls.append("after"))
    return win, log, calls


def posfile(tmp, n=60, q_every=0):
    rows = [pos_line(i, q=(2 if q_every and i % q_every == 0 else 1), ratio=8.0, lat=-18.757106 + i * 1e-6, lon=-44.895489 + i * 1e-6) for i in range(n)]
    return write(tmp, rows)


def test_run_creates_points_attrs_and_trajectory_old_mode(tmp_path):
    win, log, calls = make_win()
    lines = PI.run(win, [posfile(tmp_path, 60, q_every=5)])
    m = win.model
    txt = "\n".join(lines)
    assert "60 epocas (Q=1 fixa 48, Q=2 flutuante 12)" in txt and "48 aceita(s)" in txt and "fuso 23S" in txt and "PPK0001..PPK0048" in txt
    assert len(m.survey_points) == 48 and calls[0] == "push" and calls[-3:] == ["sync", "zoom", "after"] and "PENDENTE" in txt
    sp = m.survey_points["PPK0001"]
    assert sp.attrs["q"] == 1 and sp.attrs["height_ref"] == "elipsoidal" and sp.code == "PPK" and sp.desc == "ppk_GE.pos"
    assert any(getattr(e, "kind", "") == "polyline" and len(e.points) == 48 and e.layer == "PPK_TRAJETORIA" for e in m.entities.values()) and "PPK_TRAJETORIA" in m.layers
    assert "48 CogoPoint(s) criado(s) e trajetoria" in txt


def test_run_name_continuation_and_cap(tmp_path):
    win, log, calls = make_win()
    p = posfile(tmp_path, 120)
    lines = PI.run(win, [p, "max=40", "traj=nao"])
    m = win.model
    assert "automatico, max=40" in "\n".join(lines) and 20 <= len(m.survey_points) <= 40
    assert not any(e.kind == "polyline" for e in m.entities.values())
    n1 = len(m.survey_points)
    PI.run(win, [p, "passo=1", "traj=nao"])
    assert len(m.survey_points) == n1 + 120 and f"PPK{n1 + 1:04d}" in m.survey_points and "PPK0001" in m.survey_points
    PI.run(win, [p, "passo=60", "prefixo=T", "rotulos=sim", "traj=nao"])
    assert "T0001" in m.survey_points


def test_run_test_mode_no_match_and_errors(tmp_path):
    win, log, calls = make_win()
    p = posfile(tmp_path, 30)
    out = PI.run(win, [p, "teste"])
    assert out[-1] == "Modo teste: nada foi criado." and not win.model.survey_points and not calls
    out = PI.run(win, [p, "q=5"])
    assert "Nenhuma epoca passou no filtro" in out[-1] and not calls
    assert PI.run(win, [])[0].startswith("Uso: RTK POSIMP") and PI.run(win, ["?"])[0].startswith("Uso:")
    assert PI.run(win, [str(tmp_path / "nao.pos")])[0].startswith("RTK POSIMP: arquivo nao encontrado")
    assert PI.run(win, [p, "foo=1"])[0].startswith("RTK POSIMP: opcao desconhecida")
    assert not win.model.survey_points and not calls


def test_run_failure_rolls_back(tmp_path):
    m = FakeModel()
    m.fail_at = "PPK0003"
    win, log, calls = make_win(m)
    out = PI.run(win, [posfile(tmp_path, 10)])
    assert "falha ao criar os pontos (boom); nada foi alterado." in out[-1] and not m.survey_points and not m.entities and calls == ["push", "pop"]
    bare = NS(model=NS(entities={}, survey_points={}), commands=NS(), cli=NS(log=log.append), adapter=NS(sync=lambda: None))
    assert "nao tem add_survey_point" in PI.run(bare, [posfile(tmp_path, 5)])[-1]


def test_install_routes_command_and_passthrough(tmp_path):
    win, log, calls = make_win()
    PI.install(win)
    p = posfile(tmp_path, 12)
    win.commands.start('RTK POSIMP "%s" teste' % p)
    assert log[-1] == "Modo teste: nada foi criado." and win.commands.started == []
    win.commands.start("rtk pospts " + p + " teste")
    win.commands.start("RTK PPK a b")
    win.commands.start("L")
    assert win.commands.started == ["RTK PPK a b", "L"]
    win.commands.start("RTK POSIMP")
    assert log[-1].startswith("Uso: RTK POSIMP")
