# tests/test_hgeohnor.py
import sys, os, types
import pytest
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

from core.hgeohnor import HGeoHNOR, get_hgeohnor, converter_elip_para_orto, criar_pontos_validacao_ibge_exemplo

def test_hgeohnor_sem_grade():
    """Sem grade carregada, retorna altitude elipsoidal com aviso."""
    hgeo = HGeoHNOR("")  # caminho vazio
    assert hgeo.esta_carregado() == False
    
    # Converte sem grade - deve retornar z_elip
    with pytest.warns(UserWarning, match="grade nao carregada"):
        z_orto = hgeo.converter(511000.0, 7926000.0, 100.0)
    assert z_orto == 100.0  # fallback retorna z_elip
    print("✓ HGeoHNOR sem grade retorna z_elip")

def test_hgeohnor_singleton():
    """get_hgeohnor retorna instância singleton."""
    # Reset global
    import core.hgeohnor as H_mod
    H_mod._instancia_global = None
    
    h1 = get_hgeohnor()
    h2 = get_hgeohnor()
    assert h1 is h2
    print("✓ get_hgeohnor retorna singleton")

def test_converter_elip_para_orto():
    """Função de conveniência converter_elip_para_orto."""
    import core.hgeohnor as H_mod
    H_mod._instancia_global = None
    
    with pytest.warns(UserWarning, match="grade nao carregada"):
        z = converter_elip_para_orto(511000.0, 7926000.0, 100.0)
    assert z == 100.0
    print("✓ converter_elip_para_orto funciona")

def test_criar_pontos_validacao_ibge_exemplo():
    """Template de 3 pontos de validação IBGE."""
    pts = criar_pontos_validacao_ibge_exemplo()
    assert len(pts) == 3
    for p in pts:
        assert "nome" in p
        assert "x" in p
        assert "y" in p
        assert "z_elip" in p
        assert "z_orto" in p
    print("✓ criar_pontos_validacao_ibge_exemplo retorna 3 pontos")

def test_validar_com_pontos_ibge():
    """Método validar_com_pontos_ibge retorna estrutura esperada."""
    hgeo = HGeoHNOR("")
    # Sem grade carregada
    resultado = hgeo.validar_com_pontos_ibge([
        {"nome": "TEST", "x": 0, "y": 0, "z_elip": 100, "z_orto": 99.5}
    ])
    assert resultado["aprovado"] == False
    assert "erro" in resultado
    print("✓ validar_com_pontos_ibge sem grade retorna erro")

def test_diag_hgeohnor():
    """diag_hgeohnor retorna lista de strings."""
    import core.hgeohnor as H_mod
    H_mod._instancia_global = None
    
    class FakeModel:
        pass
    
    model = FakeModel()
    out = H_mod.diag_hgeohnor(model)
    assert isinstance(out, list)
    assert len(out) > 0
    assert out[0] == "hgeoHNOR DIAG:"
    print("✓ diag_hgeohnor retorna lista")

if __name__ == "__main__":
    test_hgeohnor_sem_grade()
    test_hgeohnor_singleton()
    test_converter_elip_para_orto()
    test_criar_pontos_validacao_ibge_exemplo()
    test_validar_com_pontos_ibge()
    test_diag_hgeohnor()
    print("\n✅ Todos os testes passaram!")