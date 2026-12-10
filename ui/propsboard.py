# -*- coding: utf-8 -*-
"""VitaCAD - quadro de propriedades (Fase A, v2): arvore Propriedade/Valor com secoes, ao estilo do painel Propriedades do AutoCAD.

Acrescenta ao painel Propriedades (aba existente) um quadro de leitura com Geral, Geometria, Ponto topografico e Resumo da selecao;
os controles de edicao antigos continuam abaixo. Duplo clique copia o valor; menu de contexto copia tudo.
Corrige o sumico dos nomes dos campos: os rotulos do formulario recebem largura minima explicita e sao reafirmados 2,5 s depois.
v2: o painel e localizado por varios nomes de atributo e, se preciso, pela classe PropertiesPanel (a v1 procurava so 'propspanel');
agora qualquer falha de instalacao e escrita na linha de comando e no console.
Comandos: PROPTXT (imprime as propriedades da selecao na linha de comando) e PROPDIAG (diagnostico dos rotulos do painel).
Redundancia de seguranca: tudo em try/except; se algo falhar o painel antigo segue funcionando.
"""
from __future__ import annotations

import sys
import traceback

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QGuiApplication
from PySide6.QtWidgets import QFormLayout, QLabel, QMenu, QScrollArea, QSizePolicy, QTreeWidget, QTreeWidgetItem, QWidget

from core import propsinfo as PI

MIN_LABEL_W = 96


def _warn(where):
    sys.stderr.write("VitaCAD propsboard (%s):\n%s" % (where, traceback.format_exc()))


class Board(QTreeWidget):
    def __init__(self, panel):
        super().__init__()
        self.panel = panel
        self.sections = []
        self.setColumnCount(2)
        self.setHeaderLabels(["Propriedade", "Valor"])
        self.setRootIsDecorated(True)
        self.setAlternatingRowColors(True)
        self.setUniformRowHeights(True)
        self.setMinimumHeight(170)
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Expanding)
        self.setEditTriggers(QTreeWidget.EditTrigger.NoEditTriggers)
        self.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._menu)
        self.itemDoubleClicked.connect(self._copy_item)
        self.header().setStretchLastSection(True)
        self.setColumnWidth(0, 150)

    def fill(self, sections):
        self.sections = sections
        self.setUpdatesEnabled(False)
        try:
            self.clear()
            bold = QFont(self.font())
            bold.setBold(True)
            for title, rows in sections:
                top = QTreeWidgetItem([title, ""])
                top.setFont(0, bold)
                top.setFlags(Qt.ItemFlag.ItemIsEnabled)
                self.addTopLevelItem(top)
                for lab, val in rows:
                    it = QTreeWidgetItem([lab, val])
                    it.setToolTip(0, lab)
                    it.setToolTip(1, val)
                    top.addChild(it)
                top.setExpanded(True)
        finally:
            self.setUpdatesEnabled(True)

    def _copy_item(self, item, col):
        if item.parent() is not None:
            QGuiApplication.clipboard().setText(item.text(1))

    def _menu(self, pos):
        it = self.itemAt(pos)
        m = QMenu(self)
        if it is not None and it.parent() is not None:
            m.addAction("Copiar valor", lambda: QGuiApplication.clipboard().setText(it.text(1)))
        m.addAction("Copiar tudo", lambda: QGuiApplication.clipboard().setText(PI.sections_text(self.sections)))
        m.exec(self.viewport().mapToGlobal(pos))


def _fix_labels(panel):
    form = getattr(panel, "form", None)
    if form is None:
        return
    role = getattr(QFormLayout, "ItemRole", QFormLayout).LabelRole
    for i in range(form.rowCount()):
        item = form.itemAt(i, role)
        w = item.widget() if item is not None else None
        if w is not None:
            w.setMinimumWidth(MIN_LABEL_W)
            w.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
            w.show()


