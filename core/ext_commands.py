"""VitaCAD - gerenciador de comandos final: CALC, APPLOAD e comandos de extensoes.

Camada por cima do CommandManagerFase4. Nenhum comando nativo e alterado; comandos de
extensoes so sao despachados quando o nome nao e nativo (o host recusa conflitos).
"""
from __future__ import annotations

from PySide6.QtCore import Signal

from core.fase4_commands import CommandManagerFase4 as _Base


class CommandManagerExt(_Base):
    request_calc = Signal()
    request_appload = Signal()
    request_ext_list = Signal()
    request_ext_reload = Signal()

    def __init__(self, state, model, adapter, scene, viewport, cli):
        super().__init__(state, model, adapter, scene, viewport, cli)
        self.ext_host = None

    def _ext_active(self):
        h = self.ext_host
        return h is not None and h.active

    def start(self, token):
        up = (token or "").strip().upper()
        if up in ("CALC", "CAL"):
            self.cancel(silent=True)
            self.request_calc.emit()
            return
        if up in ("APPLOAD", "AP"):
            self.cancel(silent=True)
            self.request_appload.emit()
            return
        if up == "EXTLIST":
            self.request_ext_list.emit()
            return
        if up == "EXTRELOAD":
            self.request_ext_reload.emit()
            return
        h = self.ext_host
        if h is not None and h.has_command(up):
            self.cancel(silent=True)
            h.run(up)
            return
        super().start(token)

    def submit(self, text):
        if self._ext_active():
            self.ext_host.feed_text(text)
            return
        super().submit(text)

    def on_point(self, p):
        if self._ext_active():
            self.ext_host.feed_point((p.x(), p.y()))
            return
        super().on_point(p)

    def confirm(self):
        if self._ext_active():
            self.ext_host.feed_text(self.cli.take_text())
            return
        super().confirm()

    def cancel(self, silent=False):
        if self._ext_active():
            self.ext_host.cancel()
            return
        super().cancel(silent)
