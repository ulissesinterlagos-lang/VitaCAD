"""cad_viewport.drawBackground chama background_hook com protecao; main.py instala o mapa automatico."""
import ast
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_draw_background_hook_after_fill_and_guarded():
    src = open(os.path.join(HERE, "cad_viewport.py"), encoding="utf-8").read()
    ast.parse(src)
    body = src[src.index("def drawBackground"):src.index("def drawForeground")]
    assert body.index("fillRect") < body.index("background_hook") < body.index("grid")
    seg = body[body.index("background_hook"):body.index("scale = self.zoom_level")]
    assert "try:" in seg and "except Exception" in seg and "self.background_hook = None" in seg


def test_main_installs_live_map():
    p = os.path.join(HERE, "main.py")
    src = open(p, encoding="utf-8").read()
    ast.parse(src)
    assert "live_basemap_ui" in src and src.index("basemap_menu.install") < src.index("live_basemap_ui.install")
