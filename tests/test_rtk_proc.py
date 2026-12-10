import gzip
import math
import os

import pytest

from core import rtk_proc as P, rtk_proc_cmd as C, rtk_tools as T

PPK_CONF = """# rtkpost options (2023/07/29 20:37:05, v.demo5 b34h)

pos1-posmode       =kinematic  # (0:single,1:dgps,2:kinematic,3:static,4:static-start,5:movingbase,6:fixed,7:ppp-kine,8:ppp-static,9:ppp-fixed)
pos1-frequency     =l1+l2      # (1:l1,2:l1+l2,3:l1+l2+l5,4:l1+l2+l5+l6)
pos1-soltype       =combined   # (0:forward,1:backward,2:combined,3:combined-nophasereset)
pos1-elmask        =15         # (deg)
pos1-ionoopt       =brdc       # (0:off,1:brdc,2:sbas,3:dual-freq,4:est-stec,5:ionex-tec,6:qzs-brdc)
pos1-tropopt       =saas       # (0:off,1:saas,2:sbas,3:est-ztd,4:est-ztdgrad)
pos1-sateph        =brdc       # (0:brdc,1:precise,2:brdc+sbas,3:brdc+ssrapc,4:brdc+ssrcom)
pos1-navsys        =45         # (1:gps+2:sbas+4:glo+8:gal+16:qzs+32:bds+64:navic)
pos2-armode        =fix-and-hold # (0:off,1:continuous,2:instantaneous,3:fix-and-hold)
out-solformat      =llh        # (0:llh,1:xyz,2:enu,3:nmea)
out-timeform       =hms        # (0:tow,1:hms)
out-height         =ellipsoidal # (0:ellipsoidal,1:geodetic)
out-outstat        =residual   # (0:off,1:state,2:residual)
ant1-postype       =llh        # (0:llh,1:xyz,2:single,3:posfile,4:rinexhead,5:rtcm,6:raw)
ant1-pos3          =-6335367.6285 # (m|m)
ant2-postype       =rinexhead  # (0:llh,1:xyz,2:single,3:posfile,4:rinexhead,5:rtcm,6:raw)
ant2-pos1          =0          # (deg|m)
ant2-pos3          =0          # (m|m)
ant2-antdelu       =0          # (m)
file-satantfile    =
file-dcbfile       =
file-tracefile     =
"""
PPP_CONF = PPK_CONF.replace("=kinematic ", "=ppp-kine   ").replace("pos1-sateph        =brdc  ", "pos1-sateph        =precise").replace(
    "pos1-ionoopt       =brdc  ", "pos1-ionoopt       =dual-freq").replace(
    "file-satantfile    =", "file-satantfile    =C:\\gps\\rtklib\\bins\\demo5_b33f\\igs14.atx").replace(
    "file-dcbfile       =", "file-dcbfile       =C:\\gps\\data\\ublox\\ppp_f9p_1224\\*.DCB")

POS = """% program   : RTKPOST ver.demo5 b34h
% obs start : 2026/12/04 10:00:00.0 GPST (week2397 viewing)
%  GPST                  latitude(deg) longitude(deg)  height(m)   Q  ns   sdn(m)   sde(m)   sdu(m)  sdne(m)  sdeu(m)  sdun(m) age(s)  ratio
2026/12/04 10:00:00.000   -23.550000000  -46.630000000   760.1000   1  12   0.0050   0.0040   0.0100  0.0001  0.0002  0.0003   1.20    999.9
2026/12/04 10:00:01.000   -23.550000000  -46.630000000   760.1020   1  12   0.0050   0.0040   0.0100  0.0001  0.0002  0.0003   1.20    500.0
2026/12/04 10:00:02.000   -23.550000000  -46.630000000   760.0980   1  11   0.0050   0.0040   0.0100  0.0001  0.0002  0.0003   1.20     80.0
2026/12/04 10:00:03.000   -23.550010000  -46.630010000   760.5000   2  10   0.2000   0.1500   0.4000  0.0001  0.0002  0.0003   2.00      1.5
"""


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setenv("VITACAD_RTK_CONFIG", str(tmp_path / "cfg.json"))
    b = tmp_path / "GNSS"
    b.mkdir()
    for n in ("convbin", "rnx2rtkp"):
        (b / (n + (".exe" if os.name == "nt" else ""))).write_text("")
    (b / "f9p_ppk.conf").write_text(PPK_CONF)
    (b / "f9p_ppp_kin.conf").write_text(PPP_CONF)
    (b / "m8t_ppk.conf").write_text(PPK_CONF)
    (b / "igs20_2353.atx").write_text("atx")
    d = tmp_path / "campo"
    d.mkdir()
    for n in ("rover.obs", "base.obs", "rover.nav", "base.nav"):
        (d / n).write_text("x")
    calls = []

    def fake(argv, timeout=None):
        calls.append(list(argv))
        out = argv[argv.index("-o") + 1]
        if "SEM_SOLUCAO" in " ".join(argv):
            return 1, "error: no obs data\nfatal"
        with open(out, "w") as fh:
            fh.write(POS)
        return 0, "processing ... done"
    return {"bin": str(b), "dir": d, "cfg": {"bin_dir": str(b)}, "run": fake, "calls": calls, "tmp": tmp_path}


