# -*- coding: utf-8 -*-
"""VitaCAD - controle de OSNAP (snap de objeto) como no AutoCAD.

- Botao OSNAP da barra de status ("OSNAP v"): clique no TEXTO liga/desliga; clique na SETA (extremo direito do botao)
  ou clique direito abre a lista de modos (marque/desmarque).
- F3 liga/desliga (ja existia). Menu View > "Configuracoes de snap de objeto...". Comandos: OSNAP, OSMODE [n].
- Modos: ponto final, medio, centro, no (pontos topograficos), quadrante, intersecao, insercao, perpendicular,
  tangente (estes dois usam o ultimo ponto clicado) e mais proximo. A escolha fica salva.
OSNAP            abre a janela | OSNAP ON|OFF | OSNAP END MID INT ... (define a lista; ALL, NONE, PADRAO, TOPOGRAFIA)
OSMODE           mostra o valor | OSMODE n define (bits do AutoCAD; +16384 = desligado)
"""
from __future__ import annotations

import sys
import traceback

from PySide6.QtCore import QEvent, QObject, QPoint, QPointF, QSettings, Qt
from PySide6.QtWidgets import (QCheckBox, QDialog, QGridLayout, QHBoxLayout, QLabel, QMenu, QPushButton, QVBoxLayout)

from core import osnap_ext as X
from core import osnap_ops as O

ALIASES = {"OSNAP", "OS"}
OSMODE_ALIASES = {"OSMODE"}
ARROW_ZONE = 20


def hit_arrow(x, width, zone=ARROW_ZONE):
    """True se o clique caiu na zona da seta (extremo direito do botao)."""
    return width > 2 * zone and x >= width - zone


class _Store:
    def __init__(self):
        self.q = QSettings("VitaCAD", "VitaCAD")

    def get(self, key, default=None):
        try:
            v = self.q.value(key, default)
            return default if v is None else v
        except Exception:                                  # noqa: BLE001
            return default

    def set(self, key, value):
        try:
            self.q.setValue(key, value)
        except Exception:                                  # noqa: BLE001
            pass


class _ArrowFilter(QObject):
    """Clique na seta do botao OSNAP abre o menu de modos; no resto do botao, comportamento normal (liga/desliga)."""

    def __init__(self, ctl, btn):
        super().__init__(btn)
        self.ctl, self.btn = ctl, btn

    def eventFilter(self, obj, ev):
        try:
            if ev.type() == QEvent.Type.MouseButtonPress and ev.button() == Qt.MouseButton.LeftButton:
                if hit_arrow(ev.position().x(), obj.width()):
                    self.ctl.popup_at(obj)
                    return True
        except Exception:                                  # noqa: BLE001
            sys.stderr.write(traceback.format_exc())
        return False


class OsnapController:
    def __init__(self, win, store=None):
        self.win = win
        self.state = win.state
        self.store = store or _Store()
        self.menu = None

    def _log(self, msg):
        try:
            self.win.cli.log(msg)
        except Exception:                                  # noqa: BLE001
            print(msg)

    def load(self):
        modes = O.loads(self.store.get("snap/modes", None), O.DEFAULT)
        on = str(self.store.get("snap/on", "true")).lower() not in ("false", "0", "no")
        self.state.osnap_modes = modes
        self.state.osnap = on

    def save(self, *_a):
        self.store.set("snap/modes", O.dumps(self.state.osnap_modes))
        self.store.set("snap/on", "true" if self.state.osnap else "false")

    def modes(self):
        return O.normalize(self.state.osnap_modes)

    def set_modes(self, modes, announce=True):
        self.state.osnap_modes = O.normalize(modes)
        self.save()
        if announce:
            self._log(O.describe(self.state.osnap_modes, self.state.osnap))

    def toggle_mode(self, key, on):
        cur = set(self.modes())
        (cur.add if on else cur.discard)(key)
        self.set_modes(cur, announce=False)
        if on and not self.state.osnap:
            self.state.osnap = True
        self.save()

    def set_master(self, on):
        self.state.osnap = bool(on)
        self.save()

    def command(self, name, arg=""):
        words = (arg or "").split()
        try:
            if name == "OSMODE":
                if not words:
                    self._log(O.describe(self.modes(), self.state.osnap))
                    return
                modes, on = O.osmode_to_modes(int(float(words[0])))
                self.state.osnap_modes = modes
                self.state.osnap = on
                self.save()
                self._log(O.describe(modes, on))
            elif not words:
                self.open_dialog()
            elif words[0].upper() in ("ON", "LIGAR"):
                self.set_master(True)
                self._log(O.describe(self.modes(), True))
            elif words[0].upper() in ("OFF", "DESLIGAR"):
                self.set_master(False)
                self._log(O.describe(self.modes(), False))
            else:
                self.set_modes(O.parse_words(words))
                if self.modes() and not self.state.osnap:
                    self.set_master(True)
        except ValueError as exc:
            self._log("OSNAP: %s" % exc)

    def fill_menu(self, menu):
        menu.clear()
        cur = set(self.modes())
        a = menu.addAction("Snap de objeto ligado (F3)")
        a.setCheckable(True)
        a.setChecked(bool(self.state.osnap))
        a.triggered.connect(lambda checked=False: self.set_master(bool(checked)))
        menu.addSeparator()
        for key, bit, pt, en, ab, needs, desc in O.MODES:
            act = menu.addAction("%s  (%s)%s" % (pt, ab, "  *" if needs else ""))
            act.setCheckable(True)
            act.setChecked(key in cur)
            try:
                act.setToolTip(desc + (" - usa o ultimo ponto clicado" if needs else ""))
            except Exception:                              # noqa: BLE001
                pass
            act.triggered.connect(lambda checked=False, k=key: self.toggle_mode(k, bool(checked)))
        menu.addSeparator()
        for text, modes in (("Selecionar todos", O.KEYS), ("Limpar todos", ()), ("Padrao", O.DEFAULT),
                            ("Topografia", O.PRESETS["topografia"])):
            menu.addAction(text).triggered.connect(lambda checked=False, m=modes: self.set_modes(m))
        menu.addSeparator()
        menu.addAction("Configuracoes de snap de objeto...").triggered.connect(lambda checked=False: self.open_dialog())

    def build_menu(self):
        if self.menu is None:
            self.menu = QMenu(self.win)
            self.menu.aboutToShow.connect(lambda: self.fill_menu(self.menu))
        self.fill_menu(self.menu)
        return self.menu

    def popup_at(self, widget, above=True):
        m = self.build_menu()
        try:
            h = m.sizeHint().height()
            m.exec(widget.mapToGlobal(QPoint(0, -h if above else widget.height())))
        except Exception:                                  # noqa: BLE001
            sys.stderr.write(traceback.format_exc())

    def open_dialog(self):
        OsnapDialog(self).exec()


