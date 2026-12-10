"""VitaCAD FASE 2 TOPO - comandos aditivos (desconhecido -> super().start())."""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF, Signal

try:
    from core.legal_commands import CommandManagerLegal as _Base
except Exception:
    try:
        from core.survey_commands import CommandManagerTopo as _Base
    except Exception:
        from core.commands_ext import CommandManagerEx as _Base

from model.cad_tools import fillet

T2_ALIASES = {
    "TOPO2": "PANEL", "MLINE": "MLINE", "ML": "MLINE", "MULTILINE": "MLINE", "MULTILINHA": "MLINE",
    "TALUDE": "TALUDE", "TALUDES": "TALUDE",
    "FILLET": "FILLET", "F": "FILLET", "CONCORD": "FILLET",
    "ALIGN": "ALIGN", "AL": "ALIGN", "ALINHAR": "ALIGN",
    "STRETCH": "STRETCH", "S": "STRETCH", "ESTICAR": "STRETCH",
    "SC": "SCALE", "SCALE": "SCALE", "ESCALAR": "SCALE",
    "MA": "MATCHPROP", "MATCHPROP": "MATCHPROP", "IGUALAR": "MATCHPROP",
    "DECLIV": "DECLIV", "DECLIVIDADE": "DECLIV",
    "HIPSO": "HIPSO", "HIPSOMETRICO": "HIPSO",
    "INUNDA": "INUNDA", "INUNDACAO": "INUNDA",
    "VOL2MDT": "VOL2MDT", "VOLUME2": "VOL2MDT",
    "PLATO": "PLATO", "PLATAFORMA": "PLATO",
    "ARRU": "ARRU", "ARRUAMENTO": "ARRU", "VIAS": "ARRU",
    "LOTE": "LOTE", "LOTEAMENTO": "LOTE",
    "FOLHA": "FOLHA", "PRANCHA": "FOLHA", "INCRA": "FOLHA",
    "SITUACAO": "SITUACAO", "CROQUI": "SITUACAO",
    "RASTER": "RASTER", "IMAGEM": "RASTER", "GEORREF": "RASTER",
    "BREAKLINE": "BREAKLINE",
}
T2_TAB = {"PANEL": 0, "FILLET": 0, "ALIGN": 0, "STRETCH": 0, "SCALE": 0,
          "MATCHPROP": 0, "MLINE": 1, "TALUDE": 1, "BREAKLINE": 2, "DECLIV": 2,
          "HIPSO": 2, "INUNDA": 2, "VOL2MDT": 3, "PLATO": 3, "ARRU": 4,
          "LOTE": 5, "FOLHA": 6, "SITUACAO": 6, "RASTER": 7}


def _t(p):
    return p.x(), p.y()


