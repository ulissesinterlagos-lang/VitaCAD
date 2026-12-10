"""UC-010: transforma apontamentos de auditoria em propostas de edição com aceite."""
from dataclasses import dataclass, field
from typing import Callable, List


@dataclass
class PropostaCorrecao:
    correcao_id: str
    regra_origem: str
    descricao: str
    impacto: List[str] = field(default_factory=list)
    risco: str = "baixo"          # baixo | medio | alto
    reversivel: bool = True
    aceita: bool = False


CATALOGO = {
    "R-003": ["ampliar quarto tomando área vizinha", "reorientar layout", "reduzir programa"],
    "R-001": ["aumentar largura da janela", "adicionar 2ª janela", "bandeira ventilada"],
    "R-060": ["inserir VRP", "elevar caixa d'água"],
    "R-015": ["ajustar espelho/piso", "inserir patamar"],
    "R-022": ["alargar vão", "reposicionar parede"],
    "R-063": ["aumentar declividade", "elevar ponto inicial"],
}


def gerar_propostas(apontamentos: List[dict]) -> List[PropostaCorrecao]:
    propostas = []
    for i, ap in enumerate(apontamentos, 1):
        opcoes = CATALOGO.get(ap["regra"], ["intervenção manual"])
        propostas.append(PropostaCorrecao(
            correcao_id=f"CORR-{i:03d}",
            regra_origem=ap["regra"],
            descricao=opcoes[0],
            impacto=ap.get("impacto", []),
            risco=ap.get("risco", "baixo")))
    return propostas


def aplicar(proposta: PropostaCorrecao, snapshot: dict, aplicar_fn: Callable) -> dict:
    """Só aplica com aceite explícito; caso contrário devolve o snapshot intacto."""
    if not proposta.aceita:
        return snapshot  # zero edição sem aceite
    return aplicar_fn(snapshot, proposta)
