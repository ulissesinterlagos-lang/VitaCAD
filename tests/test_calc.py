import math

import pytest

from core.calc_engine import CalcError, Calculator, deg_to_dms, format_dms


def v(expr):
    return Calculator().evaluate(expr)


def test_basic_and_precedence():
    assert v("2+3*4") == 14
    assert v("(2+3)*4") == 20
    assert v("-2^2") == -4
    assert v("2^3^2") == 512
    assert v("10/4") == 2.5
    assert v("7\u00d76\u00f72") == 21
    assert v("50%") == 0.5


def test_implicit_multiplication_and_constants():
    assert v("2\u03c0") == pytest.approx(2 * math.pi)
    assert v("3(4+1)") == 15
    assert v("(1+1)(2+2)") == 8
    assert v("2sin(30)") == pytest.approx(1.0)
    assert v("sin(30)cos(60)") == pytest.approx(0.25)


def test_angle_modes():
    c = Calculator()
    assert c.evaluate("sin(30)") == pytest.approx(0.5)
    c.set_angle("RAD")
    assert c.evaluate("sin(pi/6)") == pytest.approx(0.5)
    c.set_angle("GRA")
    assert c.evaluate("sin(50)") == pytest.approx(math.sin(math.pi / 4))
    c.set_angle("DEG")
    assert c.evaluate("asin(0.5)") == pytest.approx(30.0)
    assert c.evaluate("atan(1)") == pytest.approx(45.0)
    assert c.cycle_angle() == "RAD"


def test_functions():
    assert v("log(1000)") == pytest.approx(3.0)
    assert v("ln(e)") == pytest.approx(1.0)
    assert v("sqrt(16)") == 4
    assert v("cbrt(-27)") == pytest.approx(-3.0)
    assert v("5!") == 120
    assert v("nCr(5,2)") == 10
    assert v("nPr(5,2)") == 20
    assert v("root(3,27)") == pytest.approx(3.0)
    assert v("sinh(0)") == 0
    assert v("Int(-2.5)") == -3
    assert v("Frac(2.75)") == pytest.approx(0.75)
    assert v("logb(2,8)") == pytest.approx(3.0)


def test_dms_input_and_output():
    assert v("12\u00b030\u203215\u2033") == pytest.approx(12 + 30 / 60 + 15 / 3600)
    assert v("sin(30\u00b0)") == pytest.approx(0.5)
    assert deg_to_dms(12.5041666667)[1:3] == (12, 30)
    assert format_dms(12.5) == "12\u00b030\u203200\u2033"


def test_errors():
    for bad, msg in [("1/0", "Math ERROR"), ("sqrt(-1)", "Math ERROR"), ("2+*3", "Syntax ERROR"),
                     ("tan(90)", "Math ERROR"), ("(-8)^0.5", "Math ERROR"), ("foo(2)", "Syntax ERROR"),
                     ("__import__('os')", "Syntax ERROR"), ("", "Syntax ERROR"), ("(2+3", "Syntax ERROR")]:
        with pytest.raises(CalcError) as ei:
            v(bad)
        assert str(ei.value) == msg, bad


def test_memory_ans_variables():
    c = Calculator()
    c.calculate("6*7")
    assert c.ans == 42
    assert c.evaluate("Ans+1") == 43
    c.store("A")
    assert c.evaluate("A*2") == 84
    c.m_plus()
    c.m_plus(8)
    assert c.recall("M") == 50
    c.m_minus(10)
    assert c.evaluate("M") == 40
    c.clear_memory()
    assert c.evaluate("M") == 0


def test_display_formats():
    c = Calculator()
    assert c.calculate("1/3")[1] == "0.3333333333"
    assert c.calculate("2^40")[1] == "1.099511628\u00d710^12"
    assert c.calculate("0.001")[1] == "1\u00d710^-3"
    c.set_display("NORM", 2)
    assert c.calculate("0.001")[1] == "0.001"
    c.set_display("FIX", 2)
    assert c.calculate("2/3")[1] == "0.67"
    c.set_display("SCI", 3)
    assert c.calculate("12345")[1] == "1.235\u00d710^4"
    with pytest.raises(ValueError):
        c.set_display("FIX", 12)


def test_pol_rec_and_fraction():
    c = Calculator()
    assert c.evaluate("Pol(3,4)") == pytest.approx(5.0)
    assert c.last_xy[1] == pytest.approx(math.degrees(math.atan2(4, 3)))
    assert c.evaluate("Rec(10,60)") == pytest.approx(5.0)
    assert c.last_xy[1] == pytest.approx(10 * math.sin(math.radians(60)))
    assert c.to_fraction_text(0.75) == "3\u25024"
    assert c.to_fraction_text(2.75) == "2\u25023\u25024"
    assert c.to_fraction_text(math.pi) is None


def test_exponent_notation_and_comma():
    assert v("1.5E3") == 1500
    assert v("2,5+1") == 3.5
    assert v("sqrt(4)+1") == 3
