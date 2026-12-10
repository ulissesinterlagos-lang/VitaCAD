import math
import pytest
from model import via_param as V


def area(pts):
    return abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))) / 2.0


def test_perfil_coletora_offsets_and_cotas():
    s = V.padroes()["COLETORA4F"]
    p = {n: (o, z) for n, o, z in V.perfil_lado(s, "D")}
    assert p["DIV_FAIXA_1"][0] == pytest.approx(3.5) and p["LIMITE_FAIXAS"][0] == pytest.approx(7.0) and p["BORDA_PAV"][0] == pytest.approx(7.0)
    assert p["DIV_FAIXA_1"][1] == pytest.approx(-0.07) and p["BORDA_PAV"][1] == pytest.approx(-0.14)
    assert p["PE_MEIO_FIO"] == (pytest.approx(7.3), pytest.approx(-0.14 - 0.30 * 0.05))
    assert p["GUIA_TOPO_INT"][1] == pytest.approx(p["PE_MEIO_FIO"][1] + 0.15) and p["GUIA_TOPO_EXT"][0] == pytest.approx(7.45)
    assert p["PASSEIO_LIVRE_FIM"][0] == pytest.approx(9.45)
    assert p["PASSEIO_LIVRE_FIM"][1] == pytest.approx(p["GUIA_TOPO_EXT"][1] + 0.02 * 2.0)
    assert V.largura_total(s) == pytest.approx(2 * 9.45)


def test_perfil_with_median_shoulder_parking():
    s = V.padroes()["AVENIDA_CANTEIRO"]
    s.dir.acostamento, s.dir.estacionamento = 1.0, 2.2
    p = V.perfil_lado(s, "D")
    nomes = [n for n, _, _ in p]
    assert nomes[:2] == ["EIXO", "CANTEIRO_BORDA"] and p[1][1] == pytest.approx(1.5)
    assert "LIMITE_ACOSTAMENTO" in nomes and "LIMITE_ESTACIONAMENTO" in nomes
    assert {n: o for n, o, _ in p}["BORDA_PAV"] == pytest.approx(1.5 + 7.0 + 1.0 + 2.2)
    assert {n: o for n, o, _ in V.perfil_lado(s, "E")}["BORDA_PAV"] == pytest.approx(1.5 + 7.0)


def test_secao_dict_roundtrip():
    s = V.padroes()["LOCAL2F"]
    s.dir.faixas = [3.2, 3.2]
    s2 = V.secao_de_dict(V.secao_para_dict(s))
    assert s2 == s and isinstance(s2.dir, V.Lado)


def test_gerar_reta_linhas_poligonos_e_alcas():
    s = V.padroes()["COLETORA4F"]
    r = V.gerar([(0, 0), (100, 0)], s, passo=25.0)
    assert r.comprimento == pytest.approx(100.0)
    assert r.linhas["D:BORDA_PAV"][0] == pytest.approx((0.0, -7.0)) and r.linhas["E:BORDA_PAV"][-1] == pytest.approx((100.0, 7.0))
    assert area(r.poligonos["PAVIMENTO"]) == pytest.approx(100.0 * 14.0)
    assert area(r.poligonos["SARJETA_D"]) == pytest.approx(100.0 * 0.30) and area(r.poligonos["MEIO_FIO_E"]) == pytest.approx(100.0 * 0.15)
    assert area(r.poligonos["PASSEIO_D"]) == pytest.approx(100.0 * 2.0)
    assert sorted({a["estaca"] for a in r.alcas}) == [0.0, 25.0, 50.0, 75.0, 100.0]
    lbo = [a for a in r.alcas if a["uso"] == "LBO" and a["estaca"] == 25.0]
    assert sorted(round(a["y"], 3) for a in lbo) == [-6.85, 6.85] and all(a["az"] == pytest.approx(90.0) for a in lbo)
    mve = {a["uso"]: a for a in r.alcas if a["uso"].startswith("MVE") and a["lado"] == "D" and a["estaca"] == 0.0}
    assert mve["MVE_AUTO"]["y"] == pytest.approx(-(7.3 - 2.2)) and mve["MVE_COMERCIAL"]["y"] == pytest.approx(-(7.3 - 2.7))
    assert all(a["fonte"] for a in r.alcas) and len([a for a in r.alcas if a["uso"] == "LFO"]) == 5


def test_alcas_off_and_short_axis():
    r = V.gerar([(0, 0), (30, 0)], V.padroes()["LOCAL2F"], alcas=False)
    assert r.alcas == [] and r.linhas
    with pytest.raises(ValueError):
        V.gerar([(0, 0)], V.padroes()["LOCAL2F"])


def test_curva_concordancia_comprimento_e_raio():
    pts = V.arredondar([(0, 0), (100, 0), (100, 100)], 30.0)
    L = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    assert L == pytest.approx(140.0 + 30.0 * math.pi / 2, abs=0.2)
    assert pts[0] == (0.0, 0.0) and pts[-1] == (100.0, 100.0)
    arc = [p for p in pts if 70.01 < p[0] < 99.99 and p[1] > 0.01]
    assert arc and all(abs(math.dist(p, (70.0, 30.0)) - 30.0) < 1e-6 for p in arc)
    r = V.gerar([(0, 0), (100, 0), (100, 100)], V.padroes()["COLETORA4F"], raio=30.0)

    def comp(k):
        q = r.linhas[k]
        return sum(math.dist(q[i], q[i + 1]) for i in range(len(q) - 1))
    assert comp("D:BORDA_PAV") == pytest.approx(140.0 + (30.0 + 7.0) * math.pi / 2, abs=0.5)
    assert comp("E:BORDA_PAV") == pytest.approx(140.0 + (30.0 - 7.0) * math.pi / 2, abs=0.5)
    short = V.arredondar([(0, 0), (10, 0), (10, 10)], 30.0)
    assert short[0] == (0.0, 0.0) and short[-1] == (10.0, 10.0) and len(short) > 3


