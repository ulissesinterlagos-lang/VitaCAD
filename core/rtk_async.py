# -*- coding: utf-8 -*-
"""VitaCAD - RTK 2G-2b: processamento em SEGUNDO PLANO (a interface nao trava) + diagnostico de lacunas.

RTK PPK / RTK PPP / RTK CONVERT passam a rodar numa thread: o rnx2rtkp/convbin e lido em fluxo, o progresso aparece na barra de status
e o resultado e escrito na linha de comando quando termina. RTK CANCELAR interrompe. Os modulos de calculo (rtk_tools, rtk_proc) nao mudam:
recebem uma funcao `run` que le a saida em fluxo e descarta as milhares de linhas 'processing :' (o .log.txt fica pequeno).
RTK LACUNAS <rinex>  mostra a regularidade das epocas (lacunas, intervalo nominal), util para achar perda de dados do receptor.
Redundancia de seguranca: so a thread de trabalho toca nos arquivos/processos; a linha de comando so e escrita pela thread principal.
"""
from __future__ import annotations

import datetime as dt
import os
import queue
import re
import shlex
import subprocess
import sys
import threading
import time
import traceback
from collections import deque

from core import rtk_tools as T

NO_WINDOW = 0x08000000
ASYNC_SUBS = ("PPK", "PPP", "CONVERT", "LACUNAS", "DEDUP")
_PROG = re.compile(r"^processing\s*:\s*(\d{4}/\d\d/\d\d \d\d:\d\d:\d\d)\s+Q=(\d)")


def parse_progress(line):
    m = _PROG.match(line.strip())
    return (m.group(1), int(m.group(2))) if m else None


def make_run(q, cancel, holder, status_every=1.0):
    """Cria run(argv, timeout) que le o programa em fluxo. Levanta RtkError se cancelado ou se estourar o tempo."""
    def run(argv, timeout=900):
        kw = {"creationflags": NO_WINDOW} if os.name == "nt" else {}
        p = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", bufsize=1, **kw)
        holder["proc"] = p
        keep, prev, rev, last, n = deque(maxlen=300), None, False, 0.0, 0
        t_end = time.time() + timeout
        why = None
        try:
            for line in p.stdout:
                if cancel.is_set():
                    why = "cancelado"
                    break
                if time.time() > t_end:
                    why = "tempo esgotado"
                    break
                pr = parse_progress(line)
                if pr:
                    n += 1
                    if prev and pr[0] < prev[0]:
                        rev = True
                    prev = pr
                    now = time.time()
                    if now - last >= status_every:
                        last = now
                        q.put(("status", "RTK %s: %s (Q=%d)" % ("passada reversa" if rev else "passada direta", pr[0], pr[1])))
                elif line.strip():
                    keep.append(line.rstrip())
            if cancel.is_set():
                why = why or "cancelado"            # o processo pode ter sido encerrado por RTK CANCELAR antes do proximo laco
        finally:
            if why and p.poll() is None:
                p.terminate()
            try:
                rc = p.wait(timeout=15)
            except subprocess.TimeoutExpired:
                p.kill()
                rc = p.wait()
            holder["proc"] = None
        if why:
            raise T.RtkError("processamento %s" % why)
        return rc, "\n".join(keep)
    return run


class _Cli:
    def __init__(self, q):
        self._q = q

    def log(self, msg):
        self._q.put(("log", str(msg)))


class _Proxy:
    def __init__(self, q):
        self.cli = _Cli(q)


def _qt_scheduler(ms, fn):
    from PySide6.QtCore import QTimer
    QTimer.singleShot(ms, fn)


def _default_handlers():
    def convert(proxy, args, run):
        from core import rtk_tools_cmd as M
        M.run_cmd(proxy, "CONVERT", args, run)

    def proc(sub):
        def h(proxy, args, run):
            from core import rtk_proc_cmd as M
            try:                                    # Fase B: remove registros repetidos do RINEX (dedup=off desliga)
                from core import rtk_dedup as DD
                args = DD.preprocess_args(sub, args, proxy.cli.log)
            except Exception as exc:                # noqa: BLE001
                proxy.cli.log("dedup indisponivel (%s); usando os arquivos originais." % exc)
            M.run_cmd(proxy, sub, args, run)
        return h

    def gaps(proxy, args, run):
        if not args:
            proxy.cli.log("Uso: RTK LACUNAS <arquivo RINEX obs>")
            return
        for ln in gaps_lines(args[0].strip('"')):
            proxy.cli.log(ln)
    def dedup(proxy, args, run):
        from core import rtk_dedup as DD
        if not args:
            proxy.cli.log("Uso: RTK DEDUP <arquivo RINEX obs> [saida.obs]")
            return
        for ln in DD.dedup_command(args[0].strip('"'), args[1].strip('"') if len(args) > 1 else None):
            proxy.cli.log(ln)
    return {"CONVERT": convert, "PPK": proc("PPK"), "PPP": proc("PPP"), "LACUNAS": gaps, "DEDUP": dedup}


