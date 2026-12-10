"""Pipeline de inferência em 7 passos não omitíveis."""
from dataclasses import dataclass, field
from typing import Callable, List
from . import fatico
from .modelos import Lacuna, Premissa, FichaAuditoria


@dataclass
class ResultadoInferencia:
    parafrese: str = ""
    lacunas: List[Lacuna] = field(default_factory=list)
    premissas: List[Premissa] = field(default_factory=list)
    viavel: bool = False
    ficha: FichaAuditoria = field(default_factory=FichaAuditoria)
    mensagens: List[str] = field(default_factory=list)


def pipeline(entrada: str,
             detectar_lacunas: Callable,
             adotar_premissas: Callable,
             verificar_viabilidade: Callable,
             dimensionar: Callable,
             auditar: Callable) -> ResultadoInferencia:
    r = ResultadoInferencia()
    r.mensagens.append(fatico.saudacao())                    # C5 abertura
    r.parafrese = fatico.parafrese(entrada)                  # passo 1
    r.mensagens.append(r.parafrese)
    r.lacunas = detectar_lacunas(entrada)                    # passo 2
    for lac in r.lacunas:                                    # passo 3
        r.mensagens.append(fatico.perguntar_lacuna(lac.item, lac.pergunta))
    r.premissas = adotar_premissas(r.lacunas)
    r.viavel = verificar_viabilidade(r.premissas)            # passo 4
    if not r.viavel:
        r.mensagens.append("❌ Programa inviável nas condições atuais. Veja alternativas na ficha.")
        return r
    dimensionar(r.premissas)                                 # passo 5
    r.ficha = auditar(r.premissas)                           # passo 6
    r.mensagens.append(fatico.entrega("Desenho gerado",
                                      r.ficha.resumo().get("pendente", 0)))  # passo 7
    return r
