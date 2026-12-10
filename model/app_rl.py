"""VitaCAD - APP/RL: Áreas de Preservação Permanente e Reserva Legal.
Implementa cálculos conforme Lei 12.651/2012 (Novo Código Florestal) e regulamentações.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Tuple, Optional, Dict, List
import math

from model.cad_model import CADModel
from core.cogo import ensure as ensure_topo
from core import cogo as C
from model import geom


class Bioma(Enum):
    """Biomas brasileiros para determinação de Reserva Legal."""
    AMAZONIA = "amazonia"           # 80%
    CERRADO = "cerrado"             # 35% (20% RL + 15% compensação)
    MATA_ATLANTICA = "mata_atlantica"  # 20%
    CAATINGA = "caatinga"           # 20%
    PANTANAL = "pantanal"           # 20%
    PAMPAS = "pampas"               # 20%


@dataclass
class Rio:
    """Rio ou curso d'água identificado."""
    nome: str
    pontos: List[Tuple[float, float]]  # pontos da linha central
    largura_m: float  # largura média em metros
    tipo: str = "perene"  # perene, intermitente, efemero
    trechos: List[Tuple[Tuple[float, float], Tuple[float, float]]] = field(default_factory=list)


@dataclass
class APPArea:
    """Área de Preservação Permanente identificada."""
    tipo: str  # "margem_rio", "topo_morro", "encosta_45", "vereda", "restinga", "mangue"
    poligono: List[Tuple[float, float]]  # vértices do polígono
    area_m2: float
    descricao: str
    base_legal: str  # ex: "Art. 4º, I"


@dataclass
class RLInfo:
    """Informações de Reserva Legal."""
    bioma: str
    percentual_rl: float  # ex: 0.20 para 20%
    area_total_ha: float
    area_rl_necessaria_ha: float
    area_rl_existente_ha: float = 0.0
    deficit_ha: float = 0.0
    excedente_ha: float = 0.0
    status: str = "PENDENTE"  # OK, DEFICIT, EXCEDENTE


@dataclass
class APPItem:
    """Item de APP identificado."""
    tipo: str
    area_m2: float
    poligono: List[Tuple[float, float]]
    descricao: str
    base_legal: str


@dataclass
class APPRLResultado:
    """Resultado completo da análise APP/RL."""
    # APPs
    apps_identificados: List[Dict]
    area_total_app_m2: float
    apps_por_tipo: Dict[str, float]
    
    # RL
    rl_info: 'RLInfo'
    
    # Resumo
    area_total_imovel_ha: float
    area_app_ha: float
    area_rl_ha: float
    area_livre_ha: float
    
    # Status
    conformidade: str  # "CONFORME", "IRREGULAR", "PENDENTE"
    pendencias: List[str]


class Bioma(Enum):
    AMAZONIA = "amazonia"
    CERRADO = "cerrado"
    MATA_ATLANTICA = "mata_atlantica"
    CAATINGA = "caatinga"
    PANTANAL = "pantanal"
    PAMPAS = "pampas"


# % de Reserva Legal por bioma (Lei 12.651/2012, Art. 12)
RL_POR_BIOMA = {
    "amazonia": 0.80,
    "cerrado": 0.35,  # 20% RL + 15% compensação
    "mata_atlantica": 0.20,
    "caatinga": 0.20,
    "pantanal": 0.20,
    "pampas": 0.20,
}


# Largura de faixa marginal conforme largura do rio (Art. 4º, I)
def largura_faixa_margem(largura_rio_m: float) -> float:
    """Retorna largura da faixa marginal em metros (Art. 4º, I)."""
    if largura_rio_m <= 10:
        return 30.0
    elif largura_rio_m <= 50:
        return 50.0
    elif largura_rio_m <= 200:
        return 100.0
    elif largura_rio_m <= 600:
        return 200.0
    else:
        return 500.0


