"""VitaCAD LEGAL - comandos aditivos. Desconhecido -> super().start()."""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF, Signal

try:
    from core.survey_commands import CommandManagerTopo as _Base
    HAS_TOPO = True
except Exception:
    from core.commands_ext import CommandManagerEx as _Base
    HAS_TOPO = False

from model.legal import area_gauss, azimuth, az_to_rumo, dms, perimeter_of

LEGAL_ALIASES = {
    "LEGAL": "LEGAL", "DIMENSOR": "LEGAL",
    "LERMEMO": "LERMEMO", "MEMORIALIN": "LERMEMO", "RESTITUI": "LERMEMO",
    "FECHA": "FECHAMENTO", "FECHAMENTO": "FECHAMENTO",
    "SOBREPOE": "SOBREPOE", "SOBREPOSICAO": "SOBREPOE", "GAPS": "SOBREPOE",
    "DESMEM": "DESMEM", "DESMEMBRAMENTO": "DESMEM", "REMEMB": "DESMEM",
    "LAUDO": "LAUDO", "COMPARA": "LAUDO",
    "SIG": "SIG", "MOSAICO": "SIG", "CARTORIO": "SIG",
    "MEMORIALOUT": "MEMORIALOUT", "ROTEIRO": "ROTEIRO",
    "ODSOUT": "ODSOUT", "ODSIN": "ODSIN", "KMLOUT": "KMLOUT", "KMLIN": "KMLIN",
    "LOCACAO": "LOCACAO", "STAKEOUT": "LOCACAO",
    "FUSO": "FUSO", "SGL": "SGL", "NIVELTRIG": "NIVELTRIG",
    "POLIGENQ": "POLIGENQ", "VERTVP": "VERTVP",
    "PERIMAZ": "PERIMAZ",
}
LEGAL_TAB = {"LEGAL": 0, "LERMEMO": 0, "FECHAMENTO": 1, "SOBREPOE": 2,
             "DESMEM": 3, "LAUDO": 3, "SIG": 4, "ODSOUT": 4, "ODSIN": 4,
             "KMLOUT": 4, "KMLIN": 4, "LOCACAO": 5, "FUSO": 5, "SGL": 5,
             "NIVELTRIG": 5, "POLIGENQ": 5, "MEMORIALOUT": 6, "ROTEIRO": 6,
             "VERTVP": 6}


def _t(p):
    return p.x(), p.y()


class CommandManagerLegal(_Base):
    request_legal = Signal(int)

    def __init__(self, state, model, adapter, scene, viewport, cli):
        super().__init__(state, model, adapter, scene, viewport, cli)
        self._per_pts = []

    def start(self, token):
        name = LEGAL_ALIASES.get((token or "").strip().upper())
        if name is None:
            super().start(token)
            return
        if name == "PERIMAZ":
            self.cancel(silent=True)
            self._cmd, self._step, self._per_pts = "PERIMAZ", 0, []
            self.state.begin_command("PERIMAZ")
            self.cli.log("Command: PERIMAZ")
            self.cli.prompt("Selecione a polilinha do perimetro (clique) e Enter:")
            return
        self.request_legal.emit(LEGAL_TAB.get(name, 0))
        self.cli.log("VitaCAD LEGAL: painel aberto (aba "
                     + str(LEGAL_TAB.get(name, 0) + 1) + ") - " + name)

    def _finish(self, msg=None):
        self._per_pts = []
        super()._finish(msg)

    def on_point(self, p):
        if self._cmd == "PERIMAZ":
            eid = self.model.pick(_t(p), 6.0 * self.viewport.units_per_pixel)
            e = self.model.entities.get(eid) if eid is not None else None
            if e is None or e.kind not in ("polyline", "hatch") or len(e.points) < 3:
                self.cli.log("Selecione uma polilinha fechada com 3+ vertices.")
                return
            pts = [(q[0], q[1]) for q in e.points]
            n = len(pts)
            self.cli.log("ROTEIRO: " + str(n) + " vertices | area "
                         + format(abs(area_gauss(pts)), ".3f") + " m2 | perim "
                         + format(perimeter_of(pts, True), ".3f") + " m")
            for i in range(n):
                j = (i + 1) % n
                az = azimuth(pts[i], pts[j])
                q, ang = az_to_rumo(az)
                d = math.hypot(pts[j][0] - pts[i][0], pts[j][1] - pts[i][1])
                self.cli.log("V" + str(i + 1) + "->V" + str(j + 1) + "  AZ " + dms(az)
                             + "  RUMO " + q + " " + dms(ang) + "  D " + format(d, ".3f"))
            self._finish()
            return
        super().on_point(p)
