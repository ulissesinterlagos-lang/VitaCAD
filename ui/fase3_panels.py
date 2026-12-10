"""VitaCAD FASE 3 - painel: espiral, superelevacao, intersecao, caderneta,
serial, curvas/estilos, mosaico, fila SIGEF/ONR, DXF R2000."""
from __future__ import annotations

import math
import os

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QTransform
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDoubleSpinBox, QFileDialog,
                               QFormLayout, QFrame, QHBoxLayout, QLabel, QLineEdit,
                               QPushButton, QScrollArea, QSpinBox, QTabWidget,
                               QTextEdit, QVBoxLayout, QWidget)

from core import dxf2000, fieldbook, serial_link, sigef_client, tiles
from model import clothoid, intersection, superelev


def _sp(v=0.0, dec=4, lo=-1e12, hi=1e12):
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


class Fase3Panel(QWidget):
    changed = Signal()

    def __init__(self, model, adapter, commands, viewport, window=None, parent=None):
        super().__init__(parent)
        self.model, self.adapter = model, adapter
        self.commands, self.viewport, self.window = commands, viewport, window
        self.queue = sigef_client.JobQueue()
        self.cache = tiles.TileCache()
        self._report = ""
        self._last_scs = None
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        h = QLabel("VITACAD - FASE 3")
        h.setObjectName("h1")
        root.addWidget(h)
        self.tabs = QTabWidget()
        root.addWidget(self.tabs, 3)
        for w, name in ((self._t_spiral(), "Espiral"),
                        (self._t_super(), "Superelevacao"),
                        (self._t_inter(), "Intersecao"),
                        (self._t_book(), "Caderneta"),
                        (self._t_serial(), "Descarregamento"),
                        (self._t_annot(), "Curvas / Estilos"),
                        (self._t_tiles(), "Mosaico"),
                        (self._t_sigef(), "SIGEF / ONR"),
                        (self._t_dxf(), "DXF R2000")):
            self.tabs.addTab(w, name)
        self.out = QTextEdit()
        self.out.setReadOnly(True)
        root.addWidget(self.out, 2)
        r = QHBoxLayout()
        r.addWidget(_btn("Salvar TXT", lambda: self._save("txt")))
        r.addWidget(_btn("Salvar CSV", lambda: self._save("csv")))
        root.addLayout(r)

    def _show(self, t):
        self._report = t or "(sem saida)"
        self.out.setPlainText(self._report)

    def _save(self, ext):
        p, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Relatorio",
                                           "fase3." + ext, ext.upper() + " (*." + ext + ")")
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

    def _sel_poly(self, closed=False):
        for eid in sorted(self.adapter.selected):
            e = self.model.entities.get(eid)
            if e is not None and e.kind in ("polyline", "hatch", "line"):
                if len(e.points) >= (3 if closed else 2):
                    return [(p[0], p[1]) for p in e.points]
        return None

    def _sel_two_axes(self):
        out = []
        for eid in sorted(self.adapter.selected):
            e = self.model.entities.get(eid)
            if e is not None and e.kind in ("polyline", "line") and len(e.points) >= 2:
                out.append([(p[0], p[1]) for p in e.points])
        return out[:2]

    def _wrap(self, inner):
        sc = QScrollArea()
        sc.setWidgetResizable(True)
        sc.setFrameShape(QFrame.Shape.NoFrame)
        sc.setWidget(inner)
        return sc

    # ---------------------------------------------------------- 1 ESPIRAL
    def _t_spiral(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        f = QFormLayout()
        self.sp_R = _sp(300.0, 3)
        self.sp_Ls = _sp(80.0, 3)
        self.sp_delta = _sp(60.0, 4)
        self.sp_pi = _sp(1000.0, 3)
        self.sp_az = _sp(45.0, 4)
        self.sp_e = _sp(0.0, 3)
        self.sp_n = _sp(0.0, 3)
        self.sp_step = _sp(5.0, 2)
        self.sp_side = QComboBox()
        self.sp_side.addItems(["direita", "esquerda"])
        for lb, wd in (("Raio R (m)", self.sp_R), ("Ls espiral (m)", self.sp_Ls),
                       ("Delta (graus)", self.sp_delta), ("Estaca PI", self.sp_pi),
                       ("Azimute entrada", self.sp_az), ("PI Este", self.sp_e),
                       ("PI Norte", self.sp_n), ("Passo (m)", self.sp_step),
                       ("Lado", self.sp_side)):
            f.addRow(QLabel(lb), wd)
        lay.addLayout(f)
        lay.addWidget(_btn("Calcular espiral-curva-espiral", self._do_spiral, "accent"))
        lay.addWidget(_btn("Desenhar alinhamento", self._draw_spiral))
        lay.addStretch(1)
        return self._wrap(w)

    def _do_spiral(self):
        side = 1.0 if self.sp_side.currentIndex() == 0 else -1.0
        res = clothoid.scs_report((self.sp_e.value(), self.sp_n.value()),
                                  self.sp_az.value(), self.sp_pi.value(),
                                  self.sp_R.value(), self.sp_Ls.value(),
                                  self.sp_delta.value(), side, self.sp_step.value())
        if res is None:
            self._show("Delta insuficiente para duas espirais (Delta > 2*theta_s).")
            return
        self._last_scs = res
        self._show(clothoid.clothoid_report(res))

    def _draw_spiral(self):
        if self._last_scs is None:
            self._do_spiral()
        if self._last_scs is None:
            return
        self.commands.push_undo()
        ids = self.model.draw_alignment("SCS", self._last_scs)
        self._sync(ids)
        self.viewport.zoom_extents()
        self.commands.cli.log("Alinhamento espiral-curva-espiral desenhado.")

    # ------------------------------------------------------ 2 SUPERELEVACAO
    def _t_super(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        f = QFormLayout()
        self.su_R = _sp(300.0, 3)
        self.su_V = _sp(60.0, 1)
        self.su_lanes = _si(2, 1, 8)
        self.su_emax = _sp(8.0, 2)
        self.su_crown = _sp(-2.0, 2)
        self.su_len = _sp(400.0, 2)
        self.su_step = _sp(10.0, 2)
        for lb, wd in (("Raio (m)", self.su_R), ("Velocidade (km/h)", self.su_V),
                       ("Faixas", self.su_lanes), ("e max (%)", self.su_emax),
                       ("Abaulamento normal (%)", self.su_crown),
                       ("Comprimento eixo (m)", self.su_len),
                       ("Passo tabela (m)", self.su_step)):
            f.addRow(QLabel(lb), wd)
        lay.addLayout(f)
        lay.addWidget(_btn("Calcular superelevacao / superlargura", self._do_super, "accent"))
        lay.addWidget(QLabel("Usa TS/SC/CS/ST do ultimo alinhamento calculado."))
        lay.addStretch(1)
        return self._wrap(w)

    def _do_super(self):
        R = self.su_R.value()
        V = self.su_V.value()
        lanes = self.su_lanes.value()
        e = superelev.superelev(R, V, self.su_emax.value())
        if self._last_scs is not None:
            st = self._last_scs["estacas"]
            ts, sc, cs, stt = st["TS"], st["SC"], st["CS"], st["ST"]
            base = ts
            length = stt - ts
        else:
            base = 0.0
            length = self.su_len.value()
            Lrun = superelev.runoff_length(V, e, lanes)
            ts, sc = base + Lrun * 0.2, base + Lrun
            cs, stt = base + length - Lrun, base + length - Lrun * 0.2
        res = superelev.superelev_table(length, ts - base, sc - base, cs - base,
                                        stt - base, e, self.su_crown.value(),
                                        self.su_step.value(), R, V, lanes)
        self._show(superelev.superelev_report(res, e, V, R, lanes))

    # -------------------------------------------------------- 3 INTERSECAO
    def _t_inter(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        f = QFormLayout()
        self.in_R = _sp(8.0, 3)
        self.in_turn = _sp(12.0, 3)
        self.in_wb = _sp(6.0, 3)
        self.in_exit = _sp(90.0, 3)
        for lb, wd in (("Raio de guia (m)", self.in_R),
                       ("Raio de giro (m)", self.in_turn),
                       ("Entre-eixos veiculo (m)", self.in_wb),
                       ("Azimute saida giro", self.in_exit)):
            f.addRow(QLabel(lb), wd)
        lay.addLayout(f)
        lay.addWidget(QLabel("Selecione DOIS eixos (polilinhas/linhas) no desenho."))
        lay.addWidget(_btn("Calcular concordancias de canto", self._do_inter, "accent"))
        lay.addWidget(_btn("Desenhar concordancias", self._draw_inter))
        lay.addWidget(_btn("Caminho de giro no cruzamento", self._do_turn))
        lay.addStretch(1)
        self._inter = None
        return self._wrap(w)

    def _do_inter(self):
        axes = self._sel_two_axes()
        if len(axes) < 2:
            self._show("Selecione dois eixos.")
            return
        res = intersection.intersection_returns(axes[0], axes[1], self.in_R.value())
        if res is None:
            self._show("Eixos paralelos ou invalidos.")
            return
        self._inter = res
        self._show(intersection.intersection_report(res, self.in_R.value()))

    def _draw_inter(self):
        if self._inter is None:
            self._do_inter()
        if self._inter is None:
            return
        self.commands.push_undo()
        ids = []
        for f in self._inter["concordancias"]:
            ids.append(self.model._poly("VIA_INTERSECAO", f["points"], False))
        self._sync(ids)

    def _do_turn(self):
        if self._inter is None:
            self._do_inter()
        if self._inter is None:
            return
        c = self._inter["centro"]
        tp = intersection.turn_path(c, 0.0, self.in_exit.value(),
                                    self.in_turn.value(), self.in_wb.value())
        self.commands.push_undo()
        ids = [self.model._poly("VIA_GIRO", tp["dianteiro"], False),
               self.model._poly("VIA_GIRO", tp["traseiro"], False)]
        self._sync(ids)
        self._show("CAMINHO DE GIRO" + chr(10)
                   + "Raio," + f"{tp['raio']:.3f}" + chr(10)
                   + "Arraste," + f"{tp['arraste']:.3f}" + chr(10)
                   + "Delta," + f"{tp['delta_deg']:.3f}")

    # --------------------------------------------------------- 4 CADERNETA
    def _t_book(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        f = QFormLayout()
        self.bk_path = QLineEdit()
        self.bk_fmt = QComboBox()
        self.bk_fmt.addItems(["AUTO", "SDR33", "GTS7", "NIKON", "JOBXML",
                              "LANDXML", "GSI", "CSV"])
        self.bk_prefix = QLineEdit()
        self.bk_st_e = _sp(0.0, 3)
        self.bk_st_n = _sp(0.0, 3)
        self.bk_st_z = _sp(0.0, 3)
        self.bk_orient = _sp(0.0, 4)
        f.addRow(QLabel("Arquivo"), self.bk_path)
        f.addRow(QLabel("Formato"), self.bk_fmt)
        f.addRow(QLabel("Prefixo pontos"), self.bk_prefix)
        f.addRow(QLabel("Estacao E (reducao)"), self.bk_st_e)
        f.addRow(QLabel("Estacao N"), self.bk_st_n)
        f.addRow(QLabel("Estacao Z"), self.bk_st_z)
        f.addRow(QLabel("Azimute orientacao"), self.bk_orient)
        lay.addLayout(f)
        lay.addWidget(_btn("Escolher arquivo...", self._bk_pick))
        lay.addWidget(_btn("Importar caderneta", self._bk_import, "accent"))
        lay.addWidget(_btn("Reduzir observacoes polares", self._bk_reduce))
        lay.addWidget(_btn("Exportar LandXML", lambda: self._bk_export("xml")))
        lay.addWidget(_btn("Exportar SDR33", lambda: self._bk_export("sdr")))
        lay.addStretch(1)
        self._bk = None
        return self._wrap(w)

    def _bk_pick(self):
        p, _ = QFileDialog.getOpenFileName(self, "VitaCAD - Caderneta", "",
                                           "Cadernetas (*.txt *.csv *.sdr *.raw *.gsi "
                                           "*.xml *.job *.jxl *.dat);;Todos (*.*)")
        if p:
            self.bk_path.setText(p)

    def _bk_import(self):
        path = self.bk_path.text().strip()
        if not os.path.isfile(path):
            self._show("Informe um arquivo valido.")
            return
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            txt = fh.read()
        fmt = self.bk_fmt.currentText()
        res = fieldbook.parse_any(txt, path, None if fmt == "AUTO" else fmt)
        self._bk = res
        rows = list(res["points"])
        if not rows:
            self._show("Formato " + res["format"] + ": 0 pontos. "
                       + str(len(res["errors"])) + " erros. Use 'Reduzir observacoes'.")
            return
        self.commands.push_undo()
        pref = self.bk_prefix.text().strip()
        if hasattr(self.model, "import_points"):
            n = self.model.import_points(rows, pref)
        else:
            n = 0
            for r in rows:
                self.model.add_survey_point(pref + r["name"], r["x"], r["y"],
                                            r["z"], r["code"], r["desc"])
                n += 1
        self.model.add_observations(res["obs"], os.path.basename(path))
        self._sync()
        self.viewport.zoom_extents()
        self._show("CADERNETA " + res["format"] + chr(10)
                   + "Pontos importados," + str(n) + chr(10)
                   + "Observacoes," + str(len(res["obs"])) + chr(10)
                   + "Linhas com erro," + str(len(res["errors"])))

    def _bk_reduce(self):
        if self._bk is None:
            self._show("Importe a caderneta primeiro.")
            return
        rows = fieldbook.observations_to_points(
            self._bk, (self.bk_st_e.value(), self.bk_st_n.value()),
            self.bk_st_z.value(), self.bk_orient.value())
        if not rows:
            self._show("Nenhuma observacao polar reduzivel.")
            return
        self.commands.push_undo()
        if hasattr(self.model, "import_points"):
            n = self.model.import_points(rows, self.bk_prefix.text().strip())
        else:
            n = len(rows)
        self._sync()
        self.viewport.zoom_extents()
        self._show("Observacoes reduzidas a coordenadas: " + str(n) + " pontos.")

    def _bk_export(self, ext):
        pts = []
        if hasattr(self.model, "point_list"):
            for p in self.model.point_list():
                pts.append({"name": p.name, "x": p.x, "y": p.y, "z": p.z,
                            "code": p.code, "desc": p.desc})
        if not pts:
            self._show("Sem pontos topograficos para exportar.")
            return
        p, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Exportar",
                                           "pontos." + ext, ext.upper() + " (*." + ext + ")")
        if not p:
            return
        txt = (fieldbook.export_landxml(pts) if ext == "xml"
               else fieldbook.export_sdr33(pts))
        with open(p, "wb") as fh:
            fh.write(txt.encode("utf-8"))
        self._show("Exportado " + str(len(pts)) + " pontos -> " + p)

    # ------------------------------------------------------ 5 DESCARREGAR
    def _t_serial(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        f = QFormLayout()
        self.se_port = QLineEdit()
        self.se_profile = QComboBox()
        self.se_profile.addItems(list(serial_link.PROFILES))
        self.se_baud = _si(9600, 300, 921600)
        self.se_sim = QCheckBox("Modo simulador (sem hardware)")
        self.se_sim.setChecked(True)
        f.addRow(QLabel("Porta"), self.se_port)
        f.addRow(QLabel("Perfil"), self.se_profile)
        f.addRow(QLabel("Baud"), self.se_baud)
        lay.addLayout(f)
        lay.addWidget(self.se_sim)
        self.se_payload = QTextEdit()
        self.se_payload.setPlaceholderText("Cole aqui o dump bruto para simular o equipamento")
        self.se_payload.setMaximumHeight(120)
        lay.addWidget(self.se_payload)
        lay.addWidget(_btn("Listar portas", self._se_ports))
        lay.addWidget(_btn("Descarregar", self._se_download, "accent"))
        lay.addStretch(1)
        return self._wrap(w)

    def _se_ports(self):
        ok = serial_link.available()
        ports = serial_link.list_ports()
        L = ["pyserial disponivel: " + ("SIM" if ok else "NAO"), ""]
        if ports:
            L.append("Porta,Descricao")
            for p in ports:
                L.append(p["device"] + "," + p["desc"])
        else:
            L.append("Nenhuma porta listada. Instale requirements-optional.txt "
                     "para acesso fisico, ou use o modo simulador.")
        self._show(chr(10).join(L))

    def _se_download(self):
        prof = self.se_profile.currentText()
        try:
            if self.se_sim.isChecked():
                link = serial_link.LoopbackLink(self.se_payload.toPlainText())
                txt, fmt = serial_link.download("", prof, link=link)
            else:
                txt, fmt = serial_link.download(self.se_port.text().strip(), prof,
                                                self.se_baud.value())
        except Exception as exc:
            self._show("Falha no descarregamento: " + str(exc))
            return
        if not txt.strip():
            self._show("Nenhum dado recebido (0 bytes).")
            return
        res = fieldbook.parse_any(txt, "", fmt)
        self._bk = res
        n = 0
        if res["points"]:
            self.commands.push_undo()
            if hasattr(self.model, "import_points"):
                n = self.model.import_points(res["points"])
            self._sync()
            self.viewport.zoom_extents()
        self._show("DESCARREGAMENTO " + prof + " (" + res["format"] + ")" + chr(10)
                   + "Bytes," + str(len(txt)) + chr(10)
                   + "Pontos," + str(n) + chr(10)
                   + "Observacoes," + str(len(res["obs"])))

    # --------------------------------------------------- 6 CURVAS/ESTILOS
    def _t_annot(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        f = QFormLayout()
        self.an_iter = _si(2, 0, 6)
        self.an_spacing = _sp(120.0, 2)
        self.an_interval = _sp(1.0, 2)
        self.an_index = _si(5, 0, 20)
        self.an_style = QComboBox()
        self.an_style.addItems(self.model.dimstyles.names())
        for lb, wd in (("Suavizacao (iteracoes)", self.an_iter),
                       ("Espacamento rotulos (m)", self.an_spacing),
                       ("Equidistancia curvas (m)", self.an_interval),
                       ("Mestra a cada", self.an_index),
                       ("Estilo de cota", self.an_style)):
            f.addRow(QLabel(lb), wd)
        lay.addLayout(f)
        lay.addWidget(_btn("Suavizar + rotular curvas do MDT", self._an_smooth, "accent"))
        lay.addWidget(_btn("Aplicar estilo a TODAS as cotas", self._an_style))
        lay.addWidget(_btn("Aplicar estilo a selecao", lambda: self._an_style(True)))
        lay.addStretch(1)
        return self._wrap(w)

    def _an_smooth(self):
        try:
            from model import terrain2
        except Exception:
            self._show("Modulo de terreno (Fase 2) nao instalado.")
            return
        pts = []
        if hasattr(self.model, "surface_points"):
            pts = self.model.surface_points("MDT")
        if not pts and hasattr(self.model, "points_xyz"):
            pts = self.model.points_xyz()
        if len(pts) < 3:
            self._show("Sem pontos 3D suficientes para MDT.")
            return
        poly = self._sel_poly(True)
        tin = terrain2.TIN2(pts, [], 0.0)
        from model.terrain import contours
        levels = contours(tin, self.an_interval.value())
        if not levels:
            self._show("Nenhuma curva gerada.")
            return
        self.commands.push_undo()
        ids = self.model.draw_smoothed_contours(levels, self.an_iter.value(), True,
                                                self.an_spacing.value(),
                                                self.an_index.value())
        self._sync(ids)
        self._show("Curvas suavizadas e rotuladas: " + str(len(ids)) + " entidades.")

    def _an_style(self, only_sel=False):
        name = self.an_style.currentText()
        self.model.dimstyles.current = name
        self.commands.push_undo()
        ids = sorted(self.adapter.selected) if only_sel else None
        n = self.model.apply_dimstyle(ids, name)
        if n == 0:
            self.commands.pop_undo()
            self._show("Nenhuma cota alterada.")
            return
        self._sync()
        self._show("Estilo " + name + " aplicado a " + str(n) + " cotas.")

    # ---------------------------------------------------------- 7 MOSAICO
    def _t_tiles(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        f = QFormLayout()
        self.ti_w = _sp(-46.70, 8)
        self.ti_s = _sp(-23.60, 8)
        self.ti_e = _sp(-46.55, 8)
        self.ti_n = _sp(-23.50, 8)
        self.ti_z = _si(16, 1, 22)
        self.ti_zone = _si(23, 1, 60)
        self.ti_url = QLineEdit()
        self.ti_url.setPlaceholderText("https://servidor/{z}/{x}/{y}.png (opcional)")
        self.ti_net = QCheckBox("Permitir download de rede (exige licenca do provedor)")
        for lb, wd in (("Lon oeste", self.ti_w), ("Lat sul", self.ti_s),
                       ("Lon leste", self.ti_e), ("Lat norte", self.ti_n),
                       ("Zoom", self.ti_z), ("Fuso UTM", self.ti_zone)):
            f.addRow(QLabel(lb), wd)
        f.addRow(QLabel("URL template"), self.ti_url)
        lay.addLayout(f)
        lay.addWidget(self.ti_net)
        lay.addWidget(_btn("Planejar mosaico (offline)", self._ti_plan, "accent"))
        lay.addWidget(_btn("Carregar tiles do cache local", self._ti_load))
        lay.addWidget(_btn("Baixar tiles (opt-in)", self._ti_fetch))
        lay.addStretch(1)
        self._plan = None
        return self._wrap(w)

    def _ti_plan(self):
        plan = tiles.mosaic_plan(self.ti_w.value(), self.ti_s.value(),
                                 self.ti_e.value(), self.ti_n.value(),
                                 self.ti_z.value(), self.ti_zone.value(),
                                 True, "SIRGAS2000", self.cache)
        self._plan = plan
        L = ["PLANO DE MOSAICO XYZ", "Zoom," + str(plan["zoom"]),
             "Tiles," + str(plan["n"]),
             "Em cache," + str(sum(1 for t in plan["tiles"] if t["cached"])),
             "Residuo afim max (m)," + f"{plan['residuo_max_m']:.3f}", "",
             "AVISO: tiles Web Mercator reprojetados por afim local; o residuo",
             "acima quantifica a distorcao. Use zoom >= 15 para precisao metrica.", "",
             "X,Y,Z,Cache"]
        for t in plan["tiles"][:400]:
            L.append(f"{t['x']},{t['y']},{t['z']}," + ("SIM" if t["cached"] else "NAO"))
        self._show(chr(10).join(L))

    def _ti_load(self):
        if self._plan is None:
            self._ti_plan()
        if self.window is None or not hasattr(self.window, "place_tile"):
            self._show("Janela nao suporta posicionamento de raster.")
            return
        n = 0
        ids = []
        for t in self._plan["tiles"]:
            data = self.cache.get(t["x"], t["y"], t["z"])
            if data is None:
                continue
            if self.window.place_tile(data, t["affine"], f"tile_{t['z']}_{t['x']}_{t['y']}"):
                n += 1
                af = t["affine"]
                pts = [(af["dx"], af["dy"]),
                       (af["dx"] + af["m11"] * 256, af["dy"] + af["m12"] * 256),
                       (af["dx"] + af["m11"] * 256 + af["m21"] * 256,
                        af["dy"] + af["m12"] * 256 + af["m22"] * 256),
                       (af["dx"] + af["m21"] * 256, af["dy"] + af["m22"] * 256)]
                ids.append(self.model._poly("MOSAICO_TILES", pts, True))
        self.model.mosaics.append({"zoom": self._plan["zoom"], "tiles": n})
        if ids:
            self._sync(ids)
            self.viewport.zoom_extents()
        self._show("Tiles posicionados do cache: " + str(n))

    def _ti_fetch(self):
        if not self.ti_net.isChecked():
            self._show("Download bloqueado: marque a caixa de opt-in e confirme "
                       "que voce tem direito de uso dos tiles do provedor.")
            return
        if self._plan is None:
            self._ti_plan()
        url = self.ti_url.text().strip()
        if not url:
            self._show("Informe o URL template.")
            return
        got = err = 0
        for t in self._plan["tiles"][:tiles.MAX_TILE_FETCH]:
            if self.cache.has(t["x"], t["y"], t["z"]):
                continue
            try:
                data = tiles.fetch_tile(url, t["x"], t["y"], t["z"],
                                        allow_network=True)
                self.cache.put(t["x"], t["y"], t["z"], data)
                got += 1
            except Exception:
                err += 1
        self._show("Download concluido: " + str(got) + " tiles, " + str(err)
                   + " falhas. Cache: " + str(self.cache.count()) + " arquivos.")

    # ------------------------------------------------------- 8 SIGEF/ONR
    def _t_sigef(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        f = QFormLayout()
        self.sg_key = QLineEdit()
        self.sg_endpoint = QLineEdit()
        self.sg_cert = QLineEdit()
        self.sg_net = QCheckBox("Permitir chamada online (exige certificado)")
        f.addRow(QLabel("Matricula foco"), self.sg_key)
        f.addRow(QLabel("Endpoint"), self.sg_endpoint)
        f.addRow(QLabel("Certificado .pem"), self.sg_cert)
        lay.addLayout(f)
        lay.addWidget(self.sg_net)
        lay.addWidget(_btn("Gerar job SIGEF", lambda: self._sg_job("SIGEF"), "accent"))
        lay.addWidget(_btn("Gerar job ONR", lambda: self._sg_job("ONR")))
        lay.addWidget(_btn("Importar resposta do portal", self._sg_resp))
        lay.addWidget(_btn("Relatorio da fila", lambda: self._show(self.queue.report())))
        lay.addWidget(_btn("Salvar fila", self._sg_save))
        lay.addWidget(_btn("Abrir fila", self._sg_open))
        lay.addStretch(1)
        return self._wrap(w)

    def _sg_parcel(self):
        reg = getattr(self.model, "registry", None)
        if reg is None:
            return None
        k = self.sg_key.text().strip()
        p = reg.get(k) if k else None
        if p is None:
            keys = reg.keys()
            p = reg.get(keys[0]) if keys else None
        return p

    def _sg_job(self, kind):
        p = self._sg_parcel()
        if p is None:
            self._show("Nenhum imovel no SIG. Registre um perimetro primeiro.")
            return
        payload = (sigef_client.build_sigef_job(p) if kind == "SIGEF"
                   else sigef_client.build_onr_job(p))
        j = self.queue.add(kind, p.label(), payload)
        path, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Pacote " + kind,
                                              p.label() + "_" + kind.lower() + ".json",
                                              "JSON (*.json)")
        if path:
            sigef_client.JobQueue.save.__self__ if False else None
            import json
            with open(path, "wb") as fh:
                fh.write(json.dumps(payload, ensure_ascii=False, indent=1).encode("utf-8"))
            self.queue.mark(j.id, "PACOTE_GERADO", path)
        self._show("Job " + j.id + " (" + kind + ") criado." + chr(10)
                   + "Submissao ao portal deve ser feita por usuario autenticado."
                   + chr(10) + chr(10) + self.queue.report())

    def _sg_resp(self):
        path, _ = QFileDialog.getOpenFileName(self, "VitaCAD - Resposta do portal", "",
                                              "Respostas (*.ods *.json *.kml *.kmz "
                                              "*.xml *.txt *.csv *.docx)")
        if not path:
            return
        try:
            res = sigef_client.parse_response(path)
        except Exception as exc:
            self._show("Falha ao ler resposta: " + str(exc))
            return
        n = 0
        if res["parcels"] and hasattr(self.model, "register_polygon"):
            self.commands.push_undo()
            ids = []
            for pc in res["parcels"]:
                poly = pc.get("perimetro")
                if not poly and pc.get("lonlat"):
                    from model import geodesy
                    poly = []
                    for lon, lat in pc["lonlat"]:
                        e, nn, _z = geodesy.latlon_to_utm(lat, lon)
                        poly.append((e, nn))
                if poly and len(poly) >= 3:
                    _k, ii = self.model.register_polygon(poly, pc["nome"][:40])
                    ids.extend(ii)
                    n += 1
            self._sync(ids)
            if ids:
                self.viewport.zoom_extents()
        self._show("Resposta " + res["kind"] + ": " + str(n) + " parcelas importadas."
                   + chr(10) + (res["raw"][:1500] if res["raw"] else ""))

    def _sg_save(self):
        p, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Fila", "fila_sigef.json",
                                           "JSON (*.json)")
        if p:
            self.queue.save(p)
            self._show("Fila salva: " + str(len(self.queue.jobs)) + " jobs.")

    def _sg_open(self):
        p, _ = QFileDialog.getOpenFileName(self, "VitaCAD - Fila", "", "JSON (*.json)")
        if p:
            self.queue.load(p)
            self._show(self.queue.report())

    # -------------------------------------------------------- 9 DXF R2000
    def _t_dxf(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(QLabel("DXF R2000 (AC1015): BLOCK/INSERT, HATCH e "
                             "LWPOLYLINE nativos."))
        lay.addWidget(_btn("Exportar R2000", self._dx_out, "accent"))
        lay.addWidget(_btn("Importar R2000", self._dx_in))
        lay.addWidget(QLabel("Cotas sao gravadas explodidas em linha+texto."))
        lay.addStretch(1)
        return self._wrap(w)

    def _dx_out(self):
        p, _ = QFileDialog.getSaveFileName(self, "VitaCAD - DXF R2000",
                                           "vitacad_r2000.dxf", "DXF (*.dxf)")
        if not p:
            return
        try:
            n = dxf2000.save(p, self.model)
        except Exception as exc:
            self._show("Falha na exportacao: " + str(exc))
            return
        self._show("DXF R2000 exportado: " + str(n) + " entidades -> " + p)

    def _dx_in(self):
        p, _ = QFileDialog.getOpenFileName(self, "VitaCAD - DXF R2000", "", "DXF (*.dxf)")
        if not p:
            return
        self.commands.push_undo()
        try:
            st = dxf2000.load(p, self.model)
        except Exception as exc:
            self.commands.pop_undo()
            self._show("Falha na importacao: " + str(exc))
            return
        self._sync()
        self.viewport.zoom_extents()
        self._show("DXF R2000 importado: " + str(st["imported"]) + " entidades, "
                   + str(st["blocks"]) + " blocos, " + str(st["skipped"]) + " ignoradas.")
