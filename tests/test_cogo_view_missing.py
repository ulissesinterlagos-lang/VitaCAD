from types import SimpleNamespace as NS

from ui import cogo_view as V


def test_patch_view_limits_without_viewport_is_only_a_warning():
    rep = []
    assert V.patch_view_limits(NS(), rep) is False
    assert rep == ["aviso: sem win.viewport (zoom maximo por coordenada nao aplicado)"]
    assert not [r for r in rep if r.startswith(("FALTA", "FALHA"))]
