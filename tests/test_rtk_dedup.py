import os
import time

import pytest

from core import rtk_dedup as D


def lab(content, label):
    return content.ljust(60) + label


def fld(v=None):
    return " " * 16 if v is None else "%14.3f  " % v


def hdr2(ntypes=5, eol="\n"):
    return eol.join([lab("     2.11           OBSERVATION DATA    M (MIXED)", "RINEX VERSION / TYPE"),
                     lab("%6d" % ntypes + "".join("    C1" for _ in range(min(ntypes, 9))), "# / TYPES OF OBSERV"),
                     lab("", "END OF HEADER")]) + eol


def sat2(vals, per_sat=1, eol="\n"):
    lines = []
    for k in range(per_sat):
        chunk = vals[k * 5:(k + 1) * 5]
        lines.append("".join(fld(v) for v in chunk).rstrip() + eol)
    return lines


def epoch2(sec, sats, flag=0, eol="\n", per_sat=1):
    """sats: lista de (id, valores)."""
    ids = [s for s, _ in sats]
    head = " 26 07 04 10 12%11.7f  %d%3d%s" % (sec, flag, len(ids), "".join(ids[:12]))
    lines = [head + eol]
    for i in range(12, len(ids), 12):
        lines.append(" " * 32 + "".join(ids[i:i + 12]) + eol)
    for _s, vals in sats:
        lines += sat2(vals, per_sat, eol)
    return "".join(lines)


def hdr3(eol="\n"):
    return eol.join([lab("     3.04           OBSERVATION DATA    M", "RINEX VERSION / TYPE"),
                     lab("G    4 C1C L1C D1C S1C", "SYS / # / OBS TYPES"), lab("", "END OF HEADER")]) + eol


def epoch3(sec, sats, flag=0, eol="\n"):
    out = ["> 2026 07 04 10 12%11.7f  %d%3d%s" % (sec, flag, len(sats), eol)]
    for s, vals in sats:
        out.append(s + "".join(fld(v) for v in vals).rstrip() + eol)
    return "".join(out)


def write(p, text):
    with open(p, "w", encoding="latin-1", newline="") as fh:
        fh.write(text)
    return str(p)


def read(p):
    with open(p, encoding="latin-1", newline="") as fh:
        return fh.read()


def make_v2(eol="\n", n=3, per_sat=1):
    ntypes = 5 * per_sat
    body = ""
    for i in range(n):
        s = 28.0 + i
        r1 = [("G03", [1e7 + i, 2e7, None, 41.0, 1e7 + 3] + [None] * (ntypes - 5)), ("G04", [1.1e7, 2.1e7, None, 40.0, 1.1e7] + [None] * (ntypes - 5)),
              ("R05", [1.2e7, 2.2e7, None, 39.0, 1.2e7] + [None] * (ntypes - 5))]
        r2 = [("G03", [1e7 + i + 0.004, 2e7, 3438.5, 41.0, 1e7 + 3] + [None] * (ntypes - 5)), ("G04", [1.1e7, 2.1e7, 100.0, 40.0, 1.1e7] + [None] * (ntypes - 5)),
              ("R05", [1.2e7, 2.2e7, 200.0, 39.0, 1.2e7] + [None] * (ntypes - 5)), ("E04", [1.3e7, 2.3e7, 300.0, 38.0, 1.3e7] + [None] * (ntypes - 5)),
              ("E06", [1.4e7, 2.4e7, 400.0, 37.0, 1.4e7] + [None] * (ntypes - 5))]
        body += epoch2(s, r1, eol=eol, per_sat=per_sat) + epoch2(s, r2, eol=eol, per_sat=per_sat)
    return hdr2(ntypes, eol) + body


def test_v2_merge_union_best_record_and_exact_copy(tmp_path):
    src = write(tmp_path / "BASE.obs", make_v2(n=3) + epoch2(40.0, [("G03", [5e6, 6e6, None, 30.0, 5e6])]))
    dst = str(tmp_path / "out.obs")
    st = D.run(src, dst)
    assert (st["epochs_in"], st["epochs_out"], st["merged_epochs"], st["dup_sats"], st["new_sats"]) == (7, 4, 3, 9, 6)
    out = read(dst)
    assert out.count("END OF HEADER") == 1 and out.index("dedup") < out.index("END OF HEADER") and "COMMENT" in out
    lines = out.splitlines()
    head = [ln for ln in lines if ln.startswith(" 26 07 04")]
    assert len(head) == 4 and head[0].endswith("  5G03G04R05E04E06") and head[0][29:32] == "  5"
    g03 = next(ln for ln in lines if "10000000.004" in ln)
    assert "3438.500" in g03                                    # veio do registro com Doppler
    assert D.run(dst)["merged_epochs"] == 0 and D.run(dst)["epochs_in"] == 4
    assert out.endswith(epoch2(40.0, [("G03", [5e6, 6e6, None, 30.0, 5e6])]))     # epoca unica copiada byte a byte


