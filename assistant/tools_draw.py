"""Assistente - ferramentas de desenho por coordenadas + roteamento PT-BR + rastreio de 'x,y'.

draw_rectangle / draw_circle / draw_line_xy (mutantes: previa + Aplicar/Descartar, com Ctrl+Z).
Importado por assistant.tools_list.register(); idempotente.
"""
from __future__ import annotations

import math
import re
import unicodedata

from assistant import tools
from assistant.contract import Ledger, ToolSpec, fld


def strip_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", str(s)) if unicodedata.category(c) != "Mn")


def _layer_check(ex, layer):
    if layer and layer not in ex.model.layers:
        return {"error": "camada inexistente: " + str(layer)}
    return None


def _with_layer(ex, layer, fn):
    prev = ex.model.current_layer
    if layer:
        ex.model.current_layer = layer
    try:
        return fn()
    finally:
        ex.model.current_layer = prev


def h_rect(a, ex, dry):
    w, h = float(a["width"]), float(a["height"])
    x, y = float(a.get("x", 0.0)), float(a.get("y", 0.0))
    if w <= 0 or h <= 0:
        return {"error": "largura e altura devem ser maiores que zero"}
    err = _layer_check(ex, a.get("layer", ""))
    if err:
        return err
    x0, y0 = (x - w / 2.0, y - h / 2.0) if a.get("centered") else (x, y)
    p1, p2 = (x0, y0), (x0 + w, y0 + h)
    if dry:
        return {"preview": "retangulo" if abs(w - h) > 1e-9 else "quadrado", "largura": round(w, 4),
                "altura": round(h, 4), "canto_inferior_esquerdo": [round(x0, 4), round(y0, 4)],
                "canto_superior_direito": [round(p2[0], 4), round(p2[1], 4)], "area": round(w * h, 4)}
    eid = _with_layer(ex, a.get("layer", ""), lambda: ex.model.rect(p1, p2))
    return {"entity_id": eid, "vertices": 4, "area": round(w * h, 4)}


def h_circle(a, ex, dry):
    r = a.get("radius")
    d = a.get("diameter")
    if r is None and d is None:
        return {"error": "informe radius ou diameter"}
    r = float(r) if r is not None else float(d) / 2.0
    x, y = float(a.get("x", 0.0)), float(a.get("y", 0.0))
    if r <= 0:
        return {"error": "raio deve ser maior que zero"}
    err = _layer_check(ex, a.get("layer", ""))
    if err:
        return err
    if dry:
        return {"preview": "circulo", "centro": [round(x, 4), round(y, 4)], "raio": round(r, 4),
                "area": round(math.pi * r * r, 4)}
    eid = _with_layer(ex, a.get("layer", ""), lambda: ex.model.circle((x, y), r))
    return {"entity_id": eid, "raio": round(r, 4)}


def h_line_xy(a, ex, dry):
    p, q = (float(a["x1"]), float(a["y1"])), (float(a["x2"]), float(a["y2"]))
    if math.dist(p, q) <= 0:
        return {"error": "pontos coincidentes"}
    err = _layer_check(ex, a.get("layer", ""))
    if err:
        return err
    if dry:
        return {"preview": "linha", "de": list(p), "para": list(q), "comprimento": round(math.dist(p, q), 4)}
    eid = _with_layer(ex, a.get("layer", ""), lambda: ex.model.line(p, q))
    return {"entity_id": eid, "comprimento": round(math.dist(p, q), 4)}


_LAYER = fld("string", "text", "Camada (vazio = atual)", default="")
SPECS = [
    ToolSpec("draw_rectangle", "desenho", "Desenha retangulo/quadrado por canto (ou centro), largura e altura",
             {"width": fld("number", "fact", "Largura", True, lo=1e-9),
              "height": fld("number", "fact", "Altura", True, lo=1e-9),
              "x": fld("number", "fact", "X do canto (ou centro)", default=0.0),
              "y": fld("number", "fact", "Y do canto (ou centro)", default=0.0),
              "centered": fld("boolean", "setting", "x,y e o centro", default=False), "layer": _LAYER}, True,
             example="desenhe um quadrado com 30,30 na origem 0,0"),
    ToolSpec("draw_circle", "desenho", "Desenha circulo por centro e raio (ou diametro)",
             {"radius": fld("number", "fact", "Raio", lo=1e-9),
              "diameter": fld("number", "fact", "Diametro", lo=1e-9),
              "x": fld("number", "fact", "X do centro", default=0.0),
              "y": fld("number", "fact", "Y do centro", default=0.0), "layer": _LAYER}, True,
             example="desenhe um circulo de raio 5 em 10,20"),
    ToolSpec("draw_line_xy", "desenho", "Desenha linha entre duas coordenadas",
             {"x1": fld("number", "fact", "X inicial", True), "y1": fld("number", "fact", "Y inicial", True),
              "x2": fld("number", "fact", "X final", True), "y2": fld("number", "fact", "Y final", True),
              "layer": _LAYER}, True, example="desenhe uma linha de 0,0 a 10,10"),
]
HANDLERS = {"draw_rectangle": h_rect, "draw_circle": h_circle, "draw_line_xy": h_line_xy}