class CommandManagerTopo2(_Base):
    request_topo2 = Signal(int)

    def __init__(self, state, model, adapter, scene, viewport, cli):
        super().__init__(state, model, adapter, scene, viewport, cli)
        self._f_lines = []
        self._mp_src = None

    def start(self, token):
        name = T2_ALIASES.get((token or "").strip().upper())
        if name is None:
            super().start(token)
            return
        if name in ("SCALE", "MATCHPROP", "FILLET"):
            self.cancel(silent=True)
            self._cmd, self._step, self._pts, self._sel = name, 0, [], set()
            self._f_lines, self._mp_src = [], None
            self.state.begin_command(name)
            self.cli.log("Command: " + name)
            self._t2_prompt()
            return
        self.request_topo2.emit(T2_TAB.get(name, 0))
        self.cli.log("VitaCAD TOPO2: painel aba " + str(T2_TAB.get(name, 0) + 1) + " - " + name)

    def _t2_prompt(self):
        c, s = self._cmd, self._step
        if c == "SCALE":
            self.cli.prompt(["Select objects:", "Specify base point:",
                             "Specify scale factor:"][min(s, 2)])
        elif c == "MATCHPROP":
            self.cli.prompt("Select source object:" if s == 0 else "Select destination objects:")
        elif c == "FILLET":
            self.cli.prompt(["Select first line:", "Select second line:",
                             "Specify fillet radius:"][min(s, 2)])

    def _finish(self, msg=None):
        self._f_lines, self._mp_src = [], None
        super()._finish(msg)

    def submit(self, text):
        t = (text or "").strip()
        c = self._cmd
        if c not in ("SCALE", "MATCHPROP", "FILLET"):
            super().submit(text)
            return
        if not t:
            self._confirm_command()
            return
        if c == "SCALE" and self._step == 2:
            try:
                f = float(t.replace(",", "."))
            except ValueError:
                self.cli.log("Fator invalido.")
                return
            self._do_scale(f)
            return
        if c == "FILLET" and self._step == 2:
            try:
                r = float(t.replace(",", "."))
            except ValueError:
                self.cli.log("Raio invalido.")
                return
            self._do_fillet(r)
            return
        if t.upper() in ("ALL", "TODOS") and self._step == 0:
            self._sel = {i for i, e in self.model.entities.items() if self.model.is_editable(e)}
            self.adapter.set_selection(self._sel)
            self.cli.log(str(len(self._sel)) + " found")
            return
        super().submit(t)

    def on_point(self, p):
        p = QPointF(p)
        c, s = self._cmd, self._step
        tol = 6.0 * self.viewport.units_per_pixel
        if c == "SCALE":
            if s == 0:
                self._pick_toggle(p, tol)
                return
            if s == 1:
                self._base = _t(p)
                self._step = 2
                self._t2_prompt()
                return
            d = math.hypot(p.x() - self._base[0], p.y() - self._base[1])
            self._do_scale(max(0.001, d / 50.0))
            return
        if c == "MATCHPROP":
            eid = self.model.pick(_t(p), tol)
            if eid is None:
                self.cli.log("0 found")
                return
            if s == 0:
                self._mp_src = eid
                self._step = 1
                self._sel = set()
                self._t2_prompt()
                return
            self._sel.symmetric_difference_update({eid})
            self.adapter.set_selection(self._sel)
            self.cli.log(str(len(self._sel)) + " selected")
            return
        if c == "FILLET":
            eid = self.model.pick(_t(p), tol)
            e = self.model.entities.get(eid) if eid is not None else None
            if e is None or e.kind != "line":
                self.cli.log("Selecione uma LINE.")
                return
            self._f_lines.append(eid)
            if len(self._f_lines) < 2:
                self._step = 1
                self._t2_prompt()
                return
            self._step = 2
            self._t2_prompt()
            return
        super().on_point(p)

    def _pick_toggle(self, p, tol):
        eid = self.model.pick(_t(p), tol)
        if eid is None:
            self.cli.log("0 found")
            return
        self._sel.symmetric_difference_update({eid})
        self.adapter.set_selection(self._sel)
        self.cli.log(str(len(self._sel)) + " selected")

    def _do_scale(self, factor):
        from model.cad_tools import scale_points
        base = getattr(self, "_base", (0.0, 0.0))
        self.push_undo()
        n = 0
        for eid in sorted(self._sel):
            e = self.model.entities.get(eid)
            if e is None or not self.model.is_editable(e):
                continue
            e.points = scale_points(e.points, base, factor)
            if e.kind == "circle":
                e.radius *= factor
            if e.kind == "insert":
                e.scale *= factor
            self.adapter.add(eid)
            n += 1
        self._finish("SCALE fator " + f"{factor:.4f}" + " em " + str(n) + " objeto(s)")

    def _do_fillet(self, radius):
        if len(self._f_lines) < 2:
            self._finish()
            return
        e1 = self.model.entities.get(self._f_lines[0])
        e2 = self.model.entities.get(self._f_lines[1])
        if e1 is None or e2 is None:
            self._finish()
            return
        a, b = e1.points[0], e1.points[1]
        c, d = e2.points[0], e2.points[1]
        best = None
        for pa in (a, b):
            for pb in (c, d):
                dd = math.hypot(pa[0] - pb[0], pa[1] - pb[1])
                if best is None or dd < best[0]:
                    other1 = b if pa == a else a
                    other2 = d if pb == c else c
                    best = (dd, pa, other1, other2)
        corner = ((best[1][0] + best[1][0]) / 2.0, best[1][1])
        res = fillet(best[2], best[1], best[3], radius)
        if res is None:
            self.cli.log("Fillet impossivel (segmentos paralelos ou raio invalido).")
            self._finish()
            return
        self.push_undo()
        ids = [self.model.draw_poly_on("TOPO_MLINE", res["samples"], False)]
        for i in ids:
            self.adapter.add(i)
        self._finish("FILLET R=" + f"{radius:.3f}" + "  tangente=" + f"{res['tangent']:.3f}"
                     + "  delta=" + f"{res['delta_deg']:.2f}" + " graus")

    def _confirm_command(self):
        c = self._cmd
        if c == "MATCHPROP" and self._step == 1:
            src = self.model.entities.get(self._mp_src)
            if src is None or not self._sel:
                self.cli.log("Nada selecionado.")
                return
            self.push_undo()
            n = 0
            for eid in sorted(self._sel):
                e = self.model.entities.get(eid)
                if e is None or eid == self._mp_src or not self.model.is_editable(e):
                    continue
                e.layer = src.layer
                for attr in ("color", "linetype", "lineweight"):
                    if hasattr(src, attr) and hasattr(e, attr):
                        setattr(e, attr, getattr(src, attr))
                self.adapter.add(eid)
                n += 1
            self._finish("MATCHPROP aplicado a " + str(n) + " objeto(s)")
            return
        if c in ("SCALE", "FILLET") and self._step == 0:
            if not self._sel and c == "SCALE":
                self.cli.log("Nothing selected.")
                return
            self._step = 1
            self._t2_prompt()
            return
        if c in ("SCALE", "MATCHPROP", "FILLET"):
            self._finish()
            return
        super()._confirm_command()
