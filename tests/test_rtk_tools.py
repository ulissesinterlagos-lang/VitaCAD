import gzip
import os
import zipfile

import pytest

from core import rtk_tools as R, rtk_tools_cmd as C

CONVBIN_HELP = """
 Synopsis

 convbin [option ...] file

     file         input receiver binary log file
     -ts y/m/d h:m:s  start time [all]
     -r format    log format type
                  rtcm2= RTCM 2
                  rtcm3= RTCM 3
                  nov  = NovAtel OEM/4/V/6/7,OEMStar
                  ubx  = ublox LEA-4T/5T/6T/7T/M8T/F9
                  sbp  = Swift Navigation SBP
                  hemis= Hemisphere Eclipse/Crescent
                  stq  = SkyTraq S1315F
                  javad= Javad GREIS
                  nvs  = NVS NV08C BINR
                  binex= BINEX
                  rt17 = Trimble RT17
                  sbf  = Septentrio SBF
                  unicore = Unicore binary data output
                  rinex= RINEX
     -ro opt      receiver options
     -f freq      number of frequencies [all]
"""


@pytest.fixture
def tools(tmp_path, monkeypatch):
    d = tmp_path / "rtklib" / "bin"
    d.mkdir(parents=True)
    for n in ("convbin", "rnx2rtkp"):
        (d / (n + (".exe" if R.WIN else ""))).write_text("")
    monkeypatch.setenv("VITACAD_RTK_CONFIG", str(tmp_path / "cfg" / "rtklib.json"))
    calls = []

    def fake(argv, timeout=None):
        calls.append(list(argv))
        if argv[1] == "-?":
            return 0, CONVBIN_HELP
        if argv[1] == "--version":
            return 0, "rnx2rtkp RTKLIB-EX ver.2.5.1\n"
        out_dir = argv[argv.index("-d") + 1]
        src = argv[-1]
        stem = os.path.splitext(os.path.basename(src))[0]
        if "FALHA" in src:
            return 1, "error: cannot open\nfatal"
        with open(os.path.join(out_dir, stem + ".obs"), "w") as fh:
            fh.write("obs" * 100)
        with open(os.path.join(out_dir, stem + ".nav"), "w") as fh:
            fh.write("nav" * 10)
        return 0, "done"
    return {"dir": str(d), "root": str(tmp_path / "rtklib"), "run": fake, "calls": calls, "tmp": tmp_path}


def test_parse_formats_from_real_convbin_help():
    f = R.parse_formats(CONVBIN_HELP)
    assert f["ubx"].startswith("ublox") and f["unicore"] == "Unicore binary data output" and f["rinex"] == "RINEX" and len(f) == 14
    assert "ro" not in f and R.parse_formats("sem formatos") == {}


def test_locate_in_folder_or_bin(tools):
    for base in (tools["dir"], tools["root"]):
        ex = R.locate(base)
        assert ex["convbin"] and ex["rnx2rtkp"] and ex["pos2kml"] is None and ex["crx2rnx"] is None


def test_detect_by_extension_and_proprietary(tmp_path):
    cases = {"a.ubx": "ubx", "A.UNC": "unicore", "b.rtcm3": "rtcm3", "c.gps": "nov", "d.sbf": "sbf", "e.rt17": "rt17", "f.21o": "rinex",
             "g.rnx": "rinex", "h.jps": "javad", "i.obs.gz": "rinex", "j.ubx.zip": "ubx"}
    for name, fmt in cases.items():
        assert R.detect_format(str(tmp_path / name))[0] == fmt, name
    fmt, how, note = R.detect_format(str(tmp_path / "campo.T02"))
    assert fmt is None and "Trimble" in note and "RINEX" in note
    assert "Hatanaka" in R.detect_format(str(tmp_path / "x.crx"))[2]
    assert R.detect_format(str(tmp_path / "a.ubx"), {"rtcm3": "x"})[2].startswith("o seu convbin nao lista")


