#!/usr/bin/env python3
"""Aplicador do Bloco IV-F (Tráfego: interseções, swept path, semáforo, DVP/DVU, LOS).
Uso: python aplicar_ivf.py [--check] [--reverter] [--dry-run]
"""
from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import sys
from pathlib import Path
from typing import List, Tuple


ROOT = Path(__file__).parent.resolve()
BACKUP_SUFFIX = ".bak.ivf"
LOG_FILE = ROOT / "aplicar_ivf.log"


# ============================================================
# Arquivos novos a criar
# ============================================================
NOVOS_ARQUIVOS: List[Tuple[str, str]] = [
    ("model/trafego.py", "model/trafego.py"),
    ("core/trafego_cmd.py", "core/trafego_cmd.py"),
    ("core/trafego_diag.py", "core/trafego_diag.py"),
    ("tests/test_trafego.py", "tests/test_trafego.py"),
    ("tests/test_trafego_cmd.py", "tests/test_trafego_cmd.py"),
    ("tests/test_trafego_diag.py", "tests/test_trafego_diag.py"),
]

# ============================================================
# Alterações em arquivos existentes (âncoras de uma linha)
# ============================================================
ALTERACOES: List[Tuple[str, str, str, str]] = [
    # (arquivo, anchor_old, anchor_new, descricao)
    # Âncoras pós-aplicação (estado atual do main.py após Bloco IV-F)
    (
        "main.py",
        '''    try:  # viaplacas
        from core import via_placas_cmd
        via_placas_cmd.install(win)
    except Exception as exc:
        print("VitaCAD VIA PLACA indisponivel:", exc)
    try:  # trafego (Bloco IV-F)
        from core import trafego_cmd
        trafego_cmd.install(win)
    except Exception as exc:
        print("VitaCAD TRAFEGO indisponivel:", exc)
    try:  # viaeixo''',
        '''    try:  # viaplacas
        from core import via_placas_cmd
        via_placas_cmd.install(win)
    except Exception as exc:
        print("VitaCAD VIA PLACA indisponivel:", exc)
    try:  # trafego (Bloco IV-F)
        from core import trafego_cmd
        trafego_cmd.install(win)
    except Exception as exc:
        print("VitaCAD TRAFEGO indisponivel:", exc)
    try:  # viaeixo''',
        "Verifica bloco trafego_cmd após via_placas_cmd (já aplicado)"
    ),
    (
        "main.py",
        '''    try:  # viasinaldiag
        from core import via_sinal_diag
        via_sinal_diag.install(win)
    except Exception as exc:
        print("VitaCAD VIA SINAL DIAG indisponivel:", exc)
    try:  # trafego_diag (Bloco IV-F - diagnóstico, embrulho mais externo)
        from core import trafego_diag
        trafego_diag.install(win)
    except Exception as exc:
        print("VitaCAD TRAFEGO DIAG indisponivel:", exc)
    win.show()''',
        '''    try:  # viasinaldiag
        from core import via_sinal_diag
        via_sinal_diag.install(win)
    except Exception as exc:
        print("VitaCAD VIA SINAL DIAG indisponivel:", exc)
    try:  # trafego_diag (Bloco IV-F - diagnóstico, embrulho mais externo)
        from core import trafego_diag
        trafego_diag.install(win)
    except Exception as exc:
        print("VitaCAD TRAFEGO DIAG indisponivel:", exc)
    win.show()''',
        "Verifica bloco trafego_diag antes de win.show() (já aplicado)"
    ),
]


def log(msg: str):
    print(msg)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(msg + "\n")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def backup_file(path: Path) -> Path:
    bak = path.with_suffix(path.suffix + BACKUP_SUFFIX)
    shutil.copy2(path, bak)
    log(f"Backup: {path} -> {bak}")
    return bak


def restore_backup(path: Path) -> bool:
    bak = path.with_suffix(path.suffix + BACKUP_SUFFIX)
    if bak.exists():
        shutil.copy2(bak, path)
        log(f"Restaurado: {bak} -> {path}")
        return True
    log(f"Backup não encontrado: {bak}")
    return False


def check_anchor(filepath: Path, anchor_old: str) -> bool:
    """Verifica se a âncora exata existe no arquivo."""
    content = filepath.read_text(encoding="utf-8")
    return anchor_old in content


def apply_patch(filepath: Path, anchor_old: str, anchor_new: str) -> bool:
    """Aplica patch substituindo anchor_old por anchor_new."""
    content = filepath.read_text(encoding="utf-8")
    if anchor_old not in content:
        log(f"ERRO: Âncora não encontrada em {filepath}")
        return False
    new_content = content.replace(anchor_old, anchor_new)
    if new_content == content:
        log(f"AVISO: Patch não alterou {filepath}")
        return False
    backup_file(filepath)
    filepath.write_text(new_content, encoding="utf-8")
    log(f"Aplicado: {filepath}")
    return True


