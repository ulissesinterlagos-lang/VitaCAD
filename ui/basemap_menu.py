# -*- coding: utf-8 -*-
"""VitaCAD - atalho "Imagens de mapa" no menu/barra "SIG e intercambio" (Dimensor / Legal).

Menu: rede ON/OFF, provedor atual (radio), configurar, adicionar provedor, carregar na area do desenho, cancelar
download, abrir cache, status. A janela "Configurar imagens de mapa" tem abas Provedores / Rede e coordenadas / Cache.
Toda a logica fica em core/basemap_ops.py (sem Qt); aqui so widgets. O download continua em thread (core/basemaps.py).
Se o menu "SIG e intercambio" nao for encontrado, cria o menu "Imagens de mapa" na barra de menus.
"""
from __future__ import annotations

import sys
import traceback
import unicodedata

from PySide6.QtCore import QSettings, QTimer, QUrl
from PySide6.QtGui import QAction, QActionGroup, QDesktopServices
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QDoubleSpinBox, QFormLayout, QHBoxLayout, QInputDialog,
                               QLabel, QLineEdit, QListWidget, QMenu, QMessageBox, QPushButton, QSpinBox, QTabWidget,
                               QToolButton, QVBoxLayout, QWidget)

from core import basemap_ops as O
from core import basemaps as B

TITLE = "Imagens de mapa"


def _cfg(win):
    c = getattr(win, "_basemap_cfg", None)
    if c is None:
        c = win._basemap_cfg = B.BasemapConfig()
    return c


def _norm(text):
    s = unicodedata.normalize("NFKD", str(text).replace("&", "")).encode("ascii", "ignore").decode("ascii")
    return s.strip().lower()


def _pixel(win):
    try:
        return float(QSettings("VitaCAD", "VitaCAD").value("basemap/pixel", 1.0))
    except Exception:                                    # noqa: BLE001
        return 1.0


def _set_pixel(win, v):
    try:
        QSettings("VitaCAD", "VitaCAD").setValue("basemap/pixel", float(v))
    except Exception:                                    # noqa: BLE001
        pass


def _ask_license(parent, row):
    txt = ("O provedor '%s' tem uso restrito.\n\nTermos: %s\nAtribuicao: %s\n\nVoce confirma que possui direito de uso "
           "(licenca/chave) para baixar e exibir estas imagens?") % (row["name"], row["terms_url"] or "(consulte o provedor)",
                                                                    row["attribution"] or "-")
    return QMessageBox.question(parent, "Licenca do provedor", txt) == QMessageBox.StandardButton.Yes


def _log(win, msg):
    try:
        win.cli.log("BASEMAP: " + msg)
    except Exception:                                    # noqa: BLE001
        print("BASEMAP:", msg)


def _run(win, arg):
    fn = getattr(win, "run_basemap", None)
    if fn is None:
        _log(win, "comando BASEMAP indisponivel (aplique aplicar_prompt_basemaps_pdf.py).")
        return
    fn(arg)


def dispatch(win, key, payload=None, checked=None, parent=None):
    """Executa uma acao do menu/janela. Seguro: erros vao para o console, nunca derrubam a interface."""
    cfg = _cfg(win)
    try:
        if key == "net":
            _log(win, O.set_network(cfg, bool(checked)))
        elif key == "provider":
            ok, msg = O.set_active_provider(cfg, payload, lambda r: _ask_license(parent or win, r))
            _log(win, msg)
        elif key == "dialog":
            BasemapDialog(win).exec()
        elif key == "add":
            AddProviderDialog(win).exec()
        elif key == "load":
            _run(win, O.load_command(_pixel(win)))
        elif key == "cancel":
            _run(win, "CANCELAR")
        elif key == "cache":
            import os
            os.makedirs(cfg.cache_root, exist_ok=True)
            QDesktopServices.openUrl(QUrl.fromLocalFile(cfg.cache_root))
        elif key == "status":
            for ln in O.status_lines(cfg):
                _log(win, ln)
        else:
            _log(win, "acao desconhecida: %s" % key)
    except Exception as exc:                             # noqa: BLE001
        sys.stderr.write(traceback.format_exc())
        _log(win, "erro: %s" % exc)


