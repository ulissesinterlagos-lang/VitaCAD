from __future__ import annotations
import sys
import traceback
from core import qsave_ops as Q

ALIASES = {"QSAVE"}
SHORTCUT = "Ctrl+S"


def _hook():
    try:
        from ui import file_ops
        return file_ops._hook
    except Exception:
        return None


def _err(exc):
    # format_exc pode falhar (ex.: Python 3.15 com modulo bloqueado em sys.modules); nunca propaga.
    try:
        sys.stderr.write(traceback.format_exc())
    except BaseException:
        try:
            sys.stderr.write("QSAVE: %r\n" % (exc,))
        except Exception:
            pass


def _place(win, act):
    win.addAction(act)
    try:
        for a in win.menuBar().actions():
            if a.text().replace("&", "") == "File":
                m = a.menu()
                acts = list(m.actions())
                for i, x in enumerate(acts):
                    if "Exportar DXF" in x.text():
                        if i + 1 < len(acts):
                            m.insertAction(acts[i + 1], act)
                        else:
                            m.addAction(act)
                        return
                m.addAction(act)
                return
    except Exception:
        pass


def install(win):
    try:
        from PySide6.QtCore import Qt
        from PySide6.QtGui import QAction, QKeySequence

        def run():
            return Q.qsave(win, _hook())

        cm = win.commands
        orig = cm.start

        def start(token, _o=orig):
            if (token or "").strip().upper() in ALIASES:
                cm.cancel(silent=True)
                run()
                return
            _o(token)
        cm.start = start
        act = QAction("Salvar (QSAVE)", win)
        act.triggered.connect(lambda _=False: run())
        used = win.__dict__.setdefault("_used_shortcuts", set())
        if SHORTCUT not in used:
            used.add(SHORTCUT)
            act.setShortcut(QKeySequence(SHORTCUT))
            act.setShortcutContext(Qt.ShortcutContext.ApplicationShortcut)
        else:
            win.cli.log("QSAVE: %s ja esta em uso; use o comando QSAVE." % SHORTCUT)
        act.setToolTip("Salvar no arquivo atual (Ctrl+S)")
        _place(win, act)
    except Exception as exc:
        _err(exc)
        print("VitaCAD: QSAVE indisponivel:", exc)
