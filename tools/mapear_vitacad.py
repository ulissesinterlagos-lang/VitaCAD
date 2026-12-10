#!/usr/bin/env python3
"""VitaCAD - mapeia a arvore e o conteudo da versao atual para analise.

Uso (dentro da pasta raiz do projeto, a que tem main.py e ui/):
    python mapear_vitacad.py                 # gera VitaCAD_mapa_parte01.txt, parte02... + VitaCAD_mapa_indice.txt
    python mapear_vitacad.py --root CAMINHO  # outra pasta
    python mapear_vitacad.py --max-kb 1200   # tamanho maximo de cada parte (padrao 1200 KB)
    python mapear_vitacad.py --so-indice     # apenas arvore, hashes e esqueleto (rapido, pequeno)

Anexe ao chat o INDICE e todas as PARTES. Nada e alterado no projeto.
"""
import argparse, ast, hashlib, os, pathlib, platform, re, sys

SKIP_DIRS = {"__pycache__", ".git", ".venv", "venv", "node_modules", ".pytest_cache", "build", "dist",
             ".idea", ".vscode", ".mypy_cache"}
TEXT_EXT = {".py", ".md", ".txt", ".json", ".toml", ".ini", ".cfg", ".qss", ".bat", ".ps1", ".csv", ".yml", ".yaml"}
BIN_NOTE = {".dxf", ".png", ".jpg", ".pdf", ".zip", ".gguf", ".pyc", ".exe", ".dll", ".ods", ".docx"}
MAX_FILE_KB = 600


def sha(b):
    return hashlib.sha1(b).hexdigest()[:10]


