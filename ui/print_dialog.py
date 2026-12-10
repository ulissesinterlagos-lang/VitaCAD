"""VitaCAD - Imprimir / Plotar (v3): Modelo (area + escala 1:N) ou Layout (Paper Space, 1:1 em mm).

Origem "Modelo": extensao/tela/selecao/janela, escala padrao/exata/1:N, espessuras em mm.
Origem "Layout": a folha inteira do layout (papel, margens, carimbo e viewports) sai em 1:1;
o papel/orientacao do layout sao impostos ao dialogo.
"""
from __future__ import annotations

import os

from PySide6.QtCore import QRectF, QSizeF, Qt
from PySide6.QtGui import QColor, QPageLayout, QPageSize, QPainter, QPen
from PySide6.QtPrintSupport import QPrintPreviewDialog, QPrinter, QPrinterInfo
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QDoubleSpinBox, QFileDialog, QFormLayout,
                               QGraphicsScene, QHBoxLayout, QLabel, QMessageBox, QPushButton, QSpinBox, QVBoxLayout)

from core import doc_ops
from core import plot_setup as PS
from ui.file_ops import items_rect
from ui.print_render import prepare_items, restore_items

PDF_LABEL = "PDF (arquivo)"
MODEL_LABEL = "Modelo"
_PAGE_IDS = {"A0": QPageSize.PageSizeId.A0, "A1": QPageSize.PageSizeId.A1, "A2": QPageSize.PageSizeId.A2,
             "A3": QPageSize.PageSizeId.A3, "A4": QPageSize.PageSizeId.A4,
             "Carta": QPageSize.PageSizeId.Letter, "Tabloide": QPageSize.PageSizeId.Tabloid}
AREAS = ["Extensao do desenho", "Tela (vista atual)", "Selecao", "Janela (coordenadas)"]
STYLES = [("Colorido (branco vira preto)", "color"), ("Preto e branco", "mono"), ("Tons de cinza", "gray")]


def _spin(lo, hi, val, dec=3, step=1.0):
    s = QDoubleSpinBox()
    s.setDecimals(dec)
    s.setRange(lo, hi)
    s.setSingleStep(step)
    s.setValue(val)
    s.setKeyboardTracking(False)
    return s


