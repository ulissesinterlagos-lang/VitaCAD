"""Viabilidade geométrica: verifica se o programa cabe no lote com os recuos."""
from dataclasses import dataclass


@dataclass
class Programa:
    area_util_total: float
    fator_circulacao: float = 0.15  # circulação + paredes (premissa declarada)


def verificar_programa(programa: Programa, lote: tuple, recuos: dict) -> dict:
    largura, profundidade = lote
    largura_edif = largura - recuos.get("laterais", 0.0) * 2
    prof_edif = profundidade - recuos.get("frente", 0.0) - recuos.get("fundos", 0.0)
    footprint_max = max(0.0, largura_edif) * max(0.0, prof_edif)
    area_necessaria = programa.area_util_total * (1 + programa.fator_circulacao)
    return {
        "viavel": area_necessaria <= footprint_max,
        "footprint_max": round(footprint_max, 2),
        "area_necessaria_estimada": round(area_necessaria, 2),
        "premissa": "área útil + fator de circulação/paredes declarado",
    }
