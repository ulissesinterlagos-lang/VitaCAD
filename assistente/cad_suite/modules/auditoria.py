"""Motor de auditoria: aplica regras a ambientes e circulações."""
from .modelos import FichaAuditoria
from . import regras


def auditar_ambiente(amb: dict) -> FichaAuditoria:
    """amb: {'tipo','area','menor_dim','area_janela','exaustao_mecanica', ...}

    Banheiro segue regra específica de ventilação (>= 0,36 m² ou exaustão
    mecânica) — NÃO a regra geral 1/6 dos ambientes habitáveis.
    """
    ficha = FichaAuditoria()
    if amb["tipo"] == "banheiro":
        ficha.add(regras.r004_banheiro(amb["area"]))
        ficha.add(regras.r_banheiro_ventilacao(
            amb.get("area_janela", 0.0), amb.get("exaustao_mecanica", False)))
        return ficha
    ficha.add(regras.r001_iluminacao(amb["area"], amb.get("area_janela", 0.0)))
    ficha.add(regras.r002_ventilacao(amb["area"], amb.get("area_janela", 0.0)))
    if amb["tipo"] == "dormitorio":
        ficha.add(regras.r003_dormitorio(amb["area"], amb["menor_dim"]))
    return ficha


def auditar_circulacao(largura_corredor: float) -> FichaAuditoria:
    ficha = FichaAuditoria()
    ficha.add(regras.r005_corredor(largura_corredor))
    return ficha


def auditar_uc001() -> FichaAuditoria:
    """Auditoria do caso-âncora UC-001 (planta final)."""
    ambientes = [
        {"tipo": "sala", "area": 16.20, "area_janela": 4.80},
        {"tipo": "cozinha", "area": 12.15, "area_janela": 2.40},
        {"tipo": "dormitorio", "area": 13.50, "menor_dim": 2.50, "area_janela": 2.40},
        {"tipo": "dormitorio", "area": 13.50, "menor_dim": 2.50, "area_janela": 2.40},
        {"tipo": "dormitorio", "area": 13.50, "menor_dim": 2.50, "area_janela": 2.40},
        {"tipo": "banheiro", "area": 3.00, "area_janela": 0.36},
    ]
    fichas = [auditar_ambiente(a) for a in ambientes]
    fichas.append(auditar_circulacao(1.20))
    return consolidar(*fichas)


def consolidar(*fichas: FichaAuditoria) -> FichaAuditoria:
    out = FichaAuditoria()
    for f in fichas:
        out.verificacoes.extend(f.verificacoes)
    return out
