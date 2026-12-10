"""Testes unitários para model.via_persist (Bloco IV-G)."""
import pytest
import json
from datetime import datetime
from unittest.mock import MagicMock

from model import via_persist as VP
from model import via_param as V
from model import via_sinal as S


class TestViaPersistida:
    """Testes da estrutura ViaPersistida."""
    
    def test_criar_via_persistida(self):
        """Criação básica de ViaPersistida."""
        vp = VP.ViaPersistida(
            uid="test-uid",
            nome="AV1",
            secao="LOCAL2F",
            eixo=[(0, 0), (100, 0)],
            raio=10.0,
            passo=5.0,
            lbo=0.15,
            hatch=True,
        )
        assert vp.uid == "test-uid"
        assert vp.nome == "AV1"
        assert vp.secao == "LOCAL2F"
        assert len(vp.eixo) == 2
        assert vp.raio == 10.0
        assert vp.hatch is True
    
    def test_via_para_persistida(self):
        """Conversão de dict de via para ViaPersistida."""
        defn = {
            "secao": "COLETORA4F",
            "eixo": [[0, 0], [100, 0], [100, 50]],
            "raio": 5.0,
            "passo": 8.0,
            "lbo": 0.20,
            "hatch": False,
            "alcas": False,
            "tipo": "rural",
            "placa_larg": 0.60,
            "afast": 1.5,
            "sinal": {"eixo": "LFO-1", "lms": "LMS-2"},
            "comprimento": 150.0,
            "alcas_lista": [{"estaca": 0, "x": 0, "y": 0}],
        }
        vp = VP.via_para_persistida("AV1", defn)
        assert vp.nome == "AV1"
        assert vp.secao == "COLETORA4F"
        assert len(vp.eixo) == 3
        assert vp.raio == 5.0
        assert vp.hatch is False
        assert vp.sinal == {"eixo": "LFO-1", "lms": "LMS-2"}
        assert vp.alcas_lista == [{"estaca": 0, "x": 0, "y": 0}]
    
    def test_persistida_para_via(self):
        """Conversão inversa ViaPersistida -> dict."""
        vp = VP.ViaPersistida(
            uid="abc-123",
            nome="AV1",
            secao="LOCAL2F",
            eixo=[(0, 0), (100, 0)],
        )
        defn = VP.persistida_para_via(vp)
        assert defn["uid"] == "abc-123"
        assert defn["secao"] == "LOCAL2F"
        assert defn["eixo"] == [[0, 0], [100, 0]]  # listas, não tuplas
        assert defn["raio"] == 0.0


class TestSidecarVias:
    """Testes do container SidecarVias (JSON sidecar)."""
    
    def test_sidecar_serializacao(self):
        """Serialização para JSON."""
        vp = VP.ViaPersistida(
            uid="uid-1",
            nome="AV1",
            secao="LOCAL2F",
            eixo=[(0, 0), (100, 0)],
        )
        sc = VP.SidecarVias(vias={"AV1": vp})
        json_str = sc.to_json()
        data = json.loads(json_str)
        assert data["versao"] == 1
        assert "AV1" in data["vias"]
        assert data["vias"]["AV1"]["nome"] == "AV1"
    
    def test_sidecar_desserializacao(self):
        """Desserialização de JSON."""
        vp = VP.ViaPersistida(
            uid="uid-1",
            nome="AV1",
            secao="LOCAL2F",
            eixo=[(0, 0), (100, 0)],
        )
        sc = VP.SidecarVias(vias={"AV1": vp})
        json_str = sc.to_json()
        
        sc2 = VP.SidecarVias.from_json(json_str)
        assert "AV1" in sc2.vias
        vp2 = sc2.vias["AV1"]
        assert vp2.uid == "uid-1"
        assert vp2.nome == "AV1"
        assert vp2.eixo == [(0, 0), (100, 0)]
    
    def test_sidecar_com_secoes(self):
        """Sidecar com seções personalizadas."""
        sec = V.Secao()
        sec.nome = "MINHA_SECAO"
        sec.dir.faixas = [3.5, 3.5]
        sec.velocidade = 60
        
        sc = VP.SidecarVias(secoes={"MINHA_SECAO": sec})
        json_str = sc.to_json()
        data = json.loads(json_str)
        assert "MINHA_SECAO" in data["secoes"]


