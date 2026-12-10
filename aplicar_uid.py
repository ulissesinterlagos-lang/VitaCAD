# -*- coding: utf-8 -*-
"""VitaCAD - patch da Onda 1A/1B (UID + proveniencia). Uso, na raiz do projeto:
    python aplicar_uid.py --check     (so verifica as ancoras)
    python aplicar_uid.py             (aplica em ui/file_ops.py; cria ui/file_ops.py.bak)
Os arquivos novos (core/provenance.py, core/uid_ops.py, ui/uid_ui.py, tests/test_uid.py) vem no ZIP.
"""
import os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(ROOT, "ui", "file_ops.py")
NEW_FILES = ["core/provenance.py", "core/uid_ops.py", "ui/uid_ui.py"]

EDITS = [('NEW_ALIASES = {"NEW", "QNEW", "NOVO"}\n', 'NEW_ALIASES = {"NEW", "QNEW", "NOVO"}\n\n\ndef _hook(win, name, *args, **kw):\n    """Executa ganchos registrados em win._hooks[name] (UID/proveniencia, etc.)."""\n    for fn in list(getattr(win, "_hooks", {}).get(name, ())):\n        try:\n            fn(*args, **kw)\n        except Exception:                      # noqa: BLE001\n            sys.stderr.write(traceback.format_exc())\n            try:\n                win.cli.log("ERRO no gancho %s (veja o console)." % name)\n            except Exception:\n                pass\n'), ('        ps.reset()\n', '        ps.reset()\n    _hook(self, "after_new")\n'), ('    st = dxf_read.apply(drawing, self.model)          # 3) importa\n', '    _hook(self, "before_import", path, kind="open")\n    st = dxf_read.apply(drawing, self.model)          # 3) importa\n    _hook(self, "after_import", path, kind="open")\n'), ('    st = dxf_read.apply(drawing, self.model)\n    self.adapter.sync()\n    if was_empty:\n', '    _hook(self, "before_import", path, kind="merge")\n    st = dxf_read.apply(drawing, self.model)\n    _hook(self, "after_import", path, kind="merge")\n    self.adapter.sync()\n    if was_empty:\n'), ('        ps = getattr(self, "ps", None)\n        if ps is not None:\n            ps.save_sidecar(path)\n', '        _hook(self, "after_save", path)\n        ps = getattr(self, "ps", None)\n        if ps is not None:\n            ps.save_sidecar(path)\n'), ('    win._doc_path = None\n    for name, fn in _METHODS.items():\n', '    win._doc_path = None\n    win._hooks = {}\n    for name, fn in _METHODS.items():\n'), ('    win._doc_clean_fp = win._fingerprint()\n', '    try:                                   # UID + proveniencia (Onda 1)\n        from ui import uid_ui\n        uid_ui.install(win)\n    except Exception as exc:               # noqa: BLE001\n        sys.stderr.write(traceback.format_exc())\n        print("VitaCAD: UID/proveniencia indisponivel:", exc)\n    win._doc_clean_fp = win._fingerprint()\n')]


def main():
    check = "--check" in sys.argv
    for rel in NEW_FILES:
        if not os.path.isfile(os.path.join(ROOT, rel.replace("/", os.sep))):
            print("ERRO: falta o arquivo novo", rel, "(extraia o ZIP na raiz do projeto)")
            return 1
    if not os.path.isfile(TARGET):
        print("ERRO: nao achei", TARGET)
        return 1
    t = open(TARGET, encoding="utf-8").read()
    if "_hook(self, \"after_save\"" in t:
        print("ui/file_ops.py ja contem os ganchos (nada a fazer).")
        return 0
    for i, (old, new) in enumerate(EDITS, 1):
        n = t.count(old)
        if n != 1:
            print("ERRO: ancora %d aparece %d vez(es) (esperado 1):\n  %r" % (i, n, old[:100]))
            return 1
        t = t.replace(old, new)
    compile(t, TARGET, "exec")
    if check:
        print("OK (--check): 7 edicao(oes) em ui/file_ops.py")
        return 0
    if not os.path.exists(TARGET + ".bak"):
        open(TARGET + ".bak", "w", encoding="utf-8").write(open(TARGET, encoding="utf-8").read())
    open(TARGET, "w", encoding="utf-8", newline="\n").write(t)
    print("editado: ui/file_ops.py (backup: ui/file_ops.py.bak)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
