import csv
import types

import pytest

from core import via_cmd as C
from model import via_param as V
from model import via_quant as Q
from model.cad_model_fase3 import CADModelFase3


def _res(nome="COLETORA4F", pts=((0, 0), (100, 0)), **kw):
    sec = V.padroes()[nome]
    return sec, V.gerar(list(pts), sec, kw.get("raio", 0.0), 25.0, 0.15, True, True, "urbana", 0.5, 1000.0, None)


def _soma(rows, chave, lado=None):
    return sum(r["quantidade"] for r in rows if r["chave"] == chave and (lado is None or r["lado"] == lado))


def test_straight_collector_known_values():
    sec, res = _res()
    rows = Q.quantificar_res("A", sec, res)
    assert _soma(rows, "EIXO_M") == pytest.approx(100.0)
    assert _soma(rows, "PAV_M2") == pytest.approx(100 * 14.0)
    for lado in ("D", "E"):
        assert _soma(rows, "SARJETA_M", lado) == pytest.approx(100.0)
        assert _soma(rows, "MEIOFIO_M", lado) == pytest.approx(100.0)
        assert _soma(rows, "SARJETA_M2", lado) == pytest.approx(100 * 0.30)
        assert _soma(rows, "PASSEIO_M2", lado) == pytest.approx(100 * 2.0)
        assert _soma(rows, "LINHA_DIV_FAIXA_M", lado) == pytest.approx(100.0)
        assert _soma(rows, "LINHA_BORDA_PISTA_M", lado) == pytest.approx(100.0)
    assert _soma(rows, "CANTEIRO_M2") == 0 and _soma(rows, "SARJETA_M3") == 0
    n_placas = len([a for a in res.alcas if str(a["uso"]).startswith("PLACA")])
    assert n_placas > 0 and _soma(rows, "PLACA_UN") == n_placas
    assert Q.totais(rows)["SARJETA_M"] == pytest.approx(200.0) and list(Q.totais(rows))[0] == "EIXO_M"


def test_median_and_sarjeta_volume():
    sec, res = _res("AVENIDA_CANTEIRO")
    sec.dir.sarjeta_esp = sec.esq.sarjeta_esp = 0.10
    rows = Q.quantificar_res("A", sec, V.gerar([(0, 0), (100, 0)], sec, 0.0, 25.0, 0.15, True, True, "urbana", 0.5, 1000.0, None))
    assert _soma(rows, "CANTEIRO_M2") == pytest.approx(100 * 3.0)
    assert _soma(rows, "SARJETA_M3", "D") == pytest.approx(100 * 0.30 * 0.10)


def test_curve_lengths_follow_the_arc():
    sec, res = _res(pts=((0, 0), (100, 0), (100, 100)), raio=30.0)
    rows = Q.quantificar_res("A", sec, res)
    assert _soma(rows, "EIXO_M") == pytest.approx(res.comprimento) and 130 < res.comprimento < 200
    assert _soma(rows, "SARJETA_M", "D") != pytest.approx(_soma(rows, "SARJETA_M", "E"))


class Cli:
    def __init__(self):
        self.lines = []

    def log(self, m):
        self.lines.append(str(m))


def make():
    m = CADModelFase3()
    cm = types.SimpleNamespace(_sel=set(), push_undo=lambda: None)
    ad = types.SimpleNamespace(add=lambda i: None, remove=lambda ids: None)
    vp = types.SimpleNamespace(viewport=lambda: types.SimpleNamespace(update=lambda: None))
    return types.SimpleNamespace(model=m, commands=cm, adapter=ad, viewport=vp, cli=Cli()), m, cm


def test_model_totals_warnings_and_csv(tmp_path):
    win, m, cm = make()
    rows, av = Q.quantificar_modelo(m)
    assert rows == [] and any("Nenhuma via" in a for a in av)
    cm._sel = {m.polyline([(0, 0), (100, 0)], False)}
    C.executar(win, "GERAR NOME=AV1 SECAO=COLETORA4F PASSO=25")
    rows, av = Q.quantificar_modelo(m)
    assert not av and {r["via"] for r in rows} == {"AV1"} and _soma(rows, "PAV_M2") == pytest.approx(1400)
    C.executar(win, "APAGAR AV1")
    rows2, av2 = Q.quantificar_modelo(m)
    assert any("nao esta desenhada" in a for a in av2) and _soma(rows2, "PAV_M2") == pytest.approx(1400)
    C.estado(m)[0]["AV1"]["secao"] = "NAO_EXISTE"
    rows3, av3 = Q.quantificar_modelo(m)
    assert rows3 == [] and any("nao existe" in a for a in av3)
    p = tmp_path / "pasta com espaco" 
    p.mkdir()
    n = Q.escrever_csv(str(p / "q.csv"), rows)
    lidas = list(csv.DictReader(open(p / "q.csv", encoding="utf-8-sig"), delimiter=";"))
    assert n == len(lidas) == len(rows) and lidas[0]["quantidade"] == "100,0000"
    assert Q.por_via(rows)["AV1"]["PAV_M2"] == pytest.approx(1400) and any("PAV_M2" in ln for ln in Q.texto_totais(rows))


def test_names_used_exist_in_real_sources():
    import pathlib
    root = pathlib.Path(__file__).resolve().parent.parent
    cmd = (root / "core" / "via_cmd.py").read_text(encoding="utf-8")
    par = (root / "model" / "via_param.py").read_text(encoding="utf-8")
    assert "def estado(" in cmd and "def executar(" in cmd
    for n in ("PE_MEIO_FIO", "GUIA_TOPO_INT", "DIV_FAIXA_", "LIMITE_FAIXAS", '"PAVIMENTO"', '"SARJETA"', '"PASSEIO_%s"', '"CANTEIRO"', "sarjeta_esp", "def gerar(", "poligonos"):
        assert n in par, n
