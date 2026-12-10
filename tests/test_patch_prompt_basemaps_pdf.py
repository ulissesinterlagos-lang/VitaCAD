"""Regressoes do patch: roteador LIST x desenho e PDF (print_/print)."""
import ast
import os

import pytest

from assistant import boot, tools, tools_list  # noqa: F401
from core import list_ops as LO

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.mark.parametrize("txt", ["desenhe um circulo de raio 5 em 10,20", "crie um circulo de raio 5",
                                 "desenhe um quadrado de 10 na origem", "trace uma linha de 0,0 a 10,10"])
def test_draw_requests_not_listing(txt):
    assert LO.route_text(txt) is None


@pytest.mark.parametrize("txt,kind", [("conte quantos circulos tem na tela e a coordenada do centro de cada um", "circle"),
                                      ("liste os circulos com coordenadas", "circle"),
                                      ("quais as coordenadas do centro de cada circulo", "circle")])
def test_list_requests_still_route(txt, kind):
    r = LO.route_text(txt)
    assert r and r["kind"] == kind


def test_enum_choices_in_examples():
    from assistant import prompt_examples as PE
    for _, call in PE.EXAMPLES:
        t = call["tool"]
        if t.startswith("_") or t not in tools.BY_NAME:
            continue
        for k, v in call["args"].items():
            f = tools.BY_NAME[t].args[k]
            if f.get("type") == "enum":
                assert v in f["choices"], (t, k, v)


def test_pdf_code_uses_print_fallback():
    p = os.path.join(HERE, "ui", "legal_panels.py")
    if not os.path.isfile(p):
        pytest.skip("ui/legal_panels.py ausente")
    src = open(p, encoding="utf-8").read()
    ast.parse(src)
    assert "doc.print(writer)" not in src and 'getattr(doc, "print_", None)' in src


@pytest.mark.parametrize("attrs", [("print_",), ("print",)])
def test_print_fallback_logic(attrs):
    calls = []

    class Doc:
        pass

    for a in attrs:
        setattr(Doc, a, lambda self, w, a=a: calls.append(a))
    doc = Doc()
    _print = getattr(doc, "print_", None) or getattr(doc, "print")
    _print("w")
    assert calls == [attrs[0]]
