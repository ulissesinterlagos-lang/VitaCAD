from __future__ import annotations
import re
import sys
import traceback

from core import cogo as C
from core import point_style as PS

_TOK_RX = re.compile(r"""(?:[^\s"']|"[^"]*"|'[^']*')+""")


def split_args(text):
    out = []
    for p in _TOK_RX.findall(str(text or "")):
        if len(p) >= 2 and p[0] == p[-1] and p[0] in "\"'" and p.count(p[0]) == 2:
            p = p[1:-1]
        out.append(p)
    return out


NAMES = {"POINTSTYLE", "PTSTYLE", "DDPTYPE", "ESTILOPONTO"}
HELP = ("POINTSTYLE [LIST | SHOW | DIAG | SET <estilo> | NEW <nome> [base] | COPY <a> <b> | RENAME <a> <b> | DELETE <nome> | RESET <nome> | "
        "MOD marcador=.. tamanho=.. unidade=px|un rotulos=.. campos=.. texto=.. fonte=.. negrito=sim|nao cor=#RRGGBB|camada cortexto=#RRGGBB]")
MARKER_LABELS = {"cruz": "Cruz", "x": "X", "ponto": "Ponto", "circulo": "Circulo", "quadrado": "Quadrado", "cruzcirculo": "Cruz + circulo",
                 "cruzquadrado": "Cruz + quadrado", "xcirculo": "X + circulo", "xquadrado": "X + quadrado", "pontocirculo": "Ponto + circulo",
                 "pontoquadrado": "Ponto + quadrado", "triangulo": "Triangulo", "losango": "Losango", "asterisco": "Asterisco"}


def find_props_panel(win):
    # O painel Propriedades fica em win._vc_props_panel (gravado por ui/propsboard.py); _find_panel e o plano B.
    p = getattr(win, "_vc_props_panel", None)
    if p is not None:
        return p
    try:
        from ui import propsboard
        return propsboard._find_panel(win)
    except Exception:
        return None


def measure(win):
    # Mede o primeiro simbolo realmente desenhado na cena: [(tipo, largura, altura, ignora_zoom)]
    pts = C.point_entities(win.model)
    if not pts:
        return None
    out = []
    for it in (getattr(win.adapter, "items", {}) or {}).get(pts[0].id, []) or []:
        try:
            r = it.boundingRect()
            ign = None
            try:
                from PySide6.QtWidgets import QGraphicsItem
                ign = bool(it.flags() & QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations)
            except Exception:
                pass
            out.append((type(it).__name__, round(float(r.width()), 1), round(float(r.height()), 1), ign))
        except Exception:
            out.append((type(it).__name__, None, None, None))
    return out


