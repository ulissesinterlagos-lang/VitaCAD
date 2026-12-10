"""VitaCAD Topo - painel com abas (Pontos, Poligonal, Nivel, Areas, Superficie,
Curvas, Coordenadas, Quantitativos, Relatorios). Estilo coerente com ui/panels.py.
"""
from __future__ import annotations

import math

from PySide6.QtCore import QRectF, QSignalBlocker, Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (QComboBox, QDoubleSpinBox, QFileDialog, QFormLayout,
                               QHBoxLayout, QHeaderView, QLabel, QLineEdit, QPushButton,
                               QScrollArea, QTabWidget, QTableWidget, QTableWidgetItem,
                               QTextEdit, QVBoxLayout, QWidget, QCheckBox, QFrame)

from core import importers, reports
from model import coordsys, quantities, roadway, survey, terrain
from model.area_ops import (area_gauss, centroid, divide_by_direction,
                            divide_parallel_to_side, divide_through_point, perimeter)

TABS = ["Pontos", "Poligonal", "Nivelamento", "Areas", "Superficie",
        "Curvas", "Coordenadas", "Quantitativos", "Relatorios"]


def _lb(text, obj="muted"):
    w = QLabel(text)
    w.setObjectName(obj)
    return w


def _sp(value=0.0, lo=-1e9, hi=1e9, step=1.0, dec=3):
    s = QDoubleSpinBox()
    s.setRange(lo, hi)
    s.setDecimals(dec)
    s.setSingleStep(step)
    s.setValue(float(value))
    s.setKeyboardTracking(False)
    return s


def _btn(text, slot, obj=""):
    b = QPushButton(text)
    if obj:
        b.setObjectName(obj)
    b.clicked.connect(lambda _=False: slot())
    return b


def _scroll(inner):
    a = QScrollArea()
    a.setWidgetResizable(True)
    a.setFrameShape(QFrame.Shape.NoFrame)
    a.setWidget(inner)
    return a


def _table(headers):
    t = QTableWidget(0, len(headers))
    t.setHorizontalHeaderLabels(headers)
    t.verticalHeader().setVisible(False)
    t.setAlternatingRowColors(True)
    t.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    return t


def _fill(t, rows):
    with QSignalBlocker(t):
        t.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for c, v in enumerate(row):
                it = QTableWidgetItem(str(v))
                it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                t.setItem(r, c, it)


