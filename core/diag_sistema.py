# -*- coding: utf-8 -*-
"""VitaCAD - DIAG SISTEMA: diagnóstico de módulos carregados/falhos.
Verifica importações dos módulos opcionais e relata status.
"""
from __future__ import annotations

import sys
import traceback
from typing import Dict, List, Tuple

# Mapa de módulos que o main.py tenta carregar
# (nome_do_módulo, descrição_amigável, se_é_crítico)
MODULES_TO_CHECK: List[Tuple[str, str, bool]] = [
    # UI - núcleo
    ("ui.qt_messages", "Filtro mensagens Qt", False),
    ("ui.display_settings", "Exibição adaptativa", False),
    ("ui.width_guard", "Guarda largura painéis", False),
    ("ui.basemap_ui", "BASEMAP (core)", False),
    ("ui.basemap_menu", "BASEMAP (menu)", False),
    ("ui.live_basemap_ui", "Live Basemap (MAP ON/OFF)", False),
    ("ui.cmd_suggest_ui", "Sugestão de comandos", False),
    ("ui.osnap_ui", "Controle OSNAP", False),
    ("ui.preview_ui", "Fantasma comandos", False),
    ("ui.propsboard", "Quadro propriedades", True),
    ("ui.posimport", "RTK POSIMP", False),
    ("ui.cogo_install", "CogoPoints (instalação)", True),
    ("ui.qsave", "QSAVE (Ctrl+S)", False),
    ("ui.edit2d_menu", "Menu Edição 2D", False),
    ("ui.panel_names", "Nomes dos painéis", False),
    ("ui.point_style_ui", "Point Style (UI)", True),
    ("ui.point_style_layers", "Point Style (camadas)", False),
    ("ui.form_labels", "Rótulos de formulário", False),
    ("ui.via_dialog", "Janela de vias", False),
    ("ui.via_quant_ui", "Quantitativos de vias", False),
    ("ui.dimstyle_ui", "Dimension Style Manager", False),
    ("ui.space_key", "Barra de espaço inteligente", False),

    # Core - comandos
    ("core.pedit_cmd", "PEDIT/MULTIPLE", True),
    ("core.dimstyle_store", "Estilos de cota (store)", True),
    ("core.dimstyle_cmd", "Estilos de cota (cmd)", True),
    ("core.gpkg_cmd", "GPKG", False),
    ("core.gpkg_bridge_cmd", "GPKG EXPORT/IMPORT", False),
    ("core.gpkg_generic_cmd", "GPKG 1E (genérico)", False),
    ("core.rtk_tools_cmd", "RTK SETUP/CONVERT", False),
    ("core.rtk_proc_cmd", "RTK PPK/PPP", False),
    ("core.rtk_async", "RTK assíncrono", False),
    ("core.cogo_cmd", "CogoPoints D2", True),
    ("core.hnor_cmd", "HGEOHNOR", False),
    ("core.dxf_appid", "DXF APPID", False),
    ("core.dxf_labels", "DXF Labels", False),
    ("core.dxf_tables", "DXF Tables", False),
    ("core.dxf_check", "DXF Check", False),
    ("core.dxf_hatch", "DXF Hatch", False),
    ("core.dxf_labels2000", "DXF Labels 2000", False),
    ("core.cogo_d3", "CogoPoints D3", False),
    ("core.via_cmd", "VIA", True),
    ("core.dxf_hatch2", "HATCH sólido", False),
    ("core.dxf_hatch3", "HATCH3", False),
    ("core.via_hatch_faixas", "VIA hachura faixas", False),
    ("core.selection_tools", "Seleção/DRAWORDER", False),
    ("core.command_sync", "Sugestões/Ajuda/Menus", True),
    ("core.via_sinal_persist", "VIA SINAL persist", False),
    ("core.via_sinal_cmd", "VIA SINAL", True),
    ("core.via_sinal_diag", "VIA SINAL DIAG", False),
    ("core.via_placas_cmd", "VIA PLACA", False),
    ("core.trafego_cmd", "TRAFEGO", True),
    ("core.via_eixo_cmd", "VIAEIXO", True),
    ("core.rtk_ntrip", "RTK TEMPOREAL", False),
    ("core.project_mode", "Modo Projeto DXF/GIS", False),
    ("core.area_fillet_cmd", "AREA/FILLET", True),
    ("core.break_cmd", "BREAK", False),
    ("core.chamfer_cmd", "CHAMFER", False),
    ("core.array_cmd", "ARRAY", False),
    ("core.lengthen_cmd", "LENGTHEN", False),
    ("core.divide_cmd", "DIVIDE/MEASURE", False),
    ("core.polygon_cmd", "POLYGON", False),
    ("core.join_cmd", "JOIN", False),

    # Model
    ("model.trafego", "Tráfego (model)", False),
    ("model.certificacao", "Certificação", False),

    # Assistente
    ("assistente.decision_log_persist", "Decision Log", False),
    ("assistente.integration", "Assistente Suite", False),
    ("assistente.blocos_nativos", "Blocos Nativos", False),
    ("assistente.dsl_renderer", "DSL Renderer", False),
]

