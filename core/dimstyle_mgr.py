# -*- coding: utf-8 -*-
"""VitaCAD - controlador do Dimension Style Manager (sem Qt): edicoes pendentes, salvar, aplicar e desfazer.

A janela (ui/dimstyle_ui.py) so desenha widgets e chama estes metodos. Edicoes ficam PENDENTES ate commit() (um UNDO
para todas); estilos novos/copiados/renomeados/excluidos/importados sao gravados na hora. A biblioteca do usuario e
salva a cada gravacao. Opcao "novas cotas usam o estilo atual" fica nas configuracoes do usuario.
"""
from __future__ import annotations

from dataclasses import asdict

from model import dimstyle_ext as X
from model.dimstyle import DimStyle

OPT_NEW = "dimstyle/new_use_style"


class _MemSettings:
    def __init__(self): self.d = {}
    def get(self, k, default=None): return self.d.get(k, default)
    def set(self, k, v): self.d[k] = v


def _truthy(v):
    return str(v).strip().lower() not in ("false", "0", "no", "nao", "off", "")


class ManagerModel:
    def __init__(self, win, saver=None, settings=None):
        self.win = win
        self.cm = win.commands
        self.settings = settings if settings is not None else _MemSettings()
        if saver is None:
            from core import dimstyle_store
            saver = dimstyle_store.save_library
        self._saver = saver
        self.pending = {}

    # ---- acesso
    @property
    def book(self):
        return self.win.model.dimstyles

    def dims(self):
        return [e for e in self.win.model.entities.values() if e.kind == "dimension"]

    def names(self):
        return self.book.names()

    def usage(self):
        return self.book.usage(self.dims())

    def save(self):
        try:
            self._saver(self.book)
            return None
        except OSError as exc:
            return "nao consegui salvar a biblioteca (%s)" % exc

    # ---- edicao pendente
    def style_for_edit(self, name):
        """Copia do estilo com as edicoes pendentes (usada pelo formulario e pela previa)."""
        k = self.book._need(name)
        data = asdict(self.book.styles[k])
        data.update(self.pending.get(k, {}))
        return DimStyle(**data)

    def set_field(self, name, field, raw):
        """Valida e guarda a edicao pendente. Retorna None (ok) ou a mensagem de erro."""
        k = self.book._need(name)
        try:
            val = X.validate_field(field, raw)
        except ValueError as exc:
            return str(exc)
        if getattr(self.book.styles[k], field) == val:
            self.pending.get(k, {}).pop(field, None)
            if k in self.pending and not self.pending[k]:
                del self.pending[k]
        else:
            self.pending.setdefault(k, {})[field] = val
        return None

    def is_dirty(self, name=None):
        if name is None:
            return bool(self.pending)
        k = self.book.find(name)
        return bool(k and self.pending.get(k))

    def discard(self, name=None):
        if name is None:
            self.pending.clear()
        else:
            k = self.book.find(name)
            self.pending.pop(k, None)

    def reapply(self, names):
        """Reaplica os estilos `names` as cotas que os usam (texto, altura, camada) e redesenha. Retorna a quantidade."""
        want = {self.book._need(n) for n in names}
        ids = [e.id for e in self.dims() if getattr(e, "dim_style", "") in want]
        n = 0
        for i in ids:
            e = self.win.model.entities[i]
            if self.book.apply_to_entity(e, e.dim_style):
                n += 1
        if ids:
            self.cm.adapter.refresh(ids)
        return n

    def commit(self, update_dims=True):
        """Grava todas as edicoes pendentes. Retorna dict(estilos, cotas, aviso). Tudo ou nada."""
        if not self.pending:
            return {"estilos": [], "cotas": 0, "aviso": None}
        self.cm.push_undo()
        before = {k: asdict(self.book.styles[k]) for k in self.pending}
        try:
            for k, ch in self.pending.items():
                self.book.modify(k, **ch)
        except ValueError:
            for k, d in before.items():                     # desfaz as ja aplicadas
                self.book.styles[k] = DimStyle(**d)
            self.cm.pop_undo()
            raise
        names = sorted(self.pending)
        self.pending.clear()
        n = self.reapply(names) if update_dims else 0
        return {"estilos": names, "cotas": n, "aviso": self.save()}

    # ---- operacoes imediatas
    def _do(self, fn):
        self.cm.push_undo()
        try:
            r = fn()
        except ValueError:
            self.cm.pop_undo()
            raise
        return r, self.save()

    def set_current(self, name):
        n = self.book.set_current(name)
        self.save()
        return n

    def new(self, name, base=None):
        return self._do(lambda: self.book.new(name, base))[0]

    def copy(self, src, name):
        return self._do(lambda: self.book.duplicate(src, name))[0]

    def rename(self, old, new):
        k = self.book._need(old)
        n = self._do(lambda: self.book.rename(k, new, self.dims()))[0]
        nk = self.book._need(new)
        if k in self.pending and nk != k:
            self.pending[nk] = self.pending.pop(k)
        if n:
            self.cm.adapter.refresh([e.id for e in self.dims() if getattr(e, "dim_style", "") == nk])
        return n

    def delete(self, name, replace_with=None):
        k = self.book._need(name)
        n = self._do(lambda: self.book.delete(k, self.dims(), replace_with))[0]
        self.pending.pop(k, None)
        if n and replace_with:
            self.reapply([replace_with])
        return n

    def reset(self, name):
        k = self.book._need(name)
        st = self._do(lambda: self.book.reset_to_builtin(k))[0]
        self.pending.pop(k, None)
        self.reapply([k])
        return st

    def import_file(self, path, mode="rename"):
        from core import dimstyle_store
        return self._do(lambda: dimstyle_store.import_file(self.book, path, mode))[0]

    def export_file(self, path, names=None):
        from core import dimstyle_store
        return dimstyle_store.export_file(self.book, path, names)

    def apply_all(self, name):
        return self._apply(name, [e.id for e in self.dims()])

    def apply_selected(self, name):
        sel = set(getattr(self.cm.adapter, "selected", ()))
        return self._apply(name, [e.id for e in self.dims() if e.id in sel])

    def _apply(self, name, ids):
        k = self.book._need(name)
        if not ids:
            return 0
        self.cm.push_undo()
        n = self.win.model.apply_dimstyle(ids, k)
        self.cm.adapter.refresh(ids)
        return n

    # ---- opcao: novas cotas usam o estilo atual
    def new_dims_enabled(self):
        return _truthy(self.settings.get(OPT_NEW, True))

    def set_new_dims_enabled(self, on):
        self.settings.set(OPT_NEW, bool(on))
