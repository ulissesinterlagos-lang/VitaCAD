#!/usr/bin/env python3
"""Aplicador da correção MMQ (Mínimos Quadrados) - Bloco VII item 1.
Uso: python aplicar_mmq.py [--check] [--reverter] [--dry-run]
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
BACKUP_SUFFIX = ".bak.mmq"
LOG_FILE = ROOT / "aplicar_mmq.log"


# ============================================================
# Arquivos alterados
# ============================================================
ALTERACOES: List[Tuple[str, str, str, str]] = [
    # (arquivo, anchor_old, anchor_new, descricao)
    (
        "model/mmq.py",
        '''    def add_distance(self, from_idx: int, to_idx: int, distance: float, sigma: float = 0.003, weight: float = None):
        """Adiciona observação de distância.
        Se weight não for fornecido, calcula como 1/sigma^2."""
        if weight is None:
            weight = 1.0 / (sigma * sigma) if sigma > 0 else 1.0
        obs = Observation(
            from_idx=from_idx, to_idx=to_idx,
            obs_type='distance', value=distance,
            weight=weight, sigma=sigma
        )
        self.observations.append(obs)''',
        '''    def add_distance(self, from_idx: int, to_idx: int, distance: float, sigma: float = 0.003, weight: float = None):
        """Adiciona observação de distância.
        Se weight não for fornecido (None), calcula como 1/sigma^2.
        Se weight=1.0 (valor padrão) e sigma for fornecido, usa sigma para calcular o peso."""
        if weight is None or (weight == 1.0 and sigma is not None and sigma > 0):
            weight = 1.0 / (sigma * sigma) if sigma > 0 else 1.0
        obs = Observation(
            from_idx=from_idx, to_idx=to_idx,
            obs_type='distance', value=distance,
            weight=weight, sigma=sigma
        )
        self.observations.append(obs)''',
        "add_distance: usa sigma para calcular peso quando weight=1.0 (placeholder)"
    ),
    (
        "model/mmq.py",
        '''    def add_azimuth(self, from_idx: int, to_idx: int, azimuth_deg: float, sigma: float = 5.0, weight: float = None):
        """Adiciona observação de azimute (graus).
        Se weight não for fornecido, calcula como 1/sigma^2 (sigma em graus)."""
        if weight is None:
            sigma_rad = math.radians(sigma) if sigma > 0 else math.radians(5.0)
            weight = 1.0 / (sigma_rad * sigma_rad) if sigma_rad > 0 else 1.0
        obs = Observation(
            from_idx=from_idx, to_idx=to_idx,
            obs_type='azimuth', value=azimuth_deg,
            weight=weight, sigma=sigma
        )
        self.observations.append(obs)''',
        '''    def add_azimuth(self, from_idx: int, to_idx: int, azimuth_deg: float, sigma: float = 5.0, weight: float = None):
        """Adiciona observação de azimute (graus).
        Se weight não for fornecido (None) ou weight=1.0 com sigma fornecido, 
        calcula o peso a partir de sigma (assumindo sigma em SEGUNDOS de arco, padrão topográfico)."""
        if weight is None or (weight == 1.0 and sigma is not None and sigma > 0):
            # Sigma em segundos de arco -> converte para radianos
            sigma_rad = math.radians(sigma / 3600.0) if sigma > 0 else math.radians(5.0 / 3600.0)
            weight = 1.0 / (sigma_rad * sigma_rad) if sigma_rad > 0 else 1.0
        obs = Observation(
            from_idx=from_idx, to_idx=to_idx,
            obs_type='azimuth', value=azimuth_deg,
            weight=weight, sigma=sigma
        )
        self.observations.append(obs)''',
        "add_azimuth: sigma em segundos de arco; weight=1.0 vira 'usa sigma'"
    ),
    (
        "model/mmq.py",
        '''        # Teste de Baarda para detecção de outliers
        # w_i = v_i / (sigma0 * sqrt(1 - r_ii)), onde r_ii = elemento diagonal da matriz de redundância R = I - H
        # H = A * N^-1 * A^T * P (matriz do chapéu)
        outliers = []
        if n_params > 0 and dof >= 0:
            try:
                # Constrói A = Jacobiano (n_obs x n_params)
                A = [[J[i][j] for j in range(n_params)] for i in range(n_obs)]
                # N_inv já foi calculado acima
                # H = A * N_inv * A^T * P
                # Calculo apenas a diagonal de H para eficiência
                for i in range(n_obs):
                    # h_ii = A_i * N_inv * A_i^T * P_i
                    Ai = A[i]
                    Pi = P_diag[i]
                    # h_ii = sum_k sum_l Ai[k] * N_inv[k][l] * Ai[l] * Pi
                    h_ii = 0.0
                    for k in range(n_params):
                        for l in range(n_params):
                            h_ii += Ai[k] * N_inv_list[k][l] * Ai[l]
                    h_ii *= Pi
                    # Redundância: r_ii = 1 - h_ii
                    r_ii = 1.0 - h_ii
                    if r_ii > 1e-9 and sigma_post > 0:
                        w_i = abs(residuals[i]) / (sigma_post * math.sqrt(r_ii))
                        if w_i > 3.0:  # Limiar de Baarda (alpha = 0.05)
                            outliers.append(i)
            except Exception:
                # Fallback para detecção simples por resíduo padronizado
                outlier_threshold = 3.0 if dof > 1 else 2.5
                outliers = [i for i, r in enumerate(std_residuals) if abs(r) > outlier_threshold]''',
        '''        # Teste de Baarda para detecção de outliers
        # w_i = v_i / (sigma0 * sqrt(1 - r_ii)), onde r_ii = elemento diagonal da matriz de redundância R = I - H
        # H = A * N^-1 * A^T * P (matriz do chapéu)
        # Usa sigma a priori (1/sqrt(weight)) em vez de sigma_post para evitar mascaramento pelo outlier
        outliers = []
        if n_params > 0 and dof >= 0:
            try:
                # Constrói A = Jacobiano (n_obs x n_params)
                A = [[J[i][j] for j in range(n_params)] for i in range(n_obs)]
                # N_inv já foi calculado acima
                # H = A * N_inv * A^T * P
                # Calculo apenas a diagonal de H para eficiência
                for i in range(n_obs):
                    # h_ii = A_i * N_inv * A_i^T * P_i
                    Ai = A[i]
                    Pi = P_diag[i]
                    # h_ii = sum_k sum_l Ai[k] * N_inv[k][l] * Ai[l] * Pi
                    h_ii = 0.0
                    for k in range(n_params):
                        for l in range(n_params):
                            h_ii += Ai[k] * N_inv_list[k][l] * Ai[l]
                    h_ii *= Pi
                    # Redundância: r_ii = 1 - h_ii
                    r_ii = 1.0 - h_ii
                    # Usa sigma a priori (1/sqrt(weight)) em vez de sigma_post
                    # para evitar mascaramento do outlier pelo próprio outlier
                    sigma_apriori = 1.0 / math.sqrt(P_diag[i]) if P_diag[i] > 0 else 0.0
                    if r_ii > 1e-9 and sigma_apriori > 0:
                        w_i = abs(residuals[i]) / (sigma_apriori * math.sqrt(r_ii))
                        if w_i > 3.0:  # Limiar de Baarda (alpha = 0.05)
                            outliers.append(i)
            except Exception:
                # Fallback para detecção simples por resíduo padronizado com sigma a priori
                std_residuals_apriori = []
                for i in range(n_obs):
                    sigma_apriori = 1.0 / math.sqrt(P_diag[i]) if P_diag[i] > 0 else 0.0
                    if sigma_apriori > 0:
                        std_res = residuals[i] / sigma_apriori
                    else:
                        std_res = 0.0
                    std_residuals_apriori.append(std_res)
                outlier_threshold = 3.0 if dof > 1 else 2.5
                outliers = [i for i, r in enumerate(std_residuals_apriori) if abs(r) > outlier_threshold]''',
        "Baarda test: usa sigma a priori (1/sqrt(weight)) em vez de sigma_post para evitar mascaramento do outlier"
    ),
]


NOVOS_ARQUIVOS: List[Tuple[str, str]] = [
    ("tests/test_mmq.py", "tests/test_mmq.py"),  # já existe, validado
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
    """Valida arquivos novos (já existem)."""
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
    
    log("Arquivos de teste mantidos (remover manualmente se desejado):")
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
    return ok


def main():
    parser = argparse.ArgumentParser(description="Aplicador correção MMQ (Bloco VII item 1)")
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
        log("SUCESSO: Correção MMQ aplicada com sucesso.")
        log("Execute: python -m pytest tests/test_mmq.py -v")
    else:
        log("FALHA: Verifique o log acima.")
    
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()