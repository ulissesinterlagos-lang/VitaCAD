# -*- coding: utf-8 -*-
"""VitaCAD - comando BASEMAP (imagens de fundo: satelite/mapas) na linha de comando.

BASEMAP [AJUDA|STATUS|LISTA|USAR id|ADD id url [xyz|tms|quadkey]|REMOVER id|REDE ON|OFF|LICENCA id|CHAVE id k|
         DATUM nome|FUSO n [N|S]|OFFSET dE dN|CRS|ALT H N|CARREGAR [pixel_m]|CANCELAR|LIMPAR]
Rede DESLIGADA por padrao. Instalado por main.py (aplicar_prompt_basemaps_pdf.py). Logica em core/basemaps.py.
"""
from __future__ import annotations

import os
import sys
import traceback

from PySide6.QtCore import QTimer

from core import basemaps as B

ALIASES = {"BASEMAP", "FUNDO", "SATELITE"}
HELP = [
    "BASEMAP STATUS | LISTA | USAR <id> | ADD <id> <url{z}{x}{y}> [xyz|tms|quadkey] | REMOVER <id>",
    "BASEMAP REDE ON|OFF | LICENCA <id> | CHAVE <id> <chave> | DATUM <SIRGAS2000|SAD69|CORREGO_ALEGRE|WGS84>",
    "BASEMAP FUSO <18-25> | OFFSET <dE> <dN> (ajuste manual, m) | CRS | ALT <H_ortometrica> <N_geoidal>",
    "BASEMAP CARREGAR [pixel_m]  (usa a extensao do desenho; baixa so se REDE ON) | CANCELAR | LIMPAR",
]


def _cfg(win):
    c = getattr(win, "_basemap_cfg", None)
    if c is None:
        c = win._basemap_cfg = B.BasemapConfig()
    return c


def _extent(win):
    m = win.model
    xs0, ys0, xs1, ys1 = [], [], [], []
    for e in list(m.entities.values()):
        try:
            b = m.bbox(e)
        except Exception:                           # noqa: BLE001
            continue
        xs0.append(b[0]); ys0.append(b[1]); xs1.append(b[2]); ys1.append(b[3])
    if not xs0:
        return None
    x0, y0, x1, y1 = min(xs0), min(ys0), max(xs1), max(ys1)
    mx, my = max((x1 - x0) * 0.1, 20.0), max((y1 - y0) * 0.1, 20.0)
    return x0 - mx, y0 - my, x1 + mx, y1 + my


def _build(win, cfg, plan, sid, pixel):
    src = cfg.sources()[sid]
    ext = src.get("ext", "png")
    cache = cfg.cache_for(sid)
    out_dir = os.path.join(os.path.dirname(cfg.path), "rasters")
    out = os.path.join(out_dir, "basemap_%s_z%d_%d.png" % (sid, plan["zoom"], int(abs(hash(plan["bbox"])) % 10**6)))
    info = {"id": sid, "nome": src.get("name"), "atribuicao": src.get("attribution"), "termos": src.get("terms_url")}
    r = B.build_utm_raster(plan["bbox"], cfg.zone, cfg.south, cfg.datum, pixel, plan["zoom"],
                           lambda x, y, z: cache.get(x, y, z, ext), out, tuple(cfg.offset), info)
    if r["tiles_found"] == 0:
        win.cli.log("BASEMAP: nenhum tile no cache para esta area. Ligue BASEMAP REDE ON e repita CARREGAR.")
        return
    xmin, ymax = plan["bbox"][0], plan["bbox"][3]
    msg = win.add_raster(out, pixel, xmin, ymax) if hasattr(win, "add_raster") else "add_raster indisponivel"
    win.cli.log("BASEMAP: %s (tiles %d/%d, zoom %d)" % (msg, r["tiles_found"], r["tiles_planned"], r["zoom"]))
    win.cli.log("BASEMAP: fonte %s - %s" % (src.get("name"), src.get("attribution") or "sem atribuicao"))
    if r["tiles_found"] < r["tiles_planned"]:
        win.cli.log("BASEMAP: aviso - %d tile(s) ausente(s); areas transparentes." % (r["tiles_planned"] - r["tiles_found"]))


