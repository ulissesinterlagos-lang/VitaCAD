"""VitaCAD Assistente - calculadora restrita (unica via legal de gerar numeros).

Sem import, sem atributo, sem subscript, sem lambda, sem compreensao.
Apenas aritmetica e funcoes matematicas da lista branca.
"""
from __future__ import annotations

import ast
import math
import re

MAX_LEN = 220
MAX_NODES = 140

FUNCS = {
    "abs": abs, "round": round, "min": min, "max": max, "int": int, "float": float,
    "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "asin": math.asin, "acos": math.acos, "atan": math.atan, "atan2": math.atan2,
    "hypot": math.hypot, "degrees": math.degrees, "radians": math.radians,
    "floor": math.floor, "ceil": math.ceil, "log": math.log, "log10": math.log10,
    "exp": math.exp, "pow": pow, "fmod": math.fmod,
}
CONSTS = {"pi": math.pi, "e": math.e, "tau": math.tau}

_NODES = (
    ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Call, ast.Name,
    ast.Load, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod,
    ast.Pow, ast.USub, ast.UAdd,
)


class SandboxError(ValueError):
    pass


def calc(expression: str):
    s = str(expression or "").strip()
    if not s:
        raise SandboxError("expressao vazia")
    if len(s) > MAX_LEN:
        raise SandboxError("expressao longa demais")
    if s.count(",") >= 1 and "." not in s and "(" not in s:
        s = re.sub(r"(?<=\d),(?=\d)", ".", s)
    try:
        tree = ast.parse(s, mode="eval")
    except SyntaxError as exc:
        raise SandboxError("sintaxe invalida: " + str(exc.msg))
    nodes = list(ast.walk(tree))
    if len(nodes) > MAX_NODES:
        raise SandboxError("expressao complexa demais")
    for nd in nodes:
        if not isinstance(nd, _NODES):
            raise SandboxError("operacao proibida: " + type(nd).__name__)
        if isinstance(nd, ast.Name):
            if nd.id not in FUNCS and nd.id not in CONSTS:
                raise SandboxError("nome nao permitido: " + nd.id)
        if isinstance(nd, ast.Call):
            if not isinstance(nd.func, ast.Name) or nd.func.id not in FUNCS:
                raise SandboxError("funcao nao permitida")
            if nd.keywords:
                raise SandboxError("argumento nomeado proibido")
        if isinstance(nd, ast.Constant) and not isinstance(nd.value, (int, float)):
            raise SandboxError("constante nao numerica")
        if isinstance(nd, ast.BinOp) and isinstance(nd.op, ast.Pow):
            if isinstance(nd.right, ast.Constant) and abs(nd.right.value) > 64:
                raise SandboxError("expoente excessivo")
    env = {"__builtins__": {}}
    env.update(FUNCS)
    env.update(CONSTS)
    try:
        val = eval(compile(tree, "<calc>", "eval"), env, {})
    except Exception as exc:
        raise SandboxError("falha no calculo: " + str(exc))
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise SandboxError("resultado nao numerico")
    if not math.isfinite(float(val)):
        raise SandboxError("resultado nao finito")
    return float(val)
