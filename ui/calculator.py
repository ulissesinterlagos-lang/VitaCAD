"""VitaCAD - calculadora cientifica embutida (layout inspirado na Casio fx-82MS).

Abre com Ctrl+Shift+K, comando CALC/CAL ou menu Utilitarios. A expressao tambem pode ser
digitada pelo teclado (Enter = "="). O motor esta em core/calc_engine.py.
"""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QFont, QGuiApplication, QPainter, QPen
from PySide6.QtWidgets import (QDialog, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QMenu,
                               QPushButton, QVBoxLayout)

from core.calc_engine import CalcError, Calculator

OPS = ("+", "\u00d7", "\u00f7", "*", "/", "^", "\u00b2", "\u00b3", "\u207b\u00b9", "\u2212")

# id, principal, shift, alpha
ROWS = [
    [("shift", "SHIFT", "", ""), ("alpha", "ALPHA", "", ""), ("left", "\u25c4", "", ""),
     ("right", "\u25ba", "", ""), ("mode", "MODE", "CLR", "")],
    [("inv", "x\u207b\u00b9", "x!", ""), ("sqrt", "\u221a", "\u221b", ""), ("sq", "x\u00b2", "x\u00b3", ""),
     ("pow", "^", "\u02e3\u221a", ""), ("log", "log", "10\u02e3", "")],
    [("ln", "ln", "e\u02e3", ""), ("neg", "(\u2212)", "Abs", "A"), ("dms", "\u00b0\u2032\u2033", "\u2192DMS", "B"),
     ("hyp", "hyp", "", "C"), ("sin", "sin", "sin\u207b\u00b9", "D")],
    [("cos", "cos", "cos\u207b\u00b9", "E"), ("tan", "tan", "tan\u207b\u00b9", "F"),
     ("rcl", "RCL", "STO", ""), ("lp", "(", "Pol(", ""), ("rp", ")", "Rec(", "X")],
    [("sd", "S\u21d4D", "Ran#", ""), ("comma", ",", ";", "Y"), ("ncr", "nCr", "nPr", ""),
     ("mplus", "M+", "M\u2212", "M"), ("pi", "\u03c0", "e", "")],
    [("7", "7", "", ""), ("8", "8", "", ""), ("9", "9", "", ""), ("del", "DEL", "INS", ""),
     ("ac", "AC", "OFF", "")],
    [("4", "4", "", ""), ("5", "5", "", ""), ("6", "6", "", ""), ("mul", "\u00d7", "", ""),
     ("div", "\u00f7", "", "")],
    [("1", "1", "", ""), ("2", "2", "", ""), ("3", "3", "", ""), ("add", "+", "", ""),
     ("sub", "\u2212", "", "")],
    [("0", "0", "", ""), ("dot", ".", "", ""), ("exp", "\u00d710\u02e3", "", ""),
     ("ans", "Ans", "%", ""), ("eq", "=", "", "")],
]

# acoes (normal, shift): texto a inserir ou ("fn", nome)
ACT = {
    "inv": ("\u207b\u00b9", "!"), "sqrt": ("\u221a(", "\u221b("), "sq": ("\u00b2", "\u00b3"),
    "pow": ("^", "root("), "log": ("log(", "10^("), "ln": ("ln(", "e^("),
    "neg": ("-", "Abs("), "dms": ("\u00b0", ("fn", "to_dms")),
    "sin": ("sin(", "asin("), "cos": ("cos(", "acos("), "tan": ("tan(", "atan("),
    "rcl": (("fn", "rcl"), ("fn", "sto")), "lp": ("(", "Pol("), "rp": (")", "Rec("),
    "sd": (("fn", "sd"), "Ran#"), "comma": (",", ";"), "ncr": ("nCr(", "nPr("),
    "mplus": (("fn", "m_plus"), ("fn", "m_minus")), "pi": ("\u03c0", "e"),
    "del": (("fn", "del"), ("fn", "del")), "ac": (("fn", "ac"), ("fn", "ac")),
    "mul": ("\u00d7", "\u00d7"), "div": ("\u00f7", "\u00f7"), "add": ("+", "+"), "sub": ("\u2212", "\u2212"),
    "dot": (".", "."), "exp": ("E", "\u03c0"), "ans": ("Ans", "%"), "eq": (("fn", "eq"), ("fn", "eq")),
}
ALPHA = {"neg": "A", "dms": "B", "hyp": "C", "sin": "D", "cos": "E", "tan": "F",
         "rp": "X", "comma": "Y", "mplus": "M"}


