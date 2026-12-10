import queue
import sys
import threading
import time

import pytest

from core import rtk_async as A, rtk_tools as T

PY = sys.executable


def _prog(n, start=0, step=1):
    return "\n".join("processing : 2026/07/04 16:56:%02d Q=2" % (start + i * step) for i in range(n))


def run_with(q=None, cancel=None, **kw):
    q = q or queue.Queue()
    return A.make_run(q, cancel or threading.Event(), {}, **kw), q


def test_parse_progress():
    assert A.parse_progress("processing : 2026/07/04 16:56:14 Q=2") == ("2026/07/04 16:56:14", 2)
    assert A.parse_progress("  processing : 2026/07/04 16:56:14 Q=0\n") == ("2026/07/04 16:56:14", 0)
    assert A.parse_progress("error: no nav") is None


def test_streaming_run_filters_progress_and_keeps_messages():
    run, q = run_with(status_every=0.0)
    code = "print('abrindo arquivos'); print(%r); print('fim ok')" % _prog(5)
    rc, text = run([PY, "-c", code], 30)
    assert rc == 0 and text.splitlines() == ["abrindo arquivos", "fim ok"]
    st = []
    while not q.empty():
        st.append(q.get())
    assert len(st) == 5 and all(k == "status" for k, _ in st) and "passada direta" in st[0][1]


def test_streaming_run_returns_exit_code_and_detects_backward_pass():
    run, q = run_with(status_every=0.0)
    code = "print('processing : 2026/07/04 16:56:20 Q=2'); print('processing : 2026/07/04 16:56:10 Q=1'); raise SystemExit(3)"
    rc, text = run([PY, "-c", code], 30)
    assert rc == 3 and text == ""
    msgs = [q.get()[1] for _ in range(q.qsize())]
    assert "passada direta" in msgs[0] and "passada reversa" in msgs[-1] and "Q=1" in msgs[-1]


def test_streaming_run_cancel_and_timeout():
    ev = threading.Event()
    holder = {}
    run = A.make_run(queue.Queue(), ev, holder, status_every=0.0)
    slow = "import time\nfor i in range(300):\n    print('processing : 2026/07/04 16:56:%02d Q=2' % (i % 60), flush=True)\n    time.sleep(0.05)"
    threading.Timer(0.6, ev.set).start()
    t0 = time.time()
    with pytest.raises(T.RtkError, match="cancelado"):
        run([PY, "-c", slow], 60)
    assert time.time() - t0 < 12 and holder["proc"] is None
    run2 = A.make_run(queue.Queue(), threading.Event(), {}, status_every=0.0)
    t0 = time.time()
    with pytest.raises(T.RtkError, match="tempo esgotado"):
        run2([PY, "-c", slow], 0.5)
    assert time.time() - t0 < 12


class Sched:
    def __init__(self):
        self.fns = []

    def __call__(self, ms, fn):
        self.fns.append(fn)


class Cli:
    def __init__(self):
        self.out, self.threads = [], set()

    def log(self, s):
        self.out.append(s)
        self.threads.add(threading.current_thread().name)


class CM:
    def __init__(self):
        self.started = []

    def start(self, t):
        self.started.append(t)

    def cancel(self, silent=False):
        pass


class Win:
    def __init__(self, status=False):
        self.cli, self.commands, self.msgs = Cli(), CM(), []
        if status:
            win = self

            class SB:
                def showMessage(self, m, ms=0):
                    win.msgs.append(m)
            self.statusBar = lambda: SB()


def drain(mgr, sched, timeout=30):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if sched.fns:
            sched.fns.pop(0)()
        elif not mgr.busy and mgr.q.empty():
            return True
        time.sleep(0.01)
    return False


def test_job_runs_in_background_and_logs_only_on_main_thread():
    w, sch = Win(status=True), Sched()
    seen = {}

    def handler(proxy, args, run):
        seen["thread"] = threading.current_thread().name
        proxy.cli.log("inicio %s" % args)
        rc, text = run([PY, "-c", "print('x'); print(%r)" % _prog(3)], 30)
        proxy.cli.log("rc=%d texto=%r" % (rc, text))
    mgr = A.JobManager(w, sch, {"PPK": handler}, log_every=0.0)
    assert mgr.submit("PPK", ["a", "b"]) is True
    assert w.cli.out[0].startswith("[RTK] PPK em segundo plano")
    assert drain(mgr, sch)
    assert seen["thread"] == "vitacad-rtk" and w.cli.threads == {threading.current_thread().name}
    assert w.cli.out[-1] == "[RTK] PPK concluido." and "inicio ['a', 'b']" in w.cli.out and "rc=0 texto='x'" in w.cli.out
    assert any("passada direta" in m for m in w.msgs) and w.msgs[-1] == "RTK PPK concluido"
    assert not mgr.busy


def test_second_job_is_refused_and_cancel_works():
    w, sch = Win(), Sched()

    def handler(proxy, args, run):
        run([PY, "-c", "import time\nfor i in range(300):\n    print('processing : 2026/07/04 16:56:%02d Q=2' % (i % 60), flush=True)\n    time.sleep(0.05)"], 60)
    mgr = A.JobManager(w, sch, {"PPK": handler, "PPP": handler})
    mgr.request_cancel()
    assert w.cli.out[-1] == "RTK: nenhum processamento em andamento."
    assert mgr.submit("PPK", []) is True
    assert mgr.submit("PPP", []) is False and "ja ha um processamento em andamento (PPK)" in w.cli.out[-1]
    time.sleep(0.4)
    t0 = time.time()
    mgr.request_cancel()
    assert drain(mgr, sch) and time.time() - t0 < 15
    assert "[RTK] cancelamento solicitado ..." in w.cli.out and "RTK: processamento cancelado" in w.cli.out and w.cli.out[-1] == "[RTK] PPK concluido."
    assert mgr.submit("PPK", []) is True                         # libera para novo job
    mgr.request_cancel()
    drain(mgr, sch)


