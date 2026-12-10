# -*- coding: utf-8 -*-
"""VitaCAD - comandos GPKG da Onda 1E (camadas genericas) e PTINFO. Instalado por main.py (padrao de uid_ui/list_ui).

GPKG LAYERS <arq>                         lista camadas, colunas e mapeamento sugerido
GPKG GPREVIA <arq> [tabela] [opcoes]      mostra o que seria importado (nada e alterado)
GPKG GIMPORT <arq> [tabela] [opcoes]      importa (UNDO desfaz)
GPKG GEXPORT <arq> [tabela]               grava os pontos topograficos (com atributos) numa tabela
PTINFO [nome]                             dados e atributos extras de um ponto topografico
Opcoes: nome=col z=col codigo=col desc=col attrs=a,b|auto|- layer=CAMADA_CAD modo=atualizar|pular|novo prefixo=TXT tipo=pontos|linhas|poligonos
"""
from __future__ import annotations

import os
import shlex
import sys
import traceback

from core import gpkg, gpkg_generic as G

SUBS = {"LAYERS": "LAYERS", "CAMADAS": "LAYERS", "GPREVIA": "GPREVIA", "GIMPORT": "GIMPORT", "GEXPORT": "GEXPORT"}


def _path(arg):
    p = str(arg).strip().strip('"')
    return p if os.path.splitext(p)[1] else p + ".gpkg"


def _logs(win, lines):
    for ln in lines:
        win.cli.log(ln)


def _refresh(win):
    fn = getattr(win, "_after_model_change", None)
    try:
        if callable(fn):
            fn()
            return
    except Exception:                                   # noqa: BLE001
        sys.stderr.write(traceback.format_exc())
    try:
        win.adapter.sync()
    except Exception:                                   # noqa: BLE001
        try:
            win.adapter.rebuild()
        except Exception:                               # noqa: BLE001
            pass


def _pick_table(gp, args):
    """Primeiro argumento sem '=' e a tabela; se faltar, usa a unica camada fora do padrao."""
    rest = [a for a in args if "=" in a]
    plain = [a for a in args if "=" not in a]
    if plain:
        return plain[0], rest
    cand = [ly["table"] for ly in gp.layers() if not ly["table"].startswith("vc_")]
    if len(cand) == 1:
        return cand[0], rest
    raise G.GenericError("informe a tabela (GPKG LAYERS lista: %s)" % (", ".join(ly["table"] for ly in gp.layers()) or "nenhuma"))


def run(win, sub, args):
    log = win.cli.log
    if not args:
        log("Uso: GPKG %s <arquivo> %s" % (sub, "" if sub == "LAYERS" else "[tabela] [opcoes]" if sub != "GEXPORT" else "[tabela]"))
        return
    path = _path(args[0])
    try:
        gp = gpkg.GeoPackage.open(path)
    except gpkg.GeoPackageError as exc:
        log("GPKG: %s" % exc)
        return
    try:
        if sub == "LAYERS":
            log("%s" % path)
            _logs(win, G.layer_lines(gp))
        elif sub in ("GPREVIA", "GIMPORT"):
            table, rest = _pick_table(gp, args[1:])
            cols = gp.columns(next((ly["table"] for ly in gp.layers() if ly["table"].lower() == table.lower()), table))
            opts = G.parse_options(rest, cols)
            plan, rep = G.plan_layer(win.model, gp, table, opts, path)
            if sub == "GPREVIA":
                n = sum(1 for it in plan["items"] if it["action"] in ("new", "update"))
                log("PREVIA de %s: %d item(ns) a aplicar (nada sera alterado)" % (os.path.basename(path), n))
                _logs(win, rep.lines())
                return
            n = sum(1 for it in plan["items"] if it["action"] in ("new", "update"))
            if n == 0:
                log("Nada a importar de %s/%s." % (os.path.basename(path), plan["table"]))
                _logs(win, rep.lines())
                return
            try:
                win.commands.push_undo()
            except Exception:                           # noqa: BLE001
                pass
            res = G.apply_plan(win.model, plan)
            _refresh(win)
            log("Importado de %s: %d criado(s), %d atualizado(s). Use UNDO para desfazer." % (
                os.path.basename(path), res["created"], res["updated"]))
            _logs(win, rep.lines())
        elif sub == "GEXPORT":
            table = args[1] if len(args) > 1 and "=" not in args[1] else G.EXPORT_TABLE
            rep, colmap = G.export_points(win.model, gp, table)
            log("Pontos gravados em %s/%s" % (os.path.basename(path), table))
            _logs(win, rep.lines())
    except (G.GenericError, gpkg.GeoPackageError) as exc:
        log("GPKG: %s" % exc)
    except Exception:                                   # noqa: BLE001
        sys.stderr.write(traceback.format_exc())
        log("GPKG: erro inesperado (veja o console).")
    finally:
        gp.close()


def ptinfo(win, arg):
    log = win.cli.log
    pts = getattr(win.model, "survey_points", None)
    if pts is None:
        log("PTINFO: este modelo nao tem pontos topograficos.")
        return
    if not arg:
        keys = sorted({k for p in pts.values() for k in (getattr(p, "attrs", None) or {})})
        log("%d ponto(s) topografico(s). Atributos extras: %s. Use PTINFO <nome>." % (len(pts), ", ".join(keys) or "nenhum"))
        return
    nm = arg.strip()
    p = pts.get(nm) or next((v for k, v in pts.items() if k.upper() == nm.upper()), None)
    if p is None:
        log("PTINFO: ponto '%s' nao encontrado." % nm)
        return
    log("%s  E=%.4f  N=%.4f  Z=%.4f  codigo=%s  desc=%s" % (p.name, p.x, p.y, p.z, p.code or "-", p.desc or "-"))
    at = getattr(p, "attrs", None) or {}
    for k in sorted(at):
        log("   %s = %s" % (k, at[k]))
    if not at:
        log("   (sem atributos extras)")


def install(win):
    cm = win.commands
    orig = cm.start

    def start(token, _o=orig):
        text = (token or "").strip()
        try:
            parts = shlex.split(text, posix=False)       # aceita "caminho com espaco" entre aspas
        except ValueError:
            parts = text.split()
        up = parts[0].upper() if parts else ""
        if up == "GPKG" and len(parts) > 1 and parts[1].upper() in SUBS:
            cm.cancel(silent=True)
            run(win, SUBS[parts[1].upper()], parts[2:])
            return
        if up == "PTINFO":
            cm.cancel(silent=True)
            ptinfo(win, " ".join(parts[1:]))
            return
        _o(token)

    cm.start = start
    return True
