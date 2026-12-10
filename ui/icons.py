"""VitaCAD - icones vetoriais 16x16 e previews de blocos (zero assets binarios)."""
from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap, QPolygonF


def icon(name: str, color: str = "#D6DCE6") -> QIcon:
    pm = QPixmap(16, 16)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setPen(QPen(QColor(color), 1.4))
    if name == "line":
        p.drawLine(QPointF(2, 13), QPointF(13, 2))
    elif name == "polyline":
        p.drawPolyline(QPolygonF([QPointF(2, 13), QPointF(6, 4), QPointF(10, 11), QPointF(14, 3)]))
    elif name == "circle":
        p.drawEllipse(QRectF(2, 2, 12, 12))
    elif name == "arc":
        p.drawArc(QRectF(2, 2, 12, 12), 0, 180 * 16)
    elif name == "rect":
        p.drawRect(QRectF(2, 3, 12, 10))
    elif name == "hatch":
        p.drawRect(QRectF(2, 3, 12, 10))
        for i in range(3, 13, 3):
            p.drawLine(QPointF(i, 13), QPointF(min(i + 9, 14), 3))
    elif name == "erase":
        p.drawLine(QPointF(3, 3), QPointF(13, 13))
        p.drawLine(QPointF(13, 3), QPointF(3, 13))
    elif name == "copy":
        p.drawRect(QRectF(2, 2, 8, 8))
        p.drawRect(QRectF(6, 6, 8, 8))
    elif name == "mirror":
        p.drawLine(QPointF(8, 1), QPointF(8, 15))
        p.drawPolyline(QPolygonF([QPointF(2, 4), QPointF(6, 8), QPointF(2, 12)]))
        p.drawPolyline(QPolygonF([QPointF(14, 4), QPointF(10, 8), QPointF(14, 12)]))
    elif name == "offset":
        p.drawRect(QRectF(2, 2, 12, 12))
        p.drawRect(QRectF(5, 5, 6, 6))
    elif name == "move":
        p.drawLine(QPointF(8, 2), QPointF(8, 14))
        p.drawLine(QPointF(2, 8), QPointF(14, 8))
        p.drawPolyline(QPolygonF([QPointF(11, 5), QPointF(14, 8), QPointF(11, 11)]))
    elif name == "rotate":
        p.drawArc(QRectF(2, 2, 12, 12), 30 * 16, 270 * 16)
        p.drawPolyline(QPolygonF([QPointF(11, 2), QPointF(14, 4), QPointF(11, 6)]))
    elif name == "trim":
        p.drawLine(QPointF(2, 8), QPointF(14, 8))
        p.drawLine(QPointF(6, 2), QPointF(6, 14))
    elif name == "extend":
        p.drawLine(QPointF(2, 8), QPointF(9, 8))
        p.drawLine(QPointF(12, 2), QPointF(12, 14))
        p.drawPolyline(QPolygonF([QPointF(7, 5), QPointF(10, 8), QPointF(7, 11)]))
    elif name == "zoom":
        p.drawEllipse(QRectF(2, 2, 9, 9))
        p.drawLine(QPointF(10, 10), QPointF(14, 14))
    elif name == "dim":
        p.drawLine(QPointF(2, 3), QPointF(2, 13))
        p.drawLine(QPointF(14, 3), QPointF(14, 13))
        p.drawLine(QPointF(2, 8), QPointF(14, 8))
        p.drawPolyline(QPolygonF([QPointF(5, 6), QPointF(2, 8), QPointF(5, 10)]))
        p.drawPolyline(QPolygonF([QPointF(11, 6), QPointF(14, 8), QPointF(11, 10)]))
    elif name == "layers":
        p.drawPolygon(QPolygonF([QPointF(8, 2), QPointF(14, 5), QPointF(8, 8), QPointF(2, 5)]))
        p.drawPolyline(QPolygonF([QPointF(2, 8), QPointF(8, 11), QPointF(14, 8)]))
        p.drawPolyline(QPolygonF([QPointF(2, 11), QPointF(8, 14), QPointF(14, 11)]))
    elif name == "properties":
        p.drawRect(QRectF(2, 2, 12, 12))
        p.drawLine(QPointF(5, 6), QPointF(11, 6))
        p.drawLine(QPointF(5, 9), QPointF(11, 9))
        p.drawLine(QPointF(5, 12), QPointF(9, 12))
    elif name == "blocks":
        p.drawRect(QRectF(2, 2, 5, 5))
        p.drawRect(QRectF(9, 2, 5, 5))
        p.drawRect(QRectF(2, 9, 5, 5))
        p.drawRect(QRectF(9, 9, 5, 5))
    elif name == "insert":
        p.drawRect(QRectF(3, 3, 10, 10))
        p.drawLine(QPointF(8, 5), QPointF(8, 11))
        p.drawLine(QPointF(5, 8), QPointF(11, 8))
    elif name == "explode":
        p.drawRect(QRectF(6, 6, 4, 4))
        for a, b in (((2, 2), (5, 5)), ((14, 2), (11, 5)), ((2, 14), (5, 11)), ((14, 14), (11, 11))):
            p.drawLine(QPointF(*a), QPointF(*b))
    elif name == "open":
        p.drawPolyline(QPolygonF([QPointF(2, 12), QPointF(2, 4), QPointF(6, 4),
                                  QPointF(7, 6), QPointF(14, 6), QPointF(14, 12), QPointF(2, 12)]))
    elif name == "save":
        p.drawRect(QRectF(2, 2, 12, 12))
        p.drawRect(QRectF(5, 2, 6, 5))
        p.drawRect(QRectF(4, 9, 8, 5))
    elif name == "new":
        p.drawPolyline(QPolygonF([QPointF(3, 1.5), QPointF(3, 14.5), QPointF(13, 14.5),
                                  QPointF(13, 5.5), QPointF(9, 1.5), QPointF(3, 1.5)]))
        p.drawPolyline(QPolygonF([QPointF(9, 1.5), QPointF(9, 5.5), QPointF(13, 5.5)]))
    elif name == "print":
        p.drawRect(QRectF(2, 6, 12, 6))
        p.drawRect(QRectF(4, 2, 8, 4))
        p.drawRect(QRectF(4, 10, 8, 4))
    elif name == "undo":
        p.drawArc(QRectF(3, 3, 10, 10), 40 * 16, 250 * 16)
        p.drawPolyline(QPolygonF([QPointF(3, 4), QPointF(3, 8), QPointF(7, 8)]))
    elif name == "redo":
        p.drawArc(QRectF(3, 3, 10, 10), -110 * 16, 250 * 16)
        p.drawPolyline(QPolygonF([QPointF(13, 4), QPointF(13, 8), QPointF(9, 8)]))
    else:
        p.drawRect(QRectF(3, 3, 10, 10))
    p.end()
    return QIcon(pm)


