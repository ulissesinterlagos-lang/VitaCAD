"""VitaCAD Topo - comandos aditivos sobre CommandManagerEx.

Comando desconhecido -> super().start(), preservando 100% do comportamento anterior.
"""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF, Signal

from core.commands_ext import CommandManagerEx
from model import survey
from model.area_ops import area_gauss, perimeter

TOPO_ALIASES = {
    "TOPO": "TOPO", "TOP": "TOPO",
    "PT": "PT", "PONTO": "PT",
    "IMPORTPTS": "IMPORTPTS", "EXPORTPTS": "EXPORTPTS",
    "POLIG": "POLIG", "POLIGONAL": "POLIG", "IRRAD": "IRRAD",
    "NIVEL": "NIVEL", "NIVELAMENTO": "NIVEL",
    "AA": "AREACALC", "AREA": "AREACALC", "AREACALC": "AREACALC", "PERIM": "PERIM",
    "DIVAREA": "DIVAREA", "DIVISAO": "DIVAREA",
    "MDT": "MDT", "CURVAS": "CURVAS", "PERFIL": "PERFIL",
    "SECAO": "SECAO", "VOLUME": "VOLUME",
    "CURVAH": "CURVAH", "CURVAV": "CURVAV",
    "UTM": "UTM", "GEO": "UTM", "HELMERT": "HELMERT",
    "QUANT": "QUANT", "QUANTITATIVOS": "QUANT",
    "MEMORIAL": "MEMORIAL", "QUADRO": "QUADRO",
    "AZIM": "AZIM", "AZIMUTE": "AZIM", "DIST3D": "DIST3D",
}
PANEL_TAB = {"TOPO": 0, "IMPORTPTS": 0, "EXPORTPTS": 0, "POLIG": 1, "IRRAD": 1,
             "NIVEL": 2, "DIVAREA": 3, "MDT": 4, "CURVAS": 4, "PERFIL": 4,
             "SECAO": 4, "VOLUME": 4, "CURVAH": 5, "CURVAV": 5, "UTM": 6,
             "HELMERT": 6, "QUANT": 7, "MEMORIAL": 8, "QUADRO": 8}
TOPO_PROMPTS = {
    ("PT", 0): "Specify point position:",
    ("PT", 1): "Specify elevation <0>:",
    ("AREACALC", 0): "Select closed polyline or circle:",
    ("PERIM", 0): "Select polyline:",
    ("AZIM", 0): "Specify first point:",
    ("AZIM", 1): "Specify second point:",
    ("DIST3D", 0): "Specify first point:",
    ("DIST3D", 1): "Specify second point:",
}


def _t(p):
    return p.x(), p.y()