def _signature(panel):
    m = panel.model
    out = []
    for i in sorted(panel.sel):
        e = m.entities.get(i)
        if e is None:
            continue
        out.append((i, getattr(e, "layer", None), tuple(tuple(p) for p in (getattr(e, "points", ()) or ())), getattr(e, "radius", None),
                    getattr(e, "text", None), getattr(e, "closed", None)))
    return (len(m.entities), tuple(out))


def refresh(panel, force=False):
    board = getattr(panel, "_vc_board", None)
    if board is None:
        return
    try:
        sig = _signature(panel)
        if not force and sig == getattr(panel, "_vc_sig", None):
            return
        panel._vc_sig = sig
        board.fill(PI.build_sections(panel.model, set(panel.sel)))
    except Exception:                                           # noqa: BLE001
        _warn("refresh")


def _find_panel(win):
    """Acha o painel Propriedades: tenta nomes de atributo conhecidos e, se falhar, procura pela classe."""
    for n in ("props_panel", "propspanel", "properties_panel", "propertiespanel"):
        p = getattr(win, n, None)
        if p is not None:
            return p
    try:
        for w in win.findChildren(QWidget):
            if type(w).__name__ == "PropertiesPanel":
                return w
    except Exception:                                           # noqa: BLE001
        _warn("find_panel")
    return None


def _command_lines(win, token):
    text = (token or "").strip().upper()
    panel = getattr(win, "_vc_props_panel", None)
    if panel is None:
        return None
    if text == "PROPTXT":
        return PI.sections_text(PI.build_sections(panel.model, set(panel.sel))).splitlines()
    if text == "PROPDIAG":
        out = ["PROPDIAG: rótulos do painel Propriedades"]
        for lb in panel.findChildren(QLabel)[:60]:
            out.append("%-24s visivel=%s larg=%d min=%d pol=%s wrap=%s" % (lb.text()[:24], lb.isVisible(), lb.width(), lb.minimumWidth(),
                                                                           lb.sizePolicy().horizontalPolicy().name, lb.wordWrap()))
        board = getattr(panel, "_vc_board", None)
        out.append("quadro: %s | seleção: %d objeto(s)" % ("ativo" if board is not None else "ausente", len(panel.sel)))
        return out
    return None


def install(win):
    panel = _find_panel(win)
    if panel is None:
        sys.stderr.write("VitaCAD propsboard: painel Propriedades nao encontrado.\n")
        try:
            win.cli.log("Quadro de propriedades: painel Propriedades nao encontrado (veja o console).")
        except Exception:                                       # noqa: BLE001
            pass
        return False
    if getattr(panel, "_vc_board", None) is not None:
        return False
    win._vc_props_panel = panel
    try:
        board = Board(panel)
        lay = panel.layout()
        idx = None
        for i in range(lay.count()):
            w = lay.itemAt(i).widget()
            if isinstance(w, QScrollArea):
                idx = i
                break
        lay.insertWidget(min(2, lay.count()) if idx is None else idx, board, 3)
        panel._vc_board, panel._vc_sig = board, None
        orig = panel.rebuild

        def rebuild(*a, **k):
            r = orig(*a, **k)
            try:
                _fix_labels(panel)
                QTimer.singleShot(2500, lambda: _fix_labels(panel))
            except Exception:                                   # noqa: BLE001
                _warn("fix_labels")
            refresh(panel, force=True)
            return r

        panel.rebuild = rebuild
        timer = QTimer(panel)
        timer.setInterval(700)
        timer.timeout.connect(lambda: refresh(panel) if panel.isVisible() else None)
        timer.start()
        panel._vc_timer = timer
        cm = win.commands
        prev = cm.start

        def start(token, _p=prev):
            lines = _command_lines(win, token)
            if lines is not None:
                cm.cancel(silent=True)
                for ln in lines:
                    win.cli.log(ln)
                return
            _p(token)

        cm.start = start
        rebuild()
        win.cli.log("Quadro de propriedades ativo (comandos PROPTXT e PROPDIAG).")
        return True
    except Exception:                                           # noqa: BLE001
        _warn("install")
        try:
            win.cli.log("Quadro de propriedades: falha ao instalar (veja o console).")
        except Exception:                                       # noqa: BLE001
            pass
        return False
