"""Testes de integração da suíte assistente_cad_suite (Bloco V)."""
import pytest
import json
import os
import sys
from unittest.mock import MagicMock

# Adiciona o caminho da suíte
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "assistente", "cad_suite"))


class TestAssistenteSuiteCarregamento:
    """Testa se a suíte carrega corretamente."""
    
    def test_modulos_importam(self):
        """Todos os módulos devem importar sem erro."""
        from assistente.cad_suite.modules import (
            modelos, fatico, inferencia, auditoria, viabilidade,
            regras, correcao_assistida, orcamento, decision_log
        )
        assert modelos is not None
        assert fatico is not None
        assert inferencia is not None
        assert auditoria is not None
        assert viabilidade is not None
        assert regras is not None
        assert correcao_assistida is not None
        assert orcamento is not None
        assert decision_log is not None
    
    def test_config_carrega(self):
        """Arquivos de configuração carregam."""
        import json
        config_dir = os.path.join(os.path.dirname(__file__), "..", "assistente", "cad_suite", "config")
        
        with open(os.path.join(config_dir, "regras.json"), encoding="utf-8") as f:
            regras = json.load(f)
        assert "regras" in regras or isinstance(regras, list)
        
        with open(os.path.join(config_dir, "biblioteca_blocos.json"), encoding="utf-8") as f:
            blocos = json.load(f)
        assert "blocos" in blocos
        assert len(blocos["blocos"]) == 28
    
    def test_dsl_carrega(self):
        """DSL UC-001 carrega."""
        import json
        dsl_path = os.path.join(os.path.dirname(__file__), "..", "assistente", "cad_suite", "dsl", "uc001_planta.json")
        with open(dsl_path, encoding="utf-8") as f:
            dsl = json.load(f)
        assert "elementos" in dsl
        assert "layers" in dsl
        assert len(dsl["elementos"]) > 0


class TestFatico:
    """Testes da camada fática."""
    
    def test_saudacao(self):
        from assistente.cad_suite.modules import fatico as F
        msg = F.saudacao()
        assert "Perfeito" in msg or "recebi" in msg
    
    def test_parafrese(self):
        from assistente.cad_suite.modules import fatico as F
        msg = F.parafrese("quero uma casa")
        assert "Entendi" in msg
        assert "casa" in msg
    
    def test_entrega_com_rodape(self):
        from assistente.cad_suite.modules import fatico as F
        msg = F.entrega("Desenho gerado", 0)
        assert "Pronto" in msg
        assert "CREA/CAU" in msg
    
    def test_termo_dispensa(self):
        from assistente.cad_suite.modules import fatico as F
        msg = F.termo_dispensa("2026-12-09 20:00:00")
        assert "TERMO DE DISPENSA" in msg
        assert "RESPONSABILIDADE" in msg or "Responsabilidade" in msg
        assert "❌/⚠️ mantidos" in msg


class TestInferencia:
    """Testes do pipeline de inferência (7 passos)."""
    
    def test_pipeline_sem_lacunas(self):
        from assistente.cad_suite.modules import inferencia as INF, fatico as F
        from assistente.cad_suite.modules import modelos as M
        
        def detectar_lacunas(txt):
            return []
        
        def adotar_premissas(lacunas):
            return []
        
        def verificar_viabilidade(premissas):
            return True
        
        def dimensionar(premissas):
            pass
        
        def auditar(premissas):
            return M.FichaAuditoria()
        
        res = INF.pipeline(
            "casa 100m2",
            detectar_lacunas, adotar_premissas,
            verificar_viabilidade, dimensionar, auditar
        )
        
        assert res.parafrese == "Entendi: casa 100m2. Está correto?"
        assert res.viavel is True
        assert len(res.mensagens) >= 2  # saudacao + parafrese + entrega
    
    def test_pipeline_com_lacunas(self):
        from assistente.cad_suite.modules import inferencia as INF, fatico as F
        from assistente.cad_suite.modules import modelos as M
        
        def detectar_lacunas(txt):
            return [M.Lacuna("recuos", "Quais os recuos?")]
        
        def adotar_premissas(lacunas):
            return [M.Premissa("recuos", "5/1.5/1.5", "padrão municipal", "alta")]
        
        def verificar_viabilidade(premissas):
            return True
        
        def dimensionar(premissas):
            pass
        
        def auditar(premissas):
            return M.FichaAuditoria()
        
        res = INF.pipeline(
            "casa",
            detectar_lacunas, adotar_premissas,
            verificar_viabilidade, dimensionar, auditar
        )
        
        assert len(res.lacunas) == 1
        assert len(res.premissas) == 1
        assert any("lacuna" in m.lower() for m in res.mensagens)


