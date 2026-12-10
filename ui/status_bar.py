"""VitaCAD - barra de status sincronizada por sinais de CADState."""
from __future__ import annotations

from PySide6.QtCore import QSignalBlocker, Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QLabel, QPushButton, QStatusBar

FLAGS = [("SNAP", "snap"), ("GRID", "grid"), ("ORTHO", "ortho"),
         ("POLAR", "polar"), ("OSNAP", "osnap")]


class CADStatusBar(QStatusBar):
    def __init__(self, state, parent=None):
        super().__init__(parent)
        self.state = state
        font = QFont("Consolas", 9)
        font.setStyleHint(QFont.StyleHint.Monospace)
        self.coords = QLabel("X: 0.0000, Y: 0.0000, Z: 0.0000")
        self.coords.setFont(font)
        self.coords.setMinimumWidth(320)
        self.addWidget(self.coords)
        self.buttons = {}
        for label, attr in FLAGS:
            b = QPushButton(label)
            b.setObjectName("toggle")
            b.setCheckable(True)
            b.setChecked(bool(getattr(state, attr)))
            b.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            b.clicked.connect(lambda _=False, a=attr: state.toggle(a))
            self.addPermanentWidget(b)
            self.buttons[attr] = b
        self.iso = QPushButton(state.isoplane.label)
        self.iso.setObjectName("toggle")
        self.iso.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.iso.clicked.connect(lambda: state.cycle_isoplane())
        self.addPermanentWidget(self.iso)
        state.changed.connect(self._on_state)

    def _on_state(self, name, value):
        if name in self.buttons:
            b = self.buttons[name]
            if b.isChecked() != bool(value):
                with QSignalBlocker(b):
                    b.setChecked(bool(value))
        elif name == "isoplane":
            self.iso.setText(value.label)

    def set_coordinates(self, x, y):
        self.coords.setText(f"X: {x:.4f}, Y: {y:.4f}, Z: 0.0000")