def _carregar(win, cfg, arg):
    log = win.cli.log
    try:
        pixel = float(arg[0].replace(",", ".")) if arg else 1.0
    except ValueError:
        log("BASEMAP: pixel invalido.")
        return
    ext = _extent(win)
    if ext is None:
        log("BASEMAP: desenho vazio - desenhe/importe algo para definir a area.")
        return
    sid = cfg.active
    src = cfg.sources()[sid]
    try:
        plan = B.plan_raster(ext, cfg.zone, cfg.south, cfg.datum, pixel, None, tuple(cfg.offset), src.get("max_zoom", 19))
    except ValueError as exc:
        log("BASEMAP: " + str(exc))
        return
    cache = cfg.cache_for(sid)
    e = src.get("ext", "png")
    missing = [t for t in plan["tiles"] if not cache.has(t[0], t[1], t[2], e)]
    log("BASEMAP: zoom %d, %d tiles (%d fora do cache), datum %s fuso %d%s." % (
        plan["zoom"], len(plan["tiles"]), len(missing), cfg.datum, cfg.zone, "S" if cfg.south else "N"))
    if not missing:
        _build(win, cfg, plan, sid, pixel)
        return
    ok, why = cfg.can_download(sid)
    if not ok:
        log("BASEMAP: download nao permitido - " + why)
        if len(missing) < len(plan["tiles"]):
            log("BASEMAP: montando apenas com o cache existente.")
            _build(win, cfg, plan, sid, pixel)
        return
    try:
        job = B.DownloadJob(cfg, sid, plan["tiles"])
    except (PermissionError, ValueError) as exc:
        log("BASEMAP: " + str(exc))
        return
    win._basemap_job = job
    log("BASEMAP: baixando %d tiles em segundo plano (BASEMAP CANCELAR interrompe)..." % job.total)
    job.start()
    timer = QTimer(win)
    timer.setInterval(500)

    def poll():
        if win._basemap_job is not job:
            timer.stop()
            return
        if job.finished:
            timer.stop()
            win._basemap_job = None
            st = job.status()
            log("BASEMAP: download %s (%d/%d, %d falhas)." % ("cancelado" if st["cancelled"] else "concluido",
                                                             st["done"], st["total"], st["failed"]))
            if not st["cancelled"]:
                try:
                    _build(win, cfg, plan, sid, pixel)
                except Exception as exc:            # noqa: BLE001
                    sys.stderr.write(traceback.format_exc())
                    log("BASEMAP: erro ao montar o raster: %s" % exc)

    timer.timeout.connect(poll)
    timer.start()