class TestViabilidade:
    """Testes de viabilidade geométrica."""
    
    def test_programa_cabe_no_lote(self):
        from assistente.cad_suite.modules import viabilidade as VIAB
        # Lote 10x20 com recuos 5/1.5/1.5 -> area edificavel = 7 * 13.5 = 94.5
        # Programa 80m² + 15% = 92m² <= 94.5 -> viável
        prog = VIAB.Programa(area_util_total=80.0)
        lote = (10.0, 20.0)
        recuos = {"frente": 5.0, "laterais": 1.5, "fundos": 1.5}
        res = VIAB.verificar_programa(prog, lote, recuos)
        assert res["viavel"] is True
        assert res["footprint_max"] == 94.5
    
    def test_programa_nao_cabe(self):
        from assistente.cad_suite.modules import viabilidade as VIAB
        prog = VIAB.Programa(area_util_total=500.0)
        lote = (10.0, 20.0)
        recuos = {"frente": 5.0, "laterais": 1.5, "fundos": 1.5}
        res = VIAB.verificar_programa(prog, lote, recuos)
        assert res["viavel"] is False


class TestAuditoria:
    """Testes do motor de auditoria."""
    
    def test_auditar_banheiro(self):
        from assistente.cad_suite.modules import auditoria as AUD
        amb = {"tipo": "banheiro", "area": 3.0, "area_janela": 0.36, "exaustao_mecanica": False}
        ficha = AUD.auditar_ambiente(amb)
        resumo = ficha.resumo()
        assert "aprovado" in resumo or "reprovado" in resumo
    
    def test_auditar_dormitorio(self):
        from assistente.cad_suite.modules import auditoria as AUD
        amb = {"tipo": "dormitorio", "area": 13.5, "menor_dim": 2.5, "area_janela": 2.4}
        ficha = AUD.auditar_ambiente(amb)
        assert isinstance(ficha, AUD.FichaAuditoria) or hasattr(ficha, "resumo")
    
    def test_auditar_caso_uc001(self):
        from assistente.cad_suite.modules import auditoria as AUD
        ficha = AUD.auditar_uc001()
        resumo = ficha.resumo()
        assert resumo["aprovado"] >= 0
        assert "pendente" in resumo


class TestCorrecaoAssistida:
    """Testes do módulo de correção assistida (UC-010)."""
    
    def test_gerar_propostas(self):
        from assistente.cad_suite.modules import correcao_assistida as CORR
        apontamentos = [
            {"regra": "R-003", "impacto": ["área do quarto"], "risco": "medio"},
            {"regra": "R-001", "impacto": ["janela da sala"], "risco": "baixo"},
        ]
        propostas = CORR.gerar_propostas(apontamentos)
        assert len(propostas) == 2
        assert propostas[0].correcao_id == "CORR-001"
        assert propostas[0].regra_origem == "R-003"
        assert "ampliar quarto" in propostas[0].descricao
    
    def test_aplicar_sem_aceite_nao_muda(self):
        from assistente.cad_suite.modules import correcao_assistida as CORR
        propostas = CORR.gerar_propostas([{"regra": "R-003"}])
        prop = propostas[0]
        prop.aceita = False
        snapshot = {"estado": "original"}
        
        def aplicar_fn(snap, p):
            snap["estado"] = "modificado"
            return snap
        
        resultado = CORR.aplicar(prop, snapshot.copy(), aplicar_fn)
        assert resultado["estado"] == "original"  # snapshot intacto
    
    def test_aplicar_com_aceite_muda(self):
        from assistente.cad_suite.modules import correcao_assistida as CORR
        propostas = CORR.gerar_propostas([{"regra": "R-003"}])
        prop = propostas[0]
        prop.aceita = True
        snapshot = {"estado": "original"}
        
        def aplicar_fn(snap, p):
            snap["estado"] = "modificado"
            return snap
        
        resultado = CORR.aplicar(prop, snapshot.copy(), aplicar_fn)
        assert resultado["estado"] == "modificado"