class _Key(QPushButton):
    def __init__(self, kid, main, shift, alpha, parent=None):
        super().__init__(parent)
        self.kid, self.main, self.shift_lbl, self.alpha_lbl = kid, main, shift, alpha
        self.setMinimumSize(50, 34)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        tip = main + (("   SHIFT: " + shift) if shift else "") + (("   ALPHA: " + alpha) if alpha else "")
        self.setToolTip(tip)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        k = self.kid
        if k.isdigit() or k in ("dot", "exp", "ans"):
            bg = "#4b4e57"
        elif k in ("del", "ac"):
            bg = "#a8442f"
        elif k in ("eq", "add", "sub", "mul", "div"):
            bg = "#2f6f7a"
        elif k in ("shift", "alpha", "mode", "left", "right"):
            bg = "#2c3038"
        else:
            bg = "#1f2229"
        c = QColor(bg)
        if self.isDown():
            c = c.lighter(150)
        elif self.underMouse():
            c = c.lighter(120)
        p.setPen(QPen(QColor("#6a6f7a"), 1))
        p.setBrush(c)
        r = self.rect().adjusted(1, 1, -1, -1)
        p.drawRoundedRect(r, 6, 6)
        small = QFont(self.font())
        base_pt = self.font().pointSizeF()
        if base_pt <= 0:
            base_pt = 12.0  # fallback padrao se fonte nao tem tamanho definido
        small.setPointSizeF(max(6.0, base_pt - 2.5))
        p.setFont(small)
        if self.shift_lbl:
            p.setPen(QColor("#f1c40f"))
            p.drawText(r.adjusted(5, 2, 0, 0), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop,
                       self.shift_lbl)
        if self.alpha_lbl:
            p.setPen(QColor("#ff6b6b"))
            p.drawText(r.adjusted(0, 2, -5, 0), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop,
                       self.alpha_lbl)
        big = QFont(self.font())
        big.setBold(True)
        p.setFont(big)
        p.setPen(QColor("#ffffff"))
        p.drawText(r.adjusted(0, 8, 0, 0), Qt.AlignmentFlag.AlignCenter, self.main)
        p.end()


