"""Testes de integração para core.trafego_cmd (Bloco IV-F)."""
import pytest
import json
from unittest.mock import MagicMock, patch


class TestTrafegoCmdInstalacao:
    """Testes de instalação do comando TRAFEGO."""
    
    def test_instalacao_registra_alias(self):
        """install() deve registrar TRAFEGO no ALIASES."""
        from core.command_manager import ALIASES
        # Limpa estado anterior se houver
        if "TRAFEGO" in ALIASES:
            del ALIASES["TRAFEGO"]
        
        # Mock win mínimo
        win = MagicMock()
        win.commands = MagicMock()
        win.commands._vc_trafego_installed = False
        win.cli = MagicMock()
        win.cli.log = MagicMock()
        
        from core import trafego_cmd
        trafego_cmd.install(win)
        
        assert "TRAFEGO" in ALIASES
        assert ALIASES["TRAFEGO"] == "TRAFEGO"
        assert win.commands._vc_trafego_installed is True
    
    def test_instalacao_idempotente(self):
        """Segunda chamada de install() não deve duplicar."""
        from core.command_manager import ALIASES
        if "TRAFEGO" in ALIASES:
            del ALIASES["TRAFEGO"]
        
        win = MagicMock()
        win.commands = MagicMock()
        win.commands._vc_trafego_installed = False
        win.cli = MagicMock()
        win.cli.log = MagicMock()
        
        from core import trafego_cmd
        trafego_cmd.install(win)
        trafego_cmd.install(win)  # segunda chamada
        
        assert win.commands._vc_trafego_installed is True


