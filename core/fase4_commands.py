"""VitaCAD FASE 4 - comandos aditivos + undo nomeado com macro."""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF, Signal

try:
    from core.fase3_commands import CommandManagerFase3 as _Base
except Exception:
    try:
        from core.dimensor2_commands import CommandManagerDim2 as _Base
    except Exception:
        try:
            from core.topo2_commands import CommandManagerTopo2 as _Base
        except Exception:
            try:
                from core.legal_commands import CommandManagerLegal as _Base
            except Exception:
                try:
                    from core.survey_commands import CommandManagerTopo as _Base
                except Exception:
                    from core.commands_ext import CommandManagerEx as _Base

from core.undo_named import NamedHistory

F4_ALIASES = {
    "FASE4": "PANEL", "LAYOUT": "LAYOUT", "LO": "LAYOUT", "PLOT": "LAYOUT", "VPORT": "LAYOUT",
    "PAPER": "LAYOUT", "PSPACE": "LAYOUT",
    "DAN": "DIMANG", "DIMANG": "DIMANG", "DIMANGULAR": "DIMANG",
    "DCO": "DIMCONT", "DIMCONT": "DIMCONT", "DIMCONTINUE": "DIMCONT",
    "DBA": "DIMBASE", "DIMBASE": "DIMBASE", "DIMBASELINE": "DIMBASE",
    "DOR": "DIMORD", "DIMORD": "DIMORD", "DIMORDINATE": "DIMORD",
    "HATCHISL": "HATCH", "HPATTERN": "HATCH", "HATCHASSOC": "HATCH",
    "MTEXT": "TEXT", "MT": "TEXT", "DT": "TEXT", "T": "TEXT", "TABLE": "TEXT", "TB": "TEXT",
    "CLOUD": "CLOUD", "POINTCLOUD": "CLOUD", "PC": "CLOUD", "LAS": "CLOUD",
    "UNDOHIST": "UNDO", "HISTORY": "UNDO", "MACRO": "UNDO",
    "DXFNATIVE": "DXF", "DXFDIM": "DXF",
}
F4_TAB = {"PANEL": 0, "LAYOUT": 0, "DIMANG": 1, "DIMCONT": 1, "DIMBASE": 1,
          "DIMORD": 1, "HATCH": 2, "TEXT": 3, "CLOUD": 4, "UNDO": 5, "DXF": 6}
F4_PROMPTS = {
    ("DIMANG", 0): "Specify vertex:",
    ("DIMANG", 1): "Specify first extension line point:",
    ("DIMANG", 2): "Specify second extension line point:",
    ("DIMANG", 3): "Specify dimension arc radius:",
    ("DIMORD", 0): "Specify datum base point:",
    ("DIMORD", 1): "Specify feature point:",
}


def _t(p):
    return p.x(), p.y()


class CommandManagerFase4(_Base):
    request_fase4 = Signal(int)

    def __init__(self, state, model, adapter, scene, viewport, cli):
        super().__init__(state, model, adapter, scene, viewport, cli)
        self.history = NamedHistory()
        self._dan_pts = []
        self._dan_radius = 20.0
        self._ord_base = None
        self._ord_axis = "X"

    # ---------------------------------------------- undo nomeado / macro
    def _push_undo(self):
        label = self._cmd or (self.state.last_command or "editar")
        added = self.history.push(label)
        if added:
            super()._push_undo()

    def pop_undo(self):
        self.history.pop()
        super().pop_undo()

    def begin_macro(self, label):
        self.history.begin_macro(label)

    def end_macro(self):
        self.history.end_macro()

    def undo(self):
        e = self.history.take_undo()
        if e is None:
            self.cli.log("Nothing to undo.")
            return
        self._redo.append(self.model.snapshot())
        self.model.restore(self._undo.pop())
        self.adapter.sync()
        self.cli.log("Undo: " + e.label)

    def redo(self):
        e = self.history.take_redo()
        if e is None:
            self.cli.log("Nothing to redo.")
            return
        self._undo.append(self.model.snapshot())
        self.model.restore(self._redo.pop())
        self.adapter.sync()
        self.cli.log("Redo: " + e.label)

    # ------------------------------------------------------------- comandos
    def start(self, token):
        name = F4_ALIASES.get((token or "").strip().upper())
        if name is None:
            super().start(token)
            return
        if name in ("DIMANG", "DIMORD"):
            self.cancel(silent=True)
            self._cmd, self._step, self._pts, self._sel = name, 0, [], set()
            self._dan_pts, self._ord_base = [], None
            self.state.begin_command(name)
            self.cli.log("Command: " + name)
            self._f4_prompt()
            return
        self.request_fase4.emit(F4_TAB.get(name, 0))
        self.cli.log("VitaCAD FASE 4: painel aba " + str(F4_TAB.get(name, 0) + 1))

    def _f4_prompt(self):
        self.cli.prompt(F4_PROMPTS.get((self._cmd, self._step), "Specify point:"))

    def _finish(self, msg=None):
        self._dan_pts, self._ord_base = [], None
        super()._finish(msg)

    def submit(self, text):
        t = (text or "").strip()
        if self._cmd == "DIMANG" and self._step == 3:
            try:
                self._dan_radius = float(t.replace(",", "."))
            except ValueError:
                self.cli.log("Raio invalido.")
                return
            self._do_dan()
            return
        if self._cmd == "DIMORD" and t.upper() in ("X", "Y"):
            self._ord_axis = t.upper()
            self.cli.log("Eixo ordenada = " + self._ord_axis)
            return
        super().submit(t)

    def on_point(self, p):
        p = QPointF(p)
        if self._cmd == "DIMANG":
            self._dan_pts.append(_t(p))
            if len(self._dan_pts) < 3:
                self._step = len(self._dan_pts)
                self.state.base_point = p
                self._f4_prompt()
                return
            self._step = 3
            self._f4_prompt()
            return
        if self._cmd == "DIMORD":
            if self._step == 0:
                self._ord_base = _t(p)
                self._step = 1
                self.cli.log("Datum definido. Digite X ou Y para o eixo; Enter encerra.")
                self._f4_prompt()
                return
            self.push_undo()
            r = self.model.add_ordinate_dim(self._ord_base, _t(p), self._ord_axis,
                                            max(5.0, self.model.text_height))
            for i in r["ids"]:
                self.adapter.add(i)
            self.cli.log("Ordenada " + r["kind"] + " = " + f"{r['valor']:.3f}")
            return
        super().on_point(p)

    def _do_dan(self):
        if len(self._dan_pts) < 3:
            self._finish()
            return
        self.push_undo()
        r = self.model.add_angular_dim(self._dan_pts[0], self._dan_pts[1],
                                       self._dan_pts[2], self._dan_radius)
        for i in r["ids"]:
            self.adapter.add(i)
        self._finish("Cota angular = " + f"{r['valor']:.4f}" + " graus")

    def _confirm_command(self):
        if self._cmd == "DIMANG":
            if len(self._dan_pts) >= 3:
                self._do_dan()
            else:
                self._finish()
            return
        if self._cmd == "DIMORD":
            self._finish()
            return
        super()._confirm_command()