def test_conf_parse_set_render_roundtrip():
    lines = P.parse_conf(PPK_CONF)
    d = P.conf_dict(lines)
    assert d["pos1-posmode"] == "kinematic" and d["pos2-armode"] == "fix-and-hold" and d["ant1-pos3"] == "-6335367.6285" and d["file-satantfile"] == ""
    new = P.set_conf(lines, {"pos1-posmode": "static", "novo-parametro": 5})
    txt = P.render_conf(new)
    assert "pos1-posmode       =static" in txt and "(0:single,1:dgps" in txt and "novo-parametro" in txt and txt.startswith("# rtkpost options")
    assert P.conf_dict(P.parse_conf(txt))["pos1-posmode"] == "static" and P.conf_dict(P.parse_conf(P.render_conf(lines))) == d


def test_summarize_conf_flags_missing_paths(tmp_path):
    rows, warns = P.summarize_conf(PPP_CONF)
    assert "pos1-posmode = ppp-kine" in rows and "pos1-sateph = precise" in rows
    assert len(warns) == 2 and "file-satantfile" in warns[0] and "igs14.atx" in warns[0] and "file-dcbfile" in warns[1]
    f = tmp_path / "a.atx"
    f.write_text("x")
    assert P.summarize_conf("file-satantfile =%s\n" % f)[1] == []


def test_navsys_and_options():
    assert P.navsys_value("GREC") == 1 + 4 + 8 + 32 and P.navsys_value("g,e") == 9
    with pytest.raises(P.T.RtkError, match="G R E C J S I"):
        P.navsys_value("GX")
    o = P.parse_options(["modo=ESTATICO", "base=-23.55,-46.63,760.12", "basexyz=1,2,3", "hbase=1.5", "el=12", "sys=GRE", "freq=L1+L2",
                         "ts=2026/12/04_10:00:00", "stat=on", "nav=a;b"])
    assert o["modo"] == "estatico" and o["base"] == (-23.55, -46.63, 760.12) and o["basexyz"] == (1.0, 2.0, 3.0) and o["hbase"] == 1.5
    assert o["freq"] == "l1+l2" and o["stat"] is True and o["ts"] == "2026/12/04 10:00:00"
    for bad, frag in ((["x"], "chave=valor"), (["foo=1"], "desconhecida"), (["modo=x"], "modo invalido"), (["modo=fixo"], "modo invalido"), (["base=1,2"], "3 valores"),
                      (["base=95,0,0"], "fora da faixa"), (["base=a,b,c"], "numeros"), (["freq=l9"], "freq invalida"), (["el=x"], "numero"),
                      (["ts=ontem"], "AAAA"), (["ti=x"], "numero")):
        with pytest.raises(P.T.RtkError, match=frag):
            P.parse_options(bad)


