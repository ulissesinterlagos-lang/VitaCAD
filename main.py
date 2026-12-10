"""VitaCAD - ponto de entrada."""
import sys

from PySide6.QtWidgets import QApplication

from ui.main_window_ext import VitaCADExtWindow as VitaCADMainWindow


def main() -> int:
    try:                                    # silencia avisos inofensivos do Qt (ui/qt_messages.py)
        from ui import qt_messages
        qt_messages.install()
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: filtro de mensagens indisponivel:", exc)
    app = QApplication(sys.argv)
    app.setApplicationName("VitaCAD")
    app.setApplicationDisplayName("VitaCAD 1.0")
    app.setOrganizationName("VitaCAD")
    win = VitaCADMainWindow()
    try:                                    # exibicao adaptativa por monitor (ui/display_settings.py)
        from ui import display_settings
        display_settings.install(win, app)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: exibicao adaptativa indisponivel:", exc)
    try:                                    # largura dos paineis laterais (ui/width_guard.py)
        from ui import width_guard
        width_guard.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: guarda de largura indisponivel:", exc)
    try:                                    # comando BASEMAP (ui/basemap_ui.py)
        from ui import basemap_ui
        basemap_ui.install(win)
        from ui import basemap_menu             # atalho em SIG e intercambio
        basemap_menu.install(win)
        from ui import live_basemap_ui          # MAP ON/OFF (mapa automatico)
        live_basemap_ui.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: BASEMAP indisponivel:", exc)
    try:                                    # sugestao de comandos na linha de comando (ui/cmd_suggest_ui.py)
        from ui import cmd_suggest_ui
        cmd_suggest_ui.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: sugestao de comandos indisponivel:", exc)
    try:                                    # controle de OSNAP (ui/osnap_ui.py)
        from ui import osnap_ui
        osnap_ui.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: controle de OSNAP indisponivel:", exc)
    try:                                    # fantasma dos comandos (ui/preview_ui.py)
        from ui import preview_ui
        preview_ui.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: fantasma dos comandos indisponivel:", exc)
    try:                                    # PEDIT e MULTIPLE (core/pedit_cmd.py) - por ultimo: embrulha o gerenciador final
        from core import pedit_cmd
        pedit_cmd.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: PEDIT/MULTIPLE indisponivel:", exc)
    try:                                    # estilos de cota: biblioteca + comando DSTYLE (core/dimstyle_store.py, dimstyle_cmd.py)
        from core import dimstyle_cmd, dimstyle_store
        dimstyle_store.install(win)
        dimstyle_cmd.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: estilos de cota indisponiveis:", exc)
    try:                                    # barra de espaco inteligente (ui/space_key.py)
        from ui import space_key
        space_key.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: barra de espaco inteligente indisponivel:", exc)
    try:                                    # Dimension Style Manager (ui/dimstyle_ui.py; exige a fase 5a)
        from ui import dimstyle_ui
        dimstyle_ui.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: Dimension Style Manager indisponivel:", exc)
    try:                                    # GeoPackage (Onda 1C): comando GPKG (core/gpkg_cmd.py)
        from core import gpkg_cmd
        gpkg_cmd.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: GPKG indisponivel:", exc)
    try:                                    # GeoPackage 1D: GPKG EXPORT/IMPORT/PREVIA (core/gpkg_bridge_cmd.py; depois do gpkg_cmd)
        from core import gpkg_bridge_cmd
        gpkg_bridge_cmd.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: GPKG EXPORT/IMPORT indisponivel:", exc)
    try:                                    # GeoPackage 1E: camadas genericas + PTINFO (core/gpkg_generic_cmd.py)
        from core import gpkg_generic_cmd
        gpkg_generic_cmd.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: GPKG 1E indisponivel:", exc)
    try:                                    # RTKLIB 2G-1: configuracao e conversao para RINEX (core/rtk_tools_cmd.py)
        from core import rtk_tools_cmd
        rtk_tools_cmd.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: RTK indisponivel:", exc)
    try:                                    # RTKLIB 2G-2: PPK/PPP e diagnosticos (core/rtk_proc_cmd.py)
        from core import rtk_proc_cmd
        rtk_proc_cmd.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: RTK 2G-2 indisponivel:", exc)
    try:                                    # RTK 2G-2b: processamento em segundo plano (core/rtk_async.py)
        from core import rtk_async
        rtk_async.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: RTK em segundo plano indisponivel:", exc)
    try:                                    # quadro de propriedades (ui/propsboard.py)
        from ui import propsboard
        propsboard.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: quadro de propriedades indisponivel:", exc)
    try:                                    # RTK POSIMP: importar .pos como pontos (ui/posimport.py)
        from ui import posimport
        posimport.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: RTK POSIMP indisponivel:", exc)
    try:                                    # CogoPoints: pontos nativos (core/cogo.py, ui/cogo_install.py)
        from ui import cogo_install
        cogo_install.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: CogoPoints indisponivel:", exc)
    try:
        from ui import qsave
        qsave.install(win)
    except Exception as exc:
        print("VitaCAD: QSAVE indisponivel:", exc)
    try:
        from core import area_fillet_cmd
        area_fillet_cmd.install(win)
    except Exception as exc:
        print("VitaCAD: AREA/FILLET indisponivel:", exc)
    try:                                    # BREAK command (core/break_cmd.py)
        from core import break_cmd
        break_cmd.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: BREAK indisponivel:", exc)
    try:                                    # CHAMFER command (core/chamfer_cmd.py)
        from core import chamfer_cmd
        chamfer_cmd.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: CHAMFER indisponivel:", exc)
    try:                                    # ARRAY command (core/array_cmd.py)
        from core import array_cmd
        array_cmd.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: ARRAY indisponivel:", exc)
    try:                                    # LENGTHEN command (core/lengthen_cmd.py)
        from core import lengthen_cmd
        lengthen_cmd.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: LENGTHEN indisponivel:", exc)
    try:                                    # DIVIDE/MEASURE command (core/divide_cmd.py)
        from core import divide_cmd
        divide_cmd.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: DIVIDE/MEASURE indisponivel:", exc)
    try:                                    # POLYGON command (core/polygon_cmd.py)
        from core import polygon_cmd
        polygon_cmd.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: POLYGON indisponivel:", exc)
    try:                                    # JOIN command (core/join_cmd.py)
        from core import join_cmd
        join_cmd.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: JOIN indisponivel:", exc)
    try:
        from ui import edit2d_menu
        edit2d_menu.install(win)
    except Exception as exc:
        print("VitaCAD: menu Edicao 2D indisponivel:", exc)
    try:
        from ui import panel_names
        panel_names.install(win)
    except Exception as exc:
        print("VitaCAD: nomes dos paineis indisponiveis:", exc)
    try:                                    # TRAFEGO command (model/trafego.py)
        from model import trafego
        trafego.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: TRAFEGO indisponivel:", exc)
    try:                                    # CERTIFICACAO command (model/certificacao.py)
        from model import certificacao
        certificacao.install(win)
    except Exception as exc:                # noqa: BLE001
        print("VitaCAD: CERTIFICACAO indisponivel:", exc)
    try:
        from core import cogo_cmd
        cogo_cmd.install(win)
        from ui import cogo_table_ui
        cogo_table_ui.install(win)
    except Exception as exc:
        print("VitaCAD: CogoPoints D2 indisponivel:", exc)
    try:
        from core import hnor_cmd
        hnor_cmd.install(win)
        from core import dxf_appid
        dxf_appid.install()
        from core import dxf_labels
        dxf_labels.install()
        dxf_labels.install_command(win)
        from core import dxf_tables, dxf_check
        dxf_tables.install()
        dxf_check.install_command(win)
        from core import dxf_hatch
        dxf_hatch.install()
        from core import dxf_labels2000
        dxf_labels2000.install()
        from core import cogo_d3
        cogo_d3.patch_dxf2000()
    except Exception as exc:
        print("VitaCAD: HGEOHNOR indisponivel:", exc)
    try:
        from ui import point_style_ui
        point_style_ui.install(win)
    except Exception as exc:
        print("VitaCAD: Point Style indisponivel:", exc)
    try:
        from ui import point_style_layers
        point_style_layers.install(win)
    except Exception as exc:
        print("VitaCAD: camadas do Point Style indisponivel:", exc)
    try:
        from ui import form_labels
        form_labels.install(win)
    except Exception as exc:
        print("VitaCAD form_labels indisponivel:", exc)
    try:
        from core import via_cmd
        via_cmd.install(win)
    except Exception as exc:
        print("VitaCAD VIA indisponivel:", exc)
    try:
        from core import dxf_hatch2
        dxf_hatch2.install()
    except Exception as exc:
        print("VitaCAD HATCH solido (dxf_hatch2) indisponivel:", exc)
    try:  # hatch3
        from core import dxf_hatch3
        dxf_hatch3.install()
    except Exception as exc:
        print("VitaCAD HATCH3 indisponivel:", exc)
    try:  # viahatch
        from core import via_hatch_faixas
        via_hatch_faixas.install()
    except Exception as exc:
        print("VitaCAD VIA hachura de faixas indisponivel:", exc)
    try:  # selecao
        from core import selection_tools
        selection_tools.install(win)
    except Exception as exc:
        print("VitaCAD selecao/DRAWORDER/filtro indisponivel:", exc)
    try:  # sync
        from core import command_sync
        command_sync.install(win)
    except Exception as exc:
        print("VitaCAD sugestoes/ajuda/menus (command_sync) indisponivel:", exc)
    try:  # viadialog
        from ui import via_dialog
        via_dialog.install(win)
    except Exception as exc:
        print("VitaCAD janela de vias indisponivel:", exc)
    try:  # viaquant
        from ui import via_quant_ui
        via_quant_ui.install(win)
    except Exception as exc:
        print("VitaCAD quantitativos de vias indisponiveis:", exc)
    try:  # via_sinal_persist (Bloco IV-G - hook after_import reaplica VIA SINAL)
        from core import via_sinal_persist
        via_sinal_persist.install(win)
    except Exception as exc:
        print("VitaCAD VIA SINAL persist indisponivel:", exc)
    try:  # viasinal
        from core import via_sinal_cmd
        via_sinal_cmd.install(win)
    except Exception as exc:
        print("VitaCAD VIA SINAL indisponivel:", exc)
    try:  # viasinaldiag
        from core import via_sinal_diag
        via_sinal_diag.install(win)
    except Exception as exc:
        print("VitaCAD VIA SINAL DIAG indisponivel:", exc)
    try:  # viaplacas
        from core import via_placas_cmd
        via_placas_cmd.install(win)
    except Exception as exc:
        print("VitaCAD VIA PLACA indisponivel:", exc)
    try:  # trafego (Bloco IV-F)
        from core import trafego_cmd
        trafego_cmd.install(win)
    except Exception as exc:
        print("VitaCAD TRAFEGO indisponivel:", exc)
    try:  # viaeixo
        from core import via_eixo_cmd
        via_eixo_cmd.install(win)
    except Exception as exc:
        print("VitaCAD VIAEIXO indisponivel:", exc)
    try:  # viasinaldiag
        from core import via_sinal_diag
        via_sinal_diag.install(win)
    except Exception as exc:
        print("VitaCAD VIA SINAL DIAG indisponivel:", exc)
    try:  # trafego_diag (Bloco IV-F - diagnóstico, embrulho mais externo)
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
    try:  # rtk_ntrip (Bloco VII - 2G-4 RTK tempo real)
        from core import rtk_ntrip
        rtk_ntrip.install(win)
    except Exception as exc:
        print("VitaCAD RTK TEMPOREAL indisponivel:", exc)
    try:  # project_mode (Modo de Projeto DXF/GIS/Híbrido)
        from core import project_mode
        project_mode.install(win)
    except Exception as exc:
        print("VitaCAD PROJECT MODE indisponivel:", exc)
    try:  # diag_sistema - diagnóstico de módulos
        from core import diag_sistema
        diag_sistema.install(win)
    except Exception as exc:
        print("VitaCAD DIAG SISTEMA indisponivel:", exc)
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
