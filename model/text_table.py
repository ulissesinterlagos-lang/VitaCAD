"""VitaCAD FASE 4 - MTEXT (quebra e codigos) e TABLE (grade + celulas)."""
from __future__ import annotations

import re

_CODES = re.compile(r"\\[A-Za-z][^;\\]*;|[{}]")


def strip_codes(text):
    s = str(text).replace("\\P", chr(10)).replace("\\~", " ")
    s = s.replace("\\\\", "\\")
    s = _CODES.sub("", s)
    return s


def wrap(text, width, height, factor=0.62):
    """Quebra por largura estimada (fator de aspecto medio da fonte)."""
    s = strip_codes(text)
    cw = max(1e-6, height * factor)
    maxchars = max(4, int(width / cw))
    out = []
    for para in s.split(chr(10)):
        if not para:
            out.append("")
            continue
        line = ""
        for word in para.split(" "):
            cand = (line + " " + word).strip()
            if len(cand) <= maxchars:
                line = cand
            else:
                if line:
                    out.append(line)
                while len(word) > maxchars:
                    out.append(word[:maxchars])
                    word = word[maxchars:]
                line = word
        out.append(line)
    return out


def mtext_prims(text, origin, width, height, layer="TEXTOS", leading=1.35):
    lines = wrap(text, width, height)
    x, y = origin
    P = []
    for i, ln in enumerate(lines):
        P.append(("text", layer, [(x, y - i * height * leading)], ln, height))
    return P


def table_prims(rows, origin, col_widths=None, row_h=8.0, text_h=3.0,
                layer_grid="TABELA_GRADE", layer_text="TABELA_TEXTO",
                header=True):
    if not rows:
        return []
    ncol = max(len(r) for r in rows)
    if not col_widths:
        col_widths = []
        for c in range(ncol):
            widest = max((len(str(r[c])) if c < len(r) else 0) for r in rows)
            col_widths.append(max(18.0, widest * text_h * 0.68 + 4.0))
    col_widths = list(col_widths) + [20.0] * max(0, ncol - len(col_widths))
    W = sum(col_widths[:ncol])
    H = row_h * len(rows)
    x0, y0 = origin
    P = []
    P.append(("poly", layer_grid,
              [(x0, y0), (x0 + W, y0), (x0 + W, y0 + H), (x0, y0 + H)], True))
    for r in range(1, len(rows)):
        yy = y0 + H - r * row_h
        P.append(("poly", layer_grid, [(x0, yy), (x0 + W, yy)], False))
    acc = x0
    for c in range(ncol - 1):
        acc += col_widths[c]
        P.append(("poly", layer_grid, [(acc, y0), (acc, y0 + H)], False))
    for r, row in enumerate(rows):
        yy = y0 + H - (r + 1) * row_h + row_h * 0.28
        cx = x0
        for c in range(ncol):
            txt = str(row[c]) if c < len(row) else ""
            P.append(("text", layer_text, [(cx + 2.0, yy)], txt,
                      text_h * (1.08 if (header and r == 0) else 1.0)))
            cx += col_widths[c]
    return P