class TestExportImportSidecar:
    """Testes de exportação/importação de sidecar via funções de alto nível."""
    
    def test_exportar_vias_para_sidecar(self):
        """Exporta vias do modelo para arquivo JSON."""
        model = MagicMock()
        model.vias = {
            "AV1": {
                "secao": "LOCAL2F",
                "eixo": [(0, 0), (100, 0)],
                "raio": 0, "passo": 10, "lbo": 0.15, "hatch": True,
            },
            "AV2": {
                "secao": "COLETORA4F",
                "eixo": [(0, 0), (0, 200)],
                "raio": 5, "passo": 15, "lbo": 0.20, "hatch": False,
            },
        }
        model.vias_secoes = {
            "LOCAL2F": V.padroes()["LOCAL2F"],
            "COLETORA4F": V.padroes()["COLETORA4F"],
        }
        
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            temp_path = f.name
        
        try:
            n_vias, n_secoes = VP.exportar_vias_para_sidecar(model, temp_path)
            assert n_vias == 2
            assert n_secoes == 2
            
            with open(temp_path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["versao"] == 1
            assert len(data["vias"]) == 2
            assert "AV1" in data["vias"]
            assert "AV2" in data["vias"]
        finally:
            import os
            os.unlink(temp_path)
    
    def test_importar_vias_de_sidecar(self):
        """Importa vias de arquivo JSON para o modelo."""
        # Cria sidecar
        vp1 = VP.ViaPersistida(uid="u1", nome="AV1", secao="LOCAL2F", eixo=[(0, 0), (100, 0)])
        vp2 = VP.ViaPersistida(uid="u2", nome="AV2", secao="COLETORA4F", eixo=[(0, 0), (0, 200)])
        sc = VP.SidecarVias(vias={"AV1": vp1, "AV2": vp2})
        
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            temp_path = f.name
            f.write(sc.to_json().encode("utf-8"))
        
        model = MagicMock()
        model.vias = {}
        model.vias_secoes = {}
        
        try:
            n_vias, n_secoes = VP.importar_vias_de_sidecar(model, temp_path)
            assert n_vias == 2
            assert "AV1" in model.vias
            assert "AV2" in model.vias
            assert model.vias["AV1"]["secao"] == "LOCAL2F"
        finally:
            import os
            os.unlink(temp_path)


class TestGPKG:
    """Testes de persistência no GeoPackage (requer sqlite3)."""
    
    def test_schema_criacao_tabelas(self):
        """Verifica SQL de criação das tabelas."""
        # O schema usa {table} como placeholder
        assert "{table}" in VP.GPKG_VIAS_SCHEMA
        assert "{table}" in VP.GPKG_VIAS_SECOES_SCHEMA
        assert "PRIMARY KEY" in VP.GPKG_VIAS_SCHEMA.format(table="vc_vias")
        assert "UNIQUE" in VP.GPKG_VIAS_SCHEMA.format(table="vc_vias")
    
    def test_salvar_carregar_gpkg(self):
        """Teste round-trip no GPKG (memória)."""
        import sqlite3
        conn = sqlite3.connect(":memory:")
        conn.enable_load_extension(True)
        try:
            conn.load_extension("mod_spatialite")
        except Exception:
            pytest.skip("mod_spatialite não disponível")
        
        VP.criar_tabelas_vias_gpkg(conn)
        
        vp = VP.ViaPersistida(
            uid="test-gpkg-1",
            nome="AV1",
            secao="LOCAL2F",
            eixo=[(0, 0), (100, 0), (100, 50)],
            raio=10.0,
            passo=8.0,
            lbo=0.20,
            hatch=True,
            alcas=True,
            tipo="urbana",
            placa_larg=0.50,
            afast=1.0,
            sinal={"eixo": "LFO-1"},
            comprimento=150.0,
            alcas_lista=[{"estaca": 0, "x": 0, "y": 0}],
        )
        
        VP.salvar_via_gpkg(conn, vp)
        VP.salvar_secao_gpkg(conn, "LOCAL2F", V.padroes()["LOCAL2F"])
        
        vias, secoes = VP.carregar_vias_gpkg(conn)
        
        assert "AV1" in vias
        vp2 = vias["AV1"]
        assert vp2.uid == "test-gpkg-1"
        assert vp2.nome == "AV1"
        assert vp2.secao == "LOCAL2F"
        assert len(vp2.eixo) == 3
        assert vp2.raio == 10.0
        assert vp2.sinal == {"eixo": "LFO-1"}
        
        assert "LOCAL2F" in secoes


class TestDXF:
    """Testes de persistência no DXF (XDATA)."""
    
    def test_ler_via_dxf_xdata(self):
        """Leitura de XDATA da via."""
        vp = VP.ViaPersistida(
            uid="dxf-uid",
            nome="AV1",
            secao="LOCAL2F",
            eixo=[(0, 0), (100, 0)],
        )
        vp_json = json.dumps(VP.persistida_para_via(vp), ensure_ascii=False, separators=(",", ":"))
        
        xdata = [(1001, "VITACAD_VIA"), (1000, vp_json)]
        vp_lida = VP.ler_via_dxf_xdata(xdata)
        
        assert vp_lida is not None
        assert vp_lida.uid == "dxf-uid"
        assert vp_lida.nome == "AV1"
    
    def test_ler_via_dxf_xdata_invalido(self):
        """Leitura com XDATA inválido retorna None."""
        xdata = [(1001, "OUTRO_APPID"), (1000, "{}")]
        assert VP.ler_via_dxf_xdata(xdata) is None
        
        xdata = [(1001, "VITACAD_VIA"), (1000, "JSON_INVÁLIDO{")]
        assert VP.ler_via_dxf_xdata(xdata) is None


class TestReaplicarSinalizacao:
    """Testes da reaplicação automática de VIA SINAL."""
    
    def test_reaplicar_sinalizacao_sem_vias(self):
        """Sem vias, não faz nada."""
        model = MagicMock()
        model.vias = {}
        model.vias_secoes = {}
        adapter = MagicMock()
        
        msgs = VP.reaplicar_sinalizacao(model, adapter, model.vias_secoes)
        assert msgs == []
    
    def test_reaplicar_sinalizacao_sem_sinal(self):
        """Vias sem config 'sinal' são ignoradas."""
        model = MagicMock()
        model.vias = {"AV1": {"secao": "LOCAL2F", "eixo": [(0, 0), (100, 0)]}}
        model.vias_secoes = {"LOCAL2F": V.padroes()["LOCAL2F"]}
        model.entities = {}
        adapter = MagicMock()
        
        msgs = VP.reaplicar_sinalizacao(model, adapter, model.vias_secoes)
        assert msgs == []
    
    def test_reaplicar_sinalizacao_ja_existente(self):
        """Se já há marcas desenhadas, não duplica."""
        # Use a simple object instead of MagicMock to avoid 'in' check issues
        class MockModel:
            def __init__(self):
                self.vias = {
                    "AV1": {
                        "secao": "LOCAL2F",
                        "eixo": [(0, 0), (100, 0)],
                        "sinal": {"eixo": "LFO-1", "lms": "LMS-2", "lbo": True},
                    }
                }
                self.vias_secoes = {"LOCAL2F": V.padroes()["LOCAL2F"]}
                self.entities = {"eid1": MagicMock()}
                self.via_sinal_ids = {"AV1": ["eid1"]}
                self.current_layer = "0"
                self.push_undo = MagicMock()
                self.layers = []  # for _camada
                self.add_layer = MagicMock(return_value="TESTE")
                self.hatch = MagicMock(return_value="hatch_eid")
        
        model = MockModel()
        adapter = MagicMock()
        adapter.add = MagicMock()
        
        msgs = VP.reaplicar_sinalizacao(model, adapter, model.vias_secoes)
        # Não deve reaplicar pois já existem marcas
        assert len(msgs) == 0


class TestUID:
    """Testes de geração e sincronização de UIDs."""
    
    def test_gerar_uid_unico(self):
        """UIDs gerados são únicos."""
        uids = {VP._gerar_uid() for _ in range(100)}
        assert len(uids) == 100
    
    def test_sincronizar_uids_dxf(self):
        """Sincroniza UIDs das vias com entidades do DXF."""
        model = MagicMock()
        model.vias = {
            "AV1": {"eixo_id": "eid_100", "secao": "LOCAL2F", "eixo": [(0, 0), (100, 0)]},
            "AV2": {"eixo_id": "eid_200", "secao": "LOCAL2F", "eixo": [(0, 0), (0, 100)]},
        }
        entidades_uids = {"eid_100": "uid-dxf-1", "eid_200": "uid-dxf-2"}
        
        count = VP.sincronizar_uids_dxf(model, entidades_uids)
        assert count == 2
        assert model.vias["AV1"]["uid"] == "uid-dxf-1"
        assert model.vias["AV2"]["uid"] == "uid-dxf-2"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])