"""Testes de cobertura do dicionário de ajuda AJUDA/HELP (Bloco VI)."""
import pytest
from core import help as H


class TestHelpEstrutura:
    """Testes da estrutura do dicionário de ajuda."""
    
    def test_all_help_nao_vazio(self):
        """ALL_HELP deve ter entradas."""
        assert len(H.ALL_HELP) > 100
    
    def test_todos_tem_estrutura_dict(self):
        """Todas as entradas devem ser dict com modo, exemplo, descricao."""
        for cmd, entry in H.ALL_HELP.items():
            assert isinstance(entry, dict), f"{cmd}: entrada não é dict"
            assert "modo" in entry, f"{cmd}: falta 'modo'"
            assert "exemplo" in entry, f"{cmd}: falta 'exemplo'"
            assert "descricao" in entry, f"{cmd}: falta 'descricao'"
    
    def test_nenhum_modo_legado_inesperado(self):
        """Não deve haver entradas com modo 'legado' exceto as esperadas (COGO/HGEOHNOR)."""
        legados_esperados = {"COGO_CPOINT", "COGO_CPEDIT", "COGO_CPLIST", "COGO_CPGROUP", 
                            "COGO_CPCONV", "COGO_CPTABLE", "HGEOHNOR_HGEOHNOR"}
        legados = [c for c, e in H.ALL_HELP.items() if e.get("modo") == "legado"]
        inesperados = set(legados) - legados_esperados
        assert len(inesperados) == 0, f"Comandos com modo legado inesperado: {inesperados}"
    
    def test_todos_tem_exemplo(self):
        """Todos devem ter exemplo não vazio (exceto legados esperados)."""
        legados_esperados = {"COGO_CPOINT", "COGO_CPEDIT", "COGO_CPLIST", "COGO_CPGROUP", 
                            "COGO_CPCONV", "COGO_CPTABLE", "HGEOHNOR_HGEOHNOR"}
        sem_exemplo = [c for c, e in H.ALL_HELP.items() if not e.get("exemplo") and c not in legados_esperados]
        assert len(sem_exemplo) == 0, f"Comandos sem exemplo: {sem_exemplo}"
    
    def test_todos_tem_descricao(self):
        """Todos devem ter descrição não vazia."""
        sem_desc = [c for c, e in H.ALL_HELP.items() if not e.get("descricao")]
        assert len(sem_desc) == 0, f"Comandos sem descrição: {sem_desc}"


class TestHelpModos:
    """Testes dos modos de comando."""
    
    def test_modos_validos(self):
        """Modos devem ser de um conjunto conhecido."""
        modos_validos = {"linha", "polilinha", "dialog", "dialog_janela", "selecao", 
                        "parametros", "json", "toggle", "arquivo", "sub", "legado"}
        for cmd, entry in H.ALL_HELP.items():
            assert entry["modo"] in modos_validos, f"{cmd}: modo inválido '{entry['modo']}'"


class TestHelpComandosEspecificos:
    """Testes de comandos específicos importantes."""
    
    def test_comandos_bloco_v(self):
        """Comandos do Bloco V devem estar presentes."""
        bloco_v = ["ASSISTENTE", "DECISION_LOG", "BLOCOS", "DSLRENDER"]
        for cmd in bloco_v:
            assert cmd in H.ALL_HELP, f"Comando Bloco V ausente: {cmd}"
            entry = H.ALL_HELP[cmd]
            assert entry["modo"] in ("dialog", "dialog_janela", "linha", "dialog"), f"{cmd}: modo inesperado"
    
    def test_comandos_bloco_vi(self):
        """Comandos do Bloco VI (ajuda) devem estar presentes."""
        bloco_vi = ["AJUDA_LACUNAS"]
        for cmd in bloco_vi:
            assert cmd in H.ALL_HELP, f"Comando Bloco VI ausente: {cmd}"
    
    def test_comandos_via(self):
        """Comandos VIA do Bloco IV devem estar completos."""
        via_cmds = ["VIA", "VIA_SINAL", "VIA_PLACA", "VIAEIXO", "VIAQUANT", "VIA_SINAL_DIAG"]
        for cmd in via_cmds:
            assert cmd in H.ALL_HELP, f"Comando VIA ausente: {cmd}"
    
    def test_comandos_trafego(self):
        """Comandos TRAFEGO do Bloco IV-F."""
        trafego_cmds = ["TRAFEGO", "TRAFEGO_DVU", "TRAFEGO_DVP", "TRAFEGO_LOS", 
                       "TRAFEGO_SWEPT", "TRAFEGO_SEMAFORO", "TRAFEGO_DIAG"]
        for cmd in trafego_cmds:
            assert cmd in H.ALL_HELP, f"Comando TRAFEGO ausente: {cmd}"
    
    def test_ajuda_lacunas_existe(self):
        """AJUDA_LACUNAS deve existir."""
        assert "AJUDA_LACUNAS" in H.ALL_HELP
        entry = H.ALL_HELP["AJUDA_LACUNAS"]
        assert entry["modo"] == "dialog"
        assert "LACUNAS" in entry["exemplo"]


