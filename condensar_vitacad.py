#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""VitaCAD - condensador de codigo para referencia entre chats (v2.1). Nao altera nada no projeto.

PROBLEMA QUE RESOLVE: o 'mapa compactado' antigo tirava pontuacao (sublinhados, parenteses, dois-pontos) e o assistente escrevia patches com nomes
errados (`_add` virava `add`). Aqui os nomes saem REAIS (ast) e ha um dicionario nome-normalizado -> nome-real.

v2.0 (compatibilidade AutoCAD): o proprio script, mapear_vitacad.py, aplicar_*.py, diag_*.py, tests/, _backup*/, space_v2/ e extensions/exemplos/ nao
contam como evidencia; evidencia FORTE/MEDIA/FRACA; COLISAO_ALIAS; atalhos com rotulo; 06_COMANDOS_VITACAD.csv.

NOVIDADES DA v2.1 (corrige falsos positivos/negativos vistos no projeto real):
  * listas/tuplas/conjuntos que NAO se chamam *ALIASES (ex.: ARGCOMMANDS, SELECTCMDS, TEXTCOMMANDS) deixam de ser 'registro forte': viram evidencia
    MEDIA de cada nome, sem apontar para o primeiro elemento (antes: ERASE->COPY, OSNAP->BASEMAP);
  * tuplas *ALIASES apontam para o nome mais longo (LI, LIST, LS -> LIST);
  * valores de dicionarios de alias (ex.: EXPORTIMG->EXPORT) contam so como ALVO interno, nao como comando existente;
  * literais de uma letra (hemisferios N/S/E/W, etc.) so contam quando vem de dicionario de alias; secoes do DXF (HEADER, ENDSEC...) sao ignoradas;
  * despacho por sequencia: parts[0] / words[0] / tokens[0] == "RTK" e evidencia MEDIA (comando de 1a palavra); parts[1] e seguintes = subcomando (FRACA);
  * constantes *SUBS (ex.: SUBS = ("PPK", "PPP")) listam subcomandos (forca SUB no CSV);
  * atalhos de teclado via QKeySequence.StandardKey.Save/Open/New/Print/Undo/Redo/Copy/Cut/Paste/SelectAll/Quit/Cancel... sao reconhecidos.

Uso (na raiz do projeto, onde esta main.py):
    python condensar_vitacad.py --compat --zip       # padrao recomendado
    python condensar_vitacad.py --codigo exato       # codigo integral (ancoras de patch exigem texto exato)
    python condensar_vitacad.py --codigo nenhum      # so indices
    python condensar_vitacad.py --exato core/cogo.py,ui/cogo_install.py
    python condensar_vitacad.py --delta VitaCAD_ref/MANIFEST.json   # (guarde o MANIFEST anterior antes!)
    python condensar_vitacad.py --incluir-backups    # inclui _backup*/ e space_v2/ no codigo e nos simbolos
    python condensar_vitacad.py --evidencia-excluir "core/legado_*.py"   # exclui mais arquivos da evidencia
    python condensar_vitacad.py --verificar          # so checa a sintaxe e sai

