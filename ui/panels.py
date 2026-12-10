"""VitaCAD - paineis vivos: Camadas, Propriedades, Blocos, Controles."""
from __future__ import annotations

from PySide6.QtCore import QSignalBlocker, Qt, Signal
from PySide6.QtGui import QColor, QIcon, QPixmap
from PySide6.QtWidgets import (QCheckBox, QColorDialog, QComboBox, QDoubleSpinBox, QFormLayout,
                               QFrame, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QListWidget,
                               QListWidgetItem, QPushButton, QScrollArea, QSlider, QTableWidget,
                               QTableWidgetItem, QVBoxLayout, QWidget)

from model import linetypes
from ui.icons import block_preview

ACCENTS = ["#00D3E0", "#2D7FF9", "#3DDC84", "#FFB020", "#FF4FD8", "#FF3B30", "#A78BFA"]
PALETTE = ["BYLAYER", "BYBLOCK", "#FFFFFF", "#FF3B30", "#FFB020", "#3DDC84",
           "#00D3E0", "#2D7FF9", "#FF4FD8", "#A78BFA", "#7A8290"]


def _label(text, obj="h1"):
    lb = QLabel(text)
    lb.setObjectName(obj)
    return lb


def _spin(value, lo=-1e9, hi=1e9, step=1.0, dec=3):
    sb = QDoubleSpinBox()
    sb.setRange(lo, hi)
    sb.setDecimals(dec)
    sb.setSingleStep(step)
    sb.setValue(float(value))
    sb.setKeyboardTracking(False)
    return sb


class SliderRow(QWidget):
    changed = Signal(float)

    def __init__(self, title, value, lo, hi, step=1.0, suffix="", parent=None):
        super().__init__(parent)
        self.step = step
        self.suffix = suffix
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(2)
        top = QHBoxLayout()
        top.addWidget(_label(title.upper(), "muted"))
        self.val = QLabel(f"{value:g}{suffix}")
        self.val.setObjectName("value")
        top.addStretch(1)
        top.addWidget(self.val)
        lay.addLayout(top)
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setRange(int(lo / step), int(hi / step))
        self.slider.setValue(int(float(value) / step))
        lay.addWidget(self.slider)
        self.slider.valueChanged.connect(self._on)

    def _on(self, v):
        f = v * self.step
        self.val.setText(f"{f:g}{self.suffix}")
        self.changed.emit(f)

    def set_value(self, v):
        with QSignalBlocker(self.slider):
            self.slider.setValue(int(float(v) / self.step))
        self.val.setText(f"{float(v):g}{self.suffix}")


class SpinRow(QWidget):
    changed = Signal(float)

    def __init__(self, title, value, lo, hi, step=1.0, dec=2, parent=None):
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lb = _label(title, "muted")
        lb.setMinimumWidth(96)
        lay.addWidget(lb)
        self.spin = _spin(value, lo, hi, step, dec)
        lay.addWidget(self.spin, 1)
        self.spin.valueChanged.connect(self.changed.emit)

    def set_value(self, v):
        with QSignalBlocker(self.spin):
            self.spin.setValue(float(v))


class ComboRow(QWidget):
    changed = Signal(str)

    def __init__(self, title, items, current, parent=None):
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lb = _label(title, "muted")
        lb.setMinimumWidth(96)
        lay.addWidget(lb)
        self.combo = QComboBox()
        self.combo.addItems(list(items))
        if current in items:
            self.combo.setCurrentText(current)
        lay.addWidget(self.combo, 1)
        self.combo.currentTextChanged.connect(self.changed.emit)

    def set_value(self, v):
        with QSignalBlocker(self.combo):
            if self.combo.findText(v) < 0:
                self.combo.addItem(v)
            self.combo.setCurrentText(v)


