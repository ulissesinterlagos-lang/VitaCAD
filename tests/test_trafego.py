"""Testes unitários para model.trafego (Bloco IV-F)."""
import pytest
import math
from model import trafego as T


class TestDVU:
    """Testes da Distância de Visibilidade de Ultrapassagem (MBST Vol. IV)."""
    
    def test_dvu_tabela_valores_oficiais(self):
        """Confere todos os valores da tabela DVU do MBST Vol. IV."""
        assert T.DVU_M[40] == 140
        assert T.DVU_M[50] == 160
        assert T.DVU_M[60] == 180
        assert T.DVU_M[70] == 210
        assert T.DVU_M[80] == 245
        assert T.DVU_M[90] == 280
        assert T.DVU_M[100] == 320
        assert T.DVU_M[110] == 355
    
    def test_dvu_tabela_velocidade_inexistente_levanta_erro(self):
        """Velocidades fora da tabela devem levantar ValueError."""
        with pytest.raises(ValueError):
            T.dvu_tabela(30)
        with pytest.raises(ValueError):
            T.dvu_tabela(120)
    
    def test_verificar_proibicao_ultrapassagem_proibir(self):
        """Visibilidade <= DVU deve proibir."""
        proibida, msg = T.verificar_proibicao_ultrapassagem(60, 180.0)
        assert proibida is True
        assert "PROIBIR" in msg
    
    def test_verificar_proibicao_ultrapassagem_permitir(self):
        """Visibilidade > DVU deve permitir."""
        proibida, msg = T.verificar_proibicao_ultrapassagem(60, 181.0)
        assert proibida is False
        assert "PERMITIR" in msg


class TestLRV:
    """Testes das Linhas de Redução de Velocidade (MBST Vol. IV)."""
    
    def test_largura_lrv_cortes_corretos(self):
        """Cortes: v < 60 → 0,20; 60 ≤ v ≤ 80 → 0,30; v > 80 → 0,40."""
        assert T.largura_lrv(50) == 0.20
        assert T.largura_lrv(59) == 0.20
        assert T.largura_lrv(60) == 0.30  # 60 pertence à segunda faixa
        assert T.largura_lrv(70) == 0.30
        assert T.largura_lrv(80) == 0.30  # 80 pertence à segunda faixa
        assert T.largura_lrv(81) == 0.40
        assert T.largura_lrv(100) == 0.40
    
    def test_cadencia_lrv_usa_tabela_mbst(self):
        """Cadência da LRV deve usar a mesma tabela da LFO-2/LMS-2."""
        # v < 60: padrão acordado 2/4
        t, e = T.cadencia_lrv(50)
        assert (t, e) == (2.0, 4.0)
        
        # 60 ≤ v ≤ 80: padrão acordado 3/9
        t, e = T.cadencia_lrv(70)
        assert (t, e) == (3.0, 9.0)
        
        # v > 80: padrão acordado 3/9
        t, e = T.cadencia_lrv(90)
        assert (t, e) == (3.0, 9.0)


class TestDVP:
    """Testes da Distância de Visibilidade de Parada (DNIT/ABNT)."""
    
    def test_calcular_dvp_analitico_basico(self):
        """Cálculo básico com parâmetros padrão."""
        res = T.calcular_dvp_analitico(80.0, tempo_reacao_s=2.5, gradiente=0.0)
        
        # d_reacao = 0.278 * 80 * 2.5 = 55.6
        assert abs(res.d_reacao - 55.6) < 0.1
        # d_frenagem = 80^2 / (254 * f) onde f ≈ 0.31 para 80 km/h
        # 6400 / (254 * 0.31) ≈ 81.3
        assert res.d_frenagem > 0
        assert res.dvp_total == res.d_reacao + res.d_frenagem
        assert res.tempo_reacao_s == 2.5
        assert res.velocidade_kmh == 80.0
    
    def test_dvp_gradiente_aclive_reduz_distancia(self):
        """Aclive (gradiente > 0) deve reduzir DVP."""
        res_plano = T.calcular_dvp_analitico(80.0, gradiente=0.0)
        res_aclive = T.calcular_dvp_analitico(80.0, gradiente=0.05)  # 5% aclive
        assert res_aclive.dvp_total < res_plano.dvp_total
    
    def test_dvp_gradiente_declive_aumenta_distancia(self):
        """Declive (gradiente < 0) deve aumentar DVP."""
        res_plano = T.calcular_dvp_analitico(80.0, gradiente=0.0)
        res_declive = T.calcular_dvp_analitico(80.0, gradiente=-0.05)  # 5% declive
        assert res_declive.dvp_total > res_plano.dvp_total
    
    def test_atrito_longitudinal_interpolacao(self):
        """Atrito deve interpolar entre valores tabelados."""
        # Valores tabelados: 60→0.33, 70→0.32
        f60 = T.atrito_longitudinal(60)
        f70 = T.atrito_longitudinal(70)
        f65 = T.atrito_longitudinal(65)
        assert f60 == 0.33
        assert f70 == 0.32
        assert f60 > f65 > f70  # decresce com velocidade


