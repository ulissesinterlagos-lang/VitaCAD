from __future__ import annotations
import os
import shutil
import sys
import traceback

BACKUP_SUFFIX = ".qsave.bak"


def _log(win, msg):
    fn = getattr(getattr(win, "cli", None), "log", None)
    if callable(fn):
        try:
            fn(msg)
        except Exception:
            pass


def _backup_once(win, path):
    done = win.__dict__.setdefault("_qsave_backed", set())
    if path in done or not os.path.isfile(path):
        return None
    bak = path + BACKUP_SUFFIX
    if not os.path.exists(bak):
        shutil.copy2(path, bak)
    done.add(path)
    return bak


def qsave(win, hook=None):
    # Salva no arquivo atual (Ctrl+S / QSAVE). Sem arquivo atual, abre o dialogo de _on_save.
    path = getattr(win, "_doc_path", None)
    if not path:
        return bool(win._on_save())
    try:
        bak = _backup_once(win, path)
        before = os.path.getmtime(path) if os.path.isfile(path) else None
        win.commands.export_dxf(path)
        ok = os.path.isfile(path) and (before is None or os.path.getmtime(path) >= before)
    except Exception as exc:
        sys.stderr.write(traceback.format_exc())
        _log(win, "QSAVE: falha ao salvar %s: %s" % (os.path.basename(path), exc))
        return False
    if not ok:
        _log(win, "QSAVE: nao foi possivel gravar %s." % path)
        return False
    if bak:
        _log(win, "QSAVE: copia do original em %s" % os.path.basename(bak))
    if hook is not None:
        try:
            hook(win, "after_save", path)
        except Exception:
            sys.stderr.write(traceback.format_exc())
    ps = getattr(win, "ps", None)
    if ps is not None:
        try:
            ps.save_sidecar(path)
        except Exception:
            sys.stderr.write(traceback.format_exc())
    for name in ("_mark_clean", "_set_title"):
        fn = getattr(win, name, None)
        if callable(fn):
            try:
                fn()
            except Exception:
                sys.stderr.write(traceback.format_exc())
    _log(win, "QSAVE: salvo em %s" % path)
    return True
