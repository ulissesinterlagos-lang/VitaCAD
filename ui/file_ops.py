"""VitaCAD - Novo / Abrir / Salvar / Importar / Imprimir / Paper Space / Delete (v3.1).

Instalado POR INSTANCIA com install(win): nao altera heranca, nao renomeia metodos e nao
toca em cad_viewport.py. Toda funcao nova e protegida por _safe (erro vai para a linha de comando).

v3.1: tecla Delete apaga a selecao no modelo (antes ela so era enviada a linha de comando).
"""
from __future__ import annotations

import hashlib
import os
import sys
import traceback
import types

from PySide6.QtCore import QEvent, QRectF, Qt
from PySide6.QtGui import QColor, QKeyEvent, QKeySequence, QPen, QShortcut
from PySide6.QtWidgets import QApplication, QFileDialog, QGraphicsPixmapItem, QMessageBox

from core import doc_ops, dxf_read

NEW_ALIASES = {"NEW", "QNEW", "NOVO"}


def _hook(win, name, *args, **kw):
    """Executa ganchos registrados em win._hooks[name] (UID/proveniencia, etc.)."""
    for fn in list(getattr(win, "_hooks", {}).get(name, ())):
        try:
            fn(*args, **kw)
        except Exception:                      # noqa: BLE001
            sys.stderr.write(traceback.format_exc())
            try:
                win.cli.log("ERRO no gancho %s (veja o console)." % name)
            except Exception:
                pass
PRINT_ALIASES = {"PRINT", "IMPRIMIR", "PLOTAR"}


def _safe(fn):
    def wrapper(self, *a, **k):
        try:
            return fn(self, *a, **k)
        except Exception as exc:               # noqa: BLE001
            tb = traceback.format_exc()
            sys.stderr.write(tb)
            try:
                self.cli.log("ERRO em %s: %s: %s" % (fn.__name__.strip("_"), type(exc).__name__, exc))
                for ln in tb.strip().splitlines()[-4:]:
                    self.cli.log("  " + ln.strip())
            except Exception:
                pass
            return False if fn.__name__ == "_on_save" else None
    wrapper.__name__ = fn.__name__
    return wrapper


def _sync_layer_combo(self):
    """Substitui o original ('with blockSignals(True)' e invalido no PySide6 atual)."""
    cb = getattr(self, "layer_combo", None)
    if cb is None:
        return
    old = cb.blockSignals(True)
    try:
        cb.clear()
        cb.addItems(self.model.layer_names)
        cb.setCurrentText(self.model.current_layer)
    finally:
        cb.blockSignals(old)


def _fingerprint(self):
    h = hashlib.blake2b(digest_size=16)
    h.update(doc_ops.fingerprint(self.model).encode())
    try:
        from core import layout_ops
        h.update(layout_ops.layouts_to_json(self.model).encode("utf-8", "replace"))
    except Exception:
        pass
    return h.hexdigest()


def _dirty(self):
    return self._fingerprint() != self._doc_clean_fp


def _mark_clean(self):
    self._doc_clean_fp = self._fingerprint()


def _set_title(self):
    self.setWindowTitle("VitaCAD 1.0 - " + doc_ops.display_name(self._doc_path))


def _confirm_discard(self, action="continuar"):
    if not self._dirty():
        return True
    B = QMessageBox.StandardButton
    r = QMessageBox.question(self, "VitaCAD",
                             "O desenho tem alteracoes nao salvas.\n\nSalvar antes de %s?" % action,
                             B.Save | B.Discard | B.Cancel, B.Save)
    if r == B.Cancel:
        return False
    if r == B.Save:
        return bool(self._on_save())
    return True


def items_rect(win, ids=None):
    """QRectF das entidades desenhadas (uniao dos itens do adaptador); None se vazio."""
    rect = None
    for eid, lst in win.adapter.items.items():
        if ids is not None and eid not in ids:
            continue
        for it in lst:
            r = it.sceneBoundingRect()
            if not all(abs(v) < 1e15 for v in (r.x(), r.y(), r.width(), r.height())):
                continue
            rect = QRectF(r) if rect is None else rect.united(r)
    return rect