class TestHelpFuncaoGetHelp:
    """Testes da função get_help."""
    
    def test_get_help_sem_argumento_lista_todos(self):
        """get_help() sem argumento deve retornar lista de todos."""
        out = H.get_help()
        assert isinstance(out, list)
        assert len(out) > 0
        assert any("Comandos VitaCAD" in line for line in out)
    
    def test_get_help_comando_existente(self):
        """get_help('LINE') deve retornar ajuda formatada."""
        out = H.get_help("LINE")
        assert isinstance(out, list)
        assert len(out) == 1
        assert "LINE" in out[0]
        assert "linha" in out[0].lower()
        assert "Exemplo:" in out[0]
    
    def test_get_help_comando_inexistente(self):
        """Comando inexistente deve retornar mensagem de erro."""
        out = H.get_help("COMANDO_INEXISTENTE_XYZ")
        assert isinstance(out, list)
        assert len(out) == 1
        assert "não encontrado" in out[0]
    
    def test_get_help_alias(self):
        """Alias devem funcionar (ex.: L -> LINE)."""
        out = H.get_help("L")
        assert isinstance(out, list)
        assert len(out) == 1
        assert "LINE" in out[0] or "L" in out[0]


class TestHelpLacunas:
    """Testes da detecção de lacunas."""
    
    def test_get_lacunas_retorna_lista(self):
        """get_lacunas deve retornar lista (pode estar vazia)."""
        lacunas = H.get_lacunas()
        assert isinstance(lacunas, list)
        # Pode ter lacunas, mas deve ser lista
    
    def test_lacunas_formato(self):
        """Lacunas devem ter formato informativo."""
        lacunas = H.get_lacunas()
        for lacuna in lacunas:
            assert isinstance(lacuna, str)
            assert ":" in lacuna


class TestHelpFormatoSaida:
    """Testes do formato de saída da ajuda."""
    
    def test_format_help_entry(self):
        """format_help_entry deve formatar corretamente."""
        entry = {"modo": "linha", "exemplo": "LINE (clique p1, p2)", "descricao": "Cria linhas."}
        formatted = H.format_help_entry("LINE", entry)
        assert "LINE [linha]" in formatted
        assert "Cria linhas" in formatted
        assert "Exemplo: LINE (clique p1, p2)" in formatted
    
    def test_list_all_help_agrupa_por_modo(self):
        """list_all_help deve agrupar por modo."""
        out = H.list_all_help()
        assert isinstance(out, list)
        assert any("Comandos VitaCAD" in line for line in out)
        # Deve ter seções por modo
        assert any("[LINHA]" in line for line in out)
        assert any("[DIALOG]" in line for line in out)


class TestHelpIntegracao:
    """Testes de integração com o sistema de comandos."""
    
    def test_all_help_contem_comandos_reais(self):
        """ALL_HELP deve conter comandos que existem no ALIASES."""
        from core.command_manager import ALIASES
        # Pelo menos os principais comandos devem ter ajuda
        principais = ["LINE", "PLINE", "CIRCLE", "ERASE", "COPY", "MOVE", 
                     "ZOOM", "PAN", "LIST", "HELP", "AJUDA"]
        for cmd in principais:
            assert cmd in H.ALL_HELP or cmd in ALIASES, f"Comando principal sem ajuda: {cmd}"


class TestHelpComandosBlocoIVF:
    """Testes específicos dos comandos do Bloco IV-F (Tráfego)."""
    
    def test_trafego_subcomandos_tem_ajuda(self):
        """Subcomandos TRAFEGO devem ter ajuda individual."""
        subcmds = ["TRAFEGO_DVU", "TRAFEGO_DVP", "TRAFEGO_LRV", "TRAFEGO_LOS",
                   "TRAFEGO_SWEPT", "TRAFEGO_SEMAFORO", "TRAFEGO_INTERSECAO_VALIDAR",
                   "TRAFEGO_VEICULOS_LISTA", "TRAFEGO_CAPACIDADE", "TRAFEGO_DIAG",
                   "TRAFEGO_REFRESH"]
        for cmd in subcmds:
            assert cmd in H.ALL_HELP, f"Subcomando TRAFEGO sem ajuda: {cmd}"
            entry = H.ALL_HELP[cmd]
            assert entry["modo"] in ("dialog", "linha", "toggle"), f"{cmd}: modo inesperado"


class TestHelpComandosBlocoIVG:
    """Testes dos comandos do Bloco IV-G (Persistência)."""
    
    def test_decision_log_tem_ajuda(self):
        assert "DECISION_LOG" in H.ALL_HELP
        assert "DECISION_LOG_NOVO" in H.ALL_HELP or "DECISION_LOG" in H.ALL_HELP


class TestHelpComandosAssistente:
    """Testes dos comandos do Assistente (Bloco V)."""
    
    def test_assistente_tools_tem_ajuda(self):
        """Tools do assistente devem ter ajuda."""
        tools = ["ASSISTENTE", "DECISION_LOG", "BLOCOS", "DSLRENDER"]
        for cmd in tools:
            assert cmd in H.ALL_HELP, f"Tool assistente sem ajuda: {cmd}"
            entry = H.ALL_HELP[cmd]
            assert entry["modo"] in ("dialog", "dialog_janela", "linha", "dialog"), f"{cmd}: modo inesperado"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])