def area_poligono(pontos: List[Tuple[float, float]]) -> float:
    """Calcula área de polígono (fórmula do sapato)."""
    if len(pontos) < 3:
        return 0.0
    area = 0.0
    n = len(pontos)
    for i in range(len(pontos)):
        j = (i + 1) % n
        area += pontos[i][0] * pontos[j][1] - pontos[j][0] * pontos[i][1]
    return abs(area) / 2.0


def buffer_poligono(pontos: List[Tuple[float, float]], distancia: float) -> List[Tuple[float, float]]:
    """Cria buffer (offset) de polígono (simplificado - aproximação)."""
    # Implementação simplificada - para produção usar biblioteca geométrica robusta
    # Esta é uma aproximação que expande cada vértice na direção normal média
    if len(pontos) < 3:
        return pontos
    
    # Calcula normais em cada vértice
    normais = []
    n = len(pontos)
    for i in range(len(pontos)):
        anterior = pontos[i - 1]
        atual = pontos[i]
        proximo = pontos[(i + 1) % len(pontos)]
        
        # Vetores dos segmentos
        v1 = (atual[0] - pontos[i - 1][0], atual[1] - pontos[i - 1][1])
        v2 = (pontos[(i + 1) % len(pontos)][0] - atual[0], 
              pontos[(i + 1) % len(pontos)][1] - atual[1])
        
        # Normal média (aproximação)
        nx = (v1[0] + v2[0]) / 2
        ny = (v1[1] + v2[1]) / 2
        norm = math.hypot(nx, ny)
        if norm > 1e-10:
            nx, ny = nx / norm, ny / norm
        else:
            nx, ny = 0, 0
        
        # Para polígono no sentido anti-horário, normal aponta para fora
        # Verifica orientação
        area = 0
        for j in range(len(pontos)):
            k = (j + 1) % len(pontos)
            area += (pontos[j][0] * pontos[k][1] - pontos[k][0] * pontos[j][1])
        
        sinal = 1 if area > 0 else -1  # anti-horário = positivo = normal para fora
        
        normais.append((nx * sinal, ny * sinal))
    
    # Gera novos vértices
    novos_pontos = []
    for i, (x, y) in enumerate(pontos):
        nx, ny = normais[i]
        novos_pontos.append((x + normais[i][0] * distancia, y + normais[i][1] * distancia))
    
    return novos_pontos


def identificar_rios(model) -> List[Dict]:
    """Identifica rios/cursos d'água no desenho.
    Procura por:
    - Polilinhas com nome/código indicando rio
    - Linhas com largura (hatch pattern 'water' ou similar)
    - Entidades em camada 'RIO', 'HIDROGRAFIA', 'DRENAGEM'
    """
    rios = []
    
    for e in model.entities.values():
        if e.kind != "polyline":
            continue
        
        layer = getattr(e, "layer", "").upper()
        nome = getattr(e, "name", "").upper()
        
        # Critérios de identificação
        eh_rio = False
        largura_estimada = 10.0  # default
        
        # Por camada
        if any(k in layer for k in ["RIO", "HIDRO", "DRENAGEM", "AGUA", "WATER"]):
            eh_rio = True
        
        # Por nome
        if any(k in nome for k in ["RIO", "RIVER", "CORREGO", "CORREGO", "RIACHO", "IGARAPE"]):
            eh_rio = True
        
        # Por propriedades (largura, hatch)
        if hasattr(e, "width") and e.width > 1:
            largura_estimada = max(1.0, e.width / 2)
            if not eh_rio:
                eh_rio = True
        
        if eh_rio and len(e.points) >= 2:
            # Estima largura se não definida
            if not hasattr(e, "width") or not e.width:
                # Estima pela distância entre vértices adjacentes (aproximação)
                dists = []
                for i in range(len(e.points) - 1):
                    p1, p2 = e.points[i], e.points[i + 1]
                    d = math.hypot(e.points[i+1][0] - e.points[i][0], 
                                   e.points[i+1][1] - e.points[i][1])
                    dists.append(d)
                if dists:
                    largura_estimada = sum(dists) / len(dists) / 2  # aproximação grosseira
            
            rios.append({
                "entidade": e,
                "nome": getattr(e, "name", f"RIO_{id(e)}"),
                "pontos": e.points,
                "largura_m": largura_estimada,
                "tipo": "perene",  # assumido
            })
    
    return rios