class CommandManagerTopo(CommandManagerEx):
    request_topo = Signal(int)
    request_import_points = Signal()
    request_export_points = Signal()

    def __init__(self, state, model, adapter, scene, viewport, cli):
        super().__init__(state, model, adapter, scene, viewport, cli)
        self._tp_name = None
        self._tp_xy = None

    def _tp_prompt(self):
        self.cli.prompt(TOPO_PROMPTS.get((self._cmd, self._step), "Specify point:"))

    def start(self, token):
        name = TOPO_ALIASES.get((token or "").strip().upper())
        if name is None:
            super().start(token)
            return
        if name == "IMPORTPTS":
            self.request_import_points.emit()
            return
        if name == "EXPORTPTS":
            self.request_export_points.emit()
            return
        if name in PANEL_TAB:
            self.request_topo.emit(PANEL_TAB[name])
            self.cli.log("VitaCAD Topo: painel aberto (aba " + str(PANEL_TAB[name] + 1) + ").")
            return
        self.cancel(silent=True)
        self._cmd, self._step, self._pts, self._sel = name, 0, [], set()
        self._tp_name, self._tp_xy = None, None
        self.state.begin_command(name)
        self.cli.log("Command: " + name)
        self._tp_prompt()

    def _finish(self, msg=None):
        self._tp_name, self._tp_xy = None, None
        super()._finish(msg)

    def submit(self, text):
        t = (text or "").strip()
        cmd = self._cmd
        if cmd not in ("PT", "AREACALC", "PERIM", "AZIM", "DIST3D"):
            super().submit(text)
            return
        if not t:
            self._confirm_command()
            return
        if cmd == "PT" and self._step == 1:
            try:
                z = float(t.replace(",", "."))
            except ValueError:
                self.cli.log("Cota invalida.")
                return
            self._create_point(z)
            return
        if cmd in ("AREACALC", "PERIM") and self._step == 0:
            if t.upper() in ("ALL", "TODOS"):
                self._sel = {i for i, e in self.model.entities.items()
                             if e.kind in ("polyline", "circle", "hatch")}
                self.adapter.set_selection(self._sel)
                self.cli.log(str(len(self._sel)) + " found")
            else:
                self.cli.log("Selecione por clique, janela ou ALL.")
            return
        super().submit(t)

    def _create_point(self, z):
        self.push_undo()
        name = self.model.add_survey_point(self.model.next_point_name(),
                                           self._tp_xy[0], self._tp_xy[1], z)
        p = self.model.survey_points[name]
        for i in p.ids:
            self.adapter.add(i)
        self.cli.log("Ponto " + name + "  E=" + f"{p.x:.3f}" + "  N=" + f"{p.y:.3f}"
                     + "  Z=" + f"{p.z:.3f}")
        self._finish()

    def on_point(self, p):
        p = QPointF(p)
        cmd, step = self._cmd, self._step
        tol = 6.0 * self.viewport.units_per_pixel
        if cmd == "PT":
            if step == 0:
                self._tp_xy = _t(p)
                self._step = 1
                self._tp_prompt()
                return
            self._create_point(p.y())
            return
        if cmd in ("AREACALC", "PERIM") and step == 0:
            eid = self.model.pick(_t(p), tol)
            if eid is None:
                self.cli.log("0 found")
                return
            self._sel.symmetric_difference_update({eid})
            self.adapter.set_selection(self._sel)
            self.cli.log(str(len(self._sel)) + " selected")
            return
        if cmd in ("AZIM", "DIST3D"):
            self._pts.append(p)
            if len(self._pts) < 2:
                self._step = 1
                self.state.base_point = p
                self._tp_prompt()
                return
            a, b = _t(self._pts[0]), _t(self._pts[1])
            dh = math.hypot(b[0] - a[0], b[1] - a[1])
            if cmd == "AZIM":
                az = survey.azimute(a, b)
                q, ang = survey.rumo(az)
                self._finish("Azimute = " + survey.dms(az) + "   Rumo = "
                             + survey.dms(ang) + " " + q + "   DH = " + f"{dh:.4f}")
            else:
                za = self._nearest_z(a)
                zb = self._nearest_z(b)
                dz = zb - za
                di = math.hypot(dh, dz)
                vert = math.degrees(math.atan2(dz, dh)) if dh > 1e-9 else 90.0
                self._finish("DH = " + f"{dh:.4f}" + "  dZ = " + f"{dz:.4f}"
                             + "  DI = " + f"{di:.4f}" + "  AV = " + survey.dms(vert))
            return
        super().on_point(p)

    def _nearest_z(self, xy):
        best, bd = 0.0, 1e18
        for pt in self.model.survey_points.values():
            d = math.hypot(pt.x - xy[0], pt.y - xy[1])
            if d < bd:
                best, bd = pt.z, d
        return best if bd < 1e-3 else 0.0

    def _confirm_command(self):
        cmd = self._cmd
        if cmd == "PT":
            if self._step == 1:
                self._create_point(0.0)
            else:
                self._finish()
            return
        if cmd in ("AREACALC", "PERIM") and self._step == 0:
            if not self._sel:
                self.cli.log("Nothing selected.")
                return
            total_a = 0.0
            total_p = 0.0
            n = 0
            for eid in sorted(self._sel):
                e = self.model.entities.get(eid)
                if e is None:
                    continue
                if e.kind == "circle":
                    total_a += math.pi * e.radius * e.radius
                    total_p += 2.0 * math.pi * e.radius
                    n += 1
                elif e.kind in ("polyline", "hatch"):
                    closed = e.closed or e.kind == "hatch"
                    total_p += perimeter(e.points, closed)
                    if closed:
                        total_a += abs(area_gauss(e.points))
                        n += 1
            msg = "Perimetro total = " + f"{total_p:.4f}" + " m"
            if cmd == "AREACALC":
                msg = ("Area total = " + f"{total_a:.4f}" + " m2 ("
                       + f"{total_a / 10000.0:.6f}" + " ha)  |  " + msg
                       + "  |  poligonos fechados: " + str(n))
            self._finish(msg)
            return
        if cmd in ("AZIM", "DIST3D"):
            self._finish()
            return
        super()._confirm_command()

    def on_selection(self, rect, crossing):
        if self._cmd in ("AREACALC", "PERIM") and self._step == 0:
            ids = self.model.select((rect.left(), rect.top(), rect.right(), rect.bottom()), crossing)
            self._sel.update(ids)
            self.adapter.set_selection(self._sel)
            self.cli.log(str(len(ids)) + " found")
            return
        super().on_selection(rect, crossing)