def test_aviso_raio_menor_que_largura():
    r = V.gerar([(0, 0), (100, 0), (100, 100)], V.padroes()["COLETORA4F"], raio=5.0)
    assert any("raio do eixo" in a for a in r.avisos)


def test_deslocar_mitra_e_estacionar_azimute():
    d = V.deslocar([(0, 0), (10, 0), (10, 10)], 2.0)
    assert d[0] == pytest.approx((0.0, -2.0)) and d[1] == pytest.approx((12.0, -2.0)) and d[2] == pytest.approx((12.0, 10.0))
    assert V.deslocar([(0, 0), (10, 0), (10, 10)], -2.0)[1] == pytest.approx((8.0, 2.0))
    n = V.estacionar([(0, 0), (0, 40)], 20.0)
    assert [round(x[0]) for x in n] == [0, 20, 40] and all(x[3] == pytest.approx(0.0) for x in n)
    assert V.estacionar([(0, 0), (0, 0)], 5.0) == []


def test_validar_contra_mbst_e_nbr9050():
    assert [x for x in V.validar(V.padroes()["COLETORA4F"]) if x[0] == "ERRO"] == []
    s = V.Secao(dir=V.Lado(faixas=[2.0], passeio=1.5, passeio_incl=4.0, faixa_servico=0.5), esq=V.Lado())
    msgs = " | ".join(m for _, m in V.validar(s))
    assert "2,50-4,00" in msgs and "faixa livre" in msgs and "6.12.1" in msgs and "0.70" in msgs
    assert any(sev == "AVISO" and "3.00" in m for sev, m in V.validar(V.Secao(dir=V.Lado(faixas=[2.8]), esq=V.Lado(faixas=[3.5]))))
    assert any(sev == "ERRO" for sev, _ in V.validar(V.Secao(velocidade=0)))


def test_largura_linha_por_velocidade():
    assert V.largura_linha("LBO", 60) == 0.10 and V.largura_linha("LFO-1", 80) == 0.15 and V.largura_linha("LMS-2", 100) == 0.15
    assert V.largura_linha("LRE", 40) == pytest.approx(0.45) and set(V.MARCAS) >= {"FTP-1", "FTP-2", "LPP", "LDP"}


def test_alcas_de_placas_urbana_reta_e_curva():
    r = V.gerar([(0, 0), (100, 0), (100, 100)], V.padroes()["COLETORA4F"], raio=30.0, passo=10.0)
    pl = [a for a in r.alcas if a["uso"] == "PLACA_URBANA" and a["lado"] == "D"]
    assert pl and all(a["fonte"].startswith("MBST Vol. I") for a in pl)
    reta, curva = [a for a in pl if not a["em_curva"]], [a for a in pl if a["em_curva"]]
    assert reta and curva
    assert all(a["afastamento_min"] == 0.30 for a in reta) and all(a["afastamento_min"] == 0.40 for a in curva)
    a0 = [a for a in pl if a["estaca"] == 0.0][0]
    assert a0["offset"] == pytest.approx(7.3 + 0.30) and a0["altura_borda_inf"] == (2.0, 2.5) and a0["angulo_placa"] == (93.0, 95.0)
    assert any("faixa livre" in x for x in r.avisos)
    assert V.gerar([(0, 0), (100, 0)], V.padroes()["COLETORA4F"], placa_larg=0.40).avisos == []


def test_placas_rural_override_e_aviso_de_calcada():
    s = V.padroes()["COLETORA4F"]
    s.dir.acostamento = 2.5
    r = V.gerar([(0, 0), (50, 0)], s, tipo_via="rural")
    a = [x for x in r.alcas if x["uso"] == "PLACA_RURAL" and x["lado"] == "D"][0]
    assert a["offset"] == pytest.approx(7.0 + 2.5 + 1.20) and a["altura_borda_inf"] == (1.2, 1.2)
    r2 = V.gerar([(0, 0), (50, 0)], V.padroes()["COLETORA4F"], afast_placa=0.10)
    assert [x for x in r2.alcas if x["uso"] == "PLACA_URBANA"][0]["afastamento_min"] == 0.10
    assert any("faixa livre" in x for x in V.gerar([(0, 0), (50, 0)], V.padroes()["COLETORA4F"], placa_larg=0.90).avisos)
    assert not [x for x in V.gerar([(0, 0), (50, 0)], V.padroes()["COLETORA4F"], placas=False).alcas if x["uso"].startswith("PLACA")]


def test_presets_sudecap_e_valores_livres():
    assert V.PRESETS_MEIO_FIO["SUDECAP_A"]["meio_fio_total"] == 0.30 and V.PRESETS_SARJETA["SUDECAP_C"]["sarjeta_incl"] == 25.0
    L = V.Lado(meio_fio_larg=0.12, meio_fio_altura=0.20, sarjeta=0.37, sarjeta_incl=7.3)
    p = {n: (o, z) for n, o, z in V.perfil_lado(V.Secao(dir=L, esq=L), "D")}
    assert p["GUIA_TOPO_EXT"][0] - p["GUIA_TOPO_INT"][0] == pytest.approx(0.12) and p["GUIA_TOPO_INT"][1] - p["PE_MEIO_FIO"][1] == pytest.approx(0.20)
    assert p["PE_MEIO_FIO"][0] - p["BORDA_PAV"][0] == pytest.approx(0.37)
