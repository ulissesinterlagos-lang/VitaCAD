# -*- coding: utf-8 -*-
"""Exemplos curtos (few-shot) anexados ao prompt do sistema do assistente.

- So entram exemplos cujas ferramentas existem no catalogo atual.
- R3: todo numero do JSON aparece no pedido do exemplo (nada inventado).
- Faltando dado -> exemplo de _clarify.
- Desligar: variavel de ambiente VITACAD_NO_EXAMPLES=1. Limite: MAX_EXAMPLES (contexto pequeno em CPU).
"""
from __future__ import annotations

import json
import os

MAX_EXAMPLES = 14

EXAMPLES = [
    ("desenhe um quadrado de 10 com origem em 1000,1000",
     {"tool": "draw_rectangle", "args": {"width": 10, "height": 10, "x": 1000, "y": 1000}}),
    ("desenhe um retangulo de 10 por 4 centrado em 0,0",
     {"tool": "draw_rectangle", "args": {"width": 10, "height": 4, "x": 0, "y": 0, "centered": True}}),
    ("desenhe um circulo de raio 5 em 10,20",
     {"tool": "draw_circle", "args": {"radius": 5, "x": 10, "y": 20}}),
    ("desenhe um circulo de diametro 8 em 0,0",
     {"tool": "draw_circle", "args": {"diameter": 8, "x": 0, "y": 0}}),
    ("desenhe uma linha de 0,0 a 10,10",
     {"tool": "draw_line_xy", "args": {"x1": 0, "y1": 0, "x2": 10, "y2": 10}}),
    ("quais as coordenadas do centro de cada circulo",
     {"tool": "list_entities", "args": {"kind": "circle"}}),
    ("liste tudo que esta selecionado",
     {"tool": "list_entities", "args": {"kind": "any", "selection_only": True}}),
    ("quantas entidades tem o desenho",
     {"tool": "drawing_stats", "args": {}}),
    ("qual a area e o perimetro do poligono 12",
     {"tool": "polygon_metrics", "args": {"entity_id": 12}}),
    ("desenhe uma tabela com a lista de uuid dos itens do projeto",
     {"tool": "draw_entity_table", "args": {}}),
    ("tabela condensada dos circulos na origem 1000,1000",
     {"tool": "draw_entity_table", "args": {"kind": "circle", "origin_x": 1000, "origin_y": 1000}}),
    ("desenhe um circulo em 10,20",
     {"tool": "_clarify", "args": {"question": "Qual o raio ou o diametro do circulo?"}}),
    ("desenhe um retangulo na origem",
     {"tool": "_clarify", "args": {"question": "Quais a largura e a altura do retangulo?"}}),
    ("desenhe uma linha comecando em 5,5",
     {"tool": "_clarify", "args": {"question": "Qual o ponto final da linha (x,y)?"}}),
]


def _numbers(obj):
    if isinstance(obj, bool):
        return
    if isinstance(obj, (int, float)):
        yield float(obj)
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _numbers(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from _numbers(v)


def select(tools, limit=MAX_EXAMPLES):
    """Exemplos aplicaveis ao catalogo `tools` (lista de especificacoes com .name e .args)."""
    names = {t.name: t for t in tools}
    out = []
    for req, call in EXAMPLES:
        tool = call["tool"]
        if tool in ("_clarify", "_unsupported"):
            ok = True
        else:
            spec = names.get(tool)
            ok = spec is not None and all(k in spec.args for k in call["args"])
        if ok:
            out.append((req, call))
    # esclarecimentos so se houver ferramentas de desenho no catalogo
    return out[:int(limit)]


def build_block(tools, limit=MAX_EXAMPLES):
    ex = select(tools, limit)
    if not ex:
        return ""
    L = ["EXEMPLOS (formato exato; use somente numeros do PEDIDO):"]
    for req, call in ex:
        L.append("PEDIDO: " + req)
        L.append(json.dumps(call, ensure_ascii=False, separators=(",", ":")))
    return chr(10).join(L)


def register():
    """Envolve prompts.system_prompt (idempotente). Falha silenciosa mantem o prompt original."""
    from assistant import prompts
    if getattr(prompts, "_examples_wrapped", False):
        return
    orig = prompts.system_prompt

    def system_prompt(tools, extra="", _orig=orig):
        base = _orig(tools, extra)
        if os.environ.get("VITACAD_NO_EXAMPLES") == "1":
            return base
        try:
            blk = build_block(tools)
        except Exception:                           # noqa: BLE001
            return base
        return base + chr(10) + blk if blk else base

    prompts.system_prompt = system_prompt
    prompts._examples_wrapped = True