def _rebuild(win, menu):
    cfg = _cfg(win)
    menu.clear()
    group = QActionGroup(menu)
    group.setExclusive(True)
    for it in O.menu_model(cfg):
        k = it["kind"]
        if k == "sep":
            menu.addSeparator()
        elif k == "title":
            a = menu.addAction(it["label"])
            a.setEnabled(False)
        else:
            a = menu.addAction(it["label"])
            key, payload = it.get("key"), it.get("payload")
            if k in ("check", "radio"):
                a.setCheckable(True)
                a.setChecked(bool(it.get("checked")))
                if k == "radio":
                    group.addAction(a)
            a.triggered.connect(lambda checked=False, kk=key, pp=payload: dispatch(win, kk, pp, checked))


def build_menu(win):
    menu = QMenu(TITLE, win)
    menu.setObjectName("menu_basemap")
    menu.aboutToShow.connect(lambda: _rebuild(win, menu))
    _rebuild(win, menu)
    return menu


def _find_targets(win):
    out, seen = [], set()

    def add(m):
        if m is not None and id(m) not in seen:
            seen.add(id(m))
            out.append(m)

    for act in win.menuBar().actions():
        if _norm(act.text()).startswith("dimensor"):
            m = act.menu()
            if m is not None:
                for sub in m.actions():
                    if sub.menu() is not None and _norm(sub.text()) == "sig e intercambio":
                        add(sub.menu())
    for btn in win.findChildren(QToolButton):
        if _norm(btn.text()) == "sig e intercambio":
            add(btn.menu())
    return out


def _attach(win, menu, final=False):
    if getattr(win, "_basemap_menu_attached", False):
        return
    targets = _find_targets(win)
    for t in targets:
        t.addSeparator()
        t.addAction(menu.menuAction())
    if targets:
        win._basemap_menu_attached = True
        _log(win, "atalho 'Imagens de mapa' adicionado em SIG e intercambio.")
    elif final:
        mb = win.menuBar()
        top = QMenu("&" + TITLE, win)
        top.addAction(menu.menuAction())
        ins = getattr(win, "_insert_before_help", None)
        if ins is not None:
            ins(top)
        else:
            mb.addMenu(top)
        win._basemap_menu_attached = True
        _log(win, "menu 'SIG e intercambio' nao encontrado; criado o menu '%s'." % TITLE)
    else:
        QTimer.singleShot(1200, lambda: _attach(win, menu, True))


def install(win):
    if getattr(win, "_basemap_menu", None) is not None:
        return
    try:
        win._basemap_menu = build_menu(win)
        QTimer.singleShot(500, lambda: _attach(win, win._basemap_menu))
    except Exception as exc:                             # noqa: BLE001
        sys.stderr.write(traceback.format_exc())
        print("VitaCAD: menu de imagens de mapa indisponivel:", exc)


class AddProviderDialog(QDialog):
    def __init__(self, win):
        super().__init__(win)
        self.win = win
        self.setWindowTitle("Adicionar provedor de imagens")
        self.resize(560, 0)
        f = QFormLayout()
        self.e_id, self.e_name, self.e_url = QLineEdit(), QLineEdit(), QLineEdit()
        self.e_url.setPlaceholderText("https://servidor/{z}/{x}/{y}.png   ({q} para quadkey, {key} para chave)")
        self.c_scheme = QComboBox()
        self.c_scheme.addItems(list(O.SCHEMES))
        self.c_ext = QComboBox()
        self.c_ext.addItems(list(O.EXTS))
        self.s_min, self.s_max = QSpinBox(), QSpinBox()
        for s, v in ((self.s_min, 0), (self.s_max, 19)):
            s.setRange(0, 24)
            s.setValue(v)
        self.e_attr, self.e_key = QLineEdit(), QLineEdit()
        for lbl, w in (("Identificador", self.e_id), ("Nome", self.e_name), ("URL", self.e_url), ("Esquema", self.c_scheme),
                       ("Extensao", self.c_ext), ("Zoom minimo", self.s_min), ("Zoom maximo", self.s_max),
                       ("Atribuicao", self.e_attr), ("Chave (se {key})", self.e_key)):
            f.addRow(QLabel(lbl), w)
        self.msg = QLabel("")
        self.msg.setWordWrap(True)
        ok, cancel = QPushButton("Cadastrar"), QPushButton("Fechar")
        ok.clicked.connect(self._ok)
        cancel.clicked.connect(self.reject)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(ok)
        row.addWidget(cancel)
        lay = QVBoxLayout(self)
        lay.addLayout(f)
        lay.addWidget(self.msg)
        lay.addLayout(row)

    def _ok(self):
        ok, msg = O.add_provider(_cfg(self.win), self.e_id.text(), self.e_url.text(), self.e_name.text(),
                                 self.c_scheme.currentText(), self.c_ext.currentText(), self.e_attr.text(),
                                 self.s_min.value(), self.s_max.value(), self.e_key.text())
        self.msg.setText(msg)
        _log(self.win, msg)
        if ok:
            self.accept()


