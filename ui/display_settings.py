"""VitaCAD - exibicao adaptativa por monitor (resolucao, fontes, barras e paineis).

Instalado por main.py (display_settings.install(win, app)) ANTES de win.show(); nao altera nenhum
arquivo de interface existente. O que faz:
- detecta a area util do monitor e escolhe um perfil automatico (core/display_ops.py);
- reescala o QSS (paddings/margens/bordas por 'ui_scale'; fonte por 'font_px'), intercepta
  win.setStyleSheet para que trocas de cor de destaque continuem escaladas;
- ajusta icones e rotulos das barras (modo "somente icones"), larguras dos paineis, altura da linha
  de comando e visibilidade dos paineis; cabe a janela no monitor;
- salva o perfil POR MONITOR (QSettings) e reaplica ao mover a janela para outro monitor;
- menu Exibicao: opcoes, aumentar/diminuir interface, restaurar automatico, paineis.
"""
from __future__ import annotations

import sys
import traceback

from PySide6.QtCore import QSettings, QSize, QTimer, Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QFormLayout, QHBoxLayout, QLabel, QMenu,
                               QPushButton, QSpinBox, QToolBar, QToolButton, QVBoxLayout)

from core import display_ops as D

_TS = {0: Qt.ToolButtonStyle.ToolButtonIconOnly, 1: Qt.ToolButtonStyle.ToolButtonTextOnly,
       2: Qt.ToolButtonStyle.ToolButtonTextBesideIcon, 3: Qt.ToolButtonStyle.ToolButtonTextUnderIcon,
       4: Qt.ToolButtonStyle.ToolButtonFollowStyle}


def _ts_int(style):
    v = getattr(style, "value", style)
    return int(v)


def _settings():
    return QSettings("VitaCAD", "VitaCAD")


def _screen(win):
    scr = None
    try:
        scr = win.screen()
    except Exception:
        pass
    return scr or QGuiApplication.primaryScreen()


def _avail(scr):
    g = scr.availableGeometry()
    return g.width(), g.height()


def _key(scr):
    g = scr.geometry()
    return D.screen_key(g.width(), g.height(), scr.devicePixelRatio())


def load_profile(scr):
    auto = D.auto_profile(*_avail(scr))
    raw = _settings().value("display/" + _key(scr), "")
    if raw:
        p = D.from_json(str(raw), auto)
        p.mode = "custom"
        return p
    return auto


def save_profile(scr, p):
    p.mode = "custom"
    _settings().setValue("display/" + _key(scr), D.to_json(p))


def reset_profile(scr):
    _settings().remove("display/" + _key(scr))
    return D.auto_profile(*_avail(scr))


def apply_profile(win, p):
    st = win._display
    st["profile"] = p
    st["orig_set"](D.scale_qss(st["raw"], p.ui_scale, p.font_px))
    for tb in win.findChildren(QToolBar):
        tb.setIconSize(QSize(p.icon_px, p.icon_px))
        for btn in tb.findChildren(QToolButton):
            if btn.menu() is None:
                continue
            if btn.property("vc_ts0") is None:
                btn.setProperty("vc_ts0", _ts_int(btn.toolButtonStyle()))
            if p.icons_only:
                btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
            else:
                btn.setToolButtonStyle(_TS.get(int(btn.property("vc_ts0")), Qt.ToolButtonStyle.ToolButtonTextBesideIcon))
    for name, flag in (("dock_left", p.show_left), ("dock_right", p.show_right), ("dock_cli", p.show_cli)):
        d = getattr(win, name, None)
        if d is not None:
            d.setVisible(flag)
    for name, size, ori in (("dock_left", p.left_w, Qt.Orientation.Horizontal),
                            ("dock_right", p.right_w, Qt.Orientation.Horizontal),
                            ("dock_cli", p.cli_h, Qt.Orientation.Vertical)):
        d = getattr(win, name, None)
        if d is not None and not d.isHidden():
            win.resizeDocks([d], [int(size)], ori)
    act = st.get("act_icons")
    if act is not None:
        act.blockSignals(True)
        act.setChecked(p.icons_only)
        act.blockSignals(False)


def fit_window(win, scr, allow_maximize=True):
    g = scr.availableGeometry()
    win.resize(min(win.width(), g.width()), min(win.height(), g.height()))
    if allow_maximize and win._display["profile"].maximize and not win.isMaximized():
        win.setWindowState(win.windowState() | Qt.WindowState.WindowMaximized)