def test_errors_in_handler_are_reported_not_raised():
    w, sch = Win(), Sched()

    def bad(proxy, args, run):
        raise T.RtkError("sem convbin")

    def worse(proxy, args, run):
        raise ValueError("bug")
    mgr = A.JobManager(w, sch, {"PPK": bad, "PPP": worse})
    mgr.submit("PPK", [])
    assert drain(mgr, sch) and "RTK: sem convbin" in w.cli.out
    mgr.submit("PPP", [])
    assert drain(mgr, sch) and "RTK: erro inesperado (veja o console)." in w.cli.out


def test_install_routes_commands():
    w, sch = Win(), Sched()
    calls = []
    A.install(w, sch, {"PPK": lambda p, a, r: calls.append(("PPK", a)), "PPP": lambda p, a, r: None, "CONVERT": lambda p, a, r: calls.append(("CONVERT", a)),
                       "LACUNAS": lambda p, a, r: None})
    mgr = w._rtk_jobs
    w.commands.start('RTK PPK "C:\\a b\\r.obs" base.obs modo=estatico')
    assert drain(mgr, sch) and calls == [("PPK", ['"C:\\a b\\r.obs"', "base.obs", "modo=estatico"])]
    w.commands.start("rtk convert x.ubx")
    assert drain(mgr, sch) and calls[-1] == ("CONVERT", ["x.ubx"])
    w.commands.start("RTK CANCELAR")
    assert w.cli.out[-1] == "RTK: nenhum processamento em andamento."
    for passthrough in ("RTK SETUP x", "RTK INFO", "RTK RESUMO a.obs", "GPKG LAYERS obra", "L"):
        w.commands.start(passthrough)
    assert w.commands.started == ["RTK SETUP x", "RTK INFO", "RTK RESUMO a.obs", "GPKG LAYERS obra", "L"]


def _h(content, label):
    return content.ljust(60) + label + "\n"


def _rinex3(path, epochs):
    hdr = _h("     3.04           OBSERVATION DATA    M", "RINEX VERSION / TYPE") + _h("", "END OF HEADER")
    body = ""
    for t in epochs:
        h, rem = divmod(t, 3600)
        m, s = divmod(rem, 60)
        body += "> 2026 07 04 %02d %02d %010.7f  0  1\nG05  1\n" % (16 + h, m, s)
    path.write_text(hdr + body)


def test_gap_diagnostics_detect_bursts_and_gaps(tmp_path):
    ts, t = [], 0.0
    while t < 600:
        for k in range(25):                                    # rajada de 5 s a 5 Hz
            ts.append(t + k * 0.2)
        t += 10.0                                              # e 5 s sem dados
    f = tmp_path / "rover.obs"
    _rinex3(f, ts)
    lines = A.gaps_lines(str(f))
    txt = "\n".join(lines)
    assert "intervalo nominal: 0.20 s (5.00 Hz)" in txt and "lacunas (> 1,5x nominal): 59" in txt and "lacunas de 4 a 8 s: 59" in txt
    assert "recebidas 1500 (" in txt and "maiores lacunas: 5.2 s" in txt
    s = A.gap_stats(A.epoch_times(str(f))[0])
    assert s["nominal"] == 0.2 and s["n"] == 1500 and round(s["ok_pct"]) == 96 and s["hist"][1] == 1440
    ok = tmp_path / "ok.obs"
    _rinex3(ok, [i * 1.0 for i in range(120)])
    t2 = "\n".join(A.gaps_lines(str(ok)))
    assert "lacunas (> 1,5x nominal): 0" in t2 and "maiores lacunas" not in t2
    with pytest.raises(T.RtkError, match="poucas epocas"):
        A.gap_stats([0.0, 1.0])


def test_gap_diagnostics_rinex2(tmp_path):
    f = tmp_path / "base.obs"
    hdr = _h("     2.11           OBSERVATION DATA    G (GPS)", "RINEX VERSION / TYPE") + _h("", "END OF HEADER")
    body = "".join(" 26  7  4 10 12 %2d.0000000  0  1G05\n  1  2\n" % i for i in range(0, 60, 2))
    f.write_text(hdr + body)
    t, base = A.epoch_times(str(f))
    assert len(t) == 30 and t[1] == 2.0 and base.year == 2026 and A.gap_stats(t)["nominal"] == 2.0


def test_default_handlers_wiring_with_real_modules():
    pytest.importorskip("core.rtk_proc_cmd")
    pytest.importorskip("core.rtk_tools_cmd")
    out = []

    class P:
        class cli:
            @staticmethod
            def log(m):
                out.append(m)
    h = A._default_handlers()
    h["PPK"](P, [], None)
    h["CONVERT"](P, [], None)
    h["LACUNAS"](P, [], None)
    assert out == ["Uso: RTK PPK <rover.obs> <base.obs> [opcoes]", "Uso: RTK CONVERT <arquivo> [opcoes]", "Uso: RTK LACUNAS <arquivo RINEX obs>"]
