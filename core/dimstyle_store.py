# -*- coding: utf-8 -*-
"""VitaCAD - persistencia dos estilos de cota (biblioteca do usuario + exportar/importar). Sem Qt.

Biblioteca: ~/.vitacad/dimstyles.json  {"version": 1, "current": "...", "styles": [ {...}, ... ]}
Gravacao atomica (arquivo temporario + os.replace) com copia .bak da versao anterior; arquivo corrompido e renomeado
para .corrupt-AAAAMMDD-HHMMSS e a biblioteca volta ao padrao (nunca impede o programa de abrir).
"""
from __future__ import annotations

import json
import os
import shutil
import time

from model import dimstyle_ext as X

VERSION = 1


def default_path():
    return os.path.join(os.path.expanduser("~"), ".vitacad", "dimstyles.json")


def _payload(book, names=None):
    sel = [book.styles[book.find(n)] for n in names] if names else list(book.styles.values())
    return {"version": VERSION, "current": book.current, "styles": [X.style_to_dict(s) for s in sel]}


def _write(path, data):
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
    if os.path.isfile(path):
        try:
            shutil.copyfile(path, path + ".bak")
        except OSError:
            pass
    os.replace(tmp, path)


def save_library(book, path=None):
    path = path or default_path()
    _write(path, _payload(book))
    return path


def _read_styles(path):
    """(estilos, current, avisos). Levanta ValueError se o arquivo nao for uma biblioteca valida."""
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict) or not isinstance(data.get("styles"), list):
        raise ValueError("formato invalido (esperado: objeto com lista 'styles')")
    if int(data.get("version", 1)) > VERSION:
        raise ValueError("arquivo de versao mais nova (%s) que este VitaCAD entende (%d)" % (data.get("version"), VERSION))
    styles, warns, seen = [], [], set()
    for i, d in enumerate(data["styles"]):
        if not isinstance(d, dict):
            warns.append("item %d ignorado (nao e um estilo)" % (i + 1))
            continue
        try:
            st, w = X.style_from_dict(d)
        except ValueError as exc:
            warns.append("item %d ignorado: %s" % (i + 1, exc))
            continue
        if st.name.upper() in seen:
            warns.append("%s: nome repetido ignorado" % st.name)
            continue
        seen.add(st.name.upper())
        styles.append(st)
        warns += w
    return styles, str(data.get("current", "") or ""), warns


def load_library(book, path=None):
    """Carrega a biblioteca para `book` (substitui os estilos). Retorna dict(status, avisos, n)."""
    path = path or default_path()
    if not os.path.isfile(path):
        return {"status": "novo", "avisos": [], "n": 0}
    try:
        styles, cur, warns = _read_styles(path)
    except (OSError, ValueError, TypeError) as exc:
        bad = path + ".corrupt-" + time.strftime("%Y%m%d-%H%M%S")
        try:
            os.replace(path, bad)
        except OSError:
            bad = ""
        return {"status": "corrompido", "avisos": ["biblioteca ilegivel (%s)%s" % (exc, "; guardada em " + bad if bad else "")], "n": 0}
    if not styles:
        return {"status": "vazio", "avisos": warns + ["biblioteca sem estilos validos: mantido o padrao"], "n": 0}
    book.styles = {s.name: s for s in styles}
    if "PADRAO" not in book.styles:
        from model.dimstyle import DEFAULT_STYLES
        from dataclasses import asdict
        from model.dimstyle import DimStyle
        book.styles["PADRAO"] = DimStyle(**asdict(DEFAULT_STYLES["PADRAO"]))
        warns.append("PADRAO recriado")
    k = book.find(cur) if cur else None
    book.current = k or "PADRAO"
    return {"status": "ok", "avisos": warns, "n": len(styles)}


def export_file(book, path, names=None):
    _write(path, _payload(book, names))
    return path


def import_file(book, path, mode="rename"):
    """Importa estilos de um arquivo (nao altera o estilo atual). Retorna (resultado_do_merge, avisos)."""
    styles, _cur, warns = _read_styles(path)
    if not styles:
        raise ValueError("o arquivo nao tem estilos validos")
    return book.merge(styles, mode), warns


def install(win, path=None):
    """Garante StyleBookEx no modelo e carrega a biblioteca do usuario. Nunca levanta."""
    try:
        m = win.model
        if not isinstance(getattr(m, "dimstyles", None), X.StyleBookEx):
            m.dimstyles = X.StyleBookEx.from_book(m.dimstyles) if hasattr(m, "dimstyles") else X.StyleBookEx()
        rep = load_library(m.dimstyles, path)
        try:
            for w in rep["avisos"]:
                win.cli.log("DIMSTYLE: " + w)
            if rep["status"] == "ok":
                win.cli.log("DIMSTYLE: %d estilo(s) carregado(s) da biblioteca (atual: %s)." % (rep["n"], m.dimstyles.current))
        except Exception:                                   # noqa: BLE001
            pass
    except Exception as exc:                                # noqa: BLE001
        import sys
        import traceback
        sys.stderr.write(traceback.format_exc())
        print("VitaCAD: biblioteca de estilos de cota indisponivel:", exc)