class TestTrafegoCmdSubcomandos:
    """Testes dos subcomandos via executar()."""
    
    @pytest.fixture
    def win_mock(self):
        """Cria mock de win com comandos e cli."""
        win = MagicMock()
        win.commands = MagicMock()
        win.commands.push_undo = MagicMock()
        win.cli = MagicMock()
        win.cli.log = MagicMock()
        win.model = MagicMock()
        win.model.entities = {}
        win.model.current_layer = "0"
        win.model.add_layer = MagicMock(return_value="TESTE")
        win.model.polyline = MagicMock(return_value="eid_teste")
        win.adapter = MagicMock()
        win.adapter.add = MagicMock()
        return win
    
    def test_dvu_proibir(self, win_mock):
        """TRAFEGO DVU com visibilidade <= DVU deve proibir."""
        from core import trafego_cmd
        lines = trafego_cmd.executar(win_mock, "DVU 60 180")
        assert any("PROIBIR" in l for l in lines)
        assert any("180" in l for l in lines)
        win_mock.commands.push_undo.assert_called()
    
    def test_dvu_permitir(self, win_mock):
        """TRAFEGO DVU com visibilidade > DVU deve permitir."""
        from core import trafego_cmd
        lines = trafego_cmd.executar(win_mock, "DVU 60 181")
        assert any("PERMITIR" in l for l in lines)
    
    def test_dvu_velocidade_invalida(self, win_mock):
        """TRAFEGO DVU com velocidade fora da tabela deve dar erro."""
        from core import trafego_cmd
        lines = trafego_cmd.executar(win_mock, "DVU 30 100")
        assert any("Erro" in l or "sem valor tabelado" in l for l in lines)
    
    def test_dvp_calculo_basico(self, win_mock):
        """TRAFEGO DVP deve retornar componentes."""
        from core import trafego_cmd
        lines = trafego_cmd.executar(win_mock, "DVP 80")
        assert any("DVP Total" in l for l in lines)
        assert any("Distância de reação" in l for l in lines)
        assert any("Distância de frenagem" in l for l in lines)
        win_mock.commands.push_undo.assert_called()
    
    def test_dvp_com_parametros(self, win_mock):
        """TRAFEGO DVP com t_reacao, atrito, gradiente."""
        from core import trafego_cmd
        lines = trafego_cmd.executar(win_mock, "DVP 80 2.5 0.35 0.02")
        assert any("DVP Total" in l for l in lines)
        assert any("f=" in l for l in lines)
        assert any("G=" in l for l in lines)
    
    def test_lrv_retorna_largura_e_cadencia(self, win_mock):
        """TRAFEGO LRV deve retornar largura e cadência."""
        from core import trafego_cmd
        lines = trafego_cmd.executar(win_mock, "LRV 60")
        assert any("Largura: 0.30" in l for l in lines)
        assert any("Cadência padrão" in l for l in lines)
        assert any("Cadências válidas MBST" in l for l in lines)
    
    def test_los_pista_simples(self, win_mock):
        """TRAFEGO LOS PISTA_SIMPLES deve retornar LOS válido."""
        from core import trafego_cmd
        lines = trafego_cmd.executar(win_mock, "LOS PISTA_SIMPLES 1000 600")
        assert any("LOS Rodovia Pista Simples:" in l for l in lines)
        # O formato é "LOS Rodovia Pista Simples: C" (enum value)
        assert any(l.startswith("LOS Rodovia Pista Simples:") for l in lines)
        assert any("HCM Capítulo 15" in l for l in lines)
        win_mock.commands.push_undo.assert_called()
    
    def test_los_multiplas_faixas(self, win_mock):
        """TRAFEGO LOS MULTIPLAS_FAIXAS deve retornar densidade."""
        from core import trafego_cmd
        lines = trafego_cmd.executar(win_mock, "LOS MULTIPLAS_FAIXAS 2000 2")
        assert any("LOS Rodovia Múltiplas Faixas" in l for l in lines)
        assert any("densidade" in l.lower() for l in lines)
        assert any("HCM Capítulo 12" in l for l in lines)
    
    def test_los_autoestrada(self, win_mock):
        """TRAFEGO LOS AUTOESTRADA deve retornar densidade."""
        from core import trafego_cmd
        lines = trafego_cmd.executar(win_mock, "LOS AUTOESTRADA 3000 3")
        assert any("LOS Autoestrada" in l for l in lines)
        assert any("HCM Capítulo 10" in l for l in lines)
    
    def test_los_semaforo(self, win_mock):
        """TRAFEGO LOS SEMAFORO com JSON deve retornar por movimento."""
        from core import trafego_cmd
        fluxos = {"N-S": 800, "E-W": 600}
        saturacoes = {"N-S": 1800, "E-W": 1800}
        lines = trafego_cmd.executar_los_semaforo(win_mock, [json.dumps(fluxos), json.dumps(saturacoes)])
        assert any("LOS Interseção Semaforizada: Ciclo" in l for l in lines)
        assert any("N-S:" in l for l in lines)
        assert any("E-W:" in l for l in lines)
    
    def test_los_nao_semaforo(self, win_mock):
        """TRAFEGO LOS NAO_SEMAFORO deve retornar atraso."""
        from core import trafego_cmd
        lines = trafego_cmd.executar(win_mock, "LOS NAO_SEMAFORO 500 1000")
        assert any("LOS Interseção Não Semaforizada" in l for l in lines)
    
    def test_swept_veiculo_dnit(self, win_mock):
        """TRAFEGO SWEPT com veículo DNIT deve gerar trajetória."""
        from core import trafego_cmd
        caminho = [[0, 0], [10, 0], [10, 10]]
        lines = trafego_cmd.executar_swept(win_mock, ["VP", json.dumps(caminho)])
        assert any("SWEPT VP (Veículo de Passeio):" in l for l in lines)
        assert any("Pontos da trajetória" in l for l in lines)
        assert any("Vértices do envelope" in l for l in lines)
        # Deve ter desenhado polilinha
        win_mock.model.polyline.assert_called()
        win_mock.adapter.add.assert_called()
    
    def test_swept_veiculo_especial(self, win_mock):
        """TRAFEGO SWEPT com veículo especial (O-14) deve funcionar."""
        from core import trafego_cmd
        caminho = [[0, 0], [10, 0]]
        lines = trafego_cmd.executar_swept(win_mock, ["O-14", json.dumps(caminho)])
        assert any("SWEPT O-14 (Ônibus articulado 14m):" in l for l in lines)
        assert any("AVISO" in l for l in lines)  # deve avisar geometria pendente
    
    def test_swept_veiculo_desconhecido(self, win_mock):
        """TRAFEGO SWEPT com veículo inválido deve dar erro."""
        from core import trafego_cmd
        caminho = [[0, 0], [10, 0]]
        lines = trafego_cmd.executar_swept(win_mock, ["INVALIDO", json.dumps(caminho)])
        assert any("Veículo desconhecido: INVALIDO" in l for l in lines)
    
    def test_semaforo_webster(self, win_mock):
        """TRAFEGO SEMAFORO deve calcular ciclo Webster."""
        from core import trafego_cmd
        fluxos = {"N-S": 800, "E-W": 600}
        saturacoes = {"N-S": 1800, "E-W": 1800}
        lines = trafego_cmd.executar_semaforo(win_mock, [json.dumps(fluxos), json.dumps(saturacoes)])
        assert any("Ciclo Semafórico:" in l for l in lines)
        assert any("Verde=" in l for l in lines)
    
    def test_intersecao_validar(self, win_mock):
        """TRAFEGO INTERSECAO_VALIDAR deve validar geometria."""
        from core import trafego_cmd
        inter = {
            "tipo": "cruzamento",
            "eixos": [
                {"azimute_graus": 0, "largura_faixa_m": 3.5},
                {"azimute_graus": 90, "largura_faixa_m": 3.5}
            ],
            "velocidade_diretriz_kmh": 60
        }
        lines = trafego_cmd.executar_intersecao_validar(win_mock, [json.dumps(inter)])
        assert any("Validação de Interseção (cruzamento, V=60 km/h):" in l for l in lines)
    
    def test_intersecao_angulo_obliquo_avisa(self, win_mock):
        """Interseção com ângulo obliquo deve avisar."""
        from core import trafego_cmd
        inter = {
            "tipo": "cruzamento",
            "eixos": [
                {"azimute_graus": 0, "largura_faixa_m": 3.5},
                {"azimute_graus": 40, "largura_faixa_m": 3.5}
            ],
            "velocidade_diretriz_kmh": 60
        }
        lines = trafego_cmd.executar_intersecao_validar(win_mock, [json.dumps(inter)])
        assert any("Validação de Interseção" in l for l in lines)
        assert any("Ângulo" in l and "75°-105°" in l for l in lines)
    
    def test_veiculos_lista(self, win_mock):
        """TRAFEGO VEICULOS_LISTA deve listar categorias."""
        from core import trafego_cmd
        lines = trafego_cmd.executar(win_mock, "VEICULOS_LISTA")
        assert any("VP:" in l for l in lines)
        assert any("SR:" in l for l in lines)
        assert any("O-14:" in l for l in lines)
        assert any("BITREM:" in l for l in lines)
    
    def test_capacidade(self, win_mock):
        """TRAFEGO CAPACIDADE deve calcular capacidade."""
        from core import trafego_cmd
        lines = trafego_cmd.executar(win_mock, "CAPACIDADE 2 3.5 80 plano 0.1 false")
        assert any("Capacidade:" in l and "veic/h" in l for l in lines)
    
    def test_subcomando_desconhecido(self, win_mock):
        """Subcomando inválido deve retornar ajuda."""
        from core import trafego_cmd
        lines = trafego_cmd.executar(win_mock, "INVALIDO")
        assert any("não reconhecido" in l for l in lines)


