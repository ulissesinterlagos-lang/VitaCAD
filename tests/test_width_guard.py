import os

import pytest


def _wg():
    """Importa ui.width_guard so dentro do teste: se outro teste deixou um PySide6 falso carregado, pula em vez de quebrar a coleta."""
    try:
        from ui import width_guard as W
        from PySide6.QtCore import Qt
        from PySide6.QtWidgets import QSizePolicy
    except ImportError:
        pytest.skip("PySide6 real indisponivel (modulo falso carregado por outro teste?)")
    return W, QSizePolicy, Qt


class Pol:
    def __init__(self):
        self.h = None

    def setHorizontalPolicy(self, p):
        self.h = p


class FL:
    def __init__(self, text, minw=0, flags=None):
        self._t, self.pol, self.minw, self.wrap, self.flags = text, Pol(), minw, False, flags
        self.sp = None

    def text(self):
        return self._t

    def setWordWrap(self, v):
        self.wrap = v

    def sizePolicy(self):
        return self.pol

    def setSizePolicy(self, sp):
        self.sp = sp

    def minimumWidth(self):
        return self.minw

    def setMinimumWidth(self, w):
        self.minw = w

    def textInteractionFlags(self):
        return self.flags

    def setTextInteractionFlags(self, f):
        self.flags = f


def test_short_labels_keep_width_policy_and_long_ones_stay_ignored():
    W, QSizePolicy, Qt = _wg()
    nof = Qt.TextInteractionFlag.NoTextInteraction
    short, valor, longo = FL("Hachura passo", 96, nof), FL("20.0", 0, nof), FL("72 camadas | 33 objetos | correr o filtro agora", 0, nof)
    for lb in (short, valor, longo):
        W.fix_label(lb)
    assert short.pol.h == QSizePolicy.Policy.Preferred and short.minw == 96 and short.wrap
    assert valor.pol.h == QSizePolicy.Policy.Preferred
    assert longo.pol.h == QSizePolicy.Policy.Ignored and longo.minw == 0
    assert Qt.TextInteractionFlag.TextSelectableByMouse in short.flags
    big = FL("Rotulo", 300, nof)
    W.fix_label(big)
    assert big.minw == 0


def _real_qt():
    try:
        import PySide6.QtCore as qc
        from PySide6.QtWidgets import QApplication
    except ImportError:
        return None
    if getattr(qc, "__file__", None) is None:
        return None
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    return QApplication.instance() or QApplication([])


def test_label_beside_stretching_spin_is_visible_in_narrow_dock():
    app = _real_qt()
    if app is None:
        pytest.skip("PySide6 real indisponivel")
    W, _sp, _qt = _wg()
    from PySide6.QtWidgets import QDoubleSpinBox, QHBoxLayout, QLabel, QWidget
    root = QWidget()
    lay = QHBoxLayout(root)
    lay.setContentsMargins(0, 0, 0, 0)
    lb = QLabel("Grid")
    lb.setMinimumWidth(96)
    lay.addWidget(lb)
    lay.addWidget(QDoubleSpinBox(), 1)
    W.fix_widget(root)
    root.resize(200, 30)
    root.show()
    app.processEvents()
    assert lb.width() >= lb.fontMetrics().horizontalAdvance("Grid")
    root.close()