Saidas (pasta VitaCAD_ref/): 00_INDICE.md, 01_SIMBOLOS.md, 02_COMANDOS.md, 03_NOMES.json, 04_TESTES.md, 05_COMPAT_AUTOCAD.md/.csv (com --compat),
06_COMANDOS_VITACAD.csv, CODIGO_NN.txt (partes de ate --max-kb), MANIFEST.json e DELTA.md (com --delta).
"""
from __future__ import annotations

import argparse
import ast
import collections
import csv
import datetime as dt
import fnmatch
import hashlib
import io
import json
import os
import pathlib
import platform
import re
import sys
import tokenize
import zipfile

VERSAO = "2.1"
SKIP_DIRS = {"__pycache__", ".git", ".venv", "venv", "node_modules", ".pytest_cache", "build", "dist", ".idea", ".vscode", ".mypy_cache", "VitaCAD_ref"}
SKIP_SUFFIX = (".pyc", ".bak", ".tmp", ".log", ".zip", ".dxf", ".dwg", ".png", ".jpg", ".pdf", ".gguf", ".exe", ".dll", ".ods", ".docx", ".gpkg", ".pos", ".obs")
SKIP_PREFIX = ("VITACAD_REF", "VitaCAD_mapa", "VitaCAD_compactado")
TEXT_EXT = {".py", ".md", ".txt", ".json", ".toml", ".ini", ".cfg", ".qss", ".bat", ".ps1", ".csv", ".yml", ".yaml"}
MAX_FILE_KB = 600
BACKUP_RX = re.compile(r"(^|/)(_backup[^/]*|space_v2)/")
EVID_EXCLUDE = ["condensar_vitacad.py", "mapear_vitacad.py", "aplicar_*.py", "diag_*.py", "tests/*", "*/tests/*", "extensions/exemplos/*"]
STRONG_VARS = {"name", "cmd", "command", "token", "cmdname", "tok", "h", "head", "first"}
SEQ_VARS = {"parts", "words", "toks", "tokens", "argv", "args"}
WEAK_VARS = {"up", "op", "sub", "t", "verb", "arg", "rest", "mode", "kind", "opt", "word"}
STOP_NAMES = {"HEADER", "ENDSEC", "EOF", "SECTION", "ENTITIES", "TABLES", "VERTEX", "SEQEND", "CLASSES", "OBJECTS"}
SHORTCUT_RX = re.compile(r"^((Ctrl|Shift|Alt|Meta)\+)+[A-Za-z0-9\[\]\\\-]+$|^F\d{1,2}$")
NAMES_RX = re.compile(r"ALIAS|NAMES$|COMMANDS?$|CMDS?$", re.I)
STRICT_ALIAS_RX = re.compile(r"ALIASES?$", re.I)
SUBS_RX = re.compile(r"SUBS$|SUBCOMMANDS?$", re.I)
CMD_RX = re.compile(r"^[A-Z][A-Z0-9_\-]{0,30}$")
KEY_ATTR = {"Key_Escape": "Esc"}
STD_KEYS = {"Save": "Ctrl+S", "Open": "Ctrl+O", "New": "Ctrl+N", "Print": "Ctrl+P", "Undo": "Ctrl+Z", "Redo": "Ctrl+Y", "Copy": "Ctrl+C", "Cut": "Ctrl+X",
            "Paste": "Ctrl+V", "SelectAll": "Ctrl+A", "Quit": "Ctrl+Q", "Cancel": "Esc", "NextChild": "Ctrl+Tab", "PreviousChild": "Ctrl+Shift+Tab",
            "HelpContents": "F1", "Find": "Ctrl+F"}


def norm(n: str) -> str:
    return str(n).replace("_", "").lower()


def sha1_bytes(b: bytes) -> str:
    return hashlib.sha1(b).hexdigest()[:10]


def decode(raw: bytes) -> str:
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def is_backup(rel: str) -> bool:
    return bool(BACKUP_RX.search(rel))


def matches(rel: str, patterns) -> bool:
    return any(fnmatch.fnmatch(rel, p) or fnmatch.fnmatch(os.path.basename(rel), p) for p in patterns)


# ----------------------------------------------------------------------------- varredura
def scan(root: pathlib.Path):
    files = []
    for dp, dns, fns in os.walk(root):
        dns[:] = sorted(d for d in dns if d not in SKIP_DIRS)
        for fn in sorted(fns):
            p = pathlib.Path(dp) / fn
            rel = p.relative_to(root).as_posix()
            if fn.startswith(SKIP_PREFIX) or any(s in fn for s in (".bak.", ".tmp")) or fn.endswith(SKIP_SUFFIX):
                continue
            ext = p.suffix.lower()
            if ext in TEXT_EXT:
                raw = p.read_bytes()
                text = decode(raw).replace("\r\n", "\n")
                digest, size = sha1_bytes(raw), len(raw)
                lines = text.count("\n") + (0 if not text or text.endswith("\n") else 1)
            else:
                h, size = hashlib.sha1(), 0
                with open(p, "rb") as fh:
                    for chunk in iter(lambda: fh.read(1 << 20), b""):
                        h.update(chunk)
                        size += len(chunk)
                digest, text, lines = h.hexdigest()[:10], None, 0
            files.append({"rel": rel, "bytes": size, "sha1": digest, "ext": ext, "text": text, "lines": lines, "backup": is_backup(rel)})
    return files


def module_name(rel: str) -> str:
    return rel[:-3].replace("/", ".") if rel.endswith(".py") else rel


# ----------------------------------------------------------------------------- analise AST
def _sig(node) -> str:
    try:
        a = ast.unparse(node.args)
    except Exception:                                           # noqa: BLE001
        a = "..."
    r = ""
    if getattr(node, "returns", None) is not None:
        try:
            r = " -> " + ast.unparse(node.returns)
        except Exception:                                       # noqa: BLE001
            pass
    return "(%s)%s" % (a, r)


def _dec(node) -> list:
    out = []
    for d in getattr(node, "decorator_list", []):
        try:
            out.append("@" + ast.unparse(d))
        except Exception:                                       # noqa: BLE001
            out.append("@?")
    return out


def _preview(v, n=90) -> str:
    try:
        s = ast.unparse(v)
    except Exception:                                           # noqa: BLE001
        return "?"
    s = " ".join(s.split())
    return s if len(s) <= n else s[:n - 3] + "..."


def _left_info(node):
    """(nome da variavel, indice constante) por tras de x, x.upper(), x.strip().upper(), x[0], x[1].lower(), self.x."""
    idx = None
    for _ in range(8):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            node = node.func.value
        elif isinstance(node, ast.Subscript):
            sl = node.slice
            if idx is None and isinstance(sl, ast.Constant) and isinstance(sl.value, int):
                idx = sl.value
            node = node.value
        else:
            break
    if isinstance(node, ast.Name):
        return node.id, idx
    if isinstance(node, ast.Attribute):
        return node.attr, idx
    return None, idx


def _base_name(node):
    return _left_info(node)[0]


def _str_values(c):
    if isinstance(c, ast.Constant) and isinstance(c.value, str):
        return [c.value]
    if isinstance(c, (ast.Tuple, ast.List, ast.Set)):
        return [e.value for e in c.elts if isinstance(e, ast.Constant) and isinstance(e.value, str)]
    return []


def _good_cmd(v: str) -> bool:
    return bool(CMD_RX.match(v)) and len(v) > 1 and v not in STOP_NAMES


def analyze(rel: str, text: str) -> dict:
    out = {"rel": rel, "classes": [], "functions": [], "consts": [], "imports": [], "alias_dicts": {}, "alias_map": collections.defaultdict(set), "targets": set(),
           "subs": set(), "cmds_medium": set(), "cmds_weak": set(), "shortcuts": {}, "tests": [], "error": None}
    try:
        tree = ast.parse(text)
    except SyntaxError as exc:
        out["error"] = "SyntaxError linha %s: %s" % (exc.lineno, exc.msg)
        return out
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            cl = {"name": node.name, "bases": [_preview(b, 40) for b in node.bases], "lineno": node.lineno, "end": getattr(node, "end_lineno", node.lineno),
                  "methods": [], "attrs": [], "class_attrs": []}
            for m in node.body:
                if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    cl["methods"].append({"name": m.name, "sig": _sig(m), "lineno": m.lineno, "end": getattr(m, "end_lineno", m.lineno), "dec": _dec(m),
                                          "async": isinstance(m, ast.AsyncFunctionDef)})
                    if m.name == "__init__":
                        for sub in ast.walk(m):
                            if isinstance(sub, (ast.Assign, ast.AnnAssign)):
                                tg = sub.targets if isinstance(sub, ast.Assign) else [sub.target]
                                for t in tg:
                                    if isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id == "self" and t.attr not in cl["attrs"]:
                                        cl["attrs"].append(t.attr)
                elif isinstance(m, (ast.Assign, ast.AnnAssign)):
                    tg = m.targets if isinstance(m, ast.Assign) else [m.target]
                    for t in tg:
                        if isinstance(t, ast.Name) and m.value is not None:
                            cl["class_attrs"].append("%s = %s" % (t.id, _preview(m.value, 60)))
            out["classes"].append(cl)
            if node.name.startswith("Test"):
                out["tests"] += ["%s.%s" % (node.name, m["name"]) for m in cl["methods"] if m["name"].startswith("test")]
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out["functions"].append({"name": node.name, "sig": _sig(node), "lineno": node.lineno, "end": getattr(node, "end_lineno", node.lineno), "dec": _dec(node)})
            if node.name.startswith("test"):
                out["tests"].append(node.name)
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            tg = node.targets if isinstance(node, ast.Assign) else [node.target]
            for t in tg:
                if not (isinstance(t, ast.Name) and node.value is not None):
                    continue
                nm = t.id
                out["consts"].append({"name": nm, "lineno": node.lineno, "preview": _preview(node.value)})
                if not (NAMES_RX.search(nm) or SUBS_RX.search(nm)):
                    continue
                try:
                    v = ast.literal_eval(node.value)
                except Exception:                               # noqa: BLE001
                    continue
                if isinstance(v, dict) and NAMES_RX.search(nm):
                    d = {str(k): str(x) for k, x in v.items() if isinstance(x, (str, int))}
                    out["alias_dicts"][nm] = d
                    for k, x in d.items():
                        if CMD_RX.match(k):
                            out["alias_map"][k.upper()].add(str(x).upper())
                        if CMD_RX.match(str(x)):
                            out["targets"].add(str(x).upper())
                elif isinstance(v, (list, tuple, set, frozenset)):
                    items = [s for s in v if isinstance(s, str) and CMD_RX.match(s)]
                    if SUBS_RX.search(nm):
                        out["subs"].update(s.upper() for s in items if len(s) > 1)
                    elif STRICT_ALIAS_RX.search(nm) and items:
                        canon = max(items, key=lambda s: (len(s), s))
                        out["alias_dicts"][nm] = {s: canon for s in items}
                        for s in items:
                            out["alias_map"][s.upper()].add(canon.upper())
                    else:
                        out["cmds_medium"].update(s.upper() for s in items if _good_cmd(s))
        elif isinstance(node, ast.Import):
            out["imports"] += [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module:
            out["imports"] += [node.module + "." + a.name for a in node.names] + [node.module]
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare):
            nm, idx = _left_info(node.left)
            if nm in STRONG_VARS or (nm in SEQ_VARS and idx == 0):
                bucket = "cmds_medium"
            elif nm in WEAK_VARS or nm in SEQ_VARS:
                bucket = "cmds_weak"
            else:
                bucket = None
            if bucket:
                for c in node.comparators:
                    out[bucket].update(v.upper() for v in _str_values(c) if _good_cmd(v))
        elif isinstance(node, ast.Call):
            consts = [a.value for a in node.args if isinstance(a, ast.Constant) and isinstance(a.value, str)]
            keys = [c for c in consts if SHORTCUT_RX.match(c)]
            if keys:
                label = next((c for c in consts if not SHORTCUT_RX.match(c) and len(c) > 1), "")
                if not label:
                    try:
                        label = ast.unparse(node.func)[:30]
                    except Exception:                           # noqa: BLE001
                        label = ""
                for k in keys:
                    out["shortcuts"].setdefault(k, label)
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and SHORTCUT_RX.match(node.value):
            out["shortcuts"].setdefault(node.value, "")
        elif isinstance(node, ast.Attribute):
            if re.fullmatch(r"Key_F\d{1,2}", node.attr):
                out["shortcuts"].setdefault(node.attr.replace("Key_", ""), "")
            elif node.attr in KEY_ATTR:
                out["shortcuts"].setdefault(KEY_ATTR[node.attr], "")
            elif node.attr in STD_KEYS and isinstance(node.value, ast.Attribute) and node.value.attr == "StandardKey":
                out["shortcuts"].setdefault(STD_KEYS[node.attr], "StandardKey." + node.attr)
    return out


# ----------------------------------------------------------------------------- limpeza do codigo (sem perder nomes)
def strip_code(text: str) -> str:
    """Remove docstrings, comentarios e linhas em branco. Nunca altera nomes, pontuacao ou o codigo executavel."""
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return "\n".join(ln for ln in text.split("\n") if ln.strip())
    lines = text.split("\n")
    drop, repl = set(), {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                a, b = first.lineno, getattr(first, "end_lineno", first.lineno)
                if len(node.body) == 1 and not isinstance(node, ast.Module):
                    repl[a] = " " * first.col_offset + "pass"
                    drop.update(range(a + 1, b + 1))
                else:
                    drop.update(range(a, b + 1))
    cut = {}
    try:
        for tok in tokenize.generate_tokens(io.StringIO(text).readline):
            if tok.type == tokenize.COMMENT:
                cut[tok.start[0]] = tok.start[1]
    except (tokenize.TokenError, IndentationError):
        pass
    out = []
    for i, ln in enumerate(lines, 1):
        if i in drop:
            continue
        if i in repl:
            out.append(repl[i])
            continue
        if i in cut:
            ln = ln[:cut[i]].rstrip()
        if ln.strip():
            out.append(ln.rstrip())
    return "\n".join(out) + "\n"


# ----------------------------------------------------------------------------- tabela AutoCAD 2024 (guia de atalhos)
# (alias, comando, categoria): CAD2D | REF (xref/dados/nuvem/geo) | UI | 3D (fora de escopo: solidos, malhas, superficies, render, camera)
_AC = """
A ARC CAD2D|Z ZOOM CAD2D|W WBLOCK CAD2D|S STRETCH CAD2D|X EXPLODE CAD2D|E ERASE CAD2D|D DIMSTYLE CAD2D|C CIRCLE CAD2D|R REDRAW CAD2D|F FILLET CAD2D
V VIEW CAD2D|T MTEXT CAD2D|G GROUP CAD2D|B BLOCK CAD2D|H HATCH CAD2D|J JOIN CAD2D|M MOVE CAD2D|I INSERT CAD2D|O OFFSET CAD2D|L LINE CAD2D|P PAN CAD2D|Q QSAVE CAD2D
AA AREA CAD2D|ADC ADCENTER UI|AL ALIGN CAD2D|AP APPLOAD UI|AR ARRAY CAD2D|ARR ACTRECORD UI|ARM ACTUSERMESSAGE UI|ARU ACTUSERINPUT UI|ARS ACTSTOP UI|ATI ATTIPEDIT CAD2D|ATT ATTDEF CAD2D|ATE ATTEDIT CAD2D
BC BCLOSE CAD2D|BE BEDIT CAD2D|BH HATCH CAD2D|BO BOUNDARY CAD2D|BR BREAK CAD2D|BS BSAVE CAD2D|BVS BVSTATE CAD2D
CAM CAMERA 3D|CBAR CONSTRAINTBAR UI|CH PROPERTIES UI|CHA CHAMFER CAD2D|CHK CHECKSTANDARDS UI|CLI COMMANDLINE UI|COL COLOR CAD2D|CO COPY CAD2D|CT CTABLESTYLE CAD2D|CUBE NAVVCUBE 3D|CYL CYLINDER 3D
DAN DIMANGULAR CAD2D|DAR DIMARC CAD2D|DBA DIMBASELINE CAD2D|DBC DBCONNECT REF|DCE DIMCENTER CAD2D|DCO DIMCONTINUE CAD2D|DCON DIMCONSTRAINT CAD2D|DDA DIMDISASSOCIATE CAD2D
DDI DIMDIAMETER CAD2D|DED DIMEDIT CAD2D|DI DIST CAD2D|DIV DIVIDE CAD2D|DJL DIMJOGLINE CAD2D|DJO DIMJOGGED CAD2D|DL DATALINK REF|DLU DATALINKUPDATE REF|DO DONUT CAD2D|DOR DIMORDINATE CAD2D
DOV DIMOVERRIDE CAD2D|DR DRAWORDER CAD2D|DRA DIMRADIUS CAD2D|DRE DIMREASSOCIATE CAD2D|DRM DRAWINGRECOVERY UI|DS DSETTINGS UI|DT TEXT CAD2D|DV DVIEW 3D|DX DATAEXTRACTION REF
ED DDEDIT CAD2D|EL ELLIPSE CAD2D|EPDF EXPORTPDF CAD2D|ER EXTERNALREFERENCES REF|EX EXTEND CAD2D|EXIT QUIT UI|EXP EXPORT CAD2D|EXT EXTRUDE 3D
FI FILTER CAD2D|FS FSMODE CAD2D|FSHOT FLATSHOT 3D|GCON GEOCONSTRAINT CAD2D|GD GRADIENT CAD2D|GEO GEOGRAPHICLOCATION REF|HE HATCHEDIT CAD2D|HI HIDE 3D
IAD IMAGEADJUST REF|IAT IMAGEATTACH REF|ICL IMAGECLIP REF|ID ID CAD2D|IM IMAGE REF|IMP IMPORT CAD2D|IN INTERSECT 3D|INF INTERFERE 3D|IO INSERTOBJ REF|JOG DIMJOGGED CAD2D
LA LAYER CAD2D|LAS LAYERSTATE CAD2D|LE QLEADER CAD2D|LEN LENGTHEN CAD2D|LESS MESHSMOOTHLESS 3D|LI LIST CAD2D|LO LAYOUT CAD2D|LT LINETYPE CAD2D|LTS LTSCALE CAD2D|LW LWEIGHT CAD2D
MA MATCHPROP CAD2D|MAT MATERIALS 3D|ME MEASURE CAD2D|MEA MEASUREGEOM CAD2D|MI MIRROR CAD2D|ML MLINE CAD2D|MLA MLEADERALIGN CAD2D|MLC MLEADERCOLLECT CAD2D|MLD MLEADER CAD2D|MLE MLEADEREDIT CAD2D
MLS MLEADERSTYLE CAD2D|MO PROPERTIES UI|MORE MESHSMOOTHMORE 3D|MS MSPACE CAD2D|MSM MARKUP UI|MT MTEXT CAD2D|MV MVIEW CAD2D|NORTH GEOGRAPHICLOCATION REF|NSHOT NEWSHOT 3D|NVIEW NEWVIEW CAD2D
OP OPTIONS UI|ORBIT 3DORBIT 3D|OS OSNAP UI|PA PASTESPEC CAD2D|PAR PARAMETERS CAD2D|PARAM BPARAMETER CAD2D|PATCH SURFPATCH 3D|PC POINTCLOUD REF|PCATTACH POINTCLOUDATTACH REF|PCINDEX POINTCLOUDINDEX REF
PE PEDIT CAD2D|PL PLINE CAD2D|PO POINT CAD2D|POFF HIDEPALETTES UI|POL POLYGON CAD2D|PON SHOWPALETTES UI|PR PROPERTIES UI|PRE PREVIEW CAD2D|PRINT PLOT CAD2D|PS PSPACE CAD2D|PSOLID POLYSOLID 3D|PU PURGE CAD2D|PYR PYRAMID 3D
QC QUICKCALC UI|QCUI QUICKCUI UI|QP QUICKPROPERTIES UI|QSAVE QSAVE CAD2D|QVD QVDRAWING UI|QVDC QVDRAWINGCLOSE UI|QVL QVLAYOUT UI|QVLC QVLAYOUTCLOSE UI
RA REDRAWALL CAD2D|RC RENDERCROP 3D|RE REGEN CAD2D|REA REGENALL CAD2D|REC RECTANG CAD2D|REG REGION CAD2D|REN RENAME CAD2D|REV REVOLVE 3D|RO ROTATE CAD2D|RP RENDERPRESETS 3D|RPR RPREF 3D|RR RENDER 3D|RW RENDERWIN 3D
SC SCALE CAD2D|SCR SCRIPT CAD2D|SEC SECTION 3D|SET SETVAR CAD2D|SHA SHADEMODE 3D|SL SLICE 3D|SN SNAP UI|SO SOLID CAD2D|SP SPELL CAD2D|SPE SPLINEDIT CAD2D|SPL SPLINE CAD2D|SPLANE SECTIONPLANE 3D|SPLAY SEQUENCEPLAY 3D
SSM SHEETSET UI|ST STYLE CAD2D|STA STANDARDS UI|SU SUBTRACT 3D|TA TEXTALIGN CAD2D|TB TABLE CAD2D|TEDIT TEXTEDIT CAD2D|TH THICKNESS 3D|TI TILEMODE CAD2D|TO TOOLBAR UI|TOL TOLERANCE CAD2D|TOR TORUS 3D|TP TOOLPALETTES UI
TR TRIM CAD2D|TS TABLESTYLE CAD2D|UC UCSMAN CAD2D|UN UNITS CAD2D|UNHIDE UNISOLATEOBJECTS CAD2D|UNI UNION 3D|VGO VIEWGO CAD2D|VP DDVPOINT 3D|VPLAY VIEWPLAY 3D|VS VSCURRENT 3D|VSM VISUALSTYLES 3D
WE WEDGE 3D|WHEEL NAVSWHEEL 3D|XA XATTACH REF|XB XBIND REF|XC XCLIP REF|XL XLINE CAD2D|XR XREF REF|ZEBRA ANALYSISZEBRA 3D|ZIP ETRANSMIT UI
"""
AUTOCAD_ALIASES = []
for _chunk in _AC.replace("\n", "|").split("|"):
    _p = _chunk.split()
    if len(_p) == 3:
        AUTOCAD_ALIASES.append(tuple(_p))

# comando AutoCAD -> nomes de destino do VitaCAD que contam como equivalentes
ALIAS_EQUIV = {
    "MTEXT": {"TEXT", "MTEXT"}, "TEXT": {"TEXT", "MTEXT"}, "AREA": {"AREACALC", "AREA"}, "DIMSTYLE": {"DSTYLE", "DIMSTYLE"}, "DIMANGULAR": {"DIMANG", "DIMANGULAR"},
    "DIMBASELINE": {"DIMBASE", "DIMBASELINE"}, "DIMCONTINUE": {"DIMCONT", "DIMCONTINUE"}, "DIMORDINATE": {"DIMORD", "DIMORDINATE"}, "PLOT": {"LAYOUT", "PLOT"},
    "PSPACE": {"LAYOUT", "PSPACE"}, "MSPACE": {"LAYOUT", "MSPACE"}, "POINTCLOUD": {"CLOUD", "POINTCLOUD"}, "TABLE": {"TEXT", "TABLE"}, "QSAVE": {"DXFOUT", "SAVE", "QSAVE"},
    "RECTANG": {"RECTANG", "RECT"}, "LAYOUT": {"LAYOUT"},
}

AUTOCAD_KEYS = [
    ("F1", "Ajuda"), ("F2", "Janela de texto"), ("F3", "Object snap"), ("F4", "3D osnap"), ("F5", "Isoplano"), ("F6", "UCS dinamico"), ("F7", "Grade"), ("F8", "Ortho"),
    ("F9", "Snap"), ("F10", "Polar"), ("F11", "Object snap tracking"), ("F12", "Dynamic input"),
    ("Ctrl+D", "Coordenadas"), ("Ctrl+G", "Grade"), ("Ctrl+E", "Ciclar isoplanos"), ("Ctrl+F", "Osnaps correntes"), ("Ctrl+H", "Pick style"),
    ("Ctrl+Shift+H", "Ocultar paletas"), ("Ctrl+I", "Coords"), ("Ctrl+Shift+I", "Infer constraints"),
    ("Ctrl+0", "Clean screen"), ("Ctrl+1", "Propriedades"), ("Ctrl+2", "Design Center"), ("Ctrl+3", "Tool palette"), ("Ctrl+4", "Sheet set"), ("Ctrl+8", "QuickCalc"), ("Ctrl+9", "Linha de comando"),
    ("Ctrl+C", "Copiar"), ("Ctrl+X", "Recortar"), ("Ctrl+V", "Colar"), ("Ctrl+Shift+C", "Copiar com ponto base"), ("Ctrl+Shift+V", "Colar como bloco"),
    ("Ctrl+Z", "Desfazer"), ("Ctrl+Y", "Refazer"), ("Ctrl+[", "Cancelar comando"), ("Esc", "Cancelar comando"),
    ("Ctrl+N", "Novo"), ("Ctrl+S", "Salvar"), ("Ctrl+O", "Abrir"), ("Ctrl+P", "Plotar"), ("Ctrl+Tab", "Proximo desenho"), ("Ctrl+Shift+Tab", "Desenho anterior"),
    ("Ctrl+PgUp", "Aba anterior"), ("Ctrl+PgDown", "Proxima aba"), ("Ctrl+Q", "Sair"), ("Ctrl+A", "Selecionar tudo"),
]


def _norm_key(k: str) -> str:
    return k.lower().replace(" ", "").replace("control", "ctrl").replace("escape", "esc").replace("pageup", "pgup").replace("pagedown", "pgdown")


def equivalent(target: str, cmd: str) -> bool:
    return target == cmd or target in ALIAS_EQUIV.get(cmd, ())


def collect_evidence(results: dict, excluded) -> dict:
    """strong: nome -> [(arquivo, alvo)]; medium/weak/targets/subs: nome -> {arquivos}; keys: tecla -> [(arquivo, rotulo)]."""
    ev = {"strong": collections.defaultdict(list), "medium": collections.defaultdict(set), "weak": collections.defaultdict(set),
          "targets": collections.defaultdict(set), "subs": collections.defaultdict(set), "keys": collections.defaultdict(list), "excluded": sorted(excluded)}
    for rel, r in results.items():
        if rel in excluded:
            continue
        for k, targets in r["alias_map"].items():
            for t in sorted(targets):
                ev["strong"][k].append((rel, t))
        for name, bucket in (("cmds_medium", "medium"), ("cmds_weak", "weak"), ("targets", "targets"), ("subs", "subs")):
            for c in r[name]:
                ev[bucket][c].add(rel)
        for k, lab in r["shortcuts"].items():
            ev["keys"][_norm_key(k)].append((rel, lab))
    return ev


def compat_report(ev: dict) -> tuple:
    rows = []
    strong, medium, weak, targets, subs = ev["strong"], ev["medium"], ev["weak"], ev["targets"], ev["subs"]

    def files_of(*buckets, names):
        out = set()
        for b in buckets:
            for n in names:
                out |= b.get(n, set())
        return sorted(out)[:3]

    for alias, cmd, cat in AUTOCAD_ALIASES:
        sa, sc = strong.get(alias, []), strong.get(cmd, [])
        files, note = [], ""
        if sa or sc:
            ok = any(equivalent(t, cmd) for _f, t in sa)
            files = sorted({f for f, _t in sa + sc})[:3]
            if sc or ok:
                st = "IMPLEMENTADO"
                if sa and not ok:
                    note = "alias do VitaCAD diverge: %s->%s" % (alias, sa[0][1])
                elif sc and not sa:
                    note = "comando existe; alias %s nao registrado" % alias
            else:
                st = "COLISAO_ALIAS"
                note = "%s->%s no VitaCAD (AutoCAD: %s)" % (alias, sa[0][1], cmd)
        elif alias in medium or cmd in medium:
            st, files, note = "IMPLEMENTADO_MEDIA", files_of(medium, names=(alias, cmd)), "despacho por literal ou lista de nomes; confirmar"
        elif alias in targets or cmd in targets:
            st, files, note = "IMPLEMENTADO_MEDIA", files_of(targets, names=(alias, cmd)), "so como alvo interno de outro alias; confirmar"
        elif alias in weak or cmd in weak or alias in subs or cmd in subs:
            st, files = "POSSIVEL_FRACA", files_of(weak, subs, names=(alias, cmd))
            note = "so como argumento/subcomando; provavel falso positivo"
        else:
            st = "FORA_DE_ESCOPO_3D" if cat == "3D" else "AUSENTE_OU_NAO_DETECTADO"
        rows.append({"alias": alias, "comando": cmd, "categoria": cat, "status": st, "onde": ";".join(files), "observacao": note})
    krows = []
    for k, desc in AUTOCAD_KEYS:
        hits = ev["keys"].get(_norm_key(k), [])
        w = sorted({f for f, _l in hits})[:3]
        labels = sorted({l for _f, l in hits if l})[:3]
        krows.append({"tecla": k, "funcao_autocad": desc, "status": "DETECTADO" if hits else "NAO_DETECTADO", "onde": ";".join(w), "uso_no_vitacad": " | ".join(labels)})
    return rows, krows


def commands_rows(ev: dict) -> list:
    acc = collections.defaultdict(lambda: {"forca": set(), "arquivos": set(), "alvos": set()})
    for k, lst in ev["strong"].items():
        for f, t in lst:
            acc[k]["forca"].add("FORTE")
            acc[k]["arquivos"].add(f)
            acc[k]["alvos"].add(t)
    for bucket, forca in (("medium", "MEDIA"), ("targets", "ALVO"), ("subs", "SUB")):
        for k, fs in ev[bucket].items():
            acc[k]["forca"].add(forca)
            acc[k]["arquivos"].update(fs)
    order = {"FORTE": 0, "MEDIA": 1, "ALVO": 2, "SUB": 3}
    rows = []
    for k in sorted(acc):
        f = sorted(acc[k]["forca"], key=order.get)[0]
        rows.append({"comando": k, "forca": f, "alvo": "|".join(sorted(acc[k]["alvos"])), "arquivos": ";".join(sorted(acc[k]["arquivos"])[:4])})
    return rows


# ----------------------------------------------------------------------------- escrita
class Parts:
    def __init__(self, out: pathlib.Path, prefix: str, max_kb: int):
        self.out, self.prefix, self.limit, self.n, self.buf, self.size, self.names = out, prefix, max_kb * 1024, 0, [], 0, []

    def add(self, block: str):
        b = len(block.encode("utf-8"))
        if self.buf and self.size + b > self.limit:
            self.flush()
        self.buf.append(block)
        self.size += b

    def flush(self):
        if not self.buf:
            return
        self.n += 1
        name = "%s_%02d.txt" % (self.prefix, self.n)
        (self.out / name).write_text("".join(self.buf), encoding="utf-8")
        self.names.append(name)
        self.buf, self.size = [], 0


def build(root: pathlib.Path, args) -> int:
    files = scan(root)
    pyfiles = [f for f in files if f["ext"] == ".py"]
    results, errors = {}, []
    for f in pyfiles:
        r = analyze(f["rel"], f["text"])
        results[f["rel"]] = r
        if r["error"]:
            errors.append((f["rel"], r["error"]))
    if args.verificar:
        for rel, e in errors:
            print("ERRO", rel, e)
        print("%d arquivo(s) .py, %d com erro de sintaxe." % (len(pyfiles), len(errors)))
        return 1 if errors else 0
    use_backups = args.incluir_backups
    shown = {rel: r for rel, r in results.items() if use_backups or not is_backup(rel)}
    evid_patterns = EVID_EXCLUDE + [p.strip() for p in (args.evidencia_excluir or "").split(",") if p.strip()]
    excluded = {rel for rel in results if matches(rel, evid_patterns) or is_backup(rel)}
    out = root / args.saida
    out.mkdir(exist_ok=True)
    for old in out.glob("*"):
        if old.is_file() and old.name.startswith(("00_", "01_", "02_", "03_", "04_", "05_", "06_", "CODIGO_", "MANIFEST", "DELTA")):
            old.unlink()
    manifest = {f["rel"]: {"sha1": f["sha1"], "bytes": f["bytes"], "lines": f["lines"]} for f in files}
    prev = {}
    if args.delta and os.path.isfile(args.delta):
        prev = json.loads(pathlib.Path(args.delta).read_text(encoding="utf-8"))
    added = sorted(set(manifest) - set(prev))
    removed = sorted(set(prev) - set(manifest))
    changed = sorted(k for k in manifest if k in prev and prev[k].get("sha1") != manifest[k]["sha1"])
    only = set(added) | set(changed) if args.delta else None
    stamp = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    ev = collect_evidence(results, excluded)
    # ---- 00 indice
    L = ["# VITACAD - REFERENCIA DO CODIGO (nomes REAIS)", "", "Gerado em %s por condensar_vitacad.py v%s | raiz: %s" % (stamp, VERSAO, root), "",
         "REGRA PARA O ASSISTENTE: use SEMPRE os nomes deste documento e de 03_NOMES.json. Sublinhados, maiusculas e pontuacao sao parte do nome "
         "(`_add` != `add`, `cad_model_topo.py` != `cadmodeltopo.py`). Em duvida, consulte 03_NOMES.json antes de escrever codigo ou ancora de patch.",
         "Leia estes arquivos com read_file (leitura direta); a busca por trechos pode devolver texto sem pontuacao.", "",
         "## Ambiente", "- python %s | %s" % (sys.version.split()[0], platform.platform())]
    for mod in ("PySide6", "ezdxf", "shapely", "pyproj", "numpy", "laspy", "reportlab", "docx", "llama_cpp", "serial", "pytest"):
        try:
            m = __import__(mod)
            L.append("- %s %s" % (mod, getattr(m, "__version__", "ok")))
        except Exception:                                       # noqa: BLE001
            L.append("- %s: ausente" % mod)
    L += ["", "## Arvore (caminho | bytes | linhas | sha1)"]
    for f in files:
        mark = "" if only is None else (" [NOVO]" if f["rel"] in added else (" [ALTERADO]" if f["rel"] in changed else ""))
        if f["backup"]:
            mark += " [BACKUP/COPIA: fora de simbolos, codigo e evidencia]" if not use_backups else " [BACKUP/COPIA]"
        L.append("- `%s` | %d | %d | %s%s" % (f["rel"], f["bytes"], f["lines"], f["sha1"], mark))
    dup = collections.defaultdict(list)
    for f in files:
        dup[os.path.basename(f["rel"])].append(f["rel"])
    d2 = {k: v for k, v in dup.items() if len(v) > 1 and k != "__init__.py"}
    L += ["", "## Nomes de arquivo repetidos em pastas diferentes"] + (["- `%s`: %s" % (k, ", ".join(v)) for k, v in sorted(d2.items())] or ["- nenhum"])
    mods = {module_name(r): r for r in shown}
    L += ["", "## Grafo de imports locais (modulo -> modulos do projeto)"]
    for rel, r in shown.items():
        loc = sorted({i for i in r["imports"] if i in mods and mods[i] != rel})
        if loc:
            L.append("- `%s` -> %s" % (module_name(rel), ", ".join("`%s`" % x for x in loc)))
    L += ["", "## Arquivos que NAO contam como evidencia de comando/atalho", "- " + (", ".join("`%s`" % x for x in ev["excluded"]) or "nenhum")]
    if errors:
        L += ["", "## ERROS DE SINTAXE"] + ["- `%s`: %s" % e for e in errors]
    if args.delta:
        L += ["", "## Delta desde %s" % args.delta, "- novos: %d | alterados: %d | removidos: %d" % (len(added), len(changed), len(removed))]
        L += ["- removido: `%s`" % r for r in removed]
    (out / "00_INDICE.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    # ---- 01 simbolos
    S = ["# SIMBOLOS (classes, metodos, funcoes, constantes) - nomes e assinaturas reais", ""]
    for rel, r in shown.items():
        if only is not None and rel not in only:
            continue
        if not (r["classes"] or r["functions"] or r["consts"]):
            continue
        S += ["", "## `%s`  (%d linhas)" % (rel, next(f["lines"] for f in files if f["rel"] == rel))]
        for c in r["classes"]:
            S.append("- class `%s`(%s) L%d-%d" % (c["name"], ", ".join(c["bases"]), c["lineno"], c["end"]))
            if c["class_attrs"]:
                S.append("  - atributos de classe: " + "; ".join("`%s`" % a for a in c["class_attrs"][:12]))
            if c["attrs"]:
                S.append("  - self.* no __init__: " + ", ".join("`%s`" % a for a in c["attrs"][:40]))
            for m in c["methods"]:
                S.append("  - %sdef `%s`%s L%d-%d%s" % ("async " if m["async"] else "", m["name"], m["sig"], m["lineno"], m["end"], ("  " + " ".join(m["dec"])) if m["dec"] else ""))
        for fn in r["functions"]:
            S.append("- def `%s`%s L%d-%d%s" % (fn["name"], fn["sig"], fn["lineno"], fn["end"], ("  " + " ".join(fn["dec"])) if fn["dec"] else ""))
        for k in r["consts"][:40]:
            S.append("- const `%s` L%d = %s" % (k["name"], k["lineno"], k["preview"]))
    (out / "01_SIMBOLOS.md").write_text("\n".join(S) + "\n", encoding="utf-8")
    # ---- 02 comandos
    C = ["# COMANDOS, ALIASES E ATALHOS DETECTADOS (por AST)", "",
         "Forca da evidencia: FORTE = chave de dicionario *ALIASES ou tupla/conjunto *ALIASES; MEDIA = despacho (name/cmd/command/token/tok/h/head/first ou parts[0]/words[0]/tokens[0] "
         "== ou in literal) ou lista de nomes (*COMMANDS/*NAMES/*CMDS); ALVO = so valor de um dicionario de alias; SUB = constante *SUBS; "
         "FRACA = literal comparado com up/op/sub/t/verb/arg ou parts[1]: costuma ser subcomando. Arquivos de evidencia excluidos: veja 00_INDICE.md.", ""]
    for rel, r in results.items():
        if rel in excluded or not r["alias_dicts"]:
            continue
        C.append("## Aliases/nomes FORTES em `%s`" % rel)
        for nm, d in r["alias_dicts"].items():
            C.append("- `%s`: %s" % (nm, ", ".join("%s->%s" % (k, v) for k, v in sorted(d.items()))))
    C += ["", "## Despacho por literal / listas de nomes (MEDIA) por arquivo"]
    for rel, r in results.items():
        if rel not in excluded and r["cmds_medium"]:
            C.append("- `%s`: %s" % (rel, ", ".join(sorted(r["cmds_medium"]))))
    C += ["", "## Subcomandos declarados em constantes *SUBS"]
    for rel, r in results.items():
        if rel not in excluded and r["subs"]:
            C.append("- `%s`: %s" % (rel, ", ".join(sorted(r["subs"]))))
    C += ["", "## Literais como argumento/subcomando (FRACA) por arquivo"]
    for rel, r in results.items():
        if rel not in excluded and r["cmds_weak"]:
            C.append("- `%s`: %s" % (rel, ", ".join(sorted(r["cmds_weak"]))))
    C += ["", "## Atalhos de teclado por arquivo (tecla [rotulo da acao])"]
    for rel, r in results.items():
        if rel not in excluded and r["shortcuts"]:
            C.append("- `%s`: %s" % (rel, ", ".join("%s%s" % (k, (" [%s]" % l) if l else "") for k, l in sorted(r["shortcuts"].items()))))
    (out / "02_COMANDOS.md").write_text("\n".join(C) + "\n", encoding="utf-8")
    # ---- 03 nomes
    arq = collections.defaultdict(list)
    for f in files:
        if f["ext"] == ".py" and (use_backups or not f["backup"]):
            arq[norm(os.path.basename(f["rel"])[:-3])].append(f["rel"])
    simb = collections.defaultdict(list)

    def reg(nome, tipo, onde, linha):
        if args.nomes_todos or nome != norm(nome) or nome.lower() != nome:
            simb[norm(nome)].append({"nome": nome, "tipo": tipo, "onde": onde, "linha": linha})
    for rel, r in shown.items():
        for c in r["classes"]:
            reg(c["name"], "class", rel, c["lineno"])
            for m in c["methods"]:
                reg(m["name"], "method", "%s:%s" % (rel, c["name"]), m["lineno"])
            for a in c["attrs"]:
                reg(a, "attr", "%s:%s" % (rel, c["name"]), c["lineno"])
        for fn in r["functions"]:
            reg(fn["name"], "def", rel, fn["lineno"])
        for k in r["consts"]:
            reg(k["name"], "const", rel, k["lineno"])
    nomes = {"gerado_em": stamp, "versao_script": VERSAO, "regra": "chave = nome normalizado (sem '_' e minusculo); valor = lista de nomes REAIS. Use o nome real.",
             "arquivos": {k: v for k, v in sorted(arq.items())}, "modulos": {module_name(r): r for r in sorted(shown)},
             "simbolos": {k: v for k, v in sorted(simb.items())}}
    (out / "03_NOMES.json").write_text(json.dumps(nomes, ensure_ascii=False, indent=1), encoding="utf-8")
    # ---- 04 testes
    T = ["# TESTES (nomes por arquivo)", ""]
    for rel, r in shown.items():
        if r["tests"]:
            T.append("- `%s` (%d): %s" % (rel, len(r["tests"]), ", ".join(r["tests"])))
    (out / "04_TESTES.md").write_text("\n".join(T) + "\n", encoding="utf-8")
    # ---- 05 compat / 06 comandos
    crows = commands_rows(ev)
    with open(out / "06_COMANDOS_VITACAD.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=["comando", "forca", "alvo", "arquivos"], delimiter=";")
        w.writeheader()
        w.writerows(crows)
    if args.compat:
        rows, krows = compat_report(ev)
        cnt = collections.Counter(r["status"] for r in rows)
        M = ["# COMPATIBILIDADE COM O AUTOCAD 2024 (guia de atalhos) - v%s" % VERSAO, "",
             "Metodo: status por DETECCAO em AST, com evidencia em niveis. IMPLEMENTADO = alias/comando registrado como CHAVE de dicionario/tupla de alias (forte); "
             "IMPLEMENTADO_MEDIA = despacho por literal, lista de nomes ou so alvo interno (confirmar); COLISAO_ALIAS = o alias existe mas aponta para outro comando; "
             "POSSIVEL_FRACA = so como argumento/subcomando (provavel falso positivo); AUSENTE_OU_NAO_DETECTADO = pode existir por menu/UI: conferir antes de implementar; "
             "FORA_DE_ESCOPO_3D = nao se aplica a um CAD 2D.",
             "Arquivos fora da evidencia: o proprio script, mapear_vitacad.py, aplicar_*.py, diag_*.py, tests/, _backup*/, space_v2/, extensions/exemplos/.", "",
             "Resumo: " + ", ".join("%s=%d" % kv for kv in sorted(cnt.items())), ""]
        col = [r for r in rows if r["status"] == "COLISAO_ALIAS"]
        M += ["## Colisoes de alias (decidir: manter o alias do VitaCAD ou adotar o do AutoCAD)", ""]
        M += ["- `%(alias)s`: %(observacao)s" % r for r in col] or ["- nenhuma"]
        notes = [r for r in rows if r["status"] == "IMPLEMENTADO" and r["observacao"]]
        M += ["", "## Comando existe, alias do AutoCAD diferente ou ausente", ""] + (["- `%(alias)s` (%(comando)s): %(observacao)s" % r for r in notes] or ["- nenhum"])
        M += ["", "## Aliases e comandos", "", "| Alias | Comando | Cat. | Status | Onde | Observacao |", "|---|---|---|---|---|---|"]
        for r in rows:
            M.append("| %(alias)s | %(comando)s | %(categoria)s | %(status)s | %(onde)s | %(observacao)s |" % r)
        M += ["", "## Teclas e atalhos", "", "| Tecla | Funcao no AutoCAD | Status | Onde | Uso no VitaCAD (rotulo) |", "|---|---|---|---|---|"]
        for r in krows:
            M.append("| %(tecla)s | %(funcao_autocad)s | %(status)s | %(onde)s | %(uso_no_vitacad)s |" % r)
        (out / "05_COMPAT_AUTOCAD.md").write_text("\n".join(M) + "\n", encoding="utf-8")
        with open(out / "05_COMPAT_AUTOCAD.csv", "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.DictWriter(fh, fieldnames=["alias", "comando", "categoria", "status", "onde", "observacao"], delimiter=";")
            w.writeheader()
            w.writerows(rows)
    # ---- codigo
    parts = Parts(out, "CODIGO", args.max_kb)
    exatos = [p.strip() for p in (args.exato or "").split(",") if p.strip()]
    seen_hash = {}
    if args.codigo != "nenhum":
        order = sorted(files, key=lambda f: (0 if f["ext"] == ".py" else 1, f["rel"]))
        for f in order:
            if f["text"] is None or (only is not None and f["rel"] not in only) or (f["backup"] and not use_backups):
                continue
            if f["bytes"] > MAX_FILE_KB * 1024:
                parts.add("\n#### FILE %s | MUITO GRANDE (%d bytes) omitido | sha1 %s\n" % (f["rel"], f["bytes"], f["sha1"]))
                continue
            key = (f["sha1"], os.path.basename(f["rel"]))
            if key in seen_hash and key[1] != "__init__.py":
                parts.add("\n#### FILE %s | DUPLICADO de %s (mesmo conteudo) | sha1 %s\n" % (f["rel"], seen_hash[key], f["sha1"]))
                continue
            seen_hash[key] = f["rel"]
            exact = args.codigo == "exato" or matches(f["rel"], exatos) or f["ext"] != ".py"
            body = f["text"] if exact else strip_code(f["text"])
            parts.add("\n#### FILE %s | %s | %d linhas | sha1 %s\n%s%s#### END FILE %s\n" % (f["rel"], "INTEGRAL" if exact else "ENXUTO (sem comentarios/docstrings)", f["lines"], f["sha1"],
                                                                                     body, "" if body.endswith("\n") else "\n", f["rel"]))
        parts.flush()
    (out / "MANIFEST.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    if args.delta:
        D = ["# DELTA", "", "- novos: " + (", ".join("`%s`" % x for x in added) or "-"), "- alterados: " + (", ".join("`%s`" % x for x in changed) or "-"),
             "- removidos: " + (", ".join("`%s`" % x for x in removed) or "-")]
        (out / "DELTA.md").write_text("\n".join(D) + "\n", encoding="utf-8")
    names = sorted(p.name for p in out.glob("*") if p.is_file())
    total = sum((out / n).stat().st_size for n in names)
    print("condensar_vitacad v%s | pasta %s: %d arquivo(s), %.1f KB no total." % (VERSAO, out, len(names), total / 1024.0))
    for n in names:
        print("  %-28s %8.1f KB" % (n, (out / n).stat().st_size / 1024.0))
    if errors:
        print("ATENCAO: %d arquivo(s) com erro de sintaxe (veja 00_INDICE.md)." % len(errors))
    if args.zip:
        zp = root / "VitaCAD_ref.zip"
        with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
            for n in names:
                z.write(out / n, n)
        print("ZIP: %s (%.1f KB)" % (zp, zp.stat().st_size / 1024.0))
    print("Anexe ao novo chat: 00_INDICE.md, 01_SIMBOLOS.md, 02_COMANDOS.md, 03_NOMES.json, 04_TESTES.md, 06_COMANDOS_VITACAD.csv%s e todos os CODIGO_NN.txt."
          % (", 05_COMPAT_AUTOCAD.md" if args.compat else ""))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Condensa o codigo do VitaCAD com nomes reais para referencia entre chats.")
    ap.add_argument("--root", default=".")
    ap.add_argument("--saida", default="VitaCAD_ref")
    ap.add_argument("--codigo", choices=["nenhum", "enxuto", "exato"], default="enxuto")
    ap.add_argument("--exato", default="", help="lista de arquivos/padroes (virgula) incluidos integralmente")
    ap.add_argument("--max-kb", type=int, default=900)
    ap.add_argument("--compat", action="store_true")
    ap.add_argument("--delta", default="")
    ap.add_argument("--nomes-todos", action="store_true", help="03_NOMES.json com todos os simbolos (padrao: so os com sublinhado/maiuscula)")
    ap.add_argument("--incluir-backups", action="store_true", help="inclui _backup*/ e space_v2/ no codigo, simbolos e nomes")
    ap.add_argument("--evidencia-excluir", default="", help="padroes (virgula) de arquivos extras que nao contam como evidencia de comando/atalho")
    ap.add_argument("--zip", action="store_true")
    ap.add_argument("--verificar", action="store_true")
    args = ap.parse_args(argv)
    root = pathlib.Path(args.root).resolve()
    if not (root / "main.py").exists():
        print("AVISO: main.py nao encontrado em %s; confirme que esta na raiz do projeto." % root)
    return build(root, args)


if __name__ == "__main__":
    sys.exit(main())