class JobManager:
    def __init__(self, win, scheduler=None, handlers=None, interval_ms=100, log_every=15.0):
        self.win, self.q = win, queue.Queue()
        self.sched = scheduler or _qt_scheduler
        self.handlers = handlers or _default_handlers()
        self.interval, self.log_every = interval_ms, log_every
        self.cancel_ev, self.holder, self.thread, self.label = threading.Event(), {}, None, ""
        self._last_log, self._last_status = 0.0, ""

    @property
    def busy(self):
        return self.thread is not None and self.thread.is_alive()

    def submit(self, sub, args):
        if self.busy:
            self.win.cli.log("RTK: ja ha um processamento em andamento (%s). Use RTK CANCELAR para interromper." % self.label)
            return False
        self.cancel_ev.clear()
        self.holder = {}
        self.label = sub
        run = make_run(self.q, self.cancel_ev, self.holder)
        proxy = _Proxy(self.q)
        handler = self.handlers[sub]

        def work():
            try:
                handler(proxy, args, run)
            except T.RtkError as exc:
                proxy.cli.log("RTK: %s" % exc)
            except Exception:                                   # noqa: BLE001
                sys.stderr.write(traceback.format_exc())
                proxy.cli.log("RTK: erro inesperado (veja o console).")
            finally:
                self.q.put(("done", sub))
        self.thread = threading.Thread(target=work, name="vitacad-rtk", daemon=True)
        self.thread.start()
        self.win.cli.log("[RTK] %s em segundo plano; a interface continua livre. RTK CANCELAR interrompe." % sub)
        self._schedule()
        return True

    def request_cancel(self):
        if not self.busy:
            self.win.cli.log("RTK: nenhum processamento em andamento.")
            return
        self.cancel_ev.set()
        p = self.holder.get("proc")
        try:
            if p is not None and p.poll() is None:
                p.terminate()
        except Exception:                                       # noqa: BLE001
            pass
        self.win.cli.log("[RTK] cancelamento solicitado ...")

    def _status(self, text):
        sb = getattr(self.win, "statusBar", None)
        try:
            if callable(sb):
                sb().showMessage(text, 4000)
        except Exception:                                       # noqa: BLE001
            pass

    def _schedule(self):
        self.sched(self.interval, self.pump)

    def pump(self):
        """Roda na thread principal: escreve na linha de comando o que a thread de trabalho enfileirou."""
        while True:
            try:
                kind, payload = self.q.get_nowait()
            except queue.Empty:
                break
            if kind == "log":
                self.win.cli.log(payload)
            elif kind == "status":
                self._last_status = payload
                self._status(payload)
                now = time.time()
                if now - self._last_log >= self.log_every:
                    self._last_log = now
                    self.win.cli.log("  %s" % payload)
            elif kind == "done":
                self._status("RTK %s concluido" % payload)
                self.win.cli.log("[RTK] %s concluido." % payload)
        if self.busy or not self.q.empty():
            self._schedule()