class StyleManager:
    # Logica sem Qt: estilo atual do desenho + biblioteca do usuario.
    def __init__(self, win, lib=None):
        self.win = win
        self.lib = lib or PS.Library()
        self.last_error = ""

    @property
    def current(self):
        return self.lib.current

    def refresh_points(self):
        ids = [e.id for e in C.point_entities(self.win.model)]
        self.last_error = ""
        try:
            self.win.adapter.refresh(ids)
        except Exception as exc:
            self.last_error = "%s: %s" % (type(exc).__name__, exc)
            sys.stderr.write(traceback.format_exc())
        self.verify(ids)
        try:
            self.win.viewport.viewport().update()
        except Exception:
            pass
        return len(ids)

    def verify(self, ids):
        # Confere o que de fato esta na cena; se o simbolo continua com o tamanho antigo, reconstroi a cena uma vez.
        try:
            st = self.lib.get(self.lib.current)
            if st["size_unit"] != "px" or not ids:
                return True

            def ok(m):
                big = max([max(a[1] or 0.0, a[2] or 0.0) for a in (m or [])] or [0.0])
                return big >= 0.4 * st["size"] and big <= 1.4 * st["size"] + 4.0
            m = measure(self.win)
            if not m or ok(m):
                return True
            self.win.adapter.rebuild()
            m2 = measure(self.win)
            if not m2 or ok(m2):
                return True
            self.last_error = self.last_error or ("simbolo medido na cena difere do tamanho %g px" % st["size"])
            return False
        except Exception:
            sys.stderr.write(traceback.format_exc())
            return True

    def apply_current(self, refresh=True):
        PS.apply_to_model(self.win.model, self.lib.get(self.lib.current), self.lib.current)
        return self.refresh_points() if refresh else 0

    def set_current(self, name):
        n = self.lib.set_current(name)
        self.apply_current()
        return n

    def update_current(self, **fields):
        st = self.lib.get(self.lib.current)
        for k, v in fields.items():
            st[k] = PS.validate(k, v)
        PS.check_size(st)
        self.lib.put(self.lib.current, st)
        self.apply_current()
        return st

    def save_as_current(self, name, style):
        self.lib.put(name, style)
        return self.set_current(name)

    def capture(self):
        try:
            st, _ = PS.model_style(self.win.model)
            self.lib.put(self.lib.current, st)
            return True
        except ValueError:
            return False

    def modified(self):
        try:
            return PS.model_style(self.win.model)[0] != self.lib.get(self.lib.current)
        except ValueError:
            return True

    def summary(self, name=None):
        n = name or self.lib.current
        return "%s%s: %s" % (n, " (atual)" if n == self.lib.current else "", PS.describe(self.lib.get(n)))

    def report(self):
        # Linhas de retorno apos aplicar: quantos pontos, erro de redesenho e o tamanho medido na cena.
        out = ["Point Style: %s aplicado a %d ponto(s)." % (self.current, len(C.point_entities(self.win.model)))]
        if self.last_error:
            out.append("ATENCAO: erro ao redesenhar (%s). Rode POINTSTYLE DIAG." % self.last_error)
        if PS.STATS["errors"]:
            out.append("ATENCAO: o desenho novo falhou %d vez(es) e usou o original: %s" % (PS.STATS["errors"], PS.STATS["last_error"]))
        m = measure(self.win)
        if m:
            st = self.lib.get(self.current)
            out.append("Simbolo medido na cena: %s | esperado ~%g%s." % (", ".join("%sx%s" % (a[1], a[2]) for a in m[:2]), st["size"], "px" if st["size_unit"] == "px" else " un"))
        return out

    def diag(self):
        win = self.win
        out = ["POINTSTYLE DIAG:"]
        out.append("  desenho novo ligado a core.cogo: %s | chamadas de desenho: %d | falhas: %d%s" % (
            C.render_point is PS.render_point, PS.STATS["renders"], PS.STATS["errors"], (" (" + PS.STATS["last_error"] + ")") if PS.STATS["errors"] else ""))
        try:
            from ui import cogo_install as CI
            n = C.find_attr(type(win.adapter), "buildone")
            fn = getattr(type(win.adapter), n, None) if n else None
            out.append("  COGO ligado: %s | SceneAdapter.%s do CogoPoints instalado: %s" % (CI.State.enabled, n, bool(getattr(fn, "_vc_cogo", False))))
        except Exception as exc:
            out.append("  (nao foi possivel checar o gancho do CogoPoints: %s)" % exc)
        out.append("  estilo do desenho: %s" % PS.describe(C.style(win.model)))
        out.append("  biblioteca: atual=%s%s" % (self.current, " (desenho com alteracoes nao salvas)" if self.modified() else ""))
        kinds = {}
        for e in win.model.entities.values():
            kinds[e.kind] = kinds.get(e.kind, 0) + 1
        out.append("  entidades: %s" % ", ".join("%s=%d" % kv for kv in sorted(kinds.items())))
        legacy = [e for e in win.model.entities.values() if e.kind == "line" and e.layer == "TOPO_PONTOS"]
        if legacy:
            out.append("  AVISO: %d linha(s) em TOPO_PONTOS (pontos antigos cruz+texto); o estilo so vale para CogoPoints. Rode CPCONV CHECK/CPCONV." % len(legacy))
        m = measure(win)
        out.append("  primeiro ponto na cena: %s" % ("; ".join("%s %sx%s ignora_zoom=%s" % a for a in m) if m else "nenhum ponto"))
        try:
            out.append("  zoom da vista: %.6g px/unidade" % abs(win.viewport.transform().m11()))
        except Exception:
            pass
        panel = find_props_panel(win)
        out.append("  painel Propriedades: %s | linhas de estilo ligadas: %s | linhas de CogoPoint (D2) ligadas: %s" % (
            type(panel).__name__ if panel is not None else "NAO ENCONTRADO", bool(getattr(panel, "_vc_pstyle_rows", False)), bool(getattr(panel, "_vc_cogo_rows", False))))
        h = getattr(win, "_hooks", None)
        out.append("  ganchos de arquivo: %s" % ("sem _hooks" if h is None else ", ".join("%s=%d" % (k, len(v)) for k, v in sorted(h.items()))))
        return out


