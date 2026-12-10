"""Perfis de exibicao: logica pura."""
import pytest

from core import display_ops as D

# Template QSS aprimorado para testes de escala
# (copiado de ui/style_enhanced.py build_enhanced_qss)
TEMPLATE = """
/* ===== RESET & BASE ===== */
* {
    outline: none;
}

QWidget {
    background: #0E1318;
    color: #E8EEF4;
    font-size: 12px;
    font-family: "Segoe UI", "Inter", "Ubuntu", Arial, sans-serif;
    font-weight: 400;
}

QMainWindow, QDialog {
    background: #0A0D11;
}

/* ===== SCROLLBARS - MAIS LIMPAS ===== */
QScrollBar:vertical {
    background: #0C1015;
    width: 11px;
    margin: 0;
    border: none;
}
QScrollBar::handle:vertical {
    background: #26303D;
    min-height: 30px;
    border-radius: 5px;
    margin: 2px 2px;
}
QScrollBar::handle:vertical:hover {
    background: #00D3E0;
}
QScrollBar::handle:vertical:pressed {
    background: #5AE8F0;
}
QScrollBar:horizontal {
    background: #0C1015;
    height: 11px;
    margin: 0;
    border: none;
}
QScrollBar::handle:horizontal {
    background: #26303D;
    min-width: 30px;
    border-radius: 5px;
    margin: 2px 2px;
}
QScrollBar::handle:horizontal:hover {
    background: #00D3E0;
}

/* ===== MENU BAR ===== */
QMenuBar {
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #0E1318, stop:1 #0A0D11);
    border-bottom: 1px solid #1E2730;
    padding: 3px 6px;
    spacing: 2px;
}
QMenuBar::item {
    padding: 6px 12px;
    background: transparent;
    border-radius: 4px;
    margin: 1px 2px;
}
QMenuBar::item:selected {
    background: #00D3E0;
    color: #05070C;
}
QMenu {
    background: #12181F;
    border: 1px solid #26303D;
    padding: 4px;
    border-radius: 6px;
}
QMenu::item {
    padding: 7px 28px 7px 16px;
    border-radius: 4px;
    margin: 1px 4px;
}
QMenu::item:selected {
    background: #00D3E0;
    color: #05070C;
}
QMenu::separator {
    height: 1px;
    background: #1E2730;
    margin: 5px 10px;
}

/* ===== TOOLBARS ===== */
QToolBar {
    background: #12181F;
    border: 1px solid #1E2730;
    border-bottom: 1px solid #26303D;
    spacing: 4px;
    padding: 5px 8px;
}
QToolBar::separator {
    background: #1E2730;
    width: 1px;
    margin: 4px 8px;
}

/* ===== TOOL BUTTONS - MAIS TÁTEIS ===== */
QToolButton {
    background: transparent;
    border: 1px solid transparent;
    border-radius: 6px;
    padding: 6px 8px;
    color: #9AA8B8;
    margin: 1px;
}
QToolButton:hover {
    background: rgba(0, 211, 224, 0.08);
    border-color: #26303D;
    color: #E8EEF4;
}
QToolButton:pressed, QToolButton:checked {
    background: #00D3E0;
    color: #05070C;
}
QToolButton:disabled {
    color: #64748B;
}

/* ===== DOCK WIDGETS ===== */
QDockWidget {
    color: #9AA8B8;
    font-weight: 600;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}
QDockWidget::title {
    background: #12181F;
    padding: 8px 12px;
    border-bottom: 1px solid #1E2730;
}
QDockWidget::close-button, QDockWidget::float-button {
    background: transparent;
    border: none;
    padding: 4px;
    border-radius: 4px;
}
QDockWidget::close-button:hover, QDockWidget::float-button:hover {
    background: rgba(0, 211, 224, 0.08);
    border-radius: 4px;
}

/* ===== INPUTS - MAIS LIMPOS ===== */
QTextEdit, QLineEdit, QPlainTextEdit, QSpinBox, QDoubleSpinBox, QComboBox {
    background: #0C1015;
    color: #E8EEF4;
    border: 1px solid #26303D;
    border-radius: 5px;
    padding: 5px 8px;
    selection-background-color: #00D3E0;
    selection-color: #05070C;
}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus,
QTextEdit:focus, QPlainTextEdit:focus {
    border-color: #00D3E0;
    background: #161D26;
}
QComboBox::drop-down {
    border: none;
    width: 20px;
    subcontrol-origin: padding;
    subcontrol-position: top right;
}
QComboBox::down-arrow {
    width: 12px;
    height: 12px;
}
QComboBox QAbstractItemView {
    background: #12181F;
    border: 1px solid #26303D;
    border-radius: 4px;
    selection-background-color: #00D3E0;
    selection-color: #05070C;
    padding: 2px;
    outline: none;
}

/* SpinBox buttons */
QSpinBox::up-button, QDoubleSpinBox::up-button,
QSpinBox::down-button, QDoubleSpinBox::down-button {
    background: #12181F;
    border: none;
    border-left: 1px solid #1E2730;
    width: 16px;
    border-radius: 0 5px 0 0;
}
QSpinBox::down-button, QDoubleSpinBox::down-button {
    border-radius: 0 0 5px 0;
    border-left: 1px solid #1E2730;
    border-top: 1px solid #1E2730;
}
QSpinBox::up-button:hover, QDoubleSpinBox::up-button:hover,
QSpinBox::down-button:hover, QDoubleSpinBox::down-button:hover {
    background: #00D3E0;
    color: #05070C;
}

/* ===== BUTTONS - HIERARQUIA CLARA ===== */
QPushButton {
    background: #161D26;
    border: 1px solid #26303D;
    border-radius: 6px;
    padding: 7px 14px;
    color: #E8EEF4;
    font-weight: 500;
}
QPushButton:hover {
    background: rgba(0, 211, 224, 0.08);
    border-color: #00D3E0;
}
QPushButton:pressed {
    background: #00D3E0;
    color: #05070C;
}
QPushButton:disabled {
    background: #0C1015;
    border-color: #1E2730;
    color: #64748B;
}

/* Botão primário */
QPushButton#accent {
    background: #00D3E0;
    color: #05070C;
    border: none;
    font-weight: 600;
}
QPushButton#accent:hover {
    background: #5AE8F0;
}
QPushButton#accent:pressed {
    background: #2D7FF9;
}

/* Botão perigo */
QPushButton#danger {
    background: #0C1015;
    border: 1px solid #FF3B30;
    color: #FFB020;
}
QPushButton#danger:hover {
    background: #FF3B30;
    color: white;
    border-color: #FF3B30;
}

/* Botão toggle */
QPushButton#toggle {
    background: #0C1015;
    border: 1px solid #1E2730;
    padding: 4px 10px;
    font-size: 10.5px;
    color: #64748B;
    font-weight: 600;
    letter-spacing: 0.3px;
}
QPushButton#toggle:checked {
    background: #00D3E0;
    color: #05070C;
    border-color: #5AE8F0;
}
QPushButton#toggle:hover:!checked {
    border-color: #26303D;
    color: #9AA8B8;
}

/* ===== CHECKBOX/RADIO ===== */
QCheckBox, QRadioButton {
    spacing: 8px;
    color: #9AA8B8;
}
QCheckBox::indicator, QRadioButton::indicator {
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 1px solid #26303D;
    background: #0C1015;
}
QCheckBox::indicator:hover, QRadioButton::indicator:hover {
    border-color: #00D3E0;
}
QCheckBox::indicator:checked {
    background: #00D3E0;
    border-color: #5AE8F0;
    image: url(:/icons/check.svg);
}
QRadioButton::indicator {
    border-radius: 8px;
}
QRadioButton::indicator:checked {
    background: #0C1015;
    border: 3px solid #00D3E0;
}

/* ===== SLIDERS ===== */
QSlider::groove:horizontal {
    height: 4px;
    background: #1E2730;
    border-radius: 2px;
}
QSlider::sub-page:horizontal {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #00D3E0, stop:1 #5AE8F0);
    border-radius: 2px;
}
QSlider::handle:horizontal {
    width: 16px;
    height: 16px;
    margin: -6px 0;
    border-radius: 8px;
    background: #E8EEF4;
    border: 2px solid #00D3E0;
}
QSlider::handle:horizontal:hover {
    background: #5AE8F0;
    border-color: #5AE8F0;
}

/* ===== TABLES / LISTS / TREES ===== */
QTableWidget, QListWidget, QTreeWidget, QTableView, QListView, QTreeView {
    background: #0C1015;
    border: 1px solid #1E2730;
    gridline-color: #1E2730;
    alternate-background-color: #12181F;
    outline: none;
    border-radius: 5px;
}
QTableWidget::item, QListWidget::item, QTreeWidget::item {
    padding: 5px 8px;
    border: none;
}
QTableWidget::item:selected, QListWidget::item:selected, QTreeWidget::item:selected {
    background: #00D3E0;
    color: #05070C;
}
QTableWidget::item:hover:!selected, QListWidget::item:hover:!selected,
QTreeWidget::item:hover:!selected {
    background: rgba(0, 211, 224, 0.08);
}
QHeaderView::section {
    background: #12181F;
    color: #64748B;
    padding: 6px 8px;
    border: none;
    border-right: 1px solid #1E2730;
    border-bottom: 1px solid #1E2730;
    font-weight: 600;
    font-size: 10.5px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}
QTableCornerButton::section {
    background: #12181F;
    border: none;
}

/* ===== TABS ===== */
QTabWidget::pane {
    border: 1px solid #26303D;
    background: #0C1015;
    border-radius: 0 0 5px 5px;
    top: -1px;
}
QTabBar::tab {
    background: #12181F;
    color: #64748B;
    padding: 8px 16px;
    border: 1px solid #1E2730;
    border-bottom: none;
    border-top-left-radius: 5px;
    border-top-right-radius: 5px;
    margin-right: 2px;
    font-weight: 500;
    min-width: 80px;
}
QTabBar::tab:selected {
    background: #0C1015;
    color: #00D3E0;
    border-bottom: 2px solid #00D3E0;
}
QTabBar::tab:hover:!selected {
    color: #D6DCE6;
    background: #161D26;
}

/* ===== STATUSBAR ===== */
QStatusBar {
    background: #12181F;
    border-top: 1px solid #1E2730;
    color: #9AA8B8;
    font-size: 11px;
}
QStatusBar QLabel {
    background: transparent;
    padding: 0 8px;
}
QStatusBar::item {
    border: none;
}

/* ===== TOOLTIPS ===== */
QToolTip {
    background: #0A0D11;
    color: #E8EEF4;
    border: 1px solid #00D3E0;
    border-radius: 5px;
    padding: 6px 10px;
    font-size: 11px;
}

/* ===== LABELS ESPECIAIS ===== */
QLabel#h1 {
    color: #00D3E0;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1px;
}
QLabel#muted {
    color: #64748B;
    font-size: 10.5px;
}
QLabel#value {
    color: #E8EEF4;
    font-family: "JetBrains Mono", "Consolas", monospace;
    font-size: 11.5px;
}
QLabel#subtitle {
    color: #9AA8B8;
    font-size: 10px;
    font-weight: 400;
}

/* ===== FRAMES / CARDS ===== */
QFrame#card {
    background: #12181F;
    border: 1px solid #1E2730;
    border-radius: 6px;
}
QFrame#card:hover {
    border-color: #26303D;
}

/* ===== SEPARATORS ===== */
QFrame[frameShape="4"] { /* HLine */ }
QFrame[frameShape="5"] { /* VLine */ }
QFrame[frameShape="4"], QFrame[frameShape="5"] {
    background: #1E2730;
    border: none;
    max-height: 1px;
    max-width: 1px;
}

/* ===== SPLITTER ===== */
QSplitter::handle {
    background: #1E2730;
}
QSplitter::handle:hover {
    background: #00D3E0;
}
QSplitter::handle:horizontal {
    width: 4px;
}
QSplitter::handle:vertical {
    height: 4px;
}

/* ===== PROGRESS BAR ===== */
QProgressBar {
    background: #0C1015;
    border: 1px solid #1E2730;
    border-radius: 4px;
    text-align: center;
    color: #E8EEF4;
    font-size: 10px;
}
QProgressBar::chunk {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #00D3E0, stop:1 #5AE8F0);
    border-radius: 3px;
}

/* ===== GROUP BOX ===== */
QGroupBox {
    background: transparent;
    border: 1px solid #1E2730;
    border-radius: 6px;
    margin-top: 12px;
    padding-top: 8px;
    font-weight: 600;
    color: #9AA8B8;
    font-size: 10.5px;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 8px;
    left: 10px;
    background: #0E1318;
}

/* ===== FOCUS GLOBAL ===== */
*:focus {
    outline: none;
}

/* ===== ANIMAÇÕES SUTIS (via QPropertyAnimation nas transições de estado) ===== */
/* As transições de hover/pressed/checked são suaves via QSS nativo */
"""