class TestOrcamento:
    """Testes do orçamento (UC-011)."""
    
    def test_extrair_quantidades(self):
        from assistente.cad_suite.modules import orcamento as ORC
        dsl = {
            "elementos": [
                {"grupo": "ENVOLTORIA", "vertices": [[0,0], [10,0], [10,20], [0,20]]},
                {"grupo": "PORTAS", "tipo": "bloco", "bloco_base": "PORTA_80x210",
                 "itens": [{"id": "P1"}] * 7},
                {"grupo": "JANELAS", "tipo": "bloco", "bloco_base": "JANELA_200x120",
                 "itens": [{"id": "J1"}] * 6},
            ]
        }
        qt = ORC.extrair_quantidades(dsl)
        assert qt["portas"] == 7
        assert qt["janelas"] == 6
        assert qt["piso_m2"] > 0
        assert qt["alvenaria_m2"] > 0
    
    def test_orcamento_calcula(self):
        from assistente.cad_suite.modules import orcamento as ORC
        qt = {"portas": 7, "janelas": 6, "alvenaria_m2": 100.0, "piso_m2": 150.0}
        res = ORC.orcamento(qt, bdi_pct=25.0)
        assert "custo_direto" in res
        assert "bdi" in res
        assert "total" in res
        assert "aviso" in res
        assert res["total"] == res["custo_direto"] + res["bdi"]


class TestDecisionLog:
    """Testes do DecisionLog."""
    
    def test_registrar_e_listar(self):
        from assistente.cad_suite.modules import decision_log as DL
        log = DL.DecisionLog("teste")
        log.registrar("correcao", "R-003", "aumentar quarto", "assistente sugere ampliar", "aceito ampliar", "aprovado", False)
        log.registrar("termo", "R-001", "ignorar iluminação", "assistente alerta", "usuário insiste", "reprovado", True)
        
        assert len(log.decisoes) == 2
        assert log.decisoes[0]["id"] == "D-001"
        assert log.decisoes[1]["termo_registrado"] is True
    
    def test_to_json(self):
        from assistente.cad_suite.modules import decision_log as DL
        log = DL.DecisionLog("teste")
        log.registrar("teste", "R-001", "pedido", "posicao", "decisao", "aprovado")
        json_str = log.to_json()
        data = json.loads(json_str)
        assert data["projeto"] == "teste"
        assert len(data["decisoes"]) == 1


class TestDecisionLogPersist:
    """Testes da persistência do DecisionLog."""
    
    def test_persistencia_arquivo(self, tmp_path):
        from assistente import decision_log_persist as DLP
        import uuid
        
        # Cria log em diretório temporário com nome único
        original_home = os.environ.get("HOME")
        os.environ["HOME"] = str(tmp_path)
        projeto_unico = f"projeto_teste_{uuid.uuid4().hex[:8]}"
        
        try:
            # Limpa logs ativos para evitar contaminação entre testes
            DLP.limpar_logs_ativos()
            
            log = DLP.DecisionLogPersist(projeto_unico)
            log.registrar("correcao", "R-003", "pedido", "posicao", "decisao", "aprovado")
            
            # Verifica arquivo criado
            assert log.caminho.exists()
            
            # Recarrega (nova instância com cache limpo)
            DLP.limpar_logs_ativos()
            log2 = DLP.DecisionLogPersist(projeto_unico)
            assert len(log2.log.decisoes) == 1
            assert log2.log.decisoes[0]["id"] == "D-001"
        finally:
            if original_home:
                os.environ["HOME"] = original_home
            DLP.limpar_logs_ativos()