class TestCapacidadeELOS:
    """Testes de Capacidade e Nível de Serviço (HCM/DNIT)."""
    
    def test_capacidade_faixa_basica_valores_razoaveis(self):
        """Capacidade base deve retornar valores na faixa esperada."""
        cap = T.capacidade_faixa_basica(largura_faixa_m=3.5, tipo_terreno="plano", percentual_pesados=0.1)
        # Capacidade ideal 2200 * ajustes ≈ 1800-2000 veic/h/faixa
        assert 1500 < cap < 2300
    
    def test_capacidade_faixa_exclusiva_maior(self):
        """Faixa exclusiva deve ter capacidade maior."""
        cap_comum = T.capacidade_faixa_basica(faixa_exclusiva=False)
        cap_excl = T.capacidade_faixa_basica(faixa_exclusiva=True)
        assert cap_excl > cap_comum
    
    def test_los_rodovia_pista_simples_retorna_los_valido(self):
        """LOS pista simples deve retornar enum válido."""
        res = T.calcular_los_rodovia_pista_simples(
            fluxo_veic_h=1000, fluxo_direcao_principal_veic_h=600,
            n_faixas=1, velocidade_livre_kmh=80
        )
        assert isinstance(res.los, T.NivelServico)
        assert res.los in T.NivelServico
        assert res.procedimento.startswith("HCM Capítulo 15")
        assert res.edicao_hcm == "HCM 2010/2016"
    
    def test_los_rodovia_multiplas_faixas_retorna_los_valido(self):
        """LOS múltiplas faixas deve retornar enum válido."""
        res = T.calcular_los_rodovia_multiplas_faixas(
            fluxo_veic_h=2000, n_faixas=2, velocidade_livre_kmh=100
        )
        assert isinstance(res.los, T.NivelServico)
        assert res.indicador_principal == "densidade (veic/km/faixa)"
        assert res.procedimento.startswith("HCM Capítulo 12")
    
    def test_los_autoestrada_retorna_los_valido(self):
        """LOS autoestrada deve retornar enum válido."""
        res = T.calcular_los_autoestrada(
            fluxo_veic_h=3000, n_faixas=3, velocidade_livre_kmh=110
        )
        assert isinstance(res.los, T.NivelServico)
        assert res.procedimento.startswith("HCM Capítulo 10")
    
    def test_los_semaforizado_retorna_dict(self):
        """LOS semafórico deve retornar resultados por movimento."""
        fluxos = {"N-S": 800, "E-W": 600}
        saturacoes = {"N-S": 1800, "E-W": 1800}
        resultados, info = T.calcular_los_intersecao_semaforizada(fluxos, saturacoes)
        assert "N-S" in resultados
        assert "E-W" in resultados
        assert isinstance(resultados["N-S"], T.ResultadoLOS)
        assert "tempo_ciclo_s" in info
        assert 60 <= info["tempo_ciclo_s"] <= 180
    
    def test_los_nao_semaforizado_saturado_retorna_F(self):
        """Fluxo > capacidade deve retornar LOS F."""
        res = T.calcular_los_intersecao_nao_semaforizada(fluxo_movimento_veic_h=2000, capacidade_movimento_veic_h=1500)
        assert res.los == T.NivelServico.F
        assert res.v_c_ratio > 1.0


class TestVeiculosDNIT:
    """Testes da biblioteca de veículos de projeto DNIT IPR 718."""
    
    def test_veiculos_dnit_tem_5_categorias(self):
        """Deve ter 5 categorias base: VP, CO, O, SR, RE."""
        assert len(T.VEICULOS_DNIT) == 5
        codigos = {v.codigo for v in T.VEICULOS_DNIT.values()}
        assert codigos == {T.CategoriaVeiculoDNIT.VP, T.CategoriaVeiculoDNIT.CO,
                          T.CategoriaVeiculoDNIT.O, T.CategoriaVeiculoDNIT.SR,
                          T.CategoriaVeiculoDNIT.RE}
    
    def test_dimensoes_dnit_conferem_tabela(self):
        """Dimensões devem conferir com a tabela do IPR 718."""
        vp = T.VEICULOS_DNIT[T.CategoriaVeiculoDNIT.VP]
        assert vp.comprimento_total_m == 5.80
        assert vp.largura_m == 2.10
        assert vp.raio_externo_minimo_m == 7.30
        assert vp.raio_interno_minimo_m == 4.70
        
        sr = T.VEICULOS_DNIT[T.CategoriaVeiculoDNIT.SR]
        assert sr.comprimento_total_m == 16.80
        assert sr.largura_m == 2.60
        assert sr.raio_externo_minimo_m == 13.70
        assert sr.raio_interno_minimo_m == 6.00
    
    def test_veiculos_especiais_tem_status_pendente(self):
        """Veículos especiais devem ter status de validação pendente."""
        for cod, esp in T.VEICULOS_ESPECIAIS.items():
            assert esp["status_validacao"] == "pendente"
            assert "comprimento_total_m" in esp
            assert "largura_m" in esp


