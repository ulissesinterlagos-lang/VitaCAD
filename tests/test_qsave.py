import sys
import types

from core import qsave_ops as Q


class Cli:
    def __init__(self):
        self.lines = []

    def log(self, s):
        self.lines.append(s)


class CM:
    def __init__(self, write=True, boom=False):
        self.exported, self.write, self.boom, self.cancelled, self.started = [], write, boom, [], []

    def export_dxf(self, path):
        if self.boom:
            raise RuntimeError("disco cheio")
        self.exported.append(path)
        if self.write:
            with open(path, "w") as fh:
                fh.write("NOVO")

    def cancel(self, silent=False):
        self.cancelled.append(silent)

    def start(self, token):
        self.started.append(token)


class Ps:
    def __init__(self):
        self.saved = []

    def save_sidecar(self, p):
        self.saved.append(p)


class Win:
    def __init__(self, path=None, **kw):
        self._doc_path = path
        self.commands, self.cli, self.ps = CM(**kw), Cli(), Ps()
        self.dialog_calls, self.events = 0, []

    def _on_save(self):
        self.dialog_calls += 1
        return True

    def _mark_clean(self):
        self.events.append("clean")

    def _set_title(self):
        self.events.append("title")


def test_without_current_file_falls_back_to_save_dialog():
    w = Win(None)
    assert Q.qsave(w) is True and w.dialog_calls == 1 and not w.commands.exported


def test_saves_in_place_makes_one_backup_and_updates_state(tmp_path):
    p = tmp_path / "a.dxf"
    p.write_text("ORIGINAL")
    w = Win(str(p))
    hooks = []
    assert Q.qsave(w, lambda win, name, path: hooks.append((name, path))) is True
    assert p.read_text() == "NOVO" and (tmp_path / "a.dxf.qsave.bak").read_text() == "ORIGINAL"
    assert hooks == [("after_save", str(p))] and w.ps.saved == [str(p)] and w.events == ["clean", "title"]
    assert any("copia do original" in l for l in w.cli.lines) and any("salvo em" in l for l in w.cli.lines)
    p.write_text("EDITADO")
    assert Q.qsave(w) is True
    assert (tmp_path / "a.dxf.qsave.bak").read_text() == "ORIGINAL" and w.dialog_calls == 0


def test_failures_return_false_and_do_not_mark_clean(tmp_path):
    p = tmp_path / "b.dxf"
    p.write_text("X")
    w = Win(str(p), boom=True)
    assert Q.qsave(w) is False and "falha ao salvar" in w.cli.lines[-1] and w.events == []
    w2 = Win(str(tmp_path / "novo.dxf"), write=False)
    assert Q.qsave(w2) is False and "nao foi possivel gravar" in w2.cli.lines[-1] and w2.events == []


def test_hook_and_sidecar_errors_do_not_break_save(tmp_path):
    w = Win(str(tmp_path / "c.dxf"))
    w.ps = types.SimpleNamespace(save_sidecar=lambda path: 1 / 0)

    def bad_hook(*a):
        raise ValueError("x")
    assert Q.qsave(w, bad_hook) is True and w.events == ["clean", "title"]


def _fake_qt(monkeypatch):
    class Sig:
        def __init__(self):
            self.fns = []

        def connect(self, f):
            self.fns.append(f)

    class QAction:
        def __init__(self, text, parent=None):
            self.t, self.shortcut, self.context, self.triggered, self.tip = text, None, None, Sig(), None

        def text(self):
            return self.t

        def setShortcut(self, s):
            self.shortcut = s

        def setShortcutContext(self, c):
            self.context = c

        def setToolTip(self, t):
            self.tip = t

        def menu(self):
            return getattr(self, "_menu", None)

    class Ctx:
        ApplicationShortcut = "APP"

    qtcore = types.ModuleType("PySide6.QtCore")
    qtcore.Qt = types.SimpleNamespace(ShortcutContext=Ctx)
    qtgui = types.ModuleType("PySide6.QtGui")
    qtgui.QAction, qtgui.QKeySequence = QAction, lambda s: "KS:" + s
    for n, m in (("PySide6", types.ModuleType("PySide6")), ("PySide6.QtCore", qtcore), ("PySide6.QtGui", qtgui)):
        monkeypatch.setitem(sys.modules, n, m)
    return QAction


class FakeMenu:
    def __init__(self, acts):
        self._acts, self.inserted, self.added = acts, [], []

    def actions(self):
        return list(self._acts)

    def insertAction(self, before, act):
        self.inserted.append((before, act))

    def addAction(self, act):
        self.added.append(act)


class QWin(Win):
    def __init__(self, QAction, with_menu=True):
        super().__init__(None)
        self.added_actions = []
        exp, self.nxt = QAction("Exportar DXF..."), QAction("Exportar PNG...")
        self.menu = FakeMenu([QAction("Novo"), exp, self.nxt])
        fm = QAction("&File")
        fm._menu = self.menu
        self._bar = [fm] if with_menu else []

    def addAction(self, a):
        self.added_actions.append(a)

    def menuBar(self):
        return types.SimpleNamespace(actions=lambda: self._bar)


def test_install_wires_command_shortcut_and_file_menu(monkeypatch, tmp_path):
    QAction = _fake_qt(monkeypatch)
    from ui import qsave as U
    w = QWin(QAction)
    orig = w.commands.start
    U.install(w)
    act = w.added_actions[0]
    assert act.shortcut == "KS:Ctrl+S" and act.context == "APP" and "Ctrl+S" in w._used_shortcuts and len(act.triggered.fns) == 1
    assert w.menu.inserted == [(w.nxt, act)] and not w.menu.added
    w.commands.start("loa")
    assert w.commands.cancelled == []
    p = tmp_path / "q.dxf"
    p.write_text("O")
    w._doc_path = str(p)
    w.commands.start(" qsave ")
    assert w.commands.cancelled == [True] and p.read_text() == "NOVO"
    act.triggered.fns[0]()
    assert w.commands.exported == [str(p), str(p)] and orig is not w.commands.start


def test_install_skips_shortcut_when_already_used_and_survives_missing_menu(monkeypatch):
    QAction = _fake_qt(monkeypatch)
    from ui import qsave as U
    w = QWin(QAction, with_menu=False)
    w._used_shortcuts = {"Ctrl+S"}
    U.install(w)
    assert w.added_actions[0].shortcut is None and any("ja esta em uso" in l for l in w.cli.lines)


def test_install_never_raises_without_qt(monkeypatch, capsys):
    for n in ("PySide6", "PySide6.QtCore", "PySide6.QtGui"):
        monkeypatch.setitem(sys.modules, n, None)
    from ui import qsave as U
    U.install(Win(None))
    assert "QSAVE indisponivel" in capsys.readouterr().out