def command_lines(mgr, args):
    # None = abrir a janela
    if not args or args[0].upper() in ("DIALOG", "JANELA", "GERENCIADOR"):
        return None
    sub, rest = args[0].upper(), args[1:]
    try:
        if sub == "DIAG":
            return mgr.diag()
        if sub in ("LIST", "LISTA"):
            out = ["  %s%s" % ("* " if n == mgr.current else "  ", mgr.summary(n)) for n in mgr.lib.names()]
            return out + ["POINTSTYLE: %d estilo(s); * = atual%s." % (len(out), " (com alteracoes nao salvas)" if mgr.modified() else "")]
        if sub in ("SHOW", "ATUAL"):
            return [mgr.summary()]
        if sub == "SET":
            if not rest:
                return [HELP]
            n = mgr.set_current(rest[0])
            return ["POINTSTYLE: estilo atual = %s (%d ponto(s) redesenhado(s))." % (n, len(C.point_entities(mgr.win.model)))] + mgr.report()[1:]
        if sub in ("NEW", "NOVO"):
            if not rest:
                return [HELP]
            n = mgr.lib.new(rest[0], rest[1] if len(rest) > 1 else mgr.current)
            return ["POINTSTYLE: estilo %s criado (copia de %s)." % (n, rest[1].upper() if len(rest) > 1 else mgr.current)]
        if sub in ("COPY", "COPIAR"):
            if len(rest) < 2:
                return [HELP]
            return ["POINTSTYLE: estilo %s criado." % mgr.lib.copy(rest[0], rest[1])]
        if sub in ("RENAME", "RENOMEAR"):
            if len(rest) < 2:
                return [HELP]
            return ["POINTSTYLE: %s renomeado para %s." % (rest[0].upper(), mgr.lib.rename(rest[0], rest[1]))]
        if sub in ("DELETE", "EXCLUIR"):
            if not rest:
                return [HELP]
            return ["POINTSTYLE: estilo %s excluido." % mgr.lib.delete(rest[0])]
        if sub in ("RESET", "RESTAURAR"):
            if not rest:
                return [HELP]
            n = mgr.lib.reset(rest[0])
            if n == mgr.current:
                mgr.apply_current()
            return ["POINTSTYLE: estilo %s restaurado ao padrao embutido." % n]
        if sub in ("MOD", "MODIFICAR"):
            if not rest:
                return [HELP]
            mgr.update_current(**PS.parse_opts(rest))
            return ["POINTSTYLE: " + mgr.summary()] + mgr.report()[1:]
        if "=" in args[0]:
            mgr.update_current(**PS.parse_opts(args))
            return ["POINTSTYLE: " + mgr.summary()] + mgr.report()[1:]
        n = mgr.set_current(args[0])
        return ["POINTSTYLE: estilo atual = %s." % n] + mgr.report()[1:]
    except ValueError as exc:
        return ["POINTSTYLE: %s" % exc]


def _find_menu(win, name):
    try:
        for act in win.menuBar().actions():
            if act.text().replace("&", "").strip().lower() == name and act.menu() is not None:
                return act.menu()
    except Exception:
        pass
    return None


def _draw_marker(painter, ops, dot, cx, cy, QPointF, QRectF, fill):
    cur = None
    for op in ops:
        if op[0] == "M":
            cur = (op[1], op[2])
        elif op[0] == "L" and cur is not None:
            painter.drawLine(QPointF(cx + cur[0], cy + cur[1]), QPointF(cx + op[1], cy + op[2]))
            cur = (op[1], op[2])
        elif op[0] == "E":
            painter.drawEllipse(QRectF(cx + op[1], cy + op[2], op[3], op[4]))
        elif op[0] == "R":
            painter.drawRect(QRectF(cx + op[1], cy + op[2], op[3], op[4]))
    if dot:
        painter.setBrush(fill)
        painter.drawEllipse(QRectF(cx + dot[0], cy + dot[1], dot[2], dot[3]))


def _marker_icon(kind, color="#DDE3EE"):
    from PySide6.QtCore import QPointF, QRectF
    from PySide6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap
    pm = QPixmap(32, 32)
    pm.fill(QColor(0, 0, 0, 0))
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setPen(QPen(QColor(color), 1.4))
    ops, dot = PS.marker_parts(kind, 20.0, -1.0)
    _draw_marker(p, ops, dot, 16.0, 16.0, QPointF, QRectF, QColor(color))
    p.end()
    return QIcon(pm)


