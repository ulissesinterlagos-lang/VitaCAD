# -*- coding: utf-8 -*-
"""VitaCAD - blocos (insert) na ponte GeoPackage (Onda 1D+). Sem Qt. Chamado por core/gpkg_bridge.py.

Exportar: cada INSERT vira um ponto em vc_pontos (kind "insert"; props: block, scale, rotation) e as DEFINICOES dos blocos usados
(com blocos aninhados) vao em vitacad_meta["blocks"] (JSON). Importar: o ponto volta a ser INSERT; se o bloco nao existe no desenho,
a definicao guardada no arquivo e recriada (inclusive aninhados); se existe e e diferente, a do desenho e mantida (aviso).
Insert cujo bloco nao esta no desenho nem no arquivo e ignorado (relatorio de perdas). Sem reprojecao. Na tela do QGIS aparece so o
ponto de insercao (a geometria do bloco nao e exportada como feicoes).
"""
from __future__ import annotations

import dataclasses
import json
import math

EPS = 1e-9


def _fields():
    from model.cad_model_ext import EntityEx
    return [f.name for f in dataclasses.fields(EntityEx) if f.name != "id"]


def serialize_template(t):
    d = {}
    for name in _fields():
        v = getattr(t, name, None)
        if name == "points":
            v = [[float(x), float(y)] for x, y in (v or [])]
        d[name] = v
    return d


def block_signature(bd):
    return json.dumps({"base": [float(bd.base_point[0]), float(bd.base_point[1])],
                       "entities": [serialize_template(t) for t in bd.entities]}, sort_keys=True, separators=(",", ":"))


def _deps(model, names):
    out, todo = [], list(names)
    while todo:
        n = todo.pop()
        if n in out or n not in model.blocks:
            continue
        out.append(n)
        todo += [t.block_name for t in model.blocks[n].entities if t.kind == "insert" and t.block_name]
    return sorted(out)


def dumps_blocks(model):
    """JSON {nome: {base, description, entities}} dos blocos usados por inserts (e seus aninhados)."""
    blocks = getattr(model, "blocks", None)
    if not blocks:
        return "{}"
    used = {e.block_name for e in model.entities.values() if e.kind == "insert" and e.block_name}
    out = {}
    for n in _deps(model, used):
        bd = blocks[n]
        out[n] = {"base": [float(bd.base_point[0]), float(bd.base_point[1])], "description": bd.description or "",
                  "entities": [serialize_template(t) for t in bd.entities]}
    return json.dumps(out, separators=(",", ":"), ensure_ascii=False)


def loads_blocks(raw, rep=None):
    if not raw:
        return {}
    try:
        d = json.loads(raw)
        if isinstance(d, dict):
            return {str(k): v for k, v in d.items() if isinstance(v, dict) and isinstance(v.get("entities"), list)}
    except (ValueError, TypeError):
        pass
    if rep is not None:
        rep.warn("definicoes de blocos (vitacad_meta/blocks) ilegiveis; inserts so entram se o bloco ja existir no desenho")
    return {}


# ------------------------------------------------------------------ exportar
def insert_features(e, uid, rep):
    from core.gpkg_bridge import _cols, _finite
    pts = list(e.points or [])
    name = str(getattr(e, "block_name", "") or "")
    if not name or len(pts) < 1 or not _finite(pts[:1]):
        rep.skip("bloco (insert) invalido")
        return []
    cols = _cols(e, "insert", uid)
    cols["props"] = json.dumps({"block": name, "scale": float(e.scale or 1.0), "rotation": float(e.rotation or 0.0)},
                               separators=(",", ":"), ensure_ascii=False)
    rep.note("blocos (insert) exportados como pontos de insercao em vc_pontos; as definicoes ficam em vitacad_meta (a geometria do bloco nao vira feicao)")
    return [("vc_pontos", uid, {"type": "Point", "coordinates": (float(pts[0][0]), float(pts[0][1]))}, cols, None)]


