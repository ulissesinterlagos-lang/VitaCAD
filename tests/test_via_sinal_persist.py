"""Testes para core.via_sinal_persist (Bloco IV-G)."""
import pytest
from unittest.mock import MagicMock, patch

from core import via_sinal_persist as VSP


class TestViaSinalPersistHook:
    """Testes do hook after_import para reaplicação de VIA SINAL."""
    
    @pytest.fixture
    def win_com_vias(self):
        """Win mock com vias que têm sinalização."""
        win = MagicMock()
        win.model = MagicMock()
        win.model.vias = {
            "AV1": {
                "secao": "LOCAL2F",
                "eixo": [(0, 0), (100, 0)],
                "raio": 0, "passo": 10, "lbo": 0.15,
                "hatch": True, "alcas": True,
                "tipo": "urbana", "placa_larg": 0.50,
                "sinal": {"eixo": "LFO-1", "lms": "LMS-2", "lbo": True},
            },
            "AV2": {
                "secao": "LOCAL2F",
                "eixo": [(0, 0), (0, 100)],
                "raio": 0, "passo": 10, "lbo": 0.15,
                "hatch": False, "alcas": True,
                "tipo": "urbana", "placa_larg": 0.50,
                "sinal": {"eixo": "LFO-2", "lms": "LMS-1", "lbo": True},
            },
        }
        win.model.vias_secoes = {
            "LOCAL2F": {"nome": "LOCAL2F", "velocidade": 60}
        }
        win.model.entities = {}
        win.model.via_sinal_ids = {}
        win.model.push_undo = MagicMock()
        win.model.current_layer = "0"
        win.model.add_layer = MagicMock(return_value="TESTE")
        win.model.hatch = MagicMock(return_value="hatch_eid")
        win.model.erase = MagicMock()
        
        win.adapter = MagicMock()
        win.adapter.add = MagicMock()
        
        win.cli = MagicMock()
        win.cli.log = MagicMock()
        
        win.viewport = MagicMock()
        win.viewport.viewport = MagicMock()
        win.viewport.viewport.update = MagicMock()
        
        return win
    
    def test_hook_instala_em_win_hooks(self):
        """install_hooks registra o callback em win._hooks['after_import']."""
        win = MagicMock()
        win._hooks = {}
        win.cli = MagicMock()
        win.cli.log = MagicMock()
        
        VSP.install_hooks(win)
        
        assert "after_import" in win._hooks
        assert VSP._hook_reaplicar_sinal in win._hooks["after_import"]
        win.cli.log.assert_called_with("VIA SINAL: hook after_import instalado (reaplicação automática).")
    
    def test_hook_nao_duplica(self):
        """Segunda instalação não duplica o hook."""
        win = MagicMock()
        win._hooks = {"after_import": [VSP._hook_reaplicar_sinal]}
        win.cli = MagicMock()
        win.cli.log = MagicMock()
        
        VSP.install_hooks(win)
        
        assert win._hooks["after_import"].count(VSP._hook_reaplicar_sinal) == 1
    
    def test_hook_reaplica_sinalizacao(self, win_com_vias):
        """Hook reaplica VIA SINAL para vias com config 'sinal'."""
        VSP._hook_reaplicar_sinal(win_com_vias, "test.dxf", kind="open")
        
        # Verifica que push_undo foi chamado
        win_com_vias.model.push_undo.assert_called()
        
        # Verifica que hatch foi chamado para desenhar marcas
        assert win_com_vias.model.hatch.call_count > 0
        
        # Verifica que adapter.add foi chamado
        assert win_com_vias.adapter.add.call_count > 0
        
        # Verifica que via_sinal_ids foi populado
        assert "AV1" in win_com_vias.model.via_sinal_ids
        assert "AV2" in win_com_vias.model.via_sinal_ids
        
        # Verifica logs
        win_com_vias.cli.log.assert_called()
        logs = [c[0][0] for c in win_com_vias.cli.log.call_args_list]
        assert any("VIA SINAL AV1:" in l and "reaplicadas automaticamente" in l for l in logs)
        assert any("VIA SINAL AV2:" in l and "reaplicadas automaticamente" in l for l in logs)
        assert any("VIA SINAL: 2 via(s) com sinalização reaplicada(s)" in l for l in logs)
    
    def test_hook_nao_duplica_se_ja_existem_marcas(self, win_com_vias):
        """Se já existem marcas desenhadas, não reaplica."""
        # Simula marcas já existentes
        win_com_vias.model.via_sinal_ids = {"AV1": ["eid_existente"], "AV2": ["eid_existente"]}
        win_com_vias.model.entities = {"eid_existente": MagicMock()}
        
        VSP._hook_reaplicar_sinal(win_com_vias, "test.dxf", kind="open")
        
        # Não deve chamar push_undo nem hatch
        win_com_vias.model.push_undo.assert_not_called()
        win_com_vias.model.hatch.assert_not_called()
    
    def test_hook_sem_vias_com_sinal(self):
        """Hook não faz nada se não há vias com sinalização."""
        win = MagicMock()
        win.model = MagicMock()
        win.model.vias = {
            "AV1": {"secao": "LOCAL2F", "eixo": [(0, 0), (100, 0)]},  # sem 'sinal'
        }
        win.model.vias_secoes = {"LOCAL2F": {}}
        win.model.entities = {}
        win.model.via_sinal_ids = {}
        win.cli = MagicMock()
        win.cli.log = MagicMock()
        
        VSP._hook_reaplicar_sinal(win, "test.dxf", kind="open")
        
        win.cli.log.assert_not_called()
    
    def test_hook_sem_model_vias(self):
        """Hook não falha se model não tem atributo vias."""
        win = MagicMock()
        win.model = MagicMock()
        del win.model.vias
        win.cli = MagicMock()
        
        VSP._hook_reaplicar_sinal(win, "test.dxf", kind="open")
        
        win.cli.log.assert_not_called()
    
    def test_hook_erro_nao_propaga(self, win_com_vias):
        """Erro no hook é capturado e logado, não propaga."""
        # Faz hatch falhar
        win_com_vias.model.hatch.side_effect = Exception("Erro no hatch")
        
        VSP._hook_reaplicar_sinal(win_com_vias, "test.dxf", kind="open")
        
        # Erro deve ir para stderr e log
        win_com_vias.cli.log.assert_called()
        logs = [c[0][0] for c in win_com_vias.cli.log.call_args_list]
        assert any("ERRO no hook VIA SINAL reaplicar" in l for l in logs)


class TestInstall:
    """Teste da função install padrão."""
    
    def test_install_chama_install_hooks(self):
        """install(win) chama install_hooks(win)."""
        win = MagicMock()
        win._hooks = {}
        win.cli = MagicMock()
        win.cli.log = MagicMock()
        
        VSP.install(win)
        
        assert "after_import" in win._hooks
        assert VSP._hook_reaplicar_sinal in win._hooks["after_import"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])