class LayerPanel(QWidget):
    layers_changed = Signal()
    current_changed = Signal(str)

    def __init__(self, model, adapter, commands, parent=None):
        super().__init__(parent)
        self.model, self.adapter, self.commands = model, adapter, commands
        lay = QVBoxLayout(self)
        lay.setContentsMargins(8, 8, 8, 8)
        lay.setSpacing(6)
        lay.addWidget(_label("GERENCIADOR DE CAMADAS"))
        bar = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Buscar camada...")
        self.search.textChanged.connect(self.refresh)
        bar.addWidget(self.search, 1)
        self.filter = QComboBox()
        self.filter.addItems(["Todas", "Visiveis", "Bloqueadas", "Em uso"])
        self.filter.currentIndexChanged.connect(self.refresh)
        bar.addWidget(self.filter)
        self.sort = QComboBox()
        self.sort.addItems(["Ordem", "Nome", "Objetos"])
        self.sort.currentIndexChanged.connect(self.refresh)
        bar.addWidget(self.sort)
        lay.addLayout(bar)
        self.table = QTableWidget(0, 8)
        self.table.setHorizontalHeaderLabels(["", "CAMADA", "ON", "FRZ", "LCK", "COR", "LINHA", "#"])
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        for c, w in ((0, 24), (2, 32), (3, 32), (4, 32), (5, 54), (6, 96), (7, 38)):
            self.table.setColumnWidth(c, w)
        self.table.itemDoubleClicked.connect(self._set_current_from_item)
        lay.addWidget(self.table, 1)
        row = QHBoxLayout()
        b_new = QPushButton("+ Nova")
        b_new.setObjectName("accent")
        b_new.clicked.connect(self._new)
        b_cur = QPushButton("Corrente")
        b_cur.clicked.connect(self._set_current)
        b_ren = QPushButton("Renomear")
        b_ren.clicked.connect(self._rename)
        b_del = QPushButton("Excluir")
        b_del.setObjectName("danger")
        b_del.clicked.connect(self._delete)
        for b in (b_new, b_cur, b_ren, b_del):
            row.addWidget(b)
        lay.addLayout(row)
        row2 = QHBoxLayout()
        up = QPushButton("Frente")
        up.clicked.connect(lambda: self._reorder(1))
        dn = QPushButton("Fundo")
        dn.clicked.connect(lambda: self._reorder(-1))
        self.rename_edit = QLineEdit()
        self.rename_edit.setPlaceholderText("novo nome")
        row2.addWidget(up)
        row2.addWidget(dn)
        row2.addWidget(self.rename_edit, 1)
        lay.addLayout(row2)
        self.info = _label("", "muted")
        lay.addWidget(self.info)
        self.refresh()

    def _names(self):
        names = list(self.model.layer_order)
        q = self.search.text().strip().upper()
        if q:
            names = [n for n in names if q in n]
        f = self.filter.currentText()
        if f == "Visiveis":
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
                mark = QTableWidgetItem("*" if n == self.model.current_layer else "")
                mark.setForeground(QColor("#00D3E0"))
                mark.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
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
                bt.setStyleSheet(f"background:{lay.color}; border:1px solid #38434F; border-radius:3px;")
                bt.setFixedHeight(18)
                bt.clicked.connect(lambda _=False, nm=n: self._pick_color(nm))
                self.table.setCellWidget(r, 5, bt)
                combo = QComboBox()
                combo.addItems(list(linetypes.LINETYPES))
                combo.setCurrentText(lay.linetype)
                combo.currentTextChanged.connect(lambda v, nm=n: self._set_lt(nm, v))
                self.table.setCellWidget(r, 6, combo)
                cnt = QTableWidgetItem(str(self.model.layer_count(n)))
                cnt.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(r, 7, cnt)
        self.info.setText(f"{len(self.model.layers)} camadas | {len(self.model.entities)} objetos | "
                          f"corrente: {self.model.current_layer}")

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
            self.info.setText("Nao e possivel excluir a camada 0 ou a corrente.")
            return
        self.adapter.sync()
        self.refresh()
        self.layers_changed.emit()

    def _reorder(self, delta):
        n = self._selected_name()
        if n and self.model.move_layer(n, delta):
            self.refresh()
            self._apply()


