# -*- coding: utf-8 -*-
"""VitaCAD - comando GPKG (Onda 1C: so o backend GeoPackage; a ponte DXF<->GeoPackage vem na 1D). Sem Qt.

GPKG NEW <arquivo.gpkg> [epsg]   cria um GeoPackage vazio com as camadas VitaCAD (sem epsg = CRS indefinido)
GPKG INFO <arquivo.gpkg>         resumo: camadas, tipos, CRS, contagem, extensao
GPKG CHECK <arquivo.gpkg>        verificacao de integridade e das geometrias
GPKG CRS [epsg]                  lista os CRS embutidos ou mostra o WKT de um
Caminhos com espaco: use aspas ("C:\\meus projetos\\obra.gpkg"). O arquivo nunca e sobrescrito sem aviso.
"""
from __future__ import annotations

import os
import shlex
import sys
import traceback

from core import gpkg, gpkg_crs

ALIASES = {"GPKG", "GEOPACKAGE"}
# camadas padrao do VitaCAD (a ponte da 1D preenche): nome -> (tipo, colunas)
STD_COLUMNS = {"uid": "TEXT", "kind": "TEXT", "layer_cad": "TEXT", "origin": "TEXT", "created": "TEXT", "props": "TEXT"}
STD_LAYERS = {"vc_parcelas": "POLYGON", "vc_limites": "LINESTRING", "vc_vertices": "POINT", "vc_pontos": "POINT",
              "vc_textos": "POINT"}


def create_project(path, srs_id=-1, overwrite=False):
    """Cria o GeoPackage com as camadas padrao. Retorna o objeto aberto."""
    gp = gpkg.GeoPackage.create(path, srs_id=srs_id, overwrite=overwrite, meta={"generator": "VitaCAD"})
    try:
        with gp.transaction():
            for name, gt in STD_LAYERS.items():
                cols = dict(STD_COLUMNS)
                if name == "vc_vertices":
                    cols.update({"parcela_uid": "TEXT", "ordem": "INTEGER"})
                if name == "vc_textos":
                    cols.update({"texto": "TEXT", "altura": "REAL", "rotacao": "REAL"})
                gp.create_layer(name, gt, srs_id, cols)
    except Exception:
        gp.close()
        raise
    return gp


def _fmt_ext(e):
    return "-" if e is None else "[%.3f, %.3f, %.3f, %.3f]" % e


def _split(rest):
    try:
        return shlex.split(rest, posix=(os.name != "nt") or '"' in rest)
    except ValueError:
        return rest.split()


class GpkgCmd:
    def __init__(self, win):
        self.win = win
        self.cm = win.commands

    def log(self, msg):
        self.cm.cli.log(msg)

    def run(self, rest):
        a = _split(rest)
        if not a:
            self.log("Uso: GPKG NEW <arquivo> [epsg] | INFO <arquivo> | CHECK <arquivo> | CRS [epsg]")
            return
        sub, args = a[0].upper(), a[1:]
        fn = getattr(self, "c_" + sub.lower(), None)
        if fn is None:
            self.log("GPKG: subcomando desconhecido: %s" % a[0])
            return
        try:
            fn(args)
        except (gpkg.GeoPackageError, ValueError) as exc:
            self.log("GPKG: %s" % exc)
        except OSError as exc:
            self.log("GPKG: erro de arquivo: %s" % exc)

    def c_new(self, args):
        if not args:
            raise ValueError("faltou o nome do arquivo")
        path = args[0] if args[0].lower().endswith(".gpkg") else args[0] + ".gpkg"
        epsg = -1
        if len(args) > 1:
            try:
                epsg = int(args[1].upper().replace("EPSG:", ""))
            except ValueError:
                raise ValueError("EPSG invalido: %s" % args[1])
        gp = create_project(path, epsg)
        try:
            info = gp.info()
        finally:
            gp.close()
        self.log("GeoPackage criado: %s (%d bytes) | CRS padrao: %s" % (os.path.abspath(path), info["size"],
                                                                       "indefinido (use GPKG NEW arq EPSG para definir)" if epsg == -1 else gpkg_crs.crs_info(epsg)[0]))
        self.log("Camadas: " + ", ".join(ly["table"] for ly in info["layers"]))

    def c_info(self, args):
        if not args:
            raise ValueError("faltou o nome do arquivo")
        with gpkg.GeoPackage.open(args[0], readonly=True) as gp:
            info = gp.info()
        self.log("%s | %d bytes | esquema VitaCAD %s | criado %s" % (info["path"], info["size"], info["meta"].get("schema_version", "-"), info["meta"].get("created", "-")))
        for ly in info["layers"]:
            self.log("  %-14s %-16s%s EPSG %-6s %6d feicao(oes)  extensao %s" % (
                ly["table"], ly["geom_type"], " Z" if ly["z"] else "  ", ly["srs_id"], ly["count"], _fmt_ext(ly["extent"])))
        if not info["layers"]:
            self.log("  (sem camadas de feicoes)")
        self.log("CRS no arquivo: " + ", ".join("%s (%s:%s)" % (c["srs_name"], c["organization"], c["organization_coordsys_id"]) for c in info["crs"]))

    def c_check(self, args):
        if not args:
            raise ValueError("faltou o nome do arquivo")
        with gpkg.GeoPackage.open(args[0], readonly=True) as gp:
            probs = gp.check()
        if not probs:
            self.log("GeoPackage OK: integridade, tabelas padrao e geometrias conferidas.")
        for p in probs:
            self.log("  PROBLEMA: " + p)

    def c_crs(self, args):
        if not args:
            for code, name in gpkg_crs.supported():
                self.log("  %d  %s" % (code, name))
            self.log("Qualquer zona UTM WGS 84 (326xx/327xx) tambem e aceita. Outros EPSG exigem o WKT (cadastro por codigo na 1D).")
            return
        info = gpkg_crs.crs_info(int(args[0].upper().replace("EPSG:", "")))
        if info is None:
            raise ValueError("EPSG desconhecido: %s" % args[0])
        self.log("%s (%s:%s)" % (info[0], info[1], info[2]))
        self.log(info[3])


def install(win):
    try:
        cm = win.commands
        if getattr(cm, "_gpkg_installed", False):
            return
        cm._gpkg_installed = True
        g = win.gpkg_cmd = GpkgCmd(win)
        orig = cm.start

        def start(token):
            parts = (token or "").strip().split(None, 1)
            if parts and parts[0].upper() in ALIASES:
                cm.cancel(silent=True)
                g.run(parts[1] if len(parts) > 1 else "")
                return
            orig(token)
        cm.start = start
    except Exception as exc:                                # noqa: BLE001
        sys.stderr.write(traceback.format_exc())
        print("VitaCAD: GPKG indisponivel:", exc)
