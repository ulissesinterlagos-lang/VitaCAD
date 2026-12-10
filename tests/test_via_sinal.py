import math
import types

import pytest

from core import via_cmd as C
from core import via_sinal_cmd as K
from model import via_param as V
from model import via_quant as Q
from model import via_sinal as S
from model.cad_model_fase3 import CADModelFase3


def straight(nome="COLETORA4F", v=None, n=100.0):
    sec = V.padroes()[nome]
    if v is not None:
        sec.velocidade = v
    return sec, V.gerar([(0.0, 0.0), (n, 0.0)], sec, 0.0, 25.0, 0.15, True, True, "urbana", 0.5, 1000.0, None)


def test_cadence_table_and_defaults_agreed_with_user():
    assert S.cadencia_padrao(50) == (2.0, 4.0) and S.cadencia_padrao(60) == (2.0, 4.0)
    assert S.cadencia_padrao(70) == (3.0, 9.0) and S.cadencia_padrao(79.9) == (3.0, 9.0) and S.cadencia_padrao(80) == (3.0, 9.0) and S.cadencia_padrao(100) == (3.0, 9.0)
    assert (4.0, 12.0) in S.cadencias_validas(80) and (4.0, 12.0) not in S.cadencias_validas(79) and (1.0, 2.0) in S.cadencias_validas(40)
    assert [S.faixa_vel(v) for v in (30, 60, 60.1, 79.9, 80, 110)] == [0, 0, 1, 1, 2, 2]


def test_geometry_helpers():
    pts = [(0, 0), (10, 0), (10, 10)]
    assert S.comprimento(pts) == pytest.approx(20)
    assert S.trecho(pts, 5, 15) == [(5.0, 0.0), (10.0, 0.0), (10.0, 5.0)]
    d = S.tracejar([(0, 0), (100, 0)], 3.0, 9.0)
    assert len(d) == 9 and sum(S.comprimento(x) for x in d) == pytest.approx(27.0) and d[1][0] == pytest.approx((12.0, 0.0))
    a = S.tracejar([(0, 0), (100, 0)], 3.0, 9.0, ajustar=True)
    assert S.espaco_ajustado(100.0, 3.0, 9.0) == pytest.approx(97.0 / 8 - 3.0) and a[-1][-1][0] == pytest.approx(100.0) and len(a) == 9
    poly = S.faixa_poligono([(0, 0), (100, 0)], 0.10)
    assert V.deslocar([(0, 0), (1, 0)], 1.0)[0][1] < 0
    area = abs(sum(poly[i][0] * poly[(i + 1) % 4][1] - poly[(i + 1) % 4][0] * poly[i][1] for i in range(4))) / 2
    assert len(poly) == 4 and area == pytest.approx(10.0) and S.faixa_poligono([(0, 0)], 0.1) is None


def cfg(**kw):
    sec = V.padroes()["COLETORA4F"]
    c, e, a = S.configurar({k.upper(): v for k, v in kw.items()}, sec)
    assert not e, e
    return c


def test_marks_on_straight_collector_default_speed_50():
    sec, res = straight()
    ms = S.marcas(res, sec, cfg(), 0.15)
    por = {}
    for m in ms:
        por.setdefault(m["tipo"], []).append(m)
    assert len(por["LFO"]) == 1 and por["LFO"][0]["nome"] == "LFO-1" and por["LFO"][0]["comprimento"] == pytest.approx(100.0) and por["LFO"][0]["area"] == pytest.approx(10.0)
    assert len(por["LMS"]) == 2 and all(m["nome"] == "LMS-2" for m in por["LMS"])
    assert sum(m["comprimento"] for m in por["LMS"]) == pytest.approx(2 * 34.0) and sum(m["area"] for m in por["LMS"]) == pytest.approx(6.8)
    assert len(por["LBO"]) == 2 and sum(m["comprimento"] for m in por["LBO"]) == pytest.approx(200.0)
    ys = sorted(round(m["partes"][0][0][1], 3) for m in por["LBO"])
    assert ys == [-6.8, 6.8]  # borda do pavimento a 7,00 m: recuo 0,15 m + metade da largura (0,05 m) para dentro


def test_width_by_speed_lfo2_lfo3_and_lbo_off():
    sec, res = straight(v=80)
    ms = S.marcas(res, sec, cfg(EIXO="LFO-3", LMS="NENHUMA", LBO="OFF"), 0.15)
    assert len(ms) == 2 and all(m["largura"] == 0.15 for m in ms) and sorted(round(m["partes"][0][0][1], 3) for m in ms) == [-0.15, 0.15]
    sec2, res2 = straight(v=80)
    m2 = S.marcas(res2, sec2, cfg(EIXO="LFO-2", LMS="NENHUMA", LBO="OFF"), 0.15)
    assert m2[0]["comprimento"] == pytest.approx(27.0) and m2[0]["nome"] == "LFO-2"


def test_configurar_errors_and_warnings():
    sec = V.padroes()["COLETORA4F"]
    c, e, a = S.configurar({"EIXO": "XX", "LMS": "YY"}, sec)
    assert len(e) == 2
    c, e, a = S.configurar({"CAD": "5/5"}, sec)
    assert e and "2/4" in e[0] and "CADLIVRE" in e[0]
    c, e, a = S.configurar({"CAD": "5,5/7", "CADLIVRE": "ON"}, sec)
    assert not e and c["cad"] == [5.5, 7.0]
    assert S.configurar({"CAD": "abc"}, sec)[1]
    c, e, a = S.configurar({}, V.padroes()["AVENIDA_CANTEIRO"])
    assert c["eixo"] == "NENHUMA" and a and not e
    c, e, a = S.configurar({"CAD": "2/6"}, sec)
    assert not e and c["cad"] == [2.0, 6.0]


