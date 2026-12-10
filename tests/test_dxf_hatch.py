import sys
import types
import pytest
from core import dxf2000, dxf_native
from core import dxf_hatch as H
from model.cad_model_fase3 import CADModelFase3
from model.cad_model_fase4 import CADModelFase4

MODELS = [(dxf2000, CADModelFase3), (dxf_native, CADModelFase4)]


def pairs(text):
    s = text.replace("\r\n", "\n").split("\n")
    return [(s[i], s[i + 1]) for i in range(0, len(s) - 1, 2)]


def build(mod, cls):
    m = cls()
    m.currentlayer = "PAREDES"
    m.rect((0.0, 0.0), (5.0, 5.0))
    m.hatch([(0, 0), (10, 0), (10, 10), (0, 10)], "SOLID", 45.0, 5.0)
    return mod.dumps(m), m


def hatch_entities(text):
    ps = pairs(text)
    out, i = [], 0
    while i < len(ps):
        if ps[i] == ("0", "HATCH"):
            j = i + 1
            while ps[j][0] != "0":
                j += 1
            out.append(ps[i:j])
            i = j
        else:
            i += 1
    return out


@pytest.mark.parametrize("mod,cls", MODELS)
def test_writer_hatch_now_correct_format(mod, cls):
    """Writers agora produzem HATCH no formato correto (edge-based) direto."""
    raw, _ = build(mod, cls)
    # check_hatches não deve encontrar erros no novo formato
    bad = H.check_hatches(raw)
    assert bad == [], f"Esperava sem erros, achou: {bad}"
    # fix_hatches deve ser idempotente
    fixed = H.fix_hatches(raw)
    assert fixed == raw
    assert H.fix_hatches(fixed) == fixed


@pytest.mark.parametrize("mod,cls", MODELS)
def test_fixed_structure_matches_autocad(mod, cls):
    """Estrutura do HATCH solido edge-based esperado pelo AutoCAD."""
    raw, _ = build(mod, cls)
    ent = hatch_entities(raw)[0]  # já está correto, não precisa fix_hatches
    codes = [c for c, _ in ent]
    d = dict(ent)
    # Contorno por arestas: 92=1 (externo), 93=n arestas, 72=1 antes de cada aresta
    assert d["92"] == "1" and d["93"] == "4" and d["97"] == "0" and d["91"] == "1"
    # 72 aparece uma vez por aresta (4 para quadrado), 330 aparece uma vez (owner)
    assert codes.count("72") == 4 and codes.count("330") == 1
    # Ordem esperada (edge-based): 92, 93, [72, 10/20/11/21] * 4, 97, 75, 76, 98, seed
    # (sem 47 antes do 98 para edge-based: o AutoCAD rejeita "expected group code 98/93")
    assert codes.index("92") < codes.index("93") < codes.index("72") < codes.index("97") < codes.index("75") < codes.index("76") < codes.index("98")
    assert "47" not in codes
    # Seed point = centroide (5,5)
    assert ent[-2:] == [("10", "5.000000"), ("20", "5.000000")] and d["98"] == "1"
    assert d["2"] == "SOLID" and d["70"] == "1"
    assert d["330"] and d["5"]


def test_pattern_hatch_has_rotated_line_family():
    """HATCH por padrão (não sólido) mantém família de linhas rotacionadas."""
    m = CADModelFase3()
    m.currentlayer = "PAREDES"
    # Triângulo: 3 pontos = 3 arestas
    m.hatch([(0, 0), (10, 0), (10, 10)], "LINES", 90.0, 4.0)
    ent = hatch_entities(dxf2000.dumps(m))[0]
    d = dict(ent)
    assert d["2"] == "ANSI31" and d["70"] == "0" and d["78"] == "1" and d["93"] == "3"
    # Ângulo do padrão = 90°, escala = 4.0
    # 45 = -scale*sin(angle) = -4*1 = -4, 46 = scale*cos(angle) = 4*0 = 0
    assert float(d["53"]) == 90.0
    assert abs(float(d["45"]) + 4.0) < 1e-6
    assert abs(float(d["46"])) < 1e-6
    assert d["79"] == "0"
    # Para padrao edge-based: NENHUM 47 antes do 98 (AutoCAD rejeita)
    codes = [c for c, _ in ent]
    assert "47" not in codes


