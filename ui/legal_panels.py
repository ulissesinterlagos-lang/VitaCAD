"""VitaCAD LEGAL - painel Metrica DIMENSOR: restituicao/LerMemo, fechamento,
sobreposicao, desmembramento, SIG cartorial, locacao/geodesia, relatorios."""
from __future__ import annotations

import math

from PySide6.QtCore import QSignalBlocker, Qt, Signal
from PySide6.QtGui import QPdfWriter, QTextDocument
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDoubleSpinBox, QFileDialog,
                               QFormLayout, QFrame, QHBoxLayout, QHeaderView, QLabel,
                               QLineEdit, QPushButton, QScrollArea, QTabWidget,
                               QTableWidget, QTableWidgetItem, QTextEdit, QVBoxLayout,
                               QWidget)

from core import legal_io, legal_reports
from model import geodesy, memoparse, survey_legal, topology
from model.legal import (Element, TOL_PRESETS, az_to_rumo, azimuth, diagnose, dms,
                         restitute)
from model.registry import Parcel

TABS = ["Restituicao/LerMemo", "Fechamento", "Sobreposicao", "Desmembramento",
        "SIG Cartorial", "Locacao/Geodesia", "Relatorios"]


def _lb(t, obj="muted"):
    w = QLabel(t)
    w.setObjectName(obj)
    return w


def _sp(v=0.0, lo=-1e12, hi=1e12, step=1.0, dec=3):
    s = QDoubleSpinBox()
    s.setRange(lo, hi)
    s.setDecimals(dec)
    s.setSingleStep(step)
    s.setValue(float(v))
    s.setKeyboardTracking(False)
    return s


def _btn(t, slot, obj=""):
    b = QPushButton(t)
    if obj:
        b.setObjectName(obj)
    b.clicked.connect(lambda _=False: slot())
    return b


def _scroll(w):
    a = QScrollArea()
    a.setWidgetResizable(True)
    a.setFrameShape(QFrame.Shape.NoFrame)
    a.setWidget(w)
    return a


def _tab(headers):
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