def test_plan_ppk_overrides_and_defaults(env):
    r, b = str(env["dir"] / "rover.obs"), str(env["dir"] / "base.obs")
    o = P.parse_options(["modo=estatico", "base=-23.5,-46.6,750.25", "hbase=1.234", "el=12", "sys=GREC", "ti=5", "ts=2026/12/04_10:00:00"])
    pl = P.plan_run("PPK", r, b, env["cfg"], o)
    d = P.conf_dict(P.parse_conf(pl["conf_text"]))
    assert os.path.basename(pl["model"]) == "f9p_ppk.conf" and pl["modo"] == "estatico"
    assert (d["pos1-posmode"], d["pos1-elmask"], d["pos1-navsys"]) == ("static", "12.0", "45")
    assert (d["ant2-postype"], d["ant2-pos1"], d["ant2-pos2"], d["ant2-pos3"], d["ant2-antdelu"]) == ("llh", "-23.5", "-46.6", "750.25", "1.234")
    assert (d["out-solformat"], d["out-height"], d["out-outstat"], d["out-timeform"]) == ("llh", "ellipsoidal", "off", "hms")
    assert d["file-satantfile"].endswith("igs20_2353.atx") and not pl["warns"]
    a = pl["argv"]
    assert a[1] == "-k" and a[3] == "-o" and a[a.index("-ts") + 1:a.index("-ts") + 3] == ["2026/12/04", "10:00:00"] and a[a.index("-ti") + 1] == "5"
    assert a[-4:] == [r, b, str(env["dir"] / "rover.nav"), str(env["dir"] / "base.nav")]
    assert pl["pos_path"].endswith("rover_estatico.pos")
    pl2 = P.plan_run("PPK", r, b, env["cfg"], {})
    assert any("cabecalho do RINEX" in w for w in pl2["warns"]) and P.conf_dict(P.parse_conf(pl2["conf_text"]))["ant2-postype"] == "rinexhead"
    pl3 = P.plan_run("PPK", r, b, env["cfg"], {"basexyz": (1.0, 2.0, 3.0), "stat": True, "modelo": "m8t_ppk.conf"})
    d3 = P.conf_dict(P.parse_conf(pl3["conf_text"]))
    assert d3["ant2-postype"] == "xyz" and d3["out-outstat"] == "residual" and os.path.basename(pl3["model"]) == "m8t_ppk.conf"


def test_plan_ppk_errors(env):
    r, b = str(env["dir"] / "rover.obs"), str(env["dir"] / "base.obs")
    with pytest.raises(T.RtkError, match="RTK SETUP"):
        P.plan_run("PPK", r, b, {}, {})
    with pytest.raises(T.RtkError, match="base"):
        P.plan_run("PPK", r, None, env["cfg"], {})
    with pytest.raises(T.RtkError, match="rover nao encontrado"):
        P.plan_run("PPK", "nada.obs", b, env["cfg"], {})
    with pytest.raises(T.RtkError, match="nao serve para PPK"):
        P.plan_run("PPK", r, b, env["cfg"], {"modo": "ppp-cin"})
    with pytest.raises(T.RtkError, match="modelo nao encontrado"):
        P.plan_run("PPK", r, b, env["cfg"], {"modelo": "x.conf"})
    os.remove(env["dir"] / "rover.nav")
    os.remove(env["dir"] / "base.nav")
    with pytest.raises(T.RtkError, match="navegacao"):
        P.plan_run("PPK", r, b, env["cfg"], {})


def test_plan_ppp_products_and_cleanups(env):
    r = str(env["dir"] / "rover.obs")
    with pytest.raises(T.RtkError, match=r"\.sp3"):
        P.plan_run("PPP", r, None, env["cfg"], {})
    prod = env["tmp"] / "prod"
    prod.mkdir()
    (prod / "COD0.SP3").write_text("s")
    pl = P.plan_run("PPP", r, None, env["cfg"], {"prod": str(prod)})
    assert any("nenhum .clk" in w for w in pl["warns"]) and any("file-dcbfile" in w for w in pl["warns"])
    d = P.conf_dict(P.parse_conf(pl["conf_text"]))
    assert d["pos1-posmode"] == "ppp-kine" and d["file-dcbfile"] == "" and d["file-satantfile"].endswith("igs20_2353.atx")
    assert str(prod / "COD0.SP3") in pl["argv"] and r in pl["argv"] and str(env["dir"] / "base.obs") not in pl["argv"]
    with gzip.open(prod / "COD0.CLK.gz", "wb") as fh:
        fh.write(b"clk")
    pl = P.plan_run("PPP", r, None, env["cfg"], {"prod": str(prod), "bia": "x.bia"})
    assert not any("nenhum .clk" in w for w in pl["warns"]) and any(p.endswith("COD0.CLK") for p in pl["argv"])
    assert P.conf_dict(P.parse_conf(pl["conf_text"]))["file-dcbfile"] == "x.bia"
    pl = P.plan_run("PPP", r, None, env["cfg"], {"sateph": "brdc", "modo": "ppp-est"})
    assert P.conf_dict(P.parse_conf(pl["conf_text"]))["pos1-posmode"] == "ppp-static" and pl["pos_path"].endswith("rover_ppp-est.pos")