# ------------------------------------------------------------------ roteamento PT-BR
_N = r"-?\d+(?:\.\d+)?"
_VERB = re.compile(r"\b(desenh|crie|criar|cria|trac|faca|fazer|insira|inserir|adicion|gere|gerar)")
_PAIR = re.compile(r"(" + _N + r")\s*(?:[,;x]|\bpor\b)\s*(" + _N + r")")
_ORIGIN = re.compile(r"\b(?:origem|em|no ponto|ponto|centro|canto)\b\D{0,14}?(" + _N + r")\s*[,;]\s*(" + _N + r")")


def _clar(q):
    return {"tool": "_clarify", "args": {"question": q}}


def route_draw(text):
    t = strip_accents(text).lower()
    if not _VERB.search(t) or re.search(r"\b(tabela|quadro|roteiro|memorial|norte|cota|hachura|relatorio|texto)\b", t):
        return None
    kinds = [("quadrado", "sq"), ("retangulo", "rect"), ("circulo", "circ"), ("circunferencia", "circ"),
             ("linha", "line")]
    kind = next((k for w, k in kinds if re.search(r"\b" + w, t)), None)
    if kind is None:
        return None
    if kind == "line":
        pr = [(float(a), float(b)) for a, b in _PAIR.findall(t)]
        if len(pr) < 2:
            return _clar("Informe os dois pontos da linha (ex.: de 0,0 a 10,10).")
        return {"tool": "draw_line_xy", "args": {"x1": pr[0][0], "y1": pr[0][1], "x2": pr[1][0], "y2": pr[1][1]}}
    org = _ORIGIN.search(t)
    if org:
        ox, oy = float(org.group(1)), float(org.group(2))
        rest = t[:org.start()] + " " + t[org.end():]
    else:
        ox = oy = 0.0
        rest = t
    if org is None and "origem" not in t:
        ox = oy = None                                   # sem local explicito: usa o padrao (0,0)
    pos = {} if ox is None else {"x": ox, "y": oy}
    if kind in ("sq", "rect"):
        pm = _PAIR.search(rest)
        if pm:
            w, h = float(pm.group(1)), float(pm.group(2))
        else:
            m1 = re.search(r"\b(?:lado|de|com)\D{0,8}(" + _N + r")", rest) or re.search(r"(" + _N + r")", rest)
            if kind == "rect" or not m1:
                return _clar("Informe largura e altura (ex.: 30x20)." if kind == "rect" else "Informe o lado do quadrado.")
            w = h = float(m1.group(1))
        args = {"width": w, "height": h, **pos}
        if re.search(r"centrad|centralizad", t):
            args["centered"] = True
        return {"tool": "draw_rectangle", "args": args}
    mr = re.search(r"raio\D{0,8}(" + _N + r")", rest)
    md = re.search(r"diametro\D{0,8}(" + _N + r")", rest)
    if mr:
        return {"tool": "draw_circle", "args": {"radius": float(mr.group(1)), **pos}}
    if md:
        return {"tool": "draw_circle", "args": {"diameter": float(md.group(1)), **pos}}
    return _clar("Informe o raio ou o diametro do circulo.")


# ------------------------------------------------------------------ procedencia de "30,30"
_COMMA_PAIR = re.compile(r"(-?\d+(?:\.\d+)?)\s*[,;x]\s*(-?\d+(?:\.\d+)?)")


def register():
    for s in SPECS:
        if s.name not in tools.BY_NAME:
            tools.TOOLS.append(s)
            tools.HANDLERS[s.name] = HANDLERS[s.name]
            tools.BY_NAME[s.name] = s
    if not getattr(Ledger, "_pairs_wrapped", False):
        orig_add_text = Ledger.add_text

        def add_text(self, text, source="user_text"):
            n = orig_add_text(self, text, source)
            for m in _COMMA_PAIR.finditer(str(text or "")):      # '30,30' tambem vale como 30 e 30
                for g in (1, 2):
                    self.add(float(m.group(g)), source, m.group(0))
                    n += 1
            return n

        Ledger.add_text = add_text
        Ledger._pairs_wrapped = True
    try:
        from assistant import runtime
        if not getattr(runtime, "_draw_rule_wrapped", False):
            orig = runtime.rule_decide

            def rule_decide(text, ex, _orig=orig):
                r = route_draw(text)
                return r if r is not None else _orig(text, ex)

            runtime.rule_decide = rule_decide
            runtime._draw_rule_wrapped = True
    except Exception:                                          # noqa: BLE001
        pass
