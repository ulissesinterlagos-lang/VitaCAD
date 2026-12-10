"""Camada fática: frases padrão de diálogo do assistente."""

def saudacao() -> str:
    return "Perfeito, recebi seu pedido! Antes de desenhar, deixa eu confirmar meu entendimento."


def parafrese(entrada: str) -> str:
    return f"Entendi: {entrada}. Está correto?"


def anunciar_etapa(etapa: str) -> str:
    return f"Vou verificar agora: {etapa}..."


def perguntar_lacuna(lacuna: str, sugestao: str) -> str:
    return (f"Ficou uma lacuna: {lacuna}. Posso adotar {sugestao} "
            f"ou você prefere definir?")


def reprovar(regra: str, minimo: str, alternativa: str) -> str:
    return (f"⚠️ Atenção: o item não atende a {regra} (mínimo {minimo}). "
            f"Sugiro: {alternativa}.")


def entrega(resumo: str, pendencias: int) -> str:
    base = f"Pronto! {resumo}. Segue a ficha de auditoria."
    if pendencias:
        base += f" {pendencias} item(ns) dependem de confirmação."
    base += "\nSaída de apoio técnico — requer validação de profissional habilitado (CREA/CAU)."
    return base


def termo_dispensa(data_hora: str) -> str:
    return (f"TERMO DE DISPENSA: auditoria dispensada por solicitação do usuário em {data_hora}. "
            f"Responsabilidade pelas decisões assumida pelo solicitante. "
            f"Status ❌/⚠️ mantidos íntegros na ficha.")