def test_v2_two_lines_per_sat_and_continuation_header(tmp_path):
    sats1 = [("G%02d" % i, [1e7 + i, 2e7, None, 40.0, 1e7] + [None] * 5) for i in range(1, 15)]
    sats2 = sats1[:3] + [("E%02d" % i, [1.3e7 + i, 2.3e7, 1.0, 38.0, 1.3e7] + [1.0, 2.0, None, None, None]) for i in range(1, 4)]
    src = write(tmp_path / "x.obs", hdr2(10) + epoch2(28.0, sats1, per_sat=2) + epoch2(28.0, sats2, per_sat=2))
    dst = str(tmp_path / "x_out.obs")
    st = D.run(src, dst)
    assert st["merged_epochs"] == 1 and st["new_sats"] == 3 and st["dup_sats"] == 3
    out = read(dst).splitlines()
    i = next(k for k, ln in enumerate(out) if ln.startswith(" 26 07 04"))
    assert out[i][29:32] == " 17" and out[i + 1].startswith(" " * 32 + "G13G14E01E02E03")
    again = D.run(dst)
    assert again["epochs_in"] == 1 and again["merged_epochs"] == 0


def test_v3_merge_crlf_preserved_and_header_count(tmp_path):
    a = [("G03", [1e7, 2e7, None, 41.0]), ("G04", [1.1e7, 2.1e7, None, 40.0])]
    b = [("G03", [1e7 + 0.004, 2e7, 3438.5, 41.0]), ("G04", [1.1e7, 2.1e7, 9.0, 40.0]), ("E04", [1.3e7, 2.3e7, 7.0, 38.0])]
    src = write(tmp_path / "R.obs", hdr3("\r\n") + epoch3(28.0, a, eol="\r\n") + epoch3(28.0, b, eol="\r\n") + epoch3(29.0, a, eol="\r\n"))
    dst = str(tmp_path / "R_out.obs")
    st = D.run(src, dst)
    assert (st["epochs_in"], st["epochs_out"], st["merged_epochs"], st["version"]) == (3, 2, 1, 3.04)
    out = read(dst)
    assert "\n" not in out.replace("\r\n", "") and out.count("> 2026 07 04 10 12") == 2
    assert "> 2026 07 04 10 12 28.0000000  0  3\r\n" in out and "3438.500" in out and "10000000.004" in out
    assert D.run(dst)["merged_epochs"] == 0


def test_event_epochs_and_truncation_pass_through(tmp_path):
    ev = " 26 07 04 10 12 29.0000000  4  1\n" + lab("COMMENT EVENTO", "COMMENT") + "\n"
    txt = hdr2() + epoch2(28.0, [("G03", [1e7, 2e7, None, 41.0, 1e7])]) + ev + epoch2(30.0, [("G03", [1e7, 2e7, None, 41.0, 1e7])])
    src = write(tmp_path / "e.obs", txt)
    dst = str(tmp_path / "e_out.obs")
    st = D.run(src, dst)
    assert st["epochs_in"] == 2 and st["merged_epochs"] == 0 and "COMMENT EVENTO" in read(dst)
    cut = write(tmp_path / "cut.obs", hdr2() + epoch2(28.0, [("G03", [1e7, 2e7, None, 41.0, 1e7]), ("G04", [1e7, 2e7, None, 41.0, 1e7])])[:-30])
    assert D.run(cut)["merged_epochs"] == 0


def test_prepare_no_dups_dups_reuse_and_errors(tmp_path):
    msgs = []
    clean = write(tmp_path / "clean.obs", hdr2() + epoch2(28.0, [("G03", [1e7, 2e7, None, 41.0, 1e7])]) + epoch2(29.0, [("G03", [1e7, 2e7, None, 41.0, 1e7])]))
    assert D.prepare(clean, msgs.append) == clean and not (tmp_path / "clean_dedup.obs").exists() and "sem registros repetidos" in msgs[-1]
    dup = write(tmp_path / "BASE.obs", make_v2(n=2))
    out = D.prepare(dup, msgs.append)
    assert out == str(tmp_path / "BASE_dedup.obs") and os.path.isfile(out) and "original intacto" in msgs[-1] and "2 instante(s)" in "\n".join(msgs)
    assert read(dup) == make_v2(n=2)
    assert D.prepare(dup, msgs.append) == out and "reutilizando" in msgs[-1]
    time.sleep(0.05)
    os.utime(dup, None)
    assert D.prepare(dup, msgs.append) == out and "reutilizando" not in msgs[-1]
    crx = write(tmp_path / "h.obs", lab("3.0                 COMPACT RINEX FORMAT", "CRINEX VERS   / TYPE") + "\n" + hdr3())
    assert D.prepare(crx, msgs.append) == crx and "Hatanaka" in msgs[-1]
    junk = write(tmp_path / "junk.obs", "isto nao e rinex\n")
    assert D.prepare(junk, msgs.append) == junk and "nao foi possivel limpar" in msgs[-1]
    assert D.prepare(str(tmp_path / "nao_existe.obs"), msgs.append).endswith("nao_existe.obs")


