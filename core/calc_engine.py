"""VitaCAD - motor da calculadora cientifica (estilo Casio fx-82MS). Sem Qt.

Recursos: Norm1/Norm2, Fix n, Sci n; DEG/RAD/GRA; funcoes trigonometricas e
hiperbolicas (e inversas); log/ln/exp; potencias e raizes; fatorial, nPr, nCr;
Pol/Rec; graus-minutos-segundos; percentual; fracao (S<=>D); memoria M, variaveis
A-F/X/Y, Ans; Ran#, Rnd, Int, Frac. Avaliacao por AST com lista branca (sem eval).
"""
from __future__ import annotations

import ast
import math
import random
import re
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction

MODES_ANGLE = ("DEG", "RAD", "GRA")
VARS = ("A", "B", "C", "D", "E", "F", "X", "Y", "M")


def _fixed(x, n):
    """Arredondamento 'meio para cima' como calculadoras (nao o binario do float)."""
    q = Decimal(1).scaleb(-n)
    return format(Decimal(format(x, ".15g")).quantize(q, rounding=ROUND_HALF_UP), "f")


class CalcError(Exception):
    """Math ERROR / Syntax ERROR."""


def _fact(x):
    if x < 0 or abs(x - round(x)) > 1e-12 or x > 170:
        raise CalcError("Math ERROR")
    return float(math.factorial(int(round(x))))


def _npr(n, r):
    if n < 0 or r < 0 or r > n or abs(n - round(n)) > 1e-12 or abs(r - round(r)) > 1e-12:
        raise CalcError("Math ERROR")
    return float(math.perm(int(round(n)), int(round(r))))


def _ncr(n, r):
    if n < 0 or r < 0 or r > n or abs(n - round(n)) > 1e-12 or abs(r - round(r)) > 1e-12:
        raise CalcError("Math ERROR")
    return float(math.comb(int(round(n)), int(round(r))))


def _cbrt(x):
    return math.copysign(abs(x) ** (1.0 / 3.0), x)


def dms_to_deg(d, m=0.0, s=0.0):
    sign = -1.0 if d < 0 else 1.0
    return sign * (abs(d) + m / 60.0 + s / 3600.0)


def deg_to_dms(x):
    sign = -1 if x < 0 else 1
    x = abs(x)
    d = int(x + 1e-12)
    rest = (x - d) * 60.0
    m = int(rest + 1e-9)
    s = round((rest - m) * 60.0, 6)
    if s >= 60.0:
        s -= 60.0
        m += 1
    if m >= 60:
        m -= 60
        d += 1
    return sign, d, m, s


def format_dms(x):
    sign, d, m, s = deg_to_dms(x)
    ss = ("%.2f" % s).rstrip("0").rstrip(".")
    return ("-" if sign < 0 else "") + "%d\u00b0%02d\u2032%s\u2033" % (d, m, ss.zfill(2) if "." not in ss else ss)


_FUNC_NAMES = {"sin", "cos", "tan", "asin", "acos", "atan", "sinh", "cosh", "tanh",
               "asinh", "acosh", "atanh", "log", "ln", "exp", "sqrt", "cbrt", "abs",
               "fact", "npr", "ncr", "pol", "rec", "rnd", "int", "frac", "dms",
               "logb", "root", "ran", "sgn", "pow10"}


