"""Assistente - ferramenta de consulta list_entities (registrada em tempo de execucao).

Importar este modulo registra a ferramenta no catalogo fechado (tools.TOOLS/HANDLERS/BY_NAME) e
instala o roteamento PT-BR em assistant.runtime. Idempotente.
"""
from __future__ import annotations

from assistant import tools
from assistant.contract import ToolSpec, fld
from core import list_ops as LO

NAME = "list_entities"


def h_list_entities(a, ex, dry):
    kind = str(a.get("kind", "any") or "any")
    layer = str(a.get("layer", "") or "")
    sel_only = bool(a.get("selection_only", False))
    limit = int(a.get("limit", 50) or 50)
    ids = set(ex.adapter.selected) if sel_only else None
    found = LO.select_ids(ex.model, ids, kind, layer)
    rows = [LO.entity_data(ex.model, i, vertex_limit=12) for i in found[:limit]]
    out = {"count": len(found), "by_kind": LO.summary(ex.model, found), "entities": rows,
           "truncated": len(found) > limit}
    if layer:
        out["layer_filter"] = layer
    if sel_only:
        out["selection_only"] = True
    return out


SPEC = ToolSpec(NAME, "consulta",
                "Lista entidades (tipo, camada, selecao) com centro/raio/vertices/comprimento/area e conta por tipo",
                {"kind": fld("enum", "setting", "Tipo de entidade", default="any", choices=["any"] + LO.KINDS),
                 "layer": fld("string", "text", "Camada (vazio = todas)", default=""),
                 "selection_only": fld("boolean", "setting", "Somente a selecao atual", default=False),
                 "limit": fld("integer", "setting", "Maximo de entidades devolvidas", default=50, lo=1, hi=500)},
                example="liste os circulos com a coordenada do centro")


def register():
    if NAME not in tools.BY_NAME:
        tools.TOOLS.append(SPEC)
        tools.HANDLERS[NAME] = h_list_entities
        tools.BY_NAME[NAME] = SPEC
    try:
        from assistant import runtime
        if not getattr(runtime, "_list_rule_wrapped", False):
            orig = runtime.rule_decide

            def rule_decide(text, ex, _orig=orig):
                r = LO.route_text(text)
                if r is not None:
                    return {"tool": NAME, "args": {"kind": r["kind"], "selection_only": r["selection_only"],
                                                   "limit": 100}}
                return _orig(text, ex)

            runtime.rule_decide = rule_decide
            runtime._list_rule_wrapped = True
    except Exception:                          # noqa: BLE001
        pass


register()


# extensoes do assistente: desenho por coordenadas, procedencia e protecao do backend
try:
    from assistant import boot  # noqa: F401
except Exception as _exc:  # noqa: BLE001
    print("VitaCAD: assistant.boot indisponivel:", _exc)
