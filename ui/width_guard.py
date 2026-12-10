from __future__ import annotations
import sys
import traceback
from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QTextOption
from PySide6.QtWidgets import (QComboBox, QLabel, QPlainTextEdit, QSizePolicy, QTextEdit, QWidget)
_DOCKS = ("dock_left", "dock_right")
LONG_TEXT = 28
KEEP_MIN = 110


def fix_label(lb):
    """Rotulos curtos (nome de campo, valor, titulo) mantem a largura do texto; so textos longos recebem politica Ignored.
    A versao anterior aplicava Ignored a todos e, em linhas 'rotulo + campo', o rotulo ficava com largura 0 (texto invisivel)."""
    lb.setWordWrap(True)
    sp = lb.sizePolicy()
    longo = len(lb.text() or "") > LONG_TEXT
    sp.setHorizontalPolicy(QSizePolicy.Policy.Ignored if longo else QSizePolicy.Policy.Preferred)
    lb.setSizePolicy(sp)
    if longo or lb.minimumWidth() > KEEP_MIN:
        lb.setMinimumWidth(0)
    lb.setTextInteractionFlags(lb.textInteractionFlags() | Qt.TextInteractionFlag.TextSelectableByMouse)


def fix_widget(root):
    for lb in root.findChildren(QLabel):
        if lb.property("vc_wg"):
            continue
        lb.setProperty("vc_wg", True)
        fix_label(lb)
    for cb in root.findChildren(QComboBox):
        if cb.property("vc_wg"):
            continue
        cb.setProperty("vc_wg", True)
        cb.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        cb.setMinimumContentsLength(10)
    for cls in (QTextEdit, QPlainTextEdit):
        for te in root.findChildren(cls):
            if te.property("vc_wg"):
                continue
            te.setProperty("vc_wg", True)
            te.setLineWrapMode(cls.LineWrapMode.WidgetWidth)
            te.setWordWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)


def _count(win):
    n = 0
    for name in _DOCKS:
        d = getattr(win, name, None)
        if d is not None and d.widget() is not None:
            n += len(d.widget().findChildren(QWidget))
    return n


def apply_all(win):
    try:
        for name in _DOCKS:
            d = getattr(win, name, None)
            if d is not None and d.widget() is not None:
                fix_widget(d.widget())
        win._wg_count = _count(win)
    except Exception:
        sys.stderr.write(traceback.format_exc())


def _tick(win):
    try:
        if _count(win) != getattr(win, "_wg_count", -1):
            apply_all(win)
    except Exception:
        sys.stderr.write(traceback.format_exc())


def diag(win, top=8):
    rows = []
    for name in _DOCKS:
        d = getattr(win, name, None)
        if d is None or d.widget() is None:
            continue
        for w in [d.widget()] + d.widget().findChildren(QWidget):
            if not w.isVisibleTo(d):
                continue
            rows.append((w.minimumSizeHint().width(), w.minimumWidth(), type(w).__name__,
                         (w.objectName() or getattr(w, "text", lambda: "")() or "")[:40], name))
    rows.sort(key=lambda r: -r[0])
    out = ["DOCKDIAG - widgets que mais exigem largura (minimumSizeHint):"]
    for mh, mw, cls, txt, name in rows[:top]:
        out.append("  %4d px (min %d)  %s  %r  [%s]" % (mh, mw, cls, txt, name))
    return out


def install(win):
    apply_all(win)
    tabs = getattr(win, "tabs", None)
    if tabs is not None:
        tabs.currentChanged.connect(lambda _i: QTimer.singleShot(0, lambda: _tick(win)))
    t = QTimer(win)
    t.setTimerType(Qt.TimerType.CoarseTimer)
    t.setInterval(2000)
    t.timeout.connect(lambda: _tick(win))
    t.start()
    win._width_guard_timer = t
    cm = win.commands
    orig_start = cm.start

    def start(token, _o=orig_start):
        if (token or "").strip().upper() == "DOCKDIAG":
            for ln in diag(win):
                win.cli.log(ln)
            return
        _o(token)
    cm.start = start
