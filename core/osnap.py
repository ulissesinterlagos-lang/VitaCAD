"""Provider de OSNAP injetado no viewport."""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF

from cad_viewport import OsnapHit

PRIORITY = {"intersection": 0, "endpoint": 1, "midpoint": 2,
            "center": 3, "quadrant": 4, "nearest": 5}


def make_provider(model, state):
    def provider(pos: QPointF, radius: float):
        if not state.osnap:
            return None
        modes = set(state.osnap_modes)
        px, py = pos.x(), pos.y()
        best, best_key = None, None
        for e in model.entities.values():
            if hasattr(model, "is_visible") and not model.is_visible(e):
                continue
            for kind, (x, y) in model.snap_points(e):
                if kind not in modes:
                    continue
                d = math.hypot(x - px, y - py)
                if d > radius:
                    continue
                key = (PRIORITY.get(kind, 9), d)
                if best_key is None or key < best_key:
                    best_key, best = key, OsnapHit(kind, QPointF(x, y), e.id)
        return best
    return provider
