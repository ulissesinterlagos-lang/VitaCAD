# -*- coding: utf-8 -*-
"""VitaCAD - barra de espaco inteligente na linha de comando, v2 (regras em core/space_rules.py).

v2: o espaco e tratado ANTES do campo de texto (filtro de eventos), sem religar sinais. Assim nao depende de quem mais
(list_ui, o CommandLineWidget original) esteja conectado a `space_pressed`, e nao ha mais acao dupla.
ESPACO              mostra o modo atual
ESPACO SMART|TEXTO|ENTER   troca o modo (fica salvo): SMART = espaco envia, exceto comandos com argumento, textos e entradas
                           com varias palavras (padrao); TEXTO = espaco sempre comum; ENTER = comportamento antigo.
Ctrl+Espaco / Shift+Espaco sempre inserem espaco comum. O item "Espaco = Enter" do menu Dados passa a controlar este modo.
"""
from __future__ import annotations

import sys
import traceback

from PySide6.QtCore import QEvent, QObject, QSettings, QTimer, Qt

from core import space_rules as R

ALIASES = {"ESPACO", "SPACEMODE"}
MODE_KEY = "cli/space_mode"
LEGACY_KEY = "cli/space_enter"


class _Store:
    def __init__(self):
        self.q = QSettings("VitaCAD", "VitaCAD")

    def get(self, key, default=None):
        try:
            v = self.q.value(key, default)
            return default if v is None else v
        except Exception:                                   # noqa: BLE001
            return default

    def set(self, key, value):
        try:
            self.q.setValue(key, value)
        except Exception:                                   # noqa: BLE001
            pass


class SpaceKey(QObject):
    def __init__(self, win, store=None):
        super().__init__(win)
        self.win = win
        self.cli = win.cli
        self.store = store or _Store()
        saved = self.store.get(MODE_KEY, None)
        self.mode = R.normalize_mode(saved)
        if saved is None:                                   # primeira vez: o antigo "Espaco = Enter" salvo nao vale mais
            self.store.set(LEGACY_KEY, False)
        self.menu_action = None

    def set_mode(self, mode, quiet=False):
        self.mode = R.normalize_mode(mode, self.mode)
        self.store.set(MODE_KEY, self.mode)
        self.store.set(LEGACY_KEY, self.mode == "enter")
        if self.menu_action is not None:
            try:
                self.menu_action.blockSignals(True)
                self.menu_action.setChecked(self.mode == "enter")
                self.menu_action.blockSignals(False)
            except Exception:                               # noqa: BLE001
                pass
        if not quiet:
            self.cli.log("Barra de espaco: modo %s (%s)." % (self.mode.upper(), {
                "smart": "envia como Enter, exceto comandos com argumento e textos",
                "texto": "sempre espaco comum; use Enter para enviar",
                "enter": "sempre envia, como antes"}[self.mode]))

    def context(self):
        cm = self.win.commands
        pe = getattr(cm, "_pe", None)
        return {"idle": cm._cmd is None, "cmd": cm._cmd, "join_stage": bool(pe is not None and getattr(pe, "stage", "") == "join")}

    def on_space(self):
        inp = self.cli.input
        act = R.decide(inp.text(), self.mode, **self.context())
        if act == "literal":
            inp.insert(" ")
        elif act == "enter":
            self.cli._submit()
        else:
            self.cli.repeat_last_requested.emit()

    def eventFilter(self, obj, ev):
        try:
            if ev.type() == QEvent.Type.KeyPress and ev.key() == Qt.Key.Key_Space:
                mods = ev.modifiers()
                if mods & (Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier):
                    self.cli.input.insert(" ")
                    return True
                if ev.isAutoRepeat():
                    if self.cli.input.text().strip() and self.mode != "enter":
                        decision = R.decide(self.cli.input.text(), self.mode, **self.context())
                        if decision == "literal":
                            self.cli.input.insert(" ")
                    return True
                self.on_space()
                return True
        except Exception:                                   # noqa: BLE001
            sys.stderr.write(traceback.format_exc())
        return False

    def hook_menu(self):
        """Liga o item 'Espaco = Enter' do menu Dados (criado pelo list_ui) a este modo."""
        try:
            for top in self.win.menuBar().actions():
                menu = top.menu()
                if menu is None:
                    continue
                for act in menu.actions():
                    if act.text().replace("&", "").lower().startswith("espaco = enter"):
                        try:
                            act.toggled.disconnect()
                        except Exception:                   # noqa: BLE001
                            pass
                        act.setCheckable(True)
                        act.blockSignals(True)
                        act.setChecked(self.mode == "enter")
                        act.blockSignals(False)
                        act.toggled.connect(lambda flag: self.set_mode("enter" if flag else "smart"))
                        self.menu_action = act
                        return True
        except Exception:                                   # noqa: BLE001
            sys.stderr.write(traceback.format_exc())
        return False


def install(win, store=None, hook_delay_ms=600):
    try:
        if getattr(win, "space_key", None) is not None:
            return
        cli, cm = win.cli, win.commands
        sk = SpaceKey(win, store)
        cli.input.installEventFilter(sk)
        win.space_key = sk
        if hook_delay_ms is not None:
            QTimer.singleShot(hook_delay_ms, sk.hook_menu)
        orig = cm.start

        def start(token):
            parts = (token or "").strip().split(None, 1)
            if parts and parts[0].upper() in ALIASES:
                cm.cancel(silent=True)
                if len(parts) > 1:
                    sk.set_mode(parts[1].strip())
                else:
                    cli.log("Barra de espaco: modo %s. Use ESPACO SMART|TEXTO|ENTER. Ctrl+Espaco insere espaco comum." % sk.mode.upper())
                return
            orig(token)
        cm.start = start
    except Exception as exc:                                # noqa: BLE001
        sys.stderr.write(traceback.format_exc())
        print("VitaCAD: barra de espaco inteligente indisponivel:", exc)
