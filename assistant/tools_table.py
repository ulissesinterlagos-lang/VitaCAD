"""Assistente - tabela de entidades com UID (draw_entity_table) + roteamento PT-BR.

'desenhe uma tabela com a lista de uuid dos itens do projeto' -> tabela no desenho (previa + Aplicar):
completa (N, ID, TIPO, CAMADA, UID, DADOS) ou condensada (N, TIPO, UID abreviado).
- Por padrao a tabela vai ao lado direito do desenho (limite + 40); 'na origem 1000,1000' fixa o local.
- Entidades das camadas TABELA* ficam fora da lista (a tabela nao lista a si mesma).
- register() tambem remove o default 0,0 da origem das tabelas existentes (segmentos, pontos,
  matricula): antes elas caiam sobre o desenho em 0,0; agora vao ao lado, como pretendido.
Idempotente; registrado por assistant.boot.
"""
from __future__ import annotations

import math
import re
import unicodedata

from assistant import tools
from assistant.contract import ToolSpec, fld

KINDS = ["circle", "line", "polyline", "arc", "text", "hatch", "dimension", "insert"]
_KIND_STEMS = [("circul", "circle"), ("polilinh", "polyline"), ("linha", "line"), ("arco", "arc"),
               ("texto", "text"), ("hachur", "hatch"), ("cota", "dimension"), ("bloco", "insert")]
LABELS = {"circle": "CIRCULO", "line": "LINHA", "polyline": "POLILINHA", "arc": "ARCO", "text": "TEXTO",
          "hatch": "HACHURA", "dimension": "COTA", "insert": "BLOCO"}
ORIGIN_RX = re.compile(r"(?:origem|\bem\b|no ponto|\bponto\b|coordenadas?)\D{0,25}?(-?\d+(?:\.\d+)?)\s*[,;]\s*(-?\d+(?:\.\d+)?)")


def _data(e):
    pts = list(e.points)
    k = e.kind
    try:
        if k == "circle":
            return "C(%.3f; %.3f) R=%.3f" % (pts[0][0], pts[0][1], float(e.radius))
        if k == "line":
            return "L=%.3f" % math.dist(pts[0], pts[1])
        if k in ("polyline", "hatch"):
            closed = bool(getattr(e, "closed", False)) or k == "hatch"
            per = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
            if closed and len(pts) > 2:
                per += math.dist(pts[-1], pts[0])
                s = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
                        for i in range(len(pts)))
                return "%dv P=%.3f A=%.3f" % (len(pts), per, abs(s) / 2.0)
            return "%dv L=%.3f" % (len(pts), per)
        if k == "text":
            return str(getattr(e, "text", ""))[:24]
        if k == "insert":
            return str(getattr(e, "block_name", ""))
    except Exception:                                  # noqa: BLE001
        pass
    return "%d pts" % len(pts)


def _rows(ex, a):
    cond = a.get("style", "completa") == "condensada"
    ids = sorted(ex.adapter.selected) if a.get("selection_only") else sorted(ex.model.entities)
    kind, layer = a.get("kind", "any"), str(a.get("layer", "") or "").lower()
    n_uid = int(a.get("uid_chars", 0) or 0) or (8 if cond else 0)
    with_layer = a.get("with_layer", True) and not cond
    with_data = a.get("with_data", True) and not cond
    with_id = not cond
    rows = []
    for eid in ids:
        e = ex.model.entities.get(eid)
        if e is None or (kind != "any" and e.kind != kind) or (layer and e.layer.lower() != layer):
            continue
        if not a.get("include_tables") and e.layer.upper().startswith("TABELA"):
            continue
        uid = str(getattr(e, "uid", "") or "-")
        if n_uid > 0:
            uid = uid[:n_uid]
        r = [str(len(rows) + 1)] + ([str(eid)] if with_id else []) + [LABELS.get(e.kind, e.kind.upper())]
        if with_layer:
            r.append(e.layer)
        r.append(uid)
        if with_data:
            r.append(_data(e))
        rows.append(r)
    head = ["N"] + (["ID"] if with_id else []) + ["TIPO"] + (["CAMADA"] if with_layer else []) + ["UID"] \
        + (["DADOS"] if with_data else [])
    return head, rows


