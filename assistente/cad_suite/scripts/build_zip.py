"""Recompacta a suite: python scripts/build_zip.py (a partir da raiz)."""
import zipfile
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT.parent / "assistente_cad_suite.zip"

with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(ROOT.rglob("*")):
        if p.is_file():
            z.write(p, p.relative_to(ROOT.parent))
print(f"✔ zip gerado: {OUT}")
