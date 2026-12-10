import ast
import csv
import importlib.util
import json
import pathlib
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("condensar_vitacad", ROOT / "condensar_vitacad.py")
CV = importlib.util.module_from_spec(spec)
spec.loader.exec_module(CV)

TOPO = '''"Modelo topografico."
from dataclasses import dataclass


@dataclass
class SurveyPoint:
    "Ponto."
    name: str
    x: float = 0.0


class CADModelTopo(Base):
    "Docstring da classe com # hash."
    LIMITE = 5

    def __init__(self):
        super().__init__()
        self.survey_points = {}
        self.current_layer = "0"   # comentario final

    def _add(self, kind, pts, radius=0.0, closed=False):
        "Cria entidade."
        s = "texto com # dentro e 'aspas'"
        return s

    def add_survey_point(self, name, x, y, z=0.0, code="", desc="", marker=None):
        # comentario inteiro
        return name

    def only_doc(self):
        "So docstring."
'''
CMDS = '''ALIASES = {"LA": "LAYER", "PR": "PROPERTIES"}
EXT_COMMANDS = {"BLOCKS": "BLOCKS"}


class CommandManagerEx:
    def start(self, token):
        name = ALIASES.get(token)
        if name == "LAYER":
            return 1
        cmd = token.upper()
        if cmd in ("PAN", "P"):
            return 2
        if cmd == "COGOSTYLE":
            return 3
        up = token
        if up != "NAO_E_COMANDO_minusculo":
            return 4
        if up == "SOLID":
            return 5
'''
TOPO2 = '''T2_ALIASES = {"ST": "STRETCH", "STRETCH": "STRETCH", "FI": "FILLET", "FILLET": "FILLET", "SC": "SCALE", "SCALE": "SCALE"}
'''
F4 = '''F4_ALIASES = {"T": "TEXT", "TB": "TEXT", "TEXT": "TEXT", "MTEXT": "TEXT", "DAN": "DIMANG", "LAS": "CLOUD", "PLOT": "LAYOUT", "LAYOUT": "LAYOUT"}
'''
F3 = '''F3_ALIASES = {"DIMSTYLE": "DIMSTYLE", "ESTILOCOTA": "DIMSTYLE"}
'''
LISTUI = '''LIST_ALIASES = ("LI", "LIST", "LS")
'''
BASEMAP = '''def run(sub):
    if sub == "LIST":
        return 1
'''
SPACE = '''ARGCOMMANDS = {"BASEMAP", "OSNAP", "MULT"}
SELECTCMDS = {"ERASE", "MOVE", "COPY"}
'''
COORD = '''def f(h):
    if h == "W":
        return 1
    if h in ("N", "S", "E"):
        return 2
'''
DXFREAD = '''def g(name):
    if name == "HEADER":
        return 1
'''
RTK = '''SUBS = ("SETUP", "INFO")


def start(token):
    parts = token.split()
    if len(parts) > 1 and parts[0].upper() == "RTK" and parts[1].upper() in SUBS:
        return 1
    if parts[1].upper() == "FOO":
        return 2
'''
D2 = '''D2_ALIASES = {"EXPORTIMG": "EXPORT", "SHP": "SHP"}
'''
UI = '''from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtCore import Qt


def build(win):
    win.action("Abrir", win.on_open, "Ctrl+O")
    win.action("Salvar como", win.on_save, "Ctrl+Shift+S")
    win.action("Salvar", win.save, QKeySequence.StandardKey.Save)
    QShortcut(QKeySequence("Ctrl+8"), win, win.open_panel)
    key = Qt.Key.Key_F3
    other = Qt.Key.Key_F7
    esc = Qt.Key.Key_Escape
    return key, other, esc
'''
SELF = '''AUTOCAD_KEYS = ["Ctrl+C", "Ctrl+G", "F11"]
def x(cmd):
    if cmd == "JOIN":
        return 1
'''
TEST = '''def test_um():
    assert 1


class TestGrupo:
    def test_dois(self):
        assert 2
'''
EVIL_TEST = '''def test_x(cmd):
    assert cmd == "JOIN"
'''
APLICAR = '''def main(name):
    if name == "BREAK":
        return 1
'''
BACKUP_UI = '''def b(win):
    win.action("Grade", win.g, "Ctrl+G")
'''


