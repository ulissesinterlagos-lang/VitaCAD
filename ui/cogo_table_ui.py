from __future__ import annotations
import sys
import traceback

from core import cogo as C
from core import cogo_table as T

MAX_ROWS = 5000
HEADERS = [c[1] for c in T.COLUMNS]
FIELDS = [c[0] for c in T.COLUMNS]


class TableController:
    # Logica da tabela sem Qt: filtro, ordenacao, edicao, selecao, zoom, CSV, grupos.
    def __init__(self, win):
        self.win = win
        self.filter_text, self.sort_field, self.sort_desc = "", "number", False
        self.rows, self.total, self.error = [], 0, ""

    def refresh(self):
        allrows = T.rows(self.win.model)
        self.total, self.error = len(allrows), ""
        try:
            rs = T.filter_rows(allrows, self.filter_text)
        except ValueError as exc:
            self.error, rs = str(exc), allrows
        self.rows = T.sort_rows(rs, self.sort_field, self.sort_desc)
        return self.rows

    def set_filter(self, text):
        self.filter_text = str(text or "")
        return self.refresh()

    def sort_by(self, field):
        if field == self.sort_field:
            self.sort_desc = not self.sort_desc
        else:
            self.sort_field, self.sort_desc = field, False
        return self.refresh()

    def cell_text(self, row, field):
        v = row[field]
        if field == "groups":
            return ",".join(v)
        if v is None:
            return ""
        if field in ("x", "y"):
            return "%.4f" % v
        if field in ("z", "z_ortho"):
            return "%.4f" % v
        return str(v)

    def edit(self, eid, field, text):
        if field not in T.EDITABLE:
            return False, "coluna nao editavel"
        cm = self.win.commands
        cm.push_undo()
        ok, msg = T.edit_point(self.win.model, eid, **{field: text})
        if not ok:
            getattr(cm, "pop_undo", lambda: None)()
            return False, msg
        try:
            self.win.adapter.refresh([eid])
        except Exception:
            pass
        self.refresh()
        return True, msg

    def select(self, ids):
        self.win.adapter.set_selection(set(ids))

    def zoom(self, ids):
        want = set(ids)
        rs = [r for r in self.rows if r["id"] in want] or self.rows
        rect = T.zoom_rect(rs)
        if rect is None:
            return False
        from core import cogo_cmd as K
        try:
            self.win.viewport.zoom_window(K._rect(*rect))
            return True
        except Exception:
            return False

    def export_csv(self, path, sep=";", decimal="."):
        if not path.lower().endswith(".csv"):
            path += ".csv"
        return path, T.write_csv(path, self.rows, sep, decimal)

    def group(self, ids, name, remove=False):
        win = self.win
        win.commands.push_undo()
        try:
            n = T.remove_from_group(win.model, ids, name) if remove else T.add_to_group(win.model, ids, name)
        except ValueError as exc:
            getattr(win.commands, "pop_undo", lambda: None)()
            return False, str(exc)
        self.refresh()
        return True, "%d ponto(s) %s no grupo %s" % (n, "removido(s)" if remove else "adicionado(s)", name.strip().upper())

    def convert_legacy(self):
        win = self.win
        if not T.detect_legacy(win.model):
            return 0
        win.commands.push_undo()
        res = T.convert_legacy(win.model)
        try:
            win.adapter.remove(set(res["removed"]))
            for i in res["created"]:
                win.adapter.add(i)
        except Exception:
            pass
        self.refresh()
        return res["converted"]