def run_basemap(win, arg=""):
    cfg, log = _cfg(win), win.cli.log
    parts = (arg or "").split()
    sub = parts[0].upper() if parts else "STATUS"
    rest = parts[1:]
    try:
        if sub in ("AJUDA", "HELP", "?"):
            for h in HELP:
                log(h)
        elif sub == "STATUS":
            log("BASEMAP: fonte=%s | rede=%s | datum=%s | fuso=%d%s | offset=%s | cache=%s" % (
                cfg.active, "ON" if cfg.allow_network else "OFF (BASEMAP REDE ON ou menu SIG e intercambio > Imagens de mapa)", cfg.datum, cfg.zone, "S" if cfg.south else "N",
                cfg.offset, cfg.cache_root))
        elif sub in ("LISTA", "LIST", "FONTES"):
            for k, s in cfg.sources().items():
                flag = " [restrita%s]" % (", licenca OK" if k in cfg.acknowledged else "") if s.get("restricted") else ""
                log("  %s%s - %s%s" % ("*" if k == cfg.active else " ", k, s["name"], flag))
        elif sub in ("USAR", "USE"):
            cfg.set_active(rest[0]); cfg.save(); log("BASEMAP: fonte ativa = " + rest[0])
        elif sub == "ADD":
            sid = cfg.add_source(rest[0], rest[1], scheme=rest[2] if len(rest) > 2 else "xyz")
            cfg.save(); log("BASEMAP: fonte '%s' cadastrada (restrita: confirme a licenca com BASEMAP LICENCA %s)." % (sid, sid))
        elif sub in ("REMOVER", "REMOVE"):
            log("BASEMAP: removida." if cfg.remove_source(rest[0]) else "BASEMAP: fonte propria nao encontrada.")
            cfg.save()
        elif sub in ("REDE", "NET"):
            cfg.allow_network = rest[0].upper() in ("ON", "SIM", "1")
            cfg.save(); log("BASEMAP: rede " + ("LIGADA - respeite os termos de cada provedor." if cfg.allow_network else "desligada."))
        elif sub in ("LICENCA", "LICENSE"):
            cfg.acknowledge(rest[0]); cfg.save()
            log("BASEMAP: licenca de '%s' registrada por voce. Termos: %s" % (rest[0], cfg.sources()[rest[0]].get("terms_url") or "-"))
        elif sub in ("CHAVE", "KEY"):
            cfg.keys[rest[0]] = rest[1]; cfg.save(); log("BASEMAP: chave registrada para " + rest[0])
        elif sub == "DATUM":
            if rest[0].upper() not in B.CRS_BRASIL:
                raise ValueError("datum desconhecido (use " + ", ".join(B.CRS_BRASIL) + ")")
            cfg.datum = rest[0].upper(); cfg.save(); log("BASEMAP: datum = " + cfg.datum)
        elif sub in ("FUSO", "ZONE"):
            cfg.zone = int(rest[0])
            if len(rest) > 1:
                cfg.south = rest[1].upper() != "N"
            cfg.save(); log("BASEMAP: fuso = %d%s" % (cfg.zone, "S" if cfg.south else "N"))
        elif sub == "OFFSET":
            cfg.offset = [float(rest[0].replace(",", ".")), float(rest[1].replace(",", "."))]
            cfg.save(); log("BASEMAP: deslocamento manual E/N = %s m (ajuste de alinhamento visual)." % cfg.offset)
        elif sub == "CRS":
            ep = B.epsg_for(cfg.datum, cfg.zone, cfg.south)
            log("BASEMAP: %s fuso %d%s -> EPSG:%s | geografico EPSG:%s | %s" % (
                cfg.datum, cfg.zone, "S" if cfg.south else "N", ep or "n/d", B.epsg_for(cfg.datum),
                B.CRS_BRASIL[cfg.datum]["note"]))
        elif sub in ("ALT", "ALTITUDE"):
            H, N = float(rest[0].replace(",", ".")), float(rest[1].replace(",", "."))
            log("BASEMAP: h = H + N = %.3f m (N informado por voce; nao presumido)." % B.ortho_to_ellipsoidal(H, N))
        elif sub in ("CARREGAR", "LOAD"):
            _carregar(win, cfg, rest)
        elif sub in ("CANCELAR", "CANCEL"):
            job = getattr(win, "_basemap_job", None)
            if job:
                job.cancel(); log("BASEMAP: cancelando download...")
            else:
                log("BASEMAP: nenhum download em andamento.")
        elif sub == "LIMPAR":
            log("BASEMAP: para limpar, apague a pasta de cache: " + cfg.cache_root)
        else:
            log("BASEMAP: subcomando desconhecido. Use BASEMAP AJUDA.")
    except (IndexError, ValueError, PermissionError) as exc:
        log("BASEMAP: %s" % (exc if not isinstance(exc, IndexError) else "argumentos insuficientes (BASEMAP AJUDA)"))
    except Exception as exc:                        # noqa: BLE001
        sys.stderr.write(traceback.format_exc())
        log("BASEMAP: erro inesperado: %s" % exc)


def install(win):
    cm = win.commands
    if getattr(cm, "_basemap_wrapped", False):
        return
    orig_start = cm.start

    def start(token, _o=orig_start):
        parts = (token or "").strip().split(None, 1)
        if parts and parts[0].upper() in ALIASES:
            run_basemap(win, parts[1] if len(parts) > 1 else "")
            return
        _o(token)

    cm.start = start
    cm._basemap_wrapped = True
    win.run_basemap = lambda arg="": run_basemap(win, arg)
    win._basemap_job = None
