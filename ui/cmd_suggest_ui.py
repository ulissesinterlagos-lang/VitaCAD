# -*- coding: utf-8 -*-
"""VitaCAD - sugestao de comandos na linha de comando (lista filtrada pelas letras digitadas).

Digite parte do comando: aparece uma lista acima da barra (ex.: P -> PLINE, PT, PERIM...; L -> LINE, LIST, ... PLINE).
Setas cima/baixo navegam | Tab completa | Enter executa o item escolhido com as setas (sem setas = o que voce digitou)
| Esc fecha | clique executa. So aparece quando nenhum comando esta ativo e o texto e uma unica palavra.
Comando: SUGESTOES ON|OFF (fica salvo). A lista usa os mesmos aliases ja executaveis pelo programa.
"""
from __future__ import annotations

import sys
import time
import traceback

from PySide6.QtCore import QEvent, QObject, QPoint, QSettings, Qt, QTimer
from PySide6.QtWidgets import QListWidget

from core import cmd_suggest as S

ALIASES = {"SUGESTOES", "SUGGEST"}
VISIBLE_ROWS = 8
CATALOG_TTL = 5.0


def _key_name(ev):
    k = ev.key()
    for name, qk in (("up", Qt.Key.Key_Up), ("down", Qt.Key.Key_Down), ("tab", Qt.Key.Key_Tab),
                     ("esc", Qt.Key.Key_Escape), ("enter", Qt.Key.Key_Return), ("enter", Qt.Key.Key_Enter),
                     ("pgup", Qt.Key.Key_PageUp), ("pgdn", Qt.Key.Key_PageDown)):
        if k == qk:
            return name
    return ""


