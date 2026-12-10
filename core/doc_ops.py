"""VitaCAD - operacoes de documento (Novo / limites / fingerprint). Sem Qt."""
from __future__ import annotations

import hashlib
import math
import os

_DOC_ATTRS = ("dxf_units",)

# Espaco de modelo: cobre o planeta em UTM/Mercator (Alasca <-> Russia, polo a polo) com folga.
WORLD_MERCATOR_HALF = 20037508.342789244        # metade da circunferencia equatorial (m)
WORLD_HALF = 5.0e7                              # meia-largura minima do sceneRect (m)


def blank_model(model):
    """Reinicia o MESMO objeto de modelo (referencias de paineis/adaptador continuam validas)."""
    old = dict(model.__dict__)
    type(model).__init__(model)
    fresh = set(model.__dict__)
    for k, v in old.items():
        if k not in fresh and k not in _DOC_ATTRS:
            model.__dict__[k] = v
    if hasattr(model, "add_layer"):
        model.add_layer("0")
    model.current_layer = "0"
    return model


def entity_bounds(model, e):
    try:
        b = model.bbox(e)
    except Exception:
        pts = list(getattr(e, "points", []) or [])
        if not pts:
            return None
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        b = (min(xs), min(ys), max(xs), max(ys))
    return b if all(math.isfinite(v) for v in b) else None


def drawing_bounds(model, ids=None):
    boxes = [b for eid, e in model.entities.items() if ids is None or eid in ids
             for b in [entity_bounds(model, e)] if b is not None]
    if not boxes:
        return None
    return (min(b[0] for b in boxes), min(b[1] for b in boxes),
            max(b[2] for b in boxes), max(b[3] for b in boxes))


def scene_rect_around(cx, cy, half=WORLD_HALF):
    """(x, y, w, h): mesma condicao inicial do programa (2e6 x 2e6), centrada no desenho."""
    return (cx - half, cy - half, 2.0 * half, 2.0 * half)


def scene_rect_covering(x, y, w, h, min_half=WORLD_HALF):
    """(x, y, w, h) de um sceneRect quadrado centrado no retangulo dado e que o cobre com folga.
    Evita enquadrar desenhos distantes da origem (UTM ~ 7.9e6) fora do sceneRect fixo de +-1e6."""
    cx, cy = x + w / 2.0, y + h / 2.0
    half = max(float(min_half), 8.0 * max(abs(w), abs(h), 1.0))
    return (cx - half, cy - half, 2.0 * half, 2.0 * half)


def display_name(path):
    return os.path.basename(path) if path else "Sem titulo"


def fingerprint(model) -> str:
    h = hashlib.blake2b(digest_size=16)
    for eid in sorted(model.entities):
        e = model.entities[eid]
        h.update(repr((eid, e.kind, tuple((round(x, 6), round(y, 6)) for x, y in e.points),
                       round(e.radius, 6), bool(e.closed), e.layer, e.text, round(e.height, 4),
                       round(e.rotation, 4), getattr(e, "block_name", ""), getattr(e, "scale", 1.0),
                       getattr(e, "color", ""), getattr(e, "linetype", ""), e.pattern)).encode("utf-8", "replace"))
    h.update(repr(sorted(model.layers)).encode())
    h.update(repr(sorted(getattr(model, "blocks", {}) or {})).encode())
    reg = getattr(model, "registry", None)
    if reg is not None and hasattr(reg, "keys"):
        try:
            h.update(repr(sorted(reg.keys)).encode())
        except Exception:
            pass
    return h.hexdigest()
