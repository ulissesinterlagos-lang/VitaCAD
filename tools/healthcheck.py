#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""VitaCAD - Healthcheck: teste rápido de sanidade do projeto.

Uso:
    python tools/healthcheck.py           # verifica tudo
    python tools/healthcheck.py --quick   # apenas imports essenciais
    python tools/healthcheck.py --ci      # modo CI (exit code != 0 se falhar)
"""
from __future__ import annotations

import sys
import subprocess
import traceback
from pathlib import Path
from typing import List, Tuple

# Adiciona raiz do repo ao sys.path para imports funcionarem
REPO_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(REPO_ROOT))


def run_cmd(cmd: List[str], cwd: Path = None) -> Tuple[int, str, str]:
    """Executa comando e retorna (exit_code, stdout, stderr)."""
    if cwd is None:
        cwd = REPO_ROOT
    try:
        result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=120)
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return -1, "", "TIMEOUT"
    except Exception as e:
        return -1, "", str(e)


def check_python_version() -> Tuple[bool, str]:
    """Verifica versão do Python."""
    version = sys.version_info
    ok = version.major == 3 and version.minor >= 10
    msg = f"Python {version.major}.{version.minor}.{version.micro}"
    if not ok:
        msg += " (REQUERIDO: Python 3.10+)"
    return ok, msg


def check_imports(modules: List[str]) -> List[Tuple[str, bool, str]]:
    """Verifica imports de módulos."""
    results = []
    for mod in modules:
        try:
            __import__(mod)
            results.append((mod, True, "OK"))
        except Exception as e:
            results.append((mod, False, f"{type(e).__name__}: {e}"))
    return results


def check_pytest() -> Tuple[bool, str]:
    """Roda pytest rápido."""
    code, stdout, stderr = run_cmd([sys.executable, "-m", "pytest", "-q", "--tb=no", "-x"])
    if code == 0:
        # Extrai contagem
        for line in stdout.splitlines():
            if "passed" in line and ("failed" in line or "error" in line or "skipped" in line):
                return True, line.strip()
        return True, "Testes passaram"
    else:
        return False, f"pytest falhou (code={code}): {stdout[-500:]}"


def check_ruff() -> Tuple[bool, str]:
    """Verifica ruff (lint)."""
    code, stdout, stderr = run_cmd([sys.executable, "-m", "ruff", "check", "core", "model", "ui", "adapters", "tests"])
    if code == 0:
        return True, "Ruff OK"
    else:
        return False, f"Ruff encontrou problemas: {stdout[-500:]}"


def check_git_status() -> Tuple[bool, str]:
    """Verifica se o git está limpo."""
    code, stdout, stderr = run_cmd(["git", "status", "--porcelain"])
    if code == 0:
        if stdout.strip():
            return False, f"Git sujo: {len(stdout.strip().splitlines())} arquivos não commitados"
        return True, "Git limpo"
    return False, "Git não disponível ou erro"


def main():
    repo_root = Path(__file__).parent.parent
    quick_mode = "--quick" in sys.argv
    ci_mode = "--ci" in sys.argv

    print("=" * 60)
    print("VitaCAD - Healthcheck")
    print("=" * 60)

    all_ok = True
    results = []

    # 1. Python version
    ok, msg = check_python_version()
    results.append(("Python", ok, msg))
    all_ok = all_ok and ok
    print(f"  {'OK' if ok else 'FALHA'}: {msg}")

    if quick_mode:
        # Imports essenciais apenas
        essential_modules = [
            "PySide6",
            "core.command_manager",
            "core.space_rules",
            "core.preview_shapes",
            "adapters.scene_adapter",
            "model.cad_model_topo",
            "cad_viewport",
            "ui.main_window_ext",
        ]
    else:
        # Todos os módulos do projeto
        essential_modules = [
            # Core
            "core.command_manager",
            "core.space_rules",
            "core.preview_shapes",
            "core.cogo_cmd",
            "core.dimstyle_cmd",
            "core.gpkg_cmd",
            "core.rtk_tools_cmd",
            "core.via_cmd",
            "core.trafego_cmd",
            "core.project_mode",
            "core.rtk_ntrip",
            "core.diag_sistema",
            "core.area_fillet_cmd",
            "core.break_cmd",
            "core.chamfer_cmd",
            "core.array_cmd",
            "core.lengthen_cmd",
            "core.divide_cmd",
            "core.polygon_cmd",
            "core.join_cmd",
            # UI
            "ui.main_window_ext",
            "ui.propsboard",
            "ui.cogo_install",
            "ui.point_style_ui",
            "ui.point_style_layers",
            "ui.via_dialog",
            "ui.via_quant_ui",
            "ui.cmd_suggest_ui",
            "ui.preview_ui",
            "ui.osnap_ui",
            "ui.basemap_ui",
            # Adapters
            "adapters.scene_adapter",
            # Model
            "model.cad_model_topo",
            "model.trafego",
            # Assistente
            "assistente.integration",
            "assistente.blocos_nativos",
            "assistente.dsl_renderer",
            "assistente.decision_log_persist",
            # Viewport
            "cad_viewport",
        ]

    print("\n--- Verificando imports ---")
    for mod, ok, msg in check_imports(essential_modules):
        results.append((f"Import {mod}", ok, msg))
        all_ok = all_ok and ok
        print(f"  {'OK' if ok else 'FALHA'}: {mod} - {msg}")

    if not quick_mode:
        print("\n--- Testes (pytest) ---")
        ok, msg = check_pytest()
        results.append(("Pytest", ok, msg))
        all_ok = all_ok and ok
        print(f"  {'OK' if ok else 'FALHA'}: {msg}")

        print("\n--- Lint (ruff) ---")
        ok, msg = check_ruff()
        results.append(("Ruff", ok, msg))
        all_ok = all_ok and ok
        print(f"  {'OK' if ok else 'FALHA'}: {msg}")

        print("\n--- Git status ---")
        ok, msg = check_git_status()
        results.append(("Git", ok, msg))
        all_ok = all_ok and ok
        print(f"  {'OK' if ok else 'FALHA'}: {msg}")

    print("\n" + "=" * 60)
    if all_ok:
        print("RESULTADO: TUDO OK")
    else:
        print("RESULTADO: FALHAS ENCONTRADAS")
        for name, ok, msg in results:
            if not ok:
                print(f"  - {name}: {msg}")
    print("=" * 60)

    if ci_mode:
        sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()