# Módulos que o main.py carrega SEM try/except (sempre presentes)
CORE_MODULES = [
    ("ui.main_window_ext", "Janela principal"),
    ("cad_viewport", "Viewport"),
    ("core.command_manager", "Gerenciador de comandos"),
    ("core.space_rules", "Regras de espaço"),
    ("core.preview_shapes", "Formas fantasma"),
    ("adapters.scene_adapter", "Scene Adapter"),
    ("model.cad_model_topo", "Modelo CAD Topo"),
]


def try_import(module_name: str) -> Tuple[bool, str]:
    """Tenta importar um módulo. Retorna (sucesso, mensagem)."""
    try:
        __import__(module_name)
        return True, "OK"
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"


def run_diagnostics(verbose: bool = False) -> Dict[str, any]:
    """Executa diagnóstico completo dos módulos."""
    results = {
        "core": [],
        "optional_ok": [],
        "optional_failed": [],
        "summary": {}
    }

    # Verifica módulos core (sempre devem funcionar)
    for mod_name, desc in CORE_MODULES:
        ok, msg = try_import(mod_name)
        results["core"].append({"module": mod_name, "desc": desc, "ok": ok, "msg": msg})

    # Verifica módulos opcionais
    for mod_name, desc, critical in MODULES_TO_CHECK:
        ok, msg = try_import(mod_name)
        entry = {"module": mod_name, "desc": desc, "critical": critical, "ok": ok, "msg": msg}
        if ok:
            results["optional_ok"].append(entry)
        else:
            results["optional_failed"].append(entry)

    # Resumo
    results["summary"] = {
        "core_total": len(results["core"]),
        "core_ok": sum(1 for r in results["core"] if r["ok"]),
        "optional_total": len(MODULES_TO_CHECK),
        "optional_ok": len(results["optional_ok"]),
        "optional_failed": len(results["optional_failed"]),
        "critical_failed": sum(1 for r in results["optional_failed"] if r["critical"]),
    }

    return results


def format_diagnostics(results: Dict[str, any], show_ok: bool = False) -> List[str]:
    """Formata resultados para exibição na linha de comando."""
    out = []
    summary = results["summary"]

    out.append("=" * 60)
    out.append("VitaCAD - DIAG SISTEMA")
    out.append("=" * 60)
    out.append(f"Core: {summary['core_ok']}/{summary['core_total']} OK")
    out.append(f"Opcionais: {summary['optional_ok']}/{summary['optional_total']} OK, {summary['optional_failed']} falharam")
    out.append(f"Críticos falharam: {summary['critical_failed']}")
    out.append("-" * 60)

    # Módulos core com falha (sempre mostra)
    for r in results["core"]:
        if not r["ok"]:
            out.append(f"[CORE FALHA] {r['module']} ({r['desc']}): {r['msg']}")

    # Módulos opcionais falhados
    if results["optional_failed"]:
        out.append("\n[MÓDULOS OPCIONAIS COM FALHA]:")
        for r in results["optional_failed"]:
            tag = "CRÍTICO" if r["critical"] else "opcional"
            out.append(f"  [{tag}] {r['module']} ({r['desc']}): {r['msg']}")

    # Módulos OK (se verbose)
    if show_ok:
        out.append("\n[MÓDULOS CARREGADOS COM SUCESSO]:")
        for r in results["optional_ok"]:
            out.append(f"  OK {r['module']} ({r['desc']})")
        for r in results["core"]:
            if r["ok"]:
                out.append(f"  OK {r['module']} ({r['desc']})")

    out.append("-" * 60)
    if summary["critical_failed"] > 0:
        out.append("ATENÇÃO: Módulos CRÍTICOS falharam. Funcionalidades podem estar indisponíveis.")
    elif summary["optional_failed"] > 0:
        out.append("Aviso: Alguns módulos opcionais falharam (não crítico).")
    else:
        out.append("Todos os módulos carregados com sucesso.")

    return out


def install(win):
    """Instala comando DIAG SISTEMA."""
    cm = win.commands
    if getattr(cm, "_diag_sistema_installed", False):
        return
    cm._diag_sistema_installed = True

    from core.command_manager import ALIASES
    if "DIAGSISTEMA" not in ALIASES:
        ALIASES["DIAGSISTEMA"] = "DIAGSISTEMA"
    if "DIAG SISTEMA" not in ALIASES:
        ALIASES["DIAG SISTEMA"] = "DIAGSISTEMA"

    prev = cm.start

    def start(token, _p=prev):
        text = (token or "").strip().upper()
        if text == "DIAG SISTEMA" or text.startswith("DIAG SISTEMA "):
            cm.cancel(silent=True)
            parts = text.split()
            verbose = len(parts) > 2 and parts[2].upper() in ("VERBOSE", "DETALHADO", "ALL", "OK")

            results = run_diagnostics()
            lines = format_diagnostics(results, show_ok=verbose)
            for line in lines:
                win.cli.log(line)
            return
        _p(token)

    cm.start = start
    win.cli.log("DIAG SISTEMA: diagnóstico de módulos disponível (DIAG SISTEMA [VERBOSE]).")