def block_preview(block, size: int = 52) -> QPixmap:
    pm = QPixmap(size, size)
    pm.fill(QColor("#0B0F15"))
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    pts = []
    for t in block.entities:
        pts.extend(t.points)
        if t.kind == "circle":
            cx, cy = t.points[0]
            pts.extend([(cx - t.radius, cy - t.radius), (cx + t.radius, cy + t.radius)])
    if not pts:
        p.end()
        return pm
    x0, y0 = min(v[0] for v in pts), min(v[1] for v in pts)
    x1, y1 = max(v[0] for v in pts), max(v[1] for v in pts)
    w, h = max(1e-6, x1 - x0), max(1e-6, y1 - y0)
    s = (size - 12) / max(w, h)
    ox, oy = size / 2 - (x0 + x1) / 2 * s, size / 2 + (y0 + y1) / 2 * s

    def mp(pt):
        return QPointF(ox + pt[0] * s, oy - pt[1] * s)

    p.setPen(QPen(QColor("#00D3E0"), 1.2))
    for t in block.entities:
        if t.kind == "line":
            p.drawLine(mp(t.points[0]), mp(t.points[1]))
        elif t.kind == "circle":
            c = mp(t.points[0])
            p.drawEllipse(c, t.radius * s, t.radius * s)
        elif t.kind == "arc":
            from model import geom
            p.drawPolyline(QPolygonF([mp(v) for v in geom.arc_samples(*t.points, 24)]))
        else:
            poly = QPolygonF([mp(v) for v in t.points])
            if t.closed:
                poly.append(poly[0])
            p.drawPolyline(poly)
    p.end()
    return pm
