"""VitaCAD - linha de comando (historico + input com fluxo AutoCAD)."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QKeyEvent
from PySide6.QtWidgets import QLineEdit, QTextEdit, QVBoxLayout, QWidget


class _Input(QLineEdit):
    escape_pressed = Signal()
    space_pressed = Signal()
    history_requested = Signal(int)

    def keyPressEvent(self, e: QKeyEvent):
        k = e.key()
        if k == Qt.Key.Key_Escape:
            self.escape_pressed.emit()
            e.accept()
            return
        if k == Qt.Key.Key_Space:
            self.space_pressed.emit()
            e.accept()
            return
        if k in (Qt.Key.Key_Up, Qt.Key.Key_Down):
            self.history_requested.emit(-1 if k == Qt.Key.Key_Up else 1)
            e.accept()
            return
        super().keyPressEvent(e)


class CommandLineWidget(QWidget):
    command_submitted = Signal(str)
    cancel_requested = Signal()
    repeat_last_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 2, 4, 2)
        lay.setSpacing(2)
        font = QFont("Consolas", 9)
        font.setStyleHint(QFont.StyleHint.Monospace)
        self.history = QTextEdit()
        self.history.setReadOnly(True)
        self.history.document().setMaximumBlockCount(2000)
        self.history.setFont(font)
        self.input = _Input()
        self.input.setFont(font)
        self.input.setPlaceholderText("Command:")
        lay.addWidget(self.history, 1)
        lay.addWidget(self.input, 0)
        self._hist = []
        self._hi = 0
        self.input.returnPressed.connect(self._submit)
        self.input.escape_pressed.connect(self.cancel_requested)
        self.input.space_pressed.connect(self._on_space)
        self.input.history_requested.connect(self._browse)
        self.log("VitaCAD 1.0 - motor CAD 2D. Digite um comando (L, C, PL, REC, A, H, I, LA, PR).")

    def _on_space(self):
        if self.input.text().strip():
            self._submit()
        else:
            self.repeat_last_requested.emit()

    def _submit(self):
        t = self.input.text().strip()
        self.input.clear()
        if t:
            self._hist.append(t)
            self._hi = len(self._hist)
            self.log(f"Command: {t}")
        self.command_submitted.emit(t)

    def _browse(self, step):
        if not self._hist:
            return
        self._hi = max(0, min(len(self._hist) - 1, self._hi + step))
        self.input.setText(self._hist[self._hi])

    def append_text_and_focus(self, text):
        self.input.insert(text)
        self.input.setFocus(Qt.FocusReason.OtherFocusReason)

    def take_text(self):
        t = self.input.text().strip()
        self.input.clear()
        return t

    def log(self, msg):
        self.history.append(msg)
        sb = self.history.verticalScrollBar()
        sb.setValue(sb.maximum())

    prompt = log