def _fit_view(self, margin=0.06):
    """Recentra o sceneRect no desenho (mesma condicao inicial do programa) e enquadra."""
    rect = items_rect(self)
    if rect is None:
        self.scene.setSceneRect(QRectF(*doc_ops.scene_rect_around(0.0, 0.0)))
        self.viewport.reset_view()
        return None
    c = rect.center()
    self.scene.setSceneRect(QRectF(*doc_ops.scene_rect_around(c.x(), c.y())))
    w, h = max(rect.width(), 1.0), max(rect.height(), 1.0)
    box = QRectF(c.x() - w / 2.0, c.y() - h / 2.0, w, h)
    pad = max(w, h) * margin
    self.viewport.zoom_window(box.adjusted(-pad, -pad, pad, pad))
    vis = self.viewport.mapToScene(self.viewport.viewport().rect()).boundingRect()
    if not vis.intersects(rect):
        self.viewport.pan_to(c)
    return rect


def _refresh_extra(self):
    for pname, meth in (("legal_panel", "refresh_sig"), ("dim2_panel", "fill_keys")):
        fn = getattr(getattr(self, pname, None), meth, None)
        if callable(fn):
            try:
                fn()
            except Exception:
                pass


def _reset_scene_extras(self):
    for it in list(self.scene.items()):
        if isinstance(it, QGraphicsPixmapItem):
            self.scene.removeItem(it)
    ri = getattr(self, "_raster_items", None)
    if isinstance(ri, dict):
        ri.clear()


def new_drawing(self):
    cm = self.commands
    cm.cancel(silent=True)
    doc_ops.blank_model(self.model)
    cm._undo.clear()
    cm._redo.clear()
    for nm in ("_clear_preview", "clear_preview"):
        fn = getattr(cm, nm, None)
        if callable(fn):
            fn()
            break
    self.grips.clear()
    _reset_scene_extras(self)
    self.adapter.sync()
    self._doc_path = None
    self.scene.setSceneRect(QRectF(*doc_ops.scene_rect_around(0.0, 0.0)))
    self.viewport.reset_view()
    self._after_model_change()
    _refresh_extra(self)
    ps = getattr(self, "ps", None)
    if ps is not None:
        ps.reset()
    _hook(self, "after_new")
    self._mark_clean()
    self._set_title()


@_safe
def _on_new(self):
    if not self._confirm_discard("criar um novo desenho"):
        return
    self.new_drawing()
    self.cli.log("Novo desenho em branco (camada 0).")
    self.viewport.setFocus()


def _log_stats(self, st):
    for ln in dxf_read.summary_lines(st):
        self.cli.log(ln)
    ext = st.get("extent")
    if ext and (abs(ext[2] - ext[0]) > 5e7 or abs(ext[3] - ext[1]) > 5e7):
        self.cli.log("AVISO: extensao enorme - provavel entidade perdida longe do desenho (ex.: em 0,0).")


@_safe
def _on_open(self):
    path, _ = QFileDialog.getOpenFileName(self, "VitaCAD - Abrir DXF", "", "DXF (*.dxf)")
    if path:
        self.open_dxf(path)
    self.viewport.setFocus()


def open_dxf(self, path):
    try:
        drawing = dxf_read.parse_file(path)          # 1) valida SEM tocar no desenho atual
    except Exception as exc:                          # noqa: BLE001
        self.cli.log("Erro ao ler DXF: %s" % exc)
        QMessageBox.warning(self, "VitaCAD", "Nao foi possivel abrir o arquivo:\n%s" % exc)
        return False
    if not drawing.prims:
        self.cli.log("DXF sem entidades suportadas. Ignoradas: %s" % (drawing.stats.get("kinds") or "nenhuma"))
        QMessageBox.warning(self, "VitaCAD", "O arquivo nao contem entidades suportadas.")
        return False
    if not self._confirm_discard("abrir outro arquivo"):
        return False
    self.new_drawing()                                # 2) documento limpo
    _hook(self, "before_import", path, kind="open")
    st = dxf_read.apply(drawing, self.model)          # 3) importa
    _hook(self, "after_import", path, kind="open")
    self.model.dxf_units = st.get("insunits")
    self.adapter.sync()
    self.commands._undo.clear()
    self.commands._redo.clear()
    self._fit_view()                                  # 4) sceneRect recentrado + zoom
    ps = getattr(self, "ps", None)
    if ps is not None:                                # 5) layouts (sidecar) ou layout padrao enquadrado
        if not ps.load_sidecar(path):
            ps.fresh_default()
        ps.refresh_tabs()
    self._after_model_change()
    _refresh_extra(self)
    self._doc_path = path
    self._mark_clean()
    self._set_title()
    _log_stats(self, st)
    return True


