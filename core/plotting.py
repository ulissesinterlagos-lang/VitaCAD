"""VitaCAD FASE 4 - render de viewport e plotagem em PDF (QtGui, sem Widgets)."""
from __future__ import annotations

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPdfWriter, QPageSize


def render_rect(scene, src_rect, px_w, px_h, background="#FFFFFF"):
    """Renderiza um retangulo do modelo com Y para cima -> imagem Y para baixo."""
    px_w = max(1, int(px_w))
    px_h = max(1, int(px_h))
    img = QImage(px_w, px_h, QImage.Format.Format_ARGB32)
    img.fill(QColor(background))
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    p.translate(0.0, px_h)
    p.scale(px_w / max(1e-9, src_rect.width()),
            -px_h / max(1e-9, src_rect.height()))
    p.translate(-src_rect.left(), -src_rect.top())
    scene.render(p, QRectF(src_rect.left(), src_rect.top(),
                           src_rect.width(), src_rect.height()),
                 src_rect, Qt.AspectRatioMode.IgnoreAspectRatio)
    p.end()
    return img


def plot_scene_pdf(path, paper_scene, width_mm, height_mm, dpi=300, title="VitaCAD"):
    writer = QPdfWriter(path)
    writer.setResolution(int(dpi))
    writer.setPageSize(QPageSize(QPageSize.PageSizeId.Custom))
    try:
        from PySide6.QtGui import QPageLayout
        from PySide6.QtCore import QSizeF, QMarginsF
        writer.setPageSize(QPageSize(QSizeF(width_mm, height_mm),
                                     QPageSize.Unit.Millimeter, title))
        writer.setPageMargins(QMarginsF(0, 0, 0, 0), QPageLayout.Unit.Millimeter)
    except Exception:
        pass
    writer.setTitle(title)
    p = QPainter(writer)
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    target = QRectF(0, 0, writer.width(), writer.height())
    src = QRectF(0.0, -height_mm, width_mm, height_mm)
    paper_scene.render(p, target, src)
    p.end()
    return path
