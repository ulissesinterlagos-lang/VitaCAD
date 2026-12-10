# -*- coding: utf-8 -*-
"""Diagnostico: mostra DE ONDE vem o aviso 'QFont::setPointSize: Point size <= 0 (-1)'.

No terminal (cmd):   set VITACAD_QT_VERBOSE=1
                     python diag_qtfont.py
Abra e use o VitaCAD normalmente; cada vez que o aviso aparecer, a pilha do Python e impressa logo abaixo.
Copie as ultimas linhas "File ..." e me envie. (Nao altera nada no projeto.)
"""
import os
import runpy
import sys
import traceback

os.environ.setdefault("VITACAD_QT_VERBOSE", "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PySide6.QtCore import qInstallMessageHandler  # noqa: E402


def handler(mode, ctx, msg):
    print("[Qt]", msg, flush=True)
    if "setPointSize" in msg or "Point size" in msg:
        print("---- pilha Python (mais recente por ultimo) ----", flush=True)
        traceback.print_stack(limit=14)
        print("------------------------------------------------", flush=True)


qInstallMessageHandler(handler)
sys.argv = ["main.py"]
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "main.py"), run_name="__main__")