def _build_dialog(win, ctrl):
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import (QDialog, QFileDialog, QHBoxLayout, QLabel, QLineEdit, QPushButton, QTableWidget,
                                   QTableWidgetItem, QVBoxLayout)

    class CogoTableDialog(QDialog):
        def __init__(self):
            super().__init__(win)
            self.setWindowTitle("VitaCAD - Tabela de pontos (CogoPoints)")
            self.resize(980, 520)
            self.busy = False
            root = QVBoxLayout(self)
            top = QHBoxLayout()
            self.flt = QLineEdit()
            self.flt.setPlaceholderText("Filtro: texto, cod=POSTE, cota>=590, numero=1:50, grupo=A (use espaco para combinar)")
            self.flt.textChanged.connect(self.on_filter)
            top.addWidget(self.flt, 1)
            for text, slot in (("Atualizar", self.reload), ("Zoom", self.on_zoom), ("Selecionar", self.on_select)):
                b = QPushButton(text)
                b.clicked.connect(lambda _=False, f=slot: f())
                top.addWidget(b)
            root.addLayout(top)
            self.info = QLabel("")
            root.addWidget(self.info)
            self.table = QTableWidget(0, len(HEADERS))
            self.table.setHorizontalHeaderLabels(HEADERS)
            self.table.horizontalHeader().sectionClicked.connect(self.on_sort)
            self.table.itemChanged.connect(self.on_item)
            self.table.itemSelectionChanged.connect(self.on_sel)
            self.table.cellDoubleClicked.connect(lambda r, c: self.on_zoom())
            root.addWidget(self.table, 1)
            bot = QHBoxLayout()
            self.grp = QLineEdit()
            self.grp.setPlaceholderText("Grupo")
            self.grp.setMaximumWidth(160)
            bot.addWidget(self.grp)
            for text, slot in (("Adicionar ao grupo", lambda: self.on_group(False)), ("Remover do grupo", lambda: self.on_group(True)),
                               ("Exportar CSV...", self.on_csv), ("Converter pontos antigos", self.on_conv)):
                b = QPushButton(text)
                b.clicked.connect(lambda _=False, f=slot: f())
                bot.addWidget(b)
            bot.addStretch(1)
            root.addLayout(bot)

        def selected_ids(self):
            idx = {i.row() for i in self.table.selectedIndexes()}
            return [ctrl.rows[r]["id"] for r in sorted(idx) if r < len(ctrl.rows)]

        def reload(self):
            ctrl.refresh()
            self.fill()

        def fill(self):
            self.busy = True
            try:
                shown = ctrl.rows[:MAX_ROWS]
                self.table.setRowCount(len(shown))
                for r, row in enumerate(shown):
                    for c, f in enumerate(FIELDS):
                        it = QTableWidgetItem(ctrl.cell_text(row, f))
                        if f not in T.EDITABLE:
                            it.setFlags(it.flags() & ~Qt.ItemFlag.ItemIsEditable)
                        self.table.setItem(r, c, it)
                extra = " | mostrando %d (use o filtro)" % MAX_ROWS if len(ctrl.rows) > MAX_ROWS else ""
                self.info.setText((ctrl.error + " | " if ctrl.error else "") + "%d de %d ponto(s)%s" % (len(ctrl.rows), ctrl.total, extra))
            finally:
                self.busy = False

        def on_filter(self, text):
            ctrl.set_filter(text)
            self.fill()

        def on_sort(self, col):
            ctrl.sort_by(FIELDS[col])
            self.fill()

        def on_item(self, item):
            if self.busy:
                return
            r, c = item.row(), item.column()
            if r >= len(ctrl.rows):
                return
            ok, msg = ctrl.edit(ctrl.rows[r]["id"], FIELDS[c], item.text())
            if not ok:
                win.cli.log("Tabela de pontos: %s" % msg)
            self.fill()

        def on_sel(self):
            if not self.busy:
                ctrl.select(self.selected_ids())

        def on_zoom(self):
            ctrl.zoom(self.selected_ids())

        def on_select(self):
            ctrl.select([r["id"] for r in ctrl.rows])

        def on_group(self, remove):
            ids = self.selected_ids()
            if not ids or not self.grp.text().strip():
                win.cli.log("Tabela de pontos: selecione linhas e digite o nome do grupo.")
                return
            ok, msg = ctrl.group(ids, self.grp.text(), remove)
            win.cli.log("Tabela de pontos: %s" % msg)
            self.fill()

        def on_csv(self):
            path, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Exportar pontos", "pontos.csv", "CSV (*.csv)")
            if path:
                path, n = ctrl.export_csv(path)
                win.cli.log("Tabela de pontos: %d ponto(s) gravado(s) em %s" % (n, path))

        def on_conv(self):
            n = ctrl.convert_legacy()
            win.cli.log("Tabela de pontos: %d ponto(s) antigo(s) convertido(s)." % n if n else "Tabela de pontos: nenhum ponto antigo.")
            self.fill()

        def showEvent(self, ev):
            self.reload()
            super().showEvent(ev)
    return CogoTableDialog()