class TopoPanel(QWidget):
    changed = Signal()
    report_ready = Signal(str)

    def __init__(self, model, adapter, commands, viewport, parent=None):
        super().__init__(parent)
        self.model, self.adapter = model, adapter
        self.commands, self.viewport = commands, viewport
        self._last_traverse = None
        self._last_level = None
        self._last_volume = None
        self._last_poly = None
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(6)
        root.addWidget(_lb("VITACAD TOPO / QUANTITATIVOS", "h1"))
        self.tabs = QTabWidget()
        root.addWidget(self.tabs, 1)
        self.tabs.addTab(self._tab_points(), TABS[0])
        self.tabs.addTab(self._tab_traverse(), TABS[1])
        self.tabs.addTab(self._tab_level(), TABS[2])
        self.tabs.addTab(self._tab_area(), TABS[3])
        self.tabs.addTab(self._tab_surface(), TABS[4])
        self.tabs.addTab(self._tab_curves(), TABS[5])
        self.tabs.addTab(self._tab_coords(), TABS[6])
        self.tabs.addTab(self._tab_takeoff(), TABS[7])
        self.tabs.addTab(self._tab_reports(), TABS[8])
        self.refresh_points()

    # ------------------------------------------------------------- helpers
    def _sync(self, ids=None):
        if ids:
            for i in ids:
                self.adapter.add(i)
        else:
            self.adapter.rebuild()
        self.changed.emit()
        self.viewport.viewport().update()

    def _log(self, msg):
        self.commands.cli.log(msg)

    def _selected_polygon(self):
        for eid in sorted(self.adapter.selected):
            e = self.model.entities.get(eid)
            if e is None:
                continue
            if e.kind == "polyline" and len(e.points) >= 3:
                return list(e.points), e.id
            if e.kind == "hatch" and len(e.points) >= 3:
                return list(e.points), e.id
        return None, None

    def show_tab(self, index):
        if 0 <= index < self.tabs.count():
            self.tabs.setCurrentIndex(index)

    # ---------------------------------------------------------- 1. PONTOS
    def _tab_points(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        bar = QHBoxLayout()
        self.pt_search = QLineEdit()
        self.pt_search.setPlaceholderText("Buscar ponto / codigo...")
        self.pt_search.textChanged.connect(self.refresh_points)
        bar.addWidget(self.pt_search, 1)
        self.pt_sort = QComboBox()
        self.pt_sort.addItems(["Nome", "E", "N", "Z", "Codigo"])
        self.pt_sort.currentIndexChanged.connect(self.refresh_points)
        bar.addWidget(self.pt_sort)
        lay.addLayout(bar)
        self.pt_table = _table(["PONTO", "E (X)", "N (Y)", "Z", "CODIGO"])
        lay.addWidget(self.pt_table, 1)
        f = QFormLayout()
        self.pt_name = QLineEdit()
        self.pt_e = _sp()
        self.pt_n = _sp()
        self.pt_z = _sp()
        self.pt_code = QLineEdit()
        f.addRow(_lb("Nome"), self.pt_name)
        f.addRow(_lb("E / X"), self.pt_e)
        f.addRow(_lb("N / Y"), self.pt_n)
        f.addRow(_lb("Z"), self.pt_z)
        f.addRow(_lb("Codigo"), self.pt_code)
        lay.addLayout(f)
        r1 = QHBoxLayout()
        r1.addWidget(_btn("Adicionar / Atualizar", self._pt_add, "accent"))
        r1.addWidget(_btn("Carregar selecao", self._pt_load))
        r1.addWidget(_btn("Excluir", self._pt_del, "danger"))
        r1.addWidget(_btn("Zoom", self._pt_zoom))
        lay.addLayout(r1)
        r2 = QHBoxLayout()
        self.pt_order = QComboBox()
        self.pt_order.addItems(list(importers.ORDERS))
        self.pt_delim = QComboBox()
        self.pt_delim.addItems([",", ";", " ", "TAB"])
        r2.addWidget(self.pt_order)
        r2.addWidget(self.pt_delim)
        r2.addWidget(_btn("Importar caderneta", self._pt_import))
        r2.addWidget(_btn("Exportar pontos", self._pt_export))
        lay.addLayout(r2)
        self.pt_info = _lb("")
        lay.addWidget(self.pt_info)
        return w

    def _delim(self):
        d = self.pt_delim.currentText()
        return chr(9) if d == "TAB" else d

    def refresh_points(self):
        q = self.pt_search.text().strip().upper()
        pts = self.model.point_list()
        if q:
            pts = [p for p in pts if q in p.name.upper() or q in p.code.upper()]
        key = self.pt_sort.currentText()
        if key == "E":
            pts.sort(key=lambda p: p.x)
        elif key == "N":
            pts.sort(key=lambda p: p.y)
        elif key == "Z":
            pts.sort(key=lambda p: p.z)
        elif key == "Codigo":
            pts.sort(key=lambda p: (p.code, p.name))
        _fill(self.pt_table, [(p.name, f"{p.x:.3f}", f"{p.y:.3f}", f"{p.z:.3f}", p.code)
                              for p in pts])
        self.pt_info.setText(str(len(self.model.survey_points)) + " pontos topograficos")

    def _pt_name_sel(self):
        r = self.pt_table.currentRow()
        if r < 0:
            return None
        it = self.pt_table.item(r, 0)
        return it.text() if it else None

    def _pt_add(self):
        self.commands.push_undo()
        name = self.pt_name.text().strip() or self.model.next_point_name()
        self.model.add_survey_point(name, self.pt_e.value(), self.pt_n.value(),
                                    self.pt_z.value(), self.pt_code.text().strip())
        self._sync()
        self.refresh_points()
        self._log("Ponto " + name + " gravado.")

    def _pt_load(self):
        n = self._pt_name_sel()
        p = self.model.survey_points.get(n) if n else None
        if p is None:
            return
        self.pt_name.setText(p.name)
        self.pt_e.setValue(p.x)
        self.pt_n.setValue(p.y)
        self.pt_z.setValue(p.z)
        self.pt_code.setText(p.code)

    def _pt_del(self):
        n = self._pt_name_sel()
        if not n:
            return
        self.commands.push_undo()
        if not self.model.remove_survey_point(n):
            self.commands.pop_undo()
            return
        self._sync()
        self.refresh_points()

    def _pt_zoom(self):
        n = self._pt_name_sel()
        p = self.model.survey_points.get(n) if n else None
        if p is None:
            return
        s = max(10.0, self.model.text_height * 6.0)
        self.viewport.zoom_window(QRectF(p.x - s, p.y - s, 2 * s, 2 * s))

    def _pt_import(self):
        path, _ = QFileDialog.getOpenFileName(self, "VitaCAD - Importar caderneta", "",
                                              "Pontos (*.csv *.txt *.gsi *.dat);;Todos (*.*)")
        if not path:
            return
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        fmt = importers.detect_format(text, path)
        if fmt == "GSI":
            rows, errs = importers.parse_gsi(text)
        else:
            rows, errs = importers.parse_points(text, self.pt_order.currentText(), self._delim())
        if not rows:
            self._log("Importacao: nenhum ponto valido (" + str(len(errs)) + " linhas ignoradas).")
            return
        self.commands.push_undo()
        n = self.model.import_points(rows)
        self._sync()
        self.refresh_points()
        self.viewport.zoom_extents()
        self._log("Importados " + str(n) + " pontos (" + fmt + "); "
                  + str(len(errs)) + " linhas ignoradas.")

    def _pt_export(self):
        path, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Exportar pontos",
                                              "pontos.csv", "CSV (*.csv);;Texto (*.txt)")
        if not path:
            return
        txt = importers.export_points(self.model.point_list(),
                                      self.pt_order.currentText(), self._delim())
        reports.save_text(path, txt)
        self._log("Pontos exportados: " + path)

    # ------------------------------------------------------- 2. POLIGONAL
    def _tab_traverse(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(_lb("POLIGONAL / CAMINHAMENTO", "h1"))
        f = QFormLayout()
        self.tv_mode = QComboBox()
        self.tv_mode.addItems(["Angulos + distancias", "Coordenadas de pontos"])
        self.tv_e = _sp(0.0)
        self.tv_n = _sp(0.0)
        self.tv_z = _sp(0.0)
        self.tv_az = _sp(0.0, 0.0, 360.0, 1.0, 6)
        self.tv_closed = QCheckBox("Fechada no ponto de partida")
        self.tv_closed.setChecked(True)
        self.tv_names = QLineEdit()
        self.tv_names.setPlaceholderText("P1,P2,P3 (modo coordenadas)")
        f.addRow(_lb("Modo"), self.tv_mode)
        f.addRow(_lb("E estacao"), self.tv_e)
        f.addRow(_lb("N estacao"), self.tv_n)
        f.addRow(_lb("Z estacao"), self.tv_z)
        f.addRow(_lb("Azimute inicial"), self.tv_az)
        f.addRow(self.tv_closed)
        f.addRow(_lb("Pontos"), self.tv_names)
        lay.addLayout(f)
        lay.addWidget(_lb("Lances: Nome ; Angulo horario (graus) ; Distancia ; dZ"))
        self.tv_legs = QTextEdit()
        self.tv_legs.setPlaceholderText("P1;0;52.340;0.12")
        self.tv_legs.setMaximumHeight(120)
        lay.addWidget(self.tv_legs)
        r = QHBoxLayout()
        r.addWidget(_btn("Calcular e compensar", self._tv_calc, "accent"))
        r.addWidget(_btn("Gerar pontos + poligonal", self._tv_apply))
        r.addWidget(_btn("Relatorio", self._tv_report))
        lay.addLayout(r)
        self.tv_out = _table(["PONTO", "E", "N", "Z"])
        lay.addWidget(self.tv_out, 1)
        self.tv_info = _lb("")
        lay.addWidget(self.tv_info)
        return _scroll(w)

    def _tv_calc(self):
        legs = []
        for ln in self.tv_legs.toPlainText().splitlines():
            s = ln.strip()
            if not s:
                continue
            parts = [p.strip() for p in s.replace(",", ";").split(";")]
            if len(parts) < 3:
                continue
            try:
                legs.append(survey.Leg(parts[0], float(parts[1]), float(parts[2]),
                                       float(parts[3]) if len(parts) > 3 else 0.0))
            except ValueError:
                continue
        if self.tv_mode.currentIndex() == 1:
            names = [n.strip() for n in self.tv_names.text().split(",") if n.strip()]
            pts = [self.model.survey_points[n] for n in names if n in self.model.survey_points]
            if len(pts) < 2:
                self._log("Informe ao menos 2 pontos existentes.")
                return
            close = (pts[0].x, pts[0].y) if self.tv_closed.isChecked() else None
            res = survey.traverse_from_coords([p.name for p in pts],
                                              [(p.x, p.y, p.z) for p in pts], close)
        else:
            if not legs:
                self._log("Informe os lances da poligonal.")
                return
            res = survey.traverse_angles((self.tv_e.value(), self.tv_n.value(), self.tv_z.value()),
                                         self.tv_az.value(), legs,
                                         closed=self.tv_closed.isChecked())
        self._last_traverse = res
        _fill(self.tv_out, [(nm, f"{x:.3f}", f"{y:.3f}", f"{z:.3f}")
                            for nm, x, y, z in res.adjusted])
        r = res.report()
        self.tv_info.setText("Perim " + f"{r['perimetro']:.3f}" + " m | erro "
                             + f"{r['erro_linear']:.4f}" + " m | 1/"
                             + (f"{r['precisao_1_N']:.0f}" if r["precisao_1_N"] else "inf"))

    def _tv_apply(self):
        if self._last_traverse is None:
            self._tv_calc()
        if self._last_traverse is None:
            return
        self.commands.push_undo()
        ids = []
        xy = []
        for nm, x, y, z in self._last_traverse.adjusted:
            self.model.add_survey_point(nm, x, y, z, "POLIG")
            ids.extend(self.model.survey_points[nm].ids)
            xy.append((x, y))
        ids.append(self.model.draw_polyline_on("TOPO_POLIGONAL", xy,
                                               closed=self.tv_closed.isChecked()))
        self.model.traverses.append(self._last_traverse.report())
        self._sync(ids)
        self.refresh_points()
        self._log("Poligonal materializada: " + str(len(xy)) + " vertices.")

    def _tv_report(self):
        if self._last_traverse is None:
            return
        self.report_ready.emit(reports.traverse_report(self._last_traverse))
        self.show_tab(8)

    # ------------------------------------------------------ 3. NIVELAMENTO
    def _tab_level(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(_lb("NIVELAMENTO GEOMETRICO", "h1"))
        f = QFormLayout()
        self.lv_z0 = _sp(100.0)
        self.lv_close = _sp(100.0)
        self.lv_use_close = QCheckBox("Usar cota de fechamento conhecida")
        f.addRow(_lb("Cota inicial (RN)"), self.lv_z0)
        f.addRow(self.lv_use_close)
        f.addRow(_lb("Cota fechamento"), self.lv_close)
        lay.addLayout(f)
        lay.addWidget(_lb("Leituras: Ponto ; RE ; INT ; VANTE  (vazio = nao usado)"))
        self.lv_txt = QTextEdit()
        self.lv_txt.setPlaceholderText("RN1;1.532;;\nP1;;1.204;\nP2;;;0.987")
        self.lv_txt.setMaximumHeight(140)
        lay.addWidget(self.lv_txt)
        r = QHBoxLayout()
        r.addWidget(_btn("Calcular / compensar", self._lv_calc, "accent"))
        r.addWidget(_btn("Atualizar cotas dos pontos", self._lv_apply))
        r.addWidget(_btn("Relatorio", self._lv_report))
        lay.addLayout(r)
        self.lv_out = _table(["PONTO", "ALTITUDE", "AI", "TIPO", "AJUSTADA"])
        lay.addWidget(self.lv_out, 1)
        self.lv_info = _lb("")
        lay.addWidget(self.lv_info)
        return _scroll(w)

    def _lv_calc(self):
        sights = []
        for ln in self.lv_txt.toPlainText().splitlines():
            s = ln.strip()
            if not s:
                continue
            parts = [p.strip() for p in s.replace(",", ";").split(";")]
            if not parts or not parts[0]:
                continue

            def val(i):
                if i >= len(parts) or not parts[i]:
                    return None
                try:
                    return float(parts[i])
                except ValueError:
                    return None

            sights.append(survey.Sight(parts[0], val(1), val(2), val(3)))
        if not sights:
            self._log("Informe as leituras de nivelamento.")
            return
        close = self.lv_close.value() if self.lv_use_close.isChecked() else None
        res = survey.level_run(self.lv_z0.value(), sights, close)
        self._last_level = res
        adj = {r[0]: r[1] for r in res.adjusted}
        _fill(self.lv_out, [(nm, f"{z:.4f}", f"{hi:.4f}", kind, f"{adj.get(nm, z):.4f}")
                            for nm, z, hi, kind, _read in res.rows])
        self.lv_info.setText("Erro de fechamento: " + f"{res.error:.4f}" + " m")

    def _lv_apply(self):
        if self._last_level is None:
            self._lv_calc()
        if self._last_level is None:
            return
        self.commands.push_undo()
        ids = []
        for nm, z, _hi, _kind, _r in self._last_level.adjusted:
            p = self.model.survey_points.get(nm)
            if p is not None:
                self.model.move_survey_point(nm, p.x, p.y, z)
                ids.extend(self.model.survey_points[nm].ids)
            else:
                self._log("Ponto " + nm + " nao existe no desenho (cota nao aplicada).")
        self.model.level_runs.append(self._last_level.report())
        self._sync(ids)
        self.refresh_points()

    def _lv_report(self):
        if self._last_level is None:
            return
        self.report_ready.emit(reports.level_report(self._last_level))
        self.show_tab(8)

    # ------------------------------------------------------------ 4. AREAS
    def _tab_area(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(_lb("AREA / PERIMETRO / DIVISAO DE GLEBA", "h1"))
        r0 = QHBoxLayout()
        r0.addWidget(_btn("Ler poligono selecionado", self._ar_read, "accent"))
        r0.addWidget(_btn("Relatorio de area", self._ar_report))
        lay.addLayout(r0)
        self.ar_info = _lb("Nenhum poligono carregado")
        lay.addWidget(self.ar_info)
        lay.addWidget(_lb("DIVISAO", "h1"))
        f = QFormLayout()
        self.ar_target = _sp(1000.0, 0.0001, 1e12, 10.0)
        self.ar_mode = QComboBox()
        self.ar_mode.addItems(["Paralela ao lado", "Por direcao da linha", "Passando por ponto"])
        self.ar_side = _sp(0, 0, 10000, 1, 0)
        self.ar_dir = _sp(0.0, 0.0, 360.0, 5.0, 4)
        self.ar_px = _sp(0.0)
        self.ar_py = _sp(0.0)
        f.addRow(_lb("Area alvo (m2)"), self.ar_target)
        f.addRow(_lb("Criterio"), self.ar_mode)
        f.addRow(_lb("Indice do lado"), self.ar_side)
        f.addRow(_lb("Direcao (graus)"), self.ar_dir)
        f.addRow(_lb("Ponto E"), self.ar_px)
        f.addRow(_lb("Ponto N"), self.ar_py)
        lay.addLayout(f)
        lay.addWidget(_btn("Dividir e desenhar", self._ar_divide))
        self.ar_out = QTextEdit()
        self.ar_out.setReadOnly(True)
        lay.addWidget(self.ar_out, 1)
        return _scroll(w)

    def _ar_read(self):
        pts, eid = self._selected_polygon()
        if pts is None:
            self._log("Selecione uma polilinha fechada ou hachura no desenho.")
            return
        self._last_poly = pts
        a = abs(area_gauss(pts))
        c = centroid(pts)
        self.ar_info.setText(str(len(pts)) + " vertices | area " + f"{a:.3f}"
                             + " m2 (" + f"{a / 10000.0:.6f}" + " ha) | perim "
                             + f"{perimeter(pts, True):.3f}" + " m | centroide "
                             + f"{c[0]:.2f},{c[1]:.2f}")
        self.ar_target.setValue(max(0.0001, a / 2.0))
        self.ar_px.setValue(c[0])
        self.ar_py.setValue(c[1])

    def _ar_report(self):
        if self._last_poly is None:
            self._ar_read()
        if self._last_poly is None:
            return
        self.report_ready.emit(reports.area_report(self._last_poly))
        self.show_tab(8)

    def _ar_divide(self):
        if self._last_poly is None:
            self._ar_read()
        if self._last_poly is None:
            return
        pts = self._last_poly
        target = self.ar_target.value()
        m = self.ar_mode.currentIndex()
        if m == 0:
            pa, pb, seg = divide_parallel_to_side(pts, target, int(self.ar_side.value()))
        elif m == 1:
            pa, pb, seg = divide_by_direction(pts, target, self.ar_dir.value())
        else:
            pa, pb, seg = divide_through_point(pts, target, (self.ar_px.value(), self.ar_py.value()))
        self.commands.push_undo()
        ids = []
        if len(pa) >= 3:
            ids.append(self.model.draw_polyline_on("TOPO_DIVISAO", pa, True))
        if len(pb) >= 3:
            ids.append(self.model.draw_polyline_on("TOPO_DIVISAO", pb, True))
        if seg:
            ids.append(self.model.draw_polyline_on("TOPO_EIXO", [seg[0], seg[1]], False))
        rep = reports.division_report(pa, pb, seg, target)
        self.model.divisions.append(rep)
        self.ar_out.setPlainText(rep)
        self._sync(ids)
        self._log("Divisao: A=" + f"{abs(area_gauss(pa)):.3f}"
                  + " m2  B=" + f"{abs(area_gauss(pb)):.3f}" + " m2")

    # -------------------------------------------------------- 5. SUPERFICIE
    def _tab_surface(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(_lb("MDT / CURVAS / PERFIL / SECAO / VOLUME", "h1"))
        f = QFormLayout()
        self.sf_interval = _sp(1.0, 0.01, 1000.0, 0.5, 2)
        self.sf_index = _sp(5, 0, 20, 1, 0)
        self.sf_step = _sp(10.0, 0.1, 500.0, 1.0, 2)
        self.sf_width = _sp(20.0, 1.0, 500.0, 1.0, 2)
        self.sf_plat = _sp(100.0)
        self.sf_vscale = _sp(10.0, 0.1, 200.0, 1.0, 1)
        f.addRow(_lb("Equidistancia (m)"), self.sf_interval)
        f.addRow(_lb("Mestra a cada"), self.sf_index)
        f.addRow(_lb("Passo perfil/celula"), self.sf_step)
        f.addRow(_lb("Meia-largura secao"), self.sf_width)
        f.addRow(_lb("Cota plataforma"), self.sf_plat)
        f.addRow(_lb("Exagero vertical"), self.sf_vscale)
        lay.addLayout(f)
        r1 = QHBoxLayout()
        r1.addWidget(_btn("Gerar MDT dos pontos", self._sf_tin, "accent"))
        r1.addWidget(_btn("Curvas de nivel", self._sf_contours))
        lay.addLayout(r1)
        r2 = QHBoxLayout()
        r2.addWidget(_btn("Perfil do eixo selecionado", self._sf_profile))
        r2.addWidget(_btn("Secoes no eixo", self._sf_sections))
        lay.addLayout(r2)
        r3 = QHBoxLayout()
        r3.addWidget(_btn("Volume plataforma (poligono sel.)", self._sf_vol_platform))
        r3.addWidget(_btn("Volume por secoes", self._sf_vol_sections))
        lay.addLayout(r3)
        self.sf_out = QTextEdit()
        self.sf_out.setReadOnly(True)
        lay.addWidget(self.sf_out, 1)
        self._sections_cache = []
        return _scroll(w)

    def _sf_tin(self):
        tin = self.model.build_surface("MDT")
        if tin is None:
            self._log("MDT requer ao menos 3 pontos topograficos com Z.")
            return None
        self.sf_out.setPlainText("MDT gerado: " + str(len(tin.pts)) + " pontos, "
                                 + str(len(tin.tris)) + " triangulos.")
        self._log("MDT: " + str(len(tin.tris)) + " triangulos.")
        return tin

    def _get_tin(self):
        tin = self.model.get_tin("MDT")
        return tin if tin is not None else self._sf_tin()

    def _sf_contours(self):
        tin = self._get_tin()
        if tin is None:
            return
        levels = terrain.contours(tin, self.sf_interval.value())
        if not levels:
            self._log("Nenhuma curva gerada (verifique equidistancia e cotas).")
            return
        self.commands.push_undo()
        ids = self.model.draw_contours(levels, int(self.sf_index.value()))
        self._sync(ids)
        n = sum(len(pl) for _lv, pl in levels)
        self.sf_out.setPlainText("Curvas: " + str(len(levels)) + " niveis, "
                                 + str(n) + " polilinhas, " + str(len(ids)) + " entidades.")
        self._log("Curvas de nivel: " + str(n) + " polilinhas.")

    def _sf_profile(self):
        tin = self._get_tin()
        path, _eid = self._selected_polygon()
        if tin is None or path is None:
            self._log("Selecione uma polilinha (eixo) e gere o MDT.")
            return
        rows = terrain.profile(tin, path, self.sf_step.value())
        if not rows:
            self._log("Perfil fora do MDT.")
            return
        self.commands.push_undo()
        b = tin.bounds()
        origin = (b[0], b[1] - max(30.0, self.model.text_height * 6.0))
        ids = self.model.draw_profile(rows, origin, 1.0, self.sf_vscale.value())
        self.model.alignments["PERFIL"] = path
        self._sync(ids)
        txt = ["Estaca,Dist,X,Y,Z"]
        for st, d, x, y, z in rows:
            txt.append(f"{st:.2f},{d:.2f},{x:.3f},{y:.3f},{z:.3f}")
        self.sf_out.setPlainText(chr(10).join(txt))

    def _sf_sections(self):
        tin = self._get_tin()
        path, _eid = self._selected_polygon()
        if tin is None or path is None:
            self._log("Selecione o eixo e gere o MDT.")
            return
        step = self.sf_step.value()
        width = self.sf_width.value()
        self._sections_cache = []
        ids = []
        self.commands.push_undo()
        b = tin.bounds()
        base_y = b[1] - max(40.0, self.model.text_height * 8.0)
        acc = 0.0
        k = 0
        for i in range(len(path) - 1):
            a, bb = path[i], path[i + 1]
            L = math.hypot(bb[0] - a[0], bb[1] - a[1])
            if L < 1e-9:
                continue
            az = math.degrees(math.atan2(bb[1] - a[1], bb[0] - a[0]))
            n = max(1, int(L / step))
            for j in range(n + 1):
                f = j / n
                cx, cy = a[0] + f * (bb[0] - a[0]), a[1] + f * (bb[1] - a[1])
                samples = terrain.cross_section(tin, (cx, cy), az, width, max(0.5, width / 10.0))
                if len(samples) < 2:
                    continue
                st = acc + f * L
                cut, fill = terrain.section_areas(samples, self.sf_plat.value())
                self._sections_cache.append((st, cut, fill))
                origin = (b[0] + k * (2.4 * width), base_y)
                ids.extend(self.model.draw_section(samples, self.sf_plat.value(), origin,
                                                   self.sf_vscale.value(),
                                                   "EST " + f"{st:.1f}"))
                k += 1
            acc += L
        self._sync(ids)
        txt = ["Estaca,Corte_m2,Aterro_m2"]
        for st, c, fl in self._sections_cache:
            txt.append(f"{st:.2f},{c:.3f},{fl:.3f}")
        self.sf_out.setPlainText(chr(10).join(txt))
        self._log("Secoes geradas: " + str(len(self._sections_cache)))

    def _sf_vol_platform(self):
        tin = self._get_tin()
        poly, _eid = self._selected_polygon()
        if tin is None or poly is None:
            self._log("Selecione o poligono da plataforma e gere o MDT.")
            return
        vol = terrain.volume_platform(tin, poly, self.sf_plat.value(), self.sf_step.value())
        self._last_volume = vol
        rep = reports.volume_report(vol, "VOLUME POR PLATAFORMA")
        self.sf_out.setPlainText(rep)
        self.report_ready.emit(rep)

    def _sf_vol_sections(self):
        if not self._sections_cache:
            self._sf_sections()
        if len(self._sections_cache) < 2:
            self._log("Gere ao menos 2 secoes.")
            return
        vol = terrain.volume_sections(self._sections_cache)
        self._last_volume = vol
        rep = reports.volume_report(vol, "VOLUME POR SECOES")
        self.sf_out.setPlainText(rep)
        self.report_ready.emit(rep)

    # ----------------------------------------------------------- 6. CURVAS
    def _tab_curves(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(_lb("CURVA HORIZONTAL CIRCULAR", "h1"))
        f = QFormLayout()
        self.ch_delta = _sp(45.0, 0.001, 359.0, 5.0, 4)
        self.ch_r = _sp(200.0, 0.1, 1e6, 10.0)
        self.ch_pi = _sp(1000.0, 0.0, 1e9, 20.0)
        self.ch_chord = _sp(20.0, 1.0, 100.0, 5.0)
        f.addRow(_lb("Delta (graus)"), self.ch_delta)
        f.addRow(_lb("Raio (m)"), self.ch_r)
        f.addRow(_lb("Estaca PI"), self.ch_pi)
        f.addRow(_lb("Corda (m)"), self.ch_chord)
        lay.addLayout(f)
        lay.addWidget(_btn("Calcular curva horizontal", self._ch_calc, "accent"))
        self.ch_out = QTextEdit()
        self.ch_out.setReadOnly(True)
        self.ch_out.setMaximumHeight(150)
        lay.addWidget(self.ch_out)
        lay.addWidget(_lb("CURVA VERTICAL PARABOLICA", "h1"))
        f2 = QFormLayout()
        self.cv_pvi = _sp(1000.0, 0.0, 1e9, 20.0)
        self.cv_z = _sp(100.0)
        self.cv_g1 = _sp(-2.0, -30.0, 30.0, 0.5, 4)
        self.cv_g2 = _sp(3.0, -30.0, 30.0, 0.5, 4)
        self.cv_l = _sp(200.0, 1.0, 1e5, 20.0)
        self.cv_step = _sp(20.0, 1.0, 200.0, 5.0)
        f2.addRow(_lb("Estaca PVI"), self.cv_pvi)
        f2.addRow(_lb("Cota PVI"), self.cv_z)
        f2.addRow(_lb("Rampa g1 (%)"), self.cv_g1)
        f2.addRow(_lb("Rampa g2 (%)"), self.cv_g2)
        f2.addRow(_lb("Comprimento L"), self.cv_l)
        f2.addRow(_lb("Passo tabela"), self.cv_step)
        lay.addLayout(f2)
        r = QHBoxLayout()
        r.addWidget(_btn("Calcular curva vertical", self._cv_calc, "accent"))
        r.addWidget(_btn("Desenhar greide", self._cv_draw))
        lay.addLayout(r)
        self.cv_out = QTextEdit()
        self.cv_out.setReadOnly(True)
        lay.addWidget(self.cv_out, 1)
        self._last_vc = None
        return _scroll(w)

    def _ch_calc(self):
        c = roadway.circular_curve(self.ch_delta.value(), self.ch_r.value())
        if c is None:
            self._log("Curva horizontal invalida.")
            return
        st = roadway.curve_stations(self.ch_pi.value(), c)
        lines = ["CURVA HORIZONTAL CIRCULAR",
                 "Delta = " + survey.dms(c["delta"]),
                 "R = " + f"{c['R']:.3f}" + " m",
                 "T = " + f"{c['T']:.3f}" + " m",
                 "L = " + f"{c['L']:.3f}" + " m",
                 "E = " + f"{c['E']:.3f}" + " m",
                 "M = " + f"{c['M']:.3f}" + " m",
                 "Grau (corda 20 m) = " + survey.dms(c["G20"]),
                 "PC = " + f"{st['PC']:.3f}",
                 "PI = " + f"{st['PI']:.3f}",
                 "PT = " + f"{st['PT']:.3f}", "",
                 "Estaca,Corda,Deflexao"]
        for s, chord, defl in roadway.deflection_table(c, self.ch_chord.value()):
            lines.append(f"{st['PC'] + s:.3f},{chord:.3f},{survey.dms(defl)}")
        self.ch_out.setPlainText(chr(10).join(lines))
        self.report_ready.emit(chr(10).join(lines))

    def _cv_calc(self):
        vc = roadway.vertical_curve(self.cv_pvi.value(), self.cv_z.value(),
                                    self.cv_g1.value(), self.cv_g2.value(), self.cv_l.value())
        if vc is None:
            self._log("Curva vertical invalida.")
            return
        self._last_vc = vc
        rows = roadway.vertical_table(vc, self.cv_step.value())
        lines = ["CURVA VERTICAL PARABOLICA",
                 "PVC = " + f"{vc['PVC']:.3f}",
                 "PVI = " + f"{vc['PVI']:.3f}" + "  cota " + f"{self.cv_z.value():.3f}",
                 "PVT = " + f"{vc['PVT']:.3f}",
                 "L = " + f"{vc['L']:.3f}" + " m",
                 "A = " + f"{vc['A']:.4f}" + " %"]
        if vc["extremo"]:
            ex = vc["extremo"]
            lines.append("Ponto " + ex["tipo"] + ": estaca " + f"{ex['estaca']:.3f}"
                         + "  cota " + f"{ex['cota']:.3f}")
        lines.append("")
        lines.append("Estaca,Cota")
        for st, z in rows:
            lines.append(f"{st:.3f},{z:.4f}")
        self.cv_out.setPlainText(chr(10).join(lines))
        self.report_ready.emit(chr(10).join(lines))

    def _cv_draw(self):
        if self._last_vc is None:
            self._cv_calc()
        if self._last_vc is None:
            return
        rows = roadway.vertical_table(self._last_vc, self.cv_step.value())
        b = self.model.bounds()
        ox = b[0] if b else 0.0
        oy = (b[1] - 80.0) if b else 0.0
        self.commands.push_undo()
        pts = [(ox + st - self._last_vc["PVC"], oy + z * 1.0) for st, z in rows]
        ids = [self.model.draw_polyline_on("TOPO_PERFIL", pts, False)]
        self._sync(ids)
        self._log("Greide desenhado (" + str(len(pts)) + " vertices).")

    # ------------------------------------------------------- 7. COORDENADAS
    def _tab_coords(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(_lb("GEODESICAS <-> UTM", "h1"))
        f = QFormLayout()
        self.co_lat = _sp(-23.55, -90.0, 90.0, 0.1, 8)
        self.co_lon = _sp(-46.63, -180.0, 180.0, 0.1, 8)
        self.co_e = _sp(334000.0)
        self.co_n = _sp(7395000.0)
        self.co_zone = _sp(23, 1, 60, 1, 0)
        self.co_datum = QComboBox()
        self.co_datum.addItems(list(coordsys.DATUMS))
        self.co_south = QCheckBox("Hemisferio Sul")
        self.co_south.setChecked(True)
        f.addRow(_lb("Latitude"), self.co_lat)
        f.addRow(_lb("Longitude"), self.co_lon)
        f.addRow(_lb("UTM E"), self.co_e)
        f.addRow(_lb("UTM N"), self.co_n)
        f.addRow(_lb("Fuso"), self.co_zone)
        f.addRow(_lb("Datum"), self.co_datum)
        f.addRow(self.co_south)
        lay.addLayout(f)
        r = QHBoxLayout()
        r.addWidget(_btn("Geo -> UTM", self._co_fwd, "accent"))
        r.addWidget(_btn("UTM -> Geo", self._co_inv))
        lay.addLayout(r)
        self.co_out = _lb("")
        lay.addWidget(self.co_out)
        lay.addWidget(_lb("HELMERT 2D (4 parametros)", "h1"))
        lay.addWidget(_lb("Pares: E_orig ; N_orig ; E_dest ; N_dest"))
        self.hm_txt = QTextEdit()
        self.hm_txt.setMaximumHeight(120)
        self.hm_txt.setPlaceholderText("0;0;100;100\n10;0;110;100")
        lay.addWidget(self.hm_txt)
        r2 = QHBoxLayout()
        r2.addWidget(_btn("Calcular parametros", self._hm_calc, "accent"))
        r2.addWidget(_btn("Aplicar a todos os pontos", self._hm_apply))
        lay.addLayout(r2)
        self.hm_out = QTextEdit()
        self.hm_out.setReadOnly(True)
        lay.addWidget(self.hm_out, 1)
        self._hm_par = None
        return _scroll(w)

    def _co_fwd(self):
        e, n, z = coordsys.latlon_to_utm(self.co_lat.value(), self.co_lon.value(),
                                        int(self.co_zone.value()), self.co_south.isChecked(),
                                        self.co_datum.currentText())
        self.co_e.setValue(e)
        self.co_n.setValue(n)
        self.co_out.setText("E=" + f"{e:.3f}" + "  N=" + f"{n:.3f}" + "  fuso " + str(z))

    def _co_inv(self):
        lat, lon = coordsys.utm_to_latlon(self.co_e.value(), self.co_n.value(),
                                         int(self.co_zone.value()), self.co_south.isChecked(),
                                         self.co_datum.currentText())
        self.co_lat.setValue(lat)
        self.co_lon.setValue(lon)
        self.co_out.setText("Lat=" + f"{lat:.8f}" + "  Lon=" + f"{lon:.8f}")

    def _hm_calc(self):
        src, dst = [], []
        for ln in self.hm_txt.toPlainText().splitlines():
            parts = [p.strip() for p in ln.strip().replace(",", ";").split(";")]
            if len(parts) < 4:
                continue
            try:
                v = [float(x) for x in parts[:4]]
            except ValueError:
                continue
            src.append((v[0], v[1]))
            dst.append((v[2], v[3]))
        par = coordsys.helmert2d(src, dst)
        if par is None:
            self._log("Helmert requer ao menos 2 pares homologos.")
            return
        self._hm_par = par
        self.hm_out.setPlainText("a=" + f"{par['a']:.9f}" + chr(10)
                                 + "b=" + f"{par['b']:.9f}" + chr(10)
                                 + "tx=" + f"{par['tx']:.4f}" + chr(10)
                                 + "ty=" + f"{par['ty']:.4f}" + chr(10)
                                 + "escala=" + f"{par['escala']:.9f}" + chr(10)
                                 + "rotacao=" + survey.dms(par["rotacao_deg"]) + chr(10)
                                 + "RMS=" + f"{par['rms']:.4f}" + " m")

    def _hm_apply(self):
        if self._hm_par is None:
            self._hm_calc()
        if self._hm_par is None or not self.model.survey_points:
            return
        self.commands.push_undo()
        names = [p.name for p in self.model.point_list()]
        src = [(self.model.survey_points[n].x, self.model.survey_points[n].y) for n in names]
        out = coordsys.apply_helmert(src, self._hm_par)
        for n, (x, y) in zip(names, out):
            p = self.model.survey_points[n]
            self.model.move_survey_point(n, x, y, p.z)
        self._sync()
        self.refresh_points()
        self.viewport.zoom_extents()
        self._log("Helmert aplicado a " + str(len(names)) + " pontos.")

    # ----------------------------------------------------- 8. QUANTITATIVOS
    def _tab_takeoff(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(_lb("QUANTITATIVOS POR CAMADA", "h1"))
        r = QHBoxLayout()
        r.addWidget(_btn("Recalcular", self._tk_calc, "accent"))
        r.addWidget(_btn("Exportar CSV", self._tk_export))
        r.addWidget(_btn("Enviar ao relatorio", self._tk_report))
        lay.addLayout(r)
        self.tk_table = _table(["CAMADA", "ENTID", "COMPR (m)", "AREA (m2)",
                                "LIN", "POL", "CIR", "ARC", "TXT", "HAC", "COT", "BLC"])
        lay.addWidget(self.tk_table, 1)
        self.tk_info = _lb("")
        lay.addWidget(self.tk_info)
        self._tk_data = None
        return w

    def _tk_calc(self):
        t = quantities.takeoff(self.model)
        self._tk_data = t
        rows = []
        for k in sorted(t["por_camada"]):
            r = t["por_camada"][k]
            rows.append((k, r["entidades"], f"{r['comprimento']:.3f}", f"{r['area']:.3f}",
                         r["linhas"], r["polilinhas"], r["circulos"], r["arcos"],
                         r["textos"], r["hachuras"], r["cotas"], r["blocos"]))
        _fill(self.tk_table, rows)
        tt = t["total"]
        self.tk_info.setText("TOTAL: " + str(tt["entidades"]) + " entidades | "
                             + f"{tt['comprimento']:.3f}" + " m | "
                             + f"{tt['area']:.3f}" + " m2 ("
                             + f"{tt['area'] / 10000.0:.6f}" + " ha)")

    def _tk_export(self):
        if self._tk_data is None:
            self._tk_calc()
        path, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Quantitativos",
                                              "quantitativos.csv", "CSV (*.csv)")
        if path:
            reports.save_text(path, reports.takeoff_report(self._tk_data))
            self._log("Quantitativos exportados: " + path)

    def _tk_report(self):
        if self._tk_data is None:
            self._tk_calc()
        self.report_ready.emit(reports.takeoff_report(self._tk_data))
        self.show_tab(8)

    # -------------------------------------------------------- 9. RELATORIOS
    def _tab_reports(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(_lb("RELATORIOS / MEMORIAL / QUADRO", "h1"))
        r = QHBoxLayout()
        r.addWidget(_btn("Memorial descritivo", self._rp_memorial, "accent"))
        r.addWidget(_btn("Quadro de coordenadas", self._rp_quadro))
        lay.addLayout(r)
        r2 = QHBoxLayout()
        r2.addWidget(_btn("Salvar TXT", self._rp_txt))
        r2.addWidget(_btn("Salvar HTML", self._rp_html))
        lay.addLayout(r2)
        self.rp_out = QTextEdit()
        lay.addWidget(self.rp_out, 1)
        self.report_ready.connect(self.rp_out.setPlainText)
        return w

    def _rp_memorial(self):
        pts, _eid = self._selected_polygon()
        if pts is None:
            names = [p.name for p in self.model.point_list()]
            objs = [self.model.survey_points[n] for n in names]
        else:
            objs = []
            for i, xy in enumerate(pts):
                best, bd = None, 1e-6
                for p in self.model.survey_points.values():
                    d = math.hypot(p.x - xy[0], p.y - xy[1])
                    if d < bd:
                        best, bd = p, d
                objs.append(best or type("V", (), {"name": "V" + str(i + 1),
                                                   "x": xy[0], "y": xy[1], "z": 0.0})())
        if len(objs) < 3:
            self._log("Memorial requer poligono selecionado ou 3+ pontos.")
            return
        self.rp_out.setPlainText(quantities.memorial(objs))

    def _rp_quadro(self):
        rows = quantities.coordinate_table(self.model.point_list())
        if not rows:
            self._log("Nenhum ponto topografico cadastrado.")
            return
        self.rp_out.setPlainText(reports.coordinate_report(rows))

    def _rp_txt(self):
        path, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Relatorio",
                                              "relatorio.txt", "Texto (*.txt);;CSV (*.csv)")
        if path:
            reports.save_text(path, self.rp_out.toPlainText())
            self._log("Relatorio salvo: " + path)

    def _rp_html(self):
        path, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Relatorio HTML",
                                              "relatorio.html", "HTML (*.html)")
        if path:
            reports.save_text(path, reports.to_html(self.rp_out.toPlainText()))
            self._log("Relatorio HTML salvo: " + path)
