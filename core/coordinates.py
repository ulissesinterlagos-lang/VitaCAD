"""Parser de coordenadas: x,y | @dx,dy | @d<ang | d<ang | #x,y | DDE."""
from __future__ import annotations

import math
import re

NUM = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
_RE_XY = re.compile(rf"^(?P<x>{NUM})\s*,\s*(?P<y>{NUM})(?:\s*,\s*(?P<z>{NUM}))?$")
_RE_REL = re.compile(rf"^@\s*(?P<x>{NUM})\s*,\s*(?P<y>{NUM})(?:\s*,\s*(?P<z>{NUM}))?$")
_RE_POL = re.compile(rf"^@\s*(?P<d>{NUM})\s*<\s*(?P<a>{NUM})$")
_RE_APOL = re.compile(rf"^(?P<d>{NUM})\s*<\s*(?P<a>{NUM})$")
_RE_ABS = re.compile(rf"^#\s*(?P<x>{NUM})\s*,\s*(?P<y>{NUM})$")
_RE_DDE = re.compile(rf"^(?P<d>{NUM})$")


class CoordinateError(ValueError):
    pass


def parse(text: str, base=None, cursor_dir=None):
    s = (text or "").strip()
    if not s:
        raise CoordinateError("Entrada vazia.")
    m = _RE_REL.match(s)
    if m:
        bx, by = base or (0.0, 0.0)
        return bx + float(m["x"]), by + float(m["y"])
    m = _RE_ABS.match(s) or _RE_XY.match(s)
    if m:
        return float(m["x"]), float(m["y"])
    m = _RE_POL.match(s)
    if m:
        bx, by = base or (0.0, 0.0)
        d, a = float(m["d"]), math.radians(float(m["a"]))
        return bx + d * math.cos(a), by + d * math.sin(a)
    m = _RE_APOL.match(s)
    if m:
        d, a = float(m["d"]), math.radians(float(m["a"]))
        return d * math.cos(a), d * math.sin(a)
    m = _RE_DDE.match(s)
    if m:
        if base is None or cursor_dir is None:
            raise CoordinateError("Distancia direta exige ponto base e direcao do cursor.")
        d, a = float(m["d"]), math.radians(cursor_dir)
        return base[0] + d * math.cos(a), base[1] + d * math.sin(a)
    raise CoordinateError(f"Coordenada invalida: {text!r}")
