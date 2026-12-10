# -*- coding: utf-8 -*-
"""VitaCAD - comandos GPKG EXPORT / IMPORT / PREVIA (Onda 1D). Sem Qt. Instalar DEPOIS do gpkg_cmd (1C).

GPKG EXPORT <arq.gpkg> [epsg] [SYNC]   grava o desenho no GeoPackage (cria o arquivo se nao existir; sem epsg = CRS indefinido).
                                       Reexportar atualiza por UID; SYNC tambem remove do arquivo o que saiu do desenho.
GPKG PREVIA <arq.gpkg>                 mostra o que IMPORT faria (nada e alterado)
GPKG IMPORT <arq.gpkg> [APPEND]        traz as camadas vc_* para o desenho (mescla por UID; APPEND cria tudo como novo). UNDO desfaz.
Hachuras, cotas e blocos nao tem equivalente: ficam de fora e aparecem no relatorio de perdas. Sem reprojecao de coordenadas.
"""
from __future__ import annotations

import json
import os
import sys
import traceback

from core import gpkg, gpkg_bridge as B
from core.gpkg_cmd import _split, create_project

ALIASES = {"GPKG", "GEOPACKAGE"}
SUBS = {"EXPORT", "EXPORTAR", "IMPORT", "IMPORTAR", "PREVIA"}


class BridgeCmd:
    def __init__(self, win):
        self.win = win
        self.cm = win.commands

    def log(self, msg):
        self.cm.cli.log(msg)

    def logs(self, rep):
        for line in rep.lines():
            self.log(line)

    def run(self, sub, args):
        try:
            {"EXPORT": self.c_export, "EXPORTAR": self.c_export, "IMPORT": self.c_import, "IMPORTAR": self.c_import,
             "PREVIA": self.c_previa}[sub](args)
        except (gpkg.GeoPackageError, ValueError) as exc:
            self.log("GPKG: %s" % exc)
        except OSError as exc:
            self.log("GPKG: erro de arquivo: %s" % exc)

    @staticmethod
    def _path(args):
        if not args:
            raise ValueError("faltou o nome do arquivo")
        return args[0] if args[0].lower().endswith(".gpkg") else args[0] + ".gpkg"

    def c_export(self, args):
        path = self._path(args)
        sync = any(a.upper() == "SYNC" for a in args[1:])
        rest = [a for a in args[1:] if a.upper() != "SYNC"]
        epsg = None
        if rest:
            try:
                epsg = int(rest[0].upper().replace("EPSG:", ""))
            except ValueError:
                raise ValueError("EPSG invalido: %s" % rest[0])
        model = self.win.model
        if not model.entities:
            raise ValueError("o desenho esta vazio: nada a exportar")
        existed = os.path.isfile(path)
        gp = gpkg.GeoPackage.open(path) if existed else create_project(path, epsg if epsg is not None else -1)
        try:
            if existed and epsg is not None and int(gp.get_meta("default_srs_id", "-1")) != epsg:
                raise ValueError("o arquivo usa EPSG %s; para outro CRS crie outro arquivo (omita o EPSG para reaproveitar)" %
                                 gp.get_meta("default_srs_id", "-1"))
            rep = B.export_model(model, gp, sync=sync)
            n = sum(gp.count(t) for t in B.ALL_TABLES)
        finally:
            gp.close()
        self.log("GeoPackage %s: %s (%d feicao(oes) no arquivo)" % ("atualizado" if existed else "criado", os.path.abspath(path), n))
        self.logs(rep)

    def _plan(self, args):
        path = self._path(args)
        mode = "append" if any(a.upper() == "APPEND" for a in args[1:]) else "merge"
        with gpkg.GeoPackage.open(path, readonly=True) as gp:
            items, rep = B.plan_import(self.win.model, gp, mode)
            try:
                cad_layers = json.loads(gp.get_meta("cad_layers", "[]") or "[]")
            except ValueError:
                cad_layers = []
        return path, mode, items, rep, cad_layers

    def c_previa(self, args):
        path, mode, items, rep, _l = self._plan(args)
        todo = sum(1 for i in items if i["action"] != "unchanged")
        self.log("PREVIA de %s (modo %s): %d feicao(oes) lida(s), %d a aplicar, %d iguais (nada sera alterado)" % (
            os.path.basename(path), mode.upper(), len(items), todo, len(items) - todo))
        self.logs(rep)

    def c_import(self, args):
        path, mode, items, rep, cad_layers = self._plan(args)
        todo = [i for i in items if i["action"] != "unchanged"]
        if not todo:
            self.log("Nada a importar de %s (%d feicao(oes) ja iguais ao desenho)." % (os.path.basename(path), len(items)))
            self.logs(rep)
            return
        cm = self.cm
        cm.push_undo()
        try:
            res = B.apply_import(self.win.model, items, mode, cad_layers)
        except Exception:
            cm.pop_undo()
            raise
        ad = cm.adapter
        ad.remove(res["removed"])
        for eid in res["created"]:
            ad.add(eid)
        ad.refresh(res["updated"])
        self.log("Importado de %s (modo %s): %d criada(s), %d atualizada(s), %d substituida(s). Use UNDO para desfazer." % (
            os.path.basename(path), mode.upper(), len(res["created"]), len(res["updated"]), len(res["removed"])))
        self.logs(rep)
        for line in res["report"].lines():                       # so avisos/perdas novos (as contagens ja estao acima)
            if not line.startswith("  vc_"):
                self.log(line)


def install(win):
    try:
        cm = win.commands
        if getattr(cm, "_gpkg_bridge_installed", False):
            return
        cm._gpkg_bridge_installed = True
        b = win.gpkg_bridge = BridgeCmd(win)
        orig = cm.start

        def start(token):
            parts = (token or "").strip().split(None, 1)
            if parts and parts[0].upper() in ALIASES and len(parts) > 1:
                a = _split(parts[1])
                if a and a[0].upper() in SUBS:
                    cm.cancel(silent=True)
                    b.run(a[0].upper(), a[1:])
                    return
            orig(token)
        cm.start = start
    except Exception as exc:                                # noqa: BLE001
        sys.stderr.write(traceback.format_exc())
        print("VitaCAD: GPKG EXPORT/IMPORT indisponivel:", exc)
