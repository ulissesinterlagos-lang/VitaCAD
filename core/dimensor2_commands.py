"""VitaCAD FASE 2 DIMENSOR - comandos aditivos."""
from __future__ import annotations

from PySide6.QtCore import QPointF, Signal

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

D2_ALIASES = {
    "DIMENSOR2": "PANEL", "LEGAL2": "PANEL",
    "SHPIN": "SHP", "SHPOUT": "SHP", "SHP": "SHP", "SHAPEFILE": "SHP",
    "RETIFICA": "RETIFICA", "RETIFICACAO": "RETIFICA", "ENCAIXE": "RETIFICA",
    "SIGADV": "SIG", "SIG2": "SIG", "GERENCIAL": "SIG",
    "ONR": "ONR", "RIB": "ONR", "SAEC": "ONR",
    "VISTORIA": "VISTORIA", "STREETVIEW": "VISTORIA",
    "CROQUI2": "CROQUI", "SETA": "CROQUI", "QUADROAREA": "CROQUI",
    "EXPORTIMG": "EXPORT",
}
D2_TAB = {"PANEL": 0, "SHP": 0, "RETIFICA": 1, "SIG": 2, "ONR": 3,
          "VISTORIA": 3, "CROQUI": 4, "EXPORT": 5}


class CommandManagerDim2(_Base):
    request_dim2 = Signal(int)

    def start(self, token):
        name = D2_ALIASES.get((token or "").strip().upper())
        if name is None:
            super().start(token)
            return
        self.request_dim2.emit(D2_TAB.get(name, 0))
        self.cli.log("VitaCAD DIMENSOR2: painel aba " + str(D2_TAB.get(name, 0) + 1))
