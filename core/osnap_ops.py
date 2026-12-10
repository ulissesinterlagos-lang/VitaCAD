# -*- coding: utf-8 -*-
"""VitaCAD - catalogo de modos de snap de objeto (OSNAP) e conversoes. Sem Qt.

Bits compativeis com a variavel OSMODE do AutoCAD (1 end, 2 mid, 4 cen, 8 nod, 16 qua, 32 int, 64 ins, 128 per,
256 tan, 512 nea; 16384 = snap de objeto DESLIGADO).
"""
from __future__ import annotations

import json

# (chave, bit, rotulo PT, rotulo EN, abreviacao, precisa de ponto-base, descricao)
MODES = [
    ("endpoint", 1, "Ponto final", "Endpoint", "END", False, "Extremos de linhas, polilinhas e arcos"),
    ("midpoint", 2, "Ponto medio", "Midpoint", "MID", False, "Meio de cada segmento"),
    ("center", 4, "Centro", "Center", "CEN", False, "Centro de circulos"),
    ("node", 8, "No (ponto)", "Node", "NOD", False, "Pontos topograficos (PT)"),
    ("quadrant", 16, "Quadrante", "Quadrant", "QUA", False, "0, 90, 180 e 270 graus do circulo"),
    ("intersection", 32, "Intersecao", "Intersection", "INT", False, "Cruzamento entre linhas, polilinhas e circulos"),
    ("insertion", 64, "Insercao", "Insertion", "INS", False, "Ponto de insercao de blocos"),
    ("perpendicular", 128, "Perpendicular", "Perpendicular", "PER", True, "Pe da perpendicular desde o ultimo ponto"),
    ("tangent", 256, "Tangente", "Tangent", "TAN", True, "Tangente ao circulo desde o ultimo ponto"),
    ("nearest", 512, "Mais proximo", "Nearest", "NEA", False, "Ponto mais proximo sobre o objeto"),
]
KEYS = tuple(m[0] for m in MODES)
BIT = {m[0]: m[1] for m in MODES}
OFF_BIT = 16384
DEFAULT = ("endpoint", "midpoint", "center", "intersection")
PRESETS = {
    "padrao": DEFAULT,
    "todos": KEYS,
    "nenhum": (),
    "topografia": ("endpoint", "node", "intersection", "midpoint", "nearest"),
}
_WORDS = {}
for _k, _b, _pt, _en, _ab, _n, _d in MODES:
    for _w in (_k, _pt, _en, _ab):
        _WORDS[_w.upper().replace(" ", "")] = _k
_WORDS.update({"END": "endpoint", "FINAL": "endpoint", "MEIO": "midpoint", "CENTRO": "center", "NO": "node",
               "PONTO": "node", "QUADRANTE": "quadrant", "INTERSECAO": "intersection", "INSERCAO": "insertion",
               "PERP": "perpendicular", "TANGENTE": "tangent", "PROXIMO": "nearest"})


def normalize(modes):
    """Tupla ordenada pelo catalogo, sem repeticao nem chaves desconhecidas."""
    s = set(modes or ())
    return tuple(k for k in KEYS if k in s)


def modes_to_osmode(modes, osnap_on=True):
    v = sum(BIT[k] for k in normalize(modes))
    return v + (0 if osnap_on else OFF_BIT)


def osmode_to_modes(value):
    n = int(value)
    on = not (n & OFF_BIT)
    return tuple(k for k in KEYS if n & BIT[k]), on


def parse_words(words):
    """['END', 'mid', 'intersecao'] -> modos; ALL/TODOS/NONE/NENHUM/DEFAULT/PADRAO tratados. Levanta ValueError."""
    out = set()
    for w in words:
        u = str(w).upper().replace(" ", "")
        if u in ("ALL", "TODOS"):
            out |= set(KEYS)
        elif u in ("NONE", "NENHUM", "OFF"):
            out = set()
        elif u in ("DEFAULT", "PADRAO"):
            out |= set(DEFAULT)
        elif u in PRESETS or u.lower() in PRESETS:
            out |= set(PRESETS[u.lower()])
        elif u in _WORDS:
            out.add(_WORDS[u])
        else:
            raise ValueError("modo de snap desconhecido: %s (use %s)" % (w, ", ".join(m[4] for m in MODES)))
    return normalize(out)


def label(key, pt=True):
    for m in MODES:
        if m[0] == key:
            return m[2] if pt else m[3]
    return key


def describe(modes, on=True):
    ms = normalize(modes)
    txt = ", ".join(label(k) for k in ms) or "nenhum"
    return "Snap de objeto %s | modos: %s | OSMODE=%d" % ("LIGADO" if on else "desligado", txt, modes_to_osmode(ms, on))


def dumps(modes):
    return json.dumps(list(normalize(modes)))


def loads(text, default=DEFAULT):
    try:
        v = json.loads(text)
        if isinstance(v, list):
            return normalize(v)
    except (TypeError, ValueError):
        pass
    return tuple(default)
