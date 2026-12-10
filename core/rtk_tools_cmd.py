# -*- coding: utf-8 -*-
"""VitaCAD - comandos RTK (Onda 2G-1). Instalado por main.py (mesmo padrao de uid_ui/list_ui/gpkg_generic_cmd).

RTK SETUP <pasta>              informa a pasta do RTKLIB (a que contem convbin/rnx2rtkp) e guarda a configuracao
RTK INFO                       mostra executaveis, versao e formatos suportados pelo seu convbin
RTK FORMATOS                   extensao -> formato e formatos validos
RTK DETECT <arquivo>           identifica o formato de um arquivo de receptor
RTK CONVERT <arquivo> [opcoes] converte para RINEX (UBX/F9P, Unicore/UM982, RTCM3, SBF, NovAtel, RT17...)
Opcoes: fmt=ubx ver=3.04 freq=2 ts=AAAA/MM/DD_hh:mm:ss te=... ti=segundos tr=... dir=pasta excluir=RC hm=marcador ro=opcoes
"""
from __future__ import annotations

import os
import shlex
import sys
import traceback

from core import rtk_tools as R

SUBS = ("SETUP", "INFO", "FORMATOS", "DETECT", "CONVERT")


def _fmt_size(n):
    return "%.1f MB" % (n / 1048576.0) if n >= 1048576 else "%.1f kB" % (n / 1024.0)


def run_cmd(win, sub, args, run=R.default_run):
    log = win.cli.log
    try:
        if sub == "SETUP":
            if not args:
                log("Uso: RTK SETUP <pasta do RTKLIB>")
                return
            folder = " ".join(args).strip('"')
            exes = R.locate(folder)
            miss = [n for n in ("convbin", "rnx2rtkp") if not exes[n]]
            if miss:
                log("RTK: nao achei %s em %s (nem em %s)" % (", ".join(miss), folder, os.path.join(folder, "bin")))
                return
            cfg = R.load_config()
            cfg["bin_dir"] = os.path.dirname(exes["convbin"])
            R.save_config(cfg)
            info = R.probe(exes, run)
            log("RTKLIB configurado: %s" % cfg["bin_dir"])
            log("  versao: %s" % (info["version"] or "(nao informada)"))
            log("  formatos do convbin: %s" % (", ".join(sorted(info["formats"])) or "(nao consegui ler: rode RTK INFO)"))
            for n in ("pos2kml", "crx2rnx"):
                if not exes[n]:
                    log("  nota: %s nao encontrado (opcional)" % n)
            if info["formats"] and "unicore" not in info["formats"]:
                log("  aviso: este convbin nao lista 'unicore' (UM982 precisa de um release que o inclua)")
        elif sub == "INFO":
            cfg = R.load_config()
            if not cfg.get("bin_dir"):
                log("RTKLIB nao configurado: use RTK SETUP <pasta>")
                return
            exes = R.locate(cfg["bin_dir"])
            info = R.probe(exes, run)
            log("pasta: %s" % cfg["bin_dir"])
            for n, p in exes.items():
                log("  %-9s %s" % (n, p or "(nao encontrado)"))
            log("  versao: %s" % (info["version"] or "(nao informada)"))
            for k, v in sorted(info["formats"].items()):
                log("  formato %-8s %s" % (k, v))
        elif sub == "FORMATOS":
            for e, f in R.EXT_FORMAT:
                log("  .%-6s -> %s (%s)" % (e, f, R.LABELS.get(f, f)))
            log("  .NNo/.NNn -> rinex (RINEX 2)   .gz/.zip: descompactados automaticamente")
            log("  formato informado manualmente: fmt=%s" % "|".join(sorted(R.LABELS)))
        elif sub == "DETECT":
            if not args:
                log("Uso: RTK DETECT <arquivo>")
                return
            path = args[0].strip('"')
            cfg = R.load_config()
            fmts = R.probe(R.locate(cfg["bin_dir"]), run)["formats"] if cfg.get("bin_dir") else None
            fmt, how, note = R.detect_format(path, fmts)
            log("%s: %s%s" % (os.path.basename(path), fmt or "formato nao identificado", " (%s)" % how if how else ""))
            if note:
                log("  nota: %s" % note)
        elif sub == "CONVERT":
            if not args:
                log("Uso: RTK CONVERT <arquivo> [opcoes]")
                return
            path = args[0].strip('"')
            opts = R.parse_options(args[1:])
            log("Convertendo %s ..." % os.path.basename(path))
            res = R.convert(path, None, opts, run)
            log("Formato %s (%s). RINEX gerado em %s:" % (res["format"], res["how"], res["out_dir"]))
            for p, n in res["files"]:
                log("  %s  %s" % (os.path.basename(p), _fmt_size(n)))
            for n in res["notes"]:
                log("  nota: %s" % n)
    except (R.RtkError, OSError) as exc:
        log("RTK: %s" % exc)
    except Exception:                                   # noqa: BLE001
        sys.stderr.write(traceback.format_exc())
        log("RTK: erro inesperado (veja o console).")


def install(win, run=R.default_run):
    cm = win.commands
    orig = cm.start

    def start(token, _o=orig):
        text = (token or "").strip()
        try:
            parts = shlex.split(text, posix=False)
        except ValueError:
            parts = text.split()
        if parts and parts[0].upper() == "RTK":
            cm.cancel(silent=True)
            sub = parts[1].upper() if len(parts) > 1 else ""
            if sub in SUBS:
                run_cmd(win, sub, parts[2:], run)
            else:
                win.cli.log("Uso: RTK %s ..." % "|".join(SUBS))
            return
        _o(token)

    cm.start = start
    return True
