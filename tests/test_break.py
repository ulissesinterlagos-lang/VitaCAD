# tests/test_break.py
import sys, os, types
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

from core.break_cmd import BreakSession
from core import break_ops as B
from model import geom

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
            def __init__(self, outer): self.outer = outer
            def prompt(self, msg): pass
            def log(self, msg): self.outer.logs.append(msg)
        self.cli = CLI(self)
        class Viewport:
            units_per_pixel = 1.0
            def pick(self, pt, tol): 
                # Para testes, sempre retorna o primeiro entity
                pass
        self.viewport = Viewport()
    def push_undo(self): pass
    def pop_undo(self): pass
    def _finish(self, msg=None): pass

class FakeWin:
    def __init__(self):
        self.model = types.SimpleNamespace(entities={})
        class Adapter:
            def add(self, eid): pass
            def remove(self, ids): pass
            def set_selection(self, ids): pass
        self.adapter = Adapter()
        self.viewport = types.SimpleNamespace(units_per_pixel=1.0)
        class State:
            def begin_command(self, cmd): pass
        self.state = State()
        self.commands = FakeCM()

class FakeEntity:
    def __init__(self, kind, points, layer="0", radius=1.0, closed=False):
        self.kind = kind
        self.points = points
        self.layer = layer
        self.radius = radius
        self.closed = closed
        self.id = id(self)

def test_break_line_one_point():
    """BREAK linha em 1 ponto (divide em 2)"""
    line_pts = [(0, 0), (10, 0)]
    break_pts = [(5, 0)]
    segments = B.break_line(line_pts, break_pts)
    assert len(segments) == 2
    assert segments[0] == ((0, 0), (5, 0))
    assert segments[1] == ((5, 0), (10, 0))
    print("✓ BREAK linha em 1 ponto")

def test_break_line_two_points():
    """BREAK linha em 2 pontos (remove trecho do meio)"""
    line_pts = [(0, 0), (10, 0)]
    break_pts = [(3, 0), (7, 0)]
    segments = B.break_line(line_pts, break_pts)
    assert len(segments) == 2
    assert segments[0] == ((0, 0), (3, 0))
    assert segments[1] == ((7, 0), (10, 0))
    print("✓ BREAK linha em 2 pontos")

def test_break_arc():
    """BREAK arco em 1 ponto"""
    # Arco de 0 a 90 graus, raio 10, centro (0,0)
    arc_pts = [(10, 0), (7.07, 7.07), (0, 10)]  # 3 pontos definem o arco
    break_pts = [(7.07, 7.07)]  # ponto médio
    segments = B.break_arc(arc_pts, break_pts)
    assert len(segments) == 2
    print("✓ BREAK arco")

def test_break_circle():
    """BREAK círculo em 2 pontos"""
    circle_pts = [(0, 0)]
    radius = 10
    break_pts = [(10, 0), (0, 10)]
    segments = B.break_circle(circle_pts, radius, break_pts)
    assert len(segments) == 2
    print("✓ BREAK círculo")

def test_break_polyline():
    """BREAK polilinha"""
    poly_pts = [(0, 0), (10, 0), (10, 10)]
    break_pts = [(5, 0)]
    segments = B.break_polyline(poly_pts, break_pts, False)
    assert len(segments) == 2
    print("✓ BREAK polilinha")

if __name__ == "__main__":
    test_break_line_one_point()
    test_break_line_two_points()
    test_break_arc()
    test_break_circle()
    test_break_polyline()
    print("\n✅ Todos os testes de break_ops passaram!")