class BasemapDialog(QDialog):
    def __init__(self, win):
        super().__init__(win)
        self.win = win
        self.cfg = _cfg(win)
        self.setWindowTitle("Configurar imagens de mapa")
        self.resize(680, 520)
        tabs = QTabWidget()
        tabs.addTab(self._tab_providers(), "Provedores")
        tabs.addTab(self._tab_net(), "Rede e coordenadas")
        tabs.addTab(self._tab_cache(), "Cache")
        close = QPushButton("Fechar")
        close.clicked.connect(self.accept)
        lay = QVBoxLayout(self)
        lay.addWidget(tabs)
        lay.addWidget(close)
        self._fill()

    def _tab_providers(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        self.lst = QListWidget()
        self.lst.currentRowChanged.connect(self._show_detail)
        self.detail = QLabel("")
        self.detail.setWordWrap(True)
        row = QHBoxLayout()
        for text, slot in (("Tornar atual", self._use), ("Adicionar...", self._add), ("Remover", self._remove),
                           ("Confirmar licenca", self._license), ("Chave...", self._key)):
            b = QPushButton(text)
            b.clicked.connect(slot)
            row.addWidget(b)
        lay.addWidget(self.lst, 1)
        lay.addWidget(self.detail)
        lay.addLayout(row)
        return w

    def _tab_net(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        self.chk_net = QCheckBox("Permitir download de tiles (rede)")
        self.chk_net.toggled.connect(self._net)
        self.lbl_net = QLabel(O.NET_WARNING)
        self.lbl_net.setWordWrap(True)
        f = QFormLayout()
        self.c_datum = QComboBox()
        self.c_datum.addItems(list(O.DATUMS))
        self.s_zone = QSpinBox()
        self.s_zone.setRange(1, 60)
        self.c_hem = QComboBox()
        self.c_hem.addItems(["Sul", "Norte"])
        self.d_e, self.d_n = QDoubleSpinBox(), QDoubleSpinBox()
        for d in (self.d_e, self.d_n):
            d.setRange(-5000.0, 5000.0)
            d.setDecimals(2)
        self.e_pix = QLineEdit()
        for lbl, wd in (("Datum", self.c_datum), ("Fuso UTM", self.s_zone), ("Hemisferio", self.c_hem),
                        ("Deslocamento E (m)", self.d_e), ("Deslocamento N (m)", self.d_n),
                        ("Tamanho do pixel (m)", self.e_pix)):
            f.addRow(QLabel(lbl), wd)
        self.lbl_res = QLabel("")
        self.lbl_res.setWordWrap(True)
        row = QHBoxLayout()
        for text, slot in (("Aplicar", self._apply), ("Carregar na area do desenho", self._load), ("Cancelar download", self._cancel)):
            b = QPushButton(text)
            b.clicked.connect(slot)
            row.addWidget(b)
        for x in (self.chk_net, self.lbl_net):
            lay.addWidget(x)
        lay.addLayout(f)
        lay.addWidget(self.lbl_res)
        lay.addLayout(row)
        lay.addStretch(1)
        return w

    def _tab_cache(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        self.lbl_cache = QLabel("")
        self.lbl_cache.setWordWrap(True)
        b1, b2 = QPushButton("Calcular tamanho"), QPushButton("Abrir pasta")
        b1.clicked.connect(self._cache_calc)
        b2.clicked.connect(lambda: dispatch(self.win, "cache", parent=self))
        lay.addWidget(self.lbl_cache)
        lay.addWidget(b1)
        lay.addWidget(b2)
        lay.addStretch(1)
        return w

    def _fill(self):
        c = self.cfg
        self.rows = O.provider_rows(c)
        self.lst.clear()
        for r in self.rows:
            self.lst.addItem(("\u25cf " if r["active"] else "   ") + O.provider_label(r))
        cur = next((i for i, r in enumerate(self.rows) if r["active"]), 0)
        self.lst.setCurrentRow(cur)
        self.chk_net.blockSignals(True)
        self.chk_net.setChecked(c.allow_network)
        self.chk_net.blockSignals(False)
        self.c_datum.setCurrentText(c.datum)
        self.s_zone.setValue(int(c.zone))
        self.c_hem.setCurrentText("Sul" if c.south else "Norte")
        self.d_e.setValue(float(c.offset[0]))
        self.d_n.setValue(float(c.offset[1]))
        self.e_pix.setText(format(_pixel(self.win), "g"))
        self.lbl_cache.setText("Pasta: " + c.cache_root)

    def _sel(self):
        i = self.lst.currentRow()
        return self.rows[i] if 0 <= i < len(self.rows) else None

    def _show_detail(self, _i=0):
        r = self._sel()
        if r is None:
            self.detail.setText("")
            return
        self.detail.setText("URL: %s\nEsquema: %s | Extensao: %s | Zoom %s-%s\nAtribuicao: %s\nTermos: %s\n%s" % (
            r["url"], r["scheme"], r["ext"], r["min_zoom"], r["max_zoom"], r["attribution"] or "-",
            r["terms_url"] or "-", r["note"]))

    def _use(self):
        r = self._sel()
        if r:
            ok, msg = O.set_active_provider(self.cfg, r["id"], lambda row: _ask_license(self, row))
            _log(self.win, msg)
            self._fill()

    def _add(self):
        AddProviderDialog(self.win).exec()
        self._fill()

    def _remove(self):
        r = self._sel()
        if r:
            ok, msg = O.remove_provider(self.cfg, r["id"])
            _log(self.win, msg)
            self._fill()

    def _license(self):
        r = self._sel()
        if r and _ask_license(self, r):
            self.cfg.acknowledge(r["id"])
            self.cfg.save()
            _log(self.win, "licenca de '%s' confirmada por voce." % r["id"])
            self._fill()

    def _key(self):
        r = self._sel()
        if not r:
            return
        txt, ok = QInputDialog.getText(self, "Chave do provedor", "Chave para '%s':" % r["id"])
        if ok and txt.strip():
            self.cfg.keys[r["id"]] = txt.strip()
            self.cfg.save()
            _log(self.win, "chave registrada para %s." % r["id"])
            self._fill()

    def _net(self, on):
        _log(self.win, O.set_network(self.cfg, on))

    def _apply(self):
        pix = O.parse_pixel(self.e_pix.text())
        if pix is None:
            self.lbl_res.setText("Pixel invalido (0,05 a 1000 m).")
            return
        _set_pixel(self.win, pix)
        ok, msg, avisos = O.apply_coord_settings(self.cfg, self.c_datum.currentText(), self.s_zone.value(),
                                                 self.c_hem.currentText() == "Sul", self.d_e.value(), self.d_n.value())
        self.lbl_res.setText(msg + ("\n" + "\n".join(avisos) if avisos else ""))
        _log(self.win, msg)

    def _load(self):
        self._apply()
        dispatch(self.win, "load", parent=self)

    def _cancel(self):
        dispatch(self.win, "cancel", parent=self)

    def _cache_calc(self):
        root, n, size, trunc = O.cache_info(self.cfg)
        self.lbl_cache.setText("Pasta: %s\n%d%s arquivo(s), %.1f MB" % (root, n, "+" if trunc else "", size / 1e6))
