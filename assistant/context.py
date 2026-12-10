"""VitaCAD Assistente - contexto factual compacto (modelos pequenos exigem pouco)."""
from __future__ import annotations

import json

PROFILES = {
    "minimo": {"selection": 4, "points": 0, "parcels": 0, "layers": 0,
               "tools": "compact", "budget": 900},
    "padrao": {"selection": 8, "points": 12, "parcels": 8, "layers": 6,
               "tools": "compact", "budget": 1600},
    "detalhado": {"selection": 16, "points": 40, "parcels": 24, "layers": 20,
                  "tools": "full", "budget": 3000},
}


def estimate_tokens(text):
    return int(len(str(text)) / 3.4) + 1


def _pt(p):
    return [round(float(p[0]), 4), round(float(p[1]), 4)]


def build(model, adapter, state, profile="padrao", max_tools=None):
    cfg = PROFILES.get(profile, PROFILES["padrao"])
    ctx = {"units": "metro", "current_layer": getattr(model, "current_layer", "0"),
           "active_command": getattr(state, "active_command", None),
           "entity_count": len(getattr(model, "entities", {}))}
    b = model.bounds() if hasattr(model, "bounds") else None
    if b:
        ctx["bounds"] = [round(float(v), 3) for v in b]
    sel = sorted(getattr(adapter, "selected", set()))[:cfg["selection"]]
    ctx["selection"] = []
    for eid in sel:
        e = model.entities.get(eid)
        if e is None:
            continue
        item = {"entity_id": eid, "kind": e.kind, "layer": e.layer}
        if e.kind == "insert":
            item["block"] = getattr(e, "block_name", "")
        if e.kind == "circle":
            item["center"] = _pt(e.points[0])
            item["radius"] = round(float(e.radius), 4)
        elif e.kind == "text":
            item["text"] = e.text[:40]
            item["pos"] = _pt(e.points[0])
        else:
            item["n_vertices"] = len(e.points)
            item["vertices"] = [_pt(p) for p in e.points[:8]]
            item["closed"] = bool(getattr(e, "closed", False))
        ctx["selection"].append(item)
    if cfg["layers"]:
        ctx["layers"] = list(getattr(model, "layer_order", []))[:cfg["layers"]]
    pts = getattr(model, "survey_points", {})
    if cfg["points"] and pts:
        ctx["points"] = [{"name": k, "E": round(pts[k].x, 4), "N": round(pts[k].y, 4),
                          "Z": round(pts[k].z, 4)}
                         for k in sorted(pts)[:cfg["points"]]]
        ctx["point_total"] = len(pts)
    reg = getattr(model, "registry", None)
    if cfg["parcels"] and reg is not None and reg.parcels:
        ctx["parcels"] = [{"key": k, "area_m2": round(reg.parcels[k].area_m2, 3),
                           "n_vertices": len(reg.parcels[k].perimeter)}
                          for k in reg.keys()[:cfg["parcels"]]]
        ctx["parcel_total"] = len(reg.parcels)
    surf = getattr(model, "surfaces2", None) or getattr(model, "surfaces", None) or {}
    if surf:
        ctx["surfaces"] = sorted(surf)[:6]
    if getattr(model, "layouts", None):
        ctx["layouts"] = sorted(model.layouts)[:6]
    return ctx


def render(ctx, tools, mode="compact"):
    if mode == "full":
        cat = [t.schema_json() for t in tools]
    else:
        cat = [{"tool": t.name, "args": {k: (v["type"] + (":" + v.get("ref_kind", "")
                                             if v.get("ref_kind") else ""))
                                        for k, v in t.args.items()},
                "req": t.required(), "mut": t.mutating} for t in tools]
    return ("CONTEXTO" + chr(10) + json.dumps(ctx, ensure_ascii=False, sort_keys=True)
            + chr(10) + "FERRAMENTAS" + chr(10)
            + json.dumps(cat, ensure_ascii=False, sort_keys=True))


def budget_warning(text, profile="padrao"):
    cfg = PROFILES.get(profile, PROFILES["padrao"])
    n = estimate_tokens(text)
    if n > cfg["budget"]:
        return ("AVISO: contexto ~" + str(n) + " tokens excede o orcamento "
                + str(cfg["budget"]) + " do perfil " + profile
                + ". Modelos de 1-3B degradam: use perfil minimo ou reduza a selecao.")
    return "contexto ~" + str(n) + " tokens (orcamento " + str(cfg["budget"]) + ")"
