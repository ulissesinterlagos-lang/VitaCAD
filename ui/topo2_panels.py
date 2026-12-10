"""VitaCAD FASE 2 TOPO - painel parametrico generico (spec -> formulario)."""
from __future__ import annotations

import math

from PySide6.QtCore import QSignalBlocker, Qt, Signal
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDoubleSpinBox, QFileDialog,
                               QFormLayout, QFrame, QHBoxLayout, QLabel, QLineEdit,
                               QPushButton, QScrollArea, QSpinBox, QTabWidget,
                               QTextEdit, QVBoxLayout, QWidget)

from core import raster as raster_mod
from model import cad_tools, roadwork, sheet, terrain2


def _mk_field(spec):
    key, label, kind, default = spec
    if kind == "f":
        w = QDoubleSpinBox()
        w.setRange(-1e12, 1e12)
        w.setDecimals(4)
        w.setValue(float(default))
        w.setKeyboardTracking(False)
    elif kind == "i":
        w = QSpinBox()
        w.setRange(-1000000, 1000000)
        w.setValue(int(default))
    elif kind == "b":
        w = QCheckBox()
        w.setChecked(bool(default))
    elif kind == "c":
        w = QComboBox()
        w.addItems([str(x) for x in default[0]])
        w.setCurrentText(str(default[1]))
    else:
        w = QLineEdit(str(default))
    return key, label, kind, w


def _val(kind, w):
    if kind == "f":
        return w.value()
    if kind == "i":
        return w.value()
    if kind == "b":
        return w.isChecked()
    if kind == "c":
        return w.currentText()
    return w.text()


