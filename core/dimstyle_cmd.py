# -*- coding: utf-8 -*-
"""VitaCAD - comando DSTYLE (gerenciador de estilos de cota pelo console; a janela vem na parte 2).

DSTYLE LIST | SHOW [nome] | FIELDS | SET <nome> | NEW <nome> [base] | COPY <orig> <novo> | RENAME <velho> <novo>
DSTYLE MOD <nome> campo=valor ... | DELETE <nome> [REPLACE <outro>] | RESET <nome> | DIFF <a> <b>
DSTYLE APPLY [nome] [SEL]   - aplica o estilo a todas as cotas (ou as selecionadas)
DSTYLE SAVE | LOAD | EXPORT <arquivo> [nomes...] | IMPORT <arquivo> [RENAME|SKIP|OVERWRITE]
Toda alteracao e salva na biblioteca do usuario (~/.vitacad/dimstyles.json). Sem Qt: usa so cli/model/adapter do gerenciador.
"""
from __future__ import annotations

import shlex
import sys
import traceback

from core import dimstyle_store as S
from model import dimstyle_ext as X

ALIASES = {"DSTYLE": "DSTYLE", "ESTILOSCOTA": "DSTYLE"}


def _split(rest):
    try:
        return shlex.split(rest)
    except ValueError:
        return rest.split()


