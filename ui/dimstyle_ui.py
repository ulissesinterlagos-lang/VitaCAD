# -*- coding: utf-8 -*-
"""VitaCAD - Dimension Style Manager (janela) + desenho das cotas por estilo + novas cotas com o estilo atual.

Abre com DIMSTYLE (ou ESTILOCOTA / DDIM), pelo menu Dimension e pelo menu CAD avancado > Cotas. Toda a logica esta em
core/dimstyle_mgr.py (sem Qt); aqui ficam so os widgets, a previa e a ligacao com o desenho.
- Lista de estilos (● atual, * com edicoes nao salvas) com Tornar atual / Novo / Copiar / Renomear / Excluir / Restaurar /
  Importar / Exportar. Abas: Linhas e setas, Texto (fonte, tamanho, cor), Unidades, Unidades angulares, Geral. Previa ao vivo.
- Salvar grava no UNDO, na biblioteca do usuario e (opcional) redesenha as cotas que usam o estilo.
- Cotas com estilo atribuido sao desenhadas por model/dim_render.py (terminadores, fonte, afastamentos); sem estilo, como antes.
- Novas cotas recebem o estilo atual (DSTYLE NOVAS OFF volta ao tamanho automatico antigo; tambem ha a caixa na janela).
"""
from __future__ import annotations

import math
import sys
import traceback

from PySide6.QtCore import QPointF, QRectF, QSettings, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen, QPolygonF, QTransform
from PySide6.QtWidgets import (QCheckBox, QColorDialog, QComboBox, QDialog, QDoubleSpinBox, QFileDialog, QFontComboBox,
                               QFormLayout, QHBoxLayout, QInputDialog, QLabel, QLineEdit, QListWidget, QMessageBox,
                               QPushButton, QSpinBox, QTabWidget, QVBoxLayout, QWidget)

from core.dimstyle_mgr import ManagerModel
from model import dimstyle_ext as X

OPEN_NAMES = {"DIMSTYLE", "ESTILOCOTA", "DDIM", "D"}
DSTYLE_NAMES = {"DSTYLE", "ESTILOSCOTA"}
LABELS = {"arrow_first": X.ARROW_LABELS, "arrow_second": X.ARROW_LABELS, "arrow_leader": X.ARROW_LABELS,
          "arrow_angular": X.ARROW_LABELS, "arrow_continue": X.ARROW_LABELS,
          "arrow_baseline": X.ARROW_LABELS, "arrow_ordinate": X.ARROW_LABELS,
          "text_placement": X.PLACEMENT_LABELS, "zero_suppress": X.ZERO_LABELS, "angle_unit": X.ANGLE_LABELS}
SEPS = {"decimal_sep": [(".", "Ponto (.)"), (",", "Virgula (,)")],
        "thousands_sep": [("", "Nenhum"), (".", "Ponto (.)"), (",", "Virgula (,)"), (" ", "Espaco"), ("'", "Apostrofo")]}
GROUP_ORDER = ["Linhas e setas", "Texto", "Unidades", "Unidades angulares", "Geral"]


class _Store:
    def __init__(self):
        self.q = QSettings("VitaCAD", "VitaCAD")

    def get(self, key, default=None):
        try:
            v = self.q.value(key, default)
            return default if v is None else v
        except Exception:                                   # noqa: BLE001
            return default

    def set(self, key, value):
        try:
            self.q.setValue(key, value)
        except Exception:                                   # noqa: BLE001
            pass


# ------------------------------------------------------------------ desenho das cotas por estilo
def _col(c, default):
    return default if c in ("BYLAYER", "BYBLOCK", None, "") else QColor(c)


def _text_item(ad, pr, color):
    font = QFont(pr.font) if pr.font else QFont(getattr(ad, "_font", QFont()))
    font.setBold(bool(pr.bold))
    font.setItalic(bool(pr.italic))
    item = ad.scene.addSimpleText(str(pr.text), font)
    br = item.boundingRect()
    s = pr.height / (br.height() or 1.0)
    ox = -br.width() / 2.0 if pr.align == "center" else 0.0
    a = math.radians(pr.rotation)
    ca, sa = math.cos(a), math.sin(a)
    x, y = pr.points[0]
    item.setTransform(QTransform(ca * s, sa * s, sa * s, -ca * s, x + ca * s * ox, y + sa * s * ox))
    item.setBrush(QBrush(QColor(color)))
    return item