def test_pos_stats_values(env):
    p = env["tmp"] / "a.pos"
    p.write_text(POS)
    st = P.pos_stats(str(p))
    assert st["n"] == 4 and st["q"] == {1: 3, 2: 1} and st["t0"] == "2026/12/04 10:00:00.000" and st["ns"] == (10, 11.5, 12)
    assert st["ratio"][1] == pytest.approx(290.0)
    assert st["mean"][3] == "fixas" and st["mean"][2] == pytest.approx(760.1, abs=1e-3) and st["sdu"][2] == 0.4
    txt = "\n".join(P.stats_lines(st))
    assert "fixa 3 (75.0%)" in txt and "flutuante 1 (25.0%)" in txt and "dispersao E/N/U (fixas)" in txt
    (env["tmp"] / "v.pos").write_text("% so cabecalho\n")
    with pytest.raises(T.RtkError, match="nenhuma solucao"):
        P.pos_stats(str(env["tmp"] / "v.pos"))
    tow = env["tmp"] / "t.pos"
    tow.write_text("2397 123456.000  -23.5 -46.6 760.0 1 10 0.01 0.01 0.02 0 0 0 1.0 50.0\n")
    assert P.pos_stats(str(tow))["n"] == 1


def test_execute_logs_and_rerun_backup(env):
    r, b = str(env["dir"] / "rover.obs"), str(env["dir"] / "base.obs")
    pl = P.plan_run("PPK", r, b, env["cfg"], {"base": (-23.5, -46.6, 750.0)})
    res = P.execute(pl, env["run"])
    assert res["stats"]["n"] == 4 and os.path.isfile(pl["conf_path"]) and os.path.isfile(pl["pos_path"])
    log = open(pl["log_path"], encoding="utf-8").read()
    assert "codigo de saida: 0" in log and "--- estatisticas ---" in log and "rnx2rtkp" in log and "f9p_ppk.conf" in log
    P.execute(pl, env["run"])
    assert os.path.isfile(pl["pos_path"] + ".bak")
    os.makedirs(env["dir"] / "SEM_SOLUCAO")
    (env["dir"] / "SEM_SOLUCAO" / "rover.obs").write_text("x")
    (env["dir"] / "SEM_SOLUCAO" / "rover.nav").write_text("x")
    pl2 = P.plan_run("PPK", str(env["dir"] / "SEM_SOLUCAO" / "rover.obs"), b, env["cfg"], {})
    with pytest.raises(T.RtkError, match="nao gerou solucoes .codigo 1.*fatal"):
        P.execute(pl2, env["run"])
    assert "error: no obs data" in open(pl2["log_path"], encoding="utf-8").read()


def _h(content, label):
    return content.ljust(60) + label + "\n"


