from __future__ import annotations

import sys
import traceback

MIN_LABEL_W = 96
ALIASES = {"FORMDIAG": "FORMDIAG", "FORMFIX": "FORMFIX"}


def _warn(where: str) -> None:
    try:
        sys.stderr.write("VitaCAD form_labels (%s):\n%s\n" % (where, traceback.format_exc()))
    except BaseException:
        pass


def _label_role(qform_cls):
    item_role = getattr(qform_cls, "ItemRole", qform_cls)
    return getattr(item_role, "LabelRole", 0)


def fix_form(form, min_w: int = MIN_LABEL_W, qform_cls=None, qsizepolicy_cls=None) -> int:
    if form is None:
        return 0
    if qform_cls is None or qsizepolicy_cls is None:
        from PySide6.QtWidgets import QFormLayout, QSizePolicy
        qform_cls = qform_cls or QFormLayout
        qsizepolicy_cls = qsizepolicy_cls or QSizePolicy

    try:
        wrap_enum = getattr(qform_cls, "RowWrapPolicy", None)
        dont_wrap = getattr(wrap_enum, "DontWrapRows", None) if wrap_enum is not None else None
        if dont_wrap is not None and hasattr(form, "setRowWrapPolicy"):
            form.setRowWrapPolicy(dont_wrap)
    except Exception:
        _warn("fix_form.wrap")

    try:
        grow_enum = getattr(qform_cls, "FieldGrowthPolicy", None)
        expanding = getattr(grow_enum, "ExpandingFieldsGrow", None) if grow_enum is not None else None
        if expanding is not None and hasattr(form, "setFieldGrowthPolicy"):
            form.setFieldGrowthPolicy(expanding)
    except Exception:
        _warn("fix_form.growth")

    role = _label_role(qform_cls)
    policy_enum = getattr(qsizepolicy_cls, "Policy", qsizepolicy_cls)
    pref = getattr(policy_enum, "Preferred", None)
    fixed = 0
    rows = form.rowCount() if hasattr(form, "rowCount") else 0
    for i in range(rows):
        item = form.itemAt(i, role)
        w = item.widget() if item is not None and hasattr(item, "widget") else None
        if w is None:
            continue
        txt = w.text().strip() if hasattr(w, "text") else "x"
        if not txt:
            continue
        if hasattr(w, "setMinimumWidth"):
            cur_min = w.minimumWidth() if hasattr(w, "minimumWidth") else 0
            w.setMinimumWidth(max(min_w, cur_min))
        if pref is not None and hasattr(w, "setSizePolicy"):
            w.setSizePolicy(pref, pref)
        if hasattr(w, "show"):
            w.show()
        fixed += 1
    return fixed


def fix_all_forms(win, min_w: int = MIN_LABEL_W, qform_cls=None, qsizepolicy_cls=None) -> tuple[int, int]:
    if qform_cls is None or qsizepolicy_cls is None:
        from PySide6.QtWidgets import QFormLayout, QSizePolicy
        qform_cls = qform_cls or QFormLayout
        qsizepolicy_cls = qsizepolicy_cls or QSizePolicy

    forms = win.findChildren(qform_cls) if hasattr(win, "findChildren") else []
    total_labels = 0
    for form in forms:
        try:
            total_labels += fix_form(form, min_w=min_w, qform_cls=qform_cls, qsizepolicy_cls=qsizepolicy_cls)
        except Exception:
            _warn("fix_all_forms")
    return len(forms), total_labels


def diag_lines(win, qform_cls=None) -> list[str]:
    if qform_cls is None:
        from PySide6.QtWidgets import QFormLayout
        qform_cls = QFormLayout

    forms = win.findChildren(qform_cls) if hasattr(win, "findChildren") else []
    role = _label_role(qform_cls)
    out = ["FORMDIAG: %d QFormLayout encontrados" % len(forms)]
    zero_w = 0
    hidden = 0
    for idx, form in enumerate(forms, 1):
        parent = form.parentWidget() if hasattr(form, "parentWidget") else None
        pname = type(parent).__name__ if parent is not None else "None"
        rows = form.rowCount() if hasattr(form, "rowCount") else 0
        f_zero = 0
        f_hid = 0
        samples = []
        for i in range(rows):
            item = form.itemAt(i, role)
            w = item.widget() if item is not None and hasattr(item, "widget") else None
            if w is None:
                continue
            txt = w.text().strip() if hasattr(w, "text") else ""
            if not txt:
                continue
            lw = w.width() if hasattr(w, "width") else -1
            vis = w.isVisible() if hasattr(w, "isVisible") else True
            if lw == 0:
                f_zero += 1
                zero_w += 1
            if not vis:
                f_hid += 1
                hidden += 1
            if len(samples) < 3:
                samples.append("%s(w=%d,min=%d,vis=%s)" % (
                    txt[:18], lw, w.minimumWidth() if hasattr(w, "minimumWidth") else 0, vis
                ))
        out.append("  #%d %s: %d linhas, larg0=%d, ocultos=%d | %s" % (
            idx, pname, rows, f_zero, f_hid, ", ".join(samples) or "-"
        ))
    out.append("FORMDIAG resumo: %d rotulos com largura 0, %d ocultos." % (zero_w, hidden))
    return out


def install(win) -> bool:
    try:
        if getattr(win, "_vc_form_labels", False):
            return True

        from PySide6.QtCore import QTimer
        from PySide6.QtWidgets import QFormLayout, QSizePolicy, QTabWidget

        def _apply():
            try:
                return fix_all_forms(win, MIN_LABEL_W, QFormLayout, QSizePolicy)
            except Exception:
                _warn("apply")
                return 0, 0

        n_forms, n_labels = _apply()
        QTimer.singleShot(400, _apply)
        QTimer.singleShot(2500, _apply)

        if hasattr(win, "findChildren"):
            for tw in win.findChildren(QTabWidget):
                if hasattr(tw, "currentChanged"):
                    try:
                        tw.currentChanged.connect(lambda _i=0: _apply())
                    except Exception:
                        _warn("connect_tab")

        cm = getattr(win, "commands", None)
        if cm is not None and hasattr(cm, "start"):
            orig = cm.start

            def start(token, _o=orig):
                cmd = (token or "").strip().upper()
                if cmd == "FORMDIAG":
                    if hasattr(cm, "cancel"):
                        cm.cancel(silent=True)
                    for ln in diag_lines(win, QFormLayout):
                        win.cli.log(ln)
                    return
                if cmd == "FORMFIX":
                    if hasattr(cm, "cancel"):
                        cm.cancel(silent=True)
                    nf, nl = _apply()
                    win.cli.log("FORMFIX: %d formularios, %d rotulos ajustados." % (nf, nl))
                    return
                return _o(token)

            cm.start = start

        win._vc_form_labels = True
        if hasattr(win, "cli") and hasattr(win.cli, "log"):
            win.cli.log(
                "Rotulos de formularios ativos (%d formularios, %d rotulos). Comandos: FORMDIAG, FORMFIX."
                % (n_forms, n_labels)
            )
        return True
    except Exception as exc:
        _warn("install")
        print("VitaCAD form_labels indisponivel:", exc)
        return False
