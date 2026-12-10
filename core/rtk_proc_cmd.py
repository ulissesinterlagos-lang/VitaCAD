# -*- coding: utf-8 -*-
"""VitaCAD - comandos RTK da Onda 2G-2 (PPK/PPP e diagnosticos). Instalado por main.py, depois do rtk_tools_cmd (2G-1).

RTK PPK <rover.obs> <base.obs> [opcoes]   PPK com o rnx2rtkp usando o seu .conf como modelo
RTK PPP <rover.obs> [opcoes]              PPP (orbitas/relogios precisos em prod=<pasta>)
RTK RESUMO <arquivo RINEX obs>            receptor, antena, epocas, sinais (para colar em conversa)
RTK POSSTATS <arquivo.pos>                qualidade, ratio, sigmas e dispersao de um resultado
RTK MODELOS                               .conf da pasta do RTKLIB, com modo/frequencia/sistemas
RTK CONF <modelo.conf>                    parametros principais e caminhos que nao existem
Opcoes: modelo= modo=cinematico|estatico|estatico-inicial|fixo|ppp-cin|ppp-est|ppp-fixo base=lat,lon,h basexyz=x,y,z hbase= hrover=
        el= sys=GREC freq=l1+l2 atx= bia= nav=a;b prod=<pasta> sateph= iono= trop= ts= te= ti= dir= nome= stat=on
"""
from __future__ import annotations

import os
import shlex
import sys
import traceback

from core import rtk_tools as T, rtk_proc as P

SUBS = ("PPK", "PPP", "RESUMO", "POSSTATS", "MODELOS", "CONF")


def run_cmd(win, sub, args, run=T.default_run):
    log = win.cli.log
    try:
        cfg = T.load_config()
        if sub in ("PPK", "PPP"):
            plain = [a.strip('"') for a in args if "=" not in a]
            rest = [a for a in args if "=" in a]
            need = 2 if sub == "PPK" else 1
            if len(plain) < need:
                log("Uso: RTK PPK <rover.obs> <base.obs> [opcoes]" if sub == "PPK" else "Uso: RTK PPP <rover.obs> [opcoes]")
                return
            plan = P.plan_run(sub, plain[0], plain[1] if sub == "PPK" else None, cfg, P.parse_options(rest))
            log("%s %s: modelo %s" % (sub, plan["modo"], os.path.basename(plan["model"])))
            for w in plan["warns"]:
                log("  aviso: %s" % w)
            for n in plan["notes"]:
                log("  nota: %s" % n)
            log("Processando em segundo plano (RTK CANCELAR interrompe) ...")
            res = P.execute(plan, run)
            log("Resultado: %s" % plan["pos_path"])
            for ln in P.stats_lines(res["stats"]):
                log("  " + ln)
            log("  configuracao usada: %s | registro: %s" % (os.path.basename(plan["conf_path"]), os.path.basename(plan["log_path"])))
        elif sub == "RESUMO":
            if not args:
                log("Uso: RTK RESUMO <arquivo RINEX obs>")
                return
            for ln in P.summary_lines(args[0].strip('"')):
                log(ln)
        elif sub == "POSSTATS":
            if not args:
                log("Uso: RTK POSSTATS <arquivo.pos>")
                return
            for ln in P.stats_lines(P.pos_stats(args[0].strip('"'))):
                log(ln)
        elif sub == "MODELOS":
            if not cfg.get("bin_dir"):
                log("RTKLIB nao configurado: use RTK SETUP <pasta>")
                return
            rows = P.list_models(cfg["bin_dir"])
            if not rows:
                log("Nenhum .conf em %s" % cfg["bin_dir"])
            for r in rows:
                log("  %-26s modo=%s freq=%s navsys=%s sateph=%s" % r)
        elif sub == "CONF":
            if not args:
                log("Uso: RTK CONF <modelo.conf>")
                return
            name = args[0].strip('"')
            path = name if os.path.isfile(name) else os.path.join(cfg.get("bin_dir", ""), name)
            if not os.path.isfile(path):
                log("RTK: modelo nao encontrado: %s" % name)
                return
            with open(path, encoding="utf-8", errors="replace") as fh:
                rows, warns = P.summarize_conf(fh.read())
            for r in rows:
                log("  " + r)
            for w in warns:
                log("  aviso: %s" % w)
    except (T.RtkError, OSError) as exc:
        log("RTK: %s" % exc)
    except Exception:                                   # noqa: BLE001
        sys.stderr.write(traceback.format_exc())
        log("RTK: erro inesperado (veja o console).")


def install(win, run=T.default_run):
    cm = win.commands
    orig = cm.start

    def start(token, _o=orig):
        text = (token or "").strip()
        try:
            parts = shlex.split(text, posix=False)
        except ValueError:
            parts = text.split()
        if len(parts) > 1 and parts[0].upper() == "RTK" and parts[1].upper() in SUBS:
            cm.cancel(silent=True)
            run_cmd(win, parts[1].upper(), parts[2:], run)
            return
        _o(token)

    cm.start = start
    return True