class DisplayDialog(QDialog):
    def __init__(self, win):
        super().__init__(win)
        self.win = win
        self.scr = _screen(win)
        self.start = win._display["profile"]
        self._loading = True
        self.setWindowTitle("VitaCAD - Opcoes de exibicao")
        w, h = _avail(self.scr)
        info = QLabel("Monitor atual: %dx%d uteis (escala do sistema %d%%). O perfil e salvo para este monitor; "
                      "ao mudar de monitor o programa usa o perfil dele (ou o automatico)." %
                      (w, h, round(self.scr.devicePixelRatio() * 100)))
        info.setWordWrap(True)
        self.cb_preset = QComboBox()
        self.cb_preset.addItems(["Personalizado", "Automatico (deteccao)"] + [n for n, _s in D.PRESETS])
        self.sp_scale = QSpinBox()
        self.sp_scale.setRange(60, 160)
        self.sp_scale.setSuffix(" %")
        self.sp_font = QSpinBox()
        self.sp_font.setRange(8, 24)
        self.sp_font.setSuffix(" px")
        self.cb_icon = QComboBox()
        self.cb_icon.addItems(["16", "20", "24", "28", "32"])
        self.ck_icons_only = QCheckBox("Botoes de grupo das barras somente com icone (nome no tooltip)")
        self.sp_left, self.sp_right, self.sp_cli = QSpinBox(), QSpinBox(), QSpinBox()
        for sp, lo, hi in ((self.sp_left, 160, 700), (self.sp_right, 140, 600), (self.sp_cli, 60, 400)):
            sp.setRange(lo, hi)
            sp.setSuffix(" px")
        self.ck_left = QCheckBox("Painel esquerdo (Gerenciador)")
        self.ck_right = QCheckBox("Painel direito (Controles)")
        self.ck_cli = QCheckBox("Linha de comando")
        self.ck_max = QCheckBox("Maximizar a janela ao abrir neste monitor")
        form = QFormLayout()
        form.addRow("Modelo:", self.cb_preset)
        form.addRow("Escala da interface:", self.sp_scale)
        form.addRow("Tamanho da fonte:", self.sp_font)
        form.addRow("Tamanho dos icones:", self.cb_icon)
        form.addRow("", self.ck_icons_only)
        form.addRow("Largura painel esquerdo:", self.sp_left)
        form.addRow("Largura painel direito:", self.sp_right)
        form.addRow("Altura linha de comando:", self.sp_cli)
        form.addRow("", self.ck_left)
        form.addRow("", self.ck_right)
        form.addRow("", self.ck_cli)
        form.addRow("", self.ck_max)
        b_auto, b_cancel, b_ok = QPushButton("Automatico"), QPushButton("Cancelar"), QPushButton("Aplicar e salvar")
        b_ok.setObjectName("accent")
        row = QHBoxLayout()
        row.addWidget(b_auto)
        row.addStretch(1)
        row.addWidget(b_cancel)
        row.addWidget(b_ok)
        root = QVBoxLayout(self)
        root.addWidget(info)
        root.addLayout(form)
        root.addLayout(row)
        self._fill(self.start)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._preview)
        for w_ in (self.sp_scale, self.sp_font, self.sp_left, self.sp_right, self.sp_cli):
            w_.valueChanged.connect(self._changed)
        for w_ in (self.cb_icon,):
            w_.currentIndexChanged.connect(self._changed)
        for w_ in (self.ck_icons_only, self.ck_left, self.ck_right, self.ck_cli, self.ck_max):
            w_.toggled.connect(self._changed)
        self.cb_preset.currentIndexChanged.connect(self._preset)
        b_auto.clicked.connect(self._auto)
        b_cancel.clicked.connect(self._cancel)
        b_ok.clicked.connect(self._ok)

    def _fill(self, p):
        self._loading = True
        self.sp_scale.setValue(int(round(p.ui_scale * 100)))
        self.sp_font.setValue(p.font_px)
        self.cb_icon.setCurrentText(str(p.icon_px) if str(p.icon_px) in ("16", "20", "24", "28", "32") else "16")
        self.ck_icons_only.setChecked(p.icons_only)
        self.sp_left.setValue(p.left_w)
        self.sp_right.setValue(p.right_w)
        self.sp_cli.setValue(p.cli_h)
        self.ck_left.setChecked(p.show_left)
        self.ck_right.setChecked(p.show_right)
        self.ck_cli.setChecked(p.show_cli)
        self.ck_max.setChecked(p.maximize)
        self._loading = False

    def _collect(self):
        p = D.Profile(ui_scale=self.sp_scale.value() / 100.0, font_px=self.sp_font.value(),
                      icon_px=int(self.cb_icon.currentText()), icons_only=self.ck_icons_only.isChecked(),
                      left_w=self.sp_left.value(), right_w=self.sp_right.value(), cli_h=self.sp_cli.value(),
                      show_left=self.ck_left.isChecked(), show_right=self.ck_right.isChecked(),
                      show_cli=self.ck_cli.isChecked(), maximize=self.ck_max.isChecked(), mode="custom")
        return p

    def _changed(self, *_):
        if not self._loading:
            self._timer.start(150)

    def _preview(self):
        apply_profile(self.win, self._collect())

    def _preset(self, i):
        if self._loading or i == 0:
            return
        aw, ah = _avail(self.scr)
        if i == 1:
            p = D.auto_profile(aw, ah)
        else:
            p = D.profile_from_scale(D.PRESETS[i - 2][1], aw, ah)
        self._fill(p)
        apply_profile(self.win, p)

    def _auto(self):
        p = reset_profile(self.scr)
        self._fill(p)
        apply_profile(self.win, p)
        self.cb_preset.blockSignals(True)
        self.cb_preset.setCurrentIndex(1)
        self.cb_preset.blockSignals(False)

    def _cancel(self):
        apply_profile(self.win, self.start)
        self.reject()

    def _ok(self):
        p = self._collect()
        apply_profile(self.win, p)
        save_profile(self.scr, p)
        self.win.cli.log("Exibicao salva para este monitor (%s)." % _key(self.scr))
        self.accept()