class CalculatorDialog(QDialog):
    send_to_command = Signal(str)

    def __init__(self, parent=None, engine=None):
        super().__init__(parent)
        self.engine = engine or Calculator()
        self.setWindowTitle("Calculadora - fx-82MS")
        self.setWindowFlag(Qt.WindowType.Tool, True)
        self._shift = self._alpha = self._hyp = False
        self._store_pending = self._recall_pending = False
        self._fresh = False
        self._frac_view = False
        self._build()
        self._refresh_flags()

    def _build(self):
        self.setStyleSheet(
            "QDialog{background:#15171c;} QPushButton{color:#fff;}"
            "QLineEdit{background:#cfd8b4;color:#1b1f10;border:2px inset #8a9270;"
            "font-family:Consolas;font-size:15pt;padding:2px 6px;}"
            "QLabel#res{background:#cfd8b4;color:#1b1f10;border:2px inset #8a9270;"
            "font-family:Consolas;font-size:20pt;font-weight:bold;padding:2px 8px;}"
            "QLabel#flags{color:#2a3015;background:#cfd8b4;font-family:Consolas;font-size:8pt;"
            "padding:0 8px;} QPushButton#aux{background:#2c3038;border:1px solid #555;"
            "border-radius:5px;padding:5px 10px;}")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(10, 10, 10, 10)
        lay.setSpacing(6)
        self.flags = QLabel("")
        self.flags.setObjectName("flags")
        self.expr = QLineEdit()
        self.expr.setPlaceholderText("expressao")
        self.expr.returnPressed.connect(self._equals)
        self.expr.textEdited.connect(lambda _t: setattr(self, "_fresh", False))
        self.res = QLabel("0")
        self.res.setObjectName("res")
        self.res.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.res.setMinimumHeight(40)
        lay.addWidget(self.flags)
        lay.addWidget(self.expr)
        lay.addWidget(self.res)
        grid = QGridLayout()
        grid.setSpacing(4)
        self.keys = {}
        for r, row in enumerate(ROWS):
            for c, (kid, main, shift, alpha) in enumerate(row):
                kb = _Key(kid, main, shift, alpha)
                kb.clicked.connect(lambda _=False, k=kid: self.press(k))
                self.keys[kid] = kb
                grid.addWidget(kb, r, c)
        lay.addLayout(grid)
        aux = QHBoxLayout()
        for text, fn in (("Copiar", self._copy), ("Enviar ao comando", self._send), ("Fechar", self.close)):
            b = QPushButton(text)
            b.setObjectName("aux")
            b.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            b.clicked.connect(fn)
            aux.addWidget(b)
        lay.addLayout(aux)
        self.resize(360, 560)

    def _refresh_flags(self):
        e = self.engine
        kind, n = e.disp
        disp = "Norm%d" % n if kind == "NORM" else "%s%d" % (kind.title(), n)
        mem = " M" if e.vars["M"] else ""
        parts = [("S " if self._shift else "") + ("A " if self._alpha else "") + ("hyp " if self._hyp else ""),
                 e.angle, disp + mem,
                 "STO\u25ba" if self._store_pending else ("RCL\u25ba" if self._recall_pending else "")]
        self.flags.setText("   ".join(p for p in parts if p))

    def _ins(self, text):
        if self._fresh:
            self.expr.clear()
            if text and (text in OPS or text.startswith(OPS)):
                self.expr.insert("Ans")
            self._fresh = False
        self.expr.insert(text)
        self.expr.setFocus()

    def press(self, kid):
        sh, al = self._shift, self._alpha
        if kid == "shift":
            self._shift = not self._shift
            self._alpha = False
            return self._refresh_flags()
        if kid == "alpha":
            self._alpha = not self._alpha
            self._shift = False
            return self._refresh_flags()
        if kid == "hyp" and not al:
            self._hyp = not self._hyp
            return self._refresh_flags()
        self._shift = self._alpha = False
        if kid == "left":
            self.expr.setCursorPosition(max(0, self.expr.cursorPosition() - 1))
        elif kid == "right":
            self.expr.setCursorPosition(self.expr.cursorPosition() + 1)
        elif kid == "mode":
            if sh:
                self.engine.clear_memory()
                self.res.setText("Memoria zerada")
            else:
                self._mode_menu()
        elif kid.isdigit():
            self._ins(kid)
        elif al and kid in ALPHA:
            self._alpha_var(ALPHA[kid])
        elif kid in ("sin", "cos", "tan") and self._hyp:
            self._hyp = False
            base = {"sin": "sinh(", "cos": "cosh(", "tan": "tanh("}[kid]
            self._ins(("a" + base) if sh else base)
        elif kid in ACT:
            self._act(ACT[kid][1 if sh else 0])
        self._refresh_flags()

    def _alpha_var(self, name):
        if self._store_pending:
            self.engine.store(name)
            self._store_pending = False
            self.res.setText("%s = %s" % (name, self.engine.format(self.engine.ans)))
        else:
            self._recall_pending = False
            self._ins(name)

    def _act(self, a):
        if isinstance(a, tuple):
            getattr(self, "_fn_" + a[1])()
        else:
            self._ins(a)

    def _fn_eq(self):
        self._equals()

    def _fn_del(self):
        self.expr.backspace()
        self.expr.setFocus()

    def _fn_ac(self):
        self.expr.clear()
        self.res.setText("0")
        self._fresh = False
        self._store_pending = self._recall_pending = False

    def _fn_rcl(self):
        self._recall_pending = True
        self._store_pending = False
        self._alpha = True

    def _fn_sto(self):
        self._store_pending = True
        self._recall_pending = False
        self._alpha = True

    def _fn_m_plus(self):
        self.engine.m_plus()
        self.res.setText("M = " + self.engine.format(self.engine.vars["M"]))

    def _fn_m_minus(self):
        self.engine.m_minus()
        self.res.setText("M = " + self.engine.format(self.engine.vars["M"]))

    def _fn_to_dms(self):
        self.res.setText(self.engine.to_dms_text())

    def _fn_sd(self):
        self._frac_view = not self._frac_view
        txt = self.engine.to_fraction_text() if self._frac_view else None
        self.res.setText(txt or self.engine.format(self.engine.ans))
        if self._frac_view and txt is None:
            self._frac_view = False

    def _equals(self):
        text = self.expr.text().strip()
        if not text:
            return
        try:
            _v, out = self.engine.calculate(text)
            self.res.setText(out)
            self._fresh = True
            self._frac_view = False
        except CalcError as exc:
            self.res.setText(str(exc))
        except Exception:
            self.res.setText("Syntax ERROR")
        self._refresh_flags()

    def _mode_menu(self):
        m = QMenu(self)
        for label, fn in (("Deg", lambda: self.engine.set_angle("DEG")),
                          ("Rad", lambda: self.engine.set_angle("RAD")),
                          ("Gra", lambda: self.engine.set_angle("GRA")),
                          ("Norm 1", lambda: self.engine.set_display("NORM", 1)),
                          ("Norm 2", lambda: self.engine.set_display("NORM", 2))):
            m.addAction(label, fn)
        sub = m.addMenu("Fix")
        for i in range(10):
            sub.addAction("Fix %d" % i, lambda n=i: self.engine.set_display("FIX", n))
        sub = m.addMenu("Sci")
        for i in range(10):
            sub.addAction("Sci %d" % i, lambda n=i: self.engine.set_display("SCI", n))
        k = self.keys["mode"]
        m.exec(k.mapToGlobal(k.rect().bottomLeft()))
        self._refresh_flags()
        if self._fresh:
            self.res.setText(self.engine.format(self.engine.ans))

    def _plain_result(self):
        return format(self.engine.ans, ".10g")

    def _copy(self):
        QGuiApplication.clipboard().setText(self._plain_result())

    def _send(self):
        self.send_to_command.emit(self._plain_result())

    def keyPressEvent(self, e):
        if e.key() == Qt.Key.Key_Escape:
            self.close()
            return
        super().keyPressEvent(e)