@pytest.mark.parametrize("mod,cls", MODELS)
def test_everything_else_is_untouched(mod, cls):
    """Partes não-HATCH do DXF permanecem intactas."""
    raw, _ = build(mod, cls)
    fixed = H.fix_hatches(raw)
    ra, fa = pairs(raw), pairs(fixed)
    i = ra.index(("0", "HATCH"))
    j = i + 1
    while ra[j][0] != "0":
        j += 1
    k = fa.index(("0", "HATCH"))
    l = k + 1
    while fa[l][0] != "0":
        l += 1
    assert ra[:i] == fa[:k] and ra[j:] == fa[l:]


def test_loader_reads_fixed_file():
    """Leitor R2000 consegue ler HATCH corrigido."""
    raw, m = build(dxf2000, CADModelFase3)
    n_raw = dxf2000.loads(raw, CADModelFase3())["imported"]
    n_fix = dxf2000.loads(H.fix_hatches(raw), CADModelFase3())["imported"]
    assert n_fix == n_raw >= 2


def test_untouched_inputs():
    """Entradas sem HATCH ou já corretas passam inalteradas."""
    r12 = "0\nSECTION\n2\nENTITIES\n0\nLINE\n8\n0\n0\nENDSEC\n0\nEOF\n"
    assert H.fix_hatches(r12) == r12
    assert H.fix_hatches(None) is None and H.fix_hatches("") == ""
    assert H.fix_hatches("0\nHATCH\n2") == "0\nHATCH\n2"
    ok = H.fix_hatches(build(dxf2000, CADModelFase3)[0])
    assert H.fix_hatches(ok) == ok


def test_grammar_detects_97_without_330_and_missing_parts():
    """check_hatches detecta problemas conhecidos no formato antigo."""
    ent = ["0", "HATCH", "5", "A", "330", "B", "100", "AcDbEntity", "8", "0", "100", "AcDbHatch", "2", "SOLID", "70", "1", "91", "1", "92", "1", "93", "1",
           "72", "1", "10", "0", "20", "0", "11", "1", "21", "1", "97", "1", "75", "0", "76", "1", "98", "1", "10", "0", "20", "0"]
    text = "0\nSECTION\n2\nENTITIES\n" + "\n".join(ent) + "\n0\nENDSEC\n0\nEOF\n"
    assert any("97=1" in m for _, _, m in H.check_hatches(text))
    assert any("sem o grupo 75" in m for _, _, m in H.check_hatches(text.replace("75\n0\n", "", 1)))
    assert any("sem caminho" in m for _, _, m in H.check_hatches(text.replace("92\n1\n", "", 1)))


def test_failure_returns_original(monkeypatch):
    """Em falha, fix_hatches devolve o original."""
    monkeypatch.setattr(H, "fix_hatches", lambda t: 1 / 0)
    assert H._safe("abc") == "abc"


def test_install_wraps_writers_and_check_once(monkeypatch):
    """install() embrulha writers e check_text uma única vez."""
    core = types.ModuleType("core")
    core.__path__ = []
    a, b, k = types.ModuleType("core.dxf2000"), types.ModuleType("core.dxf_native"), types.ModuleType("core.dxf_check")
    # Gera output CORRETO dos writers atuais para mock
    raw2000, _ = build(dxf2000, CADModelFase3)
    raw_native, _ = build(dxf_native, CADModelFase4)
    a.dumps = lambda m: raw2000
    b.dumps = lambda m, stylename="VITACAD", stylekw=None: raw_native
    k.check_text = lambda t: [("AVISO", 0, "x")]
    for n, mod in (("core", core), ("core.dxf2000", a), ("core.dxf_native", b), ("core.dxf_check", k)):
        monkeypatch.setitem(sys.modules, n, mod)
        if n != "core":
            monkeypatch.setattr(core, n.split(".")[1], mod, raising=False)
    assert len(H.install([])) == 3 and H.install([]) == []
    # check_hatches deve passar no output corrigido
    assert H.check_hatches(a.dumps(None)) == [] and H.check_hatches(b.dumps(None, stylename="X")) == []
    res = k.check_text(raw2000)
    assert res[0] == ("AVISO", 0, "x") and all(s != "ERRO" for s, _, _ in res)
    assert k.check_text(a.dumps(None)) == [("AVISO", 0, "x")]