def _preview_pixmap(st, w=300, h=150):
    from PySide6.QtCore import QPointF, QRectF
    from PySide6.QtGui import QColor, QFont, QPainter, QPen, QPixmap
    pm = QPixmap(w, h)
    pm.fill(QColor("#0B0F15"))
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    base = QColor("#FFB020")
    mc = QColor(st["color"]) if st.get("color") else base
    tc = QColor(st["text_color"]) if st.get("text_color") else mc
    size = float(st["size"]) if st.get("size_unit", "px") == "px" else 28.0
    p.setPen(QPen(mc, 1.4))
    ops, dot = PS.marker_parts(st["marker"], size, -1.0)
    cx, cy = w * 0.35, h * 0.5
    _draw_marker(p, ops, dot, cx, cy, QPointF, QRectF, mc)
    f = QFont(st.get("font") or "Arial")
    f.setPixelSize(int(st["text"]))
    f.setBold(bool(st.get("bold")))
    p.setFont(f)
    p.setPen(tc)
    sample = {"numero": "12", "nome": "PPK0012", "cota": "591.234", "desc": "poste", "cod": "POSTE"}
    lines = [sample[x] for x in st["fields"] if x in sample]
    for i, ln in enumerate(lines):
        p.drawText(QPointF(cx + size / 2.0 + 6.0, cy - (len(lines) - 1 - i) * (int(st["text"]) + 2) - 2.0), ln)
    if st.get("size_unit", "px") != "px":
        p.setPen(QColor("#6E7C90"))
        p.drawText(QPointF(6, h - 8), "tamanho em unidades do desenho (acompanha o zoom)")
    p.end()
    return pm