def test_rinex_summary_and_geodetic(env):
    f = env["tmp"] / "r.obs"
    hdr = (_h("     3.04           OBSERVATION DATA    M", "RINEX VERSION / TYPE") + _h("MARCO1", "MARKER NAME") +
           _h("0".ljust(20) + "u-blox ZED-F9P".ljust(20) + "1.32", "REC # / TYPE / VERS") +
           _h("0".ljust(20) + "TRM57971.00     NONE", "ANT # / TYPE") +
           _h("  3687624.3670 -4620818.6070 -2386880.3550", "APPROX POSITION XYZ") +
           _h("        1.5000        0.0000        0.0000", "ANTENNA: DELTA H/E/N") + _h("     1.000", "INTERVAL") +
           _h("  2026    12     4    10     0    0.0000000     GPS", "TIME OF FIRST OBS") +
           "G    8 C1C L1C D1C S1C C2L L2L D2L S2L".ljust(60) + "SYS / # / OBS TYPES\n" +
           "E    4 C1X L1X S1X C5X".ljust(60) + "SYS / # / OBS TYPES\n" + _h("", "END OF HEADER"))
    body = ""
    for s in range(3):
        body += "> 2026 12 04 10 00 %02d.0000000  0  3\nG05  1  2\nG07  1  2\nE11  1  2\n" % s
    f.write_text(hdr + body)
    s = P.rinex_summary(str(f))
    assert s["epochs"] == 3 and s["per_sys"] == {"G": 6, "E": 3} and s["hdr"]["receptor"].startswith("u-blox ZED-F9P")
    txt = "\n".join(P.summary_lines(str(f)))
    assert "RINEX 3.04" in txt and "marcador: MARCO1" in txt and "epocas: 3   intervalo: 1.0 s" in txt and "media 2.0 sat/epoca" in txt
    assert "G: fase L1C L2L" in txt and "E: fase L1X" in txt and "altura da antena (H/E/N do cabecalho): 1.5000" in txt and "lat -2" in txt
    a, e2 = 6378137.0, 0.0066943800229
    la, lo, h = math.radians(-23.55), math.radians(-46.63), 760.0
    n = a / math.sqrt(1 - e2 * math.sin(la) ** 2)
    x, y, z = (n + h) * math.cos(la) * math.cos(lo), (n + h) * math.cos(la) * math.sin(lo), (n * (1 - e2) + h) * math.sin(la)
    g = P.ecef_to_geodetic(x, y, z)
    assert g[0] == pytest.approx(-23.55, abs=1e-6) and g[1] == pytest.approx(-46.63, abs=1e-6) and g[2] == pytest.approx(760.0, abs=0.01)


class _Cli:
    def __init__(self):
        self.out = []

    def log(self, s):
        self.out.append(s)


class _CM:
    def __init__(self):
        self.started = []

    def start(self, t):
        self.started.append(t)

    def cancel(self, silent=False):
        pass


class _Win:
    def __init__(self):
        self.cli, self.commands = _Cli(), _CM()


def test_commands_end_to_end(env):
    T.save_config(env["cfg"])
    w = _Win()
    C.install(w, env["run"])
    w.commands.start("RTK SETUP x")                                         # nao e da 2G-2: passa adiante
    w.commands.start("GPKG LAYERS obra")
    assert w.commands.started == ["RTK SETUP x", "GPKG LAYERS obra"]
    r, b = env["dir"] / "rover.obs", env["dir"] / "base.obs"
    w.commands.start('RTK PPK "%s" "%s" base=-23.5,-46.6,750.25 modo=estatico' % (r, b))
    txt = "\n".join(w.cli.out)
    assert "PPK estatico: modelo f9p_ppk.conf" in txt and "Resultado:" in txt and "qualidade: fixa 3 (75.0%)" in txt and "registro: rover_estatico.log.txt" in txt
    w.cli.out.clear()
    w.commands.start("RTK PPK %s %s" % (r, b))
    assert any("aviso: sem base=" in s for s in w.cli.out)
    w.cli.out.clear()
    w.commands.start("RTK POSSTATS %s" % (env["dir"] / "rover_estatico.pos"))
    assert w.cli.out[0].startswith("epocas: 4")
    w.cli.out.clear()
    w.commands.start("RTK MODELOS")
    assert any("f9p_ppp_kin.conf" in s and "modo=ppp-kine" in s for s in w.cli.out)
    w.cli.out.clear()
    w.commands.start("RTK CONF f9p_ppp_kin.conf")
    assert any("pos1-posmode = ppp-kine" in s for s in w.cli.out) and sum("aviso:" in s for s in w.cli.out) == 2
    w.cli.out.clear()
    w.commands.start("RTK PPP %s" % r)
    assert "RTK: PPP com orbitas precisas precisa de arquivos .sp3" in w.cli.out[-1]
    for bad, frag in (("RTK PPK", "Uso: RTK PPK"), ("RTK PPK %s" % r, "Uso: RTK PPK"), ("RTK PPP", "Uso: RTK PPP"), ("RTK RESUMO", "Uso:"),
                      ("RTK POSSTATS", "Uso:"), ("RTK CONF", "Uso:"), ("RTK CONF nada.conf", "nao encontrado"),
                      ("RTK PPK %s %s foo=1" % (r, b), "desconhecida")):
        w.cli.out.clear()
        w.commands.start(bad)
        assert frag in w.cli.out[-1], bad