def test_preprocess_args(tmp_path):
    msgs = []
    sp = tmp_path / "pasta com espaco"
    sp.mkdir()
    rover = write(sp / "Rover.obs", hdr2() + epoch2(28.0, [("G03", [1e7, 2e7, None, 41.0, 1e7])]))
    base = write(sp / "BASE.obs", make_v2(n=2))
    write(sp / "Rover.nav", "x")
    args = ['"%s"' % rover, '"%s"' % base, "base=-18.7,-44.8,590.44", "modo=cinematico", "sys=GE", "nome=ppk_GE"]
    new = D.preprocess_args("PPK", args, msgs.append)
    assert new[0] == args[0] and new[1] == '"%s"' % str(sp / "BASE_dedup.obs") and new[2:] == args[2:]
    off = D.preprocess_args("PPK", args + ["dedup=off"], msgs.append)
    assert off == args and "dedup desligado" in msgs[-1]
    rover_dup = write(sp / "Rover2.obs", make_v2(n=2))
    write(sp / "Rover2.nav", "x")
    new2 = D.preprocess_args("PPK", [rover_dup, base, "base=1,2,3", "modo=estatico"], msgs.append)
    assert new2[0] == '"%s"' % str(sp / "Rover2_dedup.obs") and "nav=" + '"%s"' % str(sp / "Rover2.nav") in new2 and "nome=Rover2_estatico" in new2
    ppp = D.preprocess_args("PPP", [base, "nome=x"], msgs.append)
    assert ppp[0] == '"%s"' % str(sp / "BASE_dedup.obs")
    ppp2 = D.preprocess_args("PPP", [rover, base], msgs.append)
    assert ppp2 == [rover, base]                                # PPP so olha o primeiro posicional
    assert D.preprocess_args("PPK", ["nao_existe.obs", "tambem_nao.obs", "modo=estatico"], msgs.append) == ["nao_existe.obs", "tambem_nao.obs", "modo=estatico"]
    assert D.preprocess_args("PPK", [], msgs.append) == []


def test_dedup_command(tmp_path):
    src = write(tmp_path / "B.obs", make_v2(n=2))
    lines = D.dedup_command(src)
    assert "2 instante(s)" in lines[0] and lines[-1].startswith("Gravado:") and os.path.isfile(tmp_path / "B_dedup.obs")
    assert D.dedup_command(src, src)[-1].startswith("RTK DEDUP: a saida nao pode")
    ok = write(tmp_path / "ok.obs", hdr2() + epoch2(28.0, [("G03", [1e7, 2e7, None, 41.0, 1e7])]))
    assert D.dedup_command(ok)[-1] == "Nada a limpar: nenhum arquivo foi gravado."
    assert D.dedup_command(str(tmp_path / "x.obs"))[0].startswith("RTK DEDUP: arquivo nao encontrado")
    assert D.dedup_command(write(tmp_path / "bad.obs", "xx\n"))[0].startswith("RTK DEDUP:")


def test_performance_and_find_nav(tmp_path):
    sats = [("G%02d" % i, [1e7 + i, 2e7, 1.0, 40.0, 1e7]) for i in range(1, 13)]
    body = "".join(epoch2(float(i % 60), sats) * 2 for i in range(3000))
    src = write(tmp_path / "big.obs", hdr2() + body)
    t0 = time.time()
    st = D.run(src, str(tmp_path / "big_out.obs"))
    assert st["epochs_in"] == 6000 and st["merged_epochs"] == 3000 and time.time() - t0 < 10
    assert D.find_sibling_nav(str(tmp_path / "big.obs")) is None
    write(tmp_path / "big.26n", "x")
    assert D.find_sibling_nav(str(tmp_path / "big.obs")).endswith("big.26n")


def test_wiring_in_rtk_async_after_patch(tmp_path, monkeypatch):
    A = pytest.importorskip("core.rtk_async")
    M = pytest.importorskip("core.rtk_proc_cmd")
    assert "DEDUP" in A.ASYNC_SUBS
    h = A._default_handlers()
    assert set(h) >= {"PPK", "PPP", "CONVERT", "LACUNAS", "DEDUP"}
    out = []

    class P:
        class cli:
            @staticmethod
            def log(m):
                out.append(m)
    h["DEDUP"](P, [], None)
    assert out[-1].startswith("Uso: RTK DEDUP")
    base = write(tmp_path / "BASE.obs", make_v2(n=2))
    rover = write(tmp_path / "Rover.obs", hdr2() + epoch2(28.0, [("G03", [1e7, 2e7, None, 41.0, 1e7])]))
    seen = {}
    monkeypatch.setattr(M, "run_cmd", lambda proxy, sub, args, run: seen.update(sub=sub, args=list(args)))
    h["PPK"](P, [rover, base, "modo=cinematico"], None)
    assert seen["sub"] == "PPK" and seen["args"][0] == rover and seen["args"][1].endswith("BASE_dedup.obs") and seen["args"][2] == "modo=cinematico"
    h["DEDUP"](P, [base, str(tmp_path / "saida.obs")], None)
    assert out[-1].startswith("Gravado:") and os.path.isfile(tmp_path / "saida.obs")
