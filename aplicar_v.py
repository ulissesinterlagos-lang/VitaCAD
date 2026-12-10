#!/usr/bin/env python3
"""Aplicador do Bloco V (Integração suíte assistente_cad_suite).
Uso: python aplicar_v.py [--check] [--reverter] [--dry-run]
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
BACKUP_SUFFIX = ".bak.v"
LOG_FILE = ROOT / "aplicar_v.log"


# ============================================================
# Arquivos/diretórios novos a criar
# ============================================================
NOVOS_ARQUIVOS: List[Tuple[str, str]] = [
    ("assistente/cad_suite/", "assistente/cad_suite/"),  # diretório inteiro
    ("assistente/integration.py", "assistente/integration.py"),
    ("assistente/dsl_renderer.py", "assistente/dsl_renderer.py"),
    ("assistente/blocos_nativos.py", "assistente/blocos_nativos.py"),
    ("assistente/decision_log_persist.py", "assistente/decision_log_persist.py"),
    ("tests/test_assistente_integration.py", "tests/test_assistente_integration.py"),
]

# ============================================================
# Alterações em arquivos existentes (âncoras de uma linha)
# ============================================================
ALTERACOES: List[Tuple[str, str, str, str]] = [
    # (arquivo, anchor_old, anchor_new, descricao)
    # Âncoras pós-aplicação (estado atual do main.py após Bloco V)
    (
        "main.py",
        '''    try:  # trafego_diag (Bloco IV-F - diagnóstico, embrulho mais externo)
        from core import trafego_diag
        trafego_diag.install(win)
    except Exception as exc:
        print("VitaCAD TRAFEGO DIAG indisponivel:", exc)
    try:  # decision_log_persist (Bloco V - log de decisões)
        from assistente import decision_log_persist
        decision_log_persist.install(win)
    except Exception as exc:
        print("VitaCAD DECISION_LOG indisponivel:", exc)
    try:  # assistente_cad_suite integration (Bloco V)
        from assistente import integration
        integration.install(win)
    except Exception as exc:
        print("VitaCAD ASSISTENTE suite indisponivel:", exc)
    try:  # blocos nativos do assistente (Bloco V)
        from assistente import blocos_nativos
        blocos_nativos.install(win)
    except Exception as exc:
        print("VitaCAD BLOCOS NATIVOS indisponivel:", exc)
    try:  # dsl_renderer (Bloco V)
        from assistente import dsl_renderer
        dsl_renderer.install(win)
    except Exception as exc:
        print("VitaCAD DSL_RENDERER indisponivel:", exc)
    win.show()''',
        '''    try:  # trafego_diag (Bloco IV-F - diagnóstico, embrulho mais externo)
        from core import trafego_diag
        trafego_diag.install(win)
    except Exception as exc:
        print("VitaCAD TRAFEGO DIAG indisponivel:", exc)
    try:  # decision_log_persist (Bloco V - log de decisões)
        from assistente import decision_log_persist
        decision_log_persist.install(win)
    except Exception as exc:
        print("VitaCAD DECISION_LOG indisponivel:", exc)
    try:  # assistente_cad_suite integration (Bloco V)
        from assistente import integration
        integration.install(win)
    except Exception as exc:
        print("VitaCAD ASSISTENTE suite indisponivel:", exc)
    try:  # blocos nativos do assistente (Bloco V)
        from assistente import blocos_nativos
        blocos_nativos.install(win)
    except Exception as exc:
        print("VitaCAD BLOCOS NATIVOS indisponivel:", exc)
    try:  # dsl_renderer (Bloco V)
        from assistente import dsl_renderer
        dsl_renderer.install(win)
    except Exception as exc:
        print("VitaCAD DSL_RENDERER indisponivel:", exc)
    win.show()''',
        "Verifica 4 blocos try/except do Bloco V antes de win.show() (já aplicados)"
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


def sha256_dir(path: Path) -> str:
    """Hash de um diretório (ordena arquivos para determinismo)."""
    h = hashlib.sha256()
    for f in sorted(path.rglob("*")):
        if f.is_file():
            rel = f.relative_to(path)
            h.update(str(rel).encode())
            with open(f, "rb") as fp:
                for chunk in iter(lambda: fp.read(8192), b""):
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
    """Valida arquivos/diretórios novos."""
    ok = True
    for rel_src, rel_dst in NOVOS_ARQUIVOS:
        dst = ROOT / rel_dst
        if not dst.exists():
            log(f"ERRO: Arquivo/diretório novo não encontrado: {dst}")
            ok = False
        else:
            if dst.is_dir():
                log(f"OK: {dst}/ (dir hash: {sha256_dir(dst)[:12]})")
            else:
                log(f"OK: {dst} ({sha256_file(dst)[:12]})")
    return ok


def check_all() -> bool:
    """Verifica se todos os patches podem ser aplicados."""
    log("=== VERIFICAÇÃO (--check) ===")
    ok = True
    
    for _, rel_dst in NOVOS_ARQUIVOS:
        dst = ROOT / rel_dst
        if not dst.exists():
            log(f"FALTA: {dst}")
            ok = False
        else:
            log(f"EXISTE: {dst}")
    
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
    
    if not create_new_files(dry_run):
        ok = False
    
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
    
    for filepath_rel, _, _, desc in reversed(ALTERACOES):
        fp = ROOT / filepath_rel
        if not revert_patch(fp):
            log(f"ERRO ao reverter: {fp} - {desc}")
            ok = False
    
    log("Arquivos/diretórios novos mantidos (remover manualmente se desejado):")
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
    for rel_src, rel_dst in NOVOS_ARQUIVOS:
        if rel_src.endswith(".py"):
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
    parser = argparse.ArgumentParser(description="Aplicador Bloco V (Assistente CAD Suite)")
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
    
    ok = apply_all(dry_run=args.dry_run)
    if ok:
        ok = compile_check()
    
    if ok:
        log("SUCESSO: Bloco V aplicado com sucesso.")
        log("Execute: python -m pytest tests/test_assistente_integration.py -v")
    else:
        log("FALHA: Verifique o log acima.")
    
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()