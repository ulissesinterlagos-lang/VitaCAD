import pytest

from core import space_rules as R


@pytest.mark.parametrize("text,mode,kw,exp", [
    ("", "smart", {}, "repeat"), ("", "texto", {}, "repeat"), ("", "enter", {}, "repeat"),
    ("   ", "smart", {}, "literal"),
    ("L", "smart", {}, "enter"), ("PLINE", "smart", {}, "enter"), ("10,20", "smart", dict(idle=False, cmd="LINE"), "enter"),
    ("U", "smart", dict(idle=False, cmd="PLINE"), "enter"),
    ("MULTIPLE", "smart", {}, "literal"), ("mult", "smart", {}, "literal"), ("DSTYLE", "smart", {}, "literal"),
    ("BASEMAP", "smart", {}, "literal"), ("OSNAP", "smart", {}, "literal"), ("ESPACO", "smart", {}, "literal"),
    ("MULTIPLE", "smart", dict(idle=False, cmd="LINE"), "enter"),             # so vale ocioso
    ("DSTYLE NEW", "smart", {}, "literal"), ("MOD Meu x=1", "smart", {}, "literal"), ("abc ", "smart", {}, "literal"),
    ("ola", "smart", dict(idle=False, cmd="TEXT"), "literal"), ("ola", "smart", dict(idle=False, cmd="mtext"), "literal"),
    ("ola", "smart", dict(idle=False, cmd="LINE"), "enter"),
    ("T", "smart", dict(idle=False, cmd="PEDIT", join_stage=True), "literal"),
    ("tol", "smart", dict(idle=False, cmd="PEDIT", join_stage=True), "literal"),
    ("T", "smart", dict(idle=False, cmd="PEDIT", join_stage=False), "enter"),
    ("L", "texto", {}, "literal"), ("10,20", "texto", dict(idle=False, cmd="LINE"), "literal"),
    ("L", "enter", {}, "enter"), ("MULTIPLE", "enter", {}, "enter"), ("a b", "enter", {}, "enter"),
])
def test_decide(text, mode, kw, exp):
    assert R.decide(text, mode, **kw) == exp


def test_normalize_mode():
    assert [R.normalize_mode(x) for x in ("SMART", " texto ", "Enter", "literal", "antigo", "x", None)] == \
        ["smart", "texto", "enter", "texto", "enter", "smart", "smart"]
    assert R.normalize_mode("x", "enter") == "enter"