class TestSweptPath:
    """Testes de Swept Path (trajetória de veículos)."""
    
    def test_calcular_trajetoria_ackermann_retorna_trajetoria(self):
        """Deve retornar trajetória com pontos e envelope."""
        veiculo = T.VEICULOS_DNIT[T.CategoriaVeiculoDNIT.VP]
        caminho = [(0, 0), (10, 0), (10, 10), (0, 10), (0, 0)]  # quadrado 10x10
        traj = T.calcular_trajetoria_ackermann(veiculo, caminho, velocidade_kmh=10)
        
        assert isinstance(traj, T.TrajetoriaVeiculo)
        assert len(traj.pontos) > 0
        assert len(traj.envelope) >= 3  # convex hull
        assert traj.veiculo_codigo == "VP"
    
    def test_verificar_interferencia_swept_detecta_conflito(self):
        """Deve detectar interferência entre envelope e obstáculo."""
        from shapely.geometry import Polygon
        envelope = [(0, 0), (10, 0), (10, 5), (0, 5)]  # retângulo 10x5
        obstaculos = [[(5, 2), (15, 2), (15, 7), (5, 7)]]  # retângulo sobreposto
        conflitos = T.verificar_interferencia_swept(envelope, obstaculos)
        assert len(conflitos) == 1
        assert conflitos[0]["tipo"] == "interferencia"
        assert conflitos[0]["area_interferencia_m2"] > 0


class TestSemaforo:
    """Testes de Semáforo (CONTRAN Vol. IV)."""
    
    def test_calcular_tempos_semaforo_webster_ciclo_valido(self):
        """Ciclo calculado deve estar entre 60 e 180s."""
        fluxos = {"N-S": 800, "E-W": 600}
        saturacoes = {"N-S": 1800, "E-W": 1800}
        ciclo = T.calcular_tempos_semaforo_webster(fluxos, saturacoes)
        assert 60 <= ciclo.tempo_ciclo_s <= 180
        assert len(ciclo.fases) == 2
    
    def test_validar_ciclo_semaforico_detecta_erros(self):
        """Validação deve detectar ciclo menor que soma das fases."""
        fases = [
            T.FaseSemaforo("N-S", ["N-S"], 50, amarelo_s=3, vermelho_todos_s=2),
            T.FaseSemaforo("E-W", ["E-W"], 50, amarelo_s=3, vermelho_todos_s=2),
        ]
        ciclo = T.CicloSemaforico(fases=fases, tempo_ciclo_s=100)  # soma = 110 > 100
        erros = ciclo.validar()
        assert len(erros) > 0
        assert any("menor que soma" in e for e in erros)
    
    def test_amarelo_minimo_3s(self):
        """Tempo amarelo mínimo deve ser 3s (CONTRAN)."""
        fase = T.FaseSemaforo("Teste", ["mov"], 10, amarelo_s=2.0)
        ciclo = T.CicloSemaforico(fases=[fase], tempo_ciclo_s=60)
        erros = ciclo.validar()
        assert any("amarelo deve ser" in e for e in erros)
    
    def test_vermelho_todos_minimo_2s(self):
        """All-red mínimo deve ser 2s."""
        fase = T.FaseSemaforo("Teste", ["mov"], 10, amarelo_s=3, vermelho_todos_s=1.0)
        ciclo = T.CicloSemaforico(fases=[fase], tempo_ciclo_s=60)
        erros = ciclo.validar()
        assert any("all-red deve ser" in e for e in erros)