def test_auto_profile_by_resolution():
    big = D.auto_profile(1920, 1040)
    assert big.ui_scale == 1.0 and big.font_px == 12 and not big.icons_only and big.show_right
    mid = D.auto_profile(1600, 860)                     # 20" 1600x900 menos a barra de tarefas
    assert 0.8 <= mid.ui_scale < 0.9 and mid.font_px == 11 and mid.icons_only and mid.maximize
    small = D.auto_profile(1366, 728)
    assert small.ui_scale == 0.7 and small.left_w < big.left_w and small.cli_h < big.cli_h
    assert not small.show_right and small.icons_only
    huge = D.auto_profile(2560, 1400)
    assert huge.ui_scale > 1.2 and huge.font_px > 12 and huge.icon_px >= 20


def test_font_does_not_shrink_like_layout():
    p = D.auto_profile(1600, 860)
    assert p.font_px == 11 and p.ui_scale < 0.9           # fonte quase intacta, layout reduzido


def test_json_roundtrip_and_bad_input():
    p = D.auto_profile(1600, 860)
    p.left_w, p.mode = 300, "custom"
    q = D.from_json(D.to_json(p))
    assert q == p
    assert D.from_json("lixo").ui_scale == 1.0
    d = D.from_json('{"ui_scale": 9, "font_px": 1, "icon_px": "x"}')
    assert d.ui_scale == 1.6 and d.font_px == 8 and d.icon_px == 16


def test_screen_key():
    assert D.screen_key(1600, 900, 1.25) == "1600x900@1.25"


def test_scale_qss_keeps_font_and_thin_borders():
    q = "QWidget { font-size: 12px; padding: 6px 12px; border: 1px solid #fff; margin: -6px 0; letter-spacing: .5px; }"
    out = D.scale_qss(q, 0.5, 11)
    assert "font-size: 11px" in out and "padding: 3px 6px" in out
    assert "1px solid" in out and "margin: -3px 0" in out and ".5px" in out
    big = D.scale_qss(q, 1.5, 16)
    assert "font-size: 16px" in big and "padding: 9px 18px" in big


def test_real_template_scales_and_stays_valid():
    out = D.scale_qss(TEMPLATE, 0.8, 11)
    assert out.count("{") == out.count("}") == TEMPLATE.count("{")
    assert "\x00" not in out and "font-size: 11px" in out
    assert "width: 11px" in out or "width: 9px" in out     # barras de rolagem escalam
    assert D.scale_qss(TEMPLATE, 1.0, 12) == TEMPLATE