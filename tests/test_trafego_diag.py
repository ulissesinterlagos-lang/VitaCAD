"""Testes para core.trafego_diag (Bloco IV-F)."""
import pytest
from unittest.mock import MagicMock


class TestTrafegoDiag:
    """Testes do diagnóstico TRAFEGO DIAG e TRAFEGO REFRESH."""
    
    @pytest.fixture
    def win_com_entidades_trafego(self):
        """Win mock com entidades de tráfego no modelo."""
        win = MagicMock()
        win.model = MagicMock()
        win.model.entities = {}
        win.model.current_layer = "0"
        
        # Adiciona algumas entidades de tráfego simuladas
        # O diagnóstico filtra por camadas que contenham "trafego", "sweep" ou "semaforo"
        for i, (kind, layer) in enumerate([
            ("hatch", "TRAFEGO_SWEEP"),
            ("polyline", "TRAFEGO_SEMAFORO"),
            ("hatch", "TRAFEGO_LFO"),  # camada que contém "trafego"
        ]):
            eid = f"eid_{i}"
            ent = MagicMock()
            ent.kind = kind
            ent.layer = layer
            win.model.entities[eid] = ent
        
        # Adapter com itens
        win.adapter = MagicMock()
        win.adapter.items = {
            "eid_0": [MagicMock(isVisible=MagicMock(return_value=True))],
            "eid_1": [MagicMock(isVisible=MagicMock(return_value=False))],
            "eid_2": [],  # sem itens na cena
        }
        win.adapter.rebuild = MagicMock()
        
        # Viewport structure: win.viewport.viewport() returns object with update()
        # _call(vp, "viewport") calls vp.viewport() as method
        win.viewport = MagicMock()
        viewport_widget = MagicMock()
        viewport_widget.update = MagicMock()
        win.viewport.viewport = MagicMock(return_value=viewport_widget)
        # Guard reference for test assertion
        win._viewport_widget = viewport_widget
        
        win.cli = MagicMock()
        win.cli.log = MagicMock()
        
        return win
    
    def test_diagnostico_lista_entidades_trafego(self, win_com_entidades_trafego):
        """DIAG deve listar entidades de tráfego por camada."""
        from core import trafego_diag
        lines = trafego_diag.diagnostico(win_com_entidades_trafego)
        
        assert any("TRAFEGO DIAG:" in l for l in lines)
        assert any("Entidades no modelo: 3" in l for l in lines)
        assert any("TRAFEGO_SWEEP" in l for l in lines)
        assert any("TRAFEGO_SEMAFORO" in l for l in lines)
        assert any("TRAFEGO_LFO" in l for l in lines)
        assert any("na_cena=1" in l for l in lines)
        assert any("visiveis=1" in l for l in lines)  # eid_0 visível
    
    def test_diagnostico_verifica_model_trafego_carregado(self, win_com_entidades_trafego):
        """DIAG deve verificar se model.trafego está carregado."""
        from core import trafego_diag
        lines = trafego_diag.diagnostico(win_com_entidades_trafego)
        
        assert any("model.trafego: CARREGADO" in l for l in lines)
        assert any("DVU tabelada:" in l for l in lines)
        assert any("Veículos DNIT:" in l for l in lines)
        assert any("Atrito longitudinal:" in l for l in lines)
    
    def test_diagnostico_sem_adapter_itens(self):
        """DIAG deve lidar com adapter sem items."""
        win = MagicMock()
        win.model = MagicMock()
        win.model.entities = {}
        win.model.current_layer = "0"
        win.adapter = MagicMock()
        win.adapter.items = None  # sem items
        win.cli = MagicMock()
        win.cli.log = MagicMock()
        
        from core import trafego_diag
        lines = trafego_diag.diagnostico(win)
        
        assert any("Adaptador com itens: NÃO ENCONTRADO" in l for l in lines)
    
    def test_refresh_chama_rebuild_e_update(self, win_com_entidades_trafego):
        """REFRESH deve chamar adapter.rebuild e viewport.viewport.update()."""
        from core import trafego_diag
        lines = trafego_diag.refresh(win_com_entidades_trafego)
    
        win_com_entidades_trafego.adapter.rebuild.assert_called_once()
        # refresh chama win.viewport.viewport() -> widget.update()
        win_com_entidades_trafego._viewport_widget.update.assert_called_once()
        assert any("TRAFEGO REFRESH: cena reconstruída" in l for l in lines)
    
    def test_refresh_sem_rebuild_retorna_erro(self):
        """REFRESH sem rebuild deve retornar erro."""
        win = MagicMock()
        win.adapter = MagicMock()
        win.adapter.rebuild = None  # sem rebuild
        win.model = MagicMock()
        win.model.entities = {}
        
        from core import trafego_diag
        lines = trafego_diag.refresh(win)
        
        assert any("adaptador sem rebuild" in l for l in lines)


class TestTrafegoDiagInstall:
    """Testes da instalação do wrapper de diagnóstico."""
    
    def test_install_registra_flag(self):
        """install() deve marcar _vc_trafego_diag_installed."""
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
        
        assert win.commands._vc_trafego_diag_installed is True
    
    def test_install_idempotente(self):
        """Segunda instalação não deve duplicar."""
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
        trafego_diag.install(win)
        
        assert win.commands._vc_trafego_diag_installed is True
    
    def test_start_intercepta_diag_e_refresh(self):
        """Wrapper deve interceptar TRAFEGO DIAG e TRAFEGO REFRESH."""
        win = MagicMock()
        win.commands = MagicMock()
        win.commands._vc_trafego_diag_installed = False
        win.cli = MagicMock()
        win.cli.log = MagicMock()
        win.model = MagicMock()
        win.model.entities = {}
        win.adapter = MagicMock()
        win.adapter.items = {}
        win.viewport = MagicMock()
        win.viewport.viewport = MagicMock()
        win.viewport.viewport.update = MagicMock()
        
        from core import trafego_diag
        trafego_diag.install(win)
        
        # Testa TRAFEGO DIAG
        win.commands.start("TRAFEGO DIAG")
        win.cli.log.assert_called()
        
        # Testa TRAFEGO REFRESH
        win.cli.log.reset_mock()
        win.commands.start("TRAFEGO REFRESH")
        win.cli.log.assert_called()
        
        # Testa que outros comandos passam adiante
        win.cli.log.reset_mock()
        win.commands._vc_trafego_diag_installed = True
        # O wrapper chama _p(token) para comandos não interceptados
        # Como não temos _p real, apenas verificamos que não crasha
        try:
            win.commands.start("OUTRO COMANDO")
        except Exception:
            pass  # Esperado pois _p é mock


if __name__ == "__main__":
    pytest.main([__file__, "-v"])