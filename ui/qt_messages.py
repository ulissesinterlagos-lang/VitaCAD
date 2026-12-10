"""VitaCAD - filtro de mensagens inofensivas do Qt no terminal.

O Qt/Windows avisa 'Failed to create a precise timer with interval 20 ms, downgrading to a coarse one'
quando o Windows nao concede um timer de alta resolucao a algum timer interno do Qt (animacoes de
estilo etc.). O Qt cai para um timer comum e nada deixa de funcionar. O mesmo vale para o aviso de
geometria minima de janelas ('Unable to set geometry ... Resulting geometry').

Defina VITACAD_QT_VERBOSE=1 para ver todas as mensagens. Instalado por main.py antes do QApplication.
"""
from __future__ import annotations

import os
import sys

SUPPRESS = (
    "Failed to create a precise timer",
    "QWindowsWindow::setGeometry: Unable to set geometry",
    "QFont::setPointSize: Point size <= 0",
)


def should_suppress(msg):
    s = str(msg)
    return any(p in s for p in SUPPRESS)


def install():
    if os.environ.get("VITACAD_QT_VERBOSE"):
        return False
    from PySide6.QtCore import qInstallMessageHandler

    def handler(_mode, _ctx, msg):
        if should_suppress(msg):
            return
        sys.stderr.write(str(msg) + "\n")

    qInstallMessageHandler(handler)
    return True