def draw_styled(ad, prims, pen, color, selected=False):
    """Cria os itens da cota na cena a partir das primitivas estilizadas. Retorna a lista de itens."""
    out = []
    for pr in prims:
        c = color if selected else _col(pr.color, color)
        if pr.kind == "line":
            p = QPen(pen)
            p.setColor(QColor(c))
            (ax, ay), (bx, by) = pr.points
            out.append(ad.scene.addLine(ax, ay, bx, by, p))
        elif pr.kind == "poly":
            p = QPen(pen)
            p.setColor(QColor(c))
            out.append(ad.scene.addPath(ad._path(pr.points, True), p, QBrush(QColor(c)) if pr.filled else QBrush()))
        elif pr.kind == "text":
            out.append(_text_item(ad, pr, c))
    return out


def install_render(win):
    ad = win.adapter
    if getattr(ad, "_styled_dims", False):
        return
    ad._styled_dims = True
    orig = ad._build_one

    def build(e, pen, color):
        try:
            name = getattr(e, "dim_style", "") if e.kind == "dimension" else ""
            if name:
                book = win.model.dimstyles
                k = book.find(name)
                if k:
                    from model import dim_render as DR
                    prims = DR.styled_primitives(e, book.styles[k])
                    if prims is not None:
                        return draw_styled(ad, prims, pen, color, selected=e.id in getattr(ad, "selected", ()))
        except Exception:                                   # noqa: BLE001
            sys.stderr.write(traceback.format_exc())
        return orig(e, pen, color)
    ad._build_one = build


def install_new_dims(win, mgr):
    m = win.model
    if getattr(m, "_dims_use_style", False):
        return
    m._dims_use_style = True
    for name in ("dimension", "dimension_radial"):
        orig = getattr(m, name, None)
        if orig is None:
            continue

        def wrap(*a, _o=orig, **k):
            eid = _o(*a, **k)
            try:
                if mgr.new_dims_enabled():
                    m.dimstyles.apply_to_entity(m.entities[eid], None)
            except Exception:                               # noqa: BLE001
                sys.stderr.write(traceback.format_exc())
            return eid
        setattr(m, name, wrap)


