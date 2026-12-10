import os
import types

import pytest

from core import gpkg, gpkg_cmd as C


class Cli:
    def __init__(self): self.lines = []
    def log(self, s): self.lines.append(s)


class CM:
    def __init__(self): self.cli, self.started, self.cancelled = Cli(), [], 0
    def start(self, t): self.started.append(t)
    def cancel(self, silent=False): self.cancelled += 1


@pytest.fixture
def win(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    w = types.SimpleNamespace(commands=CM())
    C.install(w)
    return w


def run(w, text):
    w.commands.start("GPKG " + text)
    return w.commands.cli.lines


def txt(w): return "\n".join(w.commands.cli.lines)


def test_install_idempotent_and_passthrough(win):
    first = win.commands.start
    C.install(win)
    assert win.commands.start is first
    win.commands.start("LINE")
    win.commands.start("GPKGX")
    assert win.commands.started == ["LINE", "GPKGX"] and win.commands.cancelled == 0
    win.commands.start("geopackage")
    assert "Uso: GPKG" in win.commands.cli.lines[-1] and win.commands.cancelled == 1


def test_new_info_check_flow(win, tmp_path):
    run(win, "NEW obra 31983")
    p = str(tmp_path / "obra.gpkg")
    assert os.path.isfile(p) and "SIRGAS 2000 / UTM zone 23S" in txt(win) and "vc_parcelas" in txt(win)
    win.commands.cli.lines.clear()
    run(win, "INFO obra.gpkg")
    t = txt(win)
    for name in ("vc_parcelas", "vc_limites", "vc_vertices", "vc_pontos", "vc_textos"):
        assert name in t
    assert "EPSG 31983" in t and "POLYGON" in t and "0 feicao" in t and "31983" in t
    win.commands.cli.lines.clear()
    run(win, "CHECK obra.gpkg")
    assert "GeoPackage OK" in txt(win)
    with gpkg.GeoPackage.open(p) as g:
        assert [c[0] for c in g.layer("vc_vertices")["columns"]][-2:] == ["parcela_uid", "ordem"]
        assert g.get_meta("generator") == "VitaCAD" and g.get_meta("default_srs_id") == "31983"
        g.add_features("vc_pontos", [({"type": "Point", "coordinates": (1.0, 2.0)}, {"uid": "u", "kind": "circle"})])
    run(win, "INFO obra.gpkg")
    assert "1 feicao" in txt(win)


def test_new_without_epsg_and_errors(win, tmp_path):
    run(win, "NEW sem_crs.gpkg")
    assert "indefinido" in txt(win)
    run(win, "NEW sem_crs.gpkg")
    assert "ja existe" in win.commands.cli.lines[-1]
    run(win, "NEW x EPSG:abc")
    assert "EPSG invalido" in win.commands.cli.lines[-1]
    run(win, "NEW y 5880")
    assert "desconhecido" in win.commands.cli.lines[-1] and not os.path.exists(str(tmp_path / "y.gpkg"))
    run(win, "NEW")
    assert "faltou" in win.commands.cli.lines[-1]
    run(win, "INFO nao_existe.gpkg")
    assert "nao encontrado" in win.commands.cli.lines[-1]
    run(win, "BANANA")
    assert "desconhecido" in win.commands.cli.lines[-1]
    run(win, "")
    assert win.commands.cli.lines[-1].startswith("Uso: GPKG")


def test_quoted_path_with_spaces(win, tmp_path):
    (tmp_path / "meus projetos").mkdir()
    run(win, 'NEW "meus projetos/obra 1.gpkg" 4674')
    assert os.path.isfile(str(tmp_path / "meus projetos" / "obra 1.gpkg"))
    run(win, 'CHECK "meus projetos/obra 1.gpkg"')
    assert "GeoPackage OK" in win.commands.cli.lines[-1]


def test_check_reports_problems_and_crs_command(win, tmp_path):
    run(win, "NEW bad 31983")
    with gpkg.GeoPackage.open(str(tmp_path / "bad.gpkg")) as g:
        g.conn.execute("INSERT INTO vc_pontos(geom) VALUES (?)", (b"lixo",))
    win.commands.cli.lines.clear()
    run(win, "CHECK bad")
    assert "PROBLEMA" in txt(win) or "nao encontrado" in txt(win)
    win.commands.cli.lines.clear()
    run(win, "CHECK bad.gpkg")
    assert "PROBLEMA: vc_pontos fid 1" in txt(win)
    win.commands.cli.lines.clear()
    run(win, "CRS")
    assert "31983  SIRGAS 2000 / UTM zone 23S" in txt(win) and "4674" in txt(win)
    run(win, "CRS epsg:31983")
    assert win.commands.cli.lines[-1].startswith("PROJCS[")
    run(win, "CRS 12345")
    assert "desconhecido" in win.commands.cli.lines[-1]
