"""VitaCAD FASE 4 - painel: Layouts/Plot, Cotas, Hachura, Texto/Tabela,
Nuvem, Undo e DXF nativo."""
from __future__ import annotations

import math
import os

from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDoubleSpinBox, QFileDialog,
                               QFormLayout, QFrame, QGraphicsScene, QGraphicsView,
                               QHBoxLayout, QLabel, QLineEdit, QPushButton,
                               QScrollArea, QSpinBox, QTabWidget, QTextEdit,
                               QVBoxLayout, QWidget)

from core import dxf_native, plotting
from model import dim_advanced, hatch_patterns, paperspace, pointcloud, text_table


def _sp(v=0.0, dec=3, lo=-1e12, hi=1e12):
    w = QDoubleSpinBox()
    w.setRange(lo, hi)
    w.setDecimals(dec)
    w.setValue(float(v))
    w.setKeyboardTracking(False)
    return w


def _si(v=0, lo=-1000000, hi=1000000):
    w = QSpinBox()
    w.setRange(lo, hi)
    w.setValue(int(v))
    return w


def _btn(t, fn, obj=""):
    b = QPushButton(t)
    if obj:
        b.setObjectName(obj)
    b.clicked.connect(lambda _=False: fn())
    return b


def _scroll(w):
    a = QScrollArea()
    a.setWidgetResizable(True)
    a.setFrameShape(QFrame.Shape.NoFrame)
    a.setWidget(w)
    return a