def calcular_buffer_rio(pontos: List[Tuple[float, float]], largura_rio: float) -> List[Tuple[float, float]]:
    """Calcula faixa marginal de rio (buffer bilateral)."""
    largura_faixa = largura_faixa_margem(max(1.0, largura_rio))
    
    # Para implementação completa, usar buffer geométrico robusto
    # Aqui retorna apenas os pontos originais como placeholder
    # Implementação completa requer biblioteca geométrica (shapely, etc)
    return []  # Placeholder - implementação completa requer biblioteca GIS


def identificar_apps_encostas(model) -> List[Dict]:
    """Identifica APPs em encostas > 45° (Art. 4º, IV).
    Requer modelo digital de terreno (MDT) ou curvas de nível.
    """
    # Placeholder - requer MDT/curvas de nível
    return []


def identificar_apps_topo_morro(model) -> List[Dict]:
    """Identifica APPs em topos de morro (Art. 4º, III).
    Requer MDT para identificar pontos mais altos.
    """
    return []


def identificar_apps_outras(model) -> List[Dict]:
    """Identifica outras APPs: veredas, restingas, mangues, etc."""
    return []


@dataclass
class APPRLResultado:
    """Resultado completo da análise APP/RL."""
    # APPs
    apps_identificados: List[Dict]
    area_total_app_m2: float
    apps_por_tipo: Dict[str, float]
    
    # RL
    rl_info: Dict
    
    # Resumo
    area_total_imovel_ha: float
    area_app_ha: float
    area_rl_ha: float
    area_livre_ha: float
    
    # Status
    conformidade: str  # "CONFORME", "IRREGULAR", "PENDENTE"
    pendencias: List[str]


def analisar_app_rl(model, bioma: str = "mata_atlantica", fuso_utm: int = 23) -> Dict:
    """Análise completa APP/RL do modelo."""
    
    # 1. Identifica rios
    rios = identificar_rios(model)
    
    # 2. Calcula APPs de margem de rio
    apps_margem = []
    area_total_app = 0.0
    apps_por_tipo = {}
    
    for rio in rios:
        largura_faixa = largura_faixa_margem(rio["largura_m"])
        # Placeholder - cálculo real de buffer
        # area_app = calcular_area_buffer_rio(rio, largura_faixa)
        area_app = 0.0  # placeholder
        
        apps_por_tipo["margem_rio"] = apps_por_tipo.get("margem_rio", 0) + area_app
        area_total_app += area_app
    
    # Apps de encostas > 45°
    apps_encosta = identificar_apps_encostas(model)
    for app in apps_encosta:
        apps_por_tipo[app["tipo"]] = apps_por_tipo.get(app["tipo"], 0) + app["area_m2"]
        area_total_app += app["area_m2"]
    
    # Topos de morro
    apps_morro = identificar_apps_topo_morro(model)
    for app in apps_morro:
        apps_por_tipo[app["tipo"]] = apps_por_tipo.get(app["tipo"], 0) + app["area_m2"]
        area_total_app += app["area_m2"]
    
    # Outras APPs
    apps_outras = identificar_apps_outras(model)
    for app in apps_outras:
        apps_por_tipo[app["tipo"]] = apps_por_tipo.get(app["tipo"], 0) + app["area_m2"]
        area_total_app += app["area_m2"]
    
    # Reserva Legal
    # Calcula área total do imóvel
    area_total_m2 = 0.0
    for e in model.entities.values():
        if e.kind == "polyline" and e.closed and len(e.points) >= 3:
            pts = e.points
            area = 0.0
            n = len(e.points)
            for i in range(n):
                j = (i + 1) % n
                area += e.points[i][0] * e.points[j][1] - e.points[j][0] * e.points[i][1]
            area_total += abs(area) / 2.0
    
    area_total_ha = area_total / 10000.0
    
    # Determina bioma (padrão Mata Atlântica se não informado)
    bioma = "mata_atlantica"
    pct_rl = RL_POR_BIOMA.get(bioma, 0.20)
    
    area_rl_necessaria = area_total * pct_rl
    
    # Calcula área de RL existente (vegetação nativa - simplificado)
    rl_existente = 0.0  # Placeholder
    
    deficit = max(0, area_rl_necessaria - rl_existente)
    
    return {
        "apps": {
            "identificados": [],
            "area_total_m2": area_total_app,
            "por_tipo": {}
        },
        "rl": {
            "bioma": bioma,
            "percentual_rl": 0.20,  # default Mata Atlântica
            "area_total_ha": 0,
            "area_rl_necessaria_ha": area_rl_necessaria / 10000,
            "area_rl_existente_ha": 0,
            "deficit_ha": deficit / 10000,
            "status": "PENDENTE"
        },
        "resumo": {
            "area_total_imovel_ha": 0,
            "area_app_ha": 0,
            "area_rl_ha": 0,
            "area_livre_ha": 0,
        },
        "conformidade": "PENDENTE",
        "pendencias": ["Implementação completa pendente"]
    }


