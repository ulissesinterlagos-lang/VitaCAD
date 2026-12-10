import ast
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_draw_foreground_hook_guarded_and_before_crosshair():
    src = open(os.path.join(HERE, "cad_viewport.py"), encoding="utf-8").read()
    ast.parse(src)
    body = src[src.index("def drawForeground"):src.index("def _draw_crosshair")]
    assert body.index("_draw_tracking") < body.index("foreground_hook") < body.index("_draw_crosshair")
    seg = body[body.index("foreground_hook"):body.index("_draw_crosshair(painter)")]
    assert "try:" in seg and "except Exception" in seg and "self.foreground_hook = None" in seg


def test_main_installs_ghost():
    src = open(os.path.join(HERE, "main.py"), encoding="utf-8").read()
    ast.parse(src)
    assert "preview_ui.install" in src
