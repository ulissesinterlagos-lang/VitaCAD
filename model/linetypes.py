"""Tipos de linha e espessuras normalizadas (sem Qt)."""
from __future__ import annotations

LINETYPES: dict[str, list[float]] = {
    "CONTINUOUS": [], "DASHED": [6.0, 3.0], "HIDDEN": [3.0, 2.0],
    "CENTER": [14.0, 3.0, 3.0, 3.0], "DASHDOT": [9.0, 3.0, 1.0, 3.0],
    "PHANTOM": [14.0, 3.0, 3.0, 3.0, 3.0, 3.0], "DOTTED": [0.6, 2.6],
}
LINEWEIGHTS = [0.00, 0.05, 0.09, 0.13, 0.15, 0.18, 0.20, 0.25,
               0.30, 0.35, 0.40, 0.50, 0.60, 0.70, 0.80, 1.00, 1.40, 2.00]
BY_VALUES = ("BYLAYER", "BYBLOCK")


def pattern(name: str, ltscale: float = 1.0) -> list[float]:
    return [max(0.25, v * float(ltscale)) for v in LINETYPES.get(name, [])]


def weight_px(mm: float) -> int:
    return max(1, int(round(float(mm) * 4.0)))