# ------------------------------------------------------------------ lacunas
def epoch_times(path):
    """Segundos de cada epoca (a partir da primeira) de um RINEX de observacao 2 ou 3."""
    out, ver, base = [], 0.0, None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for ln in fh:
            lab = ln[60:].strip() if len(ln) > 60 else ""
            if lab == "RINEX VERSION / TYPE":
                ver = float(ln[:9])
            if lab == "END OF HEADER":
                break
        for ln in fh:
            try:
                if ver >= 3:
                    if not ln.startswith(">"):
                        continue
                    p = ln[1:].split()
                    y, mo, d, h, mi, s, flag = int(p[0]), int(p[1]), int(p[2]), int(p[3]), int(p[4]), float(p[5]), int(p[6])
                else:
                    m = re.match(r"^ (\d\d) ([ \d]\d) ([ \d]\d) ([ \d]\d) ([ \d]\d)\s+(\d+\.\d*)\s+(\d)", ln)
                    if not m:
                        continue
                    y = int(m.group(1))
                    y += 2000 if y < 80 else 1900
                    mo, d, h, mi, s, flag = int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5)), float(m.group(6)), int(m.group(7))
            except (ValueError, IndexError):
                continue
            if flag >= 2:
                continue
            t = dt.datetime(y, mo, d, h, mi) + dt.timedelta(seconds=s)
            base = base or t
            out.append((t - base).total_seconds())
    return out, base


def gap_stats(times):
    if len(times) < 3:
        raise T.RtkError("poucas epocas para analisar (%d)" % len(times))
    d = [b - a for a, b in zip(times, times[1:]) if b > a]
    short = [round(x, 2) for x in d if x <= 60]
    nominal = max(set(short), key=short.count) if short else 1.0
    gaps = [(times[i], d[i]) for i in range(len(d)) if d[i] > 1.5 * nominal]
    edges = (0.15, 0.3, 0.6, 1.2, 2.5, 5, 10)
    hist = [0] * (len(edges) + 1)
    for x in d:
        k = 0
        while k < len(edges) and x >= edges[k]:
            k += 1
        hist[k] += 1
    span = times[-1] - times[0]
    return {"n": len(times), "span": span, "nominal": nominal, "rate": len(times) / span if span else 0.0,
            "ok_pct": 100.0 * sum(1 for x in d if abs(x - nominal) <= 0.2 * nominal) / len(d),
            "gaps": gaps, "lost": sum(g - nominal for _t, g in gaps), "hist": hist, "edges": edges,
            "expected": span / nominal + 1}


def gaps_lines(path):
    times, base = epoch_times(path)
    s = gap_stats(times)
    out = ["%s: %d epocas em %.0f s (%.2f h) a partir de %s" % (os.path.basename(path), s["n"], s["span"], s["span"] / 3600.0,
                                                               base.strftime("%Y/%m/%d %H:%M:%S.%f")[:-3]),
           "intervalo nominal: %.2f s (%.2f Hz) | esperadas ~%.0f epocas, recebidas %d (%.1f%%)" % (
               s["nominal"], 1.0 / s["nominal"], s["expected"], s["n"], 100.0 * s["n"] / s["expected"]),
           "intervalos regulares (+-20%%): %.1f%% | lacunas (> 1,5x nominal): %d | tempo perdido: %.0f s (%.1f%% do periodo)" % (
               s["ok_pct"], len(s["gaps"]), s["lost"], 100.0 * s["lost"] / s["span"] if s["span"] else 0.0)]
    labels = ["<0.15", "0.15-0.3", "0.3-0.6", "0.6-1.2", "1.2-2.5", "2.5-5", "5-10", ">=10"]
    out.append("histograma dos intervalos (s): " + "  ".join("%s:%d" % (a, b) for a, b in zip(labels, s["hist"]) if b))
    if s["gaps"]:
        big = sorted(s["gaps"], key=lambda g: -g[1])[:5]
        out.append("maiores lacunas: " + "; ".join("%.1f s em +%.0f s" % (g, t) for t, g in big))
        out.append("lacunas de 4 a 8 s: %d" % sum(1 for _t, g in s["gaps"] if 4 <= g <= 8))
    return out


def install(win, scheduler=None, handlers=None):
    cm = win.commands
    orig = cm.start
    mgr = JobManager(win, scheduler, handlers)
    win._rtk_jobs = mgr

    def start(token, _o=orig):
        text = (token or "").strip()
        try:
            parts = shlex.split(text, posix=False)
        except ValueError:
            parts = text.split()
        if len(parts) > 1 and parts[0].upper() == "RTK":
            sub = parts[1].upper()
            if sub in ASYNC_SUBS:
                cm.cancel(silent=True)
                mgr.submit(sub, parts[2:])
                return
            if sub in ("CANCELAR", "CANCEL"):
                cm.cancel(silent=True)
                mgr.request_cancel()
                return
        _o(token)

    cm.start = start
    return True
