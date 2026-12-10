# -*- coding: utf-8 -*-
"""VitaCAD - fantasma dos comandos preso ao cursor (LINE, PLINE, ARC, CIRCLE, RECTANG, ZOOM, DIST, MOVE, COPY,
ROTATE, MIRROR), pintado no PRIMEIRO PLANO da vista (CADViewport.foreground_hook).

Desempenho: nenhum item e criado/destruido na cena a cada movimento do mouse (o fantasma antigo fazia isso);
so se guardam primitivas leves e a vista repinta apenas quando a forma muda. Cotas e INSERT continuam com o fantasma
antigo. Comando: FANTASMA ON|OFF (fica salvo).
"""
from __future__ import annotations

import math
import sys
import traceback

from PySide6.QtCore import QPointF, QRectF, QSettings, Qt
from PySide6.QtGui import QColor, QFont, QPen, QPolygonF

from core import preview_shapes as PS

ALIASES = {"FANTASMA", "GHOST"}
MAX_PX = 60000.0
STYLES = {"rubber": ("#00D3E0", 1.2, Qt.PenStyle.DashLine), "fixed": ("#B8C4D6", 1.0, Qt.PenStyle.SolidLine),
          "aux": ("#7A8699", 1.0, Qt.PenStyle.DotLine)}


def _xy(p):
    if p is None:
        return None
    if isinstance(p, (tuple, list)):
        return (float(p[0]), float(p[1]))
    return (float(p.x()), float(p.y()))


class GhostOverlay:
    def __init__(self, win):
        self.win = win
        self.enabled = self._load_enabled()
        self.prims = []
        self._sig = None
        self._pens = {}

    def _load_enabled(self):
        try:
            return str(QSettings("VitaCAD", "VitaCAD").value("cli/ghost", True)).lower() not in ("false", "0", "no")
        except Exception:                                   # noqa: BLE001
            return True

    def set_enabled(self, on):
        self.enabled = bool(on)
        try:
            QSettings("VitaCAD", "VitaCAD").setValue("cli/ghost", self.enabled)
        except Exception:                                   # noqa: BLE001
            pass
        if not self.enabled:
            self.set([])
        try:
            self.win.cli.log("Fantasma dos comandos: %s." % ("ON" if self.enabled else "OFF"))
        except Exception:                                   # noqa: BLE001
            pass

    # ---- calculo (chamado a cada movimento do mouse; barato)
    def compute(self, cm):
        if not self.enabled:
            return None                                     # desligado: fantasma antigo
        if cm._cmd is None:
            return []
        cur = _xy(self.win.viewport.cursor_scene_pos)
        pts = [_xy(p) for p in cm._pts]
        return PS.shapes(cm._cmd, cm._step, pts, cur, _xy(self.win.state.base_point))

    @staticmethod
    def signature(prims):
        out = []
        for p in prims:
            if p[0] == "poly":
                out.append(("poly", len(p[1]), p[1][0], p[1][-1], p[2]))
            else:
                out.append(tuple(p))
        return tuple(out)

    def set(self, prims):
        sig = self.signature(prims)
        if sig == self._sig:
            return
        self._sig = sig
        self.prims = prims
        try:
            self.win.viewport.viewport().update()
        except Exception:                                   # noqa: BLE001
            pass

    # ---- pintura (CADViewport.drawForeground, painter em coordenadas de vista)
    def _pen(self, style):
        p = self._pens.get(style)
        if p is None:
            col, w, ls = STYLES.get(style, STYLES["rubber"])
            p = QPen(QColor(col))
            p.setWidthF(w)
            p.setStyle(ls)
            p.setCosmetic(True)
            self._pens[style] = p
        return p

    def paint(self, painter):
        if not self.prims or not self.enabled:
            return
        v = self.win.viewport
        if getattr(v, "_is_panning", False):
            return
        to = v._to_view
        sc = float(v.zoom_level)
        painter.save()
        try:
            for pr in self.prims:
                k = pr[0]
                if k == "line":
                    painter.setPen(self._pen(pr[3]))
                    painter.drawLine(to(QPointF(*pr[1])), to(QPointF(*pr[2])))
                elif k == "poly":
                    painter.setPen(self._pen(pr[2]))
                    painter.drawPolyline(QPolygonF([to(QPointF(*q)) for q in pr[1]]))
                elif k == "rect":
                    painter.setPen(self._pen(pr[3]))
                    painter.drawRect(QRectF(to(QPointF(*pr[1])), to(QPointF(*pr[2]))).normalized())
                elif k == "circle":
                    r = pr[2] * sc
                    if r < MAX_PX:
                        painter.setPen(self._pen(pr[3]))
                        painter.drawEllipse(to(QPointF(*pr[1])), r, r)
                elif k == "label":
                    self._label(painter, to(QPointF(*pr[1])), pr[2])
        finally:
            painter.restore()

    def _label(self, painter, p, text):
        f = QFont("Consolas", 9)
        painter.setFont(f)
        fm = painter.fontMetrics()
        w, h = fm.horizontalAdvance(text) + 10, fm.height() + 4
        x, y = p.x() + 16, p.y() + 18
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(15, 20, 28, 210))
        painter.drawRect(QRectF(x, y, w, h))
        painter.setPen(QColor("#E6EDF7"))
        painter.drawText(QPointF(x + 5, y + h - 6), text)


def install(win):
    if getattr(win, "ghost", None) is not None:
        return
    try:
        ov = win.ghost = GhostOverlay(win)
        cm = win.commands
        orig_update, orig_clear = cm._update_preview, cm._clear_preview

        def clear():
            orig_clear()
            ov.set([])

        def update():
            res = ov.compute(cm)
            if res is None:                          # comando nao tratado: fantasma antigo (cotas, INSERT...)
                ov.set([])
                orig_update()
            else:
                orig_clear()
                ov.set(res)

        cm._clear_preview, cm._update_preview = clear, update
        win.viewport.foreground_hook = ov.paint
        orig_start = cm.start

        def start(token, _o=orig_start):
            parts = (token or "").strip().split(None, 1)
            if parts and parts[0].upper() in ALIASES:
                arg = parts[1].strip().upper() if len(parts) > 1 else ""
                ov.set_enabled(False if arg in ("OFF", "0") else True if arg in ("ON", "1", "") else ov.enabled)
                return
            _o(token)
        cm.start = start
    except Exception as exc:                         # noqa: BLE001
        sys.stderr.write(traceback.format_exc())
        print("VitaCAD: fantasma dos comandos indisponivel:", exc)
