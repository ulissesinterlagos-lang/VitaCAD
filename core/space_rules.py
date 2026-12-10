# -*- coding: utf-8 -*-
"""VitaCAD - regra da barra de espaco na linha de comando (sem Qt).

Antes: espaco SEMPRE enviava o texto (como Enter), entao era impossivel digitar comandos com argumento
(MULTIPLE DIST, DSTYLE NEW Meu Estilo, T 0,5) ou o conteudo de um TEXT com espacos.

Modos:  smart (padrao) - espaco = Enter, exceto nos casos abaixo, onde insere espaco comum;
        texto         - espaco sempre insere espaco (execute com Enter);
        enter         - comportamento antigo (espaco sempre envia).
Smart insere espaco comum quando: o texto ja tem espaco (entrada com varias palavras); o comando digitado e um dos que
recebem argumento (ARG_COMMANDS); um comando de texto esta ativo (TEXT); ou o PEDIT/Join esta esperando "T <tolerancia>".
Campo vazio: espaco repete o ultimo comando / confirma (como Enter), em qualquer modo.
Ctrl+Espaco e Shift+Espaco sempre inserem espaco comum (tratado em ui/space_key.py).
"""
from __future__ import annotations

MODES = ("smart", "texto", "enter")
ARG_COMMANDS = {"MULTIPLE", "MULT", "MULTIPLO", "DSTYLE", "ESTILOSCOTA", "BASEMAP", "MAP", "MAPA", "OSNAP", "OSMODE",
                "SUGESTOES", "SUGGEST", "FANTASMA", "GHOST", "ESPACO", "GPKG", "GEOPACKAGE", "DIMSTYLE", "D"}
TEXT_COMMANDS = {"TEXT", "MTEXT", "TABLE"}
JOIN_TOL_WORDS = {"T", "TOL", "TOLERANCE", "TOLERANCIA"}


def normalize_mode(value, default="smart"):
    v = str(value or "").strip().lower()
    v = {"texto": "texto", "text": "texto", "literal": "texto", "enter": "enter", "antigo": "enter", "smart": "smart",
         "inteligente": "smart", "auto": "smart"}.get(v)
    return v or default


def decide(text, mode="smart", idle=True, cmd=None, join_stage=False):
    """'repeat' (campo vazio) | 'enter' (envia o texto) | 'literal' (insere espaco comum)."""
    if not text:
        return "repeat"
    if not text.strip():
        return "literal"
    if mode == "enter":
        return "enter"
    if mode == "texto":
        return "literal"
    t = text.strip()
    if " " in t or text.endswith(" "):
        return "literal"
    up = t.upper()
    if idle and up in ARG_COMMANDS:
        return "literal"
    if not idle and str(cmd or "").upper() in TEXT_COMMANDS:
        return "literal"
    if join_stage and up in JOIN_TOL_WORDS:
        return "literal"
    return "enter"