# ------------------------------------------------------------------ importar
def insert_spec(base, coords, extra, rep, where):
    name = str(extra.get("block") or "").strip()
    if not name:
        rep.warn("%s: insert sem nome de bloco; ignorado" % where)
        rep.skip("bloco (insert) invalido")
        return None
    try:
        scale = float(extra.get("scale", 1.0))
        rot = float(extra.get("rotation", 0.0))
    except (TypeError, ValueError):
        scale, rot = 1.0, 0.0
        rep.warn("%s: escala/rotacao do insert ilegiveis; usado 1 e 0" % where)
    if not math.isfinite(scale) or scale == 0 or not math.isfinite(rot):
        scale, rot = 1.0, 0.0
        rep.warn("%s: escala/rotacao do insert invalidas; usado 1 e 0" % where)
    base.update(kind="insert", points=[(coords[0], coords[1])], block=name, scale=scale, rotation=rot)
    return base


def same_insert(e, s):
    return (e.block_name == s["block"] and abs((e.scale or 1.0) - s["scale"]) <= EPS and abs(e.rotation - s["rotation"]) <= EPS)


def _has_api(model):
    return hasattr(model, "blocks") and hasattr(model, "insert")


def filter_resolvable(model, specs, rep):
    """Tira do plano os inserts cujo bloco nao existe no desenho nem no arquivo; avisa diferencas de definicao."""
    out, warned = [], set()
    for s in specs:
        if s["kind"] != "insert":
            out.append(s)
            continue
        name, defs = s["block"], s.get("block_defs") or {}
        if not _has_api(model):
            rep.skip("bloco (insert): modelo sem blocos")
            continue
        if name in model.blocks:
            if name in defs and name not in warned and _file_sig(defs[name]) != block_signature(model.blocks[name]):
                rep.warn("bloco %s: a definicao do arquivo difere da do desenho; mantida a do desenho" % name)
                warned.add(name)
            out.append(s)
        elif name in defs:
            out.append(s)
        else:
            rep.warn("bloco %s: sem definicao no desenho nem no arquivo; insert ignorado" % name)
            rep.skip("bloco (insert) sem definicao")
    return out


def _file_sig(d):
    try:
        return json.dumps({"base": [float(d["base"][0]), float(d["base"][1])], "entities": d["entities"]},
                          sort_keys=True, separators=(",", ":"))
    except (KeyError, TypeError, ValueError, IndexError):
        return ""


def _template(i, d):
    from model.cad_model_ext import EntityEx
    names = {f.name for f in dataclasses.fields(EntityEx)}
    kw = {k: v for k, v in d.items() if k in names and k != "id"}
    kw["points"] = [(float(p[0]), float(p[1])) for p in kw.get("points", [])]
    kw.setdefault("kind", "line")
    return EntityEx(id=-i - 1, **kw)


def ensure_block(model, s, _seen=None):
    """Garante que o bloco do insert exista no desenho (recria a definicao do arquivo, com aninhados). True se existe."""
    from model.cad_model_ext import BlockDef
    name = s["block"] if isinstance(s, dict) else s
    defs = (s.get("block_defs") or {}) if isinstance(s, dict) else {}
    if name in model.blocks:
        return True
    _seen = _seen or set()
    d = defs.get(name)
    if d is None or name in _seen:
        return False
    _seen.add(name)
    templates = [_template(i, t) for i, t in enumerate(d["entities"])]
    for t in templates:
        if t.kind == "insert" and t.block_name:
            ensure_block(model, {"block": t.block_name, "block_defs": defs}, _seen)
        lays = getattr(model, "layers", None)
        if isinstance(lays, dict) and hasattr(model, "add_layer"):
            model.add_layer(t.layer)
    model.blocks[name] = BlockDef(name, (float(d["base"][0]), float(d["base"][1])), templates, str(d.get("description", "")))
    return True


def create_insert(model, s):
    if not ensure_block(model, s):
        raise ValueError("bloco %s sem definicao" % s["block"])
    eid = model.insert(s["block"], s["points"][0], s["scale"], s["rotation"])
    if eid is None:
        raise ValueError("nao foi possivel inserir o bloco %s" % s["block"])
    return eid