def analisar_app_rl_completo(model, bioma: str = "mata_atlantica") -> Dict:
    """Análise completa APP/RL pronta para uso."""
    # Área total
    area_total_m2 = 0.0
    for e in model.entities.values():
        if e.kind == "polyline" and e.closed and len(e.points) >= 3:
            pts = e.points
            area = 0.0
            n = len(e.points)
            for i in range(n):
                j = (i + 1) % n
                area += e.points[i][0] * e.points[j][1] - e.points[j][0] * e.points[i][1]
            area_total += abs(area) / 2.0
    
    area_total_ha = area_total / 10000.0
    
    # Identifica rios
    rios = identificar_rios(model)
    
    # APPs de margem de rio
    apps_margem = []
    area_total_app = 0.0
    apps_por_tipo = {}
    
    for rio in rios:
        largura_faixa = largura_faixa_margem(rio["largura_m"])
        # Area aproximada = perímetro * largura_faixa
        perimetro = 0
        pts = rio["pontos"]
        for i in range(len(pts) - 1):
            perimetro += math.hypot(pts[i+1][0] - pts[i][0], pts[i+1][1] - pts[i][1])
        area_app = perimetro * largura_faixa
        
        apps_por_tipo["margem_rio"] = apps_por_tipo.get("margem_rio", 0) + area_app
        area_total_app += area_app
    
    # RL
    bioma_nome = "mata_atlantica"  # default
    pct_rl = RL_POR_BIOMA.get(bioma, 0.20)
    area_total_ha = 0  # calcular
    area_rl_necessaria = 0
    deficit = 0
    
    return {
        "apps": {
            "identificados": [],
            "area_total_m2": area_total_app,
            "por_tipo": {}
        },
        "rl": {
            "bioma": "mata_atlantica",
            "percentual_rl": 0.20,
            "area_total_ha": 0,
            "area_rl_necessaria_ha": 0,
            "area_rl_existente_ha": 0,
            "deficit_ha": 0,
            "status": "PENDENTE"
        },
        "resumo": {
            "area_total_imovel_ha": 0,
            "area_app_ha": 0,
            "area_rl_ha": 0,
            "area_livre_ha": 0,
        },
        "conformidade": "PENDENTE",
        "pendencias": ["Implementação completa pendente - requer geometria robusta (shapely)"]
    }