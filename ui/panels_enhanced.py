"""VitaCAD - Painéis aprimorados: visual hierarchy, menos poluição, mais fluidez."""
from __future__ import annotations

from PySide6.QtCore import QSignalBlocker, Qt, Signal
from PySide6.QtGui import QColor, QFont, QIcon, QPixmap
from PySide6.QtWidgets import (QCheckBox, QColorDialog, QComboBox, QDoubleSpinBox, QFormLayout,
                               QFrame, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QListWidget,
                               QListWidgetItem, QPushButton, QScrollArea, QSlider, QTableWidget,
                               QTableWidgetItem, QVBoxLayout, QWidget, QSizePolicy, QSpacerItem)

from model import linetypes
from ui.icons import block_preview

ACCENTS = ["#00D3E0", "#2D7FF9", "#3DDC84", "#FFB020", "#FF4FD8", "#FF3B30", "#A78BFA"]
PALETTE = ["BYLAYER", "BYBLOCK", "#FFFFFF", "#FF3B30", "#FFB020", "#3DDC84",
           "#00D3E0", "#2D7FF9", "#FF4FD8", "#A78BFA", "#7A8290"]


# ===== UTILITÁRIOS VISUAIS =====

def section_title(text: str, icon: str = "") -> QLabel:
    lb = QLabel(f"{icon}  {text}" if icon else text)
    lb.setObjectName("h1")
    lb.setContentsMargins(0, 4, 0, 2)
    return lb


def h_line() -> QFrame:
    line = QFrame()
    line.setFrameShape(QFrame.Shape.HLine)
    line.setFrameShadow(QFrame.Shadow.Plain)
    line.setStyleSheet("background: #1E2730; border: none; max-height: 1px;")
    line.setFixedHeight(1)
    return line


