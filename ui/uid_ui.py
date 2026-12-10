"""VitaCAD - UID e proveniencia na interface (Onda 1A/1B). Instalado por file_ops.install().

Comandos (linha de comando): UID, FINDUID <texto>, UIDREPORT, PROVLOG, SELORIGIN [id].
Menu "Dados": UID da selecao, Localizar por UID, Selecionar por origem, Log de proveniencia, Relatorio CSV.
Persistencia: XDATA no DXF salvo (validado com o leitor atual antes de gravar) + <arquivo>.vitameta.json.
Desativar o XDATA: variavel de ambiente VITACAD_NO_XDATA=1 (o .vitameta.json continua).
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import traceback

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (QDialog, QFileDialog, QHBoxLayout, QHeaderView, QInputDialog, QLabel, QMenu,
                               QMessageBox, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout)

from core import dxf, dxf_read
from core import provenance as prov
from core import uid_ops as U

UID_COMMANDS = {"UID", "FINDUID", "UIDREPORT", "PROVLOG", "SELORIGIN"}


def _guard(fn):
    def wrapper(win, *a, **k):
        try:
            return fn(win, *a, **k)
        except Exception as exc:               # noqa: BLE001
            sys.stderr.write(traceback.format_exc())
            try:
                win.cli.log("ERRO UID/proveniencia (%s): %s: %s" % (fn.__name__, type(exc).__name__, exc))
            except Exception:
                pass
    wrapper.__name__ = fn.__name__
    return wrapper


def _show_in_model(win, ids):
    ps = getattr(win, "ps", None)
    if ps is not None and ps.current is not None:
        ps.show_model()
    sel = set(ids)
    win.adapter.set_selection(sel)
    try:
        win.grips.sync(win.adapter.selected)
    except Exception:
        pass
    from ui.file_ops import items_rect
    r = items_rect(win, sel)
    if r is not None and sel:
        pad = max(r.width(), r.height(), 1.0) * 0.15
        win.viewport.zoom_window(r.adjusted(-pad, -pad, pad, pad))
    win.viewport.viewport().update()


@_guard
def cmd_uid(win):
    sel = sorted(win.adapter.selected)
    if not sel:
        win.cli.log("UID: selecione objetos primeiro.")
        return
    for eid in sel[:10]:
        for ln in U.describe(win.model, eid):
            win.cli.log(ln)
    if len(sel) > 10:
        win.cli.log("... e mais %d objeto(s). Use UIDREPORT para a lista completa." % (len(sel) - 10))


@_guard
def cmd_find(win, text=None):
    if not text:
        text, ok = QInputDialog.getText(win, "Localizar por UID", "UID (ou os primeiros caracteres, min. 4):")
        if not ok:
            return
    ids = U.find(win.model, text)
    if not ids:
        win.cli.log("FINDUID: nenhum objeto com UID iniciado por '%s'." % text.strip())
        return
    _show_in_model(win, ids)
    win.cli.log("FINDUID: %d objeto(s) localizado(s)." % len(ids))
    if len(ids) <= 3:
        for eid in ids:
            for ln in U.describe(win.model, eid):
                win.cli.log(ln)


@_guard
def cmd_report(win):
    U.ensure_uids(win.model, win._uid_origin)
    base = os.path.splitext(os.path.basename(win._doc_path))[0] if getattr(win, "_doc_path", None) else "planta"
    path, _ = QFileDialog.getSaveFileName(win, "Relatorio de UIDs", base + "_uids.csv", "CSV (*.csv)")
    if not path:
        return
    n = U.write_csv(path, U.report_rows(win.model))
    win.cli.log("Relatorio de UIDs: %d linha(s) -> %s" % (n, path))


@_guard
def cmd_select_origin(win, origin=None):
    if not origin:
        ProvDialog(win, pick=True).exec()
        return
    ids = U.ids_by_origin(win.model, origin.strip())
    if not ids:
        win.cli.log("SELORIGIN: nenhuma entidade com origem '%s'." % origin.strip())
        return
    _show_in_model(win, ids)
    win.cli.log("SELORIGIN: %d objeto(s) de %s selecionado(s)." % (len(ids), origin.strip()))


class ProvDialog(QDialog):
    COLS = ["Origem", "Entidades", "Data/hora", "Acao", "Metodo", "Arquivo", "SHA-256"]

    def __init__(self, win, pick=False):
        super().__init__(win)
        self.win = win
        self.setWindowTitle("VitaCAD - Proveniencia dos dados")
        self.setMinimumSize(860, 420)
        root = QVBoxLayout(self)
        root.addWidget(QLabel("Cada linha e uma origem (importacao, seed ou comando). Selecione uma e use "
                              "'Selecionar entidades' para ver o que veio dela."))
        self.tbl = QTableWidget(0, len(self.COLS))
        self.tbl.setHorizontalHeaderLabels(self.COLS)
        self.tbl.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tbl.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tbl.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        root.addWidget(self.tbl, 1)
        row = QHBoxLayout()
        b_sel, b_json, b_close = QPushButton("Selecionar entidades"), QPushButton("Exportar log (JSON)"), QPushButton("Fechar")
        b_sel.setObjectName("accent")
        for b in (b_sel, b_json):
            row.addWidget(b)
        row.addStretch(1)
        row.addWidget(b_close)
        root.addLayout(row)
        b_sel.clicked.connect(self._select)
        b_json.clicked.connect(self._export)
        b_close.clicked.connect(self.accept)
        self.tbl.doubleClicked.connect(lambda _i: self._select())
        self._fill()

    def _fill(self):
        model = self.win.model
        summ = {o: n for o, n, _d in U.origins_summary(model)}
        origins = [r["id"] for r in prov.log(model)] + sorted(o for o in summ if not o.startswith("P"))
        seen, rows = set(), []
        for o in origins:
            if o in seen:
                continue
            seen.add(o)
            rec = prov.find(model, o) or {}
            rows.append((o, summ.get(o, 0), rec.get("ts", ""), rec.get("action", "comando" if o.startswith("cmd:") else ""),
                         rec.get("method", ""), os.path.basename(rec.get("source", "")), (rec.get("sha256", "") or "")[:16]))
        self.tbl.setRowCount(len(rows))
        for r, vals in enumerate(rows):
            for c, v in enumerate(vals):
                self.tbl.setItem(r, c, QTableWidgetItem(str(v)))

    def _select(self):
        r = self.tbl.currentRow()
        if r < 0:
            return
        origin = self.tbl.item(r, 0).text()
        ids = U.ids_by_origin(self.win.model, origin)
        if not ids:
            QMessageBox.information(self, "VitaCAD", "Nenhuma entidade atual tem a origem %s." % origin)
            return
        self.accept()
        _show_in_model(self.win, ids)
        self.win.cli.log("Origem %s: %d objeto(s) selecionado(s)." % (origin, len(ids)))

    def _export(self):
        path, _ = QFileDialog.getSaveFileName(self, "Exportar log", "proveniencia.json", "JSON (*.json)")
        if path:
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(prov.log(self.win.model), fh, ensure_ascii=False, indent=1)


@_guard
def cmd_provlog(win):
    ProvDialog(win).exec()


# ------------------------------------------------------------------ hooks de arquivo
def _xdata_enabled():
    return os.environ.get("VITACAD_NO_XDATA", "") not in ("1", "true", "TRUE")


def install(win):
    model, ctx = win.model, {"origin": None, "last_cmd": None, "ids_before": set(), "rec": None}
    win._uid_ctx = ctx

    def origin_fn():
        if ctx["origin"]:
            return ctx["origin"]
        c = getattr(win.commands, "_cmd", None) or ctx["last_cmd"]
        return "cmd:%s" % c if c else "draw"

    win._uid_origin = origin_fn
    seed = prov.add(model, "seed", "seed_project", n=len(model.entities)) if not prov.log(model) else None
    U.install_stamping(model, origin_fn)
    U.ensure_uids(model, lambda: seed["id"] if seed else "draw")

    orig_after = win._after_model_change

    def after():
        orig_after()
        try:
            U.ensure_uids(model, origin_fn)
        except Exception:
            pass

    win._after_model_change = after

    cm = win.commands
    orig_start = cm.start

    def start(token, _o=orig_start):
        text = (token or "").strip()
        parts = text.split(None, 1)
        up = parts[0].upper() if parts else ""
        if up in UID_COMMANDS:
            keep = set(win.adapter.selected)       # cancel() limpa a selecao
            cm.cancel(silent=True)
            win.adapter.set_selection(keep)
            arg = parts[1].strip() if len(parts) > 1 else None
            if up == "UID":
                cmd_uid(win)
            elif up == "FINDUID":
                cmd_find(win, arg)
            elif up == "UIDREPORT":
                cmd_report(win)
            elif up == "PROVLOG":
                cmd_provlog(win)
            elif up == "SELORIGIN":
                cmd_select_origin(win, arg)
            return
        if up:
            ctx["last_cmd"] = up
        _o(token)

    cm.start = start

    h = win._hooks

    def after_new():
        prov.reset(model)
        ctx["origin"] = None
        ctx["last_cmd"] = None
        rec = prov.add(model, "new", "novo desenho")
        for e in model.entities.values():
            if not getattr(e, "uid", None):
                U.stamp(e, rec["id"])

    def before_import(path, kind="open"):
        if kind == "open":
            hist, _ents, ok = U.load_meta(path)
            if hist:
                model.provenance = hist
            ctx["meta_ok"] = ok
        rec = prov.add(model, "import_dxf" if kind == "open" else "merge_dxf", "dxf_read", source=path, with_hash=True)
        ctx["rec"], ctx["origin"] = rec, rec["id"]
        ctx["ids_before"] = set(model.entities)

    def after_import(path, kind="open"):
        ctx["origin"] = None
        rec = ctx.get("rec")
        new_ids = sorted(set(model.entities) - ctx["ids_before"])
        if rec is not None:
            rec["n"] = len(new_ids)
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                text = fh.read()
            matched, total, with_uid = U.apply_xdata(model, text, new_ids)
        except Exception as exc:               # noqa: BLE001
            matched, total, with_uid = 0, len(new_ids), 0
            win.cli.log("UID: leitura do XDATA falhou (%s); novos UIDs atribuidos." % exc)
        U.ensure_uids(model, lambda: rec["id"] if rec else "draw")
        if kind == "open":
            hist, ents, ok = U.load_meta(path)
            n_meta = U.apply_meta(model, ents)
            if with_uid:
                win.cli.log("UID: %d de %d entidade(s) recuperaram o UID do arquivo; %d com origem restaurada." %
                            (matched, total, n_meta))
            else:
                win.cli.log("UID: arquivo sem XDATA do VitaCAD - UIDs novos (origem %s)." % (rec["id"] if rec else "-"))
            if ok is False:
                win.cli.log("AVISO: o DXF foi alterado fora do VitaCAD depois do ultimo salvamento "
                            "(SHA-256 difere do .vitameta.json); origens podem estar defasadas.")

    def after_save(path):
        model_ids = len(model.entities)
        U.ensure_uids(model, origin_fn)
        if _xdata_enabled():
            tmp = tempfile.mkdtemp(prefix="vitacad_")
            try:
                xtext = U.dumps_with_xdata(model, dxf)
                p_x = os.path.join(tmp, "x.dxf")
                with open(p_x, "wb") as fh:
                    fh.write(xtext.encode("utf-8"))
                n_plain = len(dxf_read.parse_file(path).prims)
                n_x = len(dxf_read.parse_file(p_x).prims)
                if n_plain != n_x:
                    raise ValueError("leitor atual leu %d entidades sem XDATA e %d com XDATA" % (n_plain, n_x))
                shutil.copyfile(p_x, path)
                win.cli.log("UID: XDATA gravado no DXF (%d entidade(s) no modelo)." % model_ids)
            except Exception as exc:           # noqa: BLE001
                win.cli.log("UID: XDATA NAO gravado (%s). DXF mantido sem XDATA; metadados vao so no .vitameta.json." % exc)
            finally:
                shutil.rmtree(tmp, ignore_errors=True)
        prov.add(model, "save_dxf", "dxf.save", source=path, n=model_ids, with_hash=True)
        try:
            mp = U.save_meta(model, path)
            win.cli.log("Metadados salvos em %s" % mp)
        except Exception as exc:               # noqa: BLE001
            win.cli.log("Falha ao salvar metadados: %s" % exc)

    for name, fn in (("after_new", after_new), ("before_import", before_import),
                     ("after_import", after_import), ("after_save", after_save)):
        h.setdefault(name, []).append(fn)

    QTimer.singleShot(0, lambda: _add_menu(win))


def _add_menu(win):
    try:
        mb = win.menuBar()
        m = QMenu("&Dados", win)
        m.addAction("UID da selecao", lambda: cmd_uid(win))
        m.addAction("Localizar por UID...", lambda: cmd_find(win))
        m.addAction("Selecionar por origem...", lambda: cmd_select_origin(win))
        m.addAction("Log de proveniencia...", lambda: cmd_provlog(win))
        m.addSeparator()
        m.addAction("Relatorio de UIDs (CSV)...", lambda: cmd_report(win))
        help_act = next((a for a in mb.actions() if a.text().replace("&", "") == "Help"), None)
        if help_act is not None:
            mb.insertMenu(help_act, m)
        else:
            mb.addMenu(m)
    except Exception as exc:                   # noqa: BLE001
        print("VitaCAD: menu Dados indisponivel:", exc)