def test_detect_by_signature(tmp_path):
    sigs = {"u1": (b"\xb5\x62\x02\x15" + b"\0" * 20, "ubx"), "u2": (b"\xaa\x44\xb5\x00" + b"\0" * 20, "unicore"),
            "u3": (b"\xaa\x44\x12\x1c" + b"\0" * 20, "nov"), "u4": (b"$@\x00\x00" + b"\0" * 20, "sbf"),
            "u5": (b"\xd3\x00\x13" + b"\0" * 30, "rtcm3"),
            "u6": (b"     3.04           OBSERVATION DATA    M                   RINEX VERSION / TYPE\n", "rinex")}
    for name, (data, fmt) in sigs.items():
        p = tmp_path / name
        p.write_bytes(data)
        assert R.detect_format(str(p))[0] == fmt, name
    p = tmp_path / "ascii"
    p.write_bytes(b"#OBSVMA,COM1,0,...\n")
    fmt, how, note = R.detect_format(str(p))
    assert fmt is None and "ASCII" in note
    p = tmp_path / "lixo"
    p.write_bytes(b"\x01\x02\x03\x04")
    assert R.detect_format(str(p))[0] is None
    assert "nao foi possivel identificar" in R.detect_format(str(tmp_path / "nao_existe"))[2]


def test_parse_options_and_cmd_builder():
    o = R.parse_options(["fmt=ubx", "ver=2.11", "freq=2", "ts=2026/12/04_10:00:00", "ti=1", "excluir=RC", "ro=-TADJ=1", "hm=MARCO1"])
    cmd = R.build_convbin_cmd("convbin", "x.ubx", "ubx", "out", o)
    assert cmd[:4] == ["convbin", "-r", "ubx", "-v"] and cmd[4] == "2.11" and cmd[-1] == "x.ubx"
    assert cmd[cmd.index("-ts") + 1:cmd.index("-ts") + 3] == ["2026/12/04", "10:00:00"] and cmd[cmd.index("-ro") + 1] == "-TADJ=1"
    assert cmd[cmd.index("-f") + 1] == "2" and cmd[cmd.index("-y") + 1] == "RC" and "-od" in cmd and "-os" in cmd
    for bad, frag in ((["x"], "chave=valor"), (["foo=1"], "desconhecida"), (["freq=9"], "1 a 5"), (["ver=3"], "3.04"),
                      (["ts=ontem"], "AAAA/MM/DD"), (["ti=a"], "numero")):
        with pytest.raises(R.RtkError, match=frag):
            R.parse_options(bad)


def test_convert_ubx_end_to_end(tools):
    src = tools["tmp"] / "campo" / "f9p.ubx"
    src.parent.mkdir()
    src.write_bytes(b"\xb5\x62" + b"\0" * 50)
    res = R.convert(str(src), {"bin_dir": tools["dir"]}, {}, tools["run"])
    assert res["format"] == "ubx" and [os.path.basename(p) for p, _n in res["files"]] == ["f9p.obs", "f9p.nav"]
    assert res["out_dir"] == str(src.parent) and tools["calls"][-1][-1] == str(src)
    # reconverter nunca mistura: o resultado anterior vira .bak
    R.convert(str(src), {"bin_dir": tools["dir"]}, {}, tools["run"])
    assert (src.parent / "f9p.obs.bak").exists() and (src.parent / "f9p.obs").exists()


def test_convert_unicore_by_extension_and_override_and_notes(tools):
    cfg = {"bin_dir": tools["dir"]}
    u = tools["tmp"] / "um982.unc"
    u.write_bytes(b"\xaa\x44\xb5" + b"\0" * 20)
    res = R.convert(str(u), cfg, {"dir": str(tools["tmp"] / "saida")}, tools["run"])
    assert res["format"] == "unicore" and (tools["tmp"] / "saida" / "um982.obs").exists()
    r = tools["tmp"] / "base.rtcm3"
    r.write_bytes(b"\xd3\x00\x13" + b"\0" * 30)
    res = R.convert(str(r), cfg, {}, tools["run"])
    assert any("semana GPS" in n for n in res["notes"])
    res = R.convert(str(r), cfg, {"tr": "2026/12/04 10:00:00"}, tools["run"])
    assert not any("semana GPS" in n for n in res["notes"])
    w = tools["tmp"] / "mistério.dat"
    w.write_bytes(b"\xb5\x62" + b"\0" * 20)
    assert R.convert(str(w), cfg, {"fmt": "ubx"}, tools["run"])["how"] == "informado (fmt=)"