def make_project(tmp):
    for d in ("model", "core", "ui", "tests", "_backup_old/ui", "space_v2/ui"):
        (tmp / d).mkdir(parents=True)
    files = {
        "main.py": "print('x')\n", "model/cad_model_topo.py": TOPO, "core/commands_ext.py": CMDS, "core/topo2_commands.py": TOPO2,
        "core/fase4_commands.py": F4, "core/fase3_commands.py": F3, "ui/list_ui.py": LISTUI, "ui/basemap_ui.py": BASEMAP, "core/space_rules.py": SPACE,
        "model/coordparse.py": COORD, "core/dxf_read.py": DXFREAD, "core/rtk_tools_cmd.py": RTK, "core/dimensor2_commands.py": D2, "ui/main_window.py": UI,
        "ui/space_key.py": "def k():\n    return 1\n", "space_v2/ui/space_key.py": "def k():\n    return 1\n", "condensar_vitacad.py": SELF, "aplicar_x.py": APLICAR,
        "tests/test_a.py": TEST, "tests/test_evil.py": EVIL_TEST, "_backup_old/ui/main_window.py": BACKUP_UI,
    }
    for rel, txt in files.items():
        (tmp / rel).write_text(txt, encoding="utf-8")
    (tmp / "core" / "commands_ext.py.bak.cogo").write_text("lixo")
    (tmp / "planta.dxf").write_bytes(b"0\nEOF\n")
    (tmp / "VitaCAD_mapa_parte01.txt").write_text("mapa antigo\n")
    return tmp


def run(tmp, *extra):
    return CV.main(["--root", str(tmp)] + list(extra))


def read(tmp, name):
    return (tmp / "VitaCAD_ref" / name).read_text(encoding="utf-8")


def rows(tmp):
    with open(tmp / "VitaCAD_ref" / "05_COMPAT_AUTOCAD.csv", encoding="utf-8-sig") as fh:
        return {r["alias"]: r for r in csv.DictReader(fh, delimiter=";")}


def cmds(tmp):
    with open(tmp / "VitaCAD_ref" / "06_COMANDOS_VITACAD.csv", encoding="utf-8-sig") as fh:
        return {r["comando"]: r for r in csv.DictReader(fh, delimiter=";")}


