"""VitaCAD - QSS refinado: interface fluida, limpa e natural."""
from __future__ import annotations

# Importa o QSS aprimorado
from ui.style_enhanced import build_enhanced_qss as _build_enhanced_qss

# Mantém compatibilidade com API existente
TEMPLATE = ""
def build_qss(accent: str = "#00D3E0") -> str:
    from ui.style_enhanced import build_enhanced_qss
    return build_enhanced_qss(accent)


QSS = build_qss()