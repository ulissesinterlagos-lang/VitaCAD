# -*- coding: utf-8 -*-
"""VitaCAD - patch do comando LIST + list_entities (assistente) + correcao da selecao perdida.
Na raiz do projeto:   python aplicar_list.py --check   |   python aplicar_list.py
Edita (com .bak): ui/file_ops.py (obrigatorio) e, se as ancoras existirem, correcoes em
ui/file_ops.py (Imprimir > Selecao) e ui/uid_ui.py (comando UID). Novos: core/list_ops.py,
assistant/tools_list.py, ui/list_ui.py, tests/test_list.py."""
import os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
NEW_FILES = ["core/list_ops.py", "assistant/tools_list.py", "ui/list_ui.py"]
REQUIRED = [('    win._doc_clean_fp = win._fingerprint()\n', '    try:                                   # comando LIST + ferramenta list_entities do assistente\n        from ui import list_ui\n        list_ui.install(win)\n    except Exception as exc:               # noqa: BLE001\n        sys.stderr.write(traceback.format_exc())\n        print("VitaCAD: LIST indisponivel:", exc)\n    win._doc_clean_fp = win._fingerprint()\n')]
OPTIONAL = {'ui/file_ops.py': [('    from ui.print_dialog import PlotDialog\n    self.commands.cancel(silent=True)\n', '    from ui.print_dialog import PlotDialog\n    keep = set(self.adapter.selected)       # cancel() limpa a selecao; "Selecao" precisa dela\n    self.commands.cancel(silent=True)\n    self.adapter.set_selection(keep)\n'), ('        if up in PRINT_ALIASES:\n            cm.cancel(silent=True)\n            win._on_print()\n', '        if up in PRINT_ALIASES:\n            win._on_print()\n')], 'ui/uid_ui.py': [('            cm.cancel(silent=True)\n            arg = parts[1].strip() if len(parts) > 1 else None\n', '            keep = set(win.adapter.selected)       # cancel() limpa a selecao\n            cm.cancel(silent=True)\n            win.adapter.set_selection(keep)\n            arg = parts[1].strip() if len(parts) > 1 else None\n')]}


def _read(rel):
    p = os.path.join(ROOT, rel.replace("/", os.sep))
    return p, (open(p, encoding="utf-8").read() if os.path.isfile(p) else None)


def main():
    check = "--check" in sys.argv
    for rel in NEW_FILES:
        if not os.path.isfile(os.path.join(ROOT, rel.replace("/", os.sep))):
            print("ERRO: falta", rel, "(extraia o ZIP na raiz do projeto)")
            return 1
    p_fo, fo = _read("ui/file_ops.py")
    if fo is None:
        print("ERRO: nao achei ui/file_ops.py")
        return 1
    results = {}
    t = fo
    if "list_ui" in t:
        print("file_ops.py: LIST ja instalado (ignorado).")
    else:
        for old, new in REQUIRED:
            if t.count(old) != 1:
                print("ERRO: ancora obrigatoria aparece %d vez(es):\n  %r" % (t.count(old), old[:90]))
                return 1
            t = t.replace(old, new)
    texts = {"ui/file_ops.py": t}
    for rel, edits in OPTIONAL.items():
        p, txt = _read(rel)
        if txt is None:
            print("aviso: %s nao existe (correcao ignorada)" % rel)
            continue
        base = texts.get(rel, txt)
        for old, new in edits:
            if new in base:
                continue
            if base.count(old) == 1:
                base = base.replace(old, new)
            else:
                print("aviso: ancora opcional nao encontrada em %s (%r...) - correcao ignorada" % (rel, old[:50]))
        texts[rel] = base
    for rel, tx in texts.items():
        compile(tx, rel, "exec")
    if check:
        print("OK (--check):", ", ".join(r for r, tx in texts.items() if tx != (fo if r == "ui/file_ops.py" else _read(r)[1])) or "nada a alterar")
        return 0
    for rel, tx in texts.items():
        p, old = _read(rel)
        if tx == old:
            continue
        if not os.path.exists(p + ".bak"):
            open(p + ".bak", "w", encoding="utf-8").write(old)
        open(p, "w", encoding="utf-8", newline="\n").write(tx)
        print("editado:", rel)
    return 0


if __name__ == "__main__":
    sys.exit(main())
