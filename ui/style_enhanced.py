"""VitaCAD - QSS Enhanced: interface mais fluida, limpa e natural."""
from __future__ import annotations

from PySide6.QtGui import QColor

# Paleta refinada - cores mais naturais e menos saturadas
PALETA_BASE = {
    # Fundos - gradiente sutil de profundidade
    "bg_deepest": "#0A0D11",      # Quase preto - área de desenho
    "bg_deep": "#0E1318",         # Dock widgets, painéis
    "bg_card": "#12181F",         # Cards, containers
    "bg_raised": "#161D26",       # Elementos elevados (hover, focus)
    "bg_input": "#0C1015",        # Inputs, combos
    
    # Bordas e divisores
    "border_subtle": "#1E2730",   # Divisores quase invisíveis
    "border_normal": "#26303D",   # Bordas padrão
    "border_focus": "#00D3E0",    # Foco/accent
    
    # Textos - hierarquia clara
    "text_primary": "#E8EEF4",    # Texto principal
    "text_secondary": "#9AA8B8",  # Labels, descrições
    "text_muted": "#64748B",      # Placeholders, dicas
    "text_accent": "#00D3E0",     # Acentos, links
    "text_accent_lt": "#5AE8F0",  # Accent mais claro
    "text_on_accent": "#05070C",  # Texto sobre accent
    
    # Estados
    "hover_overlay": "rgba(0, 211, 224, 0.08)",
    "pressed_overlay": "rgba(0, 211, 224, 0.15)",
    "selection_bg": "#00D3E0",
    "selection_text": "#05070C",
    
    # Semânticos
    "success": "#3DDC84",
    "warning": "#FFB020",
    "danger": "#FF3B30",
    "info": "#2D7FF9",
}

# Cores BYLAYER/BYBLOCK mantidas
PALETTE_CAD = ["BYLAYER", "BYBLOCK", "#FFFFFF", "#FF3B30", "#FFB020", "#3DDC84",
               "#00D3E0", "#2D7FF9", "#FF4FD8", "#A78BFA", "#7A8290"]

ACCENTS = ["#00D3E0", "#2D7FF9", "#3DDC84", "#FFB020", "#FF4FD8", "#FF3B30", "#A78BFA"]


