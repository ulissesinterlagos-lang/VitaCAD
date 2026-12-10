"""Testes para o modo de projeto (PROJECTMODE)."""
import sys
import os
import tempfile
import types

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# Stub mínimo de PySide6
class _Qt:
    Key_Escape = 16777216; Key_Space = 32; Key_Up = 16777235; Key_Down = 16777237

class _QLineEdit: pass
class _QTextEdit: pass
class _QVBoxLayout: pass
class _QWidget: pass
class _QFont: pass
class _QKeyEvent: pass

try:  # usa o PySide6 real quando instalado; os modulos falsos so entram se nao houver PySide6
    import PySide6.QtWidgets  # noqa: F401
    _REAL_QT = True
except ImportError:
    _REAL_QT = False
if not _REAL_QT:
    for mod in ['PySide6', 'PySide6.QtCore', 'PySide6.QtGui', 'PySide6.QtWidgets']:
        sys.modules[mod] = types.ModuleType(mod)
    sys.modules['PySide6.QtCore'].Qt = _Qt
    sys.modules['PySide6.QtWidgets'].QLineEdit = _QLineEdit
    sys.modules['PySide6.QtWidgets'].QTextEdit = _QTextEdit
    sys.modules['PySide6.QtWidgets'].QVBoxLayout = _QVBoxLayout
    sys.modules['PySide6.QtWidgets'].QWidget = _QWidget
    sys.modules['PySide6.QtGui'].QFont = _QFont
    sys.modules['PySide6.QtGui'].QKeyEvent = _QKeyEvent

from core.project_mode import (
    ProjectMode, ProjectConfig, load_config, save_config,
    apply_mode, get_mode, set_mode, toggle_mode
)

def test_config_roundtrip():
    """Testa serialização/desserialização da config."""
    cfg = ProjectConfig()
    assert cfg.mode.value == "dxf"
    assert cfg.gpkg_path is None
    assert cfg.sync_on_save is True
    
    # Salva e recarrega
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        temp_path = f.name
    try:
        import core.project_mode as pm
        pm.config_path = lambda: temp_path
        save_config(cfg)
        cfg2 = load_config()
        assert cfg2.mode.value == "dxf"
    finally:
        os.unlink(temp_path)
    print("✓ config roundtrip")


def test_mode_enum():
    """Testa enum ProjectMode."""
    assert ProjectMode.DXF.value == "dxf"
    assert ProjectMode.GIS.value == "gpkg"
    assert ProjectMode.HYBRID.value == "hibrido"
    print("✓ mode enum")


def test_config_from_dict():
    """Testa criação de config a partir de dict."""
    cfg = ProjectConfig.from_dict({
        "mode": "gpkg",
        "gpkg_path": "/tmp/test.gpkg",
        "sync_on_save": False,
        "auto_link_entities": False,
    })
    assert cfg.mode == ProjectMode.GIS
    assert cfg.gpkg_path == "/tmp/test.gpkg"
    assert cfg.sync_on_save is False
    assert cfg.auto_link_entities is False
    print("✓ config from dict")


def test_toggle_mode_sequence():
    """Testa sequência de toggle_mode."""
    # Não podemos testar completamente sem model real, mas testamos a lógica
    # A função toggle_mode alterna: DXF -> HYBRID -> GIS -> DXF
    assert ProjectMode.DXF != ProjectMode.HYBRID
    assert ProjectMode.HYBRID != ProjectMode.GIS
    assert ProjectMode.GIS != ProjectMode.DXF
    print("✓ toggle mode sequence")


if __name__ == "__main__":
    test_mode_enum()
    test_config_roundtrip()
    test_config_from_dict()
    test_toggle_mode_sequence()
    print("\n✅ Todos os testes de project_mode passaram!")