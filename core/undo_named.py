"""VitaCAD FASE 4 - historico de undo com rotulos e macro-agrupamento.

Mantem a estrutura de snapshots do CommandManager base (lista de dicts),
acrescentando rotulos paralelos. Compativel com pop_undo()/undo()/redo().
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field


@dataclass
class UndoEntry:
    label: str = "editar"
    stamp: float = 0.0
    macro: str = ""
    items: int = 0


class NamedHistory:
    def __init__(self, limit=100):
        self.limit = int(limit)
        self.undo_labels: list[UndoEntry] = []
        self.redo_labels: list[UndoEntry] = []
        self._macro = ""
        self._macro_depth = 0
        self.timeline: list[str] = []

    def begin_macro(self, label):
        if self._macro_depth == 0:
            self._macro = str(label or "macro")
            self.timeline.append("BEGIN " + self._macro)
        self._macro_depth += 1

    def end_macro(self):
        if self._macro_depth > 0:
            self._macro_depth -= 1
        if self._macro_depth == 0 and self._macro:
            self.timeline.append("END " + self._macro)
            self._macro = ""

    @property
    def in_macro(self):
        return self._macro_depth > 0

    def push(self, label, items=0):
        if self.in_macro and self.undo_labels:
            self.undo_labels[-1].items += int(items)
            return False
        e = UndoEntry(str(label or "editar"), time.time(), self._macro, int(items))
        self.undo_labels.append(e)
        self.redo_labels.clear()
        self.timeline.append(e.label)
        while len(self.undo_labels) > self.limit:
            del self.undo_labels[0]
        return True

    def pop(self):
        if self.undo_labels:
            e = self.undo_labels.pop()
            self.timeline.append("DROP " + e.label)
            return e
        return None

    def take_undo(self):
        if not self.undo_labels:
            return None
        e = self.undo_labels.pop()
        self.redo_labels.append(e)
        self.timeline.append("UNDO " + e.label)
        return e

    def take_redo(self):
        if not self.redo_labels:
            return None
        e = self.redo_labels.pop()
        self.undo_labels.append(e)
        self.timeline.append("REDO " + e.label)
        return e

    def clear_redo(self):
        self.redo_labels.clear()

    def report(self):
        L = ["HISTORICO DE COMANDOS", "=" * 22, "",
             "Desfazer disponivel," + str(len(self.undo_labels)),
             "Refazer disponivel," + str(len(self.redo_labels)), "",
             "#,Acao,Itens,Macro,Hora"]
        for i, e in enumerate(reversed(self.undo_labels), start=1):
            L.append(str(i) + "," + e.label + "," + str(e.items) + ","
                     + (e.macro or "-") + ","
                     + time.strftime("%H:%M:%S", time.localtime(e.stamp)))
        if self.redo_labels:
            L.append("")
            L.append("REDO:")
            for e in reversed(self.redo_labels):
                L.append("  " + e.label)
        return chr(10).join(L) + chr(10)
