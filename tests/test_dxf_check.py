import types
import pytest
from core import dxf, dxf2000, dxf_native
from core import dxf_check as K
from core import dxf_tables as T
from model.cad_model_fase3 import CADModelFase3
from model.cad_model_fase4 import CADModelFase4

OBJ = ["0", "SECTION", "2", "OBJECTS", "0", "DICTIONARY", "5", "C", "330", "0", "100", "AcDbDictionary", "281", "1", "3", "ACAD_GROUP", "350", "D",
       "3", "ACAD_PLOTSTYLENAME", "350", "E", "0", "DICTIONARY", "5", "D", "330", "C", "100", "AcDbDictionary", "281", "1",
       "0", "ACDBDICTIONARYWDFLT", "5", "E", "330", "C", "100", "AcDbDictionary", "281", "1", "3", "Normal", "350", "F",
       "100", "AcDbDictionaryWithDefault", "340", "F", "0", "ACDBPLACEHOLDER", "5", "F", "330", "E", "0", "ENDSEC"]


def model(cls):
    m = cls()
    m.currentlayer = "PAREDES"
    m.rect((0.0, 0.0), (10.0, 10.0))
    return m


def like_real_project(mod, cls):
    """Garante 390 nos LAYER e a secao OBJECTS (o escritor do projeto atual ja os grava; o antigo nao)."""
    t = mod.dumps(model(cls))
    if "\n390\n" not in t:
        t = t.replace("6\nCONTINUOUS\n0\nLAYER", "6\nCONTINUOUS\n390\nF\n0\nLAYER").replace("6\nCONTINUOUS\n0\nENDTAB", "6\nCONTINUOUS\n390\nF\n0\nENDTAB")
    if "OBJECTS" not in t:
        t = t.replace("0\nENDSEC\n0\nEOF", "0\nENDSEC\n" + "\n".join(OBJ) + "\n0\nEOF")
    return t


@pytest.mark.parametrize("mod,cls", [(dxf2000, CADModelFase3), (dxf_native, CADModelFase4)])
def test_raw_r2000_is_rejected_and_fixed_one_is_clean(mod, cls):
    raw = like_real_project(mod, cls)
    errs = [m for s, _, m in K.check_text(raw) if s == "ERRO"]
    # Agora o R2000/nativo gerado já inclui VPORT/VIEW/UCS, então não deve ter esses erros
    for need in ("VPORT", "VIEW", "UCS"):
        assert not any("Missing SymbolTable:" + need in m for m in errs), f"Não deveria ter erro Missing SymbolTable:{need}"
    assert [r for r in K.check_text(T.fix_r2000(raw)) if r[0] == "ERRO"] == []


def test_detects_layer_without_390_and_line_number():
    t = dxf2000.dumps(model(CADModelFase3)).replace("390\nF\n", "")
    lines = t.split("\n")
    hits = [(ln, m) for s, ln, m in K.check_text(t) if "390" in m]
    assert hits and all(lines[ln - 1] == "0" and lines[ln] == "LAYER" for ln, _ in hits)


def test_detects_unregistered_appid_r12():
    t = dxf.dumps(model(CADModelFase3))
    assert [r for r in K.check_text(t) if r[0] == "ERRO"] == []
    bad = t.replace("0\nENDSEC\n0\nEOF", "0\nPOINT\n8\n0\n10\n1.0\n20\n2.0\n30\n0.0\n1001\nVITACAD_COGO\n1000\nx=1\n0\nENDSEC\n0\nEOF")
    hits = [(ln, m) for s, ln, m in K.check_text(bad) if s == "ERRO" and "VITACAD_COGO" in m and "APPID" in m]
    assert hits and bad.split("\n")[hits[0][0] - 1] == "1001"


def test_detects_duplicate_handles_dangling_refs_and_handseed():
    t = T.fix_r2000(like_real_project(dxf2000, CADModelFase3))
    assert any("duplicado" in m for s, _, m in K.check_text(t.replace("0\nLAYER\n5\n", "0\nLAYER\n5\nC\n0\nLAYER\n5\n", 1)))
    assert any("nao existe" in m for s, _, m in K.check_text(t.replace("390\nF\n", "390\nEEEE\n", 1)))
    ps = t.split("\n")
    ps[ps.index("$HANDSEED") + 2] = "1"
    assert any("HANDSEED" in m for s, _, m in K.check_text("\n".join(ps)))


def test_structure_errors():
    assert any("impar" in m for _, _, m in K.check_text("0\nSECTION\n2"))
    assert any("invalido" in m for _, _, m in K.check_text("abc\nx\n"))
    assert any("EOF" in m for _, _, m in K.check_text("0\nSECTION\n2\nHEADER\n0\nENDSEC\n"))


def test_report_and_file(tmp_path):
    p = tmp_path / "a.dxf"
    p.write_text(dxf.dumps(model(CADModelFase3)), encoding="utf-8")
    out = K.report(str(p))
    assert out[0].startswith("DXFCHECK a.dxf: 0 erro(s)") and "Nenhum erro estrutural" in out[-1]
    p2 = tmp_path / "b.dxf"
    p2.write_text(dxf2000.dumps(model(CADModelFase3)), encoding="utf-8")
    # R2000 agora está limpo (sem erros de VPORT/VIEW/UCS ausentes)
    out2 = K.report(str(p2))
    assert out2[0].startswith("DXFCHECK b.dxf: 0 erro(s)")


def test_command_only_intercepts_dxfcheck(tmp_path):
    p = tmp_path / "c.dxf"
    p.write_text(dxf.dumps(model(CADModelFase3)), encoding="utf-8")
    log = []
    cm = types.SimpleNamespace(start=lambda t: log.append(("orig", t)), cancel=lambda silent=False: None)
    win = types.SimpleNamespace(commands=cm, cli=types.SimpleNamespace(log=log.append))
    K.install_command(win)
    K.install_command(win)
    cm.start("LINE")
    cm.start("DXFCHECK")
    cm.start('DXFCHECK "%s"' % p)
    cm.start("DXFCHECK nao_existe.dxf")
    assert log[0] == ("orig", "LINE") and log[1].startswith("Uso: DXFCHECK")
    assert any(str(x).startswith("DXFCHECK c.dxf: 0 erro(s)") for x in log) and any("nao encontrado" in str(x) for x in log)
