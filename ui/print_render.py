"""VitaCAD - utilitarios de renderizacao para impressao (compartilhados por Imprimir e Paper Space)."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QBrush, QColor, QPen

from core import plot_setup as PS


def qcolor(c, style):
    n = QColor(PS.print_color(c.name(), style))
    n.setAlpha(c.alpha())
    return n


def prepare_items(win, style, lw_mode, uniform_mm, k):
    """Troca penas cosmeticas por penas em mm (k = mm de papel por unidade do desenho) e cores de
    impressao nos itens do desenho. Retorna a lista para restore_items()."""
    saved, model = [], win.model
    for eid, lst in win.adapter.items.items():
        e = model.entities.get(eid)
        lw = 0.25
        if e is not None:
            try:
                lw = float(model.effective(e)[2])
            except Exception:
                pass
        w_mm = max(0.10, lw) if lw_mode == "layer" else uniform_mm
        for it in lst:
            pen = it.pen() if hasattr(it, "pen") else None
            brush = it.brush() if hasattr(it, "brush") else None
            saved.append((it, QPen(pen) if pen is not None else None, QBrush(brush) if brush is not None else None))
            if pen is not None and pen.style() != Qt.PenStyle.NoPen:
                np_ = QPen(pen)
                np_.setCosmetic(False)
                np_.setWidthF(w_mm / k)
                np_.setColor(qcolor(pen.color(), style))
                if pen.style() != Qt.PenStyle.SolidLine and pen.dashPattern():
                    np_.setDashPattern([max(0.2, v * 0.35 / w_mm) for v in pen.dashPattern()])
                it.setPen(np_)
            if brush is not None and brush.style() != Qt.BrushStyle.NoBrush:
                nb = QBrush(brush)
                nb.setColor(qcolor(brush.color(), style))
                it.setBrush(nb)
    return saved


def restore_items(saved):
    for it, pen, brush in saved:
        if pen is not None:
            it.setPen(pen)
        if brush is not None:
            it.setBrush(brush)