# ------------------------------------------------------------------ previa
class StylePreview(QWidget):
    def __init__(self, mgr, parent=None):
        super().__init__(parent)
        self.mgr = mgr
        self.name = None
        self.setMinimumHeight(170)

    def set_style(self, name):
        self.name = name
        self.update()

    def samples(self, st):
        from model import dim_render as DR
        from model.cad_model import Entity
        u = max(st.text_height * st.scale, st.arrow_size * st.scale, 1e-6)
        L, r = 40 * u, 6 * u
        e1 = Entity(-1, "dimension", [(0.0, 0.0), (L, 0.0), (L / 2, 8 * u)], dim_kind="aligned",
                    text=X.format_number(st, 1234.5678), height=st.text_height * st.scale)
        c = (L * 1.7, 8 * u)
        e2 = Entity(-2, "dimension", [c, (c[0] + r * 0.7, c[1] + r * 0.7)], radius=r, dim_kind="radius",
                    text="R" + X.format_number(st, 12.5), height=st.text_height * st.scale)
        prims = (DR.styled_primitives(e1, st) or []) + (DR.styled_primitives(e2, st) or [])
        return prims, (c, r), L

    def paintEvent(self, ev):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#101620"))
        if not self.name:
            return
        try:
            st = self.mgr.style_for_edit(self.name)
            prims, (c, r), L = self.samples(st)
        except Exception:                                   # noqa: BLE001
            return
        xs, ys = [c[0] - r, c[0] + r, 0.0, L], [c[1] - r, c[1] + r, 0.0]
        for pr in prims:
            for x, y in pr.points:
                xs.append(x)
                ys.append(y)
            if pr.kind == "text":
                xs += [pr.points[0][0] - pr.height * len(pr.text) * 0.3, pr.points[0][0] + pr.height * len(pr.text) * 0.3]
                ys.append(pr.points[0][1] - pr.height)
        bw, bh = max(max(xs) - min(xs), 1e-9), max(max(ys) - min(ys), 1e-9)
        w, h = self.width(), self.height()
        sc = min((w - 24) / bw, (h - 24) / bh)
        cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2

        def to(pt):
            return QPointF((pt[0] - cx) * sc + w / 2, -(pt[1] - cy) * sc + h / 2)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        base = QColor("#D0D7E2")
        pen = QPen(base)
        pen.setWidthF(1.0)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(to(c), r * sc, r * sc)
        for pr in prims:
            col = _col(pr.color, base)
            if pr.kind == "line":
                pen.setColor(QColor(col))
                p.setPen(pen)
                p.drawLine(to(pr.points[0]), to(pr.points[1]))
            elif pr.kind == "poly":
                pen.setColor(QColor(col))
                p.setPen(pen)
                p.setBrush(QBrush(QColor(col)) if pr.filled else Qt.BrushStyle.NoBrush)
                p.drawPolygon(QPolygonF([to(q) for q in pr.points]))
                p.setBrush(Qt.BrushStyle.NoBrush)
            elif pr.kind == "text":
                f = QFont(pr.font or "Arial")
                f.setPixelSize(max(7, int(pr.height * sc)))
                f.setBold(bool(pr.bold))
                f.setItalic(bool(pr.italic))
                p.setFont(f)
                p.setPen(QColor(col))
                fm = p.fontMetrics()
                a = to(pr.points[0])
                p.save()
                p.translate(a)
                p.rotate(-pr.rotation)
                p.drawText(QPointF(-fm.horizontalAdvance(pr.text) / 2.0, fm.ascent()), pr.text)
                p.restore()
        p.end()


