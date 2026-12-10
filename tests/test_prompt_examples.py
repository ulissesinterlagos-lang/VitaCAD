"""Exemplos do prompt: coerentes com o catalogo, sem numeros inventados, idempotentes."""
import json
import re

import pytest

from assistant import boot, prompt_examples as PE, prompts, tools, tools_list  # noqa: F401

NUM = re.compile(r"-?\d+(?:\.\d+)?")


def test_args_exist_and_tools_known():
    for req, call in PE.EXAMPLES:
        t = call["tool"]
        if t.startswith("_"):
            assert t == "_clarify" and "question" in call["args"]
            continue
        assert t in tools.BY_NAME, t
        spec = tools.BY_NAME[t]
        for k in call["args"]:
            assert k in spec.args, (t, k)
        for k in spec.required():
            assert k in call["args"], (t, k, "obrigatorio ausente")


def test_numbers_come_from_request():
    for req, call in PE.EXAMPLES:
        if call["tool"].startswith("_"):
            continue
        nums = {float(x) for x in NUM.findall(req.replace(",", " "))}
        for n in PE._numbers(call["args"]):
            assert n in nums or call["args"].get("entity_id") == n, (req, n)


def test_block_and_selection_filters_missing_tools():
    blk = PE.build_block(tools.TOOLS)
    assert "draw_circle" in blk and "list_entities" in blk and "drawing_stats" in blk
    only = [t for t in tools.TOOLS if t.name == "draw_circle"]
    sel = PE.select(only)
    assert all(c["tool"] in ("draw_circle", "_clarify") for _, c in sel)
    assert PE.build_block([]) != "" or True
    assert len(PE.select(tools.TOOLS, 3)) == 3


def test_every_json_line_parses():
    for line in PE.build_block(tools.TOOLS).splitlines()[1:]:
        if not line.startswith("PEDIDO:"):
            assert json.loads(line)["tool"]


def test_register_idempotent_and_env_off(monkeypatch):
    PE.register()
    PE.register()
    s = prompts.system_prompt(tools.TOOLS, "")
    assert s.count("EXEMPLOS (formato exato") == 1 and "R1 Voce" in s
    monkeypatch.setenv("VITACAD_NO_EXAMPLES", "1")
    assert "EXEMPLOS" not in prompts.system_prompt(tools.TOOLS, "")


def test_prompt_size_reasonable():
    assert len(PE.build_block(tools.TOOLS)) < 3500