class Cli:
    def __init__(self):
        self.lines = []

    def log(self, m):
        self.lines.append(str(m))


def make():
    m = CADModelFase3()
    cm = types.SimpleNamespace(_sel=set(), undos=0, started=[])
    cm.push_undo = lambda: setattr(cm, "undos", cm.undos + 1)
    cm.cancel = lambda silent=False: None
    cm.start = cm.started.append
    ad = types.SimpleNamespace(added=[], removed=[])
    ad.add, ad.remove = ad.added.append, ad.removed.extend
    vp = types.SimpleNamespace(viewport=lambda: types.SimpleNamespace(update=lambda: None))
    win = types.SimpleNamespace(model=m, commands=cm, adapter=ad, viewport=vp, cli=Cli())
    return win, m, cm


def hatches(m, layer=None):
    return [e for e in m.entities.values() if e.kind == "hatch" and (layer is None or e.layer == layer)]


def test_command_draws_replaces_and_erases():
    win, m, cm = make()
    cm.start = lambda t: None
    cm._sel = {m.polyline([(0, 0), (100, 0)], False)}
    C.executar(win, "GERAR NOME=A1 SECAO=COLETORA4F PASSO=25")
    camada0 = m.current_layer
    assert K.executar(win, " A1")[0].startswith("VIA SINAL A1")
    n1 = (len(hatches(m, "VIA_SH_LFO")), len(hatches(m, "VIA_SH_LMS")), len(hatches(m, "VIA_SH_LBO")))
    assert n1 == (1, 2 * 17, 2) and m.current_layer == camada0
    assert C.estado(m)[0]["A1"]["sinal"]["eixo"] == "LFO-1"
    assert K.executar(win, " A1 EIXO=LFO-2 CAD=3/9")[0].startswith("ERRO") and len(hatches(m, "VIA_SH_LFO")) == 1
    out = K.executar(win, " A1 EIXO=LFO-2 LMS=NENHUMA LBO=OFF CAD=2/4")
    assert out[-1].startswith("VIA SINAL A1") and len(hatches(m, "VIA_SH_LFO")) == 17 and not hatches(m, "VIA_SH_LMS") and not hatches(m, "VIA_SH_LBO")
    assert any("A1" in x and "EIXO=LFO-2" in x for x in K.executar(win, " LISTA"))
    assert K.executar(win, " A1 APAGAR")[0].endswith("marcas apagadas.") and not hatches(m, "VIA_SH_LFO") and "sinal" not in C.estado(m)[0]["A1"]
    assert K.executar(win, " ZZ")[0].startswith("VIA SINAL: via 'ZZ' nao existe") and K.executar(win, " A1 CAD=9/9")[0].startswith("ERRO")
    assert K.executar(win, "")[0].startswith("VIA SINAL <via>")


def test_quantities_flow_into_via_quant_and_install_routes_apagar():
    win, m, cm = make()
    cm._sel = {m.polyline([(0, 0), (100, 0)], False)}
    C.executar(win, "GERAR NOME=A1 SECAO=COLETORA4F PASSO=25")
    cm.start = lambda t: C.executar(win, t[4:]) if t.upper().startswith("VIA ") else None
    K.install(win)
    K.install(win)
    cm.start("VIA SINAL A1")
    assert any("VIA SINAL A1" in x for x in win.cli.lines) and hatches(m, "VIA_SH_LBO")
    rows, av = Q.quantificar_modelo(m)
    tot = Q.totais(rows)
    assert tot["SH_LFO_M"] == pytest.approx(100.0) and tot["SH_LFO_M2"] == pytest.approx(10.0) and tot["SH_LBO_M"] == pytest.approx(200.0) and tot["SH_LMS_M"] == pytest.approx(68.0)
    assert list(tot).index("SH_LFO_M") > list(tot).index("PLACA_UN") and "SH_LBO_M2" in Q.CHAVES and any("SH_LFO_M2" in ln for ln in Q.texto_totais(rows))
    cm.start("VIA APAGAR A1")
    assert not hatches(m, "VIA_SH_LFO") and not hatches(m, "VIA_SH_LBO")
    cm.start("VIA  sinal   a1   eixo=lfo-2")
    assert len(hatches(m, "VIA_SH_LFO")) == 17 and C.estado(m)[0]["A1"]["sinal"]["eixo"] == "LFO-2"


def test_names_used_exist_in_real_sources():
    import pathlib
    root = pathlib.Path(__file__).resolve().parent.parent
    cmd = (root / "core" / "via_cmd.py").read_text(encoding="utf-8")
    par = (root / "model" / "via_param.py").read_text(encoding="utf-8")
    qnt = (root / "model" / "via_quant.py").read_text(encoding="utf-8")
    for n in ("def _camada(", "def _sincronizar(", "def kv(", "def estado(", "model.current_layer"):
        assert n in cmd, n
    for n in ("def deslocar(", "def largura_linha(", "def gerar(", '"EIXO"', "BORDA_PAV", "DIV_FAIXA"):
        assert n in par, n
    assert "def gerar_res(" in qnt and "ORDEM" in qnt and "def quantificar_modelo(" in qnt