def build_enhanced_qss(accent: str = "#00D3E0") -> str:
    """Constrói QSS refinado com melhor hierarquia visual."""
    from PySide6.QtGui import QColor
    
    light = QColor(accent).lighter(125).name()
    muted = QColor(accent).darker(150).name()
    
    return f"""
/* ===== RESET & BASE ===== */
* {{
    outline: none;
}}

QWidget {{
    background: {PALETA_BASE["bg_deep"]};
    color: {PALETA_BASE["text_primary"]};
    font-size: 12px;
    font-family: "Segoe UI", "Inter", "Ubuntu", Arial, sans-serif;
    font-weight: 400;
}}

QMainWindow, QDialog {{
    background: {PALETA_BASE["bg_deepest"]};
}}

/* ===== SCROLLBARS - MAIS LIMPAS ===== */
QScrollBar:vertical {{
    background: {PALETA_BASE["bg_input"]};
    width: 10px;
    margin: 0;
    border: none;
}}
QScrollBar::handle:vertical {{
    background: {PALETA_BASE["border_normal"]};
    min-height: 30px;
    border-radius: 5px;
    margin: 2px 2px;
}}
QScrollBar::handle:vertical:hover {{
    background: {accent};
}}
QScrollBar::handle:vertical:pressed {{
    background: {light};
}}
QScrollBar:horizontal {{
    background: {PALETA_BASE["bg_input"]};
    height: 10px;
    margin: 0;
    border: none;
}}
QScrollBar::handle:horizontal {{
    background: {PALETA_BASE["border_normal"]};
    min-width: 30px;
    border-radius: 5px;
    margin: 2px 2px;
}}
QScrollBar::handle:horizontal:hover {{
    background: {accent};
}}
QScrollBar::add-line, QScrollBar::sub-line,
QScrollBar::add-page, QScrollBar::sub-page {{
    background: none; border: none; width: 0; height: 0;
}}

/* ===== MENU BAR ===== */
QMenuBar {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1, 
        stop:0 {PALETA_BASE["bg_deep"]}, stop:1 {PALETA_BASE["bg_deepest"]});
    border-bottom: 1px solid {PALETA_BASE["border_subtle"]};
    padding: 3px 6px;
    spacing: 2px;
}}
QMenuBar::item {{
    padding: 6px 12px;
    background: transparent;
    border-radius: 4px;
    margin: 1px 2px;
}}
QMenuBar::item:selected {{
    background: {accent};
    color: {PALETA_BASE["text_on_accent"]};
}}
QMenu {{
    background: {PALETA_BASE["bg_card"]};
    border: 1px solid {PALETA_BASE["border_normal"]};
    padding: 4px;
    border-radius: 6px;
}}
QMenu::item {{
    padding: 7px 28px 7px 16px;
    border-radius: 4px;
    margin: 1px 4px;
}}
QMenu::item:selected {{
    background: {accent};
    color: {PALETA_BASE["text_on_accent"]};
}}
QMenu::separator {{
    height: 1px;
    background: {PALETA_BASE["border_subtle"]};
    margin: 5px 10px;
}}

/* ===== TOOLBARS ===== */
QToolBar {{
    background: {PALETA_BASE["bg_card"]};
    border: 1px solid {PALETA_BASE["border_subtle"]};
    border-bottom: 1px solid {PALETA_BASE["border_normal"]};
    spacing: 4px;
    padding: 5px 8px;
}}
QToolBar::separator {{
    background: {PALETA_BASE["border_subtle"]};
    width: 1px;
    margin: 4px 8px;
}}

/* ===== TOOL BUTTONS - MAIS TÁTEIS ===== */
QToolButton {{
    background: transparent;
    border: 1px solid transparent;
    border-radius: 6px;
    padding: 6px 8px;
    color: {PALETA_BASE["text_secondary"]};
    margin: 1px;
}}
QToolButton:hover {{
    background: {PALETA_BASE["hover_overlay"]};
    border-color: {PALETA_BASE["border_normal"]};
    color: {PALETA_BASE["text_primary"]};
}}
QToolButton:pressed, QToolButton:checked {{
    background: {accent};
    color: {PALETA_BASE["text_on_accent"]};
    border-color: {light};
}}
QToolButton:disabled {{
    color: {PALETA_BASE["text_muted"]};
}}

/* ===== DOCK WIDGETS ===== */
QDockWidget {{
    color: {PALETA_BASE["text_secondary"]};
    font-weight: 600;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}}
QDockWidget::title {{
    background: {PALETA_BASE["bg_card"]};
    padding: 8px 12px;
    border-bottom: 1px solid {PALETA_BASE["border_subtle"]};
}}
QDockWidget::close-button, QDockWidget::float-button {{
    background: transparent;
    border: none;
    padding: 4px;
    border-radius: 4px;
}}
QDockWidget::close-button:hover, QDockWidget::float-button:hover {{
    background: {PALETA_BASE["hover_overlay"]};
    border-radius: 4px;
}}

/* ===== INPUTS - MAIS LIMPOS ===== */
QTextEdit, QLineEdit, QPlainTextEdit, QSpinBox, QDoubleSpinBox, QComboBox {{
    background: {PALETA_BASE["bg_input"]};
    color: {PALETA_BASE["text_primary"]};
    border: 1px solid {PALETA_BASE["border_normal"]};
    border-radius: 5px;
    padding: 5px 8px;
    selection-background-color: {accent};
    selection-color: {PALETA_BASE["text_on_accent"]};
}}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus,
QTextEdit:focus, QPlainTextEdit:focus {{
    border-color: {accent};
    background: {PALETA_BASE["bg_raised"]};
}}
QComboBox::drop-down {{
    border: none;
    width: 20px;
    subcontrol-origin: padding;
    subcontrol-position: top right;
}}
QComboBox::down-arrow {{
    width: 12px;
    height: 12px;
}}
QComboBox QAbstractItemView {{
    background: {PALETA_BASE["bg_card"]};
    border: 1px solid {PALETA_BASE["border_normal"]};
    border-radius: 4px;
    selection-background-color: {accent};
    selection-color: {PALETA_BASE["text_on_accent"]};
    padding: 2px;
    outline: none;
}}

/* SpinBox buttons */
QSpinBox::up-button, QDoubleSpinBox::up-button,
QSpinBox::down-button, QDoubleSpinBox::down-button {{
    background: {PALETA_BASE["bg_card"]};
    border: none;
    border-left: 1px solid {PALETA_BASE["border_subtle"]};
    width: 16px;
    border-radius: 0 5px 0 0;
}}
QSpinBox::down-button, QDoubleSpinBox::down-button {{
    border-radius: 0 0 5px 0;
    border-left: 1px solid {PALETA_BASE["border_subtle"]};
    border-top: 1px solid {PALETA_BASE["border_subtle"]};
}}
QSpinBox::up-button:hover, QDoubleSpinBox::up-button:hover,
QSpinBox::down-button:hover, QDoubleSpinBox::down-button:hover {{
    background: {accent};
    color: {PALETA_BASE["text_on_accent"]};
}}

/* ===== BUTTONS - HIERARQUIA CLARA ===== */
QPushButton {{
    background: {PALETA_BASE["bg_raised"]};
    border: 1px solid {PALETA_BASE["border_normal"]};
    border-radius: 6px;
    padding: 7px 14px;
    color: {PALETA_BASE["text_primary"]};
    font-weight: 500;
}}
QPushButton:hover {{
    background: {PALETA_BASE["hover_overlay"]};
    border-color: {accent};
}}
QPushButton:pressed {{
    background: {accent};
    color: {PALETA_BASE["text_on_accent"]};
}}
QPushButton:disabled {{
    background: {PALETA_BASE["bg_input"]};
    border-color: {PALETA_BASE["border_subtle"]};
    color: {PALETA_BASE["text_muted"]};
}}

/* Botão primário */
QPushButton#accent {{
    background: {accent};
    color: {PALETA_BASE["text_on_accent"]};
    border: none;
    font-weight: 600;
}}
QPushButton#accent:hover {{
    background: {light};
}}
QPushButton#accent:pressed {{
    background: {muted};
}}

/* Botão perigo */
QPushButton#danger {{
    background: {PALETA_BASE["bg_input"]};
    border: 1px solid {PALETA_BASE["danger"]};
    color: {PALETA_BASE["warning"]};
}}
QPushButton#danger:hover {{
    background: {PALETA_BASE["danger"]};
    color: white;
    border-color: {PALETA_BASE["danger"]};
}}

/* Botão toggle */
QPushButton#toggle {{
    background: {PALETA_BASE["bg_input"]};
    border: 1px solid {PALETA_BASE["border_subtle"]};
    padding: 4px 10px;
    font-size: 10.5px;
    color: {PALETA_BASE["text_muted"]};
    font-weight: 600;
    letter-spacing: 0.3px;
}}
QPushButton#toggle:checked {{
    background: {accent};
    color: {PALETA_BASE["text_on_accent"]};
    border-color: {light};
}}
QPushButton#toggle:hover:!checked {{
    border-color: {PALETA_BASE["border_normal"]};
    color: {PALETA_BASE["text_secondary"]};
}}

/* ===== CHECKBOX/RADIO ===== */
QCheckBox, QRadioButton {{
    spacing: 8px;
    color: {PALETA_BASE["text_secondary"]};
}}
QCheckBox::indicator, QRadioButton::indicator {{
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 1px solid {PALETA_BASE["border_normal"]};
    background: {PALETA_BASE["bg_input"]};
}}
QCheckBox::indicator:hover, QRadioButton::indicator:hover {{
    border-color: {accent};
}}
QCheckBox::indicator:checked {{
    background: {accent};
    border-color: {light};
}}
QRadioButton::indicator {{
    border-radius: 8px;
}}
QRadioButton::indicator:checked {{
    background: {PALETA_BASE["bg_input"]};
    border: 3px solid {accent};
}}

/* ===== SLIDERS ===== */
QSlider::groove:horizontal {{
    height: 4px;
    background: {PALETA_BASE["border_subtle"]};
    border-radius: 2px;
}}
QSlider::sub-page:horizontal {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 {accent}, stop:1 {light});
    border-radius: 2px;
}}
QSlider::handle:horizontal {{
    width: 16px;
    height: 16px;
    margin: -6px 0;
    border-radius: 8px;
    background: {PALETA_BASE["text_primary"]};
    border: 2px solid {accent};
}}
QSlider::handle:horizontal:hover {{
    background: {light};
    border-color: {light};
}}

/* ===== TABLES / LISTS / TREES ===== */
QTableWidget, QListWidget, QTreeWidget, QTableView, QListView, QTreeView {{
    background: {PALETA_BASE["bg_input"]};
    border: 1px solid {PALETA_BASE["border_subtle"]};
    gridline-color: {PALETA_BASE["border_subtle"]};
    alternate-background-color: {PALETA_BASE["bg_card"]};
    outline: none;
    border-radius: 5px;
}}
QTableWidget::item, QListWidget::item, QTreeWidget::item {{
    padding: 5px 8px;
    border: none;
}}
QTableWidget::item:selected, QListWidget::item:selected, QTreeWidget::item:selected {{
    background: {accent};
    color: {PALETA_BASE["text_on_accent"]};
}}
QTableWidget::item:hover:!selected, QListWidget::item:hover:!selected,
QTreeWidget::item:hover:!selected {{
    background: {PALETA_BASE["hover_overlay"]};
}}
QHeaderView::section {{
    background: {PALETA_BASE["bg_card"]};
    color: {PALETA_BASE["text_muted"]};
    padding: 6px 8px;
    border: none;
    border-right: 1px solid {PALETA_BASE["border_subtle"]};
    border-bottom: 1px solid {PALETA_BASE["border_subtle"]};
    font-weight: 600;
    font-size: 10.5px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}}
QTableCornerButton::section {{
    background: {PALETA_BASE["bg_card"]};
    border: none;
}}

/* ===== TABS ===== */
QTabWidget::pane {{
    border: 1px solid {PALETA_BASE["border_normal"]};
    background: {PALETA_BASE["bg_input"]};
    border-radius: 0 0 5px 5px;
    top: -1px;
}}
QTabBar::tab {{
    background: {PALETA_BASE["bg_card"]};
    color: {PALETA_BASE["text_muted"]};
    padding: 8px 16px;
    border: 1px solid {PALETA_BASE["border_subtle"]};
    border-bottom: none;
    border-top-left-radius: 5px;
    border-top-right-radius: 5px;
    margin-right: 2px;
    font-weight: 500;
    min-width: 80px;
}}
QTabBar::tab:selected {{
    background: {PALETA_BASE["bg_input"]};
    color: {accent};
    border-bottom: 2px solid {accent};
}}
QTabBar::tab:hover:!selected {{
    color: {PALETA_BASE["text_secondary"]};
    background: {PALETA_BASE["bg_raised"]};
}}

/* ===== STATUSBAR ===== */
QStatusBar {{
    background: {PALETA_BASE["bg_card"]};
    border-top: 1px solid {PALETA_BASE["border_subtle"]};
    color: {PALETA_BASE["text_secondary"]};
    font-size: 11px;
}}
QStatusBar QLabel {{
    background: transparent;
    padding: 0 8px;
}}
QStatusBar::item {{
    border: none;
}}

/* ===== TOOLTIPS ===== */
QToolTip {{
    background: {PALETA_BASE["bg_deepest"]};
    color: {PALETA_BASE["text_primary"]};
    border: 1px solid {accent};
    border-radius: 5px;
    padding: 6px 10px;
    font-size: 11px;
}}

/* ===== LABELS ESPECIAIS ===== */
QLabel#h1 {{
    color: {accent};
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1px;
}}
QLabel#muted {{
    color: {PALETA_BASE["text_muted"]};
    font-size: 10.5px;
}}
QLabel#value {{
    color: {PALETA_BASE["text_primary"]};
    font-family: "JetBrains Mono", "Consolas", monospace;
    font-size: 11.5px;
}}
QLabel#subtitle {{
    color: {PALETA_BASE["text_secondary"]};
    font-size: 10px;
    font-weight: 400;
}}

/* ===== FRAMES / CARDS ===== */
QFrame#card {{
    background: {PALETA_BASE["bg_card"]};
    border: 1px solid {PALETA_BASE["border_subtle"]};
    border-radius: 6px;
}}
QFrame#card:hover {{
    border-color: {PALETA_BASE["border_normal"]};
}}

/* ===== SEPARATORS ===== */
QFrame[frameShape="4"] {{ /* HLine */ }}
QFrame[frameShape="5"] {{ /* VLine */ }}
    background: {PALETA_BASE["border_subtle"]};
    border: none;
    max-height: 1px;
    max-width: 1px;
}}

/* ===== SPLITTER ===== */
QSplitter::handle {{
    background: {PALETA_BASE["border_subtle"]};
}}
QSplitter::handle:hover {{
    background: {accent};
}}
QSplitter::handle:horizontal {{
    width: 4px;
}}
QSplitter::handle:vertical {{
    height: 4px;
}}

/* ===== PROGRESS BAR ===== */
QProgressBar {{
    background: {PALETA_BASE["bg_input"]};
    border: 1px solid {PALETA_BASE["border_subtle"]};
    border-radius: 4px;
    text-align: center;
    color: {PALETA_BASE["text_primary"]};
    font-size: 10px;
}}
QProgressBar::chunk {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 {accent}, stop:1 {light});
    border-radius: 3px;
}}

/* ===== GROUP BOX ===== */
QGroupBox {{
    background: transparent;
    border: 1px solid {PALETA_BASE["border_subtle"]};
    border-radius: 6px;
    margin-top: 12px;
    padding-top: 8px;
    font-weight: 600;
    color: {PALETA_BASE["text_secondary"]};
    font-size: 10.5px;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 8px;
    left: 10px;
    background: {PALETA_BASE["bg_deep"]};
}}

/* ===== FOCUS GLOBAL ===== */
*:focus {{
    outline: none;
}}

/* ===== ANIMAÇÕES SUTIS (via QPropertyAnimation nas transições de estado) ===== */
/* As transições de hover/pressed/checked são suaves via QSS nativo */
"""

def build_qss(accent: str = "#00D3E0") -> str:
    """Compatibilidade com API existente."""
    return build_enhanced_qss(accent)
