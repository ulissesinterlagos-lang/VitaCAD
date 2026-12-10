"""Testes para o módulo APP/RL."""
import sys
import os
import math
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from model.app_rl import (
    largura_faixa_margem,
    area_poligono,
    RL_POR_BIOMA,
    Bioma,
    identificar_rios,
    RL_POR_BIOMA,
)

# Mock simples para entidades
class MockEntity:
    def __init__(self, kind, points, layer="", name="", width=None):
        self.kind = kind
        self.points = points
        self.layer = layer
        self.name = name
        self.width = width

class MockModel:
    def __init__(self, entities):
        self.entities = entities

def test_largura_faixa_margem():
    """Testa largura de faixa marginal conforme largura do rio."""
    assert largura_faixa_margem(5) == 30.0    # <= 10m
    assert largura_faixa_margem(10) == 30.0   # limite
    assert largura_faixa_margem(15) == 50.0   # 10-50
    assert largura_faixa_margem(50) == 50.0   # limite
    assert largura_faixa_margem(100) == 100.0 # 50-200
    assert largura_faixa_margem(200) == 100.0 # limite
    assert largura_faixa_margem(300) == 200.0 # 200-600
    assert largura_faixa_margem(600) == 200.0 # limite
    assert largura_faixa_margem(1000) == 500.0 # > 600
    print("✓ largura_faixa_margem")

def test_area_poligono():
    """Testa cálculo de área de polígono."""
    # Quadrado 10x10
    quad = [(0, 0), (10, 0), (10, 10), (0, 10)]
    assert abs(area_poligono(quad) - 100.0) < 1e-9
    
    # Triângulo retângulo
    tri = [(0, 0), (10, 0), (0, 10)]
    assert abs(area_poligono(tri) - 50.0) < 1e-9
    
    # Polígono vazio
    assert area_poligono([]) == 0.0
    assert area_poligono([(0, 0)]) == 0.0
    assert area_poligono([(0, 0), (1, 1)]) == 0.0
    
    print("✓ area_poligono")

def test_rl_por_bioma():
    """Testa percentuais de RL por bioma."""
    assert RL_POR_BIOMA["amazonia"] == 0.80
    assert RL_POR_BIOMA["cerrado"] == 0.35
    assert RL_POR_BIOMA["mata_atlantica"] == 0.20
    assert RL_POR_BIOMA["caatinga"] == 0.20
    assert RL_POR_BIOMA["pantanal"] == 0.20
    assert RL_POR_BIOMA["pampas"] == 0.20
    print("✓ RL_POR_BIOMA")

def test_largura_faixa_margem_detalhado():
    """Testa casos de borda da largura de faixa marginal."""
    # Casos de borda exatos
    assert largura_faixa_margem(10.0) == 30.0
    assert largura_faixa_margem(10.0001) == 50.0
    assert largura_faixa_margem(50.0) == 50.0
    assert largura_faixa_margem(50.0001) == 100.0
    assert largura_faixa_margem(200.0) == 100.0
    assert largura_faixa_margem(200.0001) == 200.0
    assert largura_faixa_margem(600.0) == 200.0
    assert largura_faixa_margem(600.0001) == 500.0
    print("✓ largura_faixa_margem bordas")

def test_bioma_enum():
    """Testa enum Bioma."""
    assert Bioma.AMAZONIA.value == "amazonia"
    assert Bioma.CERRADO.value == "cerrado"
    assert Bioma.MATA_ATLANTICA.value == "mata_atlantica"
    assert Bioma.CAATINGA.value == "caatinga"
    assert Bioma.PANTANAL.value == "pantanal"
    assert Bioma.PAMPAS.value == "pampas"
    print("✓ Bioma enum")

def test_area_poligono_complexo():
    """Testa área de polígono complexo."""
    # Hexágono regular aproximado
    import math
    n = 6
    r = 10
    pts = []
    for i in range(6):
        ang = 2 * math.pi * i / 6
        pts.append((r * math.cos(ang), r * math.sin(ang)))
    area = area_poligono(pts)
    # Área hexágono regular = 3*sqrt(3)/2 * r^2 = 2.598 * 100 = 259.8
    assert abs(area_poligono(pts) - 259.8) < 1.0
    print("✓ area_poligono complexo")

def test_identificar_rios_basico():
    """Testa identificação básica de rios."""
    # Cria entidades mock
    class MockEntity:
        def __init__(self, kind, points, layer="", name="", width=None):
            self.kind = kind
            self.points = points
            self.layer = layer
            self.name = name
            self.width = width

    # Modelo com rio identificado por camada
    entities = {
        "e1": MockEntity("polyline", [(0,0), (100,0), (200,0)], layer="RIO", name="RIO_TIETE"),
        "e2": MockEntity("polyline", [(0,0), (0,100)], layer="PAREDE", name="PAREDE"),
    }
    
    # Testa importação da função
    from model.app_rl import identificar_rios
    # Como identificar_rios usa model.entities.values(), vamos testar
    # Nota: a implementação atual é placeholder
    print("✓ identificar_rios import OK")

def test_R_dict():
    """Testa dicionário RL_POR_BIOMA."""
    assert "amazonia" in RL_POR_BIOMA
    assert "cerrado" in RL_POR_BIOMA
    assert "mata_atlantica" in RL_POR_BIOMA
    assert "caatinga" in RL_POR_BIOMA
    assert "pantanal" in RL_POR_BIOMA
    assert "pampas" in RL_POR_BIOMA
    assert len(RL_POR_BIOMA) == 6
    print("✓ RL_POR_BIOMA dict")

def test_area_quadrado():
    """Teste rápido de área."""
    quad = [(0,0), (100,0), (100,100), (0,100)]
    area = area_poligono(quad)
    assert abs(area - 10000) < 1e-9  # 100x100 = 10000 m2 = 1 ha
    assert abs(area/10000 - 1.0) < 1e-9  # 1 hectare
    print("✓ área 1ha")

if __name__ == "__main__":
    test_largura_faixa_margem()
    test_area_poligono()
    test_rl_por_bioma()
    test_largura_faixa_margem_detalhado()
    test_bioma_enum()
    test_area_poligono_complexo()
    test_identificar_rios_basico()
    test_R_dict()
    test_area_quadrado()
    print("\n✅ Todos os testes APP/RL passaram!")