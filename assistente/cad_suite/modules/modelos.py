"""Modelos de dados do assistente."""
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, List, Optional


class Status(Enum):
    APROVADO = "aprovado"
    ALERTA = "alerta"
    REPROVADO = "reprovado"
    PENDENTE = "pendente"


@dataclass
class Premissa:
    item: str
    valor: Any
    fonte: str
    confianca: str  # baixa | media | alta


@dataclass
class Lacuna:
    item: str
    pergunta: str


@dataclass
class Verificacao:
    regra: str
    criterio: str
    status: Status
    detalhe: str = ""
    coordenada: Optional[List[float]] = None


@dataclass
class FichaAuditoria:
    verificacoes: List[Verificacao] = field(default_factory=list)

    def add(self, v: Verificacao) -> None:
        self.verificacoes.append(v)

    def resumo(self) -> dict:
        r = {s.value: 0 for s in Status}
        for v in self.verificacoes:
            r[v.status.value] += 1
        return r

    def tem_reprovado(self) -> bool:
        return any(v.status == Status.REPROVADO for v in self.verificacoes)


@dataclass
class RegistroTreino:
    id: str
    dominio: str
    entrada_usuario: str
    lacunas: List[Lacuna] = field(default_factory=list)
    premissas: List[Premissa] = field(default_factory=list)
    raciocinio: List[str] = field(default_factory=list)
    verificacoes_aplicadas: List[str] = field(default_factory=list)
    pendencias_usuario: List[str] = field(default_factory=list)
    resultado: str = ""
    saida_dsl: str = ""
    requer_confirmacao_humana: bool = True
