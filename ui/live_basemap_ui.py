# -*- coding: utf-8 -*-
"""VitaCAD - Mapa de fundo automatico (botao MAP na barra de status, comando MAP, item no menu Imagens de mapa).

MAP ON: os tiles da area visivel sao baixados em segundo plano conforme voce navega (pan/zoom) e ficam no cache em
disco (persistem e voltam a aparecer sem rede). Os tiles sao PINTADOS no fundo da vista (nao viram entidades): nao
afetam Zoom Extents, selecao, DXF nem desempenho do desenho. A rede e o aceite de licenca sao pedidos uma vez.
MAP | MAP ON | MAP OFF | MAP STATUS | MAP OPACIDADE <10-100> | MAP QUALIDADE <-2..2>
"""
from __future__ import annotations

import sys
import traceback
from collections import OrderedDict

from PySide6.QtCore import QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QImage, QPainter, QTransform
from PySide6.QtWidgets import QMessageBox, QPushButton

from core import basemaps as B
from core import live_basemap as L

ALIASES = {"MAP", "MAPA"}
MAX_IMAGES = 400


def _decode(data):
    img = QImage.fromData(data)
    return None if img.isNull() else img


def _cfg(win):
    c = getattr(win, "_basemap_cfg", None)
    if c is None:
        c = win._basemap_cfg = B.BasemapConfig()
    return c


class LiveMap:
    def __init__(self, win):
        self.win = win
        self.enabled = False
        self.opacity = 1.0
        self.bias = 0
        self.fetcher = None
        self._sid = None
        self._images = OrderedDict()
        self._cells = {}
        self._last_msg = ""
        self.timer = QTimer(win)
        self.timer.setInterval(300)
        self.timer.timeout.connect(self._tick)
        self.button = None

    # ---- estado
    def _log(self, msg):
        try:
            self.win.cli.log("MAP: " + msg)
        except Exception:                                  # noqa: BLE001
            print("MAP:", msg)

    def _viewport(self):
        return self.win.viewport

    def _refresh(self):
        try:
            self._viewport().viewport().update()
        except Exception:                                  # noqa: BLE001
            pass

    def _sync_button(self):
        if self.button is not None:
            self.button.blockSignals(True)
            self.button.setChecked(self.enabled)
            self.button.blockSignals(False)

    # ---- ligar/desligar
    def set_enabled(self, on):
        cfg = _cfg(self.win)
        if on:
            need = L.map_requirements(cfg)
            if "fonte" in need or "chave" in need:
                self._log(L.enable_for_map(cfg, False)[1])
                self.enabled = False
                self._sync_button()
                return False
            if need:
                s = cfg.sources()[cfg.active]
                txt = ("O mapa automatico vai baixar imagens de '%s' conforme voce navega.\n\nAtribuicao: %s\nTermos: %s\n\n"
                       "Voce confirma que aceita os termos e possui direito de uso?") % (
                    s.get("name"), s.get("attribution") or "-", s.get("terms_url") or "(consulte o provedor)")
                ok = QMessageBox.question(self.win, "Mapa ON", txt) == QMessageBox.StandardButton.Yes
                done, msg = L.enable_for_map(cfg, ok)
                if not done:
                    self._log(msg)
                    self.enabled = False
                    self._sync_button()
                    return False
            self.enabled = True
            self._ensure_fetcher()
            self.timer.start()
            self._log("ON | %s | %s fuso %d%s | cache em %s" % (cfg.active, cfg.datum, cfg.zone, "S" if cfg.south else "N", cfg.cache_root))
            self._log("Se a imagem nao aparecer, confira o fuso/datum (BASEMAP FUSO / DATUM) e a conexao.")
        else:
            self.enabled = False
            self.timer.stop()
            if self.fetcher is not None:
                self.fetcher.stop()
                self.fetcher = None
            self._log("OFF (o cache em disco foi mantido).")
        self._sync_button()
        self._refresh()
        return self.enabled

    def toggle(self):
        return self.set_enabled(not self.enabled)

    def _ensure_fetcher(self):
        cfg = _cfg(self.win)
        if self.fetcher is None or self._sid != cfg.active:
            if self.fetcher is not None:
                self.fetcher.stop()
            self._sid = cfg.active
            self._images.clear()
            self.fetcher = L.TileFetcher(cfg, cfg.active)
        return self.fetcher

    # ---- imagens
    def _img(self, x, y, z):
        key = (self._sid, x, y, z)
        if key in self._images:
            self._images.move_to_end(key)
            return self._images[key]
        data = self.fetcher.get(x, y, z) if self.fetcher is not None else None
        img = _decode(data) if data else None
        if img is not None:
            self._images[key] = img
            while len(self._images) > MAX_IMAGES:
                self._images.popitem(last=False)
        return img

    def _cells_for(self, cfg, x, y, z):
        key = (x, y, z, cfg.zone, cfg.south, cfg.datum, tuple(cfg.offset))
        c = self._cells.get(key)
        if c is None:
            if len(self._cells) > 3000:
                self._cells.clear()
            c = self._cells[key] = L.tile_cells(x, y, z, cfg.zone, cfg.south, cfg.datum, tuple(cfg.offset))
        return c

    # ---- pintura (chamada por CADViewport.drawBackground via background_hook)
    def paint(self, painter, rect):
        if not self.enabled or self.fetcher is None:
            return
        cfg = _cfg(self.win)
        scale = self._viewport().zoom_level
        src = cfg.sources().get(cfg.active, {})
        view = self._viewport()
        vis = view.mapToScene(view.viewport().rect()).boundingRect()
        zoom_args = (cfg.zone, cfg.south, cfg.datum, tuple(cfg.offset), src.get("min_zoom", 0), src.get("max_zoom", 19))
        full = L.plan_view((vis.left(), vis.top(), vis.right(), vis.bottom()), scale, *zoom_args, bias=self.bias)
        if full is None:
            return
        plan = L.plan_view((rect.left(), rect.top(), rect.right(), rect.bottom()), scale, *zoom_args, cap=200,
                           force_z=full["z"])
        if plan is None:
            return
        painter.save()
        try:
            painter.setOpacity(self.opacity)
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
            for (x, y, z) in plan["tiles"]:
                img, area = self._img(x, y, z), None
                if img is None:
                    for k in range(1, 5):
                        a = L.ancestor(x, y, z, k)
                        if a is None:
                            break
                        img = self._img(*a[0])
                        if img is not None:
                            area = a[1]
                            break
                if img is None:
                    continue
                for (sx, sy, sw, sh), aff in self._cells_for(cfg, x, y, z):
                    painter.save()
                    painter.setTransform(QTransform(*aff), True)
                    if area is None:
                        painter.drawImage(QRectF(0, 0, sw, sh), img, QRectF(sx, sy, sw, sh))
                    else:
                        f = area[2] / 256.0
                        painter.drawImage(QRectF(0, 0, sw, sh), img,
                                          QRectF(area[0] + sx * f, area[1] + sy * f, sw * f, sh * f))
                    painter.restore()
            missing = [t for t in full["tiles"] if self.fetcher is not None and not self.fetcher.has(*t)]
            if missing:
                n, why = self.fetcher.request(missing)
                if why and why != self._last_msg:
                    self._last_msg = why
                    self._log("download bloqueado - " + why)
        finally:
            painter.restore()
        self._attribution(painter, src)

    def _attribution(self, painter, src):
        txt = src.get("attribution") or ""
        if not txt:
            return
        painter.save()
        painter.resetTransform()
        painter.setPen(QColor("#DDDDDD"))
        vp = self._viewport().viewport()
        painter.drawText(8, vp.height() - 6, txt)
        painter.restore()

    # ---- tick: repinta quando chegam tiles novos
    def _tick(self):
        if not self.enabled or self.fetcher is None:
            return
        try:
            if self.fetcher.pop_done():
                self._refresh()
            elif self.fetcher.errors and self.fetcher.errors[-1] != self._last_msg:
                self._last_msg = self.fetcher.errors[-1]
                self._log("falha ao baixar tile: " + self._last_msg)
        except Exception:                                  # noqa: BLE001
            sys.stderr.write(traceback.format_exc())

    # ---- comando
    def command(self, arg=""):
        parts = (arg or "").split()
        sub = parts[0].upper() if parts else "TOGGLE"
        try:
            if sub in ("ON", "LIGAR", "1"):
                self.set_enabled(True)
            elif sub in ("OFF", "DESLIGAR", "0"):
                self.set_enabled(False)
            elif sub == "TOGGLE":
                self.toggle()
            elif sub == "STATUS":
                cfg = _cfg(self.win)
                f = self.fetcher
                self._log("%s | provedor=%s | rede=%s | opacidade=%d%% | fila=%s | baixados=%s" % (
                    "ON" if self.enabled else "OFF", cfg.active, "ON" if cfg.allow_network else "OFF",
                    int(self.opacity * 100), f.pending() if f else 0, f.fetched if f else 0))
            elif sub in ("OPACIDADE", "FADE"):
                v = max(10, min(100, int(float(parts[1].replace(",", ".")))))
                self.opacity = v / 100.0
                self._log("opacidade %d%%" % v)
                self._refresh()
            elif sub == "QUALIDADE":
                self.bias = max(-2, min(2, int(parts[1])))
                self._log("qualidade %+d (positivo = mais nitido e mais tiles)" % self.bias)
                self._refresh()
            else:
                self._log("uso: MAP [ON|OFF|STATUS|OPACIDADE n|QUALIDADE n]")
        except (IndexError, ValueError):
            self._log("argumento invalido. Uso: MAP [ON|OFF|STATUS|OPACIDADE 10-100|QUALIDADE -2..2]")