class PlotDialog(QDialog):
    def __init__(self, win, state=None):
        super().__init__(win)
        self.win = win
        self.pick_requested = False
        self._printers = []
        self.setWindowTitle("VitaCAD - Imprimir / Plotar")
        self.setMinimumWidth(520)
        form = QFormLayout()

        self.cb_source = QComboBox()
        self.cb_source.addItem(MODEL_LABEL)
        self.cb_source.addItems(list(win.model.layouts))
        form.addRow("Origem:", self.cb_source)

        self.cb_printer = QComboBox()
        self.cb_printer.addItem(PDF_LABEL)
        try:
            names = list(QPrinterInfo.availablePrinterNames())
            default = QPrinterInfo.defaultPrinterName()
        except Exception:
            names, default = [], ""
        self.cb_printer.addItems(names)
        if default in names:
            self.cb_printer.setCurrentText(default)
        form.addRow("Impressora:", self.cb_printer)
        self.cb_paper = QComboBox()
        self.cb_paper.addItems(list(PS.PAPERS))
        self.cb_paper.setCurrentText("A3")
        self.cb_orient = QComboBox()
        self.cb_orient.addItems(["Paisagem", "Retrato"])
        self.sp_margin = _spin(0, 50, 10.0, 1)
        row = QHBoxLayout()
        for w in (self.cb_paper, self.cb_orient, QLabel("Margem (mm):"), self.sp_margin):
            row.addWidget(w)
        form.addRow("Papel:", row)
        self.cb_area = QComboBox()
        self.cb_area.addItems(AREAS)
        self.btn_pick = QPushButton("Desenhar janela na tela...")
        arow = QHBoxLayout()
        arow.addWidget(self.cb_area, 1)
        arow.addWidget(self.btn_pick)
        form.addRow("Area:", arow)
        vis = self._view_rect()
        self.sp_win = [_spin(-1e13, 1e13, v, 3, 1.0) for v in (vis.left(), vis.top(), vis.right(), vis.bottom())]
        self.win_row = QHBoxLayout()
        for lbl, sp in zip(("X1", "Y1", "X2", "Y2"), self.sp_win):
            self.win_row.addWidget(QLabel(lbl))
            self.win_row.addWidget(sp)
        form.addRow("Janela:", self.win_row)
        self.cb_unit = QComboBox()
        self.cb_unit.addItems(["m", "cm", "mm"])
        form.addRow("Unidade do desenho:", self.cb_unit)
        self.scales = [("Ajustar (escala padrao)", "fit_std", 0.0), ("Ajustar (exata)", "fit", 0.0)]
        self.scales += [("1:%g" % n, "fixed", float(n)) for n in PS.STD_SCALES]
        self.scales.append(("Personalizada...", "fixed", None))
        self.cb_scale = QComboBox()
        self.cb_scale.addItems([s[0] for s in self.scales])
        self.sp_scale = _spin(0.001, 1e7, 100.0, 3, 10.0)
        srow = QHBoxLayout()
        srow.addWidget(self.cb_scale, 1)
        srow.addWidget(QLabel("1:"))
        srow.addWidget(self.sp_scale)
        form.addRow("Escala:", srow)
        self.cb_style = QComboBox()
        self.cb_style.addItems([s[0] for s in STYLES])
        form.addRow("Estilo:", self.cb_style)
        self.cb_lw = QComboBox()
        self.cb_lw.addItems(["Espessuras das camadas", "Uniforme"])
        self.sp_lw = _spin(0.05, 2.0, 0.25, 2, 0.05)
        lrow = QHBoxLayout()
        for w in (self.cb_lw, self.sp_lw, QLabel("mm")):
            lrow.addWidget(w)
        form.addRow("Espessuras:", lrow)
        self.ck_frame = QCheckBox("Moldura da area de impressao")
        self.sp_copies = QSpinBox()
        self.sp_copies.setRange(1, 99)
        crow = QHBoxLayout()
        for w in (self.ck_frame, QLabel("Copias:"), self.sp_copies):
            crow.addWidget(w)
        form.addRow("", crow)
        self.info = QLabel("")
        self.info.setWordWrap(True)
        btn_prev, btn_ok, btn_cancel = QPushButton("Pre-visualizar"), QPushButton("Imprimir / Gerar PDF"), QPushButton("Cancelar")
        btn_ok.setObjectName("accent")
        brow = QHBoxLayout()
        brow.addStretch(1)
        for b in (btn_prev, btn_ok, btn_cancel):
            brow.addWidget(b)
        root = QVBoxLayout(self)
        root.addLayout(form)
        root.addWidget(self.info)
        root.addLayout(brow)
        btn_prev.clicked.connect(self._preview)
        btn_ok.clicked.connect(self._do_print)
        btn_cancel.clicked.connect(self.reject)
        self.btn_pick.clicked.connect(self._request_pick)

        self._defaults_from_drawing()
        if state:
            self.set_state(state)
        for w in (self.cb_source, self.cb_paper, self.cb_orient, self.cb_area, self.cb_unit, self.cb_scale,
                  self.cb_style, self.cb_lw, self.cb_printer):
            w.currentIndexChanged.connect(self._refresh)
        for w in [self.sp_margin, self.sp_scale, self.sp_lw] + self.sp_win:
            w.valueChanged.connect(self._refresh)
        self._refresh()

    # ------------------------------------------------------------ estado
    def get_state(self):
        return {"source": self.cb_source.currentText(), "printer": self.cb_printer.currentText(),
                "paper": self.cb_paper.currentText(), "orient": self.cb_orient.currentIndex(),
                "margin": self.sp_margin.value(), "area": self.cb_area.currentIndex(),
                "win": tuple(s.value() for s in self.sp_win), "unit": self.cb_unit.currentText(),
                "scale": self.cb_scale.currentIndex(), "scale_n": self.sp_scale.value(),
                "style": self.cb_style.currentIndex(), "lw": self.cb_lw.currentIndex(),
                "lw_mm": self.sp_lw.value(), "frame": self.ck_frame.isChecked(), "copies": self.sp_copies.value()}

    def set_state(self, s):
        """Aplica apenas as chaves presentes (permite {'source': 'Layout1'})."""
        if "printer" in s:
            self.cb_printer.setCurrentText(s["printer"])
        if "paper" in s:
            self.cb_paper.setCurrentText(s["paper"])
        if "orient" in s:
            self.cb_orient.setCurrentIndex(s["orient"])
        if "margin" in s:
            self.sp_margin.setValue(s["margin"])
        if "unit" in s:
            self.cb_unit.setCurrentText(s["unit"])
        if "scale" in s:
            self.cb_scale.setCurrentIndex(s["scale"])
        if "scale_n" in s:
            self.sp_scale.setValue(s["scale_n"])
        if "style" in s:
            self.cb_style.setCurrentIndex(s["style"])
        if "lw" in s:
            self.cb_lw.setCurrentIndex(s["lw"])
        if "lw_mm" in s:
            self.sp_lw.setValue(s["lw_mm"])
        if "frame" in s:
            self.ck_frame.setChecked(s["frame"])
        if "copies" in s:
            self.sp_copies.setValue(s["copies"])
        for sp, v in zip(self.sp_win, s.get("win", ())):
            sp.setValue(v)
        if "area" in s:
            self.cb_area.setCurrentIndex(s["area"])
        if s.get("source") in [self.cb_source.itemText(i) for i in range(self.cb_source.count())]:
            self.cb_source.setCurrentText(s["source"])

    def _request_pick(self):
        self.pick_requested = True
        self.reject()

    # ------------------------------------------------------------ origem
    def _layout(self):
        name = self.cb_source.currentText()
        return None if name == MODEL_LABEL else self.win.model.layouts.get(name)

    def _sync_layout_widgets(self):
        lay = self._layout()
        is_lay = lay is not None
        if is_lay:
            for w, f in ((self.cb_paper, lambda: self.cb_paper.setCurrentText(lay.size.upper())),
                         (self.cb_orient, lambda: self.cb_orient.setCurrentIndex(0 if lay.landscape else 1))):
                w.blockSignals(True)
                f()
                w.blockSignals(False)
        for w in (self.cb_paper, self.cb_orient, self.sp_margin, self.cb_area, self.btn_pick, self.cb_unit,
                  self.cb_scale, self.ck_frame):
            w.setEnabled(not is_lay)

    # ------------------------------------------------------------ dados
    def _view_rect(self):
        vp = self.win.viewport
        return vp.mapToScene(vp.viewport().rect()).boundingRect()

    def _defaults_from_drawing(self):
        b = doc_ops.drawing_bounds(self.win.model)
        if b is None:
            return
        w, h = b[2] - b[0], b[3] - b[1]
        units = getattr(self.win.model, "dxf_units", None)
        if units in (4, 5, 6):
            self.cb_unit.setCurrentText({4: "mm", 5: "cm", 6: "m"}[units])
        elif max(abs(b[0]), abs(b[1])) >= 1e5 or max(w, h) > 2000:
            self.cb_unit.setCurrentText("m")
        else:
            self.cb_unit.setCurrentText("cm")
        self.cb_orient.setCurrentText("Paisagem" if w >= h else "Retrato")

    def _area_rect(self):
        i = self.cb_area.currentIndex()
        if i == 0:
            return items_rect(self.win)
        if i == 1:
            return self._view_rect()
        if i == 2:
            sel = set(self.win.adapter.selected)
            return items_rect(self.win, sel) if sel else None
        x1, y1, x2, y2 = PS.window_bounds(*[s.value() for s in self.sp_win])
        return QRectF(x1, y1, x2 - x1, y2 - y1)

    def _setup(self):
        _lbl, mode, v = self.scales[self.cb_scale.currentIndex()]
        n = self.sp_scale.value() if v is None else (v if mode == "fixed" else 100.0)
        return PS.PlotSetup(
            paper=self.cb_paper.currentText(), landscape=self.cb_orient.currentIndex() == 0,
            margin=self.sp_margin.value(), unit=self.cb_unit.currentText(), scale_mode=mode, scale_n=n,
            style=STYLES[self.cb_style.currentIndex()][1],
            lw_mode="layer" if self.cb_lw.currentIndex() == 0 else "uniform", uniform_mm=self.sp_lw.value(),
            frame=self.ck_frame.isChecked(), copies=self.sp_copies.value())

    def _has_content(self):
        lay = self._layout()
        return (lay is not None) or (self._area_rect() is not None)

    def _refresh(self, *_):
        self._sync_layout_widgets()
        lay = self._layout()
        self.sp_scale.setEnabled(lay is None and self.scales[self.cb_scale.currentIndex()][2] is None)
        self.sp_lw.setEnabled(self.cb_lw.currentIndex() == 1)
        for i in range(self.win_row.count()):
            w = self.win_row.itemAt(i).widget()
            if w is not None:
                w.setEnabled(lay is None and self.cb_area.currentIndex() == 3)
        if lay is not None:
            W, H = lay.paper_size()
            self.info.setText("Layout '%s' | folha %s %s (%.0f x %.0f mm) | %d viewport(s) | impresso em 1:1 "
                              "(escala de cada viewport definida no layout)" %
                              (lay.name, lay.size, "paisagem" if lay.landscape else "retrato", W, H, len(lay.viewports)))
            return
        rect = self._area_rect()
        if rect is None or rect.width() < 0 or rect.height() < 0:
            self.info.setText("Area vazia: desenhe algo, selecione objetos ou ajuste a janela.")
            return
        s = self._setup()
        lay_ = PS.compute_layout(s, (rect.left(), rect.top(), rect.right(), rect.bottom()))
        msg = "Folha %s %s (%.0f x %.0f mm) | area %.3f x %.3f (%s) | escala %s | impresso %.0f x %.0f mm" % (
            s.paper, "paisagem" if s.landscape else "retrato", lay_.paper_w, lay_.paper_h, lay_.area_w,
            lay_.area_h, s.unit, PS.scale_label(lay_.n), lay_.area_w * lay_.k, lay_.area_h * lay_.k)
        if not lay_.fits:
            msg += "\nATENCAO: nesta escala o desenho nao cabe na folha (sera cortado)."
        self.info.setText(msg)

    # ------------------------------------------------------------ impressora
    def _make_printer(self, pdf_path=None):
        name = self.cb_printer.currentText()
        if pdf_path is not None or name == PDF_LABEL:
            pr = QPrinter(QPrinter.PrinterMode.HighResolution)
            pr.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            if pdf_path:
                pr.setOutputFileName(pdf_path)
        else:
            pr = QPrinter(QPrinterInfo.printerInfo(name), QPrinter.PrinterMode.HighResolution)
        s = self._setup()
        pid = _PAGE_IDS.get(s.paper)
        if pid is not None:
            pr.setPageSize(QPageSize(pid))
        else:
            w, h = PS.PAPERS[s.paper]
            pr.setPageSize(QPageSize(QSizeF(w, h), QPageSize.Unit.Millimeter, s.paper))
        pr.setPageOrientation(QPageLayout.Orientation.Landscape if s.landscape else QPageLayout.Orientation.Portrait)
        pr.setFullPage(True)
        pr.setCopyCount(s.copies)
        pr.setColorMode(QPrinter.ColorMode.GrayScale if s.style in ("mono", "gray") else QPrinter.ColorMode.Color)
        self._printers.append(pr)
        return pr

    def _paint(self, printer):
        return self._paint_layout(printer) if self._layout() is not None else self._paint_model(printer)

    def _begin(self, printer):
        win = self.win
        sel = set(win.adapter.selected)
        win.grips.clear()
        win.adapter.set_selection(set())
        return sel

    def _end(self, sel):
        win = self.win
        win.adapter.set_selection(sel)
        win.grips.sync(win.adapter.selected)
        win.viewport.viewport().update()

    def _paint_model(self, printer):
        s, rect = self._setup(), self._area_rect()
        if rect is None:
            raise RuntimeError("Area de impressao vazia.")
        xmin, ymin, xmax, ymax = rect.left(), rect.top(), rect.right(), rect.bottom()
        paper = printer.paperRect(QPrinter.Unit.Millimeter)
        pw, ph = paper.width(), paper.height()
        lay = PS.compute_layout(s, (xmin, ymin, xmax, ymax), paper=(pw, ph))
        win = self.win
        sel = self._begin(printer)
        saved = prepare_items(win, s.style, s.lw_mode, s.uniform_mm, lay.k)
        painter = QPainter(printer)
        if not painter.isActive():
            restore_items(saved)
            self._end(sel)
            raise RuntimeError("Nao foi possivel iniciar a impressao (impressora indisponivel).")
        try:
            painter.scale(painter.device().logicalDpiX() / 25.4, painter.device().logicalDpiY() / 25.4)  # 1 un = 1 mm
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
            painter.fillRect(QRectF(0, 0, pw, ph), QColor("#FFFFFF"))
            m = s.margin
            area = QRectF(m, m, max(1.0, pw - 2 * m), max(1.0, ph - 2 * m))
            if s.frame:
                fp = QPen(QColor("#000000"))
                fp.setWidthF(0.35)
                painter.setPen(fp)
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawRect(area)
            painter.save()
            painter.setClipRect(area)
            painter.translate(lay.ox, lay.oy)
            painter.scale(lay.k, -lay.k)
            painter.translate(-xmin, -ymax)
            src = QRectF(xmin, ymin, xmax - xmin, ymax - ymin)
            win.scene.render(painter, src, src, Qt.AspectRatioMode.IgnoreAspectRatio)
            painter.restore()
        finally:
            painter.end()
            restore_items(saved)
            self._end(sel)
        return lay.n

    def _paint_layout(self, printer):
        from ui.paper_space import populate_scene
        lay = self._layout()
        s = self._setup()
        W, H = lay.paper_size()
        paper = printer.paperRect(QPrinter.Unit.Millimeter)
        pw, ph = paper.width(), paper.height()
        f = min(pw / W, ph / H)
        ox, oy = (pw - W * f) / 2.0, (ph - H * f) / 2.0
        win = self.win
        sel = self._begin(printer)
        scene = QGraphicsScene()
        populate_scene(scene, win.ps, lay, False, (s.style, s.lw_mode, s.uniform_mm))
        painter = QPainter(printer)
        if not painter.isActive():
            self._end(sel)
            raise RuntimeError("Nao foi possivel iniciar a impressao (impressora indisponivel).")
        try:
            painter.scale(painter.device().logicalDpiX() / 25.4, painter.device().logicalDpiY() / 25.4)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
            painter.fillRect(QRectF(0, 0, pw, ph), QColor("#FFFFFF"))
            painter.translate(ox, oy)
            painter.scale(f, f)
            src = QRectF(0, 0, W, H)
            scene.render(painter, src, src, Qt.AspectRatioMode.IgnoreAspectRatio)
        finally:
            painter.end()
            self._end(sel)
        if abs(f - 1.0) > 1e-3:
            win.cli.log("AVISO: papel da impressora (%.0f x %.0f mm) difere do layout (%.0f x %.0f mm); "
                        "fator %.3f aplicado - as escalas dos viewports mudam." % (pw, ph, W, H, f))
        return None

    # ------------------------------------------------------------ acoes
    def _preview(self):
        try:
            if not self._has_content():
                QMessageBox.information(self, "VitaCAD", "Area de impressao vazia.")
                return
            printer = self._make_printer()
            dlg = QPrintPreviewDialog(printer, self)
            self._preview_dlg = dlg
            dlg.paintRequested.connect(self._safe_paint)
            dlg.resize(1100, 800)
            dlg.exec()
        except Exception as exc:                  # noqa: BLE001
            self.win.cli.log("Erro na pre-visualizacao: %s" % exc)
            QMessageBox.warning(self, "VitaCAD", "Erro na pre-visualizacao:\n%s" % exc)

    def _safe_paint(self, printer):
        try:
            self._paint(printer)
        except Exception as exc:                  # noqa: BLE001
            self.win.cli.log("Erro ao renderizar: %s" % exc)

    def _do_print(self):
        try:
            if not self._has_content():
                QMessageBox.information(self, "VitaCAD", "Area de impressao vazia.")
                return
            lay = self._layout()
            tag = ("layout %s" % lay.name) if lay is not None else None
            if self.cb_printer.currentText() == PDF_LABEL:
                dp = getattr(self.win, "_doc_path", None)
                base = os.path.splitext(os.path.basename(dp))[0] if dp else "planta"
                if lay is not None:
                    base += "_" + lay.name
                path, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Salvar PDF", base + ".pdf", "PDF (*.pdf)")
                if not path:
                    return
                if not path.lower().endswith(".pdf"):
                    path += ".pdf"
                n = self._paint(self._make_printer(pdf_path=path))
                self.win.cli.log("PDF gerado: %s (%s)" % (path, tag or "escala " + PS.scale_label(n)))
            else:
                n = self._paint(self._make_printer())
                self.win.cli.log("Enviado para %s (%s)" % (self.cb_printer.currentText(),
                                                           tag or "escala " + PS.scale_label(n)))
            self.accept()
        except Exception as exc:                  # noqa: BLE001
            self.win.cli.log("Erro ao imprimir: %s" % exc)
            QMessageBox.warning(self, "VitaCAD", "Erro ao imprimir:\n%s" % exc)