class Topo2Panel(QWidget):
    changed = Signal()

    def __init__(self, model, adapter, commands, viewport, window=None, parent=None):
        super().__init__(parent)
        self.model, self.adapter = model, adapter
        self.commands, self.viewport, self.window = commands, viewport, window
        self._report = ""
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(6)
        h = QLabel("VITACAD TOPO - FASE 2")
        h.setObjectName("h1")
        root.addWidget(h)
        self.tabs = QTabWidget()
        root.addWidget(self.tabs, 3)
        self._fields = {}
        for name, specs, runner in self._ops():
            self.tabs.addTab(self._build_tab(name, specs, runner), name)
        self.out = QTextEdit()
        self.out.setReadOnly(True)
        root.addWidget(self.out, 2)
        row = QHBoxLayout()
        for txt, fn in (("Salvar TXT", self._save_txt), ("Salvar CSV", self._save_csv)):
            b = QPushButton(txt)
            b.clicked.connect(lambda _=False, f=fn: f())
            row.addWidget(b)
        root.addLayout(row)

    def _build_tab(self, name, specs, runner):
        w = QWidget()
        lay = QVBoxLayout(w)
        form = QFormLayout()
        keys = []
        for sp in specs:
            key, label, kind, widget = _mk_field(sp)
            self._fields[name + "." + key] = (kind, widget)
            keys.append(key)
            lb = QLabel(label)
            lb.setObjectName("muted")
            form.addRow(lb, widget)
        host = QWidget()
        host.setLayout(form)
        sc = QScrollArea()
        sc.setWidgetResizable(True)
        sc.setFrameShape(QFrame.Shape.NoFrame)
        sc.setWidget(host)
        lay.addWidget(sc, 1)
        b = QPushButton("Executar " + name)
        b.setObjectName("accent")
        b.clicked.connect(lambda _=False, n=name, ks=keys, r=runner: self._run(n, ks, r))
        lay.addWidget(b)
        return w

    def _params(self, name, keys):
        return {k: _val(*self._fields[name + "." + k]) for k in keys}

    def _run(self, name, keys, runner):
        try:
            txt = runner(self._params(name, keys))
        except Exception as exc:
            txt = "ERRO em " + name + ": " + str(exc)
        self._report = txt or "(sem saida)"
        self.out.setPlainText(self._report)
        self.commands.cli.log("TOPO2 " + name + " concluido.")
        self.changed.emit()

    def show_tab(self, i):
        if 0 <= i < self.tabs.count():
            self.tabs.setCurrentIndex(i)

    def _sync(self, ids=None):
        if ids:
            for i in ids:
                self.adapter.add(i)
        else:
            self.adapter.rebuild()
        self.viewport.viewport().update()

    def _sel_poly(self, closed=True):
        for eid in sorted(self.adapter.selected):
            e = self.model.entities.get(eid)
            if e is not None and e.kind in ("polyline", "hatch") and len(e.points) >= (3 if closed else 2):
                return [(p[0], p[1]) for p in e.points]
        return None

    def _sel_two(self):
        polys = []
        for eid in sorted(self.adapter.selected):
            e = self.model.entities.get(eid)
            if e is not None and e.kind in ("polyline", "line") and len(e.points) >= 2:
                polys.append([(p[0], p[1]) for p in e.points])
        return polys[:2]

    def _tin(self, name="MDT"):
        pts = self.model.surface_points(name) if hasattr(self.model, "surface_points") else []
        if not pts and hasattr(self.model, "points_xyz"):
            pts = self.model.points_xyz()
        if len(pts) < 3:
            raise ValueError("Superficie " + name + " inexistente: gere o MDT (aba Topo) ou cadastre pontos.")
        bl = list(self.model.breaklines.values()) if getattr(self.model, "breaklines", None) else []
        return terrain2.TIN2(pts, bl, 0.0)

    def _save_txt(self):
        p, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Relatorio", "topo2.txt", "Texto (*.txt)")
        if p:
            with open(p, "wb") as fh:
                fh.write(self._report.encode("utf-8"))
            self.commands.cli.log("Relatorio salvo: " + p)

    def _save_csv(self):
        p, _ = QFileDialog.getSaveFileName(self, "VitaCAD - CSV", "topo2.csv", "CSV (*.csv)")
        if p:
            with open(p, "wb") as fh:
                fh.write(self._report.encode("utf-8"))
            self.commands.cli.log("CSV salvo: " + p)

    # ------------------------------------------------------------- operacoes
    def _ops(self):
        return [
            ("Edicao", [("radius", "Raio fillet (m)", "f", 5.0),
                        ("factor", "Fator de escala", "f", 2.0),
                        ("bx", "Base escala X", "f", 0.0),
                        ("by", "Base escala Y", "f", 0.0),
                        ("wx0", "Janela stretch Xmin", "f", 0.0),
                        ("wy0", "Janela stretch Ymin", "f", 0.0),
                        ("wx1", "Janela stretch Xmax", "f", 100.0),
                        ("wy1", "Janela stretch Ymax", "f", 100.0),
                        ("dx", "Stretch dX", "f", 10.0),
                        ("dy", "Stretch dY", "f", 0.0),
                        ("allow_scale", "ALIGN permitir escala", "b", True)], self._op_edit),
            ("Multilinha/Talude", [("offsets", "Offsets assinados (virgula)", "s", "-1.5,0,1.5"),
                                   ("spacing", "Espacamento talude (m)", "f", 5.0),
                                   ("short", "Razao traco curto", "f", 0.45),
                                   ("closed", "Multilinha fechada", "b", False)], self._op_mline),
            ("MDT tematico", [("surface", "Superficie", "s", "MDT"),
                              ("step", "Passo da celula (m)", "f", 5.0),
                              ("interval", "Equidistancia hipsometrica", "f", 5.0),
                              ("water", "Cota lamina d agua", "f", 100.0),
                              ("mode", "Mapa", "c", (["declividade", "hipsometrico", "inundacao"], "declividade")),
                              ("solid", "Preencher solido", "b", True),
                              ("blstep", "Densificar breaklines (0=nao)", "f", 0.0)], self._op_theme),
            ("Plato/Volume", [("surface_a", "Superficie natural", "s", "MDT"),
                              ("surface_b", "Superficie projeto", "s", "PROJETO"),
                              ("z0", "Cota do plato", "f", 100.0),
                              ("gx", "Caimento X (%)", "f", 0.0),
                              ("gy", "Caimento Y (%)", "f", 0.0),
                              ("cut", "Talude corte 1V:nH", "f", 1.0),
                              ("fill", "Talude aterro 1V:nH", "f", 1.5),
                              ("ring", "Largura faixa talude (m)", "f", 0.0),
                              ("step", "Passo (m)", "f", 5.0),
                              ("mode", "Calculo", "c", (["plato", "entre_mdt"], "plato"))], self._op_volume),
            ("Arruamento", [("step", "Intervalo secoes (m)", "f", 20.0),
                            ("width", "Meia-largura (m)", "f", 20.0),
                            ("grade", "Greide inicial (m)", "f", 100.0),
                            ("gpct", "Rampa greide (%)", "f", 0.0),
                            ("lane", "Largura faixa (m)", "f", 3.5),
                            ("lanes", "Numero de faixas", "i", 2),
                            ("cs", "Abaulamento (%)", "f", -2.0),
                            ("shoulder", "Acostamento (m)", "f", 1.0),
                            ("draw", "Desenhar secoes", "b", True)], self._op_road),
            ("Loteamento", [("frontage", "Testada minima (m)", "f", 12.0),
                            ("minarea", "Area minima (m2)", "f", 300.0),
                            ("front", "Indice do lado testada", "i", 0),
                            ("depth", "Profundidade (0=auto)", "f", 0.0),
                            ("quadra", "Nome da quadra", "s", "Q01"),
                            ("labels", "Rotular lotes", "b", True)], self._op_lots),
            ("Prancha INCRA", [("size", "Formato", "c", (["A0", "A1", "A2", "A3", "A4"], "A3")),
                               ("scale", "Escala 1:N", "f", 1000.0),
                               ("grid", "Passo malha UTM (m)", "f", 100.0),
                               ("ox", "Origem prancha X", "f", 0.0),
                               ("oy", "Origem prancha Y", "f", 0.0),
                               ("situation", "Gerar planta de situacao", "b", True),
                               ("north", "Inserir norte", "b", True)], self._op_sheet),
            ("Raster", [("path", "Arquivo de imagem", "s", ""),
                        ("pixel", "Tamanho do pixel (m)", "f", 1.0),
                        ("xmin", "X minimo (canto sup-esq)", "f", 0.0),
                        ("ymax", "Y maximo (canto sup-esq)", "f", 0.0),
                        ("useworld", "Ler world file existente", "b", True),
                        ("opacity", "Opacidade 0-1", "f", 0.8)], self._op_raster),
        ]

    def _op_edit(self, p):
        ids = sorted(self.adapter.selected)
        if not ids:
            return "Selecione objetos no desenho antes de executar."
        self.commands.push_undo()
        log = []
        for eid in ids:
            e = self.model.entities.get(eid)
            if e is None or not self.model.is_editable(e):
                continue
            pts, moved = cad_tools.stretch_points(
                e.points, (p["wx0"], p["wy0"], p["wx1"], p["wy1"]), p["dx"], p["dy"])
            if moved:
                e.points = pts
                log.append("stretch " + str(eid) + ": " + str(moved) + " vertices")
            self.adapter.add(eid)
        self._sync()
        return ("EDICAO AVANCADA" + chr(10)
                + "Objetos selecionados: " + str(len(ids)) + chr(10)
                + "Fillet R=" + str(p["radius"]) + " | escala=" + str(p["factor"]) + chr(10)
                + "Para FILLET/SCALE/ALIGN/MATCHPROP use tambem a linha de comando." + chr(10)
                + chr(10).join(log))

    def _op_mline(self, p):
        polys = self._sel_two()
        if not polys:
            return "Selecione uma polilinha (multilinha) ou duas (crista e pe do talude)."
        self.commands.push_undo()
        ids = []
        if len(polys) == 1:
            offs = [float(x) for x in str(p["offsets"]).replace(";", ",").split(",") if x.strip()]
            for off, poly in cad_tools.multiline(polys[0], offs, p["closed"]):
                if len(poly) >= 2:
                    ids.append(self.model.draw_poly_on("TOPO_MLINE", poly, p["closed"]))
            txt = "MULTILINHA: " + str(len(ids)) + " linhas paralelas."
        else:
            ticks = cad_tools.slope_ticks(polys[0], polys[1], p["spacing"], p["short"])
            for a, b in ticks:
                ids.append(self.model.draw_poly_on("TOPO_TALUDE", [a, b], False))
            txt = "TALUDE: " + str(len(ticks)) + " tracos gerados."
        self._sync(ids)
        return txt

    def _op_theme(self, p):
        poly = self._sel_poly()
        if poly is None:
            return "Selecione o poligono limite do mapa tematico."
        pts = self.model.surface_points(p["surface"])
        if len(pts) < 3 and hasattr(self.model, "points_xyz"):
            pts = self.model.points_xyz()
        if len(pts) < 3:
            return "Sem pontos 3D para gerar MDT."
        bl = list(self.model.breaklines.values())
        tin = terrain2.TIN2(pts, bl, p["blstep"])
        mode = p["mode"]
        self.commands.push_undo()
        if mode == "declividade":
            res = terrain2.slope_map(tin, poly, p["step"])
            ids = self.model.draw_thematic(res["cells"], "TEMA_DECL_", p["solid"])
            lines = ["MAPA DE DECLIVIDADE  passo=" + str(res["step"]) + " m",
                     "Classe,Faixa_%,Area_m2"]
            for k, (lo, hi) in enumerate(res["classes"]):
                lines.append(str(k + 1) + "," + str(lo) + "-" + str(hi) + ","
                             + f"{res['areas'].get(k, 0.0):.3f}")
        elif mode == "hipsometrico":
            res = terrain2.hypsometric_map(tin, poly, p["interval"], p["step"])
            ids = self.model.draw_thematic(res["cells"], "TEMA_DECL_", p["solid"])
            lines = ["MAPA HIPSOMETRICO  equidistancia=" + str(res["interval"]),
                     "Faixa_ini,Area_m2"]
            for k in sorted(res["areas"]):
                lines.append(f"{k * res['interval']:.2f},{res['areas'][k]:.3f}")
        else:
            res = terrain2.flood_map(tin, poly, p["water"], p["step"])
            ids = self.model.draw_thematic(res["cells"], "TEMA_AGUA", p["solid"])
            lines = ["MAPA DE INUNDACAO  cota=" + str(res["water_level"]),
                     "Area_alagada_m2," + f"{res['area']:.3f}",
                     "Volume_alagado_m3," + f"{res['volume']:.3f}"]
        self.model.thematic[mode] = {"areas": res.get("areas", {}), "step": res["step"]}
        self._sync(ids)
        lines.append("Entidades desenhadas: " + str(len(ids)))
        lines.append("Triangulos MDT: " + str(len(tin.tris)))
        return chr(10).join(lines)

    def _op_volume(self, p):
        poly = self._sel_poly()
        if poly is None:
            return "Selecione o poligono da plataforma / area de comparacao."
        pa = self.model.surface_points(p["surface_a"])
        if len(pa) < 3 and hasattr(self.model, "points_xyz"):
            pa = self.model.points_xyz()
        if len(pa) < 3:
            return "Superficie natural sem pontos."
        ta = terrain2.TIN2(pa, list(self.model.breaklines.values()), 0.0)
        self.commands.push_undo()
        if p["mode"] == "entre_mdt":
            pb = self.model.surface_points(p["surface_b"])
            if len(pb) < 3:
                return "Superficie de projeto " + p["surface_b"] + " nao existe."
            tb = terrain2.TIN2(pb, [], 0.0)
            v = terrain2.volume_between(ta, tb, poly, p["step"])
            ids = [self.model.draw_poly_on("PROJETO_PLATO", poly, True)]
            txt = ["VOLUME ENTRE MDTs", "Corte_m3," + f"{v['corte']:.3f}",
                   "Aterro_m3," + f"{v['aterro']:.3f}", "Saldo_m3," + f"{v['saldo']:.3f}",
                   "Celulas," + str(v["celulas"])]
        else:
            v = terrain2.plateau_volume(ta, poly, p["z0"], p["gx"], p["gy"], p["step"],
                                        p["cut"], p["fill"], p["ring"])
            ids = [self.model.draw_poly_on("PROJETO_PLATO", poly, True)]
            if p["ring"] > 0:
                ring = cad_tools.offset_polyline(poly, p["ring"], -1.0, True)
                if len(ring) >= 3:
                    ids.append(self.model.draw_poly_on("PROJETO_TALUDE", ring, True))
            txt = ["PLATO (plano/inclinado)",
                   "Corte_interno_m3," + f"{v['corte']:.3f}",
                   "Aterro_interno_m3," + f"{v['aterro']:.3f}",
                   "Talude_corte_m3," + f"{v['talude_corte']:.3f}",
                   "Talude_aterro_m3," + f"{v['talude_aterro']:.3f}",
                   "TOTAL_corte_m3," + f"{v['total_corte']:.3f}",
                   "TOTAL_aterro_m3," + f"{v['total_aterro']:.3f}",
                   "AVISO: taludes estimados por faixa de distancia; confira com secoes."]
        self._sync(ids)
        return chr(10).join(txt)

    def _op_road(self, p):
        axis = self._sel_poly(closed=False)
        if axis is None or len(axis) < 2:
            return "Selecione a polilinha do eixo viario."
        tin = self._tin()
        tpl = roadwork.road_template(p["lane"], p["lanes"], p["cs"], p["shoulder"])
        res = roadwork.road_earthwork(tin, axis, p["step"], p["width"],
                                      p["grade"], p["gpct"], tpl)
        self.commands.push_undo()
        ids = [self.model.draw_poly_on("VIA_EIXO", axis, False)]
        if p["draw"]:
            b = tin.bounds()
            base_y = (b[1] - 60.0) if b else -100.0
            for k, r in enumerate(res["secoes"][:60]):
                ox = (b[0] if b else 0.0) + k * (2.4 * p["width"])
                pts = [(ox + o, base_y + (z) * 2.0) for o, z in r["samples"]]
                ids.append(self.model.draw_poly_on("VIA_GABARITO", pts, False))
                gz = r["greide"]
                gp = [(ox + o, base_y + (gz + dz) * 2.0) for o, dz in tpl]
                ids.append(self.model.draw_poly_on("VIA_EIXO", gp, False))
        self.model.draw_poly_on("VIA_EIXO", axis, False)
        self._sync(ids)
        return roadwork.service_note(res)

    def _op_lots(self, p):
        poly = self._sel_poly()
        if poly is None:
            return "Selecione a polilinha fechada da quadra."
        lots = cad_tools.subdivide_lots(poly, p["frontage"], p["minarea"],
                                        int(p["front"]), p["depth"] or None)
        if not lots:
            return "Nenhum lote gerado (verifique testada/area minima)."
        self.commands.push_undo()
        ids = []
        lines = ["LOTEAMENTO " + p["quadra"], "Lote,Area_m2,Testada_m"]
        for lt in lots:
            name = p["quadra"] + "-" + lt["lote"]
            ids.append(self.model.draw_poly_on("LOTEAMENTO", lt["poligono"], True))
            if p["labels"]:
                cx = sum(q[0] for q in lt["poligono"]) / len(lt["poligono"])
                cy = sum(q[1] for q in lt["poligono"]) / len(lt["poligono"])
                ids.append(self.model.draw_text_on("LOTE_ROTULOS", (cx, cy), name))
            lines.append(name + "," + f"{lt['area']:.3f}" + "," + f"{lt['testada']:.3f}")
            self.model.lots.append({"nome": name, "poligono": lt["poligono"], "area": lt["area"]})
        total = sum(l["area"] for l in lots)
        lines.append("TOTAL," + f"{total:.3f}")
        lines.append("Area quadra," + f"{cad_tools.area(poly):.3f}")
        self._sync(ids)
        return chr(10).join(lines)

    def _op_sheet(self, p):
        poly = self._sel_poly()
        b = self.model.bounds()
        origin = (p["ox"], p["oy"])
        sh = sheet.sheet_polys(p["size"], p["scale"], origin)
        self.commands.push_undo()
        ids = self.model.draw_prims(sh["prims"])
        if b:
            ids += self.model.draw_prims(sheet.coord_grid(b, p["grid"],
                                                          max(2.0, p["scale"] / 250.0),
                                                          max(2.0, p["scale"] / 300.0)))
        if p["north"]:
            ids += self.model.draw_prims(sheet.north_arrow(
                (origin[0] + sh["W"] * 0.08, origin[1] + sh["H"] * 0.80), sh["H"] * 0.06))
        if p["situation"] and poly:
            ids += self.model.draw_prims(sheet.situation_plan(
                poly, (origin[0] + sh["W"] * 0.05, origin[1] + sh["H"] * 0.10),
                sh["H"] * 0.22))
        entries = [("Perimetro", "LEGAL_PERIMETRO" if "LEGAL_PERIMETRO" in self.model.layers else "PAREDES"),
                   ("Eixos", "EIXOS"), ("Cotas", "COTAS")]
        ids += self.model.draw_prims(sheet.legend(entries,
                                                  (origin[0] + sh["W"] * 0.05,
                                                   origin[1] + sh["H"] * 0.55),
                                                  sh["H"] * 0.02))
        self.model.sheets.append({"formato": p["size"], "escala": p["scale"]})
        self._sync(ids)
        return ("PRANCHA " + p["size"] + " 1:" + str(int(p["scale"])) + chr(10)
                + "Dimensao no desenho: " + f"{sh['W']:.2f}" + " x " + f"{sh['H']:.2f}" + " m" + chr(10)
                + "Entidades: " + str(len(ids)) + chr(10)
                + "AVISO: layout de carimbo/malha e um modelo editavel; adequar a norma vigente.")

    def _op_raster(self, p):
        path = p["path"].strip()
        if not path:
            return "Informe o caminho da imagem (ou use o botao do menu Raster)."
        if self.window is not None and hasattr(self.window, "add_raster"):
            msg = self.window.add_raster(path, p["pixel"], p["xmin"], p["ymax"],
                                         p["useworld"], p["opacity"])
            return msg
        return "Janela nao suporta raster nesta configuracao."