class DStyle:
    def __init__(self, win, store_path=None):
        self.win = win
        self.cm = win.commands
        self.path = store_path

    @property
    def book(self):
        return self.win.model.dimstyles

    def log(self, msg):
        self.cm.cli.log(msg)

    def dims(self):
        return [e for e in self.win.model.entities.values() if e.kind == "dimension"]

    def save(self):
        try:
            S.save_library(self.book, self.path)
        except OSError as exc:
            self.log("DSTYLE: nao consegui salvar a biblioteca (%s)." % exc)

    def run(self, rest):
        a = _split(rest)
        if not a:
            self.log("Uso: DSTYLE LIST|SHOW|FIELDS|SET|NEW|COPY|RENAME|MOD|DELETE|RESET|DIFF|APPLY|SAVE|LOAD|EXPORT|IMPORT")
            return
        cmd, args = a[0].upper(), a[1:]
        fn = getattr(self, "c_" + cmd.lower(), None)
        if fn is None:
            self.log("DSTYLE: subcomando desconhecido: %s" % a[0])
            return
        try:
            fn(args)
        except ValueError as exc:
            self.log("DSTYLE: %s" % exc)
        except (OSError, TypeError) as exc:
            self.log("DSTYLE: erro: %s" % exc)

    def _arg(self, args, i, what):
        if len(args) <= i:
            raise ValueError("faltou %s" % what)
        return args[i]

    # ---- consulta
    def c_list(self, args):
        use = self.book.usage(self.dims())
        for n in self.book.names():
            st = self.book.styles[n]
            self.log("%s %-14s %s | texto %g | seta %s/%s %g | %d casa(s)%s | em uso: %d" % (
                "*" if n == self.book.current else " ", n, st.font, st.text_height, st.arrow_first, st.arrow_second,
                st.arrow_size, st.decimals, st.suffix, use.get(n, 0)))
        if use.get(""):
            self.log("  (%d cota(s) sem estilo atribuido)" % use[""])

    def c_show(self, args):
        st = self.book.get(self.book._need(args[0])) if args else self.book.get()
        self.log("Estilo %s%s%s" % (st.name, " (atual)" if st.name == self.book.current else "",
                                     " [embutido]" if self.book.is_builtin(st.name) else ""))
        grp = None
        for f in X.FIELDS:
            if f[2] != grp:
                grp = f[2]
                self.log("  -- %s" % grp)
            self.log("    %-18s = %r" % (f[0], getattr(st, f[0])))

    def c_fields(self, args):
        for f in X.FIELDS:
            kind = f[3]
            hint = {"float": "%g a %g" % (f[4], f[5]) if kind == "float" else "", "int": "%s a %s" % (f[4], f[5]) if kind == "int" else "",
                    "enum": "/".join(f[4]) if kind == "enum" else "", "bool": "sim/nao", "color": "BYLAYER | #RRGGBB",
                    "sep": "'.' ou ','", "tsep": "vazio . , ' '"}.get(kind, "texto")
            self.log("%-18s %-30s %s" % (f[0], f[1], hint))

    def c_diff(self, args):
        d = self.book.diff(self._arg(args, 0, "estilo A"), self._arg(args, 1, "estilo B"))
        if not d:
            self.log("Estilos identicos (exceto o nome).")
        for f, x, y in d:
            self.log("  %-18s %r  ->  %r" % (f, x, y))

    # ---- alteracao
    def _mut(self, fn, msg):
        self.cm.push_undo()
        try:
            r = fn()
        except ValueError:
            self.cm.pop_undo()
            raise
        self.save()
        self.log(msg(r) if callable(msg) else msg)
        return r

    def c_set(self, args):
        n = self.book.set_current(self._arg(args, 0, "nome"))
        self.save()
        self.log("Estilo atual: %s" % n)

    def c_new(self, args):
        name = self._arg(args, 0, "nome")
        self._mut(lambda: self.book.new(name, args[1] if len(args) > 1 else None),
                  lambda st: "Estilo %s criado (base: %s)." % (st.name, args[1] if len(args) > 1 else self.book.current))

    def c_copy(self, args):
        src, new = self._arg(args, 0, "origem"), self._arg(args, 1, "novo nome")
        self._mut(lambda: self.book.duplicate(src, new), lambda st: "Estilo %s criado como copia de %s." % (st.name, src))

    def c_rename(self, args):
        old, new = self._arg(args, 0, "nome"), self._arg(args, 1, "novo nome")
        self._mut(lambda: self.book.rename(old, new, self.dims()), lambda n: "Renomeado para %s (%d cota(s) atualizadas)." % (new, n))

    def c_mod(self, args):
        name = self._arg(args, 0, "nome")
        changes = {}
        for kv in args[1:]:
            if "=" not in kv:
                raise ValueError("use campo=valor (veja DSTYLE FIELDS): %s" % kv)
            k, v = kv.split("=", 1)
            k = k.strip().lower()
            if k not in X.FIELD_INFO:
                raise ValueError("campo desconhecido: %s" % k)
            changes[k] = v
        if not changes:
            raise ValueError("nada a modificar")
        self._mut(lambda: self.book.modify(name, **changes),
                  lambda ch: ("Estilo %s: alterado(s) %s." % (self.book._need(name), ", ".join(ch))) if ch else "Nada mudou.")

    def c_delete(self, args):
        name = self._arg(args, 0, "nome")
        rep = args[2] if len(args) >= 3 and args[1].upper() in ("REPLACE", "SUBSTITUIR") else None
        self._mut(lambda: self.book.delete(name, self.dims(), rep), lambda n: "Estilo %s excluido (%d cota(s) migradas)." % (name, n))

    def c_reset(self, args):
        name = self._arg(args, 0, "nome")
        self._mut(lambda: self.book.reset_to_builtin(name), lambda st: "Estilo %s restaurado ao padrao de fabrica." % st.name)

    def c_apply(self, args):
        only_sel = any(x.upper() in ("SEL", "SELECAO") for x in args)
        names = [x for x in args if x.upper() not in ("SEL", "SELECAO")]
        name = self.book._need(names[0]) if names else self.book.current
        ids = sorted(getattr(self.cm.adapter, "selected", [])) if only_sel else None
        targets = [i for i in (ids if ids is not None else self.win.model.entities)
                   if i in self.win.model.entities and self.win.model.entities[i].kind == "dimension"]
        if not targets:
            self.log("Nenhuma cota para atualizar.")
            return
        self.cm.push_undo()
        n = self.win.model.apply_dimstyle(targets, name)
        self.cm.adapter.refresh(targets)
        self.log("Estilo %s aplicado a %d cota(s)." % (name, n))

    # ---- arquivos
    def c_save(self, args):
        self.log("Biblioteca salva em %s" % S.save_library(self.book, self.path))

    def c_load(self, args):
        rep = S.load_library(self.book, self.path)
        for w in rep["avisos"]:
            self.log("  aviso: " + w)
        self.log("Biblioteca: %s (%d estilo(s))." % (rep["status"], rep["n"]))

    def c_export(self, args):
        path = self._arg(args, 0, "arquivo")
        names = args[1:] or None
        if names:
            names = [self.book._need(n) for n in names]
        self.log("Exportado: %s" % S.export_file(self.book, path, names))

    def c_import(self, args):
        path = self._arg(args, 0, "arquivo")
        mode = (args[1].lower() if len(args) > 1 else "rename")
        if mode not in ("rename", "skip", "overwrite"):
            raise ValueError("modo: RENAME, SKIP ou OVERWRITE")

        def go():
            res, warns = S.import_file(self.book, path, mode)
            for w in warns:
                self.log("  aviso: " + w)
            return res
        self._mut(go, lambda res: "Importados: " + ", ".join("%s (%s)" % r for r in res))


def install(win, store_path=None):
    try:
        cm = win.commands
        if getattr(cm, "_dstyle_installed", False):
            return
        cm._dstyle_installed = True
        d = win.dstyle = DStyle(win, store_path)
        orig = cm.start

        def start(token):
            parts = (token or "").strip().split(None, 1)
            if parts and parts[0].upper() in ALIASES:
                cm.cancel(silent=True)
                d.run(parts[1] if len(parts) > 1 else "")
                return
            orig(token)
        cm.start = start
    except Exception as exc:                                # noqa: BLE001
        sys.stderr.write(traceback.format_exc())
        print("VitaCAD: DSTYLE indisponivel:", exc)