def h_entity_table(a, ex, dry):
    head, rows = _rows(ex, a)
    limit = int(a.get("limit", 100) or 100)
    if not rows:
        return {"error": "nenhuma entidade encontrada com esse filtro"}
    shown = rows[:limit]
    ox, oy = tools._origin(ex, a)
    if dry:
        return {"preview": "tabela de entidades com UID", "linhas": len(shown), "colunas": head,
                "truncada": len(rows) > limit, "origem": [round(ox, 3), round(oy, 3)]}
    ids = tools._draw_table(ex, [head] + shown, ox, oy, float(a.get("row_h", 8.0)), float(a.get("text_h", 3.0)))
    return {"entity_ids": ids, "linhas": len(shown)}


SPEC = ToolSpec(
    "draw_entity_table", "desenho", "Tabela no desenho com ID, tipo, camada, UID e dados das entidades",
    dict({"kind": fld("enum", "setting", "Tipo de entidade", default="any", choices=["any"] + KINDS),
          "style": fld("enum", "setting", "Estilo", default="completa", choices=["completa", "condensada"]),
          "layer": fld("string", "text", "Camada (vazio = todas)", default=""),
          "selection_only": fld("boolean", "setting", "Somente a selecao", default=False),
          "include_tables": fld("boolean", "setting", "Incluir entidades de tabelas", default=False),
          "with_layer": fld("boolean", "setting", "Coluna camada", default=True),
          "with_data": fld("boolean", "setting", "Coluna dados", default=True),
          "uid_chars": fld("integer", "setting", "Caracteres do UID (0 = padrao do estilo)", default=0, lo=0, hi=36),
          "limit": fld("integer", "setting", "Maximo de linhas", default=100, lo=1, hi=500)},
         **tools._ORIGIN, **tools._table_style()), True,
    example="desenhe uma tabela com a lista de uuid dos itens do projeto")


def strip_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", str(s)) if unicodedata.category(c) != "Mn")


def route_table(text):
    t = strip_accents(text).lower()
    if not re.search(r"\btabel\w*|\bquadro\b|\blista\b|\blistagem\b", t):
        return None
    cond = re.search(r"condensad|resumid|compact|enxut", t) is not None
    if not cond and not re.search(r"uuid|\buids?\b|identificador|\bentidades\b|\bitens\b|\bobjetos\b|\belementos\b", t):
        return None
    if re.search(r"segmento|ponto\b(?!\s*\d)|matricula|perimetr|roteiro|memorial", t) and not cond:
        return None
    args = {}
    if cond:
        args["style"] = "condensada"
    for stem, k in _KIND_STEMS:
        if re.search(r"\b" + stem, t):
            args["kind"] = k
            break
    if re.search(r"selecion", t):
        args["selection_only"] = True
    m = ORIGIN_RX.search(t)
    if m:
        args["origin_x"], args["origin_y"] = float(m.group(1)), float(m.group(2))
    return {"tool": "draw_entity_table", "args": args}


def register():
    for k in ("origin_x", "origin_y"):                 # sem default: a tabela vai ao lado do desenho
        tools._ORIGIN[k].pop("default", None)
    if SPEC.name not in tools.BY_NAME:
        tools.TOOLS.append(SPEC)
        tools.HANDLERS[SPEC.name] = h_entity_table
        tools.BY_NAME[SPEC.name] = SPEC
    try:
        from assistant import runtime
        if not getattr(runtime, "_table_rule_wrapped", False):
            orig = runtime.rule_decide

            def rule_decide(text, ex, _orig=orig):
                r = route_table(text)
                return r if r is not None else _orig(text, ex)

            runtime.rule_decide = rule_decide
            runtime._table_rule_wrapped = True
    except Exception:                                  # noqa: BLE001
        pass