class LegalPanel(QWidget):
    changed = Signal()
    report_ready = Signal(str)

    def __init__(self, model, adapter, commands, viewport, parent=None):
        super().__init__(parent)
        self.model, self.adapter = model, adapter
        self.commands, self.viewport = commands, viewport
        self._res = None
        self._diag = None
        self._start = None
        self._elements = []
        self._ov_pairs = []
        self._gaps = None
        self._chk = None
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(6)
        root.addWidget(_lb("VITACAD LEGAL - ANALISE REGISTRAL", "h1"))
        self.tabs = QTabWidget()
        root.addWidget(self.tabs, 1)
        self.tabs.addTab(self._tab_memo(), TABS[0])
        self.tabs.addTab(self._tab_closure(), TABS[1])
        self.tabs.addTab(self._tab_overlap(), TABS[2])
        self.tabs.addTab(self._tab_subdiv(), TABS[3])
        self.tabs.addTab(self._tab_sig(), TABS[4])
        self.tabs.addTab(self._tab_geo(), TABS[5])
        self.tabs.addTab(self._tab_reports(), TABS[6])
        self.refresh_sig()

    # ------------------------------------------------------------- helpers
    def _sync(self, ids=None):
        if ids:
            for i in ids:
                self.adapter.add(i)
        else:
            self.adapter.rebuild()
        self.changed.emit()
        self.viewport.viewport().update()

    def _log(self, m):
        self.commands.cli.log(m)

    def _sel_poly(self):
        for eid in sorted(self.adapter.selected):
            e = self.model.entities.get(eid)
            if e is not None and e.kind in ("polyline", "hatch") and len(e.points) >= 3:
                return [(q[0], q[1]) for q in e.points]
        return None

    def show_tab(self, i):
        if 0 <= i < self.tabs.count():
            self.tabs.setCurrentIndex(i)

    def _emit(self, text):
        self.report_ready.emit(text)
        self.show_tab(6)

    # ---------------------------------------------------- 1. RESTITUICAO
    def _tab_memo(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(_lb("LERMEMO - MEMORIAL DESCRITIVO -> DESENHO", "h1"))
        r0 = QHBoxLayout()
        r0.addWidget(_btn("Abrir arquivo (TXT/RTF/DOC/DOCX)", self._memo_open))
        r0.addWidget(_btn("Interpretar texto", self._memo_parse, "accent"))
        lay.addLayout(r0)
        self.memo_txt = QTextEdit()
        self.memo_txt.setPlaceholderText(
            "Cole o memorial. Ex: ... coordenadas E=334000,000 N=7395000,000; "
            "dai com azimute de 45" + chr(176) + "30'20" + chr(34)
            + " e distancia de 120,50 m, confrontando com Joao; ...")
        lay.addWidget(self.memo_txt, 2)
        f = QFormLayout()
        self.mm_e = _sp(0.0)
        self.mm_n = _sp(0.0)
        self.mm_az = _sp(0.0, 0.0, 360.0, 1.0, 6)
        self.mm_sense = QComboBox()
        self.mm_sense.addItems(["CCW", "CW"])
        self.mm_closed = QCheckBox("Fechar no vertice inicial")
        self.mm_closed.setChecked(True)
        f.addRow(_lb("E inicial"), self.mm_e)
        f.addRow(_lb("N inicial"), self.mm_n)
        f.addRow(_lb("Azimute inicial"), self.mm_az)
        f.addRow(_lb("Sentido angulos internos"), self.mm_sense)
        f.addRow(self.mm_closed)
        lay.addLayout(f)
        lay.addWidget(_lb("OU sequencia manual: TIPO;ANGULO;DIST;QUAD/LADO  (AZ|RUMO|DEFL|INT|EXT|CURVA)"))
        self.mm_manual = QTextEdit()
        self.mm_manual.setMaximumHeight(90)
        self.mm_manual.setPlaceholderText("AZ;45 30 20;120.50\nRUMO;30 00 00;80.0;SE\nDEFL;12 00 00;60.0;D")
        lay.addWidget(self.mm_manual)
        r1 = QHBoxLayout()
        r1.addWidget(_btn("Restituir (calcular)", self._memo_calc, "accent"))
        r1.addWidget(_btn("Desenhar perimetro", self._memo_draw))
        r1.addWidget(_btn("Registrar no SIG", self._memo_register))
        lay.addLayout(r1)
        self.mm_elems = _tab(["#", "TIPO", "ANGULO", "DIST", "QUAD/LADO", "VERTICE", "CONFRONTANTE"])
        lay.addWidget(self.mm_elems, 2)
        self.mm_info = _lb("")
        lay.addWidget(self.mm_info)
        return _scroll(w)

    def _memo_open(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "VitaCAD - Abrir memorial", "",
            "Documentos (*.txt *.rtf *.doc *.docx);;Todos (*.*)")
        if not path:
            return
        try:
            self.memo_txt.setPlainText(legal_io.read_any_text(path))
            self._log("Memorial carregado: " + path)
        except Exception as exc:
            self._log("Falha ao ler memorial: " + str(exc))

    def _memo_parse(self):
        start, elements, info = memoparse.parse_memo(self.memo_txt.toPlainText())
        if start is not None:
            self.mm_e.setValue(start[0])
            self.mm_n.setValue(start[1])
        self._start = start
        self._elements = elements
        self._fill_elements(elements)
        self.mm_info.setText("LerMemo: " + str(info["tokens"]) + " tokens, "
                             + str(len(elements)) + " elementos, "
                             + str(info["curvas"]) + " curvas, "
                             + str(len(info["confrontantes"])) + " confrontantes")
        self._log(self.mm_info.text())
        for _aviso in info.get("avisos", []):
            self._log("LerMemo aviso: " + str(_aviso))
        if info.get("declaradas"):
            _ad = info.get("area_declarada")
            self._log("LerMemo: %d coordenadas declaradas conferidas; desvio max %.3f m (%s); area por az/dist %.2f m2%s" % (
                info["declaradas"], info["desvio_max_m"], info.get("desvio_vertice", "-"), info.get("area_restituida", 0.0),
                ("; area pelas coordenadas %.2f m2" % _ad) if _ad is not None else ""))

    def _fill_elements(self, elements):
        rows = []
        for i, e in enumerate(elements, start=1):
            ang = "-" if e.kind == "coord" else dms(e.angle)
            dist = "-" if e.kind == "coord" else format(e.dist, ".3f")
            if e.kind == "curve":
                ang = "R=" + format(e.radius, ".2f")
                dist = "L=" + format(e.develop, ".3f")
            rows.append((i, e.kind.upper(), ang, dist, e.quad or e.side,
                         e.vertex, e.confront))
        _fill(self.mm_elems, rows)

    def _manual_elements(self):
        out = []
        for ln in self.mm_manual.toPlainText().splitlines():
            s = ln.strip()
            if not s:
                continue
            p = [x.strip() for x in s.replace(",", ";").split(";")]
            kind = p[0].upper()
            from model.legal import num, parse_angle
            if kind.startswith("AZ"):
                out.append(Element("az", angle=parse_angle(p[1]) or 0.0, dist=num(p[2], 0.0) or 0.0))
            elif kind.startswith("RUMO"):
                out.append(Element("rumo", angle=parse_angle(p[1]) or 0.0,
                                   dist=num(p[2], 0.0) or 0.0, quad=(p[3] if len(p) > 3 else "NE")))
            elif kind.startswith("DEFL"):
                out.append(Element("defl", angle=parse_angle(p[1]) or 0.0,
                                   dist=num(p[2], 0.0) or 0.0, side=(p[3] if len(p) > 3 else "D")))
            elif kind.startswith("INT"):
                out.append(Element("int", angle=parse_angle(p[1]) or 0.0, dist=num(p[2], 0.0) or 0.0))
            elif kind.startswith("EXT"):
                out.append(Element("ext", angle=parse_angle(p[1]) or 0.0, dist=num(p[2], 0.0) or 0.0))
            elif kind.startswith("CURV"):
                out.append(Element("curve", radius=num(p[1], 0.0) or 0.0,
                                   develop=num(p[2], 0.0) or 0.0,
                                   side=(p[3] if len(p) > 3 else "D")))
        return out

    def _memo_calc(self):
        manual = self._manual_elements()
        elements = manual if manual else self._elements
        if not elements:
            self._memo_parse()
            elements = self._elements
        if not elements:
            self._log("Nenhum elemento reconhecido. Verifique o texto ou use entrada manual.")
            return
        start = (self.mm_e.value(), self.mm_n.value())
        res = restitute(start, elements, start_az=self.mm_az.value(),
                        sense=self.mm_sense.currentText(), closed=self.mm_closed.isChecked())
        self._res = res
        self._diag = diagnose(res, self.cl_preset.currentText())
        self.model.last_restitution = res
        self.model.last_diagnosis = self._diag
        self._fill_elements(elements)
        self._update_closure()
        self.mm_info.setText("Restituido: " + str(len(res.points)) + " vertices | perim "
                             + format(res.perimeter, ".3f") + " m | erro "
                             + format(res.linear_error, ".4f") + " m | "
                             + self._diag["veredicto"])
        self._log(self.mm_info.text())

    def _memo_draw(self):
        if self._res is None:
            self._memo_calc()
        if self._res is None:
            return
        self.commands.push_undo()
        pts = [(p[1], p[2]) for p in self._res.points]
        labels = [p[0] for p in self._res.points]
        ids = self.model.draw_perimeter(pts, labels=labels, layer="LEGAL_RESTITUICAO",
                                        closed=self.mm_closed.isChecked())
        for arc in self._res.arcs:
            ids.append(self.model.draw_arc_samples(arc))
        self._sync(ids)
        self.viewport.zoom_extents()
        self._log("Perimetro restituido desenhado (" + str(len(pts)) + " vertices).")

    def _memo_register(self):
        if self._res is None:
            self._memo_calc()
        if self._res is None:
            return
        pts = [(p[1], p[2]) for p in self._res.points]
        if self.mm_closed.isChecked() and len(pts) > 2:
            if math.hypot(pts[-1][0] - pts[0][0], pts[-1][1] - pts[0][1]) < 1e-6:
                pts = pts[:-1]
        conf = [lg.get("confront", "") for lg in self._res.legs]
        self.commands.push_undo()
        key, ids = self.model.register_polygon(pts, self.sg_mat.text() or "RESTITUIDO",
                                               confrontantes=conf,
                                               datum=self.sg_datum.currentText(),
                                               zone=int(self.sg_zone.value()))
        self._sync(ids)
        self.refresh_sig()
        self._log("Imovel registrado no SIG: " + key)

    # ---------------------------------------------------- 2. FECHAMENTO
    def _tab_closure(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(_lb("DIAGNOSTICO DE FECHAMENTO (especialidade objetiva)", "h1"))
        f = QFormLayout()
        self.cl_preset = QComboBox()
        self.cl_preset.addItems(list(TOL_PRESETS))
        self.cl_preset.currentTextChanged.connect(self._update_closure)
        self.cl_tol_lin = _sp(0.10, 0.0, 1000.0, 0.05, 3)
        self.cl_tol_ang = _sp(60.0, 0.0, 100000.0, 10.0, 1)
        self.cl_tol_pre = _sp(10000.0, 1.0, 1e9, 500.0, 0)
        f.addRow(_lb("Preset (editavel)"), self.cl_preset)
        f.addRow(_lb("Tolerancia linear (m)"), self.cl_tol_lin)
        f.addRow(_lb("Tolerancia angular (s)"), self.cl_tol_ang)
        f.addRow(_lb("Precisao minima 1:N"), self.cl_tol_pre)
        lay.addLayout(f)
        r = QHBoxLayout()
        r.addWidget(_btn("Diagnosticar restituicao", self._update_closure, "accent"))
        r.addWidget(_btn("Diagnosticar poligono selecionado", self._cl_from_sel))
        r.addWidget(_btn("Relatorio", self._cl_report))
        lay.addLayout(r)
        self.cl_out = _tab(["ITEM", "VALOR", "LIMITE", "SITUACAO"])
        lay.addWidget(self.cl_out, 1)
        self.cl_ver = _lb("")
        lay.addWidget(self.cl_ver)
        return _scroll(w)

    def _cl_from_sel(self):
        pts = self._sel_poly()
        if pts is None:
            self._log("Selecione uma polilinha fechada no desenho.")
            return
        elements = []
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            d = math.hypot(pts[j][0] - pts[i][0], pts[j][1] - pts[i][1])
            elements.append(Element("az", angle=azimuth(pts[i], pts[j]), dist=d,
                                    vertex="V" + str(j + 1)))
        self._res = restitute(pts[0], elements[:-1], start_az=elements[0].angle, closed=True)
        self._update_closure()

    def _update_closure(self):
        if self._res is None:
            return
        tol = {"linear": self.cl_tol_lin.value(), "angular_sec": self.cl_tol_ang.value(),
               "precisao": self.cl_tol_pre.value()}
        preset = self.cl_preset.currentText()
        base = TOL_PRESETS.get(preset, {})
        if (abs(tol["linear"] - base.get("linear", -1)) < 1e-9
                and abs(tol["angular_sec"] - base.get("angular_sec", -1)) < 1e-9):
            tol = None
        d = diagnose(self._res, preset, tol)
        self._diag = d
        t = d["tol"]
        rows = [("Vertices", d["vertices"], "-", "-"),
                ("Perimetro (m)", format(d["perimetro"], ".3f"), "-", "-"),
                ("Area (m2)", format(d["area_m2"], ".3f"), "-", "-"),
                ("Area (ha)", format(d["area_ha"], ".6f"), "-", "-"),
                ("Erro linear (m)", format(d["erro_linear"], ".4f"),
                 format(t["linear"], ".3f"), "OK" if d["ok_linear"] else "EXCEDE"),
                ("Erro angular", dms(d["erro_angular"]), str(t["angular_sec"]) + "s",
                 "OK" if d["ok_angular"] else "EXCEDE"),
                ("Precisao 1:N", format(d["precisao_1_N"], ".0f") if d["precisao_1_N"] else "inf",
                 "1/" + str(int(t["precisao"])), "OK" if d["ok_precisao"] else "EXCEDE")]
        _fill(self.cl_out, rows)
        self.cl_ver.setText("VEREDICTO: " + d["veredicto"]
                            + ("  |  avisos: " + str(len(d["avisos"])) if d["avisos"] else ""))

    def _cl_report(self):
        if self._res is None or self._diag is None:
            self._update_closure()
        if self._res is None:
            return
        self._emit(legal_reports.closure_report(self._res, self._diag))

    # ---------------------------------------------------- 3. SOBREPOSICAO
    def _tab_overlap(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(_lb("SOBREPOSICAO, LACUNAS E CONFRONTANTES", "h1"))
        f = QFormLayout()
        self.ov_step = _sp(0.0, 0.0, 1000.0, 0.5, 4)
        self.ov_tol = _sp(0.05, 0.0, 100.0, 0.01, 3)
        f.addRow(_lb("Passo grid (0=auto)"), self.ov_step)
        f.addRow(_lb("Tol. coincidencia (m)"), self.ov_tol)
        lay.addLayout(f)
        r = QHBoxLayout()
        r.addWidget(_btn("Analisar todo o SIG", self._ov_all, "accent"))
        r.addWidget(_btn("Analisar selecionado x SIG", self._ov_sel))
        r.addWidget(_btn("Lacunas do mosaico", self._ov_gaps))
        lay.addLayout(r)
        r2 = QHBoxLayout()
        r2.addWidget(_btn("Desenhar sobreposicoes", self._ov_draw))
        r2.addWidget(_btn("Relatorio", self._ov_report))
        lay.addLayout(r2)
        self.ov_out = _tab(["IMOVEL A", "IMOVEL B", "AREA m2", "METODO", "CRUZAMENTOS"])
        lay.addWidget(self.ov_out, 1)
        self.ov_info = _lb("")
        lay.addWidget(self.ov_info)
        return _scroll(w)

    def _ov_all(self):
        step = self.ov_step.value() or None
        keys = self.model.registry.keys()
        pairs = []
        for i in range(len(keys)):
            for j in range(i + 1, len(keys)):
                a = self.model.registry.get(keys[i])
                b = self.model.registry.get(keys[j])
                if len(a.perimeter) < 3 or len(b.perimeter) < 3:
                    continue
                ov = topology.overlap(a.perimeter, b.perimeter, step)
                if ov.intersects:
                    pairs.append((keys[i], keys[j], ov))
        self._ov_pairs = pairs
        _fill(self.ov_out, [(a, b, format(o.area, ".3f"), o.method, len(o.crossings))
                            for a, b, o in pairs])
        self.ov_info.setText(str(len(pairs)) + " par(es) com sobreposicao em "
                             + str(len(keys)) + " imoveis")
        self._log(self.ov_info.text())

    def _ov_sel(self):
        pts = self._sel_poly()
        if pts is None:
            self._log("Selecione o poligono em analise.")
            return
        step = self.ov_step.value() or None
        pairs = []
        for k in self.model.registry.keys():
            q = self.model.registry.get(k)
            if len(q.perimeter) < 3:
                continue
            ov = topology.overlap(pts, q.perimeter, step)
            if ov.intersects:
                pairs.append(("EM ANALISE", k, ov))
        self._ov_pairs = pairs
        _fill(self.ov_out, [(a, b, format(o.area, ".3f"), o.method, len(o.crossings))
                            for a, b, o in pairs])
        self.ov_info.setText(str(len(pairs)) + " sobreposicao(oes) com o poligono em analise")

    def _ov_gaps(self):
        keys = self.model.registry.keys()
        polys = [self.model.registry.get(k).perimeter for k in keys
                 if len(self.model.registry.get(k).perimeter) >= 3]
        if len(polys) < 2:
            self._log("Registre ao menos 2 imoveis para apurar lacunas.")
            return
        xs = [p[0] for poly in polys for p in poly]
        ys = [p[1] for poly in polys for p in poly]
        mosaic = [(min(xs), min(ys)), (max(xs), min(ys)),
                  (max(xs), max(ys)), (min(xs), max(ys))]
        self._gaps = topology.gaps(mosaic, polys, self.ov_step.value() or None)
        self.ov_info.setText("Lacunas (bbox do mosaico): "
                             + format(self._gaps["area"], ".3f") + " m2 | passo "
                             + format(self._gaps["step"], ".4f") + " m")
        self._log(self.ov_info.text())

    def _ov_draw(self):
        if not self._ov_pairs:
            self._ov_all()
        self.commands.push_undo()
        ids = []
        for _a, _b, ov in self._ov_pairs:
            if len(ov.polygon) >= 3:
                e = self.model.draw_area_fill(ov.polygon)
                if e is not None:
                    ids.append(e)
        if self._gaps and self._gaps["cells"]:
            s = self._gaps["step"] * 0.5
            for (x, y) in self._gaps["cells"][:600]:
                ids.append(self.model.draw_polyline_on("LEGAL_LACUNA",
                                                       [(x - s, y - s), (x + s, y - s),
                                                        (x + s, y + s), (x - s, y + s)], True))
        self._sync(ids)
        self._log("Sobreposicoes/lacunas desenhadas (" + str(len(ids)) + " entidades).")

    def _ov_report(self):
        if not self._ov_pairs:
            self._ov_all()
        self._emit(legal_reports.overlap_report(self._ov_pairs, self._gaps))

    # ---------------------------------------------------- 4. DESMEMBRAMENTO
    def _tab_subdiv(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(_lb("DESMEMBRAMENTO / REMEMBRAMENTO + LAUDO", "h1"))
        f = QFormLayout()
        self.sd_mother = QComboBox()
        self.sd_parts = QLineEdit()
        self.sd_parts.setPlaceholderText("matriculas das partes separadas por virgula (vazio = todas)")
        self.sd_tol = _sp(0.01, 0.0, 1000.0, 0.01, 4)
        f.addRow(_lb("Matricula mae"), self.sd_mother)
        f.addRow(_lb("Partes"), self.sd_parts)
        f.addRow(_lb("Tolerancia area (m2)"), self.sd_tol)
        lay.addLayout(f)
        r = QHBoxLayout()
        r.addWidget(_btn("Verificar", self._sd_check, "accent"))
        r.addWidget(_btn("Relatorio", self._sd_report))
        lay.addLayout(r)
        lay.addWidget(_lb("LAUDO COMPARATIVO (A x B)", "h1"))
        f2 = QFormLayout()
        self.cm_a = QComboBox()
        self.cm_b = QComboBox()
        f2.addRow(_lb("Versao A"), self.cm_a)
        f2.addRow(_lb("Versao B"), self.cm_b)
        lay.addLayout(f2)
        r2 = QHBoxLayout()
        r2.addWidget(_btn("A = poligono selecionado", self._cm_take_sel))
        r2.addWidget(_btn("Gerar laudo", self._cm_run, "accent"))
        lay.addLayout(r2)
        self.sd_out = _tab(["ITEM", "VALOR"])
        lay.addWidget(self.sd_out, 1)
        self._cmp_a = None
        return _scroll(w)

    def _sd_check(self):
        mk = self.sd_mother.currentText()
        m = self.model.registry.get(mk)
        if m is None or len(m.perimeter) < 3:
            self._log("Escolha a matricula mae registrada no SIG.")
            return
        want = [s.strip() for s in self.sd_parts.text().split(",") if s.strip()]
        keys = want or [k for k in self.model.registry.keys() if k != mk]
        parts = [self.model.registry.get(k).perimeter for k in keys
                 if self.model.registry.get(k) and len(self.model.registry.get(k).perimeter) >= 3]
        if not parts:
            self._log("Nenhuma parte valida encontrada.")
            return
        chk = topology.check_subdivision(m.perimeter, parts, self.ov_step.value() or None,
                                         self.sd_tol.value())
        self._chk = (chk, mk, keys)
        rows = [("Veredicto", chk["veredicto"]),
                ("Area mae (m2)", format(chk["area_mae"], ".3f")),
                ("Soma partes (m2)", format(chk["soma_partes"], ".3f")),
                ("Diferenca (m2)", format(chk["delta_area"], ".4f")),
                ("Diferenca (%)", format(chk["delta_rel"] * 100.0, ".5f")),
                ("Sobreposicoes internas", len(chk["sobreposicoes_internas"])),
                ("Lacuna (m2)", format(chk["lacuna"]["area"], ".3f")),
                ("Sobra (m2)", format(chk["sobra"], ".3f"))]
        _fill(self.sd_out, rows)
        self._log("Desmembramento: " + chk["veredicto"])

    def _sd_report(self):
        if self._chk is None:
            self._sd_check()
        if self._chk is None:
            return
        chk, mk, keys = self._chk
        self._emit(legal_reports.subdivision_report(chk, mk, keys))

    def _cm_take_sel(self):
        self._cmp_a = self._sel_poly()
        self._log("Versao A capturada do desenho." if self._cmp_a else "Selecione um poligono.")

    def _cm_run(self):
        kb = self.cm_b.currentText()
        b = self.model.registry.get(kb)
        a = self._cmp_a
        ka = "DESENHO"
        if a is None:
            ka = self.cm_a.currentText()
            pa = self.model.registry.get(ka)
            a = pa.perimeter if pa else None
        if not a or b is None:
            self._log("Defina A e B para o laudo.")
            return
        self._emit(legal_reports.comparative_report(ka, a, kb, b.perimeter,
                                                    self.ov_tol.value()))

    # ---------------------------------------------------- 5. SIG CARTORIAL
    def _tab_sig(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(_lb("MOSAICO REGISTRAL (SIG CARTORIAL)", "h1"))
        bar = QHBoxLayout()
        self.sg_search = QLineEdit()
        self.sg_search.setPlaceholderText("Buscar matricula, proprietario, INCRA, logradouro...")
        self.sg_search.textChanged.connect(self.refresh_sig)
        bar.addWidget(self.sg_search, 1)
        self.sg_sort = QComboBox()
        self.sg_sort.addItems(["Matricula", "Proprietario", "Area"])
        self.sg_sort.currentIndexChanged.connect(self.refresh_sig)
        bar.addWidget(self.sg_sort)
        lay.addLayout(bar)
        self.sg_table = _tab(["MATRICULA", "PROPRIETARIO", "MUNICIPIO/UF", "AREA m2", "VERT"])
        lay.addWidget(self.sg_table, 2)
        f = QFormLayout()
        self.sg_mat = QLineEdit()
        self.sg_owner = QLineEdit()
        self.sg_city = QLineEdit()
        self.sg_uf = QLineEdit()
        self.sg_incra = QLineEdit()
        self.sg_datum = QComboBox()
        self.sg_datum.addItems(list(geodesy.DATUMS))
        self.sg_zone = _sp(23, 1, 60, 1, 0)
        for lb, wd in (("Matricula", self.sg_mat), ("Proprietario", self.sg_owner),
                       ("Municipio", self.sg_city), ("UF", self.sg_uf),
                       ("Codigo INCRA", self.sg_incra), ("Datum", self.sg_datum),
                       ("Fuso UTM", self.sg_zone)):
            f.addRow(_lb(lb), wd)
        lay.addLayout(f)
        r1 = QHBoxLayout()
        r1.addWidget(_btn("Registrar poligono selecionado", self._sg_add, "accent"))
        r1.addWidget(_btn("Atualizar dados", self._sg_update))
        r1.addWidget(_btn("Excluir", self._sg_del, "danger"))
        r1.addWidget(_btn("Zoom", self._sg_zoom))
        lay.addLayout(r1)
        r2 = QHBoxLayout()
        r2.addWidget(_btn("Salvar SIG (JSON)", self._sg_save))
        r2.addWidget(_btn("Abrir SIG (JSON)", self._sg_load))
        r2.addWidget(_btn("Confrontantes", self._sg_neighbors))
        lay.addLayout(r2)
        r3 = QHBoxLayout()
        r3.addWidget(_btn("Exportar ODS (SIGEF)", self._sg_ods_out, "accent"))
        r3.addWidget(_btn("Importar ODS", self._sg_ods_in))
        r3.addWidget(_btn("Exportar KML/KMZ", self._sg_kml_out))
        r3.addWidget(_btn("Importar KML/KMZ", self._sg_kml_in))
        lay.addLayout(r3)
        self.sg_info = _lb("")
        lay.addWidget(self.sg_info)
        return _scroll(w)

    def _sig_key(self):
        r = self.sg_table.currentRow()
        if r < 0:
            return None
        it = self.sg_table.item(r, 0)
        return it.text() if it else None

    def refresh_sig(self):
        rows = self.model.registry.search(self.sg_search.text())
        s = self.sg_sort.currentText()
        if s == "Proprietario":
            rows.sort(key=lambda p: p.proprietario.upper())
        elif s == "Area":
            rows.sort(key=lambda p: -p.area_m2)
        _fill(self.sg_table, [(p.label(), p.proprietario,
                               (p.municipio + "/" + p.uf), format(p.area_m2, ".3f"),
                               len(p.perimeter)) for p in rows])
        st = self.model.registry.stats()
        self.sg_info.setText(str(st["imoveis"]) + " imoveis | "
                             + format(st["area_total_ha"], ".4f") + " ha | urbanos "
                             + str(st["urbanos"]) + " rurais " + str(st["rurais"]))
        for combo in (self.sd_mother, self.cm_a, self.cm_b):
            cur = combo.currentText()
            with QSignalBlocker(combo):
                combo.clear()
                combo.addItems(self.model.registry.keys())
                if cur:
                    combo.setCurrentText(cur)

    def _sg_add(self):
        pts = self._sel_poly()
        if pts is None:
            self._log("Selecione a polilinha do imovel.")
            return
        self.commands.push_undo()
        key, ids = self.model.register_polygon(
            pts, self.sg_mat.text() or ("IMV" + str(len(self.model.registry.parcels) + 1)),
            proprietario=self.sg_owner.text(), municipio=self.sg_city.text(),
            uf=self.sg_uf.text(), codigo_incra=self.sg_incra.text(),
            datum=self.sg_datum.currentText(), zone=int(self.sg_zone.value()))
        self._sync(ids)
        self.refresh_sig()
        self._log("SIG: registrado " + key)

    def _sg_update(self):
        k = self._sig_key()
        p = self.model.registry.get(k) if k else None
        if p is None:
            return
        p.matricula = self.sg_mat.text() or p.matricula
        p.proprietario = self.sg_owner.text()
        p.municipio = self.sg_city.text()
        p.uf = self.sg_uf.text()
        p.codigo_incra = self.sg_incra.text()
        p.datum = self.sg_datum.currentText()
        p.zone = int(self.sg_zone.value())
        self.model.registry.parcels.pop(k, None)
        self.model.registry.put(p)
        self.refresh_sig()

    def _sg_del(self):
        k = self._sig_key()
        if k:
            self.model.registry.remove(k)
            self.refresh_sig()

    def _sg_zoom(self):
        from PySide6.QtCore import QRectF
        k = self._sig_key()
        p = self.model.registry.get(k) if k else None
        if p is None or len(p.perimeter) < 3:
            return
        x0, y0, x1, y1 = topology.bbox(p.perimeter)
        self.viewport.zoom_window(QRectF(x0, y0, x1 - x0, y1 - y0).adjusted(-20, -20, 20, 20))

    def _sg_save(self):
        path, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Salvar SIG",
                                              "mosaico_registral.json", "JSON (*.json)")
        if path:
            n = self.model.registry.save(path)
            self._log("SIG salvo: " + str(n) + " imoveis -> " + path)

    def _sg_load(self):
        path, _ = QFileDialog.getOpenFileName(self, "VitaCAD - Abrir SIG", "", "JSON (*.json)")
        if path:
            n = self.model.registry.load(path)
            self.refresh_sig()
            self._log("SIG carregado: " + str(n) + " imoveis")

    def _sg_neighbors(self):
        k = self._sig_key()
        if not k:
            return
        nb = self.model.registry.neighbors(k, self.ov_tol.value())
        txt = "CONFRONTANTES DE " + k + chr(10)
        for key, ar, nc in nb:
            q = self.model.registry.get(key)
            txt += (" - " + key + " | " + (q.proprietario or "-") + " | sobreposicao "
                    + format(ar, ".3f") + " m2 | " + str(nc) + " cruzamentos" + chr(10))
        self._emit(txt)

    def _sg_ods_out(self):
        k = self._sig_key()
        p = self.model.registry.get(k) if k else None
        if p is None:
            self._log("Selecione um imovel no SIG.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Planilha SIGEF (ODS)",
                                              (p.label() or "sigef") + ".ods",
                                              "OpenDocument Spreadsheet (*.ods)")
        if path:
            legal_io.write_ods(path, legal_io.sigef_sheets(p))
            self._log("ODS gerado: " + path + " (confira campos exigidos pela versao vigente do SIGEF)")

    def _sg_ods_in(self):
        path, _ = QFileDialog.getOpenFileName(self, "VitaCAD - Importar ODS", "", "ODS (*.ods)")
        if not path:
            return
        try:
            sheets = legal_io.read_ods(path)
        except Exception as exc:
            self._log("Falha ODS: " + str(exc))
            return
        pts = []
        for _name, rows in sheets:
            for row in rows:
                nums = [c for c in row if isinstance(c, float)]
                if len(nums) >= 2 and all(abs(v) > 1000 for v in nums[:2]):
                    pts.append((nums[0], nums[1]))
        if len(pts) < 3:
            self._log("ODS sem pares de coordenadas UTM reconheciveis.")
            return
        self.commands.push_undo()
        key, ids = self.model.register_polygon(pts, "ODS_" + str(len(self.model.registry.parcels) + 1))
        self._sync(ids)
        self.refresh_sig()
        self._log("ODS importado como " + key + " (" + str(len(pts)) + " vertices)")

    def _sg_kml_out(self):
        path, filt = QFileDialog.getSaveFileName(self, "VitaCAD - Exportar KML",
                                                 "mosaico.kml", "KML (*.kml);;KMZ (*.kmz)")
        if not path:
            return
        ps = list(self.model.registry.parcels.values())
        n = legal_io.write_kml(path, ps, int(self.sg_zone.value()), True,
                               self.sg_datum.currentText(), path.lower().endswith(".kmz"))
        self._log("KML/KMZ exportado: " + str(n) + " imoveis")

    def _sg_kml_in(self):
        path, _ = QFileDialog.getOpenFileName(self, "VitaCAD - Importar KML", "",
                                              "KML/KMZ (*.kml *.kmz)")
        if not path:
            return
        items = legal_io.read_kml(path)
        if not items:
            self._log("KML sem poligonos.")
            return
        self.commands.push_undo()
        ids = []
        z = int(self.sg_zone.value())
        for name, lonlat in items:
            pts = []
            for lon, lat in lonlat:
                e, n, _zz = geodesy.latlon_to_utm(lat, lon, z, True, self.sg_datum.currentText())
                pts.append((e, n))
            if len(pts) > 2 and math.hypot(pts[-1][0] - pts[0][0], pts[-1][1] - pts[0][1]) < 1e-6:
                pts = pts[:-1]
            _k, ii = self.model.register_polygon(pts, name[:40], zone=z,
                                                 datum=self.sg_datum.currentText())
            ids.extend(ii)
        self._sync(ids)
        self.refresh_sig()
        self.viewport.zoom_extents()
        self._log("KML importado: " + str(len(items)) + " poligonos")

    # ---------------------------------------------------- 6. LOCACAO/GEO
    def _tab_geo(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(_lb("LOCACAO (STAKEOUT)", "h1"))
        f = QFormLayout()
        self.lo_e = _sp(0.0)
        self.lo_n = _sp(0.0)
        self.lo_az = _sp(0.0, 0.0, 360.0, 1.0, 6)
        f.addRow(_lb("Estacao E"), self.lo_e)
        f.addRow(_lb("Estacao N"), self.lo_n)
        f.addRow(_lb("Azimute de re"), self.lo_az)
        lay.addLayout(f)
        r = QHBoxLayout()
        r.addWidget(_btn("Gerar tabela de locacao", self._lo_calc, "accent"))
        r.addWidget(_btn("Exportar ASCII", self._lo_export))
        lay.addLayout(r)
        self.lo_out = _tab(["PONTO", "ANG_HZ", "AZIMUTE", "DIST_HZ", "COTA"])
        lay.addWidget(self.lo_out, 1)
        lay.addWidget(_lb("TRANSPOSICAO DE FUSO / SGL", "h1"))
        f2 = QFormLayout()
        self.gz_from = _sp(23, 1, 60, 1, 0)
        self.gz_to = _sp(22, 1, 60, 1, 0)
        self.gz_lat = _sp(-23.55, -90, 90, 0.1, 8)
        self.gz_lon = _sp(-46.63, -180, 180, 0.1, 8)
        f2.addRow(_lb("Fuso origem"), self.gz_from)
        f2.addRow(_lb("Fuso destino"), self.gz_to)
        f2.addRow(_lb("Origem SGL lat"), self.gz_lat)
        f2.addRow(_lb("Origem SGL lon"), self.gz_lon)
        lay.addLayout(f2)
        r2 = QHBoxLayout()
        r2.addWidget(_btn("Transpor fuso do SIG", self._gz_fuso))
        r2.addWidget(_btn("SIG -> SGL (relatorio)", self._gz_sgl))
        lay.addLayout(r2)
        lay.addWidget(_lb("NIVELAMENTO TRIGONOMETRICO", "h1"))
        f3 = QFormLayout()
        self.nt_z = _sp(100.0)
        self.nt_hi = _sp(1.5, 0, 10, 0.01, 3)
        self.nt_di = _sp(100.0, 0, 1e6, 1.0, 3)
        self.nt_av = _sp(0.0, -90, 90, 0.1, 6)
        self.nt_ht = _sp(1.3, 0, 10, 0.01, 3)
        for lb, wd in (("Cota estacao", self.nt_z), ("Alt. instrumento", self.nt_hi),
                       ("Dist. inclinada", self.nt_di), ("Ang. vertical", self.nt_av),
                       ("Alt. alvo", self.nt_ht)):
            f3.addRow(_lb(lb), wd)
        lay.addLayout(f3)
        lay.addWidget(_btn("Calcular cota", self._nt_calc, "accent"))
        self.geo_info = _lb("")
        lay.addWidget(self.geo_info)
        return _scroll(w)

    def _lo_calc(self):
        pts = [(p.name, p.x, p.y, p.z) for p in self.model.point_list()] \
            if hasattr(self.model, "point_list") else []
        if not pts:
            for k in self.model.registry.keys():
                q = self.model.registry.get(k)
                for i, v in enumerate(q.perimeter):
                    pts.append((k + "-V" + str(i + 1), v[0], v[1], 0.0))
        if not pts:
            self._log("Sem pontos topograficos nem vertices no SIG para locar.")
            return
        rows = survey_legal.stakeout((self.lo_e.value(), self.lo_n.value()),
                                     self.lo_az.value(), pts)
        self._lo_rows = rows
        _fill(self.lo_out, [(r["ponto"], dms(r["angulo_hz"]), dms(r["azimute"]),
                             format(r["dist_hz"], ".3f"), format(r["cota"], ".3f"))
                            for r in rows])
        self.geo_info.setText("Locacao: " + str(len(rows)) + " pontos")

    def _lo_export(self):
        if not getattr(self, "_lo_rows", None):
            self._lo_calc()
        if not getattr(self, "_lo_rows", None):
            return
        path, _ = QFileDialog.getSaveFileName(self, "VitaCAD - ASCII locacao",
                                              "locacao.csv", "CSV/TXT (*.csv *.txt)")
        if path:
            legal_io.write_text(path, survey_legal.stakeout_ascii(self._lo_rows))
            self._log("ASCII de locacao exportado: " + path)

    def _gz_fuso(self):
        zf, zt = int(self.gz_from.value()), int(self.gz_to.value())
        n = 0
        for k in self.model.registry.keys():
            p = self.model.registry.get(k)
            if len(p.perimeter) < 3:
                continue
            p.perimeter = geodesy.transpose_zone(p.perimeter, zf, zt, True, p.datum)
            p.zone = zt
            n += 1
        self.refresh_sig()
        self.geo_info.setText("Fuso " + str(zf) + " -> " + str(zt) + ": " + str(n) + " imoveis")
        self._log(self.geo_info.text())

    def _gz_sgl(self):
        k = self.sd_mother.currentText() or (self.model.registry.keys() or [""])[0]
        p = self.model.registry.get(k)
        if p is None:
            self._log("Registre/selecione um imovel.")
            return
        loc = geodesy.utm_to_sgl(p.perimeter, self.gz_lat.value(), self.gz_lon.value(),
                                 0.0, True, p.datum, p.zone or int(self.gz_from.value()))
        txt = "SGL (ENU) de " + k + chr(10) + "Vertice,e,n,u" + chr(10)
        for i, (e, n_, u) in enumerate(loc, start=1):
            txt += ("V" + str(i) + "," + format(e, ".4f") + "," + format(n_, ".4f")
                    + "," + format(u, ".4f") + chr(10))
        self._emit(txt)

    def _nt_calc(self):
        z, dh, dz = survey_legal.trig_leveling(self.nt_z.value(), self.nt_hi.value(),
                                               self.nt_di.value(), self.nt_av.value(),
                                               self.nt_ht.value())
        self.geo_info.setText("Cota alvo = " + format(z, ".4f") + " m | DH "
                              + format(dh, ".4f") + " | dZ " + format(dz, ".4f"))
        self._log(self.geo_info.text())

    # ---------------------------------------------------- 7. RELATORIOS
    def _tab_reports(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(_lb("PECAS TECNICAS E RELATORIOS", "h1"))
        r = QHBoxLayout()
        r.addWidget(_btn("Memorial (texto corrido)", self._rp_mem, "accent"))
        r.addWidget(_btn("Memorial (tabular)", self._rp_mem_tab))
        r.addWidget(_btn("Roteiro perimetrico", self._rp_roteiro))
        lay.addLayout(r)
        r2 = QHBoxLayout()
        r2.addWidget(_btn("Salvar TXT", self._rp_txt))
        r2.addWidget(_btn("Salvar RTF", self._rp_rtf))
        r2.addWidget(_btn("Salvar DOCX", self._rp_docx))
        r2.addWidget(_btn("Salvar PDF", self._rp_pdf, "accent"))
        lay.addLayout(r2)
        lay.addWidget(_lb("Vertices virtuais / alinhamento (INCRA)", "h1"))
        f = QFormLayout()
        self.vp_count = _sp(0, 0, 200, 1, 0)
        self.vp_spacing = _sp(0.0, 0.0, 1e6, 10.0, 2)
        self.vp_kind = QComboBox()
        self.vp_kind.addItems(["V", "P", "M"])
        f.addRow(_lb("Por lado (0=usar espac.)"), self.vp_count)
        f.addRow(_lb("Espacamento (m)"), self.vp_spacing)
        f.addRow(_lb("Tipo"), self.vp_kind)
        lay.addLayout(f)
        lay.addWidget(_btn("Inserir vertices no poligono selecionado", self._vp_apply))
        self.rp_out = QTextEdit()
        lay.addWidget(self.rp_out, 2)
        self.report_ready.connect(self.rp_out.setPlainText)
        return _scroll(w)

    def _cur_parcel(self):
        k = self.sd_mother.currentText()
        p = self.model.registry.get(k) if k else None
        if p is None:
            keys = self.model.registry.keys()
            p = self.model.registry.get(keys[0]) if keys else None
        if p is None:
            pts = self._sel_poly()
            if pts is not None:
                p = self.model.parcel_from_polygon(pts, "TEMP")
        return p

    def _rp_mem(self):
        p = self._cur_parcel()
        if p is None:
            self._log("Registre ou selecione um perimetro.")
            return
        self.rp_out.setPlainText(legal_reports.memorial(p, tabular=False))

    def _rp_mem_tab(self):
        p = self._cur_parcel()
        if p is None:
            return
        self.rp_out.setPlainText(legal_reports.memorial(p, tabular=True))

    def _rp_roteiro(self):
        p = self._cur_parcel()
        if p is None:
            return
        self.rp_out.setPlainText(legal_reports.roteiro(p))

    def _save_dialog(self, name, filt):
        path, _ = QFileDialog.getSaveFileName(self, "VitaCAD - " + name, name, filt)
        return path

    def _rp_txt(self):
        p = self._save_dialog("peca_tecnica.txt", "Texto (*.txt);;CSV (*.csv)")
        if p:
            legal_io.write_text(p, self.rp_out.toPlainText())
            self._log("TXT salvo: " + p)

    def _rp_rtf(self):
        p = self._save_dialog("memorial.rtf", "RTF (*.rtf)")
        if p:
            legal_io.write_rtf(p, self.rp_out.toPlainText())
            self._log("RTF salvo: " + p)

    def _rp_docx(self):
        p = self._save_dialog("memorial.docx", "Word (*.docx)")
        if p:
            legal_io.write_docx(p, self.rp_out.toPlainText())
            self._log("DOCX salvo: " + p)

    def _rp_pdf(self):
        p = self._save_dialog("peca_tecnica.pdf", "PDF (*.pdf)")
        if not p:
            return
        writer = QPdfWriter(p)
        writer.setResolution(150)
        doc = QTextDocument()
        doc.setPlainText(self.rp_out.toPlainText())
        _print = getattr(doc, "print_", None) or getattr(doc, "print")   # PySide6 recente: print_()
        _print(writer)
        self._log("PDF salvo: " + p)

    def _vp_apply(self):
        pts = self._sel_poly()
        if pts is None:
            self._log("Selecione o perimetro.")
            return
        out = self.model.insert_virtual_vertices(
            pts, self.vp_spacing.value() or None, int(self.vp_count.value()),
            self.vp_kind.currentText())
        self.commands.push_undo()
        ids = self.model.draw_perimeter(out, layer="LEGAL_PERIMETRO", label_prefix="V")
        self._sync(ids)
        self._log("Vertices V/P inseridos: " + str(len(out)) + " total (confirme criterios "
                  + "da norma INCRA vigente antes de certificar).")
