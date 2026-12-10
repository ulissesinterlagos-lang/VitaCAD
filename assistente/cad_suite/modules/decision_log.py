"""Registro imutável de decisões do usuário (rastreabilidade)."""
import json
from datetime import datetime
from typing import List


class DecisionLog:
    def __init__(self, projeto: str):
        self.projeto = projeto
        self.decisoes: List[dict] = []

    def registrar(self, tipo: str, regra: str, pedido: str,
                  posicao_assistente: str, decisao_final: str,
                  status_ficha: str, termo: bool = False) -> None:
        self.decisoes.append({
            "id": f"D-{len(self.decisoes) + 1:03d}",
            "data_hora": datetime.now().isoformat(timespec="seconds"),
            "tipo": tipo,
            "regra_afetada": regra,
            "pedido_usuario": pedido,
            "posicao_assistente": posicao_assistente,
            "decisao_final": decisao_final,
            "status_ficha": status_ficha,
            "termo_registrado": termo,
        })

    def to_json(self) -> str:
        return json.dumps({"projeto": self.projeto, "decisoes": self.decisoes},
                          ensure_ascii=False, indent=2)