def _build_dialog(win, mgr):
    from PySide6.QtGui import QColor, QFont
    from PySide6.QtWidgets import (QCheckBox, QColorDialog, QComboBox, QDialog, QDoubleSpinBox, QFontComboBox, QGridLayout, QHBoxLayout,
                                   QInputDialog, QLabel, QListWidget, QMessageBox, QPushButton, QSpinBox, QToolButton, QVBoxLayout)

    class PointStyleDialog(QDialog):
        def __init__(self):
            super().__init__(win)
            self.setWindowTitle("VitaCAD - Point Style (estilo dos pontos)")
            self.setMinimumSize(820, 560)
            self.loading = True
            self.colors = {"color": "", "text_color": ""}
            root = QHBoxLayout(self)
            left = QVBoxLayout()
            self.lst = QListWidget()
            self.lst.currentTextChanged.connect(self.on_pick)
            left.addWidget(self.lst, 1)
            for text, slot in (("Tornar atual", self.on_current), ("Novo...", self.on_new), ("Copiar...", self.on_copy), ("Renomear...", self.on_rename),
                               ("Excluir", self.on_delete), ("Restaurar padrao", self.on_reset)):
                b = QPushButton(text)
                b.clicked.connect(lambda _=False, f=slot: f())
                left.addWidget(b)
            root.addLayout(left)
            right = QVBoxLayout()
            right.addWidget(QLabel("Simbolo"))
            grid = QGridLayout()
            self.mk, self.mk_btn = "cruz", {}
            for i, kind in enumerate(PS.MARKERS_ALL):
                b = QToolButton()
                b.setCheckable(True)
                b.setIcon(_marker_icon(kind))
                b.setToolTip(MARKER_LABELS.get(kind, kind))
                b.setMinimumSize(44, 44)
                b.clicked.connect(lambda _=False, k=kind: self.on_marker(k))
                grid.addWidget(b, i // 7, i % 7)
                self.mk_btn[kind] = b
            right.addLayout(grid)
            row = QHBoxLayout()
            self.size = QDoubleSpinBox()
            self.size.setDecimals(2)
            self.size.setRange(0.01, 1000000.0)
            self.unit = QComboBox()
            self.unit.addItems(["Tela (px)", "Desenho (unidades)"])
            row.addWidget(QLabel("Tamanho"))
            row.addWidget(self.size)
            row.addWidget(self.unit)
            row.addStretch(1)
            right.addLayout(row)
            row = QHBoxLayout()
            self.labels = QComboBox()
            self.labels.addItems(["auto", "sim", "nao"])
            self.limit = QSpinBox()
            self.limit.setRange(0, 1000000)
            row.addWidget(QLabel("Rotulos"))
            row.addWidget(self.labels)
            row.addWidget(QLabel("auto ate"))
            row.addWidget(self.limit)
            row.addWidget(QLabel("pontos"))
            row.addStretch(1)
            right.addLayout(row)
            row = QHBoxLayout()
            row.addWidget(QLabel("Campos"))
            self.chk = {}
            for f in PS.FIELDS:
                c = QCheckBox(f)
                c.toggled.connect(lambda _=False: self.changed())
                self.chk[f] = c
                row.addWidget(c)
            row.addStretch(1)
            right.addLayout(row)
            row = QHBoxLayout()
            self.font = QFontComboBox()
            self.text = QSpinBox()
            self.text.setRange(6, 60)
            self.bold = QCheckBox("Negrito")
            row.addWidget(QLabel("Fonte"))
            row.addWidget(self.font, 1)
            row.addWidget(QLabel("Tamanho"))
            row.addWidget(self.text)
            row.addWidget(self.bold)
            right.addLayout(row)
            row = QHBoxLayout()
            self.cbtn, self.tbtn = QPushButton(), QPushButton()
            self.cbtn.clicked.connect(lambda: self.pick_color("color"))
            self.tbtn.clicked.connect(lambda: self.pick_color("text_color"))
            self.cclr, self.tclr = QPushButton("Por camada"), QPushButton("Por camada")
            self.cclr.clicked.connect(lambda: self.set_color("color", ""))
            self.tclr.clicked.connect(lambda: self.set_color("text_color", ""))
            for w in (QLabel("Cor do simbolo"), self.cbtn, self.cclr, QLabel("Cor do texto"), self.tbtn, self.tclr):
                row.addWidget(w)
            right.addLayout(row)
            self.prev = QLabel()
            self.prev.setMinimumSize(300, 150)
            right.addWidget(self.prev)
            self.msg = QLabel("")
            right.addWidget(self.msg)
            row = QHBoxLayout()
            row.addStretch(1)
            for text, slot in (("Aplicar", self.on_apply), ("OK", self.on_ok), ("Fechar", self.reject)):
                b = QPushButton(text)
                b.clicked.connect(lambda _=False, f=slot: f())
                row.addWidget(b)
            right.addLayout(row)
            root.addLayout(right, 1)
            for sig in (self.size.valueChanged, self.limit.valueChanged, self.text.valueChanged):
                sig.connect(lambda _=0: self.changed())
            for sig in (self.unit.currentIndexChanged, self.labels.currentIndexChanged, self.font.currentFontChanged):
                sig.connect(lambda _=0: self.changed())
            self.bold.toggled.connect(lambda _=False: self.changed())
            self.reload_list()

        def read(self):
            return {"marker": self.mk, "size": self.size.value(), "size_unit": "px" if self.unit.currentIndex() == 0 else "un",
                    "labels": self.labels.currentText(), "fields": [f for f, c in self.chk.items() if c.isChecked()], "auto_limit": self.limit.value(),
                    "text": self.text.value(), "font": self.font.currentFont().family(), "bold": self.bold.isChecked(),
                    "color": self.colors["color"], "text_color": self.colors["text_color"]}

        def load(self, st):
            self.loading = True
            try:
                self.mk = st["marker"]
                for k, b in self.mk_btn.items():
                    b.setChecked(k == self.mk)
                self.size.setValue(float(st["size"]))
                self.unit.setCurrentIndex(0 if st["size_unit"] == "px" else 1)
                self.labels.setCurrentText(st["labels"])
                self.limit.setValue(int(st["auto_limit"]))
                for f, c in self.chk.items():
                    c.setChecked(f in st["fields"])
                self.font.setCurrentFont(QFont(st["font"] or "Arial"))
                self.text.setValue(int(st["text"]))
                self.bold.setChecked(bool(st["bold"]))
                self.colors = {"color": st["color"], "text_color": st["text_color"]}
                self.paint_colors()
            finally:
                self.loading = False
            self.draw()

        def paint_colors(self):
            for key, btn in (("color", self.cbtn), ("text_color", self.tbtn)):
                c = self.colors[key]
                btn.setText(c or "camada")
                btn.setStyleSheet("background:%s;color:#000" % c if c else "")

        def draw(self):
            try:
                st = PS.normalize(self.read())
            except ValueError as exc:
                self.msg.setText(str(exc))
                return None
            self.msg.setText("")
            self.prev.setPixmap(_preview_pixmap(st))
            return st

        def changed(self):
            if not self.loading:
                self.draw()

        def on_marker(self, kind):
            self.mk = kind
            for k, b in self.mk_btn.items():
                b.setChecked(k == kind)
            self.changed()

        def pick_color(self, key):
            c = QColorDialog.getColor(QColor(self.colors[key] or "#FFB020"), self, "Cor")
            if c.isValid():
                self.set_color(key, c.name().upper())

        def set_color(self, key, val):
            self.colors[key] = val
            self.paint_colors()
            self.changed()

        def reload_list(self, select=None):
            self.lst.blockSignals(True)
            self.lst.clear()
            for n in mgr.lib.names():
                self.lst.addItem(n)
            self.lst.blockSignals(False)
            names = mgr.lib.names()
            target = select or mgr.current
            row = names.index(target) if target in names else 0
            self.lst.setCurrentRow(row)
            self.on_pick(names[row])

        def sel(self):
            it = self.lst.currentItem()
            return it.text() if it else mgr.current

        def on_pick(self, name):
            if name:
                self.load(mgr.lib.get(name))
                self.setWindowTitle("VitaCAD - Point Style - %s%s" % (name, " (atual)" if name == mgr.current else ""))

        def guard(self, fn):
            try:
                fn()
            except ValueError as exc:
                QMessageBox.warning(self, "Point Style", str(exc))

        def on_current(self):
            self.guard(lambda: (mgr.set_current(self.sel()), self.reload_list(self.sel())))

        def ask(self, title):
            text, ok = QInputDialog.getText(self, "Point Style", title)
            return text.strip() if ok else ""

        def on_new(self):
            n = self.ask("Nome do novo estilo:")
            if n:
                self.guard(lambda: (lambda k: (mgr.lib.put(k, PS.normalize(self.read())), self.reload_list(k)))(mgr.lib.new(n, self.sel())))

        def on_copy(self):
            n = self.ask("Nome da copia de %s:" % self.sel())
            if n:
                self.guard(lambda: self.reload_list(mgr.lib.copy(self.sel(), n)))

        def on_rename(self):
            n = self.ask("Novo nome para %s:" % self.sel())
            if n:
                self.guard(lambda: self.reload_list(mgr.lib.rename(self.sel(), n)))

        def on_delete(self):
            self.guard(lambda: (mgr.lib.delete(self.sel()), self.reload_list()))

        def on_reset(self):
            self.guard(lambda: (mgr.lib.reset(self.sel()), (mgr.apply_current() if self.sel() == mgr.current else 0), self.reload_list(self.sel())))

        def on_apply(self):
            st = self.draw()
            if st is None:
                return False
            self.guard(lambda: mgr.save_as_current(self.sel(), st))
            self.reload_list(self.sel())
            for ln in mgr.report():
                win.cli.log(ln)
            return True

        def on_ok(self):
            if self.on_apply():
                self.accept()
    return PointStyleDialog()


def open_dialog(win, mgr):
    try:
        dlg = getattr(win, "_vc_point_style_dlg", None)
        if dlg is None:
            dlg = win._vc_point_style_dlg = _build_dialog(win, mgr)
        else:
            dlg.reload_list()
        dlg.show()
        dlg.raise_()
    except Exception as exc:
        sys.stderr.write(traceback.format_exc())
        try:
            win.cli.log("POINTSTYLE: erro ao abrir a janela: %s" % exc)
        except Exception:
            pass


def _safe(win, mgr, **f):
    try:
        mgr.update_current(**f)
    except ValueError as exc:
        win.cli.log("Point Style: %s" % exc)
        return
    for ln in mgr.report():
        win.cli.log(ln)


def _add_rows(panel, win, mgr):
    from PySide6.QtWidgets import QComboBox, QDoubleSpinBox, QLabel, QPushButton, QSpinBox
    if not C.point_entities(win.model):
        return
    st = mgr.lib.get(mgr.current)
    head = QLabel("ESTILO DE PONTO")
    head.setObjectName("h1")
    panel.form.addRow(head)
    cb = QComboBox()
    cb.addItems(mgr.lib.names())
    cb.setCurrentText(mgr.current)
    cb.currentTextChanged.connect(lambda n: (mgr.set_current(n), panel.changed.emit(), panel.rebuild()) if n != mgr.current else None)
    panel.form.addRow(QLabel("Estilo"), cb)
    mk = QComboBox()
    mk.addItems(PS.MARKERS_ALL)
    mk.setCurrentText(st["marker"])
    mk.currentTextChanged.connect(lambda v: v != st["marker"] and _safe(win, mgr, marker=v))
    panel.form.addRow(QLabel("Simbolo"), mk)
    sz = QDoubleSpinBox()
    sz.setDecimals(2)
    sz.setRange(0.01, 1000000.0)
    sz.setValue(float(st["size"]))
    sz.editingFinished.connect(lambda: abs(sz.value() - float(st["size"])) > 1e-9 and _safe(win, mgr, size=sz.value()))
    panel.form.addRow(QLabel("Tamanho (%s)" % ("px" if st["size_unit"] == "px" else "un")), sz)
    tx = QSpinBox()
    tx.setRange(6, 60)
    tx.setValue(int(st["text"]))
    tx.editingFinished.connect(lambda: tx.value() != int(st["text"]) and _safe(win, mgr, text=tx.value()))
    panel.form.addRow(QLabel("Texto (px)"), tx)
    b = QPushButton("Gerenciar estilos de ponto...")
    b.clicked.connect(lambda: open_dialog(win, mgr))
    panel.form.addRow(b)


def _wrap_rebuild(panel, fn, flag):
    setattr(panel, flag, True)
    orig = panel.rebuild

    def rebuild(*a, **k):
        r = orig(*a, **k)
        try:
            fn()
        except Exception:
            sys.stderr.write(traceback.format_exc())
        return r
    panel.rebuild = rebuild
    return rebuild


def install(win, lib=None):
    try:
        if getattr(win, "point_style", None) is not None:
            return True
        PS.install_core_patches()
        mgr = win.point_style = StyleManager(win, lib)
        mgr.apply_current(refresh=True)
        try:
            from core import space_rules as R
            R.ARG_COMMANDS.update(NAMES)
        except Exception:
            pass
        menu = _find_menu(win, "format")
        if menu is not None:
            menu.addAction("Point Style...").triggered.connect(lambda checked=False: open_dialog(win, mgr))
        hooks = getattr(win, "_hooks", None)
        if isinstance(hooks, dict):
            def on_doc(*a, **k):
                try:
                    mgr.apply_current(refresh=True)
                except Exception:
                    sys.stderr.write(traceback.format_exc())
            for name in ("after_new", "after_import"):
                hooks.setdefault(name, []).append(on_doc)
        panel = find_props_panel(win)
        if panel is not None:
            opener = getattr(win, "cogo_table", None)
            if opener is not None and not getattr(panel, "_vc_cogo_rows", False):
                try:
                    from ui import cogo_table_ui as T2
                    _wrap_rebuild(panel, lambda: T2._add_point_rows(panel, win, opener.ctrl), "_vc_cogo_rows")
                except Exception:
                    sys.stderr.write(traceback.format_exc())
            if not getattr(panel, "_vc_pstyle_rows", False):
                rb = _wrap_rebuild(panel, lambda: _add_rows(panel, win, mgr), "_vc_pstyle_rows")
                rb()
        else:
            win.cli.log("Point Style: painel Propriedades nao encontrado; use Format > Point Style... ou POINTSTYLE.")
        cm = win.commands
        prev = cm.start

        def start(token, _p=prev):
            parts = split_args(token)
            head = parts[0].upper() if parts else ""
            if head in NAMES:
                lines = command_lines(mgr, parts[1:])
                cm.cancel(silent=True)
                if lines is None:
                    open_dialog(win, mgr)
                else:
                    for ln in lines:
                        win.cli.log(ln)
                return
            _p(token)
            if head == "COGOSTYLE" and len(parts) > 1:
                mgr.capture()
        cm.start = start
        win.cli.log("Point Style ativo: estilo '%s'. Menu Format > Point Style... ou comando POINTSTYLE (POINTSTYLE DIAG ajuda a diagnosticar)." % mgr.current)
        return True
    except Exception:
        try:
            sys.stderr.write(traceback.format_exc())
        except BaseException:
            pass
        print("VitaCAD: Point Style indisponivel")
        return False
