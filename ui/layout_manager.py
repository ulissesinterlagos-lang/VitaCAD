"""VitaCAD - Gerenciador de layouts (papel, carimbo, unidade e viewports)."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QFormLayout, QHBoxLayout, QHeaderView, QInputDialog,
                               QLabel, QLineEdit, QMessageBox, QPushButton, QTableWidget, QTableWidgetItem,
                               QDoubleSpinBox, QVBoxLayout)

from core import layout_ops as L
from model import paperspace as PSP

COLS = ["Nome", "X (mm)", "Y (mm)", "Larg (mm)", "Alt (mm)", "Escala 1:N", "Centro E", "Centro N"]


def _num(txt, default):
    try:
        return float(str(txt).strip().replace(",", "."))
    except ValueError:
        return default


class LayoutManagerDialog(QDialog):
    def __init__(self, ps, win):
        super().__init__(win)
        self.ps, self.win, self.model = ps, win, ps.model
        self.setWindowTitle("VitaCAD - Gerenciador de layouts")
        self.setMinimumSize(780, 560)
        self._loading = False
        root = QVBoxLayout(self)

        top = QHBoxLayout()
        self.cb = QComboBox()
        top.addWidget(QLabel("Layout:"))
        top.addWidget(self.cb, 1)
        for text, fn in (("Novo", self._new), ("Duplicar", self._dup), ("Renomear", self._ren), ("Excluir", self._del)):
            b = QPushButton(text)
            b.clicked.connect(lambda _=False, f=fn: f())
            top.addWidget(b)
        root.addLayout(top)

        form = QFormLayout()
        self.cb_size = QComboBox()
        self.cb_size.addItems(list(PSP.SIZES))
        self.cb_orient = QComboBox()
        self.cb_orient.addItems(["Paisagem", "Retrato"])
        self.sp_margin = self._sp(0, 60, 10.0)
        self.sp_bind = self._sp(0, 80, 25.0)
        self.cb_unit = QComboBox()
        self.cb_unit.addItems(list(L.UNITS))
        self.ed_title, self.ed_owner = QLineEdit(), QLineEdit()
        self.ed_place, self.ed_date, self.ed_note = QLineEdit(), QLineEdit(), QLineEdit()
        row = QHBoxLayout()
        for w in (self.cb_size, self.cb_orient, QLabel("Margem:"), self.sp_margin, QLabel("Encadernacao:"), self.sp_bind):
            row.addWidget(w)
        form.addRow("Papel:", row)
        form.addRow("Unidade do desenho:", self.cb_unit)
        form.addRow("Titulo:", self.ed_title)
        form.addRow("Proprietario:", self.ed_owner)
        form.addRow("Local:", self.ed_place)
        form.addRow("Data:", self.ed_date)
        form.addRow("Escala (texto):", self.ed_note)
        root.addLayout(form)

        root.addWidget(QLabel("Viewports (X/Y = canto inferior esquerdo na folha, em mm; centro no desenho):"))
        self.tbl = QTableWidget(0, len(COLS))
        self.tbl.setHorizontalHeaderLabels(COLS)
        self.tbl.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tbl.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        root.addWidget(self.tbl, 1)

        vb = QHBoxLayout()
        self.ck_std = QCheckBox("Escala padrao")
        self.ck_std.setChecked(False)
        for text, fn in (("+ Viewport", self._add_vp), ("- Viewport", self._del_vp),
                         ("Capturar vista atual", self._capture), ("Enquadrar desenho", self._fit)):
            b = QPushButton(text)
            b.clicked.connect(lambda _=False, f=fn: f())
            vb.addWidget(b)
        vb.addWidget(self.ck_std)
        vb.addStretch(1)
        root.addLayout(vb)

        bb = QHBoxLayout()
        bb.addStretch(1)
        b_apply, b_close = QPushButton("Aplicar"), QPushButton("Fechar")
        b_apply.setObjectName("accent")
        b_apply.clicked.connect(self._apply_clicked)
        b_close.clicked.connect(self.accept)
        bb.addWidget(b_apply)
        bb.addWidget(b_close)
        root.addLayout(bb)

        self._fill_combo(self.model.current_layout)
        self.cb.currentTextChanged.connect(self._on_combo)
        self._load(self.cb.currentText())

    @staticmethod
    def _sp(lo, hi, v):
        s = QDoubleSpinBox()
        s.setRange(lo, hi)
        s.setDecimals(1)
        s.setValue(v)
        return s

    def _fill_combo(self, sel=None):
        self._loading = True
        self.cb.clear()
        self.cb.addItems(list(self.model.layouts))
        if sel in self.model.layouts:
            self.cb.setCurrentText(sel)
        self._loading = False

    def _lay(self):
        return self.model.layouts.get(self.cb.currentText())

    def _on_combo(self, name):
        if not self._loading:
            self._load(name)

    # ------------------------------------------------------------ form <-> layout
    def _load(self, name):
        lay = self.model.layouts.get(name)
        if lay is None:
            return
        self._loading = True
        self.cb_size.setCurrentText(lay.size.upper())
        self.cb_orient.setCurrentIndex(0 if lay.landscape else 1)
        self.sp_margin.setValue(lay.margin)
        self.sp_bind.setValue(lay.left_bind)
        self.cb_unit.setCurrentText(L.unit_name(L.unit_mm(lay)))
        self.ed_title.setText(lay.title)
        self.ed_owner.setText(lay.owner)
        self.ed_place.setText(lay.place)
        self.ed_date.setText(lay.date)
        self.ed_note.setText(lay.scale_note)
        self.tbl.setRowCount(len(lay.viewports))
        for r, v in enumerate(lay.viewports):
            vals = [v.name, "%.2f" % v.x, "%.2f" % v.y, "%.2f" % v.w, "%.2f" % v.h, "%g" % v.scale,
                    "%.4f" % v.center_x, "%.4f" % v.center_y]
            for c, t in enumerate(vals):
                self.tbl.setItem(r, c, QTableWidgetItem(t))
            cbs = QComboBox()
            cbs.setEditable(True)
            cbs.addItems([L.format_scale(n) for n in L.SCALE_LIST])
            cbs.setCurrentText(L.format_scale(v.scale))
            self.tbl.setCellWidget(r, 5, cbs)
        self._loading = False

    def _write(self, lay):
        lay.size = self.cb_size.currentText()
        lay.landscape = self.cb_orient.currentIndex() == 0
        lay.margin = self.sp_margin.value()
        lay.left_bind = self.sp_bind.value()
        L.set_unit(lay, L.UNITS[self.cb_unit.currentText()])
        lay.title, lay.owner, lay.place = self.ed_title.text(), self.ed_owner.text(), self.ed_place.text()
        lay.date, lay.scale_note = self.ed_date.text(), self.ed_note.text()
        for r, v in enumerate(lay.viewports):
            if r >= self.tbl.rowCount():
                break
            g = lambda c: (self.tbl.item(r, c).text() if self.tbl.item(r, c) else "")
            v.name = g(0).strip() or v.name
            v.x, v.y = _num(g(1), v.x), _num(g(2), v.y)
            v.w, v.h = max(5.0, _num(g(3), v.w)), max(5.0, _num(g(4), v.h))
            w5 = self.tbl.cellWidget(r, 5)
            v.scale = L.parse_scale(w5.currentText() if w5 is not None else g(5), v.scale)
            v.center_x, v.center_y = _num(g(6), v.center_x), _num(g(7), v.center_y)

    def _apply(self):
        lay = self._lay()
        if lay is None:
            return
        self.ps.push_undo()
        self._write(lay)

    def _apply_clicked(self):
        self._apply()
        self._load(self.cb.currentText())
        self.win.cli.log("Layout '%s' atualizado." % self.cb.currentText())

    # ------------------------------------------------------------ layouts
    def _new(self):
        self._apply()
        lay = L.new_layout(self.model)
        self._fill_combo(lay.name)
        self._load(lay.name)

    def _dup(self):
        lay = self._lay()
        if lay is None:
            return
        self._apply()
        new = L.duplicate_layout(self.model, lay.name)
        self._fill_combo(new.name)
        self._load(new.name)

    def _ren(self):
        lay = self._lay()
        if lay is None:
            return
        text, ok = QInputDialog.getText(self, "Renomear layout", "Novo nome:", QLineEdit.EchoMode.Normal, lay.name)
        if ok and text.strip():
            self._apply()
            if L.rename_layout(self.model, lay.name, text.strip()):
                if self.ps.current == lay.name:
                    self.ps.current = text.strip()
                self._fill_combo(text.strip())
            else:
                QMessageBox.warning(self, "VitaCAD", "Nome invalido ou ja existente.")

    def _del(self):
        lay = self._lay()
        if lay is None or len(self.model.layouts) <= 1:
            QMessageBox.information(self, "VitaCAD", "O desenho precisa ter ao menos um layout.")
            return
        self.ps.push_undo()
        L.delete_layout(self.model, lay.name)
        if self.ps.current == lay.name:
            self.ps.current = None
        self._fill_combo(self.model.current_layout)
        self._load(self.cb.currentText())

    # ------------------------------------------------------------ viewports
    def _row(self):
        r = self.tbl.currentRow()
        return r if r >= 0 else (0 if self.tbl.rowCount() else -1)

    def _add_vp(self):
        lay = self._lay()
        if lay is None:
            return
        self._apply()
        vp = L.add_viewport(lay)
        try:
            b = self.model.bounds()
        except Exception:
            b = None
        L.fit_viewport(vp, b, L.unit_mm(lay), standard=self.ck_std.isChecked())
        self._load(lay.name)

    def _del_vp(self):
        lay, r = self._lay(), self._row()
        if lay is None or r < 0:
            return
        self._apply()
        del lay.viewports[r]
        self._load(lay.name)

    def _capture(self):
        lay, r = self._lay(), self._row()
        if lay is None or r < 0:
            return
        self._apply()
        vw = self.win.viewport
        rect = vw.mapToScene(vw.viewport().rect()).boundingRect()
        L.capture_view(lay.viewports[r], (rect.x(), rect.y(), rect.width(), rect.height()), L.unit_mm(lay),
                       self.ck_std.isChecked())
        self._load(lay.name)

    def _fit(self):
        lay, r = self._lay(), self._row()
        if lay is None or r < 0:
            return
        self._apply()
        try:
            b = self.model.bounds()
        except Exception:
            b = None
        if not b:
            QMessageBox.information(self, "VitaCAD", "Desenho vazio.")
            return
        L.fit_viewport(lay.viewports[r], b, L.unit_mm(lay), standard=self.ck_std.isChecked())
        self._load(lay.name)
