"""VitaCAD FASE 3 - comandos aditivos; desconhecido -> super().start()."""
from __future__ import annotations

from PySide6.QtCore import Signal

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

F3_ALIASES = {
    "FASE3": "PANEL", "ESPIRAL": "ESPIRAL", "CLOTHOID": "ESPIRAL",
    "SUPERELEV": "SUPERELEV", "SUPERLARGURA": "SUPERELEV",
    "INTERSEC": "INTERSEC", "GIRO": "INTERSEC",
    "CADERNETA": "CADERNETA", "SDR": "CADERNETA", "GTS": "CADERNETA",
    "LANDXML": "CADERNETA", "JOBXML": "CADERNETA",
    "DESCARREGAR": "SERIAL", "SERIAL": "SERIAL",
    "SUAVIZAR": "SUAVIZAR", "ROTULARCURVAS": "SUAVIZAR",
    "DIMSTYLE": "DIMSTYLE", "ESTILOCOTA": "DIMSTYLE",
    "MOSAICO": "MOSAICO", "TILES": "MOSAICO",
    "SIGEF": "SIGEF", "ONRJOB": "SIGEF", "FILA": "SIGEF",
    "DXF2000": "DXF2000", "DXFR2000": "DXF2000",
}
F3_TAB = {"PANEL": 0, "ESPIRAL": 0, "SUPERELEV": 1, "INTERSEC": 2,
          "CADERNETA": 3, "SERIAL": 4, "SUAVIZAR": 5, "DIMSTYLE": 5,
          "MOSAICO": 6, "SIGEF": 7, "DXF2000": 8}


class CommandManagerFase3(_Base):
    request_fase3 = Signal(int)

    def start(self, token):
        name = F3_ALIASES.get((token or "").strip().upper())
        if name is None:
            super().start(token)
            return
        self.request_fase3.emit(F3_TAB.get(name, 0))
        self.cli.log("VitaCAD FASE 3: painel aba " + str(F3_TAB.get(name, 0) + 1))
