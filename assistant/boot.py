"""Assistente - registro unico das extensoes (idempotente): desenho por coordenadas, tabela de
entidades com UID, procedencia de 'x,y', protecao do backend GGUF (gramatica valida + inferencia em
thread) e confirmacao por texto ('continue', 'aplicar', 'descartar')."""
from __future__ import annotations


def install():
    from assistant import confirm, llm_safety, tools_draw, tools_table
    tools_draw.register()
    llm_safety.register()
    confirm.register()
    tools_table.register()
    try:
        from assistant import prompt_examples
        prompt_examples.register()
    except Exception:                      # noqa: BLE001
        pass


install()
