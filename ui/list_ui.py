"""VitaCAD - comando LIST (estilo AutoCAD) + integracao com o assistente + espaco na linha de comando.

Instalado por file_ops.install().

LIST / LI / LS
- com objetos selecionados: lista os selecionados;
- sem selecao: mostra o resumo por tipo e aguarda; selecione e pressione Enter (Enter repete LIST);
- filtros: LIST ALL | LIST CIRCLE | LIST LINE | LIST LAYER <nome> | LIST ALL ARC LAYER 0 ...
A saida vai para a linha de comando e, quando longa, para uma janela de texto (copiar/salvar).
Tambem registra a ferramenta list_entities no assistente (consulta; devolve centro/raio/vertices).

Linha de comando: a barra de espaco passa a inserir um espaco (permite 'LIST CIRCLE'); o modo
AutoCAD (espaco = Enter) pode ser reativado em Exibicao/Dados > "Espaco = Enter (estilo AutoCAD)".
"""
from __future__ import annotations

import sys
import traceback

from PySide6.QtCore import QSettings, QTimer, Qt
from PySide6.QtGui import QFont, QGuiApplication
from PySide6.QtWidgets import (QDialog, QFileDialog, QHBoxLayout, QMenu, QPushButton, QTextEdit, QVBoxLayout)

from core import list_ops as LO

LIST_ALIASES = {"LIST", "LI", "LS"}
MAX_ENTITIES = 300
CLI_MAX_LINES = 14
SPACE_KEY = "cli/space_enter"


class ListDialog(QDialog):
    def __init__(self, win, title, text):
        super().__init__(win)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        self.setWindowTitle(title)
        self.resize(760, 520)
        self.txt = QTextEdit()
        self.txt.setReadOnly(True)
        f = QFont("Consolas")
        f.setStyleHint(QFont.StyleHint.Monospace)
        self.txt.setFont(f)
        self.txt.setPlainText(text)
        b_copy, b_save, b_close = QPushButton("Copiar tudo"), QPushButton("Salvar TXT..."), QPushButton("Fechar")
        b_copy.clicked.connect(lambda: QGuiApplication.clipboard().setText(self.txt.toPlainText()))
        b_save.clicked.connect(self._save)
        b_close.clicked.connect(self.close)
        row = QHBoxLayout()
        row.addWidget(b_copy)
        row.addWidget(b_save)
        row.addStretch(1)
        row.addWidget(b_close)
        root = QVBoxLayout(self)
        root.addWidget(self.txt, 1)
        root.addLayout(row)

    def _save(self):
        path, _ = QFileDialog.getSaveFileName(self, "Salvar LIST", "list.txt", "Texto (*.txt)")
        if path:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(self.txt.toPlainText())


def _parse(arg):
    use_all, kind, layer, expect_layer = False, None, None, False
    for tok in (arg or "").split():
        u = tok.upper()
        if expect_layer:
            layer, expect_layer = tok, False
        elif u in ("ALL", "TODOS", "TUDO"):
            use_all = True
        elif u in ("LAYER", "CAMADA"):
            expect_layer = True
        elif LO.normalize_kind(tok):
            kind = LO.normalize_kind(tok)
        else:
            return None, "Argumento desconhecido: %s (use ALL, CIRCLE/LINE/ARC/POLYLINE/TEXT/HATCH/DIM/BLOCK ou LAYER <nome>)" % tok
    return (use_all, kind, layer), None