class PropertiesPanel(QWidget):
    changed = Signal()

    def __init__(self, model, adapter, commands, viewport, parent=None):
        super().__init__(parent)
        self.model, self.adapter, self.commands, self.viewport = model, adapter, commands, viewport
        self.sel = set()
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(6)
        root.addWidget(_label("PROPRIEDADES"))
        self.header = _label("Nenhum objeto selecionado", "muted")
        root.addWidget(self.header)
        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setFrameShape(QFrame.Shape.NoFrame)
        host = QWidget()
        self.form = QFormLayout(host)
        self.form.setContentsMargins(0, 0, 6, 0)
        self.form.setSpacing(6)
        area.setWidget(host)
        root.addWidget(area, 1)
        row = QHBoxLayout()
        for text, slot, obj in (("Duplicar", self._duplicate, ""), ("Explodir", self._explode, ""),
                                ("Frente", self._front, ""), ("Excluir", self._delete, "danger")):
            b = QPushButton(text)
            if obj:
                b.setObjectName(obj)
            b.clicked.connect(slot)
            row.addWidget(b)
        root.addLayout(row)
        z = QPushButton("Zoom na selecao")
        z.setObjectName("accent")
        z.clicked.connect(self._zoom)
        root.addWidget(z)
        self.rebuild()

    def set_selection(self, ids):
        self.sel = set(ids)
        self.rebuild()

    def _entities(self):
        return [self.model.entities[i] for i in sorted(self.sel) if i in self.model.entities]

    def _apply_style(self, attr, value):
        ents = [e for e in self._entities() if self.model.is_editable(e)]
        if not ents:
            return
        self.commands.push_undo()
        for e in ents:
            setattr(e, attr, value)
        self.adapter.refresh([e.id for e in ents])
        self.changed.emit()

    def _apply_geom(self, fn):
        ents = [e for e in self._entities() if self.model.is_editable(e)]
        if not ents:
            return
        self.commands.push_undo()
        for e in ents:
            fn(e)
            if e.kind == "dimension":
                self.model.refresh_dim(e)
        self.adapter.refresh([e.id for e in ents])
        self.changed.emit()

    def rebuild(self):
        while self.form.rowCount():
            self.form.removeRow(0)
        ents = self._entities()
        if not ents:
            b = self.model.bounds()
            ext = f"{b[2] - b[0]:.1f} x {b[3] - b[1]:.1f}" if b else "-"
            self.header.setText("Nenhum objeto selecionado - propriedades do desenho")
            for k, v in (("Objetos", str(len(self.model.entities))), ("Camadas", str(len(self.model.layers))),
                         ("Blocos", str(len(self.model.blocks))), ("Extensao", ext),
                         ("Camada corrente", self.model.current_layer), ("LTSCALE", f"{self.model.ltscale:g}")):
                self.form.addRow(_label(k, "muted"), _label(v, "value"))
            return
        kinds = {}
        for e in ents:
            label = e.block_name if e.kind == "insert" else e.kind.upper()
            kinds[label] = kinds.get(label, 0) + 1
        self.header.setText(f"{len(ents)} selecionado(s) | " + ", ".join(f"{v}x {k}" for k, v in kinds.items()))
        c_layer = QComboBox()
        c_layer.addItems(self.model.layer_names)
        c_layer.setCurrentText(ents[0].layer)
        c_layer.currentTextChanged.connect(lambda v: self._apply_style("layer", v))
        self.form.addRow(_label("Camada", "muted"), c_layer)
        c_color = QComboBox()
        c_color.addItems(PALETTE)
        c_color.setCurrentText(getattr(ents[0], "color", "BYLAYER"))
        c_color.currentTextChanged.connect(lambda v: self._apply_style("color", v))
        self.form.addRow(_label("Cor", "muted"), c_color)
        c_lt = QComboBox()
        c_lt.addItems(["BYLAYER"] + list(linetypes.LINETYPES))
        c_lt.setCurrentText(getattr(ents[0], "linetype", "BYLAYER"))
        c_lt.currentTextChanged.connect(lambda v: self._apply_style("linetype", v))
        self.form.addRow(_label("Tipo de linha", "muted"), c_lt)
        c_lw = QComboBox()
        c_lw.addItem("BYLAYER")
        for w in linetypes.LINEWEIGHTS:
            c_lw.addItem(f"{w:.2f}")
        lw0 = getattr(ents[0], "lineweight", -1.0)
        c_lw.setCurrentText("BYLAYER" if lw0 < 0 else f"{lw0:.2f}")
        c_lw.currentTextChanged.connect(
            lambda v: self._apply_style("lineweight", -1.0 if v == "BYLAYER" else float(v)))
        self.form.addRow(_label("Espessura", "muted"), c_lw)
        if len(ents) == 1:
            e = ents[0]
            if e.points:
                sx = _spin(e.points[0][0])
                sy = _spin(e.points[0][1])
                sx.valueChanged.connect(lambda v: self._apply_geom(
                    lambda en: self.model.translate([en.id], v - en.points[0][0], 0)))
                sy.valueChanged.connect(lambda v: self._apply_geom(
                    lambda en: self.model.translate([en.id], 0, v - en.points[0][1])))
                self.form.addRow(_label("X", "muted"), sx)
                self.form.addRow(_label("Y", "muted"), sy)
            if e.kind == "circle":
                sr = _spin(e.radius, 0.001, 1e6, 1.0)
                sr.valueChanged.connect(lambda v: self._apply_geom(lambda en: setattr(en, "radius", v)))
                self.form.addRow(_label("Raio", "muted"), sr)
            if e.kind == "insert":
                ss = _spin(e.scale, 0.001, 1000, 0.1)
                ss.valueChanged.connect(lambda v: self._apply_geom(lambda en: setattr(en, "scale", v)))
                sr2 = _spin(e.rotation, -3600, 3600, 5.0)
                sr2.valueChanged.connect(lambda v: self._apply_geom(lambda en: setattr(en, "rotation", v)))
                self.form.addRow(_label("Escala", "muted"), ss)
                self.form.addRow(_label("Rotacao", "muted"), sr2)
                self.form.addRow(_label("Bloco", "muted"), _label(e.block_name, "value"))
            if e.kind == "text":
                te = QLineEdit(e.text)
                te.editingFinished.connect(lambda: self._apply_geom(lambda en: setattr(en, "text", te.text())))
                sh = _spin(e.height, 0.1, 1000, 0.5)
                sh.valueChanged.connect(lambda v: self._apply_geom(lambda en: setattr(en, "height", v)))
                self.form.addRow(_label("Texto", "muted"), te)
                self.form.addRow(_label("Altura", "muted"), sh)
            if e.kind == "hatch":
                sa = _spin(e.hatch_angle, 0, 360, 5.0)
                sa.valueChanged.connect(lambda v: self._apply_geom(lambda en: setattr(en, "hatch_angle", v)))
                sp = _spin(e.hatch_spacing, 0.1, 1000, 0.5)
                sp.valueChanged.connect(lambda v: self._apply_geom(lambda en: setattr(en, "hatch_spacing", v)))
                ct = QComboBox()
                ct.addItems(["LINES", "SOLID"])
                ct.setCurrentText(e.pattern)
                ct.currentTextChanged.connect(lambda v: self._apply_geom(lambda en: setattr(en, "pattern", v)))
                self.form.addRow(_label("Angulo", "muted"), sa)
                self.form.addRow(_label("Passo", "muted"), sp)
                self.form.addRow(_label("Padrao", "muted"), ct)
            if e.kind == "dimension":
                self.form.addRow(_label("Valor", "muted"), _label(e.text, "value"))

    def _delete(self):
        if not self.sel:
            return
        self.commands.push_undo()
        self.model.erase(self.sel)
        self.adapter.remove(self.sel)
        self.adapter.set_selection(set())
        self.changed.emit()

    def _duplicate(self):
        ents = self._entities()
        if not ents:
            return
        self.commands.push_undo()
        new = self.model.copy([e.id for e in ents], 25.0, -25.0)
        for i in new:
            self.adapter.add(i)
        self.adapter.set_selection(set(new))
        self.changed.emit()

    def _explode(self):
        self.commands.push_undo()
        total = 0
        for i in list(self.sel):
            total += len(self.model.explode(i))
        if total == 0:
            self.commands.pop_undo()
            return
        self.adapter.sync()
        self.changed.emit()

    def _front(self):
        self.adapter.draw_order(self.sel, front=True)

    def _zoom(self):
        ents = self._entities()
        if not ents:
            return
        from PySide6.QtCore import QRectF
        boxes = [self.model.bbox(e) for e in ents]
        x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
        x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
        self.viewport.zoom_window(QRectF(x0, y0, x1 - x0, y1 - y0).adjusted(-20, -20, 20, 20))