class OsnapDialog(QDialog):
    def __init__(self, ctl):
        super().__init__(ctl.win)
        self.ctl = ctl
        self.setWindowTitle("Configuracoes de snap de objeto")
        self.boxes = {}
        grid = QGridLayout()
        cur = set(ctl.modes())
        for i, (key, bit, pt, en, ab, needs, desc) in enumerate(O.MODES):
            cb = QCheckBox("%s (%s)%s" % (pt, ab, " *" if needs else ""))
            cb.setChecked(key in cur)
            cb.setToolTip(desc + (" - usa o ultimo ponto clicado" if needs else ""))
            self.boxes[key] = cb
            grid.addWidget(cb, i // 2, i % 2)
        self.master = QCheckBox("Snap de objeto ligado (F3)")
        self.master.setChecked(bool(ctl.state.osnap))
        row = QHBoxLayout()
        for text, modes in (("Todos", O.KEYS), ("Nenhum", ()), ("Padrao", O.DEFAULT), ("Topografia", O.PRESETS["topografia"])):
            b = QPushButton(text)
            b.clicked.connect(lambda checked=False, m=modes: self._preset(m))
            row.addWidget(b)
        note = QLabel("* Perpendicular e tangente usam o ultimo ponto clicado do comando em andamento.")
        note.setWordWrap(True)
        ok, cancel = QPushButton("OK"), QPushButton("Cancelar")
        ok.clicked.connect(self._ok)
        cancel.clicked.connect(self.reject)
        bar = QHBoxLayout()
        bar.addStretch(1)
        bar.addWidget(ok)
        bar.addWidget(cancel)
        lay = QVBoxLayout(self)
        lay.addWidget(self.master)
        lay.addLayout(grid)
        lay.addLayout(row)
        lay.addWidget(note)
        lay.addLayout(bar)

    def _preset(self, modes):
        s = set(modes)
        for k, cb in self.boxes.items():
            cb.setChecked(k in s)

    def _ok(self):
        self.ctl.set_modes([k for k, cb in self.boxes.items() if cb.isChecked()], announce=False)
        self.ctl.set_master(self.master.isChecked())
        self.ctl._log(O.describe(self.ctl.modes(), self.ctl.state.osnap))
        self.accept()


def _find_menu(win, name):
    for act in win.menuBar().actions():
        if act.text().replace("&", "").strip().lower() == name and act.menu() is not None:
            return act.menu()
    return None


def install(win):
    if getattr(win, "osnap_ctl", None) is not None:
        return
    try:
        import cad_viewport as CV
        ctl = win.osnap_ctl = OsnapController(win)
        ctl.load()
        CV.OSNAP_LABELS.update({"tangent": "Tangente", "insertion": "Insercao", "node": "No",
                                "perpendicular": "Perpendicular", "nearest": "Mais proximo",
                                "intersection": "Intersecao"})
        win.viewport.set_osnap_provider(X.make_provider(win.model, win.state, CV.OsnapHit, QPointF))
        win.state.changed.connect(lambda name, _v: ctl.save() if name in ("osnap", "osnap_modes") else None)
        btn = getattr(win, "status", None) and win.status.buttons.get("osnap")
        if btn is not None:
            btn.setText("OSNAP \u25be")
            btn.setToolTip("Snap de objeto (F3). Clique na seta \u25be ou com o botao direito: escolher modos")
            btn.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
            btn.customContextMenuRequested.connect(lambda _p, b=btn: ctl.popup_at(b))
            flt = _ArrowFilter(ctl, btn)
            btn.installEventFilter(flt)
            btn._arrow_filter = flt
        view = _find_menu(win, "view")
        if view is not None:
            view.addSeparator()
            view.addAction("Configuracoes de snap de objeto...").triggered.connect(lambda checked=False: ctl.open_dialog())
        cm = win.commands
        orig = cm.start

        def start(token, _o=orig):
            parts = (token or "").strip().split(None, 1)
            if parts and (parts[0].upper() in ALIASES or parts[0].upper() in OSMODE_ALIASES):
                ctl.command(parts[0].upper(), parts[1] if len(parts) > 1 else "")
                return
            _o(token)
        cm.start = start
    except Exception as exc:                               # noqa: BLE001
        sys.stderr.write(traceback.format_exc())
        print("VitaCAD: controle de OSNAP indisponivel:", exc)
