"""VitaCAD FASE 2 DIMENSOR - painel (SHP, retificacao, SIG, ONR, vistoria, croqui)."""
from __future__ import annotations

import os

from PySide6.QtCore import Qt, QUrl, Signal
from PySide6.QtGui import QDesktopServices, QImage
from PySide6.QtWidgets import (QComboBox, QDoubleSpinBox, QFileDialog, QFormLayout,
                               QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton,
                               QScrollArea, QTabWidget, QTextEdit, QVBoxLayout, QWidget)

from core import shp as shp_mod
from model import rectify, sig_advanced


def _sp(v=0.0, dec=4):
    w = QDoubleSpinBox()
    w.setRange(-1e12, 1e12)
    w.setDecimals(dec)
    w.setValue(float(v))
    w.setKeyboardTracking(False)
    return w


class Dimensor2Panel(QWidget):
    changed = Signal()

    def __init__(self, model, adapter, commands, viewport, window=None, parent=None):
        super().__init__(parent)
        self.model, self.adapter = model, adapter
        self.commands, self.viewport, self.window = commands, viewport, window
        self._report = ""
        self._fit = None
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        h = QLabel("VITACAD DIMENSOR - FASE 2")
        h.setObjectName("h1")
        root.addWidget(h)
        self.tabs = QTabWidget()
        root.addWidget(self.tabs, 3)
        self.tabs.addTab(self._tab_shp(), "Shapefile")
        self.tabs.addTab(self._tab_rect(), "Retificacao")
        self.tabs.addTab(self._tab_sig(), "SIG avancado")
        self.tabs.addTab(self._tab_onr(), "ONR / Vistoria")
        self.tabs.addTab(self._tab_croqui(), "Croqui")
        self.tabs.addTab(self._tab_export(), "Exportar")
        self.out = QTextEdit()
        self.out.setReadOnly(True)
        root.addWidget(self.out, 2)

    def _log(self, m):
        self.commands.cli.log(m)

    def _show(self, txt):
        self._report = txt
        self.out.setPlainText(txt)

    def _sync(self, ids=None):
        if ids:
            for i in ids:
                self.adapter.add(i)
        else:
            self.adapter.rebuild()
        self.viewport.viewport().update()
        self.changed.emit()

    def _sel_poly(self):
        for eid in sorted(self.adapter.selected):
            e = self.model.entities.get(eid)
            if e is not None and e.kind in ("polyline", "hatch") and len(e.points) >= 3:
                return [(p[0], p[1]) for p in e.points]
        return None

    def _reg(self):
        r = getattr(self.model, "registry", None)
        if r is None:
            raise ValueError("Modulo Legal (SIG) nao instalado: aplique o patch Legal primeiro.")
        return r

    def _cur_parcel(self):
        r = self._reg()
        k = self.cb_key.currentText()
        p = r.get(k) if k else None
        if p is None:
            keys = r.keys()
            p = r.get(keys[0]) if keys else None
        return p

    def _fill_keys(self):
        try:
            keys = self._reg().keys()
        except Exception:
            keys = []
        for cb in (self.cb_key, self.cb_a, self.cb_b):
            cur = cb.currentText()
            cb.blockSignals(True)
            cb.clear()
            cb.addItems(keys)
            if cur:
                cb.setCurrentText(cur)
            cb.blockSignals(False)

    # ------------------------------------------------------------- 1. SHP
    def _tab_shp(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        f = QFormLayout()
        self.shp_path = QLineEdit()
        self.shp_zone = _sp(23, 0)
        f.addRow(QLabel("Arquivo .shp"), self.shp_path)
        f.addRow(QLabel("Fuso (importacao)"), self.shp_zone)
        lay.addLayout(f)
        for txt, fn, obj in (("Escolher arquivo...", self._shp_pick, ""),
                             ("Importar SHP -> SIG", self._shp_in, "accent"),
                             ("Exportar SIG -> SHP", self._shp_out, ""),
                             ("Exportar selecao -> SHP", self._shp_sel, "")):
            b = QPushButton(txt)
            if obj:
                b.setObjectName(obj)
            b.clicked.connect(lambda _=False, f2=fn: f2())
            lay.addWidget(b)
        lay.addStretch(1)
        return w

    def _shp_pick(self):
        p, _ = QFileDialog.getOpenFileName(self, "VitaCAD - Shapefile", "", "Shapefile (*.shp)")
        if p:
            self.shp_path.setText(p)

    def _shp_in(self):
        path = self.shp_path.text().strip()
        if not os.path.isfile(path):
            self._show("Informe um .shp valido.")
            return
        try:
            data = shp_mod.read_shp(path)
        except Exception as exc:
            self._show("Falha SHP: " + str(exc))
            return
        r = self._reg()
        self.commands.push_undo()
        n = 0
        ids = []
        for i, rings in enumerate(data["geoms"]):
            if not rings:
                continue
            poly = rings[0]
            at = data["attrs"][i] if i < len(data["attrs"]) else {}
            key, ii = self.model.register_polygon(
                poly, str(at.get("MATRICULA") or ("SHP_" + str(i + 1))),
                proprietario=str(at.get("PROPRIET", "")),
                municipio=str(at.get("MUNICIPIO", "")), uf=str(at.get("UF", "")),
                datum=str(at.get("DATUM", "SIRGAS2000")),
                zone=int(at.get("FUSO", self.shp_zone.value()) or 23))
            ids.extend(ii)
            n += 1
        self._sync(ids)
        self._fill_keys()
        self.viewport.zoom_extents()
        self._show("SHP importado: " + str(n) + " imoveis | tipo " + str(data["type"]))

    def _shp_out(self):
        p, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Exportar SHP", "mosaico.shp",
                                           "Shapefile (*.shp)")
        if not p:
            return
        r = self._reg()
        polys, recs = [], []
        for k in r.keys():
            q = r.get(k)
            if len(q.perimeter) < 3:
                continue
            polys.append(q.perimeter)
            recs.append({"MATRICULA": q.matricula, "AREA_M2": q.area_m2,
                         "PROPRIET": q.proprietario, "MUNICIPIO": q.municipio,
                         "UF": q.uf, "DATUM": q.datum, "FUSO": q.zone})
        if not polys:
            self._show("SIG vazio.")
            return
        n = shp_mod.write_shp(p, polys, recs)
        self._show("SHP exportado: " + str(n) + " poligonos (.shp/.shx/.dbf/.prj)")

    def _shp_sel(self):
        poly = self._sel_poly()
        if poly is None:
            self._show("Selecione um poligono.")
            return
        p, _ = QFileDialog.getSaveFileName(self, "VitaCAD - SHP da selecao", "selecao.shp",
                                           "Shapefile (*.shp)")
        if p:
            from model.topology import area
            shp_mod.write_shp(p, [poly], [{"MATRICULA": "SELECAO", "AREA_M2": area(poly)}])
            self._show("SHP da selecao exportado.")

    # -------------------------------------------------------- 2. RETIFICACAO
    def _tab_rect(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        f = QFormLayout()
        self.cb_a = QComboBox()
        self.cb_b = QComboBox()
        self.rc_tol = _sp(0.10, 3)
        self.rc_ang = _sp(0.05, 4)
        self.rc_fit = _sp(0.50, 3)
        self.rc_scale = QComboBox()
        self.rc_scale.addItems(["sem escala", "com escala"])
        f.addRow(QLabel("Descricao (matricula)"), self.cb_a)
        f.addRow(QLabel("Levantamento"), self.cb_b)
        f.addRow(QLabel("Tolerancia linear (m)"), self.rc_tol)
        f.addRow(QLabel("Tolerancia angular (graus)"), self.rc_ang)
        f.addRow(QLabel("Tolerancia pareamento (m)"), self.rc_fit)
        f.addRow(QLabel("Ajuste"), self.rc_scale)
        lay.addLayout(f)
        for txt, fn, obj in (("Comparar perimetros", self._rc_run, "accent"),
                             ("Calcular encaixe", self._rc_fit, ""),
                             ("Aplicar encaixe na descricao", self._rc_apply, ""),
                             ("Marcar divergencias no desenho", self._rc_mark, "")):
            b = QPushButton(txt)
            if obj:
                b.setObjectName(obj)
            b.clicked.connect(lambda _=False, f2=fn: f2())
            lay.addWidget(b)
        lay.addStretch(1)
        return w

    def _rc_pair(self):
        r = self._reg()
        a = r.get(self.cb_a.currentText())
        b = r.get(self.cb_b.currentText())
        if a is None or b is None:
            raise ValueError("Selecione as duas matriculas (A descricao, B levantamento).")
        return a, b

    def _rc_run(self):
        try:
            a, b = self._rc_pair()
        except Exception as exc:
            self._show(str(exc))
            return
        cmp_res = rectify.compare_perimeters(a.perimeter, b.perimeter,
                                             self.rc_tol.value(), self.rc_ang.value())
        self._cmp = cmp_res
        self._show(rectify.rectification_report(cmp_res, self._fit))

    def _rc_fit(self):
        try:
            a, b = self._rc_pair()
        except Exception as exc:
            self._show(str(exc))
            return
        fit = rectify.fit_vertices(a.perimeter, b.perimeter, self.rc_fit.value(),
                                   self.rc_scale.currentText() == "com escala")
        if fit is None:
            self._show("Pares homologos insuficientes (aumente a tolerancia).")
            return
        self._fit = fit
        cmp_res = getattr(self, "_cmp", None) or rectify.compare_perimeters(
            a.perimeter, b.perimeter, self.rc_tol.value(), self.rc_ang.value())
        self._show(rectify.rectification_report(cmp_res, fit))

    def _rc_apply(self):
        if self._fit is None:
            self._rc_fit()
        if self._fit is None:
            return
        r = self._reg()
        a = r.get(self.cb_a.currentText())
        if a is None:
            return
        self.commands.push_undo()
        a.perimeter = rectify.apply_fit(a.perimeter, self._fit)
        from model.topology import area
        a.area_m2 = area(a.perimeter)
        ids = self.model.draw_perimeter(a.perimeter, layer="ANALISE_ENCAIXE") \
            if hasattr(self.model, "draw_perimeter") else []
        self._sync(ids)
        self._show("Encaixe aplicado em " + a.label() + " | RMS " + f"{self._fit['rms']:.4f}" + " m")

    def _rc_mark(self):
        cmp_res = getattr(self, "_cmp", None)
        if cmp_res is None:
            self._rc_run()
            cmp_res = getattr(self, "_cmp", None)
        if cmp_res is None:
            return
        try:
            a, _b = self._rc_pair()
        except Exception:
            return
        self.commands.push_undo()
        ids = []
        for row in cmp_res["rows"]:
            if row["ok"]:
                continue
            k = row["lado"] - 1
            if 0 <= k < len(a.perimeter):
                ids += self.model.mark_divergence(a.perimeter[k], "L" + str(row["lado"]))
        self.model.divergences.append({"lados": [r["lado"] for r in cmp_res["rows"] if not r["ok"]]})
        self._sync(ids)
        self._log("Divergencias marcadas: " + str(len(ids) // 3))

    # ------------------------------------------------------------- 3. SIG
    def _tab_sig(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        f = QFormLayout()
        self.cb_key = QComboBox()
        self.sg_cell = _sp(200.0, 1)
        self.sg_x = _sp(0.0, 3)
        self.sg_y = _sp(0.0, 3)
        f.addRow(QLabel("Matricula foco"), self.cb_key)
        f.addRow(QLabel("Celula do indice (m)"), self.sg_cell)
        f.addRow(QLabel("Busca espacial X"), self.sg_x)
        f.addRow(QLabel("Busca espacial Y"), self.sg_y)
        lay.addLayout(f)
        for txt, fn, obj in (("Construir indice espacial", self._sg_index, "accent"),
                             ("Buscar imovel no ponto", self._sg_at, ""),
                             ("Vizinhos da matricula foco", self._sg_near, ""),
                             ("Relatorio gerencial", self._sg_report, ""),
                             ("Atualizar lista de matriculas", self._fill_keys, "")):
            b = QPushButton(txt)
            if obj:
                b.setObjectName(obj)
            b.clicked.connect(lambda _=False, f2=fn: f2())
            lay.addWidget(b)
        lay.addStretch(1)
        return w

    def _sg_index(self):
        r = self._reg()
        idx = sig_advanced.SpatialIndex(self.sg_cell.value())
        n = idx.build([(k, r.get(k).perimeter) for k in r.keys()])
        self._idx = idx
        self._show("Indice espacial: " + str(n) + " imoveis | celula "
                   + str(self.sg_cell.value()) + " m | baldes " + str(len(idx.grid)))

    def _sg_at(self):
        if getattr(self, "_idx", None) is None:
            self._sg_index()
        hits = self._idx.at((self.sg_x.value(), self.sg_y.value()))
        self._show("Busca espacial: " + (", ".join(hits) if hits else "nenhum imovel no ponto"))

    def _sg_near(self):
        r = self._reg()
        k = self.cb_key.currentText()
        if not k:
            self._show("Selecione a matricula foco.")
            return
        nb = r.neighbors(k)
        L = ["VIZINHOS DE " + k, "Matricula,Sobreposicao_m2,Cruzamentos"]
        for key, ar, nc in nb:
            L.append(key + "," + f"{ar:.3f}" + "," + str(nc))
        self._show(chr(10).join(L))

    def _sg_report(self):
        self._show(sig_advanced.managerial_report(self._reg()))

    # ------------------------------------------------------- 4. ONR/VISTORIA
    def _tab_onr(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(QLabel("Pacote offline para RIB/SAEC (sem envio automatico)"))
        for txt, fn, obj in (("Gerar pacote ONR (JSON)", self._onr_json, "accent"),
                             ("Gerar pacote ONR (XML)", self._onr_xml, ""),
                             ("Gerar KML de vistoria", self._vis_kml, ""),
                             ("Abrir Google Maps no centroide", self._vis_maps, ""),
                             ("Abrir Google Earth no centroide", self._vis_earth, "")):
            b = QPushButton(txt)
            if obj:
                b.setObjectName(obj)
            b.clicked.connect(lambda _=False, f2=fn: f2())
            lay.addWidget(b)
        lay.addStretch(1)
        return w

    def _onr_json(self):
        p = self._cur_parcel()
        if p is None:
            self._show("SIG vazio.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Pacote ONR",
                                              (p.label() or "imovel") + "_onr.json",
                                              "JSON (*.json)")
        if path:
            obj = sig_advanced.onr_payload(p, p.zone)
            sig_advanced.save_json(path, obj)
            self._show("Pacote ONR gerado: " + path + chr(10)
                       + "Vertices: " + str(len(obj["vertices"])) + chr(10)
                       + "Submissao ao RIB/SAEC deve ser feita pelo usuario autenticado.")

    def _onr_xml(self):
        p = self._cur_parcel()
        if p is None:
            return
        path, _ = QFileDialog.getSaveFileName(self, "VitaCAD - ONR XML",
                                              (p.label() or "imovel") + "_onr.xml", "XML (*.xml)")
        if path:
            with open(path, "wb") as fh:
                fh.write(sig_advanced.onr_xml(p, p.zone).encode("utf-8"))
            self._show("XML ONR gerado: " + path)

    def _vis_kml(self):
        p = self._cur_parcel()
        if p is None:
            return
        path, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Vistoria KML",
                                              (p.label() or "imovel") + "_vistoria.kml",
                                              "KML (*.kml)")
        if path:
            txt, lat, lon = sig_advanced.vistoria_kml(p, p.zone)
            with open(path, "wb") as fh:
                fh.write(txt.encode("utf-8"))
            self._show("KML de vistoria: " + path + chr(10)
                       + "Centroide lat/lon: " + f"{lat:.8f}" + " / " + f"{lon:.8f}")

    def _open_url(self, which):
        p = self._cur_parcel()
        if p is None or len(p.perimeter) < 3:
            self._show("Selecione um imovel no SIG.")
            return
        _txt, lat, lon = sig_advanced.vistoria_kml(p, p.zone)
        url = sig_advanced.maps_url(lat, lon) if which == "maps" else sig_advanced.earth_url(lat, lon)
        QDesktopServices.openUrl(QUrl(url))
        self._show("Abrindo navegador externo:" + chr(10) + url + chr(10)
                   + "(requer internet no navegador; o VitaCAD nao baixa imagens)")

    def _vis_maps(self):
        self._open_url("maps")

    def _vis_earth(self):
        self._open_url("earth")

    # ----------------------------------------------------------- 5. CROQUI
    def _tab_croqui(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        f = QFormLayout()
        self.cq_x = _sp(0.0, 3)
        self.cq_y = _sp(0.0, 3)
        self.cq_h = _sp(6.0, 2)
        self.cq_label = QLineEdit("AREA SOBREPOSTA")
        f.addRow(QLabel("Origem X"), self.cq_x)
        f.addRow(QLabel("Origem Y"), self.cq_y)
        f.addRow(QLabel("Altura base"), self.cq_h)
        f.addRow(QLabel("Rotulo da seta"), self.cq_label)
        lay.addLayout(f)
        for txt, fn, obj in (("Seta para o poligono selecionado", self._cq_arrow, "accent"),
                             ("Quadro de areas do SIG", self._cq_table, ""),
                             ("Legenda de analise", self._cq_legend, "")):
            b = QPushButton(txt)
            if obj:
                b.setObjectName(obj)
            b.clicked.connect(lambda _=False, f2=fn: f2())
            lay.addWidget(b)
        lay.addStretch(1)
        return w

    def _cq_arrow(self):
        poly = self._sel_poly()
        if poly is None:
            self._show("Selecione o poligono alvo.")
            return
        cx = sum(p[0] for p in poly) / len(poly)
        cy = sum(p[1] for p in poly) / len(poly)
        self.commands.push_undo()
        ids = self.model.arrow((self.cq_x.value(), self.cq_y.value()), (cx, cy), self.cq_h.value())
        ids.append(self.model._txt("CROQUI_LEGENDA",
                                   (self.cq_x.value(), self.cq_y.value() + self.cq_h.value()),
                                   self.cq_label.text(), self.cq_h.value() * 0.6))
        self._sync(ids)
        self._show("Seta de croqui inserida.")

    def _cq_table(self):
        r = self._reg()
        rows = [(k, r.get(k).area_m2) for k in r.keys()]
        if not rows:
            self._show("SIG vazio.")
            return
        self.commands.push_undo()
        ids = self.model.area_table(rows, (self.cq_x.value(), self.cq_y.value()), self.cq_h.value())
        self._sync(ids)
        self._show("Quadro de areas inserido: " + str(len(rows)) + " imoveis.")

    def _cq_legend(self):
        entries = [("Perimetro analisado", "LEGAL_PERIMETRO"),
                   ("Sobreposicao", "LEGAL_SOBREPOSICAO"),
                   ("Lacuna", "LEGAL_LACUNA"),
                   ("Divergencia", "ANALISE_DIVERGENCIA"),
                   ("Encaixe ajustado", "ANALISE_ENCAIXE")]
        self.commands.push_undo()
        ids = self.model.legend_box(entries, (self.cq_x.value(), self.cq_y.value()),
                                    self.cq_h.value())
        self._sync(ids)
        self._show("Legenda de analise inserida.")

    # ----------------------------------------------------------- 6. EXPORT
    def _tab_export(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(QLabel("Exportar mapa / relatorio"))
        for txt, fn in (("Mapa PNG", lambda: self._ex_img("PNG")),
                        ("Mapa JPG", lambda: self._ex_img("JPG")),
                        ("Mapa TIF", lambda: self._ex_img("TIF")),
                        ("Relatorio TXT", self._ex_txt)):
            b = QPushButton(txt)
            b.clicked.connect(lambda _=False, f2=fn: f2())
            lay.addWidget(b)
        lay.addStretch(1)
        return w

    def _ex_img(self, fmt):
        ext = {"PNG": "png", "JPG": "jpg", "TIF": "tif"}[fmt]
        path, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Mapa", "mapa." + ext,
                                              fmt + " (*." + ext + ")")
        if not path:
            return
        if hasattr(self.window, "grips"):
            self.window.grips.clear()
        pm = self.viewport.viewport().grab()
        ok = pm.save(path, fmt)
        if hasattr(self.window, "grips"):
            self.window.grips.sync(self.adapter.selected)
        self._show(("Mapa " + fmt + " exportado: " + path) if ok else "Falha ao exportar imagem.")

    def _ex_txt(self):
        path, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Relatorio", "laudo.txt",
                                              "Texto (*.txt);;CSV (*.csv)")
        if path:
            with open(path, "wb") as fh:
                fh.write(self._report.encode("utf-8"))
            self._show("Relatorio salvo: " + path)