class TestBlocosNativos:
    """Testes dos blocos nativos."""
    
    def test_biblioteca_carrega(self):
        from assistente import blocos_nativos as BN
        assert len(BN.BLOCOS_POR_NOME) == 28
    
    def test_categorias(self):
        from assistente import blocos_nativos as BN
        esquadrias = BN.buscar_blocos_por_categoria("esquadria")
        assert len(esquadrias) > 0
        assert all(b["categoria"] == "esquadria" for b in esquadrias)
    
    def test_regras_vinculadas(self):
        from assistente import blocos_nativos as BN
        blocos_r022 = BN.buscar_blocos_por_regra("R-022")
        assert len(blocos_r022) > 0
        assert all("R-022" in b["regras_vinculadas"] for b in blocos_r022)
    
    def test_geometria_porta(self):
        from assistente import blocos_nativos as BN
        geom = BN._geometria_bloco("PORTA_80x210")
        assert len(geom) > 0
        assert any(p["tipo"] == "linha" for p in geom)
        assert any(p["tipo"] == "arco" for p in geom)


class TestDSLRenderer:
    """Testes do renderizador DSL."""
    
    def test_carrega_dsl_uc001(self):
        from assistente import dsl_renderer as DR
        import os
        path = os.path.join(os.path.dirname(__file__), "..", "assistente", "cad_suite", "dsl", "uc001_planta.json")
        with open(path, encoding="utf-8") as f:
            dsl = json.load(f)
        # UC-001 tem 9 grupos de elementos e 9 layers
        assert len(dsl["elementos"]) == 9
        assert len(dsl["layers"]) == 9
    
    def test_renderers_existem(self):
        from assistente import dsl_renderer as DR
        assert "polilinha_fechada" in DR.RENDERERS
        assert "retangulo" in DR.RENDERERS
        assert "bloco" in DR.RENDERERS
        assert "cota" in DR.RENDERERS
        assert "texto" in DR.RENDERERS


class TestDecisionLogPersistIntegracao:
    """Testes de integração do DecisionLogPersist."""
    
    def test_hook_after_new(self):
        from assistente import decision_log_persist as DLP
        win = MagicMock()
        win._hooks = {}
        DLP.hook_after_new(win)
        # Não deve falhar
    
    def test_hook_before_import(self):
        from assistente import decision_log_persist as DLP
        win = MagicMock()
        win._hooks = {}
        DLP.hook_before_import(win, "/path/projeto.dxf", kind="open")
        assert hasattr(win, "_assistente_log")
    
    def test_hook_after_save(self):
        from assistente import decision_log_persist as DLP
        win = MagicMock()
        log = MagicMock()
        log._salvar = MagicMock()
        win._assistente_log = log
        DLP.hook_after_save(win, "/path/projeto.dxf")
        log._salvar.assert_called_once()


class TestIntegrationCommands:
    """Testes dos comandos de integração (mock do VitaCAD)."""
    
    def test_tool_analisar_pedido(self):
        from assistente import integration as INT
        res = INT.tool_analisar_pedido("quero uma casa 100m2")
        assert "mensagem_fatica" in res
        assert "dados" in res
        assert "parafrase" in res["dados"]
    
    def test_tool_verificar_viabilidade(self):
        from assistente import integration as INT
        res = INT.tool_verificar_viabilidade(
            {"area_util_total": 100}, [10, 20], {"frente": 5, "laterais": 1.5, "fundos": 1.5}
        )
        assert "dados" in res
        assert "viavel" in res["dados"]
    
    def test_tool_auditar_ambiente(self):
        from assistente import integration as INT
        res = INT.tool_auditar_ambiente({"tipo": "dormitorio", "area": 13.5, "menor_dim": 2.5})
        assert "ficha" in res
    
    def test_tool_orcar(self):
        from assistente import integration as INT
        dsl = {"elementos": [{"grupo": "ENVOLTORIA", "vertices": [[0,0],[10,0],[10,10],[0,10]]}]}
        res = INT.tool_orcar(dsl, 25.0)
        assert "dados" in res
        assert "custo_direto" in res["dados"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])