def run_list(win, arg=""):
    try:
        cm, cli, model = win.commands, win.cli, win.model
        keep = set(win.adapter.selected)
        if getattr(cm, "_cmd", None) is not None:          # menu/barra durante outro comando
            cm.cancel(silent=True)
            win.adapter.set_selection(keep)
        try:
            win.state.last_command = "LIST"                # Enter repete LIST
        except Exception:
            pass
        parsed, err = _parse(arg)
        if err:
            cli.log("LIST: " + err)
            return
        use_all, kind, layer = parsed
        if not (use_all or kind or layer):
            if not keep:
                allids = LO.select_ids(model)
                cli.log("LIST: nada selecionado. Desenho: %s." % LO.summary_text(model, allids))
                cli.log("Select objects e pressione Enter, ou use LIST ALL / LIST CIRCLE / LIST LAYER <nome>.")
                return
            ids = keep
        else:
            ids = None
        found = LO.select_ids(model, ids, kind, layer)
        if not found:
            cli.log("LIST: nenhum objeto encontrado com esse filtro.")
            return
        shown = found[:MAX_ENTITIES]
        lines = []
        for eid in shown:
            lines.extend(LO.format_entity(model, eid))
            lines.append("")
        head = "%d objeto(s) listado(s): %s" % (len(found), LO.summary_text(model, found))
        if len(found) > len(shown):
            head += " (mostrando os %d primeiros)" % len(shown)
        text = head + "\n\n" + "\n".join(lines)
        if len(lines) <= CLI_MAX_LINES:
            cli.log(head)
            for ln in lines:
                if ln:
                    cli.log(ln)
        else:
            cli.log(head)
            cli.log("(texto completo na janela LIST - use 'Copiar tudo' para colar no assistente)")
            dlg = ListDialog(win, "LIST - %d objeto(s)" % len(found), text)
            win._list_dialog = dlg
            dlg.show()
    except Exception as exc:                               # noqa: BLE001
        sys.stderr.write(traceback.format_exc())
        try:
            win.cli.log("ERRO no LIST: %s: %s" % (type(exc).__name__, exc))
        except Exception:
            pass


# ------------------------------------------------------------------ espaco na linha de comando
def space_is_enter():
    return bool(QSettings("VitaCAD", "VitaCAD").value(SPACE_KEY, False, type=bool))


def set_space_enter(flag):
    QSettings("VitaCAD", "VitaCAD").setValue(SPACE_KEY, bool(flag))


def _setup_space(win):
    """Espaco insere um espaco (permite 'LIST CIRCLE'); modo AutoCAD opcional (espaco = Enter)."""
    cli = win.cli
    try:
        cli.input.space_pressed.disconnect()               # remove o _on_space original (espaco = Enter)
    except Exception:
        pass

    def on_space():
        if space_is_enter():
            cli._on_space()
        else:
            cli.input.insert(" ")

    cli.input.space_pressed.connect(on_space)


def _add_menu(win):
    try:
        mb = win.menuBar()
        menu = None
        for a in mb.actions():
            if a.text().replace("&", "") == "Dados" and a.menu() is not None:
                menu = a.menu()
                break
        if menu is None:
            menu = QMenu("&Dados", win)
            help_act = next((a for a in mb.actions() if a.text().replace("&", "") == "Help"), None)
            if help_act is not None:
                mb.insertMenu(help_act, menu)
            else:
                mb.addMenu(menu)
        menu.addAction("Listar entidades (LIST)", lambda: run_list(win))
        act = menu.addAction("Espaco = Enter na linha de comando (estilo AutoCAD)")
        act.setCheckable(True)
        act.setChecked(space_is_enter())
        act.toggled.connect(set_space_enter)
    except Exception as exc:                               # noqa: BLE001
        print("VitaCAD: menu LIST indisponivel:", exc)


def install(win):
    try:
        from assistant import tools_list                   # noqa: F401  (registra list_entities + regras PT-BR)
    except Exception as exc:                               # noqa: BLE001
        print("VitaCAD: list_entities indisponivel:", exc)
    cm = win.commands
    orig_start = cm.start

    def start(token, _o=orig_start):
        parts = (token or "").strip().split(None, 1)
        if parts and parts[0].upper() in LIST_ALIASES:
            run_list(win, parts[1] if len(parts) > 1 else "")
            return
        _o(token)

    cm.start = start
    win.run_list = lambda arg="": run_list(win, arg)
    try:
        _setup_space(win)
    except Exception as exc:                               # noqa: BLE001
        print("VitaCAD: ajuste do espaco indisponivel:", exc)
    QTimer.singleShot(150, lambda: _add_menu(win))