def test_convert_compressed_inputs(tools):
    cfg = {"bin_dir": tools["dir"]}
    gz = tools["tmp"] / "rover.ubx.gz"
    with gzip.open(gz, "wb") as fh:
        fh.write(b"\xb5\x62" + b"\0" * 20)
    res = R.convert(str(gz), cfg, {}, tools["run"])
    assert res["format"] == "ubx" and any("descompactado" in n for n in res["notes"]) and (tools["tmp"] / "rover.ubx").exists()
    zp = tools["tmp"] / "base.zip"
    with zipfile.ZipFile(zp, "w") as z:
        z.writestr("LEIA.txt", "oi")
        z.writestr("base.sbf", b"$@" + b"\0" * 20)
    assert R.convert(str(zp), cfg, {}, tools["run"])["format"] == "sbf"


def test_convert_errors(tools):
    cfg = {"bin_dir": tools["dir"]}
    with pytest.raises(R.RtkError, match="RTK SETUP"):
        R.convert("x.ubx", {}, {}, tools["run"])
    with pytest.raises(R.RtkError, match="arquivo nao encontrado"):
        R.convert(str(tools["tmp"] / "nada.ubx"), cfg, {}, tools["run"])
    ok = tools["tmp"] / "FALHA.ubx"
    ok.write_bytes(b"\xb5\x62")
    with pytest.raises(R.RtkError, match="nao gerou o arquivo .obs .codigo 1.*fatal"):
        R.convert(str(ok), cfg, {}, tools["run"])
    ri = tools["tmp"] / "ja.obs"
    ri.write_text("x")
    with pytest.raises(R.RtkError, match="ja e RINEX"):
        R.convert(str(ri), cfg, {}, tools["run"])
    t = tools["tmp"] / "campo.T02"
    t.write_bytes(b"x")
    with pytest.raises(R.RtkError, match="Trimble"):
        R.convert(str(t), cfg, {}, tools["run"])


def test_config_roundtrip(tools):
    assert R.load_config() == {}
    R.save_config({"bin_dir": "X"})
    assert R.load_config() == {"bin_dir": "X"}
    (tools["tmp"] / "cfg" / "rtklib.json").write_text("{lixo")
    assert R.load_config() == {}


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


def test_commands_end_to_end(tools):
    w = _Win()
    C.install(w, tools["run"])
    w.commands.start("GPKG LAYERS obra")
    assert w.commands.started == ["GPKG LAYERS obra"]
    w.commands.start("RTK INFO")
    assert "nao configurado" in w.cli.out[-1]
    w.commands.start('RTK SETUP "%s"' % tools["root"])
    txt = "\n".join(w.cli.out)
    assert "RTKLIB configurado:" in txt and "versao: rnx2rtkp RTKLIB-EX ver.2.5.1" in txt and "unicore" in txt and "aviso" not in txt
    w.cli.out.clear()
    w.commands.start("rtk info")
    assert any("formato unicore" in s for s in w.cli.out) and any("rnx2rtkp" in s for s in w.cli.out)
    p = tools["tmp"] / "f9p.ubx"
    p.write_bytes(b"\xb5\x62" + b"\0" * 20)
    w.cli.out.clear()
    w.commands.start("RTK DETECT %s" % p)
    assert w.cli.out[0].startswith("f9p.ubx: ubx (extensao .ubx)")
    w.cli.out.clear()
    w.commands.start("RTK CONVERT %s freq=2" % p)
    assert w.cli.out[0].startswith("Convertendo f9p.ubx") and any("f9p.obs" in s for s in w.cli.out) and (tools["tmp"] / "f9p.obs").exists()
    w.cli.out.clear()
    w.commands.start("RTK FORMATOS")
    assert any(".unc" in s and "unicore" in s for s in w.cli.out)
    for bad, frag in (("RTK", "Uso: RTK"), ("RTK CONVERT", "Uso:"), ("RTK SETUP", "Uso:"), ("RTK CONVERT nada.ubx", "arquivo nao encontrado"),
                      ("RTK CONVERT %s foo=1" % p, "desconhecida")):
        w.cli.out.clear()
        w.commands.start(bad)
        assert frag in w.cli.out[-1]
    w.cli.out.clear()
    w.commands.start("RTK SETUP %s" % (tools["tmp"] / "vazio"))
    assert "nao achei convbin, rnx2rtkp" in w.cli.out[0]


def test_setup_warns_when_unicore_missing(tools):
    def old(argv, timeout=None):
        return 0, CONVBIN_HELP.replace("unicore = Unicore binary data output\n", "") if argv[1] == "-?" else "ver\n"
    w = _Win()
    C.install(w, old)
    w.commands.start("RTK SETUP %s" % tools["root"])
    assert any("nao lista 'unicore'" in s for s in w.cli.out)