def outline(text):
    try:
        tree = ast.parse(text)
    except SyntaxError as e:
        return ["  !! SyntaxError linha %s: %s" % (e.lineno, e.msg)], set()
    out, imports = [], set()
    for n in tree.body:
        if isinstance(n, ast.ClassDef):
            bases = ", ".join(ast.unparse(b) for b in n.bases)
            out.append("  class %s(%s)  L%d-%d" % (n.name, bases, n.lineno, n.end_lineno))
            for m in n.body:
                if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    out.append("    def %s  L%d-%d" % (m.name, m.lineno, m.end_lineno))
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out.append("  def %s  L%d-%d" % (n.name, n.lineno, n.end_lineno))
        elif isinstance(n, ast.Assign):
            for t in n.targets:
                if isinstance(t, ast.Name) and t.id.isupper():
                    out.append("  const %s  L%d" % (t.id, n.lineno))
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            imports.update(a.name for a in n.names)
        elif isinstance(n, ast.ImportFrom) and n.module:
            imports.add(n.module + ("" if not n.names else ""))
            for a in n.names:
                imports.add(n.module + "." + a.name)
    return out, imports


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--max-kb", type=int, default=1200)
    ap.add_argument("--so-indice", action="store_true")
    a = ap.parse_args()
    root = pathlib.Path(a.root).resolve()
    if not (root / "ui").is_dir():
        sys.exit("Rode dentro da pasta raiz do projeto (a que contem ui\\) ou use --root. Atual: %s" % root)

    files = []
    for dp, dns, fns in os.walk(root):
        dns[:] = sorted(d for d in dns if d not in SKIP_DIRS)
        for fn in sorted(fns):
            p = pathlib.Path(dp) / fn
            files.append(p)

    idx = []
    idx.append("VITACAD - INDICE DA VERSAO ATUAL")
    idx.append("raiz: %s" % root)
    idx.append("python: %s | so: %s" % (sys.version.split()[0], platform.platform()))
    try:
        import PySide6
        idx.append("PySide6: %s" % PySide6.__version__)
    except Exception as e:
        idx.append("PySide6: nao importa (%s)" % e)
    for mod in ("llama_cpp", "serial", "pytest"):
        try:
            m = __import__(mod)
            idx.append("%s: %s" % (mod, getattr(m, "__version__", "ok")))
        except Exception:
            idx.append("%s: ausente" % mod)
    idx.append("")
    idx.append("== ARVORE (tamanho em bytes | linhas | sha1) ==")
    local_mods = {}
    entries = []
    for p in files:
        rel = p.relative_to(root).as_posix()
        raw = p.read_bytes()
        ext = p.suffix.lower()
        lines = raw.count(b"\n") + (1 if raw and not raw.endswith(b"\n") else 0) if ext in TEXT_EXT else 0
        idx.append("%-58s %9d %6d  %s" % (rel, len(raw), lines, sha(raw)))
        entries.append((rel, p, raw, ext))
        if ext == ".py":
            local_mods[rel[:-3].replace("/", ".")] = rel

    idx.append("")
    idx.append("== DUPLICATAS DE NOME (mesmo arquivo em pastas diferentes) ==")
    seen = {}
    for rel, *_ in entries:
        seen.setdefault(os.path.basename(rel), []).append(rel)
    dup = {k: v for k, v in seen.items() if len(v) > 1 and k != "__init__.py"}
    idx.extend("  %s: %s" % (k, ", ".join(v)) for k, v in sorted(dup.items())) if dup else idx.append("  nenhuma")

    idx.append("")
    idx.append("== ESQUELETO DOS .py (classes, funcoes, constantes, linhas) + imports locais ==")
    texts = {}
    for rel, p, raw, ext in entries:
        if ext != ".py":
            continue
        text = raw.decode("utf-8", errors="replace").replace("\r\n", "\n")
        texts[rel] = text
        out, imps = outline(text)
        loc = sorted(i for i in imps if i in local_mods or i.rsplit(".", 1)[0] in local_mods)
        idx.append("")
        idx.append("# %s  (%d linhas)" % (rel, text.count("\n") + 1))
        if loc:
            idx.append("  usa: " + ", ".join(loc))
        idx.extend(out)

    idx.append("")
    idx.append("== PONTOS CRITICOS (grep) ==")
    pats = [r"def _on_(new|open|save|print|import)", r"def import_dxf|def export_dxf", r"room_rect", r"file_ops|doc_ops|docfile_ops|dxf_read|plot_setup|print_dialog",
            r"setSceneRect|_ensure_scene_bounds|def zoom_extents|def zoom_window", r"Ctrl\+[NOPS]\b", r"class VitaCAD\w*Window", r"QGraphicsScene\(", r"CommandManager\w*\(",
            r"def (start|submit)\(self"]
    for pt in pats:
        rx = re.compile(pt)
        idx.append("")
        idx.append("[%s]" % pt)
        n = 0
        for rel, text in texts.items():
            for i, ln in enumerate(text.split("\n"), 1):
                if rx.search(ln):
                    idx.append("  %s:%d: %s" % (rel, i, ln.strip()[:150]))
                    n += 1
                    if n > 80:
                        break
            if n > 80:
                idx.append("  ... (truncado)")
                break

    (root / "VitaCAD_mapa_indice.txt").write_text("\n".join(idx) + "\n", encoding="utf-8")
    print("Indice: VitaCAD_mapa_indice.txt (%d arquivos)" % len(entries))
    if a.so_indice:
        return

    limit = a.max_kb * 1024
    part, buf, size = 1, [], 0

    def flush():
        nonlocal part, buf, size
        if not buf:
            return
        name = "VitaCAD_mapa_parte%02d.txt" % part
        (root / name).write_text("".join(buf), encoding="utf-8")
        print("Gerado:", name, "%d KB" % (size // 1024))
        part += 1
        buf, size = [], 0

    order = sorted(entries, key=lambda e: (0 if e[3] == ".py" and "/" not in e[0] else 1, e[0]))
    for rel, p, raw, ext in order:
        if rel.startswith("VitaCAD_mapa_"):
            continue
        if ext in BIN_NOTE or ext not in TEXT_EXT:
            blk = "\n===== FILE: %s | BINARIO/IGNORADO | %d bytes | %s =====\n" % (rel, len(raw), sha(raw))
        elif len(raw) > MAX_FILE_KB * 1024:
            blk = "\n===== FILE: %s | MUITO GRANDE (%d bytes) | %s | omitido =====\n" % (rel, len(raw), sha(raw))
        else:
            text = raw.decode("utf-8", errors="replace").replace("\r\n", "\n")
            blk = "\n===== FILE: %s | %d bytes | %s =====\n%s\n===== END FILE: %s =====\n" % (rel, len(raw), sha(raw), text, rel)
        if size and size + len(blk.encode("utf-8")) > limit:
            flush()
        buf.append(blk)
        size += len(blk.encode("utf-8"))
    flush()
    print("Pronto. Anexe VitaCAD_mapa_indice.txt e todas as VitaCAD_mapa_parteNN.txt ao chat.")


main()