class BlockPanel(QWidget):
    changed = Signal()

    def __init__(self, model, adapter, commands, parent=None):
        super().__init__(parent)
        self.model, self.adapter, self.commands = model, adapter, commands
        lay = QVBoxLayout(self)
        lay.setContentsMargins(8, 8, 8, 8)
        lay.setSpacing(6)
        lay.addWidget(_label("BIBLIOTECA DE BLOCOS"))
        self.search = QLineEdit()
        self.search.setPlaceholderText("Buscar bloco...")
        self.search.textChanged.connect(self.refresh)
        lay.addWidget(self.search)
        self.list = QListWidget()
        self.list.setIconSize(QPixmap(52, 52).size())
        self.list.setSpacing(2)
        self.list.itemDoubleClicked.connect(lambda _: self._insert())
        lay.addWidget(self.list, 1)
        row = QHBoxLayout()
        b_ins = QPushButton("Inserir")
        b_ins.setObjectName("accent")
        b_ins.clicked.connect(self._insert)
        b_new = QPushButton("Criar da selecao")
        b_new.clicked.connect(lambda: self.commands.start("BLOCK"))
        row.addWidget(b_ins)
        row.addWidget(b_new)
        lay.addLayout(row)
        row2 = QHBoxLayout()
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("novo nome")
        b_ren = QPushButton("Renomear")
        b_ren.clicked.connect(self._rename)
        b_del = QPushButton("Excluir")
        b_del.setObjectName("danger")
        b_del.clicked.connect(self._delete)
        row2.addWidget(self.name_edit, 1)
        row2.addWidget(b_ren)
        row2.addWidget(b_del)
        lay.addLayout(row2)
        self.info = _label("", "muted")
        lay.addWidget(self.info)
        self.refresh()

    def _current(self):
        it = self.list.currentItem()
        return it.data(Qt.ItemDataRole.UserRole) if it else None

    def refresh(self):
        q = self.search.text().strip().upper()
        self.list.clear()
        for name in sorted(self.model.blocks):
            if q and q not in name:
                continue
            bd = self.model.blocks[name]
            item = QListWidgetItem(f"{name}   |   {self.model.block_usage(name)} uso(s)")
            item.setData(Qt.ItemDataRole.UserRole, name)
            item.setToolTip(bd.description or name)
            item.setIcon(QIcon(block_preview(bd)))
            self.list.addItem(item)
        refs = sum(1 for e in self.model.entities.values() if e.kind == "insert")
        self.info.setText(f"{len(self.model.blocks)} definicoes | {refs} referencias")

    def _insert(self):
        n = self._current()
        if n:
            self.commands.start_insert(n)

    def _rename(self):
        n, new = self._current(), self.name_edit.text().strip()
        if n and new and self.model.rename_block(n, new):
            self.name_edit.clear()
            self.adapter.rebuild()
            self.refresh()
            self.changed.emit()

    def _delete(self):
        n = self._current()
        if not n:
            return
        self.commands.push_undo()
        if not self.model.delete_block(n, purge_refs=True):
            self.commands.pop_undo()
            return
        self.adapter.sync()
        self.refresh()
        self.changed.emit()