class Calculator:
    def __init__(self):
        self.angle = "DEG"
        self.disp = ("NORM", 1)
        self.vars = {v: 0.0 for v in VARS}
        self.ans = 0.0
        self.last_xy = (0.0, 0.0)

    def _to_rad(self, x):
        if self.angle == "DEG":
            return math.radians(x)
        if self.angle == "GRA":
            return x * math.pi / 200.0
        return x

    def _from_rad(self, x):
        if self.angle == "DEG":
            return math.degrees(x)
        if self.angle == "GRA":
            return x * 200.0 / math.pi
        return x

    def set_angle(self, mode):
        if mode not in MODES_ANGLE:
            raise ValueError(mode)
        self.angle = mode

    def cycle_angle(self):
        i = (MODES_ANGLE.index(self.angle) + 1) % 3
        self.angle = MODES_ANGLE[i]
        return self.angle

    def set_display(self, kind, n=None):
        kind = kind.upper()
        if kind == "NORM":
            self.disp = ("NORM", 2 if n == 2 else 1)
        elif kind in ("FIX", "SCI"):
            n = 0 if n is None else int(n)
            if not 0 <= n <= 9:
                raise ValueError("n deve estar entre 0 e 9")
            self.disp = (kind, n)
        else:
            raise ValueError(kind)

    _RX_DMS = re.compile(r"(\d+(?:\.\d+)?)\s*\u00b0\s*(?:(\d+(?:\.\d+)?)\s*['\u2032]\s*)?(?:(\d+(?:\.\d+)?)\s*(?:\"|\u2033|'')?)?")

    def _prep(self, expr):
        s = str(expr or "").strip()
        if not s:
            raise CalcError("Syntax ERROR")
        s = s.replace("\u00d7", "*").replace("\u00f7", "/").replace("\u2212", "-").replace("\u03c0", "pi")
        if "(" not in s:
            s = s.replace(",", ".")
        s = s.replace(";", ",")
        s = s.replace("\u00b2", "**2").replace("\u00b3", "**3").replace("\u207b\u00b9", "**(-1)")
        s = s.replace("\u221a", "sqrt").replace("\u221b", "cbrt").replace("^", "**")
        s = s.replace("Ans", "ANS").replace("Ran#", "ran()").replace("Ran", "ran()")
        s = self._RX_DMS.sub(lambda m: "dms(%s,%s,%s)" % (m.group(1), m.group(2) or "0", m.group(3) or "0"), s)
        s = re.sub(r"(\d+(?:\.\d*)?)%", r"(\1/100)", s)
        s = re.sub(r"(\d+(?:\.\d*)?)!", r"fact(\1)", s)
        s = re.sub(r"(?<![A-Za-z_])e(?![A-Za-z_0-9(])", "e_const", s)
        return s

    _TOK = re.compile(r"\s*(\d+(?:\.\d*)?(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?|[A-Za-z_][A-Za-z_0-9]*|\*\*|[-+*/%(),])")

    def _implicit_mul(self, s):
        toks, pos = [], 0
        while pos < len(s):
            if s[pos].isspace():
                pos += 1
                continue
            m = self._TOK.match(s, pos)
            if not m:
                raise CalcError("Syntax ERROR")
            toks.append(m.group(1))
            pos = m.end()
        out = []
        for t in toks:
            if out:
                prev = out[-1]
                prev_val = (re.match(r"[\d.]", prev) or prev == ")" or
                            (re.match(r"[A-Za-z_]", prev) and prev.lower() not in _FUNC_NAMES))
                nxt_val = (re.match(r"[\d.]", t) or t == "(" or re.match(r"[A-Za-z_]", t))
                if prev_val and nxt_val:
                    out.append("*")
            out.append(t)
        return " ".join(out)

    def _funcs(self):
        return {
            "sin": lambda x: math.sin(self._to_rad(x)),
            "cos": lambda x: math.cos(self._to_rad(x)),
            "tan": self._tan,
            "asin": lambda x: self._from_rad(math.asin(x)),
            "acos": lambda x: self._from_rad(math.acos(x)),
            "atan": lambda x: self._from_rad(math.atan(x)),
            "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
            "asinh": math.asinh, "acosh": math.acosh, "atanh": math.atanh,
            "log": math.log10, "ln": math.log, "exp": math.exp,
            "sqrt": math.sqrt, "cbrt": _cbrt, "abs": abs, "fact": _fact,
            "npr": _npr, "ncr": _ncr, "int": lambda x: float(math.floor(x)),
            "frac": lambda x: x - math.trunc(x),
            "dms": dms_to_deg, "logb": lambda b, x: math.log(x) / math.log(b),
            "root": lambda n, x: (_cbrt(x) if n == 3 else
                                  math.copysign(abs(x) ** (1.0 / n), x) if (round(n) % 2 == 1 and x < 0) else x ** (1.0 / n)),
            "rnd": lambda x: float("%.10g" % x),
            "ran": lambda: random.random(),
            "sgn": lambda x: (x > 0) - (x < 0), "pow10": lambda x: 10.0 ** x,
            "pol": self._pol, "rec": self._rec,
        }

    def _tan(self, x):
        r = self._to_rad(x)
        if abs(math.cos(r)) < 1e-12:
            raise CalcError("Math ERROR")
        return math.tan(r)

    def _pol(self, x, y):
        self.last_xy = (math.hypot(x, y), self._from_rad(math.atan2(y, x)))
        return self.last_xy[0]

    def _rec(self, r, th):
        t = self._to_rad(th)
        self.last_xy = (r * math.cos(t), r * math.sin(t))
        return self.last_xy[0]

    _BIN = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b,
            ast.Mult: lambda a, b: a * b, ast.Div: lambda a, b: a / b,
            ast.Pow: lambda a, b: a ** b, ast.Mod: lambda a, b: a % b}

    def _ev(self, n, fn):
        if isinstance(n, ast.Expression):
            return self._ev(n.body, fn)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool):
            return float(n.value)
        if isinstance(n, ast.BinOp) and type(n.op) in self._BIN:
            a, b = self._ev(n.left, fn), self._ev(n.right, fn)
            if isinstance(n.op, ast.Pow) and a < 0 and abs(b - round(b)) > 1e-12:
                raise CalcError("Math ERROR")
            r = self._BIN[type(n.op)](a, b)
            if isinstance(r, complex):
                raise CalcError("Math ERROR")
            return r
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.UAdd, ast.USub)):
            v = self._ev(n.operand, fn)
            return -v if isinstance(n.op, ast.USub) else v
        if isinstance(n, ast.Name):
            nm = n.id
            if nm == "pi":
                return math.pi
            if nm == "e_const":
                return math.e
            if nm == "ANS":
                return self.ans
            if nm.upper() in self.vars and len(nm) == 1:
                return self.vars[nm.upper()]
            raise CalcError("Syntax ERROR")
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and not n.keywords:
            f = fn.get(n.func.id.lower())
            if f is None:
                raise CalcError("Syntax ERROR")
            args = [self._ev(a, fn) for a in n.args]
            try:
                return float(f(*args))
            except TypeError:
                raise CalcError("Syntax ERROR")
        raise CalcError("Syntax ERROR")

    def evaluate(self, expr):
        s = self._implicit_mul(self._prep(expr))
        if len(s) > 400:
            raise CalcError("Syntax ERROR")
        try:
            tree = ast.parse(s, mode="eval")
        except SyntaxError:
            raise CalcError("Syntax ERROR")
        if sum(1 for _ in ast.walk(tree)) > 300:
            raise CalcError("Syntax ERROR")
        try:
            v = self._ev(tree, self._funcs())
        except (ZeroDivisionError, OverflowError, ValueError):
            raise CalcError("Math ERROR")
        if math.isnan(v) or math.isinf(v):
            raise CalcError("Math ERROR")
        return v

    def calculate(self, expr):
        """Avalia, atualiza Ans e devolve (valor, texto formatado)."""
        v = self.evaluate(expr)
        v = float("%.12g" % v)
        self.ans = v
        return v, self.format(v)

    def store(self, name, value=None):
        name = name.upper()
        if name not in self.vars:
            raise CalcError("Syntax ERROR")
        self.vars[name] = self.ans if value is None else float(value)

    def recall(self, name):
        return self.vars[name.upper()]

    def m_plus(self, value=None):
        self.vars["M"] += self.ans if value is None else float(value)

    def m_minus(self, value=None):
        self.vars["M"] -= self.ans if value is None else float(value)

    def clear_memory(self):
        for k in self.vars:
            self.vars[k] = 0.0

    def format(self, x):
        x = float("%.10g" % x)
        kind, n = self.disp
        if x == 0:
            return "0" if kind == "NORM" else (_fixed(0.0, n) if kind == "FIX" else self._sci(0.0, n))
        if kind == "FIX":
            return _fixed(x, n)
        if kind == "SCI":
            return self._sci(x, n)
        ax = abs(x)
        lo = 1e-2 if n == 1 else 1e-9
        if ax < lo or ax >= 1e10:
            return self._sci(x, 9)
        txt = "%.10g" % x
        if "e" in txt:
            txt = ("%.10f" % x).rstrip("0").rstrip(".")
        return txt

    @staticmethod
    def _sci(x, n):
        if x == 0:
            return "0" + ("." + "0" * n if n else "") + "\u00d710^0"
        e = int(math.floor(math.log10(abs(x))))
        m = x / 10.0 ** e
        if abs(float(_fixed(m, n))) >= 10.0:
            m /= 10.0
            e += 1
        mt = _fixed(m, n)
        if n == 9:
            mt = mt.rstrip("0").rstrip(".")
        return "%s\u00d710^%d" % (mt, e)

    def to_dms_text(self, x=None):
        return format_dms(self.ans if x is None else x)

    def to_fraction_text(self, x=None, max_den=9999):
        v = self.ans if x is None else x
        f = Fraction(v).limit_denominator(max_den)
        if abs(float(f) - v) > 1e-9 * max(1.0, abs(v)):
            return None
        if f.denominator == 1:
            return str(f.numerator)
        whole = abs(f.numerator) // f.denominator
        rem = abs(f.numerator) % f.denominator
        sign = "-" if f < 0 else ""
        if whole:
            return "%s%d\u2502%d\u2502%d" % (sign, whole, rem, f.denominator)
        return "%s%d\u2502%d" % (sign, rem, f.denominator)