@_safe
def _on_import_merge(self):
    path, _ = QFileDialog.getOpenFileName(self, "VitaCAD - Importar DXF (mesclar)", "", "DXF (*.dxf)")
    if not path:
        return
    try:
        drawing = dxf_read.parse_file(path)
    except Exception as exc:                          # noqa: BLE001
        self.cli.log("Erro ao ler DXF: %s" % exc)
        return
    was_empty = not self.model.entities
    self.commands.cancel(silent=True)
    self.commands.push_undo()
    _hook(self, "before_import", path, kind="merge")
    st = dxf_read.apply(drawing, self.model)
    _hook(self, "after_import", path, kind="merge")
    self.adapter.sync()
    if was_empty:
        self._fit_view()
    self._after_model_change()
    _log_stats(self, st)
    self.viewport.setFocus()


@_safe
def _on_save(self):
    path, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Exportar DXF", self._doc_path or "planta.dxf",
                                          "DXF (*.dxf)")
    if not path:
        self.viewport.setFocus()
        return False
    if not path.lower().endswith(".dxf"):
        path += ".dxf"
    before = os.path.getmtime(path) if os.path.isfile(path) else None
    self.commands.export_dxf(path)
    ok = os.path.isfile(path) and (before is None or os.path.getmtime(path) >= before)
    if ok:
        _hook(self, "after_save", path)
        ps = getattr(self, "ps", None)
        if ps is not None:
            ps.save_sidecar(path)
        self._doc_path = path
        self._mark_clean()
        self._set_title()
    self.viewport.setFocus()
    return ok


# ------------------------------------------------------------------ Delete apaga a selecao
@_safe
def _on_delete(self):
    """Delete no modelo: apaga os objetos selecionados (como ERASE). Se ha texto na linha de comando,
    a tecla continua editando esse texto. Durante um comando ativo nao faz nada."""
    cm = self.commands
    if getattr(cm, "_cmd", None) is not None:
        return
    cli = self.cli
    if cli.input.text():
        QApplication.sendEvent(cli.input, QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_Delete,
                                                    Qt.KeyboardModifier.NoModifier))
        return
    sel = set(self.adapter.selected)
    if not sel:
        return
    cm.push_undo()
    self.model.erase(sel)
    gone = {i for i in sel if i not in self.model.entities}
    if not gone:
        cm.pop_undo()
        cli.log("Nada apagado (camada bloqueada ou congelada?).")
        return
    self.adapter.remove(gone)
    self.adapter.set_selection(set())
    self._after_model_change()
    cli.log("%d objeto(s) apagado(s)." % len(gone))


# ------------------------------------------------------------------ janela na tela (impressao)
def pick_window(win, done):
    """Captura dois cliques no desenho (cantos de uma janela). done(QRectF | None) ao terminar."""
    from PySide6.QtCore import QPointF
    vp, cm, cli = win.viewport, win.commands, win.cli
    st = {"p1": None, "item": None, "unhooked": False, "active": True}

    def cleanup():
        st["active"] = False
        for sig, slot in ((vp.point_clicked, on_point), (vp.coordinates_changed, on_move),
                          (vp.cancel_command, on_cancel)):
            try:
                sig.disconnect(slot)
            except Exception:
                pass
        if st["unhooked"]:
            try:
                vp.point_clicked.connect(cm.on_point)
            except Exception:
                pass
        if st["item"] is not None:
            try:
                win.scene.removeItem(st["item"])
            except Exception:
                pass
            st["item"] = None
        try:
            win.state.end_command()
        except Exception:
            pass
        cli.log("Command:")

    def finish(rect):
        if not st["active"]:
            return
        cleanup()
        done(rect)

    def on_point(p):
        if not st["active"]:
            return
        if st["p1"] is None:
            st["p1"] = QPointF(p)
            pen = QPen(QColor("#00D3E0"))
            pen.setCosmetic(True)
            pen.setStyle(Qt.PenStyle.DashLine)
            st["item"] = win.scene.addRect(QRectF(p.x(), p.y(), 0, 0), pen)
            st["item"].setZValue(1e9)
            cli.log("Janela de impressao - segundo canto (Esc cancela):")
            return
        a, b = st["p1"], QPointF(p)
        rect = QRectF(min(a.x(), b.x()), min(a.y(), b.y()), abs(a.x() - b.x()), abs(a.y() - b.y()))
        if rect.width() < 1e-9 or rect.height() < 1e-9:
            cli.log("Janela degenerada - escolha dois cantos distintos.")
            return
        finish(rect)

    def on_move(x, y):
        if st["active"] and st["p1"] is not None and st["item"] is not None:
            a = st["p1"]
            st["item"].setRect(QRectF(min(a.x(), x), min(a.y(), y), abs(a.x() - x), abs(a.y() - y)))

    def on_cancel():
        finish(None)

    try:
        vp.point_clicked.disconnect(cm.on_point)
        st["unhooked"] = True
    except Exception:
        st["unhooked"] = False
    vp.point_clicked.connect(on_point)
    vp.coordinates_changed.connect(on_move)
    vp.cancel_command.connect(on_cancel)
    try:
        win.state.begin_command("PRINTWIN")
    except Exception:
        pass
    cli.log("Janela de impressao - primeiro canto:")
    vp.setFocus()