def _safe(fn):
    def wrapper(*a, **k):
        try:
            return fn(*a, **k)
        except Exception:                      # noqa: BLE001
            sys.stderr.write(traceback.format_exc())
    wrapper.__name__ = fn.__name__
    return wrapper


@_safe
def open_dialog(win):
    DisplayDialog(win).exec()


@_safe
def bump(win, delta):
    scr = _screen(win)
    p = win._display["profile"]
    aw, ah = _avail(scr)
    q = D.profile_from_scale(p.ui_scale + delta, aw, ah)
    q.show_left, q.show_right, q.show_cli = p.show_left, p.show_right, p.show_cli
    q.mode = "custom"
    apply_profile(win, q)
    save_profile(scr, q)
    win.cli.log("Interface %d%% (fonte %d px)." % (round(q.ui_scale * 100), q.font_px))


@_safe
def restore_auto(win):
    scr = _screen(win)
    p = reset_profile(scr)
    apply_profile(win, p)
    fit_window(win, scr)
    win.cli.log("Exibicao automatica para %s." % _key(scr))


@_safe
def toggle_icons_only(win, flag):
    p = win._display["profile"]
    p.icons_only, p.mode = bool(flag), "custom"
    apply_profile(win, p)
    save_profile(_screen(win), p)


@_safe
def _on_screen_changed(win, scr):
    p = load_profile(scr)
    apply_profile(win, p)
    fit_window(win, scr)
    try:
        win.cli.log("Monitor %s: perfil de exibicao %s." % (_key(scr), "salvo" if p.mode == "custom" else "automatico"))
    except Exception:
        pass


def _hook_screen_change(win):
    wh = win.windowHandle()
    if wh is not None:
        wh.screenChanged.connect(lambda scr: _on_screen_changed(win, scr))


def _add_menu(win):
    try:
        mb = win.menuBar()
        m = QMenu("E&xibicao", win)
        m.addAction("Opcoes de exibicao...", lambda: open_dialog(win))
        m.addAction("Aumentar interface", lambda: bump(win, +0.05))
        m.addAction("Diminuir interface", lambda: bump(win, -0.05))
        m.addAction("Restaurar automatico (este monitor)", lambda: restore_auto(win))
        m.addSeparator()
        act = m.addAction("Barras somente com icones")
        act.setCheckable(True)
        act.setChecked(win._display["profile"].icons_only)
        act.toggled.connect(lambda f: toggle_icons_only(win, f))
        win._display["act_icons"] = act
        m.addSeparator()
        for name, label in (("dock_left", "Painel esquerdo (Gerenciador)"), ("dock_right", "Painel direito (Controles)"),
                            ("dock_cli", "Linha de comando")):
            d = getattr(win, name, None)
            if d is not None:
                a = d.toggleViewAction()
                a.setText(label)
                m.addAction(a)
        help_act = next((a for a in mb.actions() if a.text().replace("&", "") == "Help"), None)
        if help_act is not None:
            mb.insertMenu(help_act, m)
        else:
            mb.addMenu(m)
    except Exception as exc:                   # noqa: BLE001
        print("VitaCAD: menu Exibicao indisponivel:", exc)


def install(win, app=None):
    scr = _screen(win)
    orig_set = win.setStyleSheet
    win._display = {"orig_set": orig_set, "raw": win.styleSheet(), "profile": None, "act_icons": None}

    def set_ss(qss):
        win._display["raw"] = qss
        p = win._display["profile"]
        orig_set(D.scale_qss(qss, p.ui_scale, p.font_px) if p is not None else qss)

    win.setStyleSheet = set_ss
    p = load_profile(scr)
    apply_profile(win, p)
    fit_window(win, scr)
    _add_menu(win)
    QTimer.singleShot(400, lambda: _hook_screen_change(win))
    QTimer.singleShot(200, lambda: apply_profile(win, win._display["profile"]))   # reaplica apos o show()
