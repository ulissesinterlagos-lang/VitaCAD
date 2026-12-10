"""VitaCAD - Módulo de Tráfego (Bloco IV-F): interseções, swept path, semáforo, DVP/DVU, LOS.
Implementação conforme normas brasileiras: CTB, CONTRAN, DNIT, ABNT, MBST Vol. IV.
Módulo puro (sem Qt), funções determinísticas, rastreabilidade normativa.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Optional, Tuple, Any
import math
import json


# ============================================================
# 1. DVU — DISTÂNCIA DE VISIBILIDADE DE ULTRAPASSAGEM (MBST Vol. IV)
# ============================================================

# Tabela oficial do MBST Vol. IV (valores em metros)
# Fonte: MBST Vol. IV, quadro de visibilidade de ultrapassagem
# Não interpolar nem extrapolar automaticamente.
DVU_M: Dict[int, int] = {
    40: 140,
    50: 160,
    60: 180,
    70: 210,
    80: 245,
    90: 280,
    100: 320,
    110: 355,
}


def dvu_tabela(velocidade_kmh: int) -> int:
    """Retorna DVU tabelada (m) para a velocidade (km/h).
    Levanta ValueError se a velocidade não estiver na tabela.
    """
    if velocidade_kmh not in DVU_M:
        raise ValueError(
            f"Velocidade {velocidade_kmh} km/h sem valor tabelado de DVU no MBST Vol. IV. "
            f"Valores disponíveis: {sorted(DVU_M.keys())}"
        )
    return DVU_M[velocidade_kmh]


def verificar_proibicao_ultrapassagem(
    velocidade_kmh: int,
    visibilidade_disponivel_m: float
) -> Tuple[bool, str]:
    """Verifica se a ultrapassagem deve ser proibida.
    Retorna (proibida, mensagem).
    Proibida quando visibilidade_disponivel <= DVU tabelada.
    """
    dvu = dvu_tabela(velocidade_kmh)
    proibida = visibilidade_disponivel_m <= dvu
    msg = (
        f"DVU({velocidade_kmh}) = {dvu} m; "
        f"visibilidade disponível = {visibilidade_disponivel_m:.1f} m; "
        f"{'PROIBIR' if proibida else 'PERMITIR'} ultrapassagem."
    )
    return proibida, msg


# ============================================================
# 2. LRV — LINHAS DE REDUÇÃO DE VELOCIDADE (MBST Vol. IV)
# ============================================================

def largura_lrv(velocidade_kmh: float) -> float:
    """Largura da LRV por faixa de velocidade (MBST Vol. IV, item 5.2).
    Cortes: v < 60 → 0,20 m; 60 ≤ v ≤ 80 → 0,30 m; v > 80 → 0,40 m.
    """
    if velocidade_kmh < 60:
        return 0.20
    elif velocidade_kmh <= 80:
        return 0.30
    else:
        return 0.40


def cadencia_lrv(velocidade_kmh: float) -> Tuple[float, float]:
    """Cadência (traço, espaço) padrão para LRV.
    Usa a mesma tabela de cadência da LFO-2/LMS-2 do MBST Vol. IV.
    """
    # Reutiliza a lógica de cadência padrão por faixa de velocidade
    return cadencia_padrao_velocidade(velocidade_kmh)


# ============================================================
# 3. DVP — DISTÂNCIA DE VISIBILIDADE DE PARADA (DNIT/ABNT)
# ============================================================

# Tabela de coeficiente de atrito longitudinal por velocidade
# Referência técnica: DNIT (publicação a confirmar). Não misturar metodologias.
ATRITO_LONGITUDINAL: Dict[int, float] = {
    40: 0.39,
    50: 0.36,
    60: 0.33,
    70: 0.32,
    80: 0.31,
    90: 0.30,
    100: 0.30,
    110: 0.29,
    120: 0.28,
}


def atrito_longitudinal(velocidade_kmh: float) -> float:
    """Retorna coeficiente de atrito longitudinal para a velocidade.
    Interpola linearmente entre valores tabelados.
    """
    v = velocidade_kmh
    if v <= 40:
        return ATRITO_LONGITUDINAL[40]
    if v >= 120:
        return ATRITO_LONGITUDINAL[120]
    # Interpolação linear entre pontos da tabela
    v_int = int(v)
    if v_int in ATRITO_LONGITUDINAL:
        return ATRITO_LONGITUDINAL[v_int]
    # Encontra intervalo
    keys = sorted(ATRITO_LONGITUDINAL.keys())
    for i in range(len(keys) - 1):
        if keys[i] < v < keys[i + 1]:
            v1, v2 = keys[i], keys[i + 1]
            f1, f2 = ATRITO_LONGITUDINAL[v1], ATRITO_LONGITUDINAL[v2]
            return f1 + (f2 - f1) * (v - v1) / (v2 - v1)
    return ATRITO_LONGITUDINAL[keys[-1]]


@dataclass
class DVPResultado:
    """Resultado do cálculo de DVP com rastreabilidade."""
    dvp_total: float
    d_reacao: float
    d_frenagem: float
    velocidade_kmh: float
    tempo_reacao_s: float
    coef_atrito: float
    gradiente: float
    metodo: str
    fonte: str
    observacoes: str = ""


def calcular_dvp_analitico(
    velocidade_kmh: float,
    tempo_reacao_s: float = 2.5,  # Referência DNIT IPR 718
    coef_atrito: Optional[float] = None,  # None = usa tabela por velocidade
    gradiente: float = 0.0,  # decimal; + aclive (ajuda frenagem), - declive (prejudica)
    usar_tabela_atrito: bool = True
) -> DVPResultado:
    """Calcula DVP pelo método analítico (DNIT/ABNT).
    
    Fórmula:
      d_reacao = 0.278 * V * t_r
      d_frenagem = V^2 / (254 * (f ± G))
      DVP = d_reacao + d_frenagem
    
    Convenção de greide:
      - gradiente > 0 (aclive) → aumenta atrito efetivo → reduz d_frenagem
      - gradiente < 0 (declive) → reduz atrito efetivo → aumenta d_frenagem
      - f_efetivo = f + gradiente (com sinal)
    """
    V = velocidade_kmh
    
    # Coeficiente de atrito
    if coef_atrito is None and usar_tabela_atrito:
        f = atrito_longitudinal(V)
        fonte_atrito = "tabela DNIT por velocidade"
    elif coef_atrito is not None:
        f = coef_atrito
        fonte_atrito = "informado pelo usuário"
    else:
        f = 0.35  # fallback conservador
        fonte_atrito = "fallback conservador"
    
    # Atrito efetivo com greide (convenção: aclive positivo ajuda frenagem)
    f_efetivo = f + gradiente
    if f_efetivo <= 0.01:
        f_efetivo = 0.01
    
    # Cálculos
    d_reacao = 0.278 * V * tempo_reacao_s
    d_frenagem = (V * V) / (254.0 * f_efetivo)
    dvp_total = d_reacao + d_frenagem
    
    return DVPResultado(
        dvp_total=dvp_total,
        d_reacao=d_reacao,
        d_frenagem=d_frenagem,
        velocidade_kmh=V,
        tempo_reacao_s=tempo_reacao_s,
        coef_atrito=f,
        gradiente=gradiente,
        metodo="analítico DNIT/ABNT (d_r = 0.278*V*t_r; d_f = V²/(254*(f±G)))",
        fonte=f"t_r={tempo_reacao_s}s (DNIT IPR 718); f={f:.3f} ({fonte_atrito}); G={gradiente:.3f}",
        observacoes="Atrito efetivo f+G; aclive (+G) reduz DVP, declive (-G) aumenta DVP."
    )


def dvp_tabela_referencia(velocidade_kmh: int) -> Optional[int]:
    """Consulta DVP de tabela de referência (ex.: DNIT IPR 718, HCM).
    Retorna None se não houver valor tabelado para a velocidade.
    Implementação futura: carregar de arquivo de configuração normativa.
    """
    # Placeholder - a ser implementado com tabela oficial selecionada
    return None


# ============================================================
# 4. CAPACIDADE E NÍVEL DE SERVIÇO (LOS) — DNIT IPR 723 + HCM
# ============================================================

class TipoInfraestrutura(Enum):
    RODOVIA_PISTA_SIMPLES = "rodovia_pista_simples"
    RODOVIA_MULTIPLAS_FAIXAS = "rodovia_multiplas_faixas"
    AUTOESTRADA = "autoestrada"
    INTERSECAO_SEMAFORIZADA = "intersecao_semaforizada"
    INTERSECAO_NAO_SEMAFORIZADA = "intersecao_nao_semaforizada"


class NivelServico(Enum):
    A = "A"
    B = "B"
    C = "C"
    D = "D"
    E = "E"
    F = "F"


@dataclass
class ResultadoLOS:
    los: NivelServico
    indicador_principal: str  # ex.: "densidade", "atraso", "% tempo seguindo"
    valor_indicador: float
    v_c_ratio: Optional[float] = None
    velocidade_media_kmh: Optional[float] = None
    densidade_veic_km_faixa: Optional[float] = None
    atraso_medio_s_veic: Optional[float] = None
    fluxo_veic_h: Optional[float] = None
    capacidade_veic_h: Optional[float] = None
    descricao: str = ""
    procedimento: str = ""
    edicao_hcm: str = ""
    parametros: Dict[str, Any] = field(default_factory=dict)


def capacidade_faixa_basica(
    largura_faixa_m: float = 3.5,
    tipo_terreno: str = "plano",  # plano, ondulado, montanhoso
    percentual_pesados: float = 0.10,
    faixa_exclusiva: bool = False,
    velocidade_livre_kmh: float = 80.0,
    hcm_edicao: str = "HCM 2010/2016"
) -> float:
    """Capacidade base por faixa (veic/h/faixa) conforme HCM/DNIT.
    Ajustes: largura, terreno, pesados.
    """
    # Capacidade base ideal (veic/h/faixa)
    if faixa_exclusiva:
        c_base = 2400
    else:
        c_base = 2200
    
    # Ajuste por largura de faixa (f_w)
    f_w = min(1.0, largura_faixa_m / 3.6)
    
    # Ajuste por terreno (f_T)
    if tipo_terreno == "plano":
        f_T = 1.00
    elif tipo_terreno == "ondulado":
        f_T = 0.93
    elif tipo_terreno == "montanhoso":
        f_T = 0.80
    else:
        f_T = 1.00
    
    # Ajuste por veículos pesados (f_HV)
    # Fator de equivalência: caminhões/ônibus ≈ 2.0 veic de passeio em terreno plano
    E_T = 2.0 if tipo_terreno == "plano" else (3.0 if tipo_terreno == "ondulado" else 4.0)
    f_HV = 1.0 / (1.0 + percentual_pesados * (E_T - 1.0))
    
    # Ajuste por velocidade de fluxo livre (f_FFS) - simplificado
    # HCM usa tabela; aqui aproximação linear
    if velocidade_livre_kmh >= 110:
        f_FFS = 1.00
    elif velocidade_livre_kmh >= 90:
        f_FFS = 0.97
    elif velocidade_livre_kmh >= 70:
        f_FFS = 0.91
    else:
        f_FFS = 0.85
    
    return c_base * f_w * f_T * f_HV * f_FFS


def calcular_los_rodovia_pista_simples(
    fluxo_veic_h: float,  # fluxo total nos dois sentidos
    fluxo_direcao_principal_veic_h: float,
    n_faixas: int = 1,
    largura_faixa_m: float = 3.5,
    largura_acostamento_m: float = 1.5,
    velocidade_livre_kmh: float = 80.0,
    percentual_pesados: float = 0.10,
    tipo_terreno: str = "plano",
    distribuicao_direcional: float = 0.60,  # fluxo na direção principal
    hcm_edicao: str = "HCM 2010/2016"
) -> ResultadoLOS:
    """LOS para rodovia de pista simples (dois sentidos).
    Indicador principal: % tempo seguindo (PTSF) e velocidade média de viagem.
    Procedimento: HCM Capítulo 15 (Two-Lane Highways).
    """
    # Capacidade total (dois sentidos)
    cap_faixa = capacidade_faixa_basica(
        largura_faixa_m, tipo_terreno, percentual_pesados, False, velocidade_livre_kmh, hcm_edicao
    )
    capacidade_total = cap_faixa * n_faixas * 2  # dois sentidos
    
    # V/C ratio
    v_c = fluxo_veic_h / capacidade_total if capacidade_total > 0 else 1.0
    
    # Estimativa de velocidade média (simplificada HCM)
    if fluxo_veic_h == 0:
        v_media = velocidade_livre_kmh
    else:
        # HCM 2010 Eq 15-5 aproximada
        v_media = velocidade_livre_kmh * (1 - 0.0004 * (fluxo_veic_h / n_faixas))
    
    # % Tempo Seguindo (PTSF) - aproximação
    # HCM usa fórmula complexa com fatores de direção, ultrapassagem, etc.
    # Aqui: aproximação baseada em V/C e fluxo direção principal
    ptsf_base = min(100, v_c * 100 + 20 * (distribuicao_direcional - 0.5) * 100)
    ptsf = max(0, min(100, ptsf_base))
    
    # Classificação LOS por PTSF (HCM 2010 Tabela 15-3)
    if ptsf <= 35:
        los = NivelServico.A
    elif ptsf <= 50:
        los = NivelServico.B
    elif ptsf <= 65:
        los = NivelServico.C
    elif ptsf <= 80:
        los = NivelServico.D
    elif ptsf <= 95:
        los = NivelServico.E
    else:
        los = NivelServico.F
    
    descricoes = {
        NivelServico.A: "Fluxo livre - ultrapassagens fáceis",
        NivelServico.B: "Fluxo estável - pequenas restrições à ultrapassagem",
        NivelServico.C: "Fluxo estável - restrições moderadas à ultrapassagem",
        NivelServico.D: "Operação instável - restrições significativas",
        NivelServico.E: "Próximo da capacidade - ultrapassagens virtualmente impossíveis",
        NivelServico.F: "Fluxo forçado - congestionamento",
    }
    
    return ResultadoLOS(
        los=los,
        indicador_principal="% tempo seguindo (PTSF)",
        valor_indicador=ptsf,
        v_c_ratio=v_c,
        velocidade_media_kmh=v_media,
        fluxo_veic_h=fluxo_veic_h,
        capacidade_veic_h=capacidade_total,
        descricao=descricoes[los],
        procedimento=f"HCM Capítulo 15 (Two-Lane Highways) - {hcm_edicao}",
        edicao_hcm=hcm_edicao,
        parametros={
            "n_faixas_por_sentido": n_faixas,
            "largura_faixa_m": largura_faixa_m,
            "largura_acostamento_m": largura_acostamento_m,
            "velocidade_livre_kmh": velocidade_livre_kmh,
            "percentual_pesados": percentual_pesados,
            "tipo_terreno": tipo_terreno,
            "distribuicao_direcional": distribuicao_direcional,
        }
    )


def calcular_los_rodovia_multiplas_faixas(
    fluxo_veic_h: float,  # fluxo por sentido
    n_faixas: int,
    largura_faixa_m: float = 3.5,
    largura_acostamento_direito_m: float = 2.5,
    largura_acostamento_esquerdo_m: float = 1.0,
    velocidade_livre_kmh: float = 100.0,
    percentual_pesados: float = 0.10,
    tipo_terreno: str = "plano",
    hcm_edicao: str = "HCM 2010/2016"
) -> ResultadoLOS:
    """LOS para rodovia de múltiplas faixas (por sentido).
    Indicador principal: densidade (veic/km/faixa).
    Procedimento: HCM Capítulo 12 (Multilane Highways).
    """
    cap_faixa = capacidade_faixa_basica(
        largura_faixa_m, tipo_terreno, percentual_pesados, False, velocidade_livre_kmh, hcm_edicao
    )
    capacidade_total = cap_faixa * n_faixas
    
    v_c = fluxo_veic_h / capacidade_total if capacidade_total > 0 else 1.0
    
    # Densidade = fluxo / velocidade
    if fluxo_veic_h == 0:
        v_media = velocidade_livre_kmh
        densidade = 0.0
    else:
        # HCM: velocidade diminui com densidade
        # Aproximação: v = FFS * (1 - densidade/densidade_jam)
        # Iteração simplificada
        densidade = fluxo_veic_h / velocidade_livre_kmh
        for _ in range(5):
            v_media = velocidade_livre_kmh * (1 - densidade / 140.0)  # densidade jam ≈ 140 veic/km/faixa
            if v_media < 0:
                v_media = 0
            densidade = fluxo_veic_h / v_media if v_media > 0 else 140.0
    
    # LOS por densidade (HCM 2010 Tabela 12-5)
    if densidade <= 11:
        los = NivelServico.A
    elif densidade <= 18:
        los = NivelServico.B
    elif densidade <= 26:
        los = NivelServico.C
    elif densidade <= 35:
        los = NivelServico.D
    elif densidade <= 45:
        los = NivelServico.E
    else:
        los = NivelServico.F
    
    descricoes = {
        NivelServico.A: "Fluxo livre - manobras sem restrição",
        NivelServico.B: "Fluxo razoavelmente livre - pequenas restrições",
        NivelServico.C: "Fluxo estável - restrições moderadas",
        NivelServico.D: "Fluxo instável - restrições significativas",
        NivelServico.E: "Capacidade - fluxo no limite",
        NivelServico.F: "Forçado - congestionamento",
    }
    
    return ResultadoLOS(
        los=los,
        indicador_principal="densidade (veic/km/faixa)",
        valor_indicador=densidade,
        v_c_ratio=v_c,
        velocidade_media_kmh=v_media,
        densidade_veic_km_faixa=densidade,
        fluxo_veic_h=fluxo_veic_h,
        capacidade_veic_h=capacidade_total,
        descricao=descricoes[los],
        procedimento=f"HCM Capítulo 12 (Multilane Highways) - {hcm_edicao}",
        edicao_hcm=hcm_edicao,
        parametros={
            "n_faixas": n_faixas,
            "largura_faixa_m": largura_faixa_m,
            "largura_acostamento_direito_m": largura_acostamento_direito_m,
            "largura_acostamento_esquerdo_m": largura_acostamento_esquerdo_m,
            "velocidade_livre_kmh": velocidade_livre_kmh,
            "percentual_pesados": percentual_pesados,
            "tipo_terreno": tipo_terreno,
        }
    )


def calcular_los_autoestrada(
    fluxo_veic_h: float,
    n_faixas: int,
    largura_faixa_m: float = 3.6,
    velocidade_livre_kmh: float = 110.0,
    percentual_pesados: float = 0.12,
    hcm_edicao: str = "HCM 2010/2016"
) -> ResultadoLOS:
    """LOS para autoestrada (freeway).
    Indicador principal: densidade (veic/km/faixa).
    Procedimento: HCM Capítulo 10 (Freeways).
    """
    # Autoestrada: capacidade base mais alta
    cap_faixa = 2400  # veic/h/faixa ideal
    f_w = min(1.0, largura_faixa_m / 3.6)
    E_T = 2.0
    f_HV = 1.0 / (1.0 + percentual_pesados * (E_T - 1.0))
    capacidade_total = cap_faixa * n_faixas * f_w * f_HV
    
    v_c = fluxo_veic_h / capacidade_total if capacidade_total > 0 else 1.0
    
    if fluxo_veic_h == 0:
        v_media = velocidade_livre_kmh
        densidade = 0.0
    else:
        densidade = fluxo_veic_h / velocidade_livre_kmh
        for _ in range(5):
            v_media = velocidade_livre_kmh * (1 - densidade / 140.0)
            if v_media < 0:
                v_media = 0
            densidade = fluxo_veic_h / v_media if v_media > 0 else 140.0
    
    # HCM 2010 Tabela 10-1 (densidade para FFS 110 km/h ≈ 68 mph)
    if densidade <= 11:
        los = NivelServico.A
    elif densidade <= 18:
        los = NivelServico.B
    elif densidade <= 26:
        los = NivelServico.C
    elif densidade <= 35:
        los = NivelServico.D
    elif densidade <= 45:
        los = NivelServico.E
    else:
        los = NivelServico.F
    
    descricoes = {
        NivelServico.A: "Fluxo livre",
        NivelServico.B: "Fluxo razoavelmente livre",
        NivelServico.C: "Fluxo estável",
        NivelServico.D: "Fluxo instável",
        NivelServico.E: "Capacidade",
        NivelServico.F: "Congestionamento",
    }
    
    return ResultadoLOS(
        los=los,
        indicador_principal="densidade (veic/km/faixa)",
        valor_indicador=densidade,
        v_c_ratio=v_c,
        velocidade_media_kmh=v_media,
        densidade_veic_km_faixa=densidade,
        fluxo_veic_h=fluxo_veic_h,
        capacidade_veic_h=capacidade_total,
        descricao=descricoes[los],
        procedimento=f"HCM Capítulo 10 (Freeways) - {hcm_edicao}",
        edicao_hcm=hcm_edicao,
        parametros={
            "n_faixas": n_faixas,
            "largura_faixa_m": largura_faixa_m,
            "velocidade_livre_kmh": velocidade_livre_kmh,
            "percentual_pesados": percentual_pesados,
        }
    )


def calcular_los_intersecao_semaforizada(
    fluxos_movimento: Dict[str, float],  # {movimento: fluxo veic/h}
    saturacoes_movimento: Dict[str, float],  # {movimento: saturação veic/h}
    tempos_perdidos_fase: float = 4.0,  # s por fase (amarelo + all-red)
    tempo_ciclo_desejado: float = 120.0,
    min_verde_s: float = 7.0,
    hcm_edicao: str = "HCM 2010/2016"
) -> Tuple[Dict[str, ResultadoLOS], Dict[str, Any]]:
    """LOS para interseção semaforizada.
    Indicador principal: atraso de controle por movimento (s/veic).
    Procedimento: HCM Capítulo 18 (Signalized Intersections) - método Webster aproximado.
    Retorna (resultados_por_movimento, info_ciclo).
    """
    # Cálculo do ciclo ótimo (Webster)
    y_total = sum(
        fluxos_movimento[m] / saturacoes_movimento[m]
        for m in fluxos_movimento
        if saturacoes_movimento.get(m, 0) > 0
    )
    
    n_fases = len(fluxos_movimento)
    L = n_fases * tempos_perdidos_fase
    
    if y_total < 0.95:
        C_opt = (1.5 * L + 5) / (1.0 - y_total)
    else:
        C_opt = tempo_ciclo_desejado
    
    C_opt = max(min(C_opt, 180), 60)
    
    # Tempo efetivo verde
    g_total = C_opt - L
    
    resultados = {}
    for mov, fluxo in fluxos_movimento.items():
        sat = saturacoes_movimento.get(mov, 1800)
        if sat <= 0:
            continue
        y = fluxo / sat
        verde = max(min_verde_s, (y / y_total) * g_total) if y_total > 0 else min_verde_s
        
        # Atraso de controle (HCM 2010 Eq 18-45 aproximado - Webster uniforme)
        if fluxo < sat:
            d1 = 0.5 * C_opt * (1 - verde / C_opt) ** 2 / (1 - y)
        else:
            d1 = float('inf')
        
        # Atraso incremental (simplificado)
        X = fluxo / sat
        if X > 1.0:
            d2 = 900 * (X - 1) + 100  # simplificado
        else:
            d2 = 0
        
        atraso = d1 + d2
        
        # LOS por atraso (HCM 2010 Tabela 18-4)
        if atraso <= 10:
            los = NivelServico.A
        elif atraso <= 20:
            los = NivelServico.B
        elif atraso <= 35:
            los = NivelServico.C
        elif atraso <= 55:
            los = NivelServico.D
        elif atraso <= 80:
            los = NivelServico.E
        else:
            los = NivelServico.F
        
        resultados[mov] = ResultadoLOS(
            los=los,
            indicador_principal="atraso de controle (s/veic)",
            valor_indicador=atraso,
            v_c_ratio=X,
            atraso_medio_s_veic=atraso,
            fluxo_veic_h=fluxo,
            capacidade_veic_h=sat,
            descricao=f"LOS {los.value} - atraso {atraso:.0f}s",
            procedimento=f"HCM Capítulo 18 (Signalized Intersections) - {hcm_edicao}",
            edicao_hcm=hcm_edicao,
            parametros={
                "verde_s": verde,
                "ciclo_s": C_opt,
                "y": y,
            }
        )
    
    info_ciclo = {
        "tempo_ciclo_s": C_opt,
        "n_fases": n_fases,
        "tempo_perdido_total_s": L,
        "y_total": y_total,
        "tempo_efetivo_verde_s": g_total,
    }
    
    return resultados, info_ciclo


def calcular_los_intersecao_nao_semaforizada(
    fluxo_movimento_veic_h: float,
    capacidade_movimento_veic_h: float,
    hcm_edicao: str = "HCM 2010/2016"
) -> ResultadoLOS:
    """LOS para movimento em interseção não semaforizada (TWSC/AWSC).
    Indicador principal: atraso de controle (s/veic).
    Procedimento: HCM Capítulo 19/20.
    """
    if capacidade_movimento_veic_h <= 0:
        return ResultadoLOS(
            los=NivelServico.F,
            indicador_principal="atraso de controle (s/veic)",
            valor_indicador=float('inf'),
            v_c_ratio=float('inf'),
            atraso_medio_s_veic=float('inf'),
            fluxo_veic_h=fluxo_movimento_veic_h,
            capacidade_veic_h=capacidade_movimento_veic_h,
            descricao="Capacidade zero ou inválida",
            procedimento=f"HCM Capítulo 19/20 - {hcm_edicao}",
            edicao_hcm=hcm_edicao,
        )
    
    v_c = fluxo_movimento_veic_h / capacidade_movimento_veic_h
    
    # Atraso simplificado (HCM TWSC Eq 19-1 aproximado)
    if v_c < 1.0:
        atraso = 3600 / capacidade_movimento_veic_h * (v_c / (1 - v_c))
    else:
        atraso = float('inf')
    
    # LOS por atraso (HCM Tabela 19-1/20-2)
    if atraso <= 10:
        los = NivelServico.A
    elif atraso <= 15:
        los = NivelServico.B
    elif atraso <= 25:
        los = NivelServico.C
    elif atraso <= 35:
        los = NivelServico.D
    elif atraso <= 50:
        los = NivelServico.E
    else:
        los = NivelServico.F
    
    return ResultadoLOS(
        los=los,
        indicador_principal="atraso de controle (s/veic)",
        valor_indicador=atraso,
        v_c_ratio=v_c,
        atraso_medio_s_veic=atraso,
        fluxo_veic_h=fluxo_movimento_veic_h,
        capacidade_veic_h=capacidade_movimento_veic_h,
        descricao=f"LOS {los.value} - atraso {atraso:.1f}s",
        procedimento=f"HCM Capítulo 19/20 (Unsignalized) - {hcm_edicao}",
        edicao_hcm=hcm_edicao,
    )


# ============================================================
# 5. VEÍCULOS DE PROJETO — DNIT IPR 718 (Swept Path)
# ============================================================

class CategoriaVeiculoDNIT(Enum):
    VP = "VP"           # Veículo de Passeio
    CO = "CO"           # Caminhão
    O  = "O"            # Ônibus
    SR = "SR"           # Semirreboque
    RE = "RE"           # Reboque (caminhão + reboque)


@dataclass
class VeiculoProjetoDNIT:
    """Veículo de projeto conforme DNIT IPR 718 (2ª ed., 2005).
    Campos None = geometria cinemática a completar (figuras, fabricante, levantamento).
    """
    codigo: CategoriaVeiculoDNIT
    descricao: str
    comprimento_total_m: float
    largura_m: float
    raio_externo_minimo_m: float  # roda externa dianteira
    raio_interno_minimo_m: float  # roda interna traseira
    entre_eixos_m: Optional[float] = None
    balanco_dianteiro_m: Optional[float] = None
    balanco_traseiro_m: Optional[float] = None
    angulo_esterco_maximo_graus: Optional[float] = None
    posicoes_eixos_m: Optional[List[float]] = None  # distâncias do eixo dianteiro
    fonte: str = "DNIT IPR 718"
    edicao: str = "2ª edição, 2005"
    status_validacao: str = "parcial"
    observacoes: str = ""


# Biblioteca-base DNIT (valores da tabela oficial)
VEICULOS_DNIT: Dict[CategoriaVeiculoDNIT, VeiculoProjetoDNIT] = {
    CategoriaVeiculoDNIT.VP: VeiculoProjetoDNIT(
        codigo=CategoriaVeiculoDNIT.VP,
        descricao="Veículo de Passeio",
        comprimento_total_m=5.80,
        largura_m=2.10,
        raio_externo_minimo_m=7.30,
        raio_interno_minimo_m=4.70,
        observacoes="Geometria cinemática a completar pelas figuras do IPR 718."
    ),
    CategoriaVeiculoDNIT.CO: VeiculoProjetoDNIT(
        codigo=CategoriaVeiculoDNIT.CO,
        descricao="Caminhão Convencional",
        comprimento_total_m=9.10,
        largura_m=2.60,
        raio_externo_minimo_m=12.80,
        raio_interno_minimo_m=8.70,
        observacoes="Geometria cinemática a completar pelas figuras do IPR 718."
    ),
    CategoriaVeiculoDNIT.O: VeiculoProjetoDNIT(
        codigo=CategoriaVeiculoDNIT.O,
        descricao="Ônibus",
        comprimento_total_m=12.20,
        largura_m=2.60,
        raio_externo_minimo_m=12.80,
        raio_interno_minimo_m=7.10,
        observacoes="Geometria cinemática a completar pelas figuras do IPR 718."
    ),
    CategoriaVeiculoDNIT.SR: VeiculoProjetoDNIT(
        codigo=CategoriaVeiculoDNIT.SR,
        descricao="Semirreboque (Trator + Semirreboque)",
        comprimento_total_m=16.80,
        largura_m=2.60,
        raio_externo_minimo_m=13.70,
        raio_interno_minimo_m=6.00,
        observacoes="Geometria cinemática a completar pelas figuras do IPR 718."
    ),
    CategoriaVeiculoDNIT.RE: VeiculoProjetoDNIT(
        codigo=CategoriaVeiculoDNIT.RE,
        descricao="Caminhão + Reboque (Caminhão + Reboque)",
        comprimento_total_m=19.80,
        largura_m=2.60,
        raio_externo_minimo_m=13.70,
        raio_interno_minimo_m=6.90,
        observacoes="Geometria cinemática a completar pelas figuras do IPR 718."
    ),
}


# Veículos especiais (nível 2) - geometria individual necessária
VEICULOS_ESPECIAIS: Dict[str, Dict[str, Any]] = {
    "O-14": {
        "descricao": "Ônibus articulado 14m",
        "comprimento_total_m": 14.0,
        "largura_m": 2.60,
        "status_validacao": "pendente",
        "observacoes": "Validar geometria completa (entre-eixos, articulação, raios) com fabricante."
    },
    "O-18": {
        "descricao": "Ônibus articulado 18m",
        "comprimento_total_m": 18.0,
        "largura_m": 2.60,
        "status_validacao": "pendente",
        "observacoes": "Validar geometria completa com fabricante."
    },
    "C-30": {
        "descricao": "Caminhão 30t (configuração específica)",
        "comprimento_total_m": 12.0,
        "largura_m": 2.60,
        "status_validacao": "pendente",
        "observacoes": "Identificar configuração real (truck, trator, etc.)."
    },
    "BITREM": {
        "descricao": "Bitrem (9 eixos)",
        "comprimento_total_m": 19.0,
        "largura_m": 2.60,
        "status_validacao": "pendente",
        "observacoes": "Geometria de articulação específica necessária."
    },
    "RODOTREM": {
        "descricao": "Rodotrem (9 eixos)",
        "comprimento_total_m": 25.0,
        "largura_m": 2.60,
        "status_validacao": "pendente",
        "observacoes": "Geometria de articulação específica necessária."
    },
    "ONIBUS_URBANO": {
        "descricao": "Ônibus urbano padrão",
        "comprimento_total_m": 12.0,
        "largura_m": 2.55,
        "status_validacao": "pendente",
        "observacoes": "Validar configuração real (padrão urbano brasileiro)."
    },
}


@dataclass
class PontoTrajetoria:
    """Ponto da trajetória do veículo (centro do eixo traseiro)."""
    x: float
    y: float
    angulo: float  # radianos, orientação do veículo
    tempo: float = 0.0


@dataclass
class TrajetoriaVeiculo:
    """Trajetória completa do veículo (swept path)."""
    veiculo_codigo: str
    veiculo_descricao: str
    pontos: List[PontoTrajetoria]
    envelope: List[Tuple[float, float]]  # polígono do envelope varrido
    tempo_total: float = 0.0
    velocidade_media_kmh: float = 0.0
    avisos: List[str] = field(default_factory=list)


def _interpolar_caminho(caminho: List[Tuple[float, float]], passo_m: float = 0.5) -> List[Tuple[float, float]]:
    """Interpola o caminho com pontos espaçados regularmente."""
    if len(caminho) < 2:
        return caminho
    out = [caminho[0]]
    for i in range(len(caminho) - 1):
        p1 = caminho[i]
        p2 = caminho[i + 1]
        seg = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
        if seg < 1e-9:
            continue
        n = max(1, int(seg / passo_m))
        for j in range(1, n + 1):
            t = j / n
            x = p1[0] + (p2[0] - p1[0]) * t
            y = p1[1] + (p2[1] - p1[1]) * t
            out.append((x, y))
    return out


def _angulo_segmento(p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
    return math.atan2(p2[1] - p1[1], p2[0] - p1[0])


def _raio_curvatura_3pontos(p1, p2, p3) -> float:
    x1, y1 = p1; x2, y2 = p2; x3, y3 = p3
    area = abs((x1*(y2-y3) + x2*(y3-y1) + x3*(y1-y2)) / 2.0)
    if area < 1e-10:
        return float('inf')
    a = math.hypot(x2-x3, y2-y3)
    b = math.hypot(x1-x3, y1-y3)
    c = math.hypot(x1-x2, y1-y2)
    return (a * b * c) / (4.0 * area)


def calcular_trajetoria_ackermann(
    veiculo: VeiculoProjetoDNIT,
    caminho: List[Tuple[float, float]],
    velocidade_kmh: float = 20.0,  # velocidade baixa para manobra
    passo_tempo: float = 0.1
) -> TrajetoriaVeiculo:
    """Calcula trajetória do veículo usando modelo de Ackermann simplificado.
    
    Requer geometria cinemática completa (entre-eixos, balanços, articulação).
    Se campos estiverem None, usa aproximação baseada nos raios mínimos tabelados.
    """
    avisos = []
    
    # Verifica geometria necessária
    if veiculo.entre_eixos_m is None:
        avisos.append(f"{veiculo.codigo.value}: entre_eixos_m não informado; usando raio mínimo tabelado como aproximação.")
        L = veiculo.raio_externo_minimo_m * 0.5  # estimativa grosseira
    else:
        L = veiculo.entre_eixos_m
    
    if veiculo.angulo_esterco_maximo_graus is None:
        avisos.append(f"{veiculo.codigo.value}: angulo_esterco_maximo não informado; usando 35°.")
        delta_max = math.radians(35.0)
    else:
        delta_max = math.radians(veiculo.angulo_esterco_maximo_graus)
    
    caminho_interp = _interpolar_caminho(caminho, passo_m=0.5)
    pontos = []
    
    for i in range(len(caminho_interp) - 1):
        p1 = caminho_interp[i]
        p2 = caminho_interp[i + 1]
        
        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]
        seg = math.hypot(dx, dy)
        if seg < 1e-9:
            continue
        
        ang_seg = math.atan2(dy, dx)
        
        # Calcula raio de curvatura local (3 pontos)
        if i < len(caminho_interp) - 2:
            p3 = caminho_interp[i + 2]
            r = _raio_curvatura_3pontos(p1, p2, p3)
            if r > 0 and r != float('inf'):
                delta = L / r
                delta = max(-delta_max, min(delta_max, delta))
            else:
                delta = 0.0
        else:
            delta = 0.0
        
        # Posição do centro do eixo traseiro
        # Modelo simplificado: segue o caminho com orientação do segmento
        pontos.append(PontoTrajetoria(
            x=p1[0], y=p1[1], angulo=ang_seg,
            tempo=i * passo_tempo
        ))
    
    # Último ponto
    if caminho_interp:
        p = caminho_interp[-1]
        if len(pontos) > 0:
            ang = pontos[-1].angulo
        else:
            ang = _angulo_segmento(caminho_interp[-2], p) if len(caminho_interp) > 1 else 0
        pontos.append(PontoTrajetoria(x=p[0], y=p[1], angulo=ang, tempo=len(pontos) * passo_tempo))
    
    # Envelope varrido (aproximação: retângulo do veículo em cada posição)
    envelope_pontos = []
    W = veiculo.largura_m
    C = veiculo.comprimento_total_m
    
    for pt in pontos:
        cos_a = math.cos(pt.angulo)
        sin_a = math.sin(pt.angulo)
        # 4 cantos do veículo (centro no eixo traseiro)
        cantos = [
            (0, -W/2),      # traseiro esquerdo
            (C, -W/2),      # frontal esquerdo
            (C, W/2),       # frontal direito
            (0, W/2),       # traseiro direito
        ]
        for dx, dy in cantos:
            x_c = pt.x + dx * cos_a - dy * sin_a
            y_c = pt.y + dx * sin_a + dy * cos_a
            envelope_pontos.append((x_c, y_c))
    
    # Convex hull simples (Graham scan) para envelope
    envelope = _convex_hull(envelope_pontos) if len(envelope_pontos) >= 3 else envelope_pontos
    
    return TrajetoriaVeiculo(
        veiculo_codigo=veiculo.codigo.value,
        veiculo_descricao=veiculo.descricao,
        pontos=pontos,
        envelope=envelope,
        tempo_total=len(pontos) * passo_tempo,
        velocidade_media_kmh=velocidade_kmh,
        avisos=avisos
    )


def _convex_hull(pontos: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
    """Convex hull (Graham scan) - retorna vértices em sentido anti-horário."""
    if len(pontos) <= 1:
        return pontos
    
    # Remove duplicatas
    pts = sorted(set(pontos))
    if len(pts) <= 1:
        return pts
    
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    
    # Lower hull
    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    
    # Upper hull
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    
    # Concatena (remove último de cada porque é o primeiro do outro)
    return lower[:-1] + upper[:-1]


def verificar_interferencia_swept(
    envelope: List[Tuple[float, float]],
    obstaculos: List[List[Tuple[float, float]]]  # lista de polígonos
) -> List[Dict[str, Any]]:
    """Verifica interferência do envelope varrido com obstáculos (polígonos).
    Retorna lista de conflitos.
    """
    from shapely.geometry import Polygon
    try:
        env_poly = Polygon(envelope)
        if not env_poly.is_valid:
            env_poly = env_poly.buffer(0)
    except Exception:
        return [{"erro": "Falha ao criar polígono do envelope"}]
    
    conflitos = []
    for i, obs in enumerate(obstaculos):
        try:
            obs_poly = Polygon(obs)
            if not obs_poly.is_valid:
                obs_poly = obs_poly.buffer(0)
            if env_poly.intersects(obs_poly):
                inter = env_poly.intersection(obs_poly)
                conflitos.append({
                    "obstaculo_idx": i,
                    "area_interferencia_m2": inter.area,
                    "tipo": "interferencia"
                })
        except Exception:
            conflitos.append({"obstaculo_idx": i, "erro": "geometria inválida"})
    return conflitos


# ============================================================
# 6. SEMÁFORO — CONTRAN Vol. IV / DNIT
# ============================================================

@dataclass
class FaseSemaforo:
    nome: str
    movimentos: List[str]
    duracao_min_s: float
    duracao_max_s: float = 0.0
    amarelo_s: float = 3.0
    vermelho_todos_s: float = 2.0  # all-red


@dataclass
class CicloSemaforico:
    fases: List[FaseSemaforo]
    tempo_ciclo_s: float
    offset_s: float = 0.0
    
    @property
    def duracao_total_minima_s(self) -> float:
        total = 0.0
        for f in self.fases:
            total += f.duracao_min_s + f.amarelo_s + f.vermelho_todos_s
        return total
    
    def validar(self) -> List[str]:
        erros = []
        if self.tempo_ciclo_s < self.duracao_total_minima_s:
            erros.append(
                f"Tempo de ciclo ({self.tempo_ciclo_s:.0f}s) menor que soma das fases "
                f"({self.duracao_total_minima_s:.0f}s)"
            )
        for f in self.fases:
            if f.duracao_min_s <= 0:
                erros.append(f"Fase {f.nome}: duração mínima deve ser > 0")
            if f.amarelo_s < 3.0:
                erros.append(f"Fase {f.nome}: tempo amarelo deve ser ≥ 3s (CONTRAN)")
            if f.vermelho_todos_s < 2.0:
                erros.append(f"Fase {f.nome}: all-red deve ser ≥ 2s")
        return erros


def calcular_tempos_semaforo_webster(
    fluxos: Dict[str, float],           # {movimento: fluxo_veic/h}
    saturacoes: Dict[str, float],       # {movimento: saturação_veic/h}
    tempo_ciclo_desejado: float = 120.0,
    tempo_perdido_fase_s: float = 4.0,  # amarelo + all-red por fase
    min_verde_s: float = 7.0,
    hcm_edicao: str = "HCM 2010/2016"
) -> CicloSemaforico:
    """Calcula tempos de semáforo pelo método de Webster (aproximado HCM).
    CONTRAN Vol. IV: amarelo ≥ 3s, all-red ≥ 2s, verde mínimo ≥ 7s.
    """
    y_total = sum(
        fluxos[m] / saturacoes[m]
        for m in fluxos
        if saturacoes.get(m, 0) > 0
    )
    
    n_fases = len(fluxos)
    L = n_fases * tempo_perdido_fase_s
    
    if y_total < 0.95:
        C_opt = (1.5 * L + 5) / (1.0 - y_total)
    else:
        C_opt = tempo_ciclo_desejado
    
    C_opt = max(min(C_opt, 180), 60)
    
    g_total = C_opt - L
    
    fases = []
    for mov, fluxo in fluxos.items():
        sat = saturacoes.get(mov, 1800)
        if sat <= 0:
            continue
        y = fluxo / sat
        verde = max(min_verde_s, (y / y_total) * g_total) if y_total > 0 else min_verde_s
        
        fases.append(FaseSemaforo(
            nome=mov,
            movimentos=[mov],
            duracao_min_s=verde,
            amarelo_s=3.0,
            vermelho_todos_s=2.0
        ))
    
    return CicloSemaforico(fases=fases, tempo_ciclo_s=C_opt)


def verificar_visibilidade_semaforo(
    pos_semaforo: Tuple[float, float],
    pos_observador: Tuple[float, float],
    obstaculos: List[List[Tuple[float, float]]],
    altura_olhos_m: float = 1.2,
    altura_semaforo_m: float = 3.0,
    distancia_min_m: float = 30.0,
    distancia_max_m: float = 150.0
) -> Tuple[bool, str]:
    """Verifica visibilidade do semáforo (CONTRAN Vol. IV)."""
    dx = pos_semaforo[0] - pos_observador[0]
    dy = pos_semaforo[1] - pos_observador[1]
    dist = math.hypot(dx, dy)
    
    if dist < distancia_min_m:
        return False, f"Muito próximo: {dist:.1f}m < {distancia_min_m}m"
    if dist > distancia_max_m:
        return False, f"Muito distante: {dist:.1f}m > {distancia_max_m}m"
    
    # Verifica obstáculos (linha de visão)
    from shapely.geometry import LineString, Polygon
    linha_visao = LineString([pos_observador, pos_semaforo])
    for i, obs in enumerate(obstaculos):
        try:
            poly = Polygon(obs)
            if linha_visao.intersects(poly):
                return False, f"Obstruído por obstáculo {i}"
        except Exception:
            pass
    
    # Ângulo vertical
    delta_h = altura_semaforo_m - altura_olhos_m
    ang_vert = math.degrees(math.atan2(delta_h, dist))
    
    if ang_vert > 15:
        return False, f"Ângulo vertical muito alto: {ang_vert:.1f}° (> 15°)"
    
    return True, f"Visível a {dist:.1f}m, ângulo vertical {ang_vert:.1f}°"


# ============================================================
# 7. INTERSEÇÕES — Geometria básica (DNIT IPR 718)
# ============================================================

@dataclass
class IntersecaoGeometrica:
    """Geometria básica de interseção para validação."""
    tipo: str  # "cruzamento", "rotatoria", "entroncamento", "outro"
    eixos: List[Dict[str, Any]]  # lista de eixos com geometria
    ilhas: List[List[Tuple[float, float]]] = field(default_factory=list)
    raio_central_m: Optional[float] = None  # para rotatórias
    velocidade_diretriz_kmh: float = 60.0
    avisos: List[str] = field(default_factory=list)


def validar_intersecao_basica(
    inter: IntersecaoGeometrica,
    hcm_edicao: str = "HCM 2010/2016"
) -> List[str]:
    """Validações geométricas básicas (DNIT IPR 718 / MBST).
    Retorna lista de avisos/erros.
    """
    avisos = []
    v = inter.velocidade_diretriz_kmh
    
    # Raio mínimo de curva para a velocidade (aproximação DNIT)
    raios_min = {40: 50, 50: 90, 60: 140, 70: 200, 80: 280, 90: 380, 100: 500}
    r_min = raios_min.get(int(v), 500)
    
    if inter.tipo == "rotatoria" and inter.raio_central_m:
        if inter.raio_central_m < r_min:
            avisos.append(f"Rotatória: raio central ({inter.raio_central_m:.1f}m) < mínimo para V={v} km/h ({r_min}m)")
    
    # Verifica ângulos entre eixos (preferencial 90° ± 15°)
    if len(inter.eixos) >= 2:
        for i in range(len(inter.eixos)):
            for j in range(i + 1, len(inter.eixos)):
                ang_i = inter.eixos[i].get("azimute_graus", 0)
                ang_j = inter.eixos[j].get("azimute_graus", 0)
                diff = abs(ang_i - ang_j) % 180
                if diff > 90:
                    diff = 180 - diff
                if diff < 60 or diff > 120:
                    avisos.append(f"Ângulo entre eixos {i}-{j} = {diff:.0f}° (recomendado 75°-105°)")
    
    # Largura de faixas nas aproximações
    for i, eixo in enumerate(inter.eixos):
        larg = eixo.get("largura_faixa_m", 3.5)
        if larg < 3.0:
            avisos.append(f"Eixo {i}: largura de faixa ({larg:.2f}m) < mínima 3,0m")
        if larg > 4.0:
            avisos.append(f"Eixo {i}: largura de faixa ({larg:.2f}m) > máxima desejável 4,0m")
    
    return avisos


# ============================================================
# 8. FUNÇÕES AUXILIARES — Cadência MBST
# ============================================================

# Tabela de cadência LFO-2 / LMS-2 do MBST Vol. IV
# (traço, espaço, razão) por faixa de velocidade
CADENCIAS_MBST = (
    ((1.0, 2.0, "1:2"), (2.0, 4.0, "1:2"), (2.0, 6.0, "1:3")),      # v < 60
    ((3.0, 6.0, "1:2"), (4.0, 8.0, "1:2"), (2.0, 6.0, "1:3"), (3.0, 9.0, "1:3")),  # 60 ≤ v ≤ 80
    ((3.0, 9.0, "1:3"), (4.0, 12.0, "1:3")),                         # v > 80
)
PADRAO_IDX = (1, 3, 0)  # acordado: 2/4, 3/9, 3/9


def faixa_velocidade(velocidade_kmh: float) -> int:
    """0: v < 60; 1: 60 ≤ v ≤ 80; 2: v > 80"""
    if velocidade_kmh < 60:
        return 0
    elif velocidade_kmh <= 80:
        return 1
    else:
        return 2


def cadencias_validas(velocidade_kmh: float) -> List[Tuple[float, float]]:
    """Lista de (traço, espaço) válidos do MBST para a velocidade."""
    f = faixa_velocidade(velocidade_kmh)
    return [(t, e) for t, e, _ in CADENCIAS_MBST[f]]


def cadencia_padrao_velocidade(velocidade_kmh: float) -> Tuple[float, float]:
    """Cadência padrão acordada (traço, espaço) para a velocidade."""
    f = faixa_velocidade(velocidade_kmh)
    t, e, _ = CADENCIAS_MBST[f][PADRAO_IDX[f]]
    return t, e


def rotulo_faixa_velocidade(velocidade_kmh: float) -> str:
    f = faixa_velocidade(velocidade_kmh)
    return ("até 60 km/h", "60 a 80 km/h", "acima de 80 km/h")[f]


# ============================================================
# 9. EXPORTAÇÃO / SERIALIZAÇÃO (rastreabilidade)
# ============================================================

def resultado_para_dict(obj: Any) -> Dict[str, Any]:
    """Converte dataclasses/enums para dict serializável (JSON)."""
    if hasattr(obj, '__dataclass_fields__'):
        d = {}
        for k, v in obj.__dict__.items():
            d[k] = resultado_para_dict(v)
        d['_tipo'] = obj.__class__.__name__
        return d
    elif isinstance(obj, Enum):
        return {'_enum': obj.__class__.__name__, 'value': obj.value}
    elif isinstance(obj, (list, tuple)):
        return [resultado_para_dict(x) for x in obj]
    elif isinstance(obj, dict):
        return {k: resultado_para_dict(v) for k, v in obj.items()}
    else:
        return obj


def gerar_relatorio_rastreabilidade(
    resultados: List[Any],
    titulo: str = "Relatório de Tráfego - VitaCAD"
) -> str:
    """Gera relatório JSON com rastreabilidade normativa completa."""
    relatorio = {
        "titulo": titulo,
        "versao": "VitaCAD 1.0 - Bloco IV-F",
        "normas_referencia": [
            "CTB - Código de Trânsito Brasileiro",
            "CONTRAN - Resoluções e Manuais Brasileiros de Sinalização de Trânsito (MBST Vol. I-IX)",
            "DNIT - IPR 718 (Manual de Projeto de Interseções), IPR 723 (Manual de Estudos de Tráfego)",
            "ABNT - Normas técnicas aplicáveis",
            "HCM - Highway Capacity Manual (edição identificada por cálculo)"
        ],
        "resultados": [resultado_para_dict(r) for r in resultados]
    }
    return json.dumps(relatorio, ensure_ascii=False, indent=2)


# ============================================================
# 10. COMANDO CLI (para registro no catálogo)
# ============================================================

HELP_TRAFEGO = {
    "TRAFEGO": (
        "TRAFEGO DVU <velocidade> <visibilidade> | "
        "TRAFEGO DVP <velocidade> [t_reacao=2.5] [atrito=auto] [gradiente=0] | "
        "TRAFEGO LRV <velocidade> | "
        "TRAFEGO LOS PISTA_SIMPLES <fluxo_total> <fluxo_dir_principal> [n_faixas] [largura] [vel_livre] [pesados] [terreno] [dist_dir] | "
        "TRAFEGO LOS MULTIPLAS_FAIXAS <fluxo_sentido> <n_faixas> [largura] [vel_livre] [pesados] [terreno] | "
        "TRAFEGO LOS AUTOESTRADA <fluxo> <n_faixas> [largura] [vel_livre] [pesados] | "
        "TRAFEGO LOS SEMAFORO <fluxos_json> <saturacoes_json> [ciclo] [perdido] [min_verde] | "
        "TRAFEGO LOS NAO_SEMAFORO <fluxo> <capacidade> | "
        "TRAFEGO SWEPT <veiculo_codigo> <caminho_json> [velocidade] | "
        "TRAFEGO SEMAFORO <fluxos_json> <saturacoes_json> [ciclo] [perdido] [min_verde] | "
        "TRAFEGO INTERSECAO_VALIDAR <intersecao_json> | "
        "TRAFEGO VEICULOS_LISTA | "
        "TRAFEGO CAPACIDADE <n_faixas> [largura] [vel_livre] [terreno] [pesados] [exclusiva] | "
        "TRAFEGO DIAG | TRAFEGO REFRESH"
    )
}


def install(win):
    """Instala o comando TRAFEGO no gerenciador de comandos."""
    try:
        from core.command_manager import ALIASES
        if "TRAFEGO" not in ALIASES:
            ALIASES["TRAFEGO"] = "TRAFEGO"
    except Exception:
        pass