@_safe
def _on_print(self, state=None):
    from ui.print_dialog import PlotDialog
    keep = set(self.adapter.selected)       # cancel() limpa a selecao; "Selecao" precisa dela
    self.commands.cancel(silent=True)
    self.adapter.set_selection(keep)
    ps = getattr(self, "ps", None)
    if state is None and ps is not None and ps.current:      # aba de layout ativa -> imprime o layout
        state = {"source": ps.current}
    dlg = PlotDialog(self, state)
    dlg.exec()
    if dlg.pick_requested:
        st = dlg.get_state()

        def back(rect):
            if rect is not None:
                st["area"] = 3
                st["win"] = (rect.left(), rect.top(), rect.right(), rect.bottom())
            if ps is not None:
                ps.show_model()
            self._on_print(st)

        if ps is not None:
            ps.show_model()
        pick_window(self, back)
        return
    self.viewport.setFocus()


_METHODS = {
    "_dirty": _dirty, "_mark_clean": _mark_clean, "_set_title": _set_title, "_fingerprint": _fingerprint,
    "_confirm_discard": _confirm_discard, "_fit_view": _fit_view, "new_drawing": new_drawing,
    "_on_new": _on_new, "_on_open": _on_open, "open_dxf": open_dxf,
    "_on_import_merge": _on_import_merge, "_on_save": _on_save, "_on_print": _on_print,
    "_on_delete": _on_delete, "_sync_layer_combo": _sync_layer_combo,
}


def install(win):
    win._doc_path = None
    win._hooks = {}
    for name, fn in _METHODS.items():
        setattr(win, name, types.MethodType(fn, win))
    cm = win.commands
    orig_start = cm.start

    def start(token, _orig=orig_start):
        up = (token or "").strip().upper()
        if up in NEW_ALIASES:
            cm.cancel(silent=True)
            win._on_new()
            return
        if up in PRINT_ALIASES:
            win._on_print()
            return
        _orig(token)

    cm.start = start
    try:                                   # Delete apaga a selecao quando o foco esta no desenho
        sc = QShortcut(QKeySequence(Qt.Key.Key_Delete), win.viewport)
        sc.setContext(Qt.ShortcutContext.WidgetShortcut)
        sc.activated.connect(lambda: win._on_delete())
        win._delete_shortcut = sc
    except Exception as exc:               # noqa: BLE001
        print("VitaCAD: atalho Delete indisponivel:", exc)
    win.ps = None
    try:                                   # Paper Space: falha aqui NAO impede o resto
        from ui import paper_space
        paper_space.install(win)
    except Exception as exc:               # noqa: BLE001
        win.ps = None
        sys.stderr.write(traceback.format_exc())
        print("VitaCAD: Paper Space indisponivel:", exc)
    try:                                   # UID + proveniencia (Onda 1)
        from ui import uid_ui
        uid_ui.install(win)
    except Exception as exc:               # noqa: BLE001
        sys.stderr.write(traceback.format_exc())
        print("VitaCAD: UID/proveniencia indisponivel:", exc)
    try:                                   # comando LIST + ferramenta list_entities do assistente
        from ui import list_ui
        list_ui.install(win)
    except Exception as exc:               # noqa: BLE001
        sys.stderr.write(traceback.format_exc())
        print("VitaCAD: LIST indisponivel:", exc)
    win._doc_clean_fp = win._fingerprint()