class TestIntersecao:
    """Testes de validação geométrica de interseções (DNIT IPR 718)."""
    
    def test_validar_intersecao_basica_retorna_avisos(self):
        """Deve retornar avisos para geometrias fora do recomendado."""
        inter = T.IntersecaoGeometrica(
            tipo="cruzamento",
            eixos=[
                {"azimute_graus": 0, "largura_faixa_m": 3.5},
                {"azimute_graus": 90, "largura_faixa_m": 3.5},
            ],
            velocidade_diretriz_kmh=60
        )
        avisos = T.validar_intersecao_basica(inter)
        # Ângulo 90° é ideal, não deve avisar
        assert len([a for a in avisos if "Ângulo" in a]) == 0
    
    def test_validar_intersecao_angulo_obliquo_avisa(self):
        """Ângulo muito obliquo deve avisar."""
        inter = T.IntersecaoGeometrica(
            tipo="cruzamento",
            eixos=[
                {"azimute_graus": 0, "largura_faixa_m": 3.5},
                {"azimute_graus": 40, "largura_faixa_m": 3.5},  # 40° = muito agudo
            ],
            velocidade_diretriz_kmh=60
        )
        avisos = T.validar_intersecao_basica(inter)
        assert any("Ângulo" in a and "75°-105°" in a for a in avisos)
    
    def test_validar_intersecao_faixa_estreita_avisa(self):
        """Faixa < 3,0m deve avisar."""
        inter = T.IntersecaoGeometrica(
            tipo="cruzamento",
            eixos=[
                {"azimute_graus": 0, "largura_faixa_m": 2.8},
            ],
            velocidade_diretriz_kmh=60
        )
        avisos = T.validar_intersecao_basica(inter)
        assert any("largura de faixa" in a and "3,0m" in a for a in avisos)


class TestCadenciaMBST:
    """Testes das funções de cadência do MBST Vol. IV."""
    
    def test_faixa_velocidade_cortes(self):
        assert T.faixa_velocidade(50) == 0
        assert T.faixa_velocidade(60) == 1
        assert T.faixa_velocidade(70) == 1
        assert T.faixa_velocidade(80) == 1
        assert T.faixa_velocidade(81) == 2
        assert T.faixa_velocidade(100) == 2
    
    def test_cadencia_padrao_acordada(self):
        # Acordado: 2/4, 3/9, 3/9
        assert T.cadencia_padrao_velocidade(50) == (2.0, 4.0)
        assert T.cadencia_padrao_velocidade(70) == (3.0, 9.0)
        assert T.cadencia_padrao_velocidade(90) == (3.0, 9.0)
    
    def test_cadencias_validas_lista_correta(self):
        validas_50 = T.cadencias_validas(50)
        assert (2.0, 4.0) in validas_50
        assert (1.0, 2.0) in validas_50
        assert (2.0, 6.0) in validas_50
        
        validas_70 = T.cadencias_validas(70)
        assert (3.0, 9.0) in validas_70
        assert (4.0, 8.0) in validas_70


class TestRastreabilidade:
    """Testes de serialização e rastreabilidade."""
    
    def test_resultado_para_dict_serializa_dataclass(self):
        """Deve serializar dataclass para dict."""
        res = T.ResultadoLOS(
            los=T.NivelServico.C,
            indicador_principal="densidade",
            valor_indicador=25.0,
            v_c_ratio=0.75
        )
        d = T.resultado_para_dict(res)
        assert d["_tipo"] == "ResultadoLOS"
        assert d["los"]["_enum"] == "NivelServico"
        assert d["los"]["value"] == "C"
    
    def test_gerar_relatorio_rastreabilidade_json_valido(self):
        """Deve gerar JSON válido com metadados normativos."""
        res = T.ResultadoLOS(
            los=T.NivelServico.C,
            indicador_principal="densidade",
            valor_indicador=25.0
        )
        json_str = T.gerar_relatorio_rastreabilidade([res])
        import json
        data = json.loads(json_str)
        assert data["titulo"] == "Relatório de Tráfego - VitaCAD"
        assert "normas_referencia" in data
        assert len(data["resultados"]) == 1
        assert data["resultados"][0]["_tipo"] == "ResultadoLOS"


class TestConvexHull:
    """Testes do algoritmo de convex hull para envelope."""
    
    def test_convex_hull_quadrado(self):
        pts = [(0, 0), (10, 0), (10, 10), (0, 10), (5, 5)]
        hull = T._convex_hull(pts)
        # Deve retornar os 4 cantos
        assert len(hull) == 4
        assert set(hull) == {(0, 0), (10, 0), (10, 10), (0, 10)}
    
    def test_convex_hull_pontos_colineares(self):
        pts = [(0, 0), (5, 0), (10, 0)]
        hull = T._convex_hull(pts)
        assert len(hull) == 2
        assert set(hull) == {(0, 0), (10, 0)}


if __name__ == "__main__":
    pytest.main([__file__, "-v"])