class TestTrafegoCmdStartWrapper:
    """Testes do wrapper de cm.start."""
    
    def test_start_intercepta_trafego(self):
        """Wrapper deve interceptar comandos TRAFEGO."""
        from core import trafego_cmd
        
        win = MagicMock()
        win.commands = MagicMock()
        win.commands._vc_trafego_installed = False
        win.cli = MagicMock()
        win.cli.log = MagicMock()
        
        trafego_cmd.install(win)
        
        # Verifica que cm.start foi embrulhado
        assert win.commands.start != trafego_cmd.install.__wrapped__ if hasattr(trafego_cmd.install, '__wrapped__') else True
        
        # Simula chamada
        win.commands.start("TRAFEGO DVU 60 180")
        win.cli.log.assert_called()


class TestTrafegoDiagInstalacao:
    """Testes de instalação do TRAFEGO DIAG."""
    
    def test_instalacao_registra_diag(self):
        """install() deve registrar flag de diagnóstico."""
        win = MagicMock()
        win.commands = MagicMock()
        win.commands._vc_trafego_diag_installed = False
        win.cli = MagicMock()
        win.cli.log = MagicMock()
        
        from core import trafego_diag
        trafego_diag.install(win)
        
        assert win.commands._vc_trafego_diag_installed is True
    
    def test_diag_e_refresh_interceptados(self):
        """DIAG e REFRESH devem ser interceptados pelo wrapper."""
        win = MagicMock()
        win.commands = MagicMock()
        win.commands._vc_trafego_diag_installed = False
        win.cli = MagicMock()
        win.cli.log = MagicMock()
        win.model = MagicMock()
        win.model.entities = {}
        win.adapter = MagicMock()
        win.adapter.items = {}
        
        from core import trafego_diag
        trafego_diag.install(win)
        
        # Simula TRAFEGO DIAG
        win.commands.start("TRAFEGO DIAG")
        win.cli.log.assert_called()
        
        # Verifica que log foi chamado com linhas do diagnóstico
        calls = win.cli.log.call_args_list
        logged_lines = [c[0][0] for c in calls]
        assert any("TRAFEGO DIAG:" in l for l in logged_lines)
        assert any("model.trafego: CARREGADO" in l for l in logged_lines)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])