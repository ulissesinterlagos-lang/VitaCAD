from types import SimpleNamespace as NS

from ui import cogo_extra as X


def real_like_module():
    """Como o core/dxf_read.py do projeto: parse(text) e apply(drawing, model) (nao apply_drawing)."""
    seen = {}

    def parse(text):
        return NS(stats={"skipped": 2, "kinds": {"POINT": 2}})

    def apply(drawing, model):
        seen["called"] = True
        return {"imported": 1, "skipped": drawing.stats["skipped"]}
    return NS(parse=parse, apply=apply, seen=seen)


def test_hook_installs_on_a_function_named_apply():
    M, rep = real_like_module(), []
    assert X.patch_dxf_read(rep, M) is True and rep == ["ok: dxf_read.parse/apply (POINT)"]
    assert getattr(M.apply, "_vc_cogo", False) and getattr(M.parse, "_vc_cogo", False)
    d = M.parse("0\nSECTION\n2\nENTITIES\n0\nENDSEC\n")
    assert M.apply(d, NS()) == {"imported": 1, "skipped": 2} and M.seen["called"]


def test_old_name_still_accepted():
    M = NS(parse=lambda t: NS(stats={}), apply_drawing=lambda d, m: {})
    rep = []
    assert X.patch_dxf_read(rep, M) is True and rep == ["ok: dxf_read.parse/apply_drawing (POINT)"]