def _decorate_menu(win, lm):
    menu = getattr(win, "_basemap_menu", None)
    if menu is None:
        return

    def add():
        acts = menu.actions()
        a = menu.addAction("Mapa ON/OFF (carregamento automatico)")
        a.setCheckable(True)
        a.setChecked(lm.enabled)
        a.triggered.connect(lambda checked=False: lm.set_enabled(bool(checked)))
        if acts:
            menu.insertAction(acts[0], a)
            menu.insertSeparator(acts[0])
    menu.aboutToShow.connect(add)


def install(win):
    if getattr(win, "live_map", None) is not None:
        return
    try:
        lm = win.live_map = LiveMap(win)
        win.viewport.background_hook = lm.paint
        st = getattr(win, "status", None)
        if st is not None:
            btn = QPushButton("MAP")
            btn.setObjectName("toggle")
            btn.setCheckable(True)
            btn.setToolTip("Mapa de fundo automatico (satelite/mapa) - MAP ON/OFF")
            btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            btn.clicked.connect(lambda checked=False: lm.set_enabled(bool(checked)))
            st.insertPermanentWidget(5, btn)
            lm.button = btn
        cm = win.commands
        orig = cm.start

        def start(token, _o=orig):
            parts = (token or "").strip().split(None, 1)
            if parts and parts[0].upper() in ALIASES:
                lm.command(parts[1] if len(parts) > 1 else "")
                return
            _o(token)
        cm.start = start
        QTimer.singleShot(900, lambda: _decorate_menu(win, lm))
    except Exception as exc:                               # noqa: BLE001
        sys.stderr.write(traceback.format_exc())
        print("VitaCAD: mapa automatico indisponivel:", exc)