class Suggester(QObject):
    def __init__(self, win):
        super().__init__(win)
        self.win = win
        self.cli = win.cli
        self.enabled = self._load_enabled()
        self.items = []
        self.index = 0
        self.explicit = False
        self._catalog = None
        self._catalog_t = 0.0
        self.popup = QListWidget(win)
        self.popup.setWindowFlags(Qt.WindowType.ToolTip | Qt.WindowType.FramelessWindowHint)
        self.popup.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.popup.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.popup.setStyleSheet("QListWidget{background:#171D26;color:#E6EDF7;border:1px solid #00D3E0;"
                                 "font-family:Consolas;font-size:10pt;} QListWidget::item{padding:2px 8px;}"
                                 "QListWidget::item:selected{background:#00D3E0;color:#0B0F14;}")
        self.popup.itemClicked.connect(self._clicked)
        self.popup.hide()

    # ---- preferencia
    def _load_enabled(self):
        try:
            v = QSettings("VitaCAD", "VitaCAD").value("cli/suggest", True)
            return str(v).lower() not in ("false", "0", "no")
        except Exception:                                   # noqa: BLE001
            return True

    def set_enabled(self, on):
        self.enabled = bool(on)
        try:
            QSettings("VitaCAD", "VitaCAD").setValue("cli/suggest", self.enabled)
        except Exception:                                   # noqa: BLE001
            pass
        if not self.enabled:
            self.hide()
        self.cli.log("Sugestoes de comando: %s." % ("ON" if self.enabled else "OFF"))

    # ---- catalogo
    def catalog(self):
        now = time.time()
        if self._catalog is None or now - self._catalog_t > CATALOG_TTL:
            try:
                tables = S.collect_from_modules(sys.modules)
                try:
                    from core.command_manager import ALIASES as BASE
                except Exception:                           # noqa: BLE001
                    BASE = {}
                tables = [t for t in tables if not t[0].endswith("command_manager.ALIASES")]
                reg = {}
                fn = getattr(self.win, "_tool_registry", None)
                if fn is not None:
                    try:
                        reg = fn()
                    except Exception:                       # noqa: BLE001
                        reg = {}
                hidden = ()
                try:
                    from ui import ui_groups
                    hidden = tuple(ui_groups.SUPERSEDED)
                except Exception:                           # noqa: BLE001
                    pass
                extra = {}
                try:
                    from core.cmd_catalog_extra import EXTRA_COMMANDS as extra
                except Exception:
                    extra = {}
                self._catalog = S.build_catalog(tables, reg, BASE, hidden=hidden, extra=extra)
            except Exception:                               # noqa: BLE001
                sys.stderr.write(traceback.format_exc())
                self._catalog = {}
            self._catalog_t = now
        return self._catalog

    # ---- estado da lista
    def _command_active(self):
        cm = getattr(self.win, "commands", None)
        return getattr(cm, "_cmd", None) is not None

    def on_text(self, text):
        if not self.enabled or self._command_active():
            self.hide()
            return
        hist = getattr(self.cli, "_hist", [])
        self.items = S.suggest(self.catalog(), text, hist)
        # nao sugerir quando o texto ja e exatamente um unico comando completo sem alternativas
        if not self.items or (len(self.items) == 1 and self.items[0]["name"] == S.applicable(text)):
            self.hide()
            return
        self.index, self.explicit = 0, False
        self._render()

    def _render(self):
        self.popup.clear()
        for it in self.items:
            self.popup.addItem(S.label(it))
        self.popup.setCurrentRow(self.index)
        inp = self.cli.input
        rows = min(len(self.items), VISIBLE_ROWS)
        try:
            row_h = int(self.popup.fontMetrics().height()) + 8
        except Exception:                                   # noqa: BLE001
            row_h = 22
        h = rows * row_h + 6
        w = max(360, min(int(inp.width() * 0.7), 640))
        self.popup.setFixedSize(w, h)
        g = inp.mapToGlobal(QPoint(0, 0))
        self.popup.move(g.x(), g.y() - h - 2)
        self.popup.show()

    def hide(self):
        self.items, self.index, self.explicit = [], 0, False
        self.popup.hide()

    def visible(self):
        return bool(self.items)

    # ---- teclado (retorna True se consumiu a tecla)
    def handle_key(self, name):
        if not self.visible():
            return False
        n = len(self.items)
        if name in ("up", "down", "pgup", "pgdn"):
            step = {"up": -1, "down": 1, "pgup": -VISIBLE_ROWS, "pgdn": VISIBLE_ROWS}[name]
            self.index = max(0, min(n - 1, self.index + step))
            self.explicit = True
            self.popup.setCurrentRow(self.index)
            return True
        if name == "tab":
            self._complete(self.items[self.index]["name"])
            return True
        if name == "esc":
            self.hide()
            return True
        if name == "enter" and self.explicit:
            self._complete(self.items[self.index]["name"], submit=True)
            return True
        return False

    def _complete(self, name, submit=False):
        self.hide()
        inp = self.cli.input
        inp.setText(name)
        if submit:
            self.cli._submit()
        else:
            inp.setCursorPosition(len(name))

    def _clicked(self, item):
        try:
            i = self.popup.row(item)
            if 0 <= i < len(self.items):
                self._complete(self.items[i]["name"], submit=True)
        except Exception:                                   # noqa: BLE001
            sys.stderr.write(traceback.format_exc())

    def _maybe_hide(self):
        try:
            if not self.cli.input.hasFocus() and not self.popup.underMouse():
                self.hide()
        except Exception:                                   # noqa: BLE001
            self.hide()

    def eventFilter(self, obj, ev):
        try:
            if ev.type() == QEvent.Type.KeyPress:
                return self.handle_key(_key_name(ev))
            if ev.type() == QEvent.Type.FocusOut and self.visible():
                QTimer.singleShot(180, self._maybe_hide)
        except Exception:                                   # noqa: BLE001
            sys.stderr.write(traceback.format_exc())
        return False


def install(win):
    if getattr(win, "cmd_suggest", None) is not None:
        return
    try:
        sg = win.cmd_suggest = Suggester(win)
        inp = win.cli.input
        inp.installEventFilter(sg)
        inp.textEdited.connect(sg.on_text)               # so edicao do usuario (nao setText/historico)
        win.cli.command_submitted.connect(lambda _t: sg.hide())
        cm = win.commands
        orig = cm.start

        def start(token, _o=orig):
            parts = (token or "").strip().split(None, 1)
            if parts and parts[0].upper() in ALIASES:
                arg = parts[1].strip().upper() if len(parts) > 1 else ""
                sg.set_enabled(False if arg in ("OFF", "0") else True if arg in ("ON", "1", "") else sg.enabled)
                return
            _o(token)
        cm.start = start
    except Exception as exc:                               # noqa: BLE001
        sys.stderr.write(traceback.format_exc())
        print("VitaCAD: sugestao de comandos indisponivel:", exc)