def revert_patch(filepath: Path) -> bool:
    """Reverte usando backup."""
    return restore_backup(filepath)


def create_new_files(dry_run: bool = False) -> bool:
    """Cria arquivos novos (já existem no disco - este script valida)."""
    ok = True
    for rel_src, rel_dst in NOVOS_ARQUIVOS:
        dst = ROOT / rel_dst
        if not dst.exists():
            log(f"ERRO: Arquivo novo não encontrado: {dst}")
            ok = False
        else:
            log(f"OK: {dst} ({sha256_file(dst)[:12]})")
    return ok


def check_all() -> bool:
    """Verifica se todos os patches podem ser aplicados."""
    log("=== VERIFICAÇÃO (--check) ===")
    ok = True
    
    # Arquivos novos
    for _, rel_dst in NOVOS_ARQUIVOS:
        dst = ROOT / rel_dst
        if not dst.exists():
            log(f"FALTA: {dst}")
            ok = False
        else:
            log(f"EXISTE: {dst}")
    
    # Âncoras
    for filepath_rel, anchor_old, _, desc in ALTERACOES:
        fp = ROOT / filepath_rel
        if not fp.exists():
            log(f"ARQUIVO NÃO EXISTE: {fp}")
            ok = False
            continue
        if check_anchor(fp, anchor_old):
            log(f"ÂNCORA OK: {fp} - {desc}")
        else:
            log(f"ÂNCORA FALHOU: {fp} - {desc}")
            ok = False
    
    return ok


def apply_all(dry_run: bool = False) -> bool:
    """Aplica todos os patches."""
    log("=== APLICAÇÃO ===")
    ok = True
    
    # Arquivos novos (já criados pelo processo de entrega)
    if not create_new_files(dry_run):
        ok = False
    
    # Patches em arquivos existentes
    for filepath_rel, anchor_old, anchor_new, desc in ALTERACOES:
        fp = ROOT / filepath_rel
        if not check_anchor(fp, anchor_old):
            log(f"ERRO: Âncora não confere para {fp} - {desc}")
            ok = False
            continue
        if not dry_run:
            if not apply_patch(fp, anchor_old, anchor_new):
                ok = False
        else:
            log(f"[dry-run] Aplicaria: {fp} - {desc}")
    
    return ok


def revert_all() -> bool:
    """Reverte todos os patches."""
    log("=== REVERSÃO (--reverter) ===")
    ok = True
    
    # Reverte patches em ordem inversa
    for filepath_rel, _, _, desc in reversed(ALTERACOES):
        fp = ROOT / filepath_rel
        if not revert_patch(fp):
            log(f"ERRO ao reverter: {fp} - {desc}")
            ok = False
    
    # Remove arquivos novos (opcional - mantém por segurança)
    log("Arquivos novos mantidos (remover manualmente se desejado):")
    for _, rel_dst in NOVOS_ARQUIVOS:
        log(f"  {rel_dst}")
    
    return ok


def compile_check() -> bool:
    """Tenta compilar os módulos Python alterados."""
    log("=== COMPILAÇÃO (validação de sintaxe) ===")
    ok = True
    for filepath_rel, _, _, _ in ALTERACOES:
        fp = ROOT / filepath_rel
        try:
            with open(fp, "rb") as f:
                compile(f.read(), str(fp), "exec")
            log(f"OK sintaxe: {fp}")
        except SyntaxError as e:
            log(f"ERRO SINTAXE: {fp}: {e}")
            ok = False
    for _, rel_dst in NOVOS_ARQUIVOS:
        fp = ROOT / rel_dst
        try:
            with open(fp, "rb") as f:
                compile(f.read(), str(fp), "exec")
            log(f"OK sintaxe: {fp}")
        except SyntaxError as e:
            log(f"ERRO SINTAXE: {fp}: {e}")
            ok = False
    return ok


def main():
    parser = argparse.ArgumentParser(description="Aplicador Bloco IV-F (Tráfego)")
    parser.add_argument("--check", action="store_true", help="Apenas verifica âncoras e arquivos")
    parser.add_argument("--reverter", action="store_true", help="Reverte patches aplicados")
    parser.add_argument("--dry-run", action="store_true", help="Simula aplicação sem gravar")
    args = parser.parse_args()
    
    if args.check:
        ok = check_all()
        sys.exit(0 if ok else 1)
    
    if args.reverter:
        ok = revert_all()
        sys.exit(0 if ok else 1)
    
    # Aplicação normal
    ok = apply_all(dry_run=args.dry_run)
    if ok:
        ok = compile_check()
    
    if ok:
        log("SUCESSO: Bloco IV-F aplicado com sucesso.")
        log("Execute: python -m pytest tests/test_trafego.py tests/test_trafego_cmd.py tests/test_trafego_diag.py -v")
    else:
        log("FALHA: Verifique o log acima.")
    
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()