class SectionCard(QFrame):
    """Card de seção com título opcional e conteúdo."""
    
    def __init__(self, title: str = "", icon: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setFrameShape(QFrame.Shape.NoFrame)
        
        self._lay = QVBoxLayout(self)
        self._lay.setContentsMargins(12, 10, 12, 10)
        self._lay.setSpacing(8)
        
        if title:
            header = QHBoxLayout()
            header.setSpacing(8)
            if icon:
                icon_lb = QLabel(icon)
                icon_lb.setStyleSheet("color: #00D3E0; font-size: 13px;")
                header.addWidget(icon_lb)
            t = QLabel(title)
            t.setObjectName("h1")
            header.addWidget(t)
            header.addStretch(1)
            self._lay.addLayout(header)
            self._lay.addWidget(h_line())
        
        self._content_lay = QVBoxLayout()
        self._content_lay.setSpacing(6)
        self._lay.addLayout(self._content_lay)
    
    def add_widget(self, w: QWidget, stretch: int = 0):
        self._content_lay.addWidget(w, stretch)
    
    def add_layout(self, lay):
        self._content_lay.addLayout(lay)


class ToolbarRow(QWidget):
    """Linha de botões de ferramenta com espaçamento consistente."""
    
    def __init__(self, buttons: list, parent=None):
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        for btn in buttons:
            lay.addWidget(btn)
        lay.addStretch(1)


class InfoBar(QLabel):
    """Barra de info na base do painel."""
    
    def __init__(self, text: str = ""):
        super().__init__(text)
        self.setObjectName("muted")
        self.setWordWrap(True)
        self.setStyleSheet("padding: 4px 0; border-top: 1px solid #1E2730;")


# ===== PAINEL DE CAMADAS APRIMORADO =====

class LayerPanelEnhanced(QWidget):
    layers_changed = Signal()
    current_changed = Signal(str)

    def __init__(self, model, adapter, commands, parent=None):
        super().__init__(parent)
        self.model, self.adapter, self.commands = model, adapter, commands
        
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(10)
        
        root.addWidget(self._section_title("GERENCIADOR DE CAMADAS", "📋"))
        
        # Busca e filtros
        search_card = self._make_card("Busca e Filtros", "🔍")
        bar = QHBoxLayout()
        bar.setSpacing(8)
        
        self.search = QLineEdit()
        self.search.setPlaceholderText("Buscar camada...")
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self.refresh)
        bar.addWidget(self.search, 1)
        
        self.filter = QComboBox()
        self.filter.addItems(["Todas", "Visíveis", "Bloqueadas", "Em uso"])
        self.filter.setMinimumWidth(110)
        self.filter.currentIndexChanged.connect(self.refresh)
        bar.addWidget(self.filter)
        
        self.sort = QComboBox()
        self.sort.addItems(["Ordem", "Nome", "Objetos"])
        self.sort.setMinimumWidth(100)
        self.sort.currentIndexChanged.connect(self.refresh)
        bar.addWidget(self.sort)
        
        self._add_layout_to_card(search_card, bar)
        self._root_add(search_card)
        
        # Tabela
        table_card = self._make_card("Lista de Camadas", "📊")
        self.table = QTableWidget(0, 8)
        self.table.setHorizontalHeaderLabels(["", "CAMADA", "ON", "FRZ", "LCK", "COR", "TIPO", "#"])
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        for c, w in ((0, 28), (2, 36), (3, 36), (4, 36), (5, 58), (6, 100), (7, 42)):
            self.table.setColumnWidth(c, w)
        self.table.itemDoubleClicked.connect(self._set_current_from_item)
        self.table.setStyleSheet("""
            QTableWidget { border: 1px solid #1E2730; border-radius: 4px; }
            QTableWidget::item { padding: 5px 6px; }
        """)
        self._add_widget_to_card(table_card, self.table, 1)
        self._root_add(table_card)
        
        # Ações principais
        actions_card = self._make_card("Ações", "⚡")
        row = self._toolbar_row([
            self._make_btn("+ Nova", "accent", self._new),
            self._make_btn("Corrente", "", self._set_current),
            self._make_btn("Renomear", "", self._rename),
            self._make_btn("Excluir", "danger", self._delete),
        ])
        self._add_widget_to_card(actions_card, row)
        
        row2 = self._toolbar_row([
            self._make_btn("⬆ Frente", "", lambda: self._reorder(1)),
            self._make_btn("⬇ Fundo", "", lambda: self._reorder(-1)),
        ])
        self.rename_edit = QLineEdit()
        self.rename_edit.setPlaceholderText("novo nome...")
        self.rename_edit.returnPressed.connect(self._rename)
        row2.addWidget(self.rename_edit, 1)
        self._add_widget_to_card(actions_card, row2)
        self._root_add(actions_card)
        
        # Info
        self.info = self._make_info_bar()
        self._root_add(self.info)
        
        # Root layout real
        self._build_root()
        
        self.refresh()

    def _build_root(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(10)
        
        root.addWidget(self._section_title("GERENCIADOR DE CAMADAS", "📋"))
        root.addWidget(self._make_search_card())
        root.addWidget(self._make_table_card(), 1)
        root.addWidget(self._make_actions_card())
        root.addWidget(self._make_info_bar())

    def _section_title(self, text: str, icon: str = "") -> QLabel:
        lb = QLabel(f"{icon}  {text}" if icon else text)
        lb.setObjectName("h1")
        lb.setContentsMargins(0, 4, 0, 2)
        return lb

    def _make_card(self, title: str, icon: str = "") -> QFrame:
        from PySide6.QtWidgets import QFrame
        f = QFrame()
        f.setObjectName("card")
        f.setFrameShape(QFrame.Shape.NoFrame)
        lay = QVBoxLayout(f)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(8)
        if title:
            header = QHBoxLayout()
            header.setSpacing(8)
            if title:
                if "🔍" in title or "📊" in title or "⚡" in title:
                    icon_char = title[0]
                    text = title[2:]
                else:
                    icon_char = ""
                    text = title
                if icon_char:
                    icon_lb = QLabel(icon_char)
                    icon_lb.setStyleSheet("color: #00D3E0; font-size: 13px;")
                    header.addWidget(icon_lb)
                t = QLabel(text)
                t.setObjectName("h1")
                header.addWidget(t)
                header.addStretch(1)
                lay.addLayout(header)
                lay.addWidget(self._h_line())
        return f

    def _h_line(self):
        from PySide6.QtWidgets import QFrame
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Plain)
        line.setStyleSheet("background: #1E2730; border: none; max-height: 1px;")
        line.setFixedHeight(1)
        return line

    def _add_layout_to_card(self, card, lay):
        card.layout().addLayout(lay)

    def _add_widget_to_card(self, card, w, stretch=0):
        card.layout().addWidget(w, stretch)

    def _root_add(self, w):
        # Será adicionado no _build_root
        pass

    def _make_search_card(self):
        from PySide6.QtWidgets import QHBoxLayout, QLineEdit, QComboBox, QFrame
        card = QFrame()
        card.setObjectName("card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(8)
        
        header = QHBoxLayout()
        header.addWidget(QLabel("🔍"))
        t = QLabel("Busca e Filtros")
        t.setObjectName("h1")
        header.addWidget(t)
        header.addStretch(1)
        card.layout().addLayout(header)
        card.layout().addWidget(self._h_line())
        
        bar = QHBoxLayout()
        bar.setSpacing(8)
        
        self.search = QLineEdit()
        self.search.setPlaceholderText("Buscar camada...")
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self.refresh)
        card.layout().addWidget(self.search, 1)
        
        self.filter = QComboBox()
        self.filter.addItems(["Todas", "Visíveis", "Bloqueadas", "Em uso"])
        self.filter.setMinimumWidth(110)
        self.filter.currentIndexChanged.connect(self.refresh)
        card.layout().addWidget(self.filter)
        
        self.sort = QComboBox()
        self.sort.addItems(["Ordem", "Nome", "Objetos"])
        self.sort.setMinimumWidth(100)
        self.sort.currentIndexChanged.connect(self.refresh)
        card.layout().addWidget(self.sort)
        
        return card

    def _make_table_card(self):
        from PySide6.QtWidgets import QTableWidget, QHeaderView
        card = QFrame()
        card.setObjectName("card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(8)
        
        header = QHBoxLayout()
        header.addWidget(QLabel("📊"))
        t = QLabel("Lista de Camadas")
        t.setObjectName("h1")
        header.addWidget(t)
        header.addStretch(1)
        card.layout().addLayout(header)
        card.layout().addWidget(self._h_line())
        
        self.table = QTableWidget(0, 8)
        self.table.setHorizontalHeaderLabels(["", "CAMADA", "ON", "FRZ", "LCK", "COR", "TIPO", "#"])
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        for c, w in ((0, 28), (2, 36), (3, 36), (4, 36), (5, 58), (6, 100), (7, 42)):
            self.table.setColumnWidth(c, w)
        self.table.itemDoubleClicked.connect(self._set_current_from_item)
        self.table.setStyleSheet("""
            QTableWidget { border: 1px solid #1E2730; border-radius: 4px; }
            QTableWidget::item { padding: 5px 6px; }
        """)
        card.layout().addWidget(self.table, 1)
        return card

    def _make_actions_card(self):
        from PySide6.QtWidgets import QHBoxLayout, QLineEdit, QFrame
        card = QFrame()
        card.setObjectName("card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(8)
        
        header = QHBoxLayout()
        header.addWidget(QLabel("⚡"))
        t = QLabel("Ações")
        t.setObjectName("h1")
        header.addWidget(t)
        header.addStretch(1)
        card.layout().addLayout(header)
        card.layout().addWidget(self._h_line())
        
        row = self._toolbar_row([
            self._make_btn("+ Nova", "accent", self._new),
            self._make_btn("Corrente", "", self._set_current),
            self._make_btn("Renomear", "", self._rename),
            self._make_btn("Excluir", "danger", self._delete),
        ])
        card.layout().addWidget(row)
        
        row2 = self._toolbar_row([
            self._make_btn("⬆ Frente", "", lambda: self._reorder(1)),
            self._make_btn("⬇ Fundo", "", lambda: self._reorder(-1)),
        ])
        self.rename_edit = QLineEdit()
        self.rename_edit.setPlaceholderText("novo nome...")
        self.rename_edit.returnPressed.connect(self._rename)
        row2.addWidget(self.rename_edit, 1)
        card.layout().addWidget(row2)
        return card

    def _toolbar_row(self, buttons: list):
        from PySide6.QtWidgets import QHBoxLayout, QWidget
        row = QWidget()
        lay = QHBoxLayout(row)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        for btn in buttons:
            lay.addWidget(btn)
        lay.addStretch(1)
        return row

    def _make_info_bar(self):
        lb = QLabel("")
        lb.setObjectName("muted")
        lb.setWordWrap(True)
        lb.setStyleSheet("padding: 4px 0; border-top: 1px solid #1E2730;")
        return lb

    def _make_btn(self, text, obj_name, slot):
        b = QPushButton(text)
        if obj_name:
            b.setObjectName(obj_name)
        b.clicked.connect(slot)
        return b

    def _toolbar_row(self, buttons: list):
        from PySide6.QtWidgets import QHBoxLayout, QWidget
        row = QWidget()
        lay = QHBoxLayout(row)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        for btn in buttons:
            lay.addWidget(btn)
        lay.addStretch(1)
        return row

    def _make_btn(self, text, obj_name, slot):
        b = QPushButton(text)
        if obj_name:
            b.setObjectName(obj_name)
        b.clicked.connect(slot)
        return b

    # ... métodos originais adaptados
    def _names(self):
        names = list(self.model.layer_order)
        q = self.search.text().strip().upper()
        if q:
            names = [n for n in names if q in n]
        f = self.filter.currentText()
        if f == "Visíveis":
            names = [n for n in names if self.model.layers[n].visible and not self.model.layers[n].frozen]
        elif f == "Bloqueadas":
            names = [n for n in names if self.model.layers[n].locked]
        elif f == "Em uso":
            names = [n for n in names if self.model.layer_count(n) > 0]
        s = self.sort.currentText()
        if s == "Nome":
            names.sort()
        elif s == "Objetos":
            names.sort(key=lambda n: -self.model.layer_count(n))
        return names

    def _selected_name(self):
        r = self.table.currentRow()
        if r < 0:
            return None
        it = self.table.item(r, 1)
        return it.text() if it else None

    def _apply(self):
        self.adapter.rebuild()
        self.layers_changed.emit()

    def refresh(self):
        names = self._names()
        with QSignalBlocker(self.table):
            self.table.setRowCount(len(names))
            for r, n in enumerate(names):
                lay = self.model.layers[n]
                mark = QTableWidgetItem("●" if n == self.model.current_layer else "")
                mark.setForeground(QColor("#00D3E0"))
                mark.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                mark.setFont(QFont("Segoe UI", 10))
                self.table.setItem(r, 0, mark)
                self.table.setItem(r, 1, QTableWidgetItem(n))
                
                for col, attr in ((2, "visible"), (3, "frozen"), (4, "locked")):
                    cb = QCheckBox()
                    cb.setChecked(bool(getattr(lay, attr)))
                    cb.stateChanged.connect(lambda _s, nm=n, a=attr, w=cb: self._toggle(nm, a, w.isChecked()))
                    host = QWidget()
                    hl = QHBoxLayout(host)
                    hl.setContentsMargins(0, 0, 0, 0)
                    hl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    hl.addWidget(cb)
                    self.table.setCellWidget(r, col, host)
                
                bt = QPushButton("")
                bt.setStyleSheet(f"background:{lay.color}; border:1px solid #38434F; border-radius:4px;")
                bt.setFixedSize(40, 20)
                bt.clicked.connect(lambda _=False, nm=n: self._pick_color(nm))
                self.table.setCellWidget(r, 5, bt)
                
                combo = QComboBox()
                combo.addItems(list(linetypes.LINETYPES))
                combo.setCurrentText(lay.linetype)
                combo.currentTextChanged.connect(lambda v, nm=n: self._set_lt(nm, v))
                self.table.setCellWidget(r, 6, combo)
                
                cnt = QTableWidgetItem(str(self.model.layer_count(n)))
                cnt.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                cnt.setForeground(QColor("#6E7C90"))
                self.table.setItem(r, 7, cnt)
        
        self.info.setText(f"{len(self.model.layers)} camadas · {len(self.model.entities)} objetos · corrente: {self.model.current_layer}")

    def _toggle(self, name, attr, value):
        setattr(self.model.layers[name], attr, bool(value))
        self._apply()

    def _set_lt(self, name, value):
        self.model.layers[name].linetype = value
        self._apply()

    def _pick_color(self, name):
        c = QColorDialog.getColor(QColor(self.model.layers[name].color), self, f"Cor - {name}")
        if c.isValid():
            self.model.layers[name].color = c.name()
            self._apply()
            self.refresh()

    def _new(self):
        name, i = "NOVA_CAMADA", 1
        while name in self.model.layers:
            i += 1
            name = f"NOVA_CAMADA_{i}"
        self.commands.push_undo()
        self.model.add_layer(name, ACCENTS[i % len(ACCENTS)])
        self.refresh()
        self.layers_changed.emit()

    def _set_current_from_item(self, item):
        it = self.table.item(item.row(), 1)
        if it:
            self.model.current_layer = it.text()
            self.current_changed.emit(it.text())
            self.refresh()

    def _set_current(self):
        n = self._selected_name()
        if n:
            self.model.current_layer = n
            self.current_changed.emit(n)
            self.refresh()

    def _rename(self):
        n, new = self._selected_name(), self.rename_edit.text().strip()
        if n and new and self.model.rename_layer(n, new):
            self.rename_edit.clear()
            self.refresh()
            self._apply()

    def _delete(self):
        n = self._selected_name()
        if not n:
            return
        self.commands.push_undo()
        moved = self.model.remove_layer(n)
        if moved < 0:
            self.commands.pop_undo()
            self.info.setText("Não é possível excluir a camada 0 ou a corrente.")
            return
        self.adapter.sync()
        self.refresh()
        self.layers_changed.emit()

    def _reorder(self, delta):
        n = self._selected_name()
        if n and self.model.move_layer(n, delta):
            self.refresh()
            self._apply()

    # Atributos que precisam ser definidos no __init__
    search = None
    filter = None
    sort = None
    table = None
    rename_edit = None
    info = None
    model = None
    adapter = None
    commands = None