class DraftingPanel(QWidget):
    accent_changed = Signal(str)
    reset_requested = Signal()
    randomize_requested = Signal()
    export_dxf_requested = Signal()
    export_png_requested = Signal()
    view_save_requested = Signal(str)
    view_restore_requested = Signal(str)
    view_delete_requested = Signal(str)

    def __init__(self, model, state, adapter, viewport, parent=None):
        super().__init__(parent)
        self.model, self.state, self.adapter, self.viewport = model, state, adapter, viewport
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(7)
        root.addWidget(_label("CONTROLES DE DESENHO"))
        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setFrameShape(QFrame.Shape.NoFrame)
        host = QWidget()
        lay = QVBoxLayout(host)
        lay.setContentsMargins(0, 0, 6, 0)
        lay.setSpacing(8)
        self.grid_sp = SpinRow("Grid", state.grid_spacing, 0.1, 500, 1.0, 1)
        self.grid_sp.changed.connect(lambda v: self._set_state("grid_spacing", v))
        self.snap_sp = SpinRow("Snap", state.snap_spacing, 0.1, 500, 1.0, 1)
        self.snap_sp.changed.connect(lambda v: self._set_state("snap_spacing", v))
        self.cross = SliderRow("Crosshair", state.crosshair_size, 5, 100, 1, "%")
        self.cross.changed.connect(lambda v: self._set_state("crosshair_size", v))
        self.pick = SliderRow("Pickbox", state.pickbox_size, 0, 20, 1, "px")
        self.pick.changed.connect(lambda v: self._set_state("pickbox_size", v))
        self.aper = SliderRow("Aperture OSNAP", state.aperture_size, 2, 30, 1, "px")
        self.aper.changed.connect(lambda v: self._set_state("aperture_size", v))
        self.polar = ComboRow("Polar", ["15", "30", "45", "60", "90"], str(int(state.polar_increment)))
        self.polar.changed.connect(lambda v: self._set_state("polar_increment", float(v)))
        self.gstyle = ComboRow("Grid tipo", ["dots", "lines"], state.grid_style)
        self.gstyle.changed.connect(lambda v: self._set_state("grid_style", v))
        for w in (self.grid_sp, self.snap_sp, self.cross, self.pick, self.aper, self.polar, self.gstyle):
            lay.addWidget(w)
        lay.addWidget(_label("ESTILO DE TRACO"))
        self.lts = SliderRow("LTSCALE", model.ltscale, 0.2, 6.0, 0.1)
        self.lts.changed.connect(self._set_lts)
        self.lwt = QCheckBox("Exibir espessuras (LWT)")
        self.lwt.setChecked(model.lineweight_display)
        self.lwt.toggled.connect(self._set_lwt)
        self.aa = QCheckBox("Antialiasing")
        self.aa.setChecked(True)
        self.aa.toggled.connect(self._set_aa)
        self.ucs = QCheckBox("Icone UCS")
        self.ucs.setChecked(state.ucs_icon)
        self.ucs.toggled.connect(lambda v: self._set_state("ucs_icon", v))
        self.dyn = QCheckBox("Dynamic input")
        self.dyn.setChecked(state.dynamic_input)
        self.dyn.toggled.connect(lambda v: self._set_state("dynamic_input", v))
        for w in (self.lts, self.lwt, self.aa, self.ucs, self.dyn):
            lay.addWidget(w)
        lay.addWidget(_label("ANOTACAO E HACHURA"))
        self.txt = SpinRow("Texto", model.text_height, 1, 200, 1.0, 1)
        self.txt.changed.connect(lambda v: setattr(model, "text_height", v))
        self.dims = SliderRow("Escala cota", model.dim_scale, 0.2, 5.0, 0.1)
        self.dims.changed.connect(self._set_dims)
        self.hsp = SpinRow("Hachura passo", model.hatch_spacing, 0.5, 200, 0.5, 1)
        self.hsp.changed.connect(self._set_hatch)
        self.hang = SliderRow("Hachura angulo", model.hatch_angle, 0, 180, 1, "o")
        self.hang.changed.connect(self._set_hatch_angle)
        for w in (self.txt, self.dims, self.hsp, self.hang):
            lay.addWidget(w)
        lay.addWidget(_label("TEMA"))
        self.accent = ComboRow("Acento", ACCENTS, ACCENTS[0])
        self.accent.changed.connect(self.accent_changed.emit)
        self.accent_btn = QPushButton("Cor personalizada...")
        self.accent_btn.clicked.connect(self._custom_accent)
        lay.addWidget(self.accent)
        lay.addWidget(self.accent_btn)
        lay.addWidget(_label("VISTAS SALVAS"))
        self.views = QComboBox()
        self.view_name = QLineEdit()
        self.view_name.setPlaceholderText("nome da vista")
        vr = QHBoxLayout()
        b_save = QPushButton("Salvar")
        b_save.clicked.connect(lambda: self.view_save_requested.emit(self.view_name.text().strip()))
        b_go = QPushButton("Ir")
        b_go.clicked.connect(lambda: self.view_restore_requested.emit(self.views.currentText()))
        b_rm = QPushButton("x")
        b_rm.setFixedWidth(30)
        b_rm.clicked.connect(lambda: self.view_delete_requested.emit(self.views.currentText()))
        for b in (b_save, b_go, b_rm):
            vr.addWidget(b)
        lay.addWidget(self.views)
        lay.addWidget(self.view_name)
        lay.addLayout(vr)
        lay.addWidget(_label("ACOES"))
        g1 = QHBoxLayout()
        b_reset = QPushButton("Reset")
        b_reset.clicked.connect(self.reset_requested.emit)
        b_rand = QPushButton("Randomizar")
        b_rand.clicked.connect(self.randomize_requested.emit)
        g1.addWidget(b_reset)
        g1.addWidget(b_rand)
        lay.addLayout(g1)
        g2 = QHBoxLayout()
        b_dxf = QPushButton("Exportar DXF")
        b_dxf.setObjectName("accent")
        b_dxf.clicked.connect(self.export_dxf_requested.emit)
        b_png = QPushButton("Exportar PNG")
        b_png.clicked.connect(self.export_png_requested.emit)
        g2.addWidget(b_dxf)
        g2.addWidget(b_png)
        lay.addLayout(g2)
        lay.addStretch(1)
        area.setWidget(host)
        root.addWidget(area, 1)

    def _set_state(self, attr, value):
        setattr(self.state, attr, value)
        self.viewport.viewport().update()

    def _set_lts(self, v):
        self.model.ltscale = v
        self.adapter.rebuild()

    def _set_lwt(self, on):
        self.model.lineweight_display = bool(on)
        self.adapter.rebuild()

    def _set_aa(self, on):
        from PySide6.QtGui import QPainter
        self.viewport.setRenderHint(QPainter.RenderHint.Antialiasing, bool(on))
        self.viewport.viewport().update()

    def _set_dims(self, v):
        self.model.dim_scale = v
        for e in self.model.entities.values():
            if e.kind == "dimension":
                self.model.refresh_dim(e)
        self.adapter.rebuild()

    def _set_hatch(self, v):
        self.model.hatch_spacing = v
        for e in self.model.entities.values():
            if e.kind == "hatch":
                e.hatch_spacing = v
        self.adapter.rebuild()

    def _set_hatch_angle(self, v):
        self.model.hatch_angle = v
        for e in self.model.entities.values():
            if e.kind == "hatch":
                e.hatch_angle = v
        self.adapter.rebuild()

    def _custom_accent(self):
        c = QColorDialog.getColor(QColor(self.accent.combo.currentText()), self, "Cor de acento")
        if c.isValid():
            self.accent.set_value(c.name())
            self.accent_changed.emit(c.name())

    def set_views(self, names):
        with QSignalBlocker(self.views):
            self.views.clear()
            self.views.addItems(list(names))

    def sync_defaults(self):
        self.grid_sp.set_value(self.state.grid_spacing)
        self.snap_sp.set_value(self.state.snap_spacing)
        self.cross.set_value(self.state.crosshair_size)
        self.pick.set_value(self.state.pickbox_size)
        self.aper.set_value(self.state.aperture_size)
        self.gstyle.set_value(self.state.grid_style)
        self.lts.set_value(self.model.ltscale)
        self.txt.set_value(self.model.text_height)
        self.dims.set_value(self.model.dim_scale)
        self.hsp.set_value(self.model.hatch_spacing)
        self.hang.set_value(self.model.hatch_angle)