# ------------------------------------------------------------------ janela
class DimStyleDialog(QDialog):
    def __init__(self, win, mgr):
        super().__init__(win)
        self.win, self.mgr = win, mgr
        self.cur = None
        self.rows = []
        self.editors = {}
        self._loading = False
        self.setWindowTitle("Dimension Style Manager")
        self.resize(1000, 660)
        root = QHBoxLayout(self)
        left = QVBoxLayout()
        left.addWidget(QLabel("Estilos  (\u25cf atual,  * nao salvo)"))
        self.lst = QListWidget()
        self.lst.currentRowChanged.connect(self._on_row)
        left.addWidget(self.lst, 1)
        for text, fn in (("Tornar atual", self._cur), ("Novo...", self._new), ("Copiar...", self._copy),
                         ("Renomear...", self._rename), ("Excluir", self._delete), ("Restaurar padrao", self._reset),
                         ("Importar...", self._import), ("Exportar...", self._export)):
            b = QPushButton(text)
            b.clicked.connect(lambda checked=False, f=fn: f())
            left.addWidget(b)
        right = QVBoxLayout()
        self.info = QLabel("")
        self.info.setWordWrap(True)
        right.addWidget(self.info)
        self.tabs = QTabWidget()
        by_group = {}
        for f in X.FIELDS:
            by_group.setdefault(f[2], []).append(f)
        for g in GROUP_ORDER:
            if g not in by_group:
                continue
            page = QWidget()
            form = QFormLayout(page)
            for f in by_group[g]:
                w, setter = self._make_editor(f)
                self.editors[f[0]] = (w, setter)
                form.addRow(QLabel(f[1]), w)
            self.tabs.addTab(page, g)
        right.addWidget(self.tabs, 1)
        self.preview = StylePreview(mgr)
        right.addWidget(self.preview)
        self.status = QLabel("")
        self.status.setStyleSheet("color:#FF6B6B;")
        right.addWidget(self.status)
        self.chk_new = QCheckBox("Novas cotas usam o estilo atual (desmarcado = tamanho automatico antigo)")
        self.chk_new.setChecked(mgr.new_dims_enabled())
        self.chk_new.toggled.connect(lambda on: mgr.set_new_dims_enabled(on))
        self.chk_upd = QCheckBox("Ao salvar, atualizar as cotas que usam o estilo")
        self.chk_upd.setChecked(True)
        right.addWidget(self.chk_new)
        right.addWidget(self.chk_upd)
        bar = QHBoxLayout()
        for text, fn in (("Aplicar a todas as cotas", self._apply_all), ("Aplicar a selecao", self._apply_sel)):
            b = QPushButton(text)
            b.clicked.connect(lambda checked=False, f=fn: f())
            bar.addWidget(b)
        bar.addStretch(1)
        b_save, b_close = QPushButton("Salvar"), QPushButton("Fechar")
        b_save.clicked.connect(lambda checked=False: self._save())
        b_close.clicked.connect(lambda checked=False: self.reject())
        bar.addWidget(b_save)
        bar.addWidget(b_close)
        right.addLayout(bar)
        root.addLayout(left, 0)
        root.addLayout(right, 1)
        self._refresh_list(mgr.book.current)

    # ---- editores
    def _make_editor(self, f):
        name, _label, _g, kind, lo, hi = f
        cb = lambda v, n=name: self._edited(n, v)                      # noqa: E731
        if kind == "float":
            w = QDoubleSpinBox()
            w.setDecimals(6 if name == "unit_scale" else 4)
            w.setRange(lo, hi)
            w.setSingleStep(0.1)
            w.valueChanged.connect(cb)
            return w, w.setValue
        if kind == "int":
            w = QSpinBox()
            w.setRange(lo, hi)
            w.valueChanged.connect(cb)
            return w, w.setValue
        if kind == "bool":
            w = QCheckBox()
            w.toggled.connect(cb)
            return w, w.setChecked
        if kind in ("enum", "sep", "tsep"):
            w = QComboBox()
            items = SEPS[name] if kind in ("sep", "tsep") else [(k, LABELS[name][k]) for k in lo]
            for k, text in items:
                w.addItem(text, k)
            w.currentIndexChanged.connect(lambda _i, ww=w, n=name: self._edited(n, ww.currentData()))

            def setc(v, ww=w):
                i = ww.findData(v)
                ww.setCurrentIndex(i if i >= 0 else 0)
            return w, setc
        if name == "font":
            w = QFontComboBox()
            w.currentFontChanged.connect(lambda font, n=name: self._edited(n, font.family()))
            return w, lambda v, ww=w: ww.setCurrentFont(QFont(v))
        if kind == "color":
            box = QWidget()
            lay = QHBoxLayout(box)
            lay.setContentsMargins(0, 0, 0, 0)
            le = QLineEdit()
            le.editingFinished.connect(lambda ww=le, n=name: self._edited(n, ww.text()))
            pick, bylayer = QPushButton("Cor..."), QPushButton("Por camada")

            def choose(checked=False, ww=le, n=name):
                col = QColorDialog.getColor(QColor(ww.text() if ww.text().startswith("#") else "#FFFFFF"), self, "Cor")
                if col.isValid():
                    ww.setText(col.name().upper())
                    self._edited(n, ww.text())
            pick.clicked.connect(choose)
            bylayer.clicked.connect(lambda checked=False, ww=le, n=name: (ww.setText("BYLAYER"), self._edited(n, "BYLAYER")))
            for x in (le, pick, bylayer):
                lay.addWidget(x)
            return box, le.setText
        w = QLineEdit()
        w.textChanged.connect(cb)
        return w, w.setText

    def _edited(self, name, value):
        if self._loading or self.cur is None:
            return
        err = self.mgr.set_field(self.cur, name, value)
        self.status.setText(err or "")
        self._refresh_list(self.cur, reload=False)
        self.preview.set_style(self.cur)

    # ---- lista
    def _label(self, n, usage):
        use = usage.get(n, 0)
        return "%s%s%s%s" % ("\u25cf " if n == self.mgr.book.current else "   ", n, " *" if self.mgr.is_dirty(n) else "",
                             "   (%d)" % use if use else "")

    def _refresh_list(self, select=None, reload=True):
        self.rows = self.mgr.names()
        usage = self.mgr.usage()
        self.lst.blockSignals(True)
        self.lst.clear()
        for n in self.rows:
            self.lst.addItem(self._label(n, usage))
        if select and select in self.rows:
            self.lst.setCurrentRow(self.rows.index(select))
        self.lst.blockSignals(False)
        if select and select in self.rows:
            if reload:
                self._select(select)
            else:
                self.cur = select

    def _on_row(self, i):
        if 0 <= i < len(self.rows):
            self._select(self.rows[i])

    def _select(self, name):
        self.cur = name
        self._loading = True
        try:
            st = self.mgr.style_for_edit(name)
            for fname, (_w, setter) in self.editors.items():
                setter(getattr(st, fname))
        finally:
            self._loading = False
        use = self.mgr.usage().get(name, 0)
        self.info.setText("Estilo %s%s%s - %d cota(s) usam este estilo.%s" % (
            name, " (atual)" if name == self.mgr.book.current else "", " [embutido]" if self.mgr.book.is_builtin(name) else "",
            use, ("\n" + st.description) if st.description else ""))
        self.preview.set_style(name)

    # ---- acoes
    def _warn(self, msg):
        QMessageBox.warning(self, "Dimension Style Manager", str(msg))

    def _ask_name(self, title, default=""):
        text, ok = QInputDialog.getText(self, title, "Nome do estilo:", QLineEdit.EchoMode.Normal, default)
        return text.strip() if ok and text.strip() else None

    def _guard(self, fn, select=None):
        try:
            r = fn()
        except (ValueError, OSError) as exc:
            self._warn(exc)
            return None
        self._refresh_list(select or self.cur)
        return r

    def _cur(self):
        if self.cur:
            self._guard(lambda: self.mgr.set_current(self.cur))

    def _new(self):
        n = self._ask_name("Novo estilo")
        if n and self.cur:
            self._guard(lambda: self.mgr.new(n, self.cur), n)

    def _copy(self):
        n = self._ask_name("Copiar estilo", (self.cur or "") + "_copia")
        if n and self.cur:
            self._guard(lambda: self.mgr.copy(self.cur, n), n)

    def _rename(self):
        n = self._ask_name("Renomear estilo", self.cur or "")
        if n and self.cur and n != self.cur:
            self._guard(lambda: self.mgr.rename(self.cur, n), n)

    def _delete(self):
        if not self.cur:
            return
        use = self.mgr.usage().get(self.cur, 0)
        repl = None
        if use:
            others = [n for n in self.mgr.names() if n != self.cur]
            item, ok = QInputDialog.getItem(self, "Excluir estilo", "Em uso por %d cota(s). Substituir por:" % use, others, 0, False)
            if not ok:
                return
            repl = item
        elif QMessageBox.question(self, "Excluir estilo", "Excluir o estilo %s?" % self.cur) != QMessageBox.StandardButton.Yes:
            return
        self._guard(lambda: self.mgr.delete(self.cur, repl), "PADRAO")

    def _reset(self):
        if self.cur and self.mgr.book.is_builtin(self.cur) and QMessageBox.question(
                self, "Restaurar", "Restaurar %s aos valores de fabrica?" % self.cur) == QMessageBox.StandardButton.Yes:
            self._guard(lambda: self.mgr.reset(self.cur))
        elif self.cur and not self.mgr.book.is_builtin(self.cur):
            self._warn("%s nao e um estilo embutido." % self.cur)

    def _import(self):
        path, _f = QFileDialog.getOpenFileName(self, "Importar estilos", "", "Estilos de cota (*.json)")
        if not path:
            return
        item, ok = QInputDialog.getItem(self, "Importar", "Se o nome ja existir:", ["Renomear", "Ignorar", "Substituir"], 0, False)
        if not ok:
            return
        mode = {"Renomear": "rename", "Ignorar": "skip", "Substituir": "overwrite"}.get(item, "rename")
        r = self._guard(lambda: self.mgr.import_file(path, mode))
        if r:
            self.status.setText("Importados: " + ", ".join("%s (%s)" % x for x in r[0]))

    def _export(self):
        path, _f = QFileDialog.getSaveFileName(self, "Exportar estilos", "estilos_cota.json", "Estilos de cota (*.json)")
        if not path:
            return
        ans = QMessageBox.question(self, "Exportar", "Exportar TODOS os estilos?\n(Nao = apenas o selecionado)")
        names = None if ans == QMessageBox.StandardButton.Yes else [self.cur]
        self._guard(lambda: self.mgr.export_file(path, names))

    def _save(self):
        try:
            res = self.mgr.commit(self.chk_upd.isChecked())
        except ValueError as exc:
            self._warn(exc)
            return False
        msg = "Salvo: %s (%d cota(s) atualizada(s))." % (", ".join(res["estilos"]) or "nada a salvar", res["cotas"])
        if res["aviso"]:
            msg += "  Aviso: " + res["aviso"]
        self.status.setText(msg)
        self._refresh_list(self.cur)
        return True

    def _apply_all(self):
        if self.cur and (not self.mgr.is_dirty() or self._save()):
            n = self._guard(lambda: self.mgr.apply_all(self.cur))
            if n is not None:
                self.status.setText("Estilo %s aplicado a %d cota(s)." % (self.cur, n))

    def _apply_sel(self):
        if self.cur and (not self.mgr.is_dirty() or self._save()):
            n = self._guard(lambda: self.mgr.apply_selected(self.cur))
            if n is not None:
                self.status.setText("Estilo %s aplicado a %d cota(s) selecionada(s)." % (self.cur, n))

    def reject(self):
        if self.mgr.is_dirty():
            ans = QMessageBox.question(self, "Alteracoes nao salvas", "Salvar as alteracoes antes de fechar?\n(Nao = descartar)")
            if ans == QMessageBox.StandardButton.Yes:
                if not self._save():
                    return
            else:
                self.mgr.discard()
        super().reject()


