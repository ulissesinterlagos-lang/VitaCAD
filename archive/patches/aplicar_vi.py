#!/usr/bin/env python3
"""Aplicador do Bloco VI (AJUDA/HELP com cobertura total).
Uso: python aplicar_vi.py [--check] [--reverter] [--dry-run]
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
BACKUP_SUFFIX = ".bak.vi"
LOG_FILE = ROOT / "aplicar_vi.log"


# ============================================================
# Arquivos novos a criar
# ============================================================
NOVOS_ARQUIVOS: List[Tuple[str, str]] = [
    ("tests/test_help_cobertura.py", "tests/test_help_cobertura.py"),
]

# ============================================================
# Alterações em arquivos existentes (âncoras de uma linha)
# ============================================================
ALTERACOES: List[Tuple[str, str, str, str]] = [
    # (arquivo, anchor_old, anchor_new, descricao)
    # Âncoras pós-aplicação (estado atual após Bloco VI)
    (
        "core/help.py",
        '''"""VitaCAD - dicionario centralizado de ajuda (AJUDA/HELP)."""
from __future__ import annotations

from core.cogo_cmd import HELP as COGO_HELP
from core.hgeohnor import HELP_HGEOHNOR

# Help strings for core commands (AutoCAD compatible)
CORE_HELP = {''',
        '''"""VitaCAD - dicionario centralizado de ajuda (AJUDA/HELP).
Estrutura: cada comando tem modo (ex.: "linha", "polilinha", "dialog") e exemplo de uso.
"""
from __future__ import annotations

from core.cogo_cmd import HELP as COGO_HELP
from core.hgeohnor import HELP_HGEOHNOR

# ============================================================
# 1. ESTRUTURA DE AJUDA COMPLETA (modo + exemplo + descricao)
# ============================================================

# Cada entrada: "COMANDO": {"modo": "...", "exemplo": "...", "descricao": "..."}
# Modos: "linha", "polilinha", "dialog", "dialog_janela", "selecao", "parametros", "json", "toggle", "arquivo", "dialog_janela"

CORE_HELP: dict[str, dict] = {''',
        "Substitui CORE_HELP por estrutura completa com modo+exemplo+descrição (já aplicado)"
    ),
    (
        "core/help.py",
        '''    for k, v in CORE_HELP.items():
        k_up = k.upper()
        if k_up not in ALL_HELP or not isinstance(ALL_HELP.get(k_up), dict) or "modo" not in ALL_HELP[k_up]:
            if isinstance(v, dict) and "modo" in v:
                ALL_HELP[k_up] = v
            elif isinstance(v, str):
                ALL_HELP[k_up] = {"modo": "legado", "exemplo": "", "descricao": v}''',
        '''    for k, v in CORE_HELP.items():
        k_up = k.upper()
        if k_up not in ALL_HELP or not isinstance(ALL_HELP.get(k_up), dict) or "modo" not in ALL_HELP[k_up]:
            if isinstance(v, dict) and "modo" in v:
                ALL_HELP[k_up] = v
            elif isinstance(v, str):
                ALL_HELP[k_up] = {"modo": "legado", "exemplo": "", "descricao": v}
        # Garante que ajuda LACUNAS existe
        if "AJUDA_LACUNAS" not in ALL_HELP:
            ALL_HELP["AJUDA_LACUNAS"] = {"modo": "dialog", "exemplo": "AJUDA LACUNAS", "descricao": "Lista comandos sem ajuda registrada."}''',
        "Garante AJUDA_LACUNAS no ALL_HELP (já aplicado)"
    ),
    (
        "core/cmd_catalog_extra.py",
        '''    "VIAEIXO": "Desenho ponto a ponto do eixo da via com fantasma: VIAEIXO (VIA EIXO) - clique vertices, Enter finaliza, Esc cancela (Bloco IV-B)",
}''',
        '''    "VIAEIXO": "Desenho ponto a ponto do eixo da via com fantasma: VIAEIXO (VIA EIXO) - clique vertices, Enter finaliza, Esc cancela (Bloco IV-B)",
    # Bloco IV-F - Tráfego
    "TRAFEGO": "Engenharia de tráfego: TRAFEGO DVU|DVP|LRV|LOS|SWEPT|SEMAFORO|INTERSECAO_VALIDAR|VEICULOS_LISTA|CAPACIDADE|DIAG|REFRESH",
    "TRAFEGO_DVU": "Verifica proibição de ultrapassagem (MBST Vol. IV)",
    "TRAFEGO_DVP": "Calcula DVP analítico (DNIT/ABNT)",
    "TRAFEGO_LRV": "Largura e cadência da LRV (MBST Vol. IV)",
    "TRAFEGO_LOS": "Nível de serviço (HCM/DNIT)",
    "TRAFEGO_SWEPT": "Swept path (veículos DNIT IPR 718)",
    "TRAFEGO_SEMAFORO": "Ciclo semafórico (Webster/CONTRAN)",
    "TRAFEGO_INTERSECAO_VALIDAR": "Valida geometria interseção (DNIT IPR 718)",
    "TRAFEGO_VEICULOS_LISTA": "Lista veículos de projeto DNIT",
    "TRAFEGO_CAPACIDADE": "Capacidade por faixa",
    "TRAFEGO_DIAG": "Diagnóstico interno",
    "TRAFEGO_REFRESH": "Reconstrói cena",
    # Bloco IV-G - Persistência
    "DECISION_LOG": "Log de decisões por projeto",
    "BLOCOS": "Blocos nativos do assistente (28)",
    "BLOCOS_LISTA": "Lista todos os 28 blocos",
    "BLOCOS_CATEGORIA": "Filtra por categoria",
    "BLOCOS_REGRA": "Blocos vinculados à regra",
    "BLOCOS_INSERIR": "Insere bloco com auditoria",
    "BLOCOS_INFO": "Detalhes do bloco",
    "DSLRENDER": "Renderiza DSL UC-001 no canvas",
    # Bloco V - Assistente
    "ASSISTENTE": "Suíte assistente_cad_suite: ASSISTENTE analisar_pedido|verificar_viabilidade|auditar_ambiente|auditar_caso_uc001|propor_correcoes|aplicar_correcao|orcar|gerar_dsl_uc001|registrar_decisao",
    "DECISION_LOG": "Log de decisões por projeto",
    "BLOCOS": "Blocos nativos do assistente (28)",
    "BLOCOS_LISTA": "Lista todos os 28 blocos",
    "BLOCOS_CATEGORIA": "Filtra por categoria",
    "BLOCOS_REGRA": "Blocos vinculados à regra",
    "BLOCOS_INSERIR": "Insere bloco com auditoria",
    "BLOCOS_INFO": "Detalhes do bloco",
    "DSLRENDER": "Renderiza DSL UC-001 no canvas",
    "DECISION_LOG": "Log de decisões por projeto",
    # Bloco VI - Ajuda
    "AJUDA_LACUNAS": "Lista comandos sem ajuda registrada",
}''',
        "Atualiza EXTRA_COMMANDS com comandos dos Blocos IV-F, IV-G, V e VI (já aplicado)"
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
    """Valida arquivos novos."""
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
    parser = argparse.ArgumentParser(description="Aplicador Bloco VI (AJUDA/HELP)")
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
        log("SUCESSO: Bloco VI aplicado com sucesso.")
        log("Execute: python -m pytest tests/test_help_cobertura.py -v")
    else:
        log("FALHA: Verifique o log acima.")
    
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()