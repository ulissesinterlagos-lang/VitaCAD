# tests/test_cogo_cpoint_fix.py
import sys, os, types
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# Stub mínimo de PySide6
class _Qt:
    Key_Escape = 16777216
    Key_Space = 32
    Key_Up = 16777235
    Key_Down = 16777237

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
    for mod in ["PySide6", "PySide6.QtCore", "PySide6.QtGui", "PySide6.QtWidgets"]:
        sys.modules[mod] = types.ModuleType(mod)
    sys.modules["PySide6.QtCore"].Qt = _Qt
    sys.modules["PySide6.QtWidgets"].QLineEdit = _QLineEdit
    sys.modules["PySide6.QtWidgets"].QTextEdit = _QTextEdit
    sys.modules["PySide6.QtWidgets"].QVBoxLayout = _QVBoxLayout
    sys.modules["PySide6.QtWidgets"].QWidget = _QWidget
    sys.modules["PySide6.QtGui"].QFont = _QFont
    sys.modules["PySide6.QtGui"].QKeyEvent = _QKeyEvent

from core.cogo_cmd import PointSession, OPT_RX
from core import cogo_table as T_mod

class FakeCM:
    def __init__(self):
        self.logs = []
        self._cmd = None
        self._step = 0
        self._pts = []
        self._sel = set()
        class State:
            def begin_command(self, cmd): pass
        self.state = State()
        class CLI:
            def __init__(self, outer):
                self.outer = outer
            def prompt(self, msg): pass
            def log(self, msg): self.outer.logs.append(msg)
        self.cli = CLI(self)
    def push_undo(self): pass
    def pop_undo(self): pass
    def _finish(self, msg=None): pass

class FakeWin:
    def __init__(self):
        self.model = types.SimpleNamespace(entities={})
        class Adapter:
            def add(self, eid): pass
        self.adapter = Adapter()

def test_opt_rx_not_greedy():
    """OPT_RX não deve consumir tudo após o = (testa token individual)"""
    m = OPT_RX.match("COD=POSTE")
    assert m is not None
    assert m.group(1).lower() == "cod"
    assert m.group(2).strip() == "POSTE"
    
    m = OPT_RX.match("DESC=descricao")
    assert m is not None
    assert m.group(1).lower() == "desc"
    assert m.group(2).strip() == "descricao"
    print("✓ OPT_RX não-guloso (por token)")

def test_submit_multiple_options_and_coords():
    """submit() deve processar múltiplas opções + coordenadas na mesma linha"""
    cm = FakeCM()
    win = FakeWin()
    s = PointSession(cm, win)
    s.opts = {"z": 0.0, "code": "", "desc": "", "prefix": "", "exact_name": ""}
    s.n = 0
    
    created = []
    def fake_create(x, y, z=None):
        created.append((x, y, s.opts["z"] if z is None else z))
    s.create = fake_create
    
    # Usa PREFIXO= para prefixo com auto-numeração
    result = s.submit("Z=100 COD=POSTE DESC=teste PREFIXO=P1 511000 7926000")
    assert result is True
    assert s.opts["z"] == 100.0
    assert s.opts["code"] == "POSTE"
    assert s.opts["desc"] == "teste"
    assert s.opts["prefix"] == "P1"
    assert len(created) == 1
    assert created[0] == (511000.0, 7926000.0, 100.0)
    print("✓ submit() processa opções + coordenadas na mesma linha")

def test_submit_options_then_coords_separate():
    """submit() deve aceitar opções em uma linha e coordenadas na próxima"""
    cm = FakeCM()
    win = FakeWin()
    s = PointSession(cm, win)
    s.opts = {"z": 0.0, "code": "", "desc": "", "prefix": ""}
    s.n = 0
    created = []
    def fake_create(x, y, z=None):
        created.append((x, y, s.opts["z"] if z is None else z))
    s.create = fake_create
    
    s.submit("Z=50 COD=ARVORE")
    assert s.opts["z"] == 50.0
    assert s.opts["code"] == "ARVORE"
    assert len(created) == 0
    
    s.submit("100 200")
    assert len(created) == 1
    assert created[0] == (100.0, 200.0, 50.0)
    print("✓ submit() aceita opções e coordenadas em linhas separadas")

def test_submit_case_insensitive_options():
    """Opções devem ser case-insensitive"""
    cm = FakeCM()
    win = FakeWin()
    s = PointSession(cm, win)
    s.opts = {"z": 0.0, "code": "", "desc": "", "prefix": ""}
    s.n = 0
    created = []
    def fake_create(x, y, z=None):
        created.append((x, y, s.opts["z"] if z is None else z))
    s.create = fake_create
    
    s.submit("z=10 cod=poste 100 200")
    assert s.opts["z"] == 10.0
    assert s.opts["code"] == "poste"
    assert len(created) == 1
    assert created[0] == (100.0, 200.0, 10.0)
    print("✓ submit() opções case-insensitive")

if __name__ == "__main__":
    test_opt_rx_not_greedy()
    test_submit_multiple_options_and_coords()
    test_submit_options_then_coords_separate()
    test_submit_case_insensitive_options()
    print("\n✅ Todos os testes passaram!")