def open_dialog(win, mgr):
    try:
        DimStyleDialog(win, mgr).exec()
        win.viewport.viewport().update()
    except Exception as exc:                                # noqa: BLE001
        sys.stderr.write(traceback.format_exc())
        try:
            win.cli.log("DIMSTYLE: erro ao abrir a janela: %s" % exc)
        except Exception:                                   # noqa: BLE001
            pass


def _find_menu(win, name):
    for act in win.menuBar().actions():
        if act.text().replace("&", "").strip().lower() == name and act.menu() is not None:
            return act.menu()
    return None


def install(win):
    try:
        if getattr(win, "dimstyle_ui", None) is not None:
            return
        if not isinstance(getattr(win.model, "dimstyles", None), X.StyleBookEx):
            print("VitaCAD: Dimension Style Manager precisa da fase 5a (aplicar_dimstyle.py).")
            return
        mgr = win.dimstyle_ui = ManagerModel(win, settings=_Store())
        install_render(win)
        install_new_dims(win, mgr)
        menu = _find_menu(win, "dimension")
        if menu is not None:
            menu.addSeparator()
            menu.addAction("Dimension Style Manager...").triggered.connect(lambda checked=False: open_dialog(win, mgr))
        cm = win.commands
        orig = cm.start

        def start(token):
            parts = (token or "").strip().split(None, 1)
            h = parts[0].upper() if parts else ""
            rest = parts[1].strip() if len(parts) > 1 else ""
            if h in OPEN_NAMES:
                cm.cancel(silent=True)
                open_dialog(win, mgr)
                return
            if h in DSTYLE_NAMES and rest.upper().split(None, 1)[:1] == ["NOVAS"]:
                cm.cancel(silent=True)
                arg = rest.upper().split()[1:] or [""]
                if arg[0] in ("ON", "SIM", "1"):
                    mgr.set_new_dims_enabled(True)
                elif arg[0] in ("OFF", "NAO", "0"):
                    mgr.set_new_dims_enabled(False)
                win.cli.log("Novas cotas usam o estilo atual: %s." % ("SIM" if mgr.new_dims_enabled() else "NAO (tamanho automatico)"))
                return
            orig(token)
        cm.start = start
    except Exception as exc:                                # noqa: BLE001
        sys.stderr.write(traceback.format_exc())
        print("VitaCAD: Dimension Style Manager indisponivel:", exc)