class Fase4Panel(QWidget):
    changed = Signal()

    def __init__(self, model, adapter, commands, viewport, window=None, parent=None):
        super().__init__(parent)
        self.model, self.adapter = model, adapter
        self.commands, self.viewport, self.window = commands, viewport, window
        self._report = ""
        self.paper_scene = QGraphicsScene(self)
        self._cloud_items = {}
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        h = QLabel("VITACAD - FASE 4")
        h.setObjectName("h1")
        root.addWidget(h)
        self.tabs = QTabWidget()
        root.addWidget(self.tabs, 3)
        for w, name in ((self._t_layout(), "Layout / Plot"),
                        (self._t_dims(), "Cotas avancadas"),
                        (self._t_hatch(), "Hachura"),
                        (self._t_text(), "Texto / Tabela"),
                        (self._t_cloud(), "Nuvem de pontos"),
                        (self._t_undo(), "Historico"),
                        (self._t_dxf(), "DXF nativo")):
            self.tabs.addTab(w, name)
        self.out = QTextEdit()
        self.out.setReadOnly(True)
        root.addWidget(self.out, 2)
        r = QHBoxLayout()
        r.addWidget(_btn("Salvar TXT", lambda: self._save("txt")))
        r.addWidget(_btn("Salvar CSV", lambda: self._save("csv")))
        root.addLayout(r)

    def show_tab(self, i):
        if 0 <= i < self.tabs.count():
            self.tabs.setCurrentIndex(i)

    def _show(self, t):
        self._report = t or "(sem saida)"
        self.out.setPlainText(self._report)

    def _save(self, ext):
        p, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Relatorio",
                                           "fase4." + ext, ext.upper() + " (*." + ext + ")")
        if p:
            with open(p, "wb") as fh:
                fh.write(self._report.encode("utf-8"))
            self.commands.cli.log("Relatorio salvo: " + p)

    def _sync(self, ids=None):
        if ids:
            for i in ids:
                self.adapter.add(i)
        else:
            self.adapter.rebuild()
        self.viewport.viewport().update()
        self.changed.emit()

    def _sel_poly(self, closed=True):
        for eid in sorted(self.adapter.selected):
            e = self.model.entities.get(eid)
            if e is not None and e.kind in ("polyline", "hatch"):
                if len(e.points) >= (3 if closed else 2):
                    return [(p[0], p[1]) for p in e.points], eid
        return None, None

    def _sel_all_rings(self):
        out, ids = [], []
        for eid in sorted(self.adapter.selected):
            e = self.model.entities.get(eid)
            if e is None:
                continue
            if e.kind == "circle":
                from model.hatch import circle_polygon
                out.append(circle_polygon(e.points[0], e.radius))
                ids.append(eid)
            elif e.kind in ("polyline", "hatch") and len(e.points) >= 3:
                out.append([(p[0], p[1]) for p in e.points])
                ids.append(eid)
        return out, ids

    # ------------------------------------------------------- 1 LAYOUT/PLOT
    def _t_layout(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        f = QFormLayout()
        self.lo_name = QLineEdit("Layout1")
        self.lo_size = QComboBox()
        self.lo_size.addItems(list(paperspace.SIZES))
        self.lo_size.setCurrentText("A3")
        self.lo_land = QCheckBox("Paisagem")
        self.lo_land.setChecked(True)
        self.lo_title = QLineEdit("VITACAD - PECA TECNICA")
        self.lo_owner = QLineEdit()
        self.lo_place = QLineEdit()
        self.vp_name = QLineEdit("VP1")
        self.vp_scale = QComboBox()
        self.vp_scale.addItems([str(s) for s in paperspace.SCALE_PRESETS])
        self.vp_scale.setCurrentText("1000")
        self.vp_w = _sp(250.0, 1)
        self.vp_h = _sp(190.0, 1)
        self.vp_x = _sp(25.0, 1)
        self.vp_y = _sp(30.0, 1)
        for lb, wd in (("Layout", self.lo_name), ("Formato", self.lo_size),
                       ("Titulo", self.lo_title), ("Proprietario", self.lo_owner),
                       ("Local", self.lo_place), ("Viewport", self.vp_name),
                       ("Escala 1:N", self.vp_scale), ("VP largura mm", self.vp_w),
                       ("VP altura mm", self.vp_h), ("VP X mm", self.vp_x),
                       ("VP Y mm", self.vp_y)):
            f.addRow(QLabel(lb), wd)
        lay.addLayout(f)
        lay.addWidget(self.lo_land)
        lay.addWidget(_btn("Criar / atualizar layout + viewport", self._lo_make, "accent"))
        lay.addWidget(_btn("Enquadrar modelo no viewport", self._lo_fit))
        lay.addWidget(_btn("Atualizar preview da prancha", self._lo_preview))
        lay.addWidget(_btn("Desenhar moldura no modelo", self._lo_frame))
        lay.addWidget(_btn("Plotar PDF", self._lo_pdf, "accent"))
        self.paper_view = QGraphicsView(self.paper_scene)
        self.paper_view.setMinimumHeight(190)
        self.paper_view.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self.paper_view.setBackgroundBrush(QColor("#0B0F15"))
        lay.addWidget(self.paper_view, 1)
        return _scroll(w)

    def _lo_make(self):
        name = self.lo_name.text().strip() or "Layout1"
        lay = self.model.layout(name)
        lay.name = name
        lay.size = self.lo_size.currentText()
        lay.landscape = self.lo_land.isChecked()
        lay.title = self.lo_title.text()
        lay.owner = self.lo_owner.text()
        lay.place = self.lo_place.text()
        lay.scale_note = "1:" + self.vp_scale.currentText()
        self.model.current_layout = name
        vn = self.vp_name.text().strip() or "VP1"
        vp = next((v for v in lay.viewports if v.name == vn), None)
        if vp is None:
            vp = paperspace.Viewport(name=vn)
            lay.viewports.append(vp)
        vp.x, vp.y = self.vp_x.value(), self.vp_y.value()
        vp.w, vp.h = self.vp_w.value(), self.vp_h.value()
        vp.scale = float(self.vp_scale.currentText())
        self._lo_fit()
        self._show(paperspace.layout_report(lay))

    def _lo_fit(self):
        lay = self.model.layout(self.lo_name.text().strip() or None)
        if not lay.viewports:
            self._show("Crie o layout primeiro.")
            return
        b = self.model.bounds()
        if b is None:
            self._show("Desenho vazio.")
            return
        paperspace.fit_viewport(lay.viewports[0], b, 1.10, paperspace.SCALE_PRESETS)
        self.vp_scale.setCurrentText(str(int(lay.viewports[0].scale)))
        lay.scale_note = "1:" + str(int(lay.viewports[0].scale))
        self._lo_preview()
        self._show(paperspace.layout_report(lay))

    def _lo_preview(self):
        lay = self.model.layout(self.lo_name.text().strip() or None)
        self.paper_scene.clear()
        W, H = lay.paper_size()
        self.paper_scene.setSceneRect(-5, -H - 5, W + 10, H + 10)
        pen = QPen(QColor("#F2F4F7"), 0.4)
        pen.setCosmetic(True)
        self.paper_scene.addRect(0, -H, W, H, pen, QBrush(QColor("#14181F")))
        for vp in lay.viewports:
            x0, y0, mw, mh = vp.model_rect()
            dpi = 110.0
            pw = max(8, int(vp.w * dpi / 25.4))
            ph = max(8, int(vp.h * dpi / 25.4))
            img = plotting.render_rect(self.adapter.scene, QRectF(x0, y0, mw, mh),
                                       pw, ph, "#000000")
            pm = QPixmap.fromImage(img)
            item = self.paper_scene.addPixmap(pm)
            item.setTransform(self._paper_transform(vp, pm))
            item.setZValue(1.0)
            rpen = QPen(QColor("#00D3E0"), 0.5)
            rpen.setCosmetic(True)
            self.paper_scene.addRect(vp.x, -(vp.y + vp.h), vp.w, vp.h, rpen)
            t = self.paper_scene.addSimpleText(vp.name + "  1:" + str(int(vp.scale)),
                                               QFont("Arial", 3))
            t.setBrush(QBrush(QColor("#E8D9A0")))
            t.setPos(vp.x, -(vp.y + vp.h) - 4.0)
        fr = paperspace.frame_prims(lay)
        for pr in fr["prims"]:
            if pr[0] == "poly":
                pts = [(p[0], -p[1]) for p in pr[2]]
                from PySide6.QtGui import QPolygonF
                from PySide6.QtCore import QPointF
                poly = QPolygonF([QPointF(*p) for p in pts])
                self.paper_scene.addPolygon(poly, pen)
            else:
                t = self.paper_scene.addSimpleText(pr[3], QFont("Arial", max(1.0, pr[4] * 0.8)))
                t.setBrush(QBrush(QColor("#E8D9A0")))
                t.setPos(pr[2][0][0], -pr[2][0][1] - pr[4])
        self.paper_view.fitInView(self.paper_scene.sceneRect(),
                                  Qt.AspectRatioMode.KeepAspectRatio)

    @staticmethod
    def _paper_transform(vp, pm):
        from PySide6.QtGui import QTransform
        sx = vp.w / max(1.0, pm.width())
        sy = vp.h / max(1.0, pm.height())
        return QTransform(sx, 0.0, 0.0, -sy, vp.x, -vp.y)

    def _lo_frame(self):
        self.commands.push_undo()
        b = self.model.bounds()
        lay = self.model.layout(self.lo_name.text().strip() or None)
        W, H = lay.paper_size()
        k = float(self.vp_scale.currentText()) / 1000.0
        ox = (b[0] - 40.0 * k) if b else 0.0
        oy = (b[1] - (H + 40.0) * k) if b else 0.0
        ids = self.model.draw_layout_frame(lay.name, (ox, oy))
        self._sync(ids)
        self._show("Moldura desenhada no modelo: " + str(len(ids)) + " entidades.")

    def _lo_pdf(self):
        if not self.paper_scene.items():
            self._lo_preview()
        lay = self.model.layout(self.lo_name.text().strip() or None)
        W, H = lay.paper_size()
        p, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Plotar PDF",
                                           lay.name + ".pdf", "PDF (*.pdf)")
        if not p:
            return
        try:
            plotting.plot_scene_pdf(p, self.paper_scene, W, H, 300, lay.title)
        except Exception as exc:
            self._show("Falha na plotagem: " + str(exc))
            return
        self._show("PDF gerado: " + p + chr(10) + paperspace.layout_report(lay))

    # ---------------------------------------------------------- 2 COTAS
    def _t_dims(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        f = QFormLayout()
        self.da_r = _sp(25.0, 2)
        self.dc_off = _sp(20.0, 2)
        self.dc_step = _sp(12.0, 2)
        self.dc_kind = QComboBox()
        self.dc_kind.addItems(["horizontal", "vertical"])
        self.do_axis = QComboBox()
        self.do_axis.addItems(["X", "Y"])
        self.do_lead = _sp(12.0, 2)
        for lb, wd in (("Raio cota angular", self.da_r),
                       ("Offset continua/base", self.dc_off),
                       ("Passo baseline", self.dc_step),
                       ("Direcao", self.dc_kind),
                       ("Eixo ordenada", self.do_axis),
                       ("Leader ordenada", self.do_lead)):
            f.addRow(QLabel(lb), wd)
        lay.addLayout(f)
        lay.addWidget(QLabel("Angular: comando DAN (vertice, p1, p2, raio)."))
        lay.addWidget(QLabel("Continua/Base/Ordenada: selecione uma polilinha."))
        lay.addWidget(_btn("Cadeia continua da polilinha", self._dm_cont, "accent"))
        lay.addWidget(_btn("Cotas de base da polilinha", self._dm_base))
        lay.addWidget(_btn("Ordenadas em todos os vertices", self._dm_ord))
        lay.addStretch(1)
        return _scroll(w)

    def _dm_pts(self):
        pts, _eid = self._sel_poly(False)
        if pts is None or len(pts) < 2:
            self._show("Selecione uma polilinha com 2+ vertices.")
            return None
        return pts

    def _dm_cont(self):
        pts = self._dm_pts()
        if pts is None:
            return
        rows = dim_advanced.continue_chain(pts, self.dc_off.value(),
                                           self.dc_kind.currentText())
        self.commands.push_undo()
        ids = self.model.add_dim_chain(rows)
        self._sync(ids)
        self._show(dim_advanced.dim_report(rows, "COTAS CONTINUAS"))

    def _dm_base(self):
        pts = self._dm_pts()
        if pts is None:
            return
        rows = dim_advanced.baseline_stack(pts[0], pts[1:], self.dc_off.value(),
                                           self.dc_step.value(),
                                           self.dc_kind.currentText())
        self.commands.push_undo()
        ids = self.model.add_dim_chain(rows)
        self._sync(ids)
        self._show(dim_advanced.dim_report(rows, "COTAS DE BASE"))

    def _dm_ord(self):
        pts = self._dm_pts()
        if pts is None:
            return
        base = pts[0]
        self.commands.begin_macro("DIMORDINATE")
        self.commands.push_undo()
        rows = []
        ids = []
        for p in pts[1:]:
            r = self.model.add_ordinate_dim(base, p, self.do_axis.currentText(),
                                            self.do_lead.value())
            ids.extend(r["ids"])
            rows.append({"kind": r["kind"], "p1": base, "p2": p, "valor": r["valor"]})
        self.commands.end_macro()
        self._sync(ids)
        self._show(dim_advanced.dim_report(rows, "COTAS ORDENADAS"))

    # --------------------------------------------------------- 3 HACHURA
    def _t_hatch(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        f = QFormLayout()
        self.hp_name = QComboBox()
        self.hp_name.addItems(hatch_patterns.names())
        self.hp_name.setCurrentText("ANSI31")
        self.hp_scale = _sp(1.0, 3)
        self.hp_angle = _sp(0.0, 2)
        self.hp_assoc = QCheckBox("Associativa (regen ao editar contorno)")
        self.hp_assoc.setChecked(True)
        f.addRow(QLabel("Padrao"), self.hp_name)
        f.addRow(QLabel("Escala"), self.hp_scale)
        f.addRow(QLabel("Angulo extra"), self.hp_angle)
        lay.addLayout(f)
        lay.addWidget(self.hp_assoc)
        lay.addWidget(QLabel("Selecione o contorno externo + ilhas (circulos/polilinhas)."))
        lay.addWidget(_btn("Aplicar hachura com ilhas", self._hp_apply, "accent"))
        lay.addWidget(_btn("Regenerar hachuras associativas", self._hp_regen))
        lay.addStretch(1)
        return _scroll(w)

    def _hp_apply(self):
        rings, ids = self._sel_all_rings()
        if not rings:
            self._show("Selecione ao menos um contorno fechado.")
            return
        rings.sort(key=lambda r: -abs(self._ring_area(r)))
        self.commands.push_undo()
        key = self.model.add_pattern_hatch(
            rings, self.hp_name.currentText(), self.hp_scale.value(),
            self.hp_angle.value(), ids if self.hp_assoc.isChecked() else None)
        if key is None:
            self.commands.pop_undo()
            self._show("Hachura nao gerada.")
            return
        self._sync()
        meta = self.model.hatch_meta.get(key, {})
        self._show("HACHURA " + self.hp_name.currentText() + chr(10)
                   + "Aneis," + str(len(rings)) + chr(10)
                   + "Entidades," + str(meta.get("segmentos", 0)) + chr(10)
                   + "Associativa," + ("SIM" if key in self.model.hatch_assoc else "NAO"))

    @staticmethod
    def _ring_area(r):
        s = 0.0
        n = len(r)
        for i in range(n):
            x1, y1 = r[i]
            x2, y2 = r[(i + 1) % n]
            s += x1 * y2 - x2 * y1
        return s / 2.0

    def _hp_regen(self):
        self.commands.push_undo()
        n = self.model.regen_all_hatches()
        if n == 0:
            self.commands.pop_undo()
        self._sync()
        self._show("Hachuras regeneradas: " + str(n))

    # ----------------------------------------------------- 4 TEXTO/TABELA
    def _t_text(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        f = QFormLayout()
        self.tx_x = _sp(0.0, 2)
        self.tx_y = _sp(0.0, 2)
        self.tx_w = _sp(120.0, 2)
        self.tx_h = _sp(4.0, 2)
        self.tb_rh = _sp(8.0, 2)
        self.tb_th = _sp(3.0, 2)
        for lb, wd in (("Origem X", self.tx_x), ("Origem Y", self.tx_y),
                       ("Largura MTEXT", self.tx_w), ("Altura texto", self.tx_h),
                       ("Altura linha tabela", self.tb_rh),
                       ("Altura texto tabela", self.tb_th)):
            f.addRow(QLabel(lb), wd)
        lay.addLayout(f)
        self.tx_body = QTextEdit()
        self.tx_body.setPlaceholderText("Texto MTEXT (aceita \\P e codigos de formatacao)")
        self.tx_body.setMaximumHeight(90)
        lay.addWidget(self.tx_body)
        lay.addWidget(_btn("Inserir MTEXT", self._tx_mtext, "accent"))
        self.tb_body = QTextEdit()
        self.tb_body.setPlaceholderText("Tabela CSV: uma linha por registro, colunas por virgula")
        self.tb_body.setMaximumHeight(90)
        lay.addWidget(self.tb_body)
        lay.addWidget(_btn("Inserir TABELA", self._tx_table))
        lay.addWidget(_btn("Tabela de areas do SIG", self._tx_areas))
        lay.addStretch(1)
        return _scroll(w)

    def _tx_mtext(self):
        txt = self.tx_body.toPlainText()
        if not txt.strip():
            self._show("Digite o texto.")
            return
        self.commands.push_undo()
        ids = self.model.add_mtext(txt, (self.tx_x.value(), self.tx_y.value()),
                                   self.tx_w.value(), self.tx_h.value())
        self._sync(ids)
        self._show("MTEXT inserido: " + str(len(ids)) + " linhas.")

    def _tx_table(self):
        rows = []
        for ln in self.tb_body.toPlainText().splitlines():
            if ln.strip():
                rows.append([c.strip() for c in ln.split(",")])
        if not rows:
            self._show("Digite a tabela em CSV.")
            return
        self.commands.push_undo()
        ids = self.model.add_table(rows, (self.tx_x.value(), self.tx_y.value()),
                                   None, self.tb_rh.value(), self.tb_th.value())
        self._sync(ids)
        self._show("TABELA inserida: " + str(len(rows)) + " linhas, "
                   + str(len(ids)) + " entidades.")

    def _tx_areas(self):
        reg = getattr(self.model, "registry", None)
        if reg is None or not reg.parcels:
            self._show("SIG vazio (modulo Legal).")
            return
        rows = [["MATRICULA", "AREA m2", "AREA ha"]]
        for k in reg.keys():
            p = reg.get(k)
            rows.append([k, f"{p.area_m2:.3f}", f"{p.area_m2 / 10000.0:.6f}"])
        self.commands.push_undo()
        ids = self.model.add_table(rows, (self.tx_x.value(), self.tx_y.value()),
                                   None, self.tb_rh.value(), self.tb_th.value())
        self._sync(ids)
        self._show("Tabela de areas: " + str(len(rows) - 1) + " imoveis.")

    # ------------------------------------------------------ 5 NUVEM PONTOS
    def _t_cloud(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        f = QFormLayout()
        self.pc_path = QLineEdit()
        self.pc_cell = _sp(1.0, 3)
        self.pc_max = _si(20000, 100, 500000)
        self.pc_size = _sp(0.6, 2)
        f.addRow(QLabel("Arquivo"), self.pc_path)
        f.addRow(QLabel("Celula decimacao (m)"), self.pc_cell)
        f.addRow(QLabel("Max pontos TIN"), self.pc_max)
        f.addRow(QLabel("Tamanho marcador"), self.pc_size)
        lay.addLayout(f)
        lay.addWidget(_btn("Escolher arquivo (LAS/XYZ/PTS/CSV)", self._pc_pick))
        lay.addWidget(_btn("Importar nuvem", self._pc_load, "accent"))
        lay.addWidget(_btn("Desenhar nuvem (decimada)", self._pc_draw))
        lay.addWidget(_btn("Gerar superficie / MDT da nuvem", self._pc_tin))
        lay.addWidget(_btn("Exportar XYZ", self._pc_export))
        lay.addStretch(1)
        self._pc_meta = None
        return _scroll(w)

    def _pc_pick(self):
        p, _ = QFileDialog.getOpenFileName(self, "VitaCAD - Nuvem", "",
                                           "Nuvens (*.las *.xyz *.pts *.csv *.txt)")
        if p:
            self.pc_path.setText(p)

    def _pc_load(self):
        path = self.pc_path.text().strip()
        if not os.path.isfile(path):
            self._show("Informe um arquivo valido.")
            return
        try:
            if path.lower().endswith(".las"):
                pts, meta = pointcloud.read_las(path, 400000)
            else:
                with open(path, "r", encoding="utf-8", errors="replace") as fh:
                    pts, errs = pointcloud.parse_xyz(fh.read())
                meta = {"erros": errs}
        except Exception as exc:
            self._show("Falha na leitura: " + str(exc))
            return
        if not pts:
            self._show("Nenhum ponto lido.")
            return
        name = os.path.splitext(os.path.basename(path))[0][:24]
        self.commands.push_undo()
        self.model.store_cloud(name, pts, meta)
        self._pc_meta = (name, meta)
        self.changed.emit()
        self._show(pointcloud.cloud_report(pts, meta))

    def _pc_draw(self):
        if self.window is None or not hasattr(self.window, "place_cloud"):
            self._show("Janela nao suporta nuvem.")
            return
        if not self.model.clouds:
            self._show("Importe uma nuvem primeiro.")
            return
        name = sorted(self.model.clouds)[-1]
        pts = self.model.clouds[name]
        dec = pointcloud.decimate(pts, max(self.pc_cell.value(), 0.05), "high")
        dec = pointcloud.thin(dec, 6000)
        n = self.window.place_cloud(dec, name, self.pc_size.value())
        self._show("Nuvem desenhada: " + str(n) + " marcadores (de "
                   + str(len(pts)) + " pontos).")

    def _pc_tin(self):
        if not self.model.clouds:
            self._show("Importe uma nuvem primeiro.")
            return
        name = sorted(self.model.clouds)[-1]
        self.commands.push_undo()
        dec = self.model.cloud_surface(name, self.pc_cell.value(), self.pc_max.value())
        if not dec:
            self.commands.pop_undo()
            self._show("Nuvem insuficiente para MDT.")
            return
        self.changed.emit()
        self._show("Superficie " + name + ": " + str(len(dec))
                   + " pontos. Use as ferramentas de MDT/curvas das fases anteriores.")

    def _pc_export(self):
        if not self.model.clouds:
            self._show("Sem nuvem.")
            return
        name = sorted(self.model.clouds)[-1]
        p, _ = QFileDialog.getSaveFileName(self, "VitaCAD - XYZ", name + ".xyz",
                                           "XYZ (*.xyz *.txt)")
        if p:
            with open(p, "wb") as fh:
                fh.write(pointcloud.export_xyz(self.model.clouds[name]).encode("utf-8"))
            self._show("XYZ exportado: " + p)

    # -------------------------------------------------------- 6 HISTORICO
    def _t_undo(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(_btn("Atualizar historico", self._un_show, "accent"))
        lay.addWidget(_btn("Desfazer", self._un_undo))
        lay.addWidget(_btn("Refazer", self._un_redo))
        self.un_macro = QLineEdit("LOTEAMENTO")
        lay.addWidget(QLabel("Nome do macro"))
        lay.addWidget(self.un_macro)
        lay.addWidget(_btn("Iniciar macro", lambda: self._un_macro(True)))
        lay.addWidget(_btn("Encerrar macro", lambda: self._un_macro(False)))
        lay.addStretch(1)
        return _scroll(w)

    def _un_show(self):
        h = getattr(self.commands, "history", None)
        self._show(h.report() if h else "Historico nomeado indisponivel.")

    def _un_undo(self):
        self.commands.undo()
        self._sync()
        self._un_show()

    def _un_redo(self):
        self.commands.redo()
        self._sync()
        self._un_show()

    def _un_macro(self, start):
        h = getattr(self.commands, "history", None)
        if h is None:
            return
        if start:
            self.commands.begin_macro(self.un_macro.text().strip() or "MACRO")
            self.commands.cli.log("Macro iniciado.")
        else:
            self.commands.end_macro()
            self.commands.cli.log("Macro encerrado.")
        self._un_show()

    # ------------------------------------------------------- 7 DXF NATIVO
    def _t_dxf(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        self.dx_style = QLineEdit("VITACAD")
        self.dx_txt = _sp(2.5, 2)
        self.dx_arrow = _sp(2.5, 2)
        self.dx_dec = _si(2, 0, 8)
        f = QFormLayout()
        f.addRow(QLabel("DIMSTYLE"), self.dx_style)
        f.addRow(QLabel("Altura texto"), self.dx_txt)
        f.addRow(QLabel("Seta"), self.dx_arrow)
        f.addRow(QLabel("Decimais"), self.dx_dec)
        lay.addLayout(f)
        lay.addWidget(QLabel("R2000 com DIMSTYLE + DIMENSION nativos."))
        lay.addWidget(_btn("Exportar DXF nativo", self._dx_out, "accent"))
        lay.addWidget(_btn("Importar cotas nativas", self._dx_in))
        lay.addStretch(1)
        return _scroll(w)

    def _dx_out(self):
        p, _ = QFileDialog.getSaveFileName(self, "VitaCAD - DXF nativo",
                                           "vitacad_native.dxf", "DXF (*.dxf)")
        if not p:
            return
        kw = {"txt": self.dx_txt.value(), "arrow": self.dx_arrow.value(),
              "dec": self.dx_dec.value()}
        try:
            n = dxf_native.save(p, self.model, self.dx_style.text().strip() or "VITACAD", kw)
        except Exception as exc:
            self._show("Falha: " + str(exc))
            return
        nd = sum(1 for e in self.model.entities.values() if e.kind == "dimension")
        self._show("DXF nativo exportado: " + str(n) + " entidades, "
                   + str(nd) + " cotas." + chr(10)
                   + "DIMSTYLE: " + (self.dx_style.text() or "VITACAD"))

    def _dx_in(self):
        p, _ = QFileDialog.getOpenFileName(self, "VitaCAD - DXF nativo", "", "DXF (*.dxf)")
        if not p:
            return
        self.commands.push_undo()
        try:
            st = dxf_native.load_dimensions(p, self.model)
        except Exception as exc:
            self.commands.pop_undo()
            self._show("Falha: " + str(exc))
            return
        self._sync()
        self.viewport.zoom_extents()
        self._show("Cotas nativas importadas: " + str(st["dimensions"]) + chr(10)
                   + "DIMSTYLEs: " + (", ".join(st["dimstyles"]) or "-"))
