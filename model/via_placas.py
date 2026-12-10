"""VitaCAD - via_placas (Bloco IV-D): biblioteca de placas de sinalizacao vertical MBST Vol. I-III e VIII.

Modulo puro (sem Qt). Contem a biblioteca de placas com codigo, categoria, tipo,
dimensoes, formato e regras de posicionamento (afastamento lateral, altura da borda inferior,
angulo ao fluxo).

ATENCAO: os valores abaixo sao de PARTIDA. A extracao de PDF do MBST perde simbolos de
comparacao (<, <=, >, >=) e embaralha tabelas. Antes de usar em projeto real, confira
cada placa com o usuario olhando a pagina do PDF do MBST Vol. I/II/III/VIII.

Campos de cada placa:
  codigo      - codigo da placa (ex.: "R-1", "A-1", "OB-1")
  nome        - descricao da placa
  categoria   - REGULAMENTACAO | ADVERTENCIA | INDICACAO | OBRAS
  tipo        - subtipo (ex.: "PARE", "CEDA", "CURVA_DIREITA", "VELOCIDADE")
  formato     - RETANGULO | QUADRADO | CIRCULO | TRIANGULO | OCTOGONO | TRIANGULO_INVERTIDO | LOSANGO | LOSANGO_BORDA
  largura     - largura da placa (m) -> 0 se for diametro
  altura      - altura da placa (m) -> 0 se for diametro
  diametro    - diametro para placas circulares (m) -> 0 se nao circular
  lado        - lado para triangulo/losango (m) -> 0 se nao se aplica
  fonte       - referencia normativa (ex.: "MBST Vol. I 3.13 p.18")
  confirmado  - True se o valor foi confirmado pelo usuario no PDF
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

MBST1 = "MBST Vol. I (2022)"
MBST2 = "MBST Vol. II (2022)"
MBST3 = "MBST Vol. III (2022)"
MBST8 = "MBST Vol. VIII (2022)"

CATEGORIAS = ("REGULAMENTACAO", "ADVERTENCIA", "INDICACAO", "OBRAS")
FORMATOS = ("RETANGULO", "QUADRADO", "CIRCULO", "TRIANGULO", "OCTOGONO", "TRIANGULO_INVERTIDO", "LOSANGO", "LOSANGO_BORDA", "CIRCULO_BARRA")

# Regras de posicao gerais (MBST Vol. I 3.13 pp.17-19)
PLACA_POSICAO = {
    "urbana": {
        "afast": 0.30, "afast_curva": 0.40,
        "alt_borda": (2.0, 2.5), "alt_suspensa": 4.6,
        "angulo": (93.0, 95.0),
    },
    "rural": {
        "afast": 1.20, "afast_barreira": 0.80,
        "alt_borda": (1.2, 1.2), "alt_suspensa": 5.5,
        "angulo": (93.0, 95.0),
    },
}


@dataclass
class Placa:
    """Uma placa de sinalizacao vertical."""
    codigo: str
    nome: str
    categoria: str
    tipo: str = ""
    formato: str = "RETANGULO"
    largura: float = 0.0
    altura: float = 0.0
    diametro: float = 0.0
    lado: float = 0.0
    fonte: str = ""
    confirmado: bool = False


@dataclass
class PlacaPosicionada:
    """Uma placa posicionada em uma via (alca de posicao)."""
    codigo: str
    estacao: float
    x: float
    y: float
    az: float
    lado: str  # "D" ou "E"
    offset: float
    z: float = 0.0
    altura_inst: Optional[float] = None
    acao: str = "IMPLANTAR"  # IMPLANTAR | MANTER | RETIRAR | REMANEJAR
    fonte: str = ""


# ---------------------------------------------------------------------------
# Biblioteca de placas (valores de partida - confirmar no PDF do MBST)
# ---------------------------------------------------------------------------

def _placa(codigo, nome, categoria, tipo="", formato="RETANGULO", largura=0.0, altura=0.0,
           diametro=0.0, lado=0.0, fonte="", confirmado=False):
    return Placa(codigo=codigo, nome=nome, categoria=categoria, tipo=tipo, formato=formato,
                 largura=largura, altura=altura, diametro=diametro, lado=lado,
                 fonte=fonte, confirmado=confirmado)


# Base: placas com valores de partida. Nenhuma confirmada ainda (confirmado=False).
PLACAS_BIBLIOTECA: Dict[str, Placa] = {}

# --- Sinalizacao de Regulamentacao (R) ---
_PLACAS_R = [
    ("R-1", "PARE", "REGULAMENTACAO", "PARE", "OCTOGONO", 0.0, 0.0, 0.90, 0.0, MBST1 + " 4.1", False),
    ("R-2", "CEDA A PASSAGEM", "REGULAMENTACAO", "CEDA", "TRIANGULO_INVERTIDO", 0.0, 0.0, 0.90, 0.0, MBST1 + " 4.2", False),
    ("R-3", "PROIBIDO ULTRAPASSAR", "REGULAMENTACAO", "SEM_ULT", "CIRCULO", 0.0, 0.0, 0.60, 0.0, MBST1 + " 4.3", False),
    ("R-4", "PROIBIDO ULTRAPASSAR CAMINHOES", "REGULAMENTACAO", "SEM_ULT_CAM", "CIRCULO", 0.0, 0.0, 0.60, 0.0, MBST1 + " 4.4", False),
    ("R-5", "PROIBIDO DESLOCAMENTO EM CONTRAMAO", "REGULAMENTACAO", "SEM_CONTRAMAO", "CIRCULO", 0.0, 0.0, 0.60, 0.0, MBST1 + " 4.5", False),
    ("R-6", "PROIBIDO ACESSO DE VEICULOS", "REGULAMENTACAO", "SEM_ACESSO", "CIRCULO", 0.0, 0.0, 0.60, 0.0, MBST1 + " 4.6", False),
    ("R-7", "PROIBIDO ESTACIONAR", "REGULAMENTACAO", "SEM_ESTAC", "CIRCULO_BARRA", 0.0, 0.0, 0.60, 0.0, MBST1 + " 4.7", False),
    ("R-8", "LIMITACAO DE VELOCIDADE", "REGULAMENTACAO", "VELOCIDADE", "CIRCULO", 0.0, 0.0, 0.60, 0.0, MBST1 + " 4.8", False),
    ("R-9", "PROIBIDO VIRAR A ESQUERDA", "REGULAMENTACAO", "SEM_ESQ", "CIRCULO", 0.0, 0.0, 0.60, 0.0, MBST1 + " 4.9", False),
    ("R-10", "PROIBIDO VIRAR A DIREITA", "REGULAMENTACAO", "SEM_DIR", "CIRCULO", 0.0, 0.0, 0.60, 0.0, MBST1 + " 4.10", False),
    ("R-11", "OBRIGATORIEDADE DE SEGUIR EM FRENTE", "REGULAMENTACAO", "OBR_FRENTE", "CIRCULO", 0.0, 0.0, 0.60, 0.0, MBST1 + " 4.11", False),
    ("R-12", "OBRIGATORIEDADE DE VIRAR A ESQUERDA", "REGULAMENTACAO", "OBR_ESQ", "CIRCULO", 0.0, 0.0, 0.60, 0.0, MBST1 + " 4.12", False),
    ("R-13", "OBRIGATORIEDADE DE VIRAR A DIREITA", "REGULAMENTACAO", "OBR_DIR", "CIRCULO", 0.0, 0.0, 0.60, 0.0, MBST1 + " 4.13", False),
    ("R-14", "OBRIGATORIEDADE DE CIRCULAR PELA FAIXA", "REGULAMENTACAO", "OBR_FAIXA", "CIRCULO", 0.0, 0.0, 0.60, 0.0, MBST1 + " 4.14", False),
    ("R-15", "PROIBIDO BUZINAR", "REGULAMENTACAO", "SEM_BUZINA", "CIRCULO", 0.0, 0.0, 0.60, 0.0, MBST1 + " 4.15", False),
    ("R-16", "PROIBIDO ESTACIONAR CAMINHOES", "REGULAMENTACAO", "SEM_ESTAC_CAM", "CIRCULO_BARRA", 0.0, 0.0, 0.60, 0.0, MBST1 + " 4.16", False),
    ("R-17", "PROIBIDO DESEMBARQUE DE PASSAGEIROS", "REGULAMENTACAO", "SEM_DESEMB", "CIRCULO", 0.0, 0.0, 0.60, 0.0, MBST1 + " 4.17", False),
    ("R-18", "PROIBIDO ACESSO DE CAMINHOES", "REGULAMENTACAO", "SEM_CAM", "CIRCULO", 0.0, 0.0, 0.60, 0.0, MBST1 + " 4.18", False),
    ("R-19", "VEICULOS PESADOS A DIREITA", "REGULAMENTACAO", "PESADOS_DIR", "RETANGULO", 0.60, 0.45, 0.0, 0.0, MBST1 + " 4.19", False),
    ("R-20", "PROIBIDO ACESSO DE VEICULOS DE CARGA", "REGULAMENTACAO", "SEM_CARGA", "CIRCULO", 0.0, 0.0, 0.60, 0.0, MBST1 + " 4.20", False),
]
for c, n, cat, tp, fmt, l, a, d, ld, f, conf in _PLACAS_R:
    PLACAS_BIBLIOTECA[c] = _placa(c, n, cat, tp, fmt, l, a, d, ld, f, conf)

# --- Sinalizacao de Advertencia (A) ---
_PLACAS_A = [
    ("A-1", "CURVA PERIGOSA A DIREITA", "ADVERTENCIA", "CURVA_DIR", "TRIANGULO", 0.0, 0.0, 0.0, 0.60, MBST1 + " 5.1", False),
    ("A-2", "CURVA PERIGOSA A ESQUERDA", "ADVERTENCIA", "CURVA_ESQ", "TRIANGULO", 0.0, 0.0, 0.0, 0.60, MBST1 + " 5.2", False),
    ("A-3", "DUAS CURVAS PERIGOSAS (PRIMEIRA A DIREITA)", "ADVERTENCIA", "DUAS_CURVAS_DIR", "TRIANGULO", 0.0, 0.0, 0.0, 0.60, MBST1 + " 5.3", False),
    ("A-4", "DUAS CURVAS PERIGOSAS (PRIMEIRA A ESQUERDA)", "ADVERTENCIA", "DUAS_CURVAS_ESQ", "TRIANGULO", 0.0, 0.0, 0.0, 0.60, MBST1 + " 5.4", False),
    ("A-5", "DESCIDA ACENTUADA", "ADVERTENCIA", "DESCIDA", "TRIANGULO", 0.0, 0.0, 0.0, 0.60, MBST1 + " 5.5", False),
    ("A-6", "SUBAIDA ACENTUADA", "ADVERTENCIA", "SUBAIDA", "TRIANGULO", 0.0, 0.0, 0.0, 0.60, MBST1 + " 5.6", False),
    ("A-7", "ESTREITAMENTO DA VIA A DIREITA", "ADVERTENCIA", "ESTREIT_DIR", "TRIANGULO", 0.0, 0.0, 0.0, 0.60, MBST1 + " 5.7", False),
    ("A-8", "ESTREITAMENTO DA VIA A ESQUERDA", "ADVERTENCIA", "ESTREIT_ESQ", "TRIANGULO", 0.0, 0.0, 0.0, 0.60, MBST1 + " 5.8", False),
    ("A-9", "ESTREITAMENTO DA VIA POR AMBOS OS LADOS", "ADVERTENCIA", "ESTREIT_AMBOS", "TRIANGULO", 0.0, 0.0, 0.0, 0.60, MBST1 + " 5.9", False),
    ("A-10", "CURVA NIVEL (PASSAGEM DE NIVEL)", "ADVERTENCIA", "PASSAGEM_NIVEL", "TRIANGULO", 0.0, 0.0, 0.0, 0.60, MBST1 + " 5.10", False),
    ("A-11", "PASSAGEM DE PEDESTRES", "ADVERTENCIA", "PEDESTRES", "TRIANGULO", 0.0, 0.0, 0.0, 0.60, MBST1 + " 5.11", False),
    ("A-12", "ZONA ESCOLAR", "ADVERTENCIA", "ESCOLAR", "TRIANGULO", 0.0, 0.0, 0.0, 0.60, MBST1 + " 5.12", False),
    ("A-13", "ACIDENTES FREQUENTES", "ADVERTENCIA", "ACIDENTES", "TRIANGULO", 0.0, 0.0, 0.0, 0.60, MBST1 + " 5.13", False),
    ("A-14", "PISTA ESCORREGADIA", "ADVERTENCIA", "ESCORREGADIA", "TRIANGULO", 0.0, 0.0, 0.0, 0.60, MBST1 + " 5.14", False),
    ("A-15", "AREA DE OBRA", "ADVERTENCIA", "OBRA", "TRIANGULO", 0.0, 0.0, 0.0, 0.60, MBST1 + " 5.15", False),
    ("A-16", "ACOSTAMENTO INADEQUADO", "ADVERTENCIA", "ACOST_INADEQ", "TRIANGULO", 0.0, 0.0, 0.0, 0.60, MBST1 + " 5.16", False),
    ("A-17", "CICLISTAS", "ADVERTENCIA", "CICLISTAS", "TRIANGULO", 0.0, 0.0, 0.0, 0.60, MBST1 + " 5.17", False),
    ("A-18", "VEICULOS ANIMAIS", "ADVERTENCIA", "ANIMAIS", "TRIANGULO", 0.0, 0.0, 0.0, 0.60, MBST1 + " 5.18", False),
]
for c, n, cat, tp, fmt, l, a, d, ld, f, conf in _PLACAS_A:
    PLACAS_BIBLIOTECA[c] = _placa(c, n, cat, tp, fmt, l, a, d, ld, f, conf)

# --- Sinalizacao de Indicacao (I) ---
_PLACAS_I = [
    ("I-1", "ESTACIONAMENTO", "INDICACAO", "ESTAC", "RETANGULO", 0.60, 0.40, 0.0, 0.0, MBST1 + " 6.1", False),
    ("I-2", "POSTO DE COMBUSTIVEIS", "INDICACAO", "POSTO", "QUADRADO", 0.60, 0.60, 0.0, 0.0, MBST1 + " 6.2", False),
    ("I-3", "HOSPITAL", "INDICACAO", "HOSPITAL", "QUADRADO", 0.60, 0.60, 0.0, 0.0, MBST1 + " 6.3", False),
    ("I-4", "TELEFONE", "INDICACAO", "TELEFONE", "QUADRADO", 0.60, 0.60, 0.0, 0.0, MBST1 + " 6.4", False),
    ("I-5", "CAMPING", "INDICACAO", "CAMPING", "QUADRADO", 0.60, 0.60, 0.0, 0.0, MBST1 + " 6.5", False),
    ("I-6", "MOTEL", "INDICACAO", "MOTEL", "QUADRADO", 0.60, 0.60, 0.0, 0.0, MBST1 + " 6.6", False),
    ("I-7", "COMIDA", "INDICACAO", "COMIDA", "QUADRADO", 0.60, 0.60, 0.0, 0.0, MBST1 + " 6.7", False),
    ("I-8", "SAIDA DE EMERGENCIA", "INDICACAO", "SAIDA_EMERG", "RETANGULO", 0.60, 0.40, 0.0, 0.0, MBST1 + " 6.8", False),
]
for c, n, cat, tp, fmt, l, a, d, ld, f, conf in _PLACAS_I:
    PLACAS_BIBLIOTECA[c] = _placa(c, n, cat, tp, fmt, l, a, d, ld, f, conf)

# --- Sinalizacao de Obras (OB) ---
_PLACAS_OB = [
    ("OB-1", "OBRAS A FRENTE", "OBRAS", "OBRA", "LOSANGO", 0.0, 0.0, 0.0, 0.60, MBST1 + " 7.1", False),
    ("OB-2", "DESVIO", "OBRAS", "DESVIO", "LOSANGO", 0.0, 0.0, 0.0, 0.60, MBST1 + " 7.2", False),
    ("OB-3", "PISTA REDUZIDA", "OBRAS", "PISTA_RED", "LOSANGO", 0.0, 0.0, 0.0, 0.60, MBST1 + " 7.3", False),
    ("OB-4", "MAQUINAS NA PISTA", "OBRAS", "MAQUINAS", "LOSANGO", 0.0, 0.0, 0.0, 0.60, MBST1 + " 7.4", False),
]
for c, n, cat, tp, fmt, l, a, d, ld, f, conf in _PLACAS_OB:
    PLACAS_BIBLIOTECA[c] = _placa(c, n, cat, tp, fmt, l, a, d, ld, f, conf)


def placas_por_categoria(categoria: str) -> List[Placa]:
    """Lista placas de uma categoria."""
    return [p for p in PLACAS_BIBLIOTECA.values() if p.categoria == categoria.upper()]


def placas_nao_confirmadas() -> List[Placa]:
    """Lista placas cujos valores ainda nao foram confirmados no PDF do MBST."""
    return [p for p in PLACAS_BIBLIOTECA.values() if not p.confirmado]


def placas_confirmadas() -> List[Placa]:
    """Lista placas ja confirmadas pelo usuario."""
    return [p for p in PLACAS_BIBLIOTECA.values() if p.confirmado]


def buscar_placa(codigo: str) -> Optional[Placa]:
    """Busca uma placa pelo codigo."""
    return PLACAS_BIBLIOTECA.get(codigo.upper())


def incluir_placa(placa: Placa) -> Optional[str]:
    """Inclui uma placa na biblioteca. Devolve None se ok, ou mensagem de erro."""
    if not placa.codigo:
        return "codigo e obrigatorio"
    if placa.categoria.upper() not in CATEGORIAS:
        return "categoria invalida: %s (valores: %s)" % (placa.categoria, ", ".join(CATEGORIAS))
    if placa.formato.upper() not in FORMATOS:
        return "formato invalido: %s (valores: %s)" % (placa.formato, ", ".join(FORMATOS))
    if placa.formato.upper() == "CIRCULO" and placa.diametro <= 0:
        return "placa circular precisa de diametro > 0"
    PLACAS_BIBLIOTECA[placa.codigo.upper()] = placa
    return None


def apagar_placa(codigo: str) -> bool:
    """Remove uma placa da biblioteca. Devolve True se removeu."""
    return PLACAS_BIBLIOTECA.pop(codigo.upper(), None) is not None


def posicao_padrao(tipo_via: str = "urbana") -> dict:
    """Regras de posicao de placas para um tipo de via (urbana/rural)."""
    return dict(PLACA_POSICAO.get(tipo_via.lower(), PLACA_POSICAO["urbana"]))


def dimensoes(placa: Placa) -> str:
    """Devolve descricao textual das dimensoes da placa."""
    f = placa.formato.upper()
    if f == "CIRCULO" and placa.diametro > 0:
        return "diametro %.2f m" % placa.diametro
    if f == "TRIANGULO" and placa.lado > 0:
        return "lado %.2f m" % placa.lado
    if f == "TRIANGULO_INVERTIDO" and placa.diametro > 0:
        return "diametro %.2f m" % placa.diametro
    if f == "OCTOGONO" and placa.diametro > 0:
        return "diametro %.2f m" % placa.diametro
    if f == "LOSANGO" and placa.lado > 0:
        return "diagonal %.2f m" % placa.lado
    if placa.largura > 0 and placa.altura > 0:
        return "%.2f x %.2f m" % (placa.largura, placa.altura)
    return "sem dimensoes"


def resumo_biblioteca() -> str:
    """Resumo da biblioteca de placas."""
    linhas = ["Biblioteca de placas MBST (%d placas)" % len(PLACAS_BIBLIOTECA)]
    for cat in CATEGORIAS:
        ps = placas_por_categoria(cat)
        if ps:
            linhas.append("  %s: %d" % (cat.title(), len(ps)))
    nconf = len(placas_nao_confirmadas())
    linhas.append("Confirmadas: %d | Aguardando confirmacao no PDF: %d" % (len(placas_confirmadas()), nconf))
    if nconf:
        linhas.append("  Atencao: %d placa(s) com valores de partida nao confirmados no PDF do MBST." % nconf)
    return "\n".join(linhas)