class Opener:
    def __init__(self, win):
        self.win, self.ctrl, self.dlg = win, TableController(win), None

    def open(self, filter_text=""):
        if self.dlg is None:
            self.dlg = _build_dialog(self.win, self.ctrl)
        self.ctrl.set_filter(filter_text)
        self.dlg.flt.setText(filter_text)
        self.dlg.fill()
        self.dlg.show()
        self.dlg.raise_()


def _add_point_rows(panel, win, ctrl):
    from PySide6.QtWidgets import QDoubleSpinBox, QLabel, QLineEdit, QSpinBox
    ents = panel._entities()
    if len(ents) != 1 or not C.is_point(ents[0]):
        return
    C.ensure(win.model)
    e = ents[0]
    row = T.row_of(e)
    head = QLabel("COGOPOINT")
    head.setObjectName("h1")
    panel.form.addRow(head)

    def done(field, text):
        ok, msg = ctrl.edit(e.id, field, text)
        if ok:
            panel.changed.emit()
        else:
            win.cli.log("CogoPoint: %s" % msg)
            panel.rebuild()
    sn = QSpinBox()
    sn.setRange(1, 2000000000)
    sn.setValue(max(1, row["number"]))
    sn.editingFinished.connect(lambda: sn.value() != row["number"] and done("number", str(sn.value())))
    panel.form.addRow(QLabel("Numero"), sn)
    for label, field in (("Nome", "name"), ("Cod.", "code"), ("Descricao", "desc"), ("Grupos", "groups")):
        w = QLineEdit(ctrl.cell_text(row, field))
        w.editingFinished.connect(lambda w=w, f=field, old=ctrl.cell_text(row, field): w.text() != old and done(f, w.text()))
        panel.form.addRow(QLabel(label), w)
    for label, field in (("Cota Z", "z"), ("Cota orto.", "z_ortho")):
        w = QDoubleSpinBox()
        w.setDecimals(4)
        w.setRange(-1e9, 1e9)
        w.setValue(float(row[field] or 0.0))
        w.editingFinished.connect(lambda w=w, f=field, old=row[field]: abs(w.value() - float(old or 0.0)) > 1e-12 and done(f, "%.6f" % w.value()))
        panel.form.addRow(QLabel(label), w)


def install(win):
    try:
        if getattr(win, "cogo_table", None) is not None:
            return True
        opener = win.cogo_table = Opener(win)
        panel = None
        try:
            from ui import propsboard
            panel = getattr(win, "_vc_props_panel", None) or propsboard._find_panel(win)
        except Exception:
            panel = getattr(win, "vc_props_panel", None)
        if panel is not None and not getattr(panel, "_vc_cogo_rows", False):
            panel._vc_cogo_rows = True
            orig = panel.rebuild

            def rebuild(*a, **k):
                r = orig(*a, **k)
                try:
                    _add_point_rows(panel, win, opener.ctrl)
                except Exception:
                    sys.stderr.write(traceback.format_exc())
                return r
            panel.rebuild = rebuild
            rebuild()
        return True
    except Exception:
        try:
            sys.stderr.write(traceback.format_exc())
        except BaseException:
            pass
        print("VitaCAD: tabela de pontos indisponivel")
        return False