def test_strip_code_keeps_names_and_strings_and_valid_python():
    out = CV.strip_code(TOPO)
    assert "comentario" not in out and "Docstring" not in out and "Modelo topografico" not in out and "Cria entidade" not in out
    assert "\"texto com # dentro e 'aspas'\"" in out and "def _add(self, kind, pts, radius=0.0, closed=False):" in out
    assert "self.current_layer = \"0\"" in out and "def only_doc(self):\n        pass" in out
    tree = ast.parse(out)
    names = {n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    assert {"_add", "add_survey_point", "CADModelTopo", "SurveyPoint", "only_doc"} <= names
    assert "\n\n" not in out
    assert CV.strip_code("def f(:\n  # x\n\n  y\n") == "def f(:\n  # x\n  y"


def test_default_run_real_names_ignores_bak_dxf_oldmaps_and_backups(tmp_path, capsys):
    make_project(tmp_path)
    assert run(tmp_path) == 0
    out = tmp_path / "VitaCAD_ref"
    for n in ("00_INDICE.md", "01_SIMBOLOS.md", "02_COMANDOS.md", "03_NOMES.json", "04_TESTES.md", "06_COMANDOS_VITACAD.csv", "CODIGO_01.txt", "MANIFEST.json"):
        assert (out / n).exists(), n
    idx = read(tmp_path, "00_INDICE.md")
    assert "`model/cad_model_topo.py`" in idx and ".bak." not in idx and "planta.dxf" not in idx and "VitaCAD_mapa" not in idx and "v%s" % CV.VERSAO in idx
    assert "`_backup_old/ui/main_window.py` | " in idx and "[BACKUP/COPIA: fora de simbolos, codigo e evidencia]" in idx
    sym = read(tmp_path, "01_SIMBOLOS.md")
    assert "- class `CADModelTopo`(Base)" in sym and "def `_add`(self, kind, pts, radius=0.0, closed=False)" in sym and "_backup_old" not in sym
    assert "self.* no __init__: `survey_points`, `current_layer`" in sym
    nomes = json.loads(read(tmp_path, "03_NOMES.json"))
    assert nomes["versao_script"] == CV.VERSAO and nomes["arquivos"]["cadmodeltopo"] == ["model/cad_model_topo.py"]
    assert nomes["modulos"]["model.cad_model_topo"] == "model/cad_model_topo.py" and "_backup_old.ui.main_window" not in nomes["modulos"]
    sm = nomes["simbolos"]
    assert {e["nome"] for e in sm["addsurveypoint"]} == {"add_survey_point"} and any(e["nome"] == "_add" and e["tipo"] == "method" for e in sm["add"])
    code = read(tmp_path, "CODIGO_01.txt")
    assert "#### FILE model/cad_model_topo.py | ENXUTO" in code and "comentario inteiro" not in code and "_backup_old" not in code and "commands_ext.py.bak" not in code
    assert "Anexe ao novo chat" in capsys.readouterr().out
    run(tmp_path, "--incluir-backups")
    code = read(tmp_path, "CODIGO_01.txt")
    assert "#### FILE _backup_old/ui/main_window.py" in code and "DUPLICADO de" in code
    assert "_backup_old.ui.main_window" in json.loads(read(tmp_path, "03_NOMES.json"))["modulos"]


def test_evidence_excludes_self_aplicar_tests_and_backups(tmp_path):
    make_project(tmp_path)
    run(tmp_path, "--compat")
    r = rows(tmp_path)
    assert r["J"]["status"] == "AUSENTE_OU_NAO_DETECTADO" and r["BR"]["status"] == "AUSENTE_OU_NAO_DETECTADO"
    md = read(tmp_path, "05_COMPAT_AUTOCAD.md")
    assert "| Ctrl+C | Copiar | NAO_DETECTADO |" in md and "| F11 | Object snap tracking | NAO_DETECTADO |" in md and "| Ctrl+G | Grade | NAO_DETECTADO |" in md
    sec = read(tmp_path, "00_INDICE.md").split("## Arquivos que NAO contam como evidencia")[1]
    for rel in ("condensar_vitacad.py", "aplicar_x.py", "tests/test_evil.py", "_backup_old/ui/main_window.py"):
        assert "`%s`" % rel in sec
    run(tmp_path, "--compat", "--evidencia-excluir", "core/fase3_commands.py")
    assert "ESTILOCOTA" not in read(tmp_path, "06_COMANDOS_VITACAD.csv") and "DIMSTYLE" not in read(tmp_path, "06_COMANDOS_VITACAD.csv")


def test_evidence_levels_collisions_and_equivalences(tmp_path):
    make_project(tmp_path)
    run(tmp_path, "--compat")
    r = rows(tmp_path)
    assert r["ST"]["status"] == "COLISAO_ALIAS" and "ST->STRETCH" in r["ST"]["observacao"] and "STYLE" in r["ST"]["observacao"]
    assert r["FI"]["status"] == "COLISAO_ALIAS" and r["LAS"]["status"] == "COLISAO_ALIAS" and "LAS->CLOUD" in r["LAS"]["observacao"]
    assert r["SC"]["status"] == "IMPLEMENTADO" and r["SC"]["observacao"] == ""
    assert r["S"]["status"] == "IMPLEMENTADO" and "alias S nao registrado" in r["S"]["observacao"]
    assert r["T"]["status"] == "IMPLEMENTADO" and r["T"]["observacao"] == "" and r["TB"]["status"] == "IMPLEMENTADO" and r["TB"]["observacao"] == ""
    assert r["MT"]["status"] == "IMPLEMENTADO" and "alias MT nao registrado" in r["MT"]["observacao"]
    assert r["D"]["status"] == "IMPLEMENTADO" and "alias D nao registrado" in r["D"]["observacao"]
    assert r["LI"]["status"] == "IMPLEMENTADO" and r["LI"]["observacao"] == "" and "list_ui.py" in r["LI"]["onde"] and "basemap_ui" not in r["LI"]["onde"]
    assert r["LA"]["status"] == "IMPLEMENTADO" and r["PR"]["status"] == "IMPLEMENTADO"
    assert r["P"]["status"] == "IMPLEMENTADO_MEDIA" and "commands_ext.py" in r["P"]["onde"]
    assert r["SO"]["status"] == "POSSIVEL_FRACA" and "provavel falso positivo" in r["SO"]["observacao"]
    assert r["CYL"]["status"] == "FORA_DE_ESCOPO_3D" and r["PRINT"]["status"] == "IMPLEMENTADO"
    md = read(tmp_path, "05_COMPAT_AUTOCAD.md")
    assert "## Colisoes de alias" in md and "- `ST`: ST->STRETCH no VitaCAD (AutoCAD: STYLE)" in md and "COLISAO_ALIAS=3" in md


def test_v21_lists_are_medium_self_not_strong_and_do_not_pollute_targets(tmp_path):
    make_project(tmp_path)
    run(tmp_path, "--compat")
    c, r = cmds(tmp_path), rows(tmp_path)
    for name in ("ERASE", "MOVE", "COPY", "OSNAP", "BASEMAP", "MULT"):
        assert c[name]["forca"] == "MEDIA" and c[name]["alvo"] == "" and c[name]["arquivos"] == "core/space_rules.py", name
    assert r["OS"]["status"] == "IMPLEMENTADO_MEDIA" and "space_rules.py" in r["OS"]["onde"]
    a = CV.analyze("core/space_rules.py", SPACE)
    assert not a["alias_map"] and a["cmds_medium"] == {"BASEMAP", "OSNAP", "MULT", "ERASE", "MOVE", "COPY"}
    b = CV.analyze("ui/list_ui.py", 'LIST_ALIASES = ("LS", "LI", "LIST")\n')
    assert dict(b["alias_map"]) == {"LS": {"LIST"}, "LI": {"LIST"}, "LIST": {"LIST"}}


def test_v21_single_letters_and_dxf_sections_are_ignored(tmp_path):
    make_project(tmp_path)
    run(tmp_path, "--compat")
    c, r = cmds(tmp_path), rows(tmp_path)
    for name in ("W", "N", "S", "E", "P", "HEADER"):
        assert name not in c, name
    assert r["W"]["status"] == "AUSENTE_OU_NAO_DETECTADO"
    a = CV.analyze("x.py", 'ALIASES = {"E": "ERASE"}\ndef f(cmd, name):\n    if cmd == "E" or name == "ENDSEC" or name in ("N", "COPY"):\n        pass\n')
    assert dict(a["alias_map"]) == {"E": {"ERASE"}} and a["cmds_medium"] == {"COPY"}


def test_v21_sequence_dispatch_and_subs(tmp_path):
    make_project(tmp_path)
    run(tmp_path)
    c = cmds(tmp_path)
    assert c["RTK"]["forca"] == "MEDIA" and c["RTK"]["arquivos"] == "core/rtk_tools_cmd.py"
    assert c["SETUP"]["forca"] == "SUB" and c["INFO"]["forca"] == "SUB" and "FOO" not in c
    txt = read(tmp_path, "02_COMANDOS.md")
    assert "## Subcomandos declarados em constantes *SUBS" in txt and "- `core/rtk_tools_cmd.py`: INFO, SETUP" in txt
    assert "- `core/rtk_tools_cmd.py`: FOO" in txt.split("## Literais como argumento")[1]
    a = CV.analyze("y.py", "def s(parts, args):\n    if parts[0].upper() == 'ABC' or args[0] == 'DEF' or parts[1].upper() == 'GHI' or parts == 'JKL':\n        pass\n")
    assert a["cmds_medium"] == {"ABC", "DEF"} and a["cmds_weak"] == {"GHI", "JKL"}


def test_v21_alias_values_are_internal_targets_only(tmp_path):
    make_project(tmp_path)
    run(tmp_path, "--compat")
    c, r = cmds(tmp_path), rows(tmp_path)
    assert c["EXPORT"]["forca"] == "ALVO" and c["EXPORTIMG"]["forca"] == "FORTE" and c["EXPORT"]["arquivos"] == "core/dimensor2_commands.py"
    assert r["EXP"]["status"] == "IMPLEMENTADO_MEDIA" and "alvo interno" in r["EXP"]["observacao"]
    a = CV.analyze("z.py", 'D2_ALIASES = {"EXPORTIMG": "EXPORT"}\n')
    assert dict(a["alias_map"]) == {"EXPORTIMG": {"EXPORT"}} and a["targets"] == {"EXPORT"}


def test_shortcuts_with_labels_escape_and_standardkey(tmp_path):
    make_project(tmp_path)
    run(tmp_path, "--compat")
    md = read(tmp_path, "05_COMPAT_AUTOCAD.md")
    assert "| Ctrl+O | Abrir | DETECTADO | ui/main_window.py | Abrir |" in md
    assert "| Ctrl+S | Salvar | DETECTADO | ui/main_window.py | StandardKey.Save |" in md
    assert "| Ctrl+8 | QuickCalc | DETECTADO | ui/main_window.py | QKeySequence |" in md
    assert "| F3 | Object snap | DETECTADO |" in md and "| F7 | Grade | DETECTADO |" in md and "| Esc | Cancelar comando | DETECTADO |" in md
    c = read(tmp_path, "02_COMANDOS.md")
    assert "- `ui/main_window.py`: Ctrl+8 [QKeySequence], Ctrl+O [Abrir], Ctrl+S [StandardKey.Save], Ctrl+Shift+S [Salvar como], Esc, F3, F7" in c
    a = CV.analyze("k.py", "from PySide6.QtGui import QKeySequence\nx = [QKeySequence.StandardKey.Open, QKeySequence.StandardKey.Quit, Foo.Save, QKeySequence.StandardKey.Cancel]\n")
    assert set(a["shortcuts"]) == {"Ctrl+O", "Ctrl+Q", "Esc"}


def test_commands_csv_and_02_comandos_levels(tmp_path):
    make_project(tmp_path)
    run(tmp_path)
    rows_ = cmds(tmp_path)
    assert rows_["LI"]["forca"] == "FORTE" and rows_["LI"]["alvo"] == "LIST" and rows_["LI"]["arquivos"] == "ui/list_ui.py"
    assert rows_["COGOSTYLE"]["forca"] == "MEDIA" and rows_["PAN"]["forca"] == "MEDIA" and rows_["ST"]["alvo"] == "STRETCH"
    assert "SOLID" not in rows_ and "NAO_E_COMANDO_minusculo" not in rows_ and "JOIN" not in rows_ and "BREAK" not in rows_
    c = read(tmp_path, "02_COMANDOS.md")
    assert "## Aliases/nomes FORTES em `ui/list_ui.py`" in c and "- `LIST_ALIASES`: LI->LIST, LIST->LIST, LS->LIST" in c
    assert "- `core/commands_ext.py`: COGOSTYLE, LAYER, PAN" in c
    weak = c.split("## Literais como argumento")[1]
    assert "- `core/commands_ext.py`: SOLID" in weak and "- `ui/basemap_ui.py`: LIST" in weak


def test_exact_mode_and_exact_list(tmp_path):
    make_project(tmp_path)
    run(tmp_path, "--codigo", "exato")
    code = read(tmp_path, "CODIGO_01.txt")
    assert "INTEGRAL" in code and "comentario inteiro" in code and "Docstring da classe com # hash." in code
    run(tmp_path, "--exato", "core/commands_ext.py")
    code = read(tmp_path, "CODIGO_01.txt")
    assert "#### FILE core/commands_ext.py | INTEGRAL" in code and "#### FILE model/cad_model_topo.py | ENXUTO" in code
    run(tmp_path, "--codigo", "nenhum")
    assert not list((tmp_path / "VitaCAD_ref").glob("CODIGO_*.txt")) and (tmp_path / "VitaCAD_ref" / "03_NOMES.json").exists()


def test_parts_split_by_size(tmp_path):
    make_project(tmp_path)
    for i in range(40):
        (tmp_path / "core" / ("m%02d.py" % i)).write_text("\n".join("def f%d_%d(a, b):\n    return a + b + %d" % (i, j, j) for j in range(6)) + "\n")
    run(tmp_path, "--max-kb", "4")
    parts = sorted((tmp_path / "VitaCAD_ref").glob("CODIGO_*.txt"))
    assert len(parts) >= 3 and all(p.stat().st_size < 5200 for p in parts)
    run(tmp_path, "--max-kb", "900")
    assert len(list((tmp_path / "VitaCAD_ref").glob("CODIGO_*.txt"))) == 1


def test_autocad_table_integrity():
    aliases = CV.AUTOCAD_ALIASES
    assert len(aliases) >= 225 and all(len(t) == 3 and t[2] in ("CAD2D", "REF", "UI", "3D") for t in aliases)
    d = {a: c for a, c, _k in aliases}
    for a, c in (("L", "LINE"), ("PL", "PLINE"), ("REC", "RECTANG"), ("TR", "TRIM"), ("EX", "EXTEND"), ("SC", "SCALE"), ("DAN", "DIMANGULAR"), ("DDI", "DIMDIAMETER"),
                 ("LI", "LIST"), ("MA", "MATCHPROP"), ("TB", "TABLE"), ("XR", "XREF"), ("J", "JOIN"), ("BR", "BREAK"), ("P", "PAN"), ("ST", "STYLE"), ("FI", "FILTER")):
        assert d[a] == c, a
    names = [a for a, _c, _k in aliases]
    assert len(names) == len(set(names))
    assert CV.equivalent("TEXT", "MTEXT") and CV.equivalent("LAYOUT", "PLOT") and not CV.equivalent("STRETCH", "STYLE") and CV.equivalent("ARC", "ARC")


def test_left_info_unwraps_calls_and_subscripts():
    tree = ast.parse("a = parts[0].upper() == 'X'\nb = tok.strip().upper() in ('A',)\nc = self.cmd == 'Q'\nd = f(x) == 'Z'\ne = parts[1].lower() == 'Y'\nf = parts == 'W'")
    got = [CV._left_info(n.value.left) for n in tree.body]
    assert got == [("parts", 0), ("tok", None), ("cmd", None), (None, None), ("parts", 1), ("parts", None)]


def test_manifest_and_delta(tmp_path):
    make_project(tmp_path)
    run(tmp_path)
    prev = tmp_path.with_name(tmp_path.name + "_manifest_anterior.json")
    prev.write_text((tmp_path / "VitaCAD_ref" / "MANIFEST.json").read_text())
    (tmp_path / "core" / "commands_ext.py").write_text(CMDS + "\n# nova linha\nX = 1\n", encoding="utf-8")
    (tmp_path / "core" / "novo.py").write_text("def novo():\n    return 1\n")
    (tmp_path / "tests" / "test_a.py").unlink()
    run(tmp_path, "--delta", str(prev))
    d = read(tmp_path, "DELTA.md")
    assert "novos: `core/novo.py`" in d and "alterados: `core/commands_ext.py`" in d and "removidos: `tests/test_a.py`" in d
    idx = read(tmp_path, "00_INDICE.md")
    assert "`core/novo.py` | " in idx and "[NOVO]" in idx and "[ALTERADO]" in idx
    code = read(tmp_path, "CODIGO_01.txt")
    assert "core/novo.py" in code and "core/commands_ext.py" in code and "model/cad_model_topo.py" not in code


def test_verificar_reports_syntax_errors_and_zip(tmp_path, capsys):
    make_project(tmp_path)
    assert run(tmp_path, "--verificar") == 0
    (tmp_path / "core" / "quebrado.py").write_text("def f(:\n  pass\n")
    assert run(tmp_path, "--verificar") == 1
    assert "ERRO core/quebrado.py SyntaxError linha 1" in capsys.readouterr().out
    run(tmp_path, "--zip")
    z = zipfile.ZipFile(tmp_path / "VitaCAD_ref.zip")
    assert "00_INDICE.md" in z.namelist() and "03_NOMES.json" in z.namelist() and "06_COMANDOS_VITACAD.csv" in z.namelist()
    assert "ERROS DE SINTAXE" in read(tmp_path, "00_INDICE.md")


def test_decode_handles_bom_and_cp1252_and_crlf_and_big_binary_is_hashed_not_read(tmp_path):
    make_project(tmp_path)
    (tmp_path / "core" / "acento.py").write_bytes("NOME = 'a\u00e7\u00e3o'\r\n".encode("utf-8-sig"))
    (tmp_path / "core" / "latin.py").write_bytes("NOME = 'a\u00e7\u00e3o'\r\n".encode("cp1252"))
    (tmp_path / "GNSS").mkdir()
    (tmp_path / "GNSS" / "grande.atx").write_bytes(b"x" * 3000000)
    run(tmp_path, "--codigo", "exato")
    code = read(tmp_path, "CODIGO_01.txt")
    assert code.count("NOME = 'a\u00e7\u00e3o'") == 2 and "\r" not in code and "grande.atx" not in code
    assert "`GNSS/grande.atx` | 3000000 | 0 |" in read(tmp_path, "00_INDICE.md")
