# SIMBOLOS (classes, metodos, funcoes, constantes) - nomes e assinaturas reais


## `aplicar_assistente_fix.py`  (67 linhas)
- def `_p`(rel) L14-15
- def `_read`(rel) L18-19
- def `main`() L22-63
- const `ROOT` L7 = os.path.dirname(os.path.abspath(__file__))
- const `NEW_FILES` L8 = ['assistant/boot.py', 'assistant/llm_safety.py', 'assistant/tools_draw.py']
- const `PROMPTS` L9 = [('["call_" + t.name for t in tools]', '["call-" + t.name.replace("_", "-") for t in to...
- const `TEST_EDIT` L10 = [('assert ("call_" + t.name + " ::=") in g', 'assert ("call-" + t.name.replace("_", "-"...
- const `HOOK` L11 = '\n\n# extensoes do assistente: desenho por coordenadas, procedencia e protecao do back...

## `aplicar_basemap_menu.py`  (138 linhas)
- def `_p`(rel) L21-22
- def `_read`(rel) L25-30
- def `log`(msg) L33-39
- def `plan`() L42-80
- def `reverter`() L83-96
- def `main`() L99-134
- const `ROOT` L13 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L14 = 'basemap_menu'
- const `NEW_FILES` L15 = ['core/basemap_ops.py', 'ui/basemap_menu.py', 'tests/test_basemap_ops.py', 'tests/test_...
- const `REQUIRES` L16 = ['core/basemaps.py', 'ui/basemap_ui.py']
- const `EDITS` L18 = [('main.py', True, [('basemap_menu', ' basemap_ui.install(win)\n', ' basemap_ui.install...

## `aplicar_bloco1.py`  (172 linhas)
- def `prel`(rel) L51-52
- def `log`(msg) L55-61
- def `read`(rel) L64-72
- def `plan`() L75-106
- def `encode`(bom, eol, tx) L109-111
- def `reverter`() L114-126
- def `main`() L129-168
- const `ROOT` L13 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L14 = 'bloco1'
- const `NEWFILES` L15 = ['core/qsave_ops.py', 'ui/qsave.py', 'core/cmd_catalog_extra.py', 'tests/test_bloco1_al...
- const `EDITS` L18 = [('core/topo2_commands.py', '"F": "FILLET"', '"FI": "FILLET", ', '"F": "FILLET", '), ('...

## `aplicar_bloco2.py`  (159 linhas)
- def `prel`(rel) L37-38
- def `log`(msg) L41-47
- def `read`(rel) L50-58
- def `plan`() L61-93
- def `encode`(bom, eol, tx) L96-98
- def `reverter`() L101-113
- def `main`() L116-155
- const `ROOT` L15 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L16 = 'bloco2'
- const `NEWFILES` L17 = ['core/area_fillet_ops.py', 'core/area_fillet_cmd.py', 'tests/test_area_fillet.py']
- const `EDITS` L20 = [('cad_viewport.py', 'getattr(self.state, "pick_only", False)', 'for deg in self.state....

## `aplicar_cmd_suggest.py`  (133 linhas)
- def `_p`(rel) L20-21
- def `_read`(rel) L24-29
- def `log`(msg) L32-38
- def `plan`() L41-75
- def `reverter`() L78-91
- def `main`() L94-129
- const `ROOT` L13 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L14 = 'cmd_suggest'
- const `NEW_FILES` L15 = ['core/cmd_suggest.py', 'ui/cmd_suggest_ui.py', 'tests/test_cmd_suggest.py', 'tests/tes...
- const `EDITS` L17 = [('main.py', True, [('cmd_suggest_ui', ' win.show()\n return app.exec()\n', ' try: # su...

## `aplicar_cogo_add.py`  (121 linhas)
- def `_p`(rel) L16-17
- def `_read`(rel) L20-25
- def `log`(msg) L28-34
- def `plan`() L37-69
- def `main`() L72-117
- const `ROOT` L10 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L11 = 'cogo_add'
- const `NEW_FILES` L12 = ['tests/test_cogo_add.py']
- const `EDITS` L13 = [('core/cogo.py', 'adder = call(model,', ' eid = model.add("point", [(float(x), float(y...

## `aplicar_cogo_d1.py`  (147 linhas)
- def `_p`(rel) L21-22
- def `_read`(rel) L25-30
- def `log`(msg) L33-39
- def `_norm`(n) L42-43
- def `find_real`(rel) L46-57
- def `plan`() L60-95
- def `main`() L98-143
- const `ROOT` L14 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L15 = 'cogo_d1'
- const `NEW_FILES` L16 = ['core/cogo.py', 'ui/cogo_install.py', 'ui/posimport.py', 'tests/test_cogo.py', 'tests/...
- const `EXPECT` L17 = ('model/cadmodeltopo.py', 'model/cadmodelext.py', 'model/cadmodel.py', 'adapters/scenea...
- const `EDITS` L18 = [('main.py', 'cogo_install.install(win)', ' win.show()\n', ' try: # CogoPoints: pontos ...

## `aplicar_cogo_d12.py`  (123 linhas)
- def `_p`(rel) L18-19
- def `_read`(rel) L22-27
- def `log`(msg) L30-36
- def `plan`() L39-71
- def `main`() L74-119
- const `ROOT` L12 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L13 = 'cogo_d12'
- const `NEW_FILES` L14 = ['ui/cogo_extra.py', 'tests/test_cogo_extra.py']
- const `EDITS` L15 = [('core/cogo.py', 'def resolve_layer(', 'def create(model, name, x, y, z=0.0, code="", ...

## `aplicar_cogo_d2.py`  (147 linhas)
- def `prel`(rel) L39-40
- def `log`(msg) L41-47
- def `read`(rel) L48-56
- def `plan`() L57-89
- def `encode`(bom, eol, tx) L90-92
- def `reverter`() L93-105
- def `main`() L106-145
- const `ROOT` L15 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L16 = 'cogo_d2'
- const `NEWFILES` L17 = ['core/cogo_table.py', 'core/cogo_cmd.py', 'ui/cogo_table_ui.py', 'tests/test_cogo_d2.py']
- const `CAT` L18 = ' "QSAVE": "Salvar no arquivo atual (Ctrl+S)",\n "CPOINT": "CogoPoints: criar pontos (c...
- const `EDITS` L25 = [('core/cmd_catalog_extra.py', '"CPGROUP"', ' "QSAVE": "Salvar no arquivo atual (Ctrl+S...

## `aplicar_cogo_fix2.py`  (118 linhas)
- def `_p`(rel) L17-18
- def `_read`(rel) L21-26
- def `log`(msg) L29-35
- def `plan`() L38-66
- def `main`() L69-114
- const `ROOT` L12 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L13 = 'cogo_fix2'
- const `EDITS` L14 = [('tests/test_cogo.py', '"0\\nSECTION\\n2\\nENTITIES\\n0\\nPOINT\\n8\\nX\\n10\\nabc', '...

## `aplicar_cogo_fix3.py`  (121 linhas)
- def `_p`(rel) L16-17
- def `_read`(rel) L20-25
- def `log`(msg) L28-34
- def `plan`() L37-69
- def `main`() L72-117
- const `ROOT` L10 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L11 = 'cogo_fix3'
- const `NEW_FILES` L12 = ['tests/test_cogo_apply_name.py']
- const `EDITS` L13 = [('ui/cogo_extra.py', 'C.find_attr(M, "apply", "applydrawing")', 'C.find_attr(M, "parse...

## `aplicar_cogo_fix4.py`  (117 linhas)
- def `_p`(rel) L16-17
- def `_read`(rel) L20-25
- def `log`(msg) L28-34
- def `plan`() L37-65
- def `main`() L68-113
- const `ROOT` L11 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L12 = 'cogo_fix4'
- const `EDITS` L13 = [('tests/test_cogo.py', 'def test_install_end_to_end_with_fakes(monkeypatch):', 'def te...

## `aplicar_cogo_fix5.py`  (130 linhas)
- def `_p`(rel) L18-19
- def `_read`(rel) L22-27
- def `log`(msg) L30-36
- def `plan`() L39-78
- def `main`() L81-126
- const `ROOT` L12 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L13 = 'cogo_fix5'
- const `NEW_FILES` L14 = ['ui/cogo_tools.py', 'tests/test_cogo_tools.py']
- const `EDITS` L15 = [('ui/cogo_install.py', None, ' X.patch_dxf_read(report)\n X.patch_viewport(win, report...

## `aplicar_cogo_fix6.py`  (124 linhas)
- def `_p`(rel) L19-20
- def `_read`(rel) L23-28
- def `log`(msg) L31-37
- def `plan`() L40-72
- def `main`() L75-120
- const `ROOT` L13 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L14 = 'cogo_fix6'
- const `NEW_FILES` L15 = ['ui/cogo_view.py', 'tests/test_cogo_view.py']
- const `EDITS` L16 = [('ui/cogo_tools.py', 'cogo_view as V', 'from core import cogo as C\n', 'from core impo...

## `aplicar_cogo_fix7.py`  (121 linhas)
- def `_p`(rel) L16-17
- def `_read`(rel) L20-25
- def `log`(msg) L28-34
- def `plan`() L37-69
- def `main`() L72-117
- const `ROOT` L10 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L11 = 'cogo_fix7'
- const `NEW_FILES` L12 = ['tests/test_cogo_view_missing.py']
- const `EDITS` L13 = [('ui/cogo_view.py', 'aviso: sem win.viewport (zoom maximo', ' vp = win.viewport\n cls ...

## `aplicar_cogo_osnap.py`  (122 linhas)
- def `_p`(rel) L17-18
- def `_read`(rel) L21-26
- def `log`(msg) L29-35
- def `plan`() L38-70
- def `main`() L73-118
- const `ROOT` L11 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L12 = 'cogo_osnap'
- const `NEW_FILES` L13 = ['tests/test_cogo_osnap.py']
- const `EDITS` L14 = [('ui/cogo_install.py', 'def _add_mode(', 'def _qt():\n', 'def _add_mode(st, name, mode...

## `aplicar_dimstyle.py`  (132 linhas)
- def `_p`(rel) L19-20
- def `_read`(rel) L23-28
- def `log`(msg) L31-37
- def `plan`() L40-74
- def `reverter`() L77-90
- def `main`() L93-128
- const `ROOT` L13 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L14 = 'dimstyle'
- const `NEW_FILES` L15 = ['model/dimstyle_ext.py', 'model/dim_render.py', 'core/dimstyle_store.py', 'core/dimsty...
- const `EDITS` L16 = [('model/dimstyle.py', True, [('arrow_first', ' force_text_inside: bool = False\n scale...

## `aplicar_dimstyle_ui.py`  (132 linhas)
- def `_p`(rel) L19-20
- def `_read`(rel) L23-28
- def `log`(msg) L31-37
- def `plan`() L40-74
- def `reverter`() L77-90
- def `main`() L93-128
- const `ROOT` L13 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L14 = 'dimstyle_ui'
- const `NEW_FILES` L15 = ['core/space_rules.py', 'ui/space_key.py', 'core/dimstyle_mgr.py', 'ui/dimstyle_ui.py',...
- const `EDITS` L16 = [('main.py', True, [('space_key', ' win.show()\n return app.exec()\n', ' try: # barra d...

## `aplicar_escala.py`  (55 linhas)
- def `main`() L15-51
- const `ROOT` L8 = os.path.dirname(os.path.abspath(__file__))
- const `LAYOUT_OPS_ADD` L10 = '\n\n# ---- escala por lista (v3.2) ----\nSCALE_LIST = [0.01, 0.1, 0.2, 0.5, 1, 2, 5, 1...
- const `EDITS` L12 = {'ui/paper_space.py': [('QMessageBox, QStackedWidget, QTabBar, QToolBar, QVBoxLayout, Q...

## `aplicar_exibicao.py`  (46 linhas)
- def `main`() L14-42
- const `ROOT` L8 = os.path.dirname(os.path.abspath(__file__))
- const `TARGET` L9 = os.path.join(ROOT, 'main.py')
- const `NEW_FILES` L10 = ['core/display_ops.py', 'ui/display_settings.py']
- const `EDITS` L11 = [(' win = VitaCADMainWindow()\n win.show()\n', ' win = VitaCADMainWindow()\n try: # exi...

## `aplicar_fantasma.py`  (137 linhas)
- def `_p`(rel) L20-21
- def `_read`(rel) L24-29
- def `log`(msg) L32-38
- def `plan`() L41-79
- def `reverter`() L82-95
- def `main`() L98-133
- const `ROOT` L13 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L14 = 'fantasma'
- const `NEW_FILES` L15 = ['core/preview_shapes.py', 'ui/preview_ui.py', 'ui/osnap_ui.py', 'tests/test_preview_sh...
- const `REQUIRES` L16 = ['core/osnap_ops.py', 'core/osnap_ext.py']
- const `EDITS` L17 = [('cad_viewport.py', True, [('foreground_hook', ' self._draw_tracking(painter)\n self._...

## `aplicar_gpkg.py`  (132 linhas)
- def `_p`(rel) L19-20
- def `_read`(rel) L23-28
- def `log`(msg) L31-37
- def `plan`() L40-74
- def `reverter`() L77-90
- def `main`() L93-128
- const `ROOT` L13 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L14 = 'gpkg'
- const `NEW_FILES` L15 = ['core/gpkg_crs.py', 'core/gpkg.py', 'core/gpkg_cmd.py', 'tests/test_gpkg_crs.py', 'tes...
- const `EDITS` L16 = [('main.py', True, [('gpkg_cmd', ' win.show()\n return app.exec()\n', ' try: # GeoPacka...

## `aplicar_gpkg_1e.py`  (129 linhas)
- def `_p`(rel) L20-21
- def `_read`(rel) L24-29
- def `log`(msg) L32-38
- def `plan`() L41-77
- def `main`() L80-125
- const `ROOT` L14 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L15 = 'gpkg_1e'
- const `NEW_FILES` L16 = ['core/gpkg_generic.py', 'core/gpkg_generic_cmd.py', 'tests/test_gpkg_generic.py']
- const `EDITS` L17 = [('main.py', 'gpkg_generic_cmd.install(win)', ' win.show()\n', ' try: # GeoPackage 1E: ...

## `aplicar_gpkg_blocks.py`  (123 linhas)
- def `_p`(rel) L18-19
- def `_read`(rel) L22-27
- def `log`(msg) L30-36
- def `plan`() L39-71
- def `main`() L74-119
- const `ROOT` L12 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L13 = 'gpkg_blocks'
- const `NEW_FILES` L14 = ['core/gpkg_blocks.py', 'tests/test_gpkg_blocks.py']
- const `EDITS` L15 = [('core/gpkg_bridge.py', 'gpkg_blocks.insert_features', ' rep.skip({"hatch": "hachura",...

## `aplicar_gpkg_bridge.py`  (132 linhas)
- def `_p`(rel) L19-20
- def `_read`(rel) L23-28
- def `log`(msg) L31-37
- def `plan`() L40-74
- def `reverter`() L77-90
- def `main`() L93-128
- const `ROOT` L13 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L14 = 'gpkg_bridge'
- const `NEW_FILES` L15 = ['core/gpkg_bridge.py', 'core/gpkg_bridge_cmd.py', 'tests/test_gpkg_bridge.py', 'tests/...
- const `EDITS` L16 = [('main.py', True, [('gpkg_bridge_cmd', ' print("VitaCAD: GPKG indisponivel:", exc)\n',...

## `aplicar_list.py`  (72 linhas)
- def `_read`(rel) L15-17
- def `main`() L20-68
- const `ROOT` L9 = os.path.dirname(os.path.abspath(__file__))
- const `NEW_FILES` L10 = ['core/list_ops.py', 'assistant/tools_list.py', 'ui/list_ui.py']
- const `REQUIRED` L11 = [(' win._doc_clean_fp = win._fingerprint()\n', ' try: # comando LIST + ferramenta list_...
- const `OPTIONAL` L12 = {'ui/file_ops.py': [(' from ui.print_dialog import PlotDialog\n self.commands.cancel(si...

## `aplicar_live_basemap.py`  (138 linhas)
- def `_p`(rel) L21-22
- def `_read`(rel) L25-30
- def `log`(msg) L33-39
- def `plan`() L42-80
- def `reverter`() L83-96
- def `main`() L99-134
- const `ROOT` L13 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L14 = 'live_basemap'
- const `NEW_FILES` L15 = ['core/live_basemap.py', 'ui/live_basemap_ui.py', 'tests/test_live_basemap.py', 'tests/...
- const `REQUIRES` L16 = ['core/basemaps.py', 'ui/basemap_ui.py', 'ui/basemap_menu.py']
- const `EDITS` L18 = [('cad_viewport.py', True, [('background_hook', ' painter.save()\n painter.fillRect(rec...

## `aplicar_memorial_coords.py`  (139 linhas)
- def `_p`(rel) L26-27
- def `_read`(rel) L30-35
- def `log`(msg) L38-44
- def `plan`() L47-81
- def `reverter`() L84-97
- def `main`() L100-135
- const `ROOT` L19 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L20 = 'memorial_coords'
- const `NEW_FILES` L21 = ['model/coordparse.py', 'tests/test_coordparse.py', 'tests/test_memoparse_br.py']
- const `EDITS` L23 = [('model/memoparse.py', True, [('_info=None', 'def scan(text):\n', 'def scan(text, datu...

## `aplicar_mundo_utm.py`  (133 linhas)
- def `_p`(rel) L20-21
- def `_read`(rel) L24-29
- def `log`(msg) L32-38
- def `plan`() L41-75
- def `reverter`() L78-91
- def `main`() L94-129
- const `ROOT` L13 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L14 = 'mundo_utm'
- const `NEW_FILES` L15 = ['tests/test_mundo_utm.py']
- const `EDITS` L17 = [('core/doc_ops.py', True, [('WORLD_HALF =', '_DOC_ATTRS = ("dxf_units",)\n', '_DOC_ATT...

## `aplicar_osnap.py`  (133 linhas)
- def `_p`(rel) L20-21
- def `_read`(rel) L24-29
- def `log`(msg) L32-38
- def `plan`() L41-75
- def `reverter`() L78-91
- def `main`() L94-129
- const `ROOT` L13 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L14 = 'osnap'
- const `NEW_FILES` L15 = ['core/osnap_ops.py', 'core/osnap_ext.py', 'ui/osnap_ui.py', 'tests/test_osnap_ops.py',...
- const `EDITS` L17 = [('main.py', True, [('osnap_ui', ' win.show()\n return app.exec()\n', ' try: # controle...

## `aplicar_pedit.py`  (132 linhas)
- def `_p`(rel) L19-20
- def `_read`(rel) L23-28
- def `log`(msg) L31-37
- def `plan`() L40-74
- def `reverter`() L77-90
- def `main`() L93-128
- const `ROOT` L13 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L14 = 'pedit'
- const `NEW_FILES` L15 = ['core/pedit_ops.py', 'core/pedit_cmd.py', 'tests/test_pedit_ops.py', 'tests/test_pedit...
- const `EDITS` L16 = [('main.py', True, [('pedit_cmd', ' win.show()\n return app.exec()\n', ' try: # PEDIT e...

## `aplicar_pointstyle.py`  (140 linhas)
- def `prel`(rel) L32-33
- def `log`(msg) L34-40
- def `read`(rel) L41-49
- def `plan`() L50-82
- def `encode`(bom, eol, tx) L83-85
- def `reverter`() L86-98
- def `main`() L99-138
- const `ROOT` L12 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L13 = 'pointstyle'
- const `NEWFILES` L14 = ['core/point_style.py', 'ui/point_style_ui.py', 'tests/test_point_style.py']
- const `CAT` L15 = ' "CPTABLE": "CogoPoints: tabela de pontos editavel",\n "POINTSTYLE": "Estilo dos ponto...
- const `EDITS` L20 = [('core/cmd_catalog_extra.py', '"POINTSTYLE"', ' "CPTABLE": "CogoPoints: tabela de pont...

## `aplicar_pointstyle_fix1.py`  (129 linhas)
- def `prel`(rel) L21-22
- def `log`(msg) L23-29
- def `read`(rel) L30-38
- def `plan`() L39-71
- def `encode`(bom, eol, tx) L72-74
- def `reverter`() L75-87
- def `main`() L88-127
- const `ROOT` L12 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L13 = 'pointstyle_fix1'
- const `NEWFILES` L14 = ['core/point_style.py', 'ui/point_style_ui.py', 'tests/test_point_style.py']
- const `EDITS` L15 = [('ui/cogo_table_ui.py', '_vc_props_panel', 'panel = propsboard.find_panel(win)', 'pane...

## `aplicar_pointstyle_fix2.py`  (133 linhas)
- def `prel`(rel) L25-26
- def `log`(msg) L27-33
- def `read`(rel) L34-42
- def `plan`() L43-75
- def `encode`(bom, eol, tx) L76-78
- def `reverter`() L79-91
- def `main`() L92-131
- const `ROOT` L11 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L12 = 'pointstyle_fix2'
- const `NEWFILES` L13 = ['ui/point_style_layers.py', 'tests/test_point_style_layers.py']
- const `EDITS` L14 = [('main.py', 'point_style_layers.install(win)', 'print("VitaCAD: Point Style indisponiv...

## `aplicar_polish_1d.py`  (118 linhas)
- def `_p`(rel) L16-17
- def `_read`(rel) L20-25
- def `log`(msg) L28-34
- def `plan`() L37-66
- def `main`() L69-114
- const `ROOT` L11 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L12 = 'polish_1d'
- const `EDITS` L13 = [('ui/qt_messages.py', '"QFont::setPointSize', ' "QWindowsWindow::setGeometry: Unable t...

## `aplicar_prompt_basemaps_pdf.py`  (184 linhas)
- def `_p`(rel) L66-67
- def `_read`(rel) L70-75
- def `log`(msg) L78-84
- def `plan`() L87-126
- def `reverter`() L129-142
- def `main`() L145-180
- const `ROOT` L18 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L19 = 'prompt_basemaps_pdf'
- const `NEW_FILES` L20 = ['core/basemaps.py', 'assistant/prompt_examples.py', 'ui/basemap_ui.py', 'tests/test_ba...
- const `EDITS` L25 = [('core/list_ops.py', True, [('_DRAW_VERBS', ' t = strip_accents(text).lower()\n if _EX...
- const `REQ_LINE` L63 = '# Opcional: imagens de fundo (BASEMAP)\nPillow>=10.0\nnumpy>=1.24\n'

## `aplicar_qt_msgs.py`  (37 linhas)
- def `main`() L11-33
- const `ROOT` L6 = os.path.dirname(os.path.abspath(__file__))
- const `TARGET` L7 = os.path.join(ROOT, 'main.py')
- const `EDITS` L8 = [(' app = QApplication(sys.argv)\n', ' try: # silencia avisos inofensivos do Qt (ui/qt_...

## `aplicar_quadro_props.py`  (129 linhas)
- def `_p`(rel) L20-21
- def `_read`(rel) L24-29
- def `log`(msg) L32-38
- def `plan`() L41-77
- def `main`() L80-125
- const `ROOT` L13 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L14 = 'quadro_props'
- const `NEW_FILES` L15 = ['core/propsinfo.py', 'ui/propsboard.py', 'tests/test_propsinfo.py', 'tests/test_propsb...
- const `NEED` L16 = ('ui/panels.py',)
- const `EDITS` L17 = [('main.py', 'propsboard.install(win)', ' win.show()\n', ' try: # quadro de propriedade...

## `aplicar_rtk_2g1.py`  (125 linhas)
- def `_p`(rel) L20-21
- def `_read`(rel) L24-29
- def `log`(msg) L32-38
- def `plan`() L41-73
- def `main`() L76-121
- const `ROOT` L14 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L15 = 'rtk_2g1'
- const `NEW_FILES` L16 = ['core/rtk_tools.py', 'core/rtk_tools_cmd.py', 'tests/test_rtk_tools.py']
- const `EDITS` L17 = [('main.py', 'rtk_tools_cmd.install(win)', ' win.show()\n', ' try: # RTKLIB 2G-1: confi...

## `aplicar_rtk_2g2.py`  (129 linhas)
- def `_p`(rel) L20-21
- def `_read`(rel) L24-29
- def `log`(msg) L32-38
- def `plan`() L41-77
- def `main`() L80-125
- const `ROOT` L13 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L14 = 'rtk_2g2'
- const `NEW_FILES` L15 = ['core/rtk_proc.py', 'core/rtk_proc_cmd.py', 'tests/test_rtk_proc.py']
- const `NEED` L16 = ('core/rtk_tools.py', 'core/rtk_tools_cmd.py')
- const `EDITS` L17 = [('main.py', 'rtk_proc_cmd.install(win)', ' win.show()\n', ' try: # RTKLIB 2G-2: PPK/PP...

## `aplicar_rtk_2g2b.py`  (129 linhas)
- def `_p`(rel) L20-21
- def `_read`(rel) L24-29
- def `log`(msg) L32-38
- def `plan`() L41-77
- def `main`() L80-125
- const `ROOT` L13 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L14 = 'rtk_2g2b'
- const `NEW_FILES` L15 = ['core/rtk_async.py', 'tests/test_rtk_async.py']
- const `NEED` L16 = ('core/rtk_tools.py', 'core/rtk_tools_cmd.py', 'core/rtk_proc.py', 'core/rtk_proc_cmd.py')
- const `EDITS` L17 = [('main.py', 'rtk_async.install(win)', ' win.show()\n', ' try: # RTK 2G-2b: processamen...

## `aplicar_rtk_dedup.py`  (129 linhas)
- def `_p`(rel) L20-21
- def `_read`(rel) L24-29
- def `log`(msg) L32-38
- def `plan`() L41-77
- def `main`() L80-125
- const `ROOT` L13 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L14 = 'rtk_dedup'
- const `NEW_FILES` L15 = ['core/rtk_dedup.py', 'tests/test_rtk_dedup.py', 'PENDENCIAS_VitaCAD.md']
- const `NEED` L16 = ('core/rtk_async.py', 'core/rtk_proc_cmd.py', 'core/rtk_tools_cmd.py')
- const `EDITS` L17 = [('core/rtk_async.py', '"LACUNAS", "DEDUP")', 'ASYNC_SUBS = ("PPK", "PPP", "CONVERT", "...

## `aplicar_rtk_posimp.py`  (129 linhas)
- def `_p`(rel) L20-21
- def `_read`(rel) L24-29
- def `log`(msg) L32-38
- def `plan`() L41-77
- def `main`() L80-125
- const `ROOT` L13 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L14 = 'rtk_posimp'
- const `NEW_FILES` L15 = ['core/pos_import.py', 'ui/posimport.py', 'tests/test_pos_import.py', 'tests/test_pos_p...
- const `NEED` L16 = ('core/propsinfo.py', 'ui/propsboard.py', 'core/rtk_async.py')
- const `EDITS` L17 = [('main.py', 'posimport.install(win)', ' win.show()\n', ' try: # RTK POSIMP: importar ....

## `aplicar_space_v2.py`  (100 linhas)
- def `_p`(rel, base=ROOT) L17-18
- def `log`(msg) L21-27
- def `_rb`(path) L30-32
- def `main`() L35-96
- const `ROOT` L12 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L13 = 'space_v2'
- const `FILES` L14 = ['ui/space_key.py', 'tests/test_space_key.py']

## `aplicar_uid.py`  (47 linhas)
- def `main`() L16-43
- const `ROOT` L9 = os.path.dirname(os.path.abspath(__file__))
- const `TARGET` L10 = os.path.join(ROOT, 'ui', 'file_ops.py')
- const `NEW_FILES` L11 = ['core/provenance.py', 'core/uid_ops.py', 'ui/uid_ui.py']
- const `EDITS` L13 = [('NEW_ALIASES = {"NEW", "QNEW", "NOVO"}\n', 'NEW_ALIASES = {"NEW", "QNEW", "NOVO"}\n\n...

## `aplicar_width_guard.py`  (40 linhas)
- def `main`() L11-36
- const `ROOT` L6 = os.path.dirname(os.path.abspath(__file__))
- const `TARGET` L7 = os.path.join(ROOT, 'main.py')
- const `EDITS` L8 = [(' win.show()\n', ' try: # largura dos paineis laterais (ui/width_guard.py)\n from ui ...

## `aplicar_zoom_longe.py`  (133 linhas)
- def `_p`(rel) L20-21
- def `_read`(rel) L24-29
- def `log`(msg) L32-38
- def `plan`() L41-75
- def `reverter`() L78-91
- def `main`() L94-129
- const `ROOT` L13 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L14 = 'zoom_longe'
- const `NEW_FILES` L15 = ['tests/test_zoom_longe.py']
- const `EDITS` L17 = [('core/doc_ops.py', True, [('def scene_rect_covering', 'def display_name(path):\n', 'd...

## `cad_viewport.py`  (869 linhas)
- class `IsoPlane`(Enum) L33-56
  - atributos de classe: `NONE = auto()`; `TOP = auto()`; `RIGHT = auto()`; `LEFT = auto()`
  - def `angles`(self) L40-42  @property
  - def `ortho_angles`(self) L45-47  @property
  - def `label`(self) -> str L50-52  @property
  - def `next`(self) L54-56
- class `OsnapHit`() L60-63
  - atributos de classe: `entity = None`
- class `CADTheme`() L74-88
  - atributos de classe: `background = '#000000'`; `grid_minor = '#1E1E1E'`; `grid_major = '#323232'`; `axis_x = '#662222'`; `axis_y = '#226622'`; `crosshair = '#FFFFFF'`; `osnap = '#FFA500'`; `tracking = '#7A7A7A'`; `window_line = '#3366FF'`; `crossing_line = '#33CC33'`; `tooltip_bg = '#1E1E1E'`; `tooltip_fg = '#E0E0E0'`
- class `CADState`(QObject) L91-169
  - atributos de classe: `changed = Signal(str, object)`; `_BOOLS = {'ortho', 'osnap', 'grid', 'snap', 'polar', 'dynamic_inpu...`; `_FLOAT_MIN = {'grid_spacing': 1e-09, 'snap_spacing': 1e-09, 'polar_inc...`; `_MUTEX = {'ortho': 'polar', 'polar': 'ortho'}`; `reset_transient = end_command`
  - self.* no __init__: `_ready`, `ortho`, `osnap`, `grid`, `snap`, `polar`, `dynamic_input`, `isoplane`, `grid_spacing`, `snap_spacing`, `polar_increment`, `polar_tolerance`, `crosshair_size`, `pickbox_size`, `aperture_size`, `grid_style`, `grid_major_every`, `ucs_icon`, `osnap_tooltip`, `osnap_modes`, `active_command`, `last_command`, `base_point`
  - def `__init__`(self, parent=None) L102-127
  - def `__setattr__`(self, name, value) L129-142
  - def `toggle`(self, name: str) -> bool L144-150
  - def `cycle_isoplane`(self) L152-154
  - def `is_iso`(self) -> bool L157-158  @property
  - def `begin_command`(self, name) L160-163
  - def `end_command`(self) L165-167
- class `CADViewport`(QGraphicsView) L172-846
  - atributos de classe: `coordinates_changed = Signal(float, float)`; `point_clicked = Signal(QPointF)`; `confirm_or_repeat = Signal()`; `cancel_command = Signal()`; `key_typed = Signal(str)`; `key_forwarded = Signal(object)`; `zoom_changed = Signal(float)`; `selection_requested = Signal(QRectF, bool)`; `osnap_changed = Signal(object)`; `MIN_SCALE = 1e-06`; `MAX_SCALE = 10000.0`; `_TOGGLE_KEYS = {Qt.Key.Key_F3: 'osnap', Qt.Key.Key_F5: 'isoplane', Qt.Ke...`
  - self.* no __init__: `state`, `theme`, `_is_panning`, `_pan_last`, `_last_viewport_pos`, `_current_scene_pos`, `_cursor_inside`, `_zoom_step`, `_view_stack`, `_last_push`, `_osnap_provider`, `_osnap_hit`, `_tracking_angle`, `auto_selection_window`, `_sel_pending`, `_sel_active`, `_sel_anchor`, `_sel_current`, `_sel_press_pos`, `_sel_press_screen`, `_first_show`
  - def `__init__`(self, scene, state, parent=None) L193-231
  - def `apply_theme`(self, theme) L233-236
  - def `_build_cache`(self) L238-261
  - def `zoom_level`(self) -> float L264-265  @property
  - def `units_per_pixel`(self) -> float L268-270  @property
  - def `cursor_scene_pos`(self) -> QPointF L273-274  @property
  - def `set_osnap_provider`(self, provider) L276-277
  - def `constrain`(self, raw_pos, base=None, use_osnap: bool=True) -> QPointF L279-317
  - def `_apply_constraints`(self, raw_pos) L319-320
  - def `_get_allowed_ortho_angles`(self) L322-323
  - def `_set_osnap_hit`(self, hit) L325-332
  - def `_translate_pixels`(self, delta) L334-338
  - def `_zoom_at`(self, factor, viewport_pos=None) L340-353
  - def `_commit_view`(self) L355-359
  - def `_ensure_scene_bounds`(self) L361-375
  - def `_scene_at`(self, viewport_pos) L377-380
  - def `_to_view`(self, scene_pt) L382-384
  - def `_refresh_cursor_pos`(self) L386-389
  - def `_push_view`(self, debounce: bool=False) L391-398
  - def `zoom_previous`(self) -> bool L400-405
  - def `zoom_in`(self) L407-409
  - def `zoom_out`(self) L411-413
  - def `zoom_extents`(self, margin: float=0.06) -> bool L415-425
  - def `zoom_window`(self, rect) L427-442
  - def `reset_view`(self) L444-448
  - def `pan_to`(self, scene_pos) L450-453
  - def `restore_transform`(self, t) L455-458
  - def `start_selection_window`(self, anchor) L460-464
  - def `update_selection_window`(self, pos) L466-468
  - def `end_selection_window`(self) L470-478
  - def `wheelEvent`(self, event) L480-489
  - def `mousePressEvent`(self, event) L491-519
  - def `mouseMoveEvent`(self, event) L521-546
  - def `mouseReleaseEvent`(self, event) L548-571
  - def `mouseDoubleClickEvent`(self, event) L573-578
  - def `enterEvent`(self, event) L580-583
  - def `leaveEvent`(self, event) L585-589
  - def `resizeEvent`(self, event) L591-593
  - def `showEvent`(self, event) L595-602
  - def `keyPressEvent`(self, event) L604-643
  - def `_grid_step`(self, scale) L645-655
  - def `drawBackground`(self, painter, rect) L657-706
  - def `drawForeground`(self, painter, rect) L708-723
  - def `_draw_crosshair`(self, painter) L725-748
  - def `_draw_osnap_marker`(self, painter) L750-779
  - def `_draw_tracking`(self, painter) L781-789
  - def `_draw_dynamic_input`(self, painter) L791-803
  - def `_draw_tooltip`(self, painter, x, y, text, fg=None) L805-818
  - def `_draw_selection_window`(self, painter) L820-833
  - def `_draw_ucs_icon`(self, painter) L835-846
- def `cad_pen`(color, width_px: int=1, style: Qt.PenStyle=Qt.PenStyle.SolidLine) -> QPen L20-25
- def `_ang_distance`(a: float, b: float) -> float L28-30
- const `__all__` L16 = ['IsoPlane', 'CADState', 'CADViewport', 'CADTheme', 'OsnapHit', 'cad_pen']
- const `_MISSING` L17 = object()
- const `OSNAP_LABELS` L66 = {'endpoint': 'Ponto final', 'midpoint': 'Ponto medio', 'center': 'Centro', 'intersectio...

## `condensar_vitacad.py`  (762 linhas)
- class `Parts`() L493-511
  - def `__init__`(self, out: pathlib.Path, prefix: str, max_kb: int) L494-495
  - def `add`(self, block: str) L497-502
  - def `flush`(self) L504-511
- def `norm`(n: str) -> str L76-77
- def `sha1_bytes`(b: bytes) -> str L80-81
- def `decode`(raw: bytes) -> str L84-90
- def `is_backup`(rel: str) -> bool L93-94
- def `matches`(rel: str, patterns) -> bool L97-98
- def `scan`(root: pathlib.Path) L102-125
- def `module_name`(rel: str) -> str L128-129
- def `_sig`(node) -> str L133-144
- def `_dec`(node) -> list L147-154
- def `_preview`(v, n=90) -> str L157-163
- def `_left_info`(node) L166-183
- def `_base_name`(node) L186-187
- def `_str_values`(c) L190-195
- def `_good_cmd`(v: str) -> bool L198-199
- def `analyze`(rel: str, text: str) -> dict L202-306
- def `strip_code`(text: str) -> str L310-346
- def `_norm_key`(k: str) -> str L402-403
- def `equivalent`(target: str, cmd: str) -> bool L406-407
- def `collect_evidence`(results: dict, excluded) -> dict L410-425
- def `compat_report`(ev: dict) -> tuple L428-470
- def `commands_rows`(ev: dict) -> list L473-489
- def `build`(root: pathlib.Path, args) -> int L514-737
- def `main`(argv=None) -> int L740-758
- const `VERSAO` L53 = '2.1'
- const `SKIP_DIRS` L54 = {'__pycache__', '.git', '.venv', 'venv', 'node_modules', '.pytest_cache', 'build', 'dis...
- const `SKIP_SUFFIX` L55 = ('.pyc', '.bak', '.tmp', '.log', '.zip', '.dxf', '.dwg', '.png', '.jpg', '.pdf', '.gguf...
- const `SKIP_PREFIX` L56 = ('VITACAD_REF', 'VitaCAD_mapa', 'VitaCAD_compactado')
- const `TEXT_EXT` L57 = {'.py', '.md', '.txt', '.json', '.toml', '.ini', '.cfg', '.qss', '.bat', '.ps1', '.csv'...
- const `MAX_FILE_KB` L58 = 600
- const `BACKUP_RX` L59 = re.compile('(^|/)(_backup[^/]*|space_v2)/')
- const `EVID_EXCLUDE` L60 = ['condensar_vitacad.py', 'mapear_vitacad.py', 'aplicar_*.py', 'diag_*.py', 'tests/*', '...
- const `STRONG_VARS` L61 = {'name', 'cmd', 'command', 'token', 'cmdname', 'tok', 'h', 'head', 'first'}
- const `SEQ_VARS` L62 = {'parts', 'words', 'toks', 'tokens', 'argv', 'args'}
- const `WEAK_VARS` L63 = {'up', 'op', 'sub', 't', 'verb', 'arg', 'rest', 'mode', 'kind', 'opt', 'word'}
- const `STOP_NAMES` L64 = {'HEADER', 'ENDSEC', 'EOF', 'SECTION', 'ENTITIES', 'TABLES', 'VERTEX', 'SEQEND', 'CLASS...
- const `SHORTCUT_RX` L65 = re.compile('^((Ctrl|Shift|Alt|Meta)\\+)+[A-Za-z0-9\\[\\]\\\\\\-]+$|^F\\d{1,2}$')
- const `NAMES_RX` L66 = re.compile('ALIAS|NAMES$|COMMANDS?$|CMDS?$', re.I)
- const `STRICT_ALIAS_RX` L67 = re.compile('ALIASES?$', re.I)
- const `SUBS_RX` L68 = re.compile('SUBS$|SUBCOMMANDS?$', re.I)
- const `CMD_RX` L69 = re.compile('^[A-Z][A-Z0-9_\\-]{0,30}$')
- const `KEY_ATTR` L70 = {'Key_Escape': 'Esc'}
- const `STD_KEYS` L71 = {'Save': 'Ctrl+S', 'Open': 'Ctrl+O', 'New': 'Ctrl+N', 'Print': 'Ctrl+P', 'Undo': 'Ctrl+...
- const `_AC` L351 = '\nA ARC CAD2D|Z ZOOM CAD2D|W WBLOCK CAD2D|S STRETCH CAD2D|X EXPLODE CAD2D|E ERASE CAD2...
- const `AUTOCAD_ALIASES` L375 = []
- const `ALIAS_EQUIV` L382 = {'MTEXT': {'TEXT', 'MTEXT'}, 'TEXT': {'TEXT', 'MTEXT'}, 'AREA': {'AREACALC', 'AREA'}, '...
- const `AUTOCAD_KEYS` L389 = [('F1', 'Ajuda'), ('F2', 'Janela de texto'), ('F3', 'Object snap'), ('F4', '3D osnap'),...

## `diag_qtfont.py`  (29 linhas)
- def `handler`(mode, ctx, msg) L19-24

## `main.py`  (152 linhas)
- def `main`() -> int L9-148

## `mapear_vitacad.py`  (182 linhas)
- def `sha`(b) L21-22
- def `outline`(text) L25-51
- def `main`() L54-179
- const `SKIP_DIRS` L14 = {'__pycache__', '.git', '.venv', 'venv', 'node_modules', '.pytest_cache', 'build', 'dis...
- const `TEXT_EXT` L16 = {'.py', '.md', '.txt', '.json', '.toml', '.ini', '.cfg', '.qss', '.bat', '.ps1', '.csv'...
- const `BIN_NOTE` L17 = {'.dxf', '.png', '.jpg', '.pdf', '.zip', '.gguf', '.pyc', '.exe', '.dll', '.ods', '.docx'}
- const `MAX_FILE_KB` L18 = 600

## `adapters/scene_adapter.py`  (166 linhas)
- class `SceneAdapter`() L17-166
  - self.* no __init__: `scene`, `model`, `items`, `selected`, `selection_color`, `on_selection_changed`, `_font`
  - def `__init__`(self, scene: QGraphicsScene, model) L18-25
  - def `_pen`(self, e, locked=False) L27-41
  - def `_path`(self, pts, close=False) L43-49
  - def `_text_item`(self, pos, text, height, rotation, color, center=False) L51-61
  - def `_build_one`(self, e, pen, color) L63-104
  - def `_build`(self, e) L106-123
  - def `add`(self, eid) L125-128
  - def `remove`(self, ids) L130-133
  - def `refresh`(self, ids=None) L135-137
  - def `rebuild`(self) L139-145
  - def `set_selection`(self, ids) L147-153
  - def `sync`(self) L155-159
  - def `draw_order`(self, ids, front=True) L161-166

## `assistant/backend.py`  (304 linhas)
- class `LlamaBackend`() L104-172
  - self.* no __init__: `llm`, `path`, `profile`, `last_error`
  - def `__init__`(self) L105-109
  - def `loaded`(self) L112-113  @property
  - def `load`(self, path, profile) L115-140
  - def `unload`(self) L142-149
  - def `decide`(self, system, user, tools) L151-172
- def `_ram_gb`() L32-60
- def `_vram_gb`() L63-74
- def `probe`() L77-93
- def `llama_available`() L96-101
- def `parse_call`(text) L175-192
- def `_nums`(text) L196-203
- def `_sel_one`(adapter, model, kinds=None) L206-213
- def `rule_decide`(text, ex) L216-304
- const `CLASSES` L15 = [{'classe': '1.0-1.6B Q4_K_M', 'ram_gb': 1.1, 'vram_gb': 1.4, 'ctx': 2048, 'min_ram': 3...
- const `DEFAULT_PROFILE` L26 = {'model_path': '', 'chat_template': 'chatml', 'n_ctx': 2048, 'n_threads': 5, 'n_gpu_lay...

## `assistant/boot.py`  (20 linhas)
- def `install`() L7-17

## `assistant/confirm.py`  (113 linhas)
- def `_raw`(text) L28-30
- def `_norm`(text) L33-34
- def `extract_origin`(text) L37-39
- def `classify`(text) L42-57
- def `_move_pending`(p, org) L60-74
- def `register`() L77-113
- const `_APPLY` L14 = re.compile('^(pode |por favor |entao )?(continu\\w*|segu\\w*|prossig\\w*|aplic\\w*|conf...
- const `_DISCARD` L17 = re.compile('^(descart\\w*|cancel\\w*|nao|desconsider\\w*|esquec\\w*|deixa( pra la)?|abo...
- const `_REDRAW` L19 = re.compile('^(continu\\w*|entao|agora|pode|por favor)?\\s*(desenh\\w*|crie|criar|gere|g...
- const `_REDRAW_ORG` L22 = re.compile('^(continu\\w*\\s+|entao\\s+|agora\\s+|pode\\s+)?(desenh\\w*|crie|criar|gere...
- const `_SHAPES` L24 = re.compile('quadrado|circulo|linha|retangulo|tabela|lista|arco|texto|hachura|cota|bloco')
- const `_ORG` L25 = re.compile('(?:origem|\\bem\\b|no ponto|\\bponto\\b|coordenadas?)\\D{0,25}?(-?\\d+(?:\\...

## `assistant/context.py`  (94 linhas)
- def `estimate_tokens`(text) L16-17
- def `_pt`(p) L20-21
- def `build`(model, adapter, state, profile='padrao', max_tools=None) L24-71
- def `render`(ctx, tools, mode='compact') L74-84
- def `budget_warning`(text, profile='padrao') L87-94
- const `PROFILES` L6 = {'minimo': {'selection': 4, 'points': 0, 'parcels': 0, 'layers': 0, 'tools': 'compact',...

## `assistant/contract.py`  (281 linhas)
- class `ToolSpec`() L23-38
  - atributos de classe: `args = field(default_factory=dict)`; `mutating = False`; `example = ''`; `needs = ''`
  - def `required`(self) L32-33
  - def `schema_json`(self) L35-38
- class `Ledger`() L59-122
  - self.* no __init__: `entries`
  - def `__init__`(self) L62-63
  - def `add`(self, value, source, note='') L65-72
  - def `add_text`(self, text, source='user_text') L74-83
  - def `add_obj`(self, obj, source='context', note='') L85-98
  - def `allows`(self, value) L100-106
  - def `origin_of`(self, value) L108-116
  - def `report`(self) L118-122
- class `AuditRow`() L248-255
  - atributos de classe: `detail = ''`; `provenance = field(default_factory=dict)`
- class `Audit`() L258-281
  - self.* no __init__: `rows`, `limit`
  - def `__init__`(self, limit=500) L259-261
  - def `add`(self, source, tool, args, status, detail='', provenance=None) L263-268
  - def `report`(self) L270-276
  - def `as_json`(self) L278-281
- def `fld`(type_, role, desc, required=False, default=None, lo=None, hi=None, choices=None, items=None, ref_kind=None) L41-56
- def `resolve_ref`(kind, value, model) L125-150
- def `validate`(spec: ToolSpec, args: dict, ledger: Ledger, model, strict=True) L153-244
- const `NUM_RE` L17 = re.compile('[-+]?[0-9]+(?:[.,][0-9]+)?(?:[eE][-+]?[0-9]+)?')
- const `ROLES` L18 = ('fact', 'setting', 'ref', 'path', 'text')
- const `TYPES` L19 = ('number', 'integer', 'string', 'boolean', 'array', 'enum')

## `assistant/llm_safety.py`  (234 linhas)
- class `Cancelled`(Exception) L22-23
- def `_idents`(body) L26-48
- def `validate_gbnf`(text) L51-69
- def `_busy_box`(QtW, QtC, parent, title, cancel_event) L72-93
- def `run_in_thread`(fn, title='Assistente pensando', cancel=None) L96-155
- def `_inject_cancel`(llm, cancel) L158-171
- def `register`() L174-234
- const `NAME_RX` L18 = re.compile('^[a-zA-Z][a-zA-Z0-9-]*$')
- const `_IDENT` L19 = re.compile('[A-Za-z_][A-Za-z0-9_-]*')

## `assistant/prompt_examples.py`  (107 linhas)
- def `_numbers`(obj) L48-58
- def `select`(tools, limit=MAX_EXAMPLES) L61-75
- def `build_block`(tools, limit=MAX_EXAMPLES) L78-86
- def `register`() L89-107
- const `MAX_EXAMPLES` L14 = 14
- const `EXAMPLES` L16 = [('desenhe um quadrado de 10 com origem em 1000,1000', {'tool': 'draw_rectangle', 'args...

## `assistant/prompts.py`  (142 linhas)
- def `system_prompt`(tools, extra='') L40-44
- def `_glit`(s) L47-51
- def `_key`(name) L54-55
- def `_val_grammar`(f) L61-75
- def `build_grammar`(tools) L78-122
- def `tool_doc`(tools, full=False) L125-142
- const `Q` L4 = chr(34)
- const `B` L5 = chr(92)
- const `CORE_RULES` L7 = ['R1 Voce e um roteador de ferramentas do VitaCAD. Nao escreva texto livre.', 'R2 Escol...
- const `DEFAULT_TASK` L19 = 'PEDIDO DO USUARIO: {user}' + chr(10) + 'Devolva apenas o JSON da chamada.'
- const `DEFAULT_REPAIR` L21 = 'A chamada anterior foi REJEITADA pelo validador.' + chr(10) + 'Erros: {errors}' + chr(...
- const `CHAT_TEMPLATES` L26 = {'chatml': '<|im_start|>system' + chr(10) + '{system}' + chr(10) + '<|im_end|>' + chr(1...
- const `_SCHAR` L58 = '[a-zA-Z0-9_ .,:;()/+<>=*#%]' + '*'

## `assistant/runtime.py`  (215 linhas)
- class `Decision`() L13-21
  - atributos de classe: `ok = False`; `message = ''`; `errors = field(default_factory=list)`; `preview = field(default_factory=dict)`; `result = field(default_factory=dict)`
- class `Assistant`() L24-215
  - self.* no __init__: `ex`, `state`, `backend`, `audit`, `ledger`, `context_profile`, `strict_provenance`, `prefer_rules`, `auto_apply_readonly`, `operator_notes`, `task_template`, `repair_template`, `pending`, `transcript`, `last_context`
  - def `__init__`(self, model, adapter, commands, viewport, state, window=None) L25-40
  - def `say`(self, who, text) L43-46
  - def `context_text`(self) L48-54
  - def `_seed_ledger`(self, user_text, ctx) L56-62
  - def `_validate`(self, name, args) L64-68
  - def `ask`(self, user_text) L71-96
  - def `_resolve`(self, call, source, user_text, ctx_txt) L98-170
  - def `apply_pending`(self) L172-200
  - def `discard_pending`(self) L202-209
  - def `catalog_text`(self) L211-212
  - def `grammar_text`(self) L214-215

## `assistant/sandbox.py`  (78 linhas)
- class `SandboxError`(ValueError) L32-33
- def `calc`(expression: str) L36-78
- const `MAX_LEN` L12 = 220
- const `MAX_NODES` L13 = 140
- const `FUNCS` L15 = {'abs': abs, 'round': round, 'min': min, 'max': max, 'int': int, 'float': float, 'sqrt'...
- const `CONSTS` L23 = {'pi': math.pi, 'e': math.e, 'tau': math.tau}
- const `_NODES` L25 = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Call, ast.Name, ast.Load, as...

## `assistant/tools.py`  (785 linhas)
- class `ExecContext`() L20-25
  - atributos de classe: `window = None`
- def `_az`(a, b) L28-29
- def `_dms`(v) L32-46
- def `_rumo`(az) L49-57
- def `_geodesy`() L60-69
- def `_pt_of`(ex, name) L72-74
- def `_poly_pts`(ex, eid) L77-79
- def `_draw_table`(ex, rows, ox, oy, row_h, text_h) L82-109
- def `_origin`(ex, args) L112-118
- def `h_stats`(a, ex, dry) L122-130
- def `h_layers`(a, ex, dry) L133-144
- def `h_selection`(a, ex, dry) L147-155
- def `h_entity`(a, ex, dry) L158-170
- def `h_points`(a, ex, dry) L173-185
- def `h_parcels`(a, ex, dry) L188-200
- def `h_segment`(a, ex, dry) L203-215
- def `h_az_pts`(a, ex, dry) L218-225
- def `h_dist_pts`(a, ex, dry) L228-234
- def `h_metrics`(a, ex, dry) L237-251
- def `h_utm_geo`(a, ex, dry) L254-262
- def `h_geo_utm`(a, ex, dry) L265-273
- def `h_calc`(a, ex, dry) L276-281
- def `h_seg_table`(a, ex, dry) L284-318
- def `h_pt_table`(a, ex, dry) L321-332
- def `h_parcel_table`(a, ex, dry) L335-354
- def `h_memorial`(a, ex, dry) L357-382
- def `h_north`(a, ex, dry) L385-397
- def `h_new_point`(a, ex, dry) L400-410
- def `h_new_polyline`(a, ex, dry) L413-426
- def `h_new_line`(a, ex, dry) L429-434
- def `h_dim`(a, ex, dry) L437-458
- def `h_hatch`(a, ex, dry) L461-475
- def `h_traverse`(a, ex, dry) L478-494
- def `h_contours`(a, ex, dry) L497-512
- def `h_volume`(a, ex, dry) L515-527
- def `h_closure`(a, ex, dry) L530-542
- def `h_overlap`(a, ex, dry) L545-556
- def `h_subdiv`(a, ex, dry) L559-572
- def `h_export_dxf`(a, ex, dry) L575-588
- def `h_export_points`(a, ex, dry) L591-608
- def `h_export_ods`(a, ex, dry) L611-620
- def `_table_style`() L627-629
- def `dispatch`(name, args, ex, dry=False) L782-785
- const `DATUMS` L14 = ['WGS84', 'SIRGAS2000', 'SAD69', 'CORREGO_ALEGRE']
- const `PATTERNS` L15 = ['SOLID', 'ANSI31', 'ANSI32', 'ANSI33', 'ANSI34', 'ANSI37', 'ANSI38', 'ISO02W100', 'ISO...
- const `_ORIGIN` L623 = {'origin_x': fld('number', 'setting', 'Origem X da tabela', default=0.0), 'origin_y': f...
- const `TOOLS` L632 = [ToolSpec('drawing_stats', 'consulta', 'Estatisticas e limites do desenho', {}, example...
- const `HANDLERS` L761 = {'drawing_stats': h_stats, 'list_layers': h_layers, 'get_selection': h_selection, 'enti...
- const `BY_NAME` L779 = {t.name: t for t in TOOLS}

## `assistant/tools_draw.py`  (200 linhas)
- def `strip_accents`(s) L16-17
- def `_layer_check`(ex, layer) L20-23
- def `_with_layer`(ex, layer, fn) L26-33
- def `h_rect`(a, ex, dry) L36-51
- def `h_circle`(a, ex, dry) L54-70
- def `h_line_xy`(a, ex, dry) L73-83
- def `_clar`(q) L115-116
- def `route_draw`(text) L119-162
- def `register`() L169-200
- const `_LAYER` L86 = fld('string', 'text', 'Camada (vazio = atual)', default='')
- const `SPECS` L87 = [ToolSpec('draw_rectangle', 'desenho', 'Desenha retangulo/quadrado por canto (ou centro...
- const `HANDLERS` L106 = {'draw_rectangle': h_rect, 'draw_circle': h_circle, 'draw_line_xy': h_line_xy}
- const `_N` L109 = '-?\\d+(?:\\.\\d+)?'
- const `_VERB` L110 = re.compile('\\b(desenh|crie|criar|cria|trac|faca|fazer|insira|inserir|adicion|gere|gera...
- const `_PAIR` L111 = re.compile('(' + _N + ')\\s*(?:[,;x]|\\bpor\\b)\\s*(' + _N + ')')
- const `_ORIGIN` L112 = re.compile('\\b(?:origem|em|no ponto|ponto|centro|canto)\\b\\D{0,14}?(' + _N + ')\\s*[,...
- const `_COMMA_PAIR` L166 = re.compile('(-?\\d+(?:\\.\\d+)?)\\s*[,;x]\\s*(-?\\d+(?:\\.\\d+)?)')

## `assistant/tools_list.py`  (71 linhas)
- def `h_list_entities`(a, ex, dry) L15-29
- def `register`() L41-61
- const `NAME` L12 = 'list_entities'
- const `SPEC` L32 = ToolSpec(NAME, 'consulta', 'Lista entidades (tipo, camada, selecao) com centro/raio/ver...

## `assistant/tools_table.py`  (160 linhas)
- def `_data`(e) L28-51
- def `_rows`(ex, a) L54-81
- def `h_entity_table`(a, ex, dry) L84-95
- def `strip_accents`(s) L113-114
- def `route_table`(text) L117-138
- def `register`() L141-160
- const `KINDS` L20 = ['circle', 'line', 'polyline', 'arc', 'text', 'hatch', 'dimension', 'insert']
- const `_KIND_STEMS` L21 = [('circul', 'circle'), ('polilinh', 'polyline'), ('linha', 'line'), ('arco', 'arc'), ('...
- const `LABELS` L23 = {'circle': 'CIRCULO', 'line': 'LINHA', 'polyline': 'POLILINHA', 'arc': 'ARCO', 'text': ...
- const `ORIGIN_RX` L25 = re.compile('(?:origem|\\bem\\b|no ponto|\\bponto\\b|coordenadas?)\\D{0,25}?(-?\\d+(?:\\...
- const `SPEC` L98 = ToolSpec('draw_entity_table', 'desenho', 'Tabela no desenho com ID, tipo, camada, UID e...

## `core/area_fillet_cmd.py`  (468 linhas)
- class `_Pt`() L20-28
  - def `__init__`(self, x, y) L21-22
  - def `x`(self) L24-25
  - def `y`(self) L27-28
- class `AreaSession`() L71-205
  - self.* no __init__: `cm`
  - def `__init__`(self, cm) L72-74
  - def `_sync`(self) L76-84
  - def `prompt`(self) L86-95
  - def `begin`(self) L97-103
  - def `_to_object`(self, select_all=False) L105-114
  - def `on_point`(self, p) L116-126
  - def `submit`(self, text) L128-166
  - def `confirm`(self) L168-189
  - def `_report`(self, a, p, n, unit) L191-205
- class `FilletSession`() L208-345
  - self.* no __init__: `cm`
  - def `__init__`(self, cm) L209-211
  - def `radius`(self) L213-214
  - def `_sync`(self) L216-221
  - def `prompt`(self) L223-229
  - def `begin`(self) L231-237
  - def `on_point`(self, p) L239-267
  - def `submit`(self, text) L269-296
  - def `confirm`(self) L298-311
  - def `execute`(self, r) L313-345
- def `mkpt`(x, y) L31-36
- def `xy`(p) L39-42
- def `num`(text) L45-49
- def `fmt`(v) L52-53
- def `set_pick`(cm, on) L56-64
- def `_log`(cm, msg) L67-68
- def `area_prims`(pts, cur) L349-362
- def `fillet_prims`(pts) L365-367
- def `_patch_shapes`() L370-383
- def `install`(win) L386-468
- const `AREA_NAMES` L8 = {'AREA', 'AREACALC', 'AA'}
- const `FILLET_NAMES` L9 = {'FILLET', 'F', 'CONCORD'}
- const `OBJ_WORDS` L10 = {'O', 'OBJECT', 'OBJETO'}
- const `ADD_WORDS` L11 = {'A', 'ADD', 'ADICIONAR', 'SOMAR'}
- const `SUB_WORDS` L12 = {'S', 'SUBTRACT', 'SUBTRAIR'}
- const `RAD_WORDS` L13 = {'R', 'RADIUS', 'RAIO'}
- const `UNDO_WORDS` L14 = {'U', 'UNDO', 'DESFAZER'}
- const `CLOSE_WORDS` L15 = {'C', 'CLOSE', 'FECHAR'}
- const `ALL_WORDS` L16 = {'ALL', 'TODOS'}
- const `SIGN` L17 = {'new': 1.0, 'add': 1.0, 'sub': -1.0}

## `core/area_fillet_ops.py`  (102 linhas)
- def `poly_area`(pts) L7-16
- def `poly_perimeter`(pts, closed=True) L19-26
- def `area_of_entities`(model, ids) L29-47
- def `line_intersection`(a, b, c, d) L50-60
- def `kept_end`(a, b, corner, pick) L63-71
- def `fillet_lines`(l1, q1, l2, q2, radius) L74-102
- const `EPS` L4 = 1e-09

## `core/basemap_ops.py`  (182 linhas)
- def `provider_rows`(cfg) L21-32
- def `provider_label`(row) L35-43
- def `menu_model`(cfg) L46-61
- def `set_network`(cfg, on) L64-67
- def `set_active_provider`(cfg, sid, confirm_license=None) L70-83
- def `add_provider`(cfg, sid, url, name='', scheme='xyz', ext='png', attribution='', min_zoom=0, max_zoom=19, key='') L86-105
- def `remove_provider`(cfg, sid) L108-117
- def `apply_coord_settings`(cfg, datum, zone, south, off_e, off_n) L120-141
- def `parse_pixel`(text, default=1.0) L144-149
- def `load_command`(pixel) L152-153
- def `cache_info`(cfg, limit=20000) L156-173
- def `status_lines`(cfg) L176-182
- const `EXTS` L14 = ('png', 'jpg', 'jpeg', 'webp')
- const `SCHEMES` L15 = ('xyz', 'tms', 'quadkey')
- const `DATUMS` L16 = ('SIRGAS2000', 'SAD69', 'CORREGO_ALEGRE', 'WGS84')
- const `NET_WARNING` L17 = 'Rede LIGADA: o VitaCAD pode baixar tiles. Respeite os termos de uso e a atribuicao de ...

## `core/basemaps.py`  (426 linhas)
- class `BasemapConfig`() L157-254
  - self.* no __init__: `path`, `custom`, `active`, `datum`, `zone`, `south`, `allow_network`, `acknowledged`, `keys`, `offset`, `cache_root`
  - def `__init__`(self, path=None) L160-172
  - def `sources`(self) L174-177
  - def `add_source`(self, sid, url, name=None, scheme='xyz', ext='png', attribution='', min_zoom=0, max_zoom=19, needs_key=False) L179-195
  - def `remove_source`(self, sid) L197-198
  - def `set_active`(self, sid) L200-203
  - def `acknowledge`(self, sid) L205-208
  - def `can_download`(self, sid) L210-220
  - def `to_dict`(self) L222-225
  - def `save`(self) L227-232
  - def `load`(self) L234-251
  - def `cache_for`(self, sid) L253-254
- class `DownloadJob`() L258-322
  - self.* no __init__: `cache`, `tiles`, `_fetch`, `_stop`, `_delay`, `_on_done`, `finished`, `_thread`
  - def `__init__`(self, cfg: BasemapConfig, sid: str, tiles, fetcher: Optional[Callable]=None, delay_s: float=0.05, on_done: Optional[Callable]=None) L261-278
  - def `start`(self) L280-282
  - def `cancel`(self) L284-285
  - def `join`(self, timeout=None) L287-288
  - def `_http_fetch`(self, url) L290-294
  - def `_run`(self) L296-318
  - def `status`(self) L320-322
- def `epsg_for`(datum: str, zone: Optional[int]=None, south: bool=True) -> Optional[int] L70-78
- def `datum_to_wgs84`(lat, lon, datum='SIRGAS2000', h=0.0) L81-90
- def `wgs84_to_datum`(lat, lon, datum='SIRGAS2000', h=0.0) L93-99
- def `ortho_to_ellipsoidal`(H, N) L102-106
- def `ellipsoidal_to_ortho`(h, N) L109-112
- def `quadkey`(x, y, z) L116-125
- def `build_url`(src: dict, x, y, z, key: str='') -> str L128-136
- def `zoom_for_pixel`(pixel_m: float, lat: float, min_zoom=0, max_zoom=19) -> int L139-145
- def `_is_image`(data: bytes) -> bool L148-149
- def `default_config_path`() L153-154
- def `_merc_px`(lon, lat, z) L326-333
- def `plan_raster`(bbox_utm, zone, south=True, datum='SIRGAS2000', pixel_m=1.0, zoom=None, offset=(0.0, 0.0), max_zoom=19) L336-355
- def `build_utm_raster`(bbox_utm, zone, south, datum, pixel_m, zoom, tile_getter: Callable, out_png, offset=(0.0, 0.0), source_info=None, ctrl=17) L358-426
- const `USER_AGENT` L23 = 'VitaCAD/1.0 (basemap; contato do usuario no cadastro da fonte)'
- const `MAX_TILES_PER_JOB` L24 = 256
- const `MAX_RASTER_PIXELS` L25 = 16000000
- const `ATTR_FILE_SUFFIX` L26 = '.fonte.json'
- const `BUILTIN_SOURCES` L28 = {'osm': {'name': 'OpenStreetMap (mapa)', 'url': 'https://tile.openstreetmap.org/{z}/{x}...
- const `_ZONES_S` L54 = list(range(18, 26))
- const `CRS_BRASIL` L55 = {'SIRGAS2000': {'geographic': 4674, 'utm_s': {z: 31960 + z for z in _ZONES_S}, 'note': ...
- const `VERTICAL_DATUMS` L63 = {'IMBITUBA': 'Datum vertical do SGB (maregrafo de Imbituba-SC); referencia ortometrica ...

## `core/calc_engine.py`  (345 linhas)
- class `CalcError`(Exception) L27-28
- class `Calculator`() L86-345
  - atributos de classe: `_RX_DMS = re.compile('(\\d+(?:\\.\\d+)?)\\s*\\u00b0\\s*(?:(\\d+(?:\...`; `_TOK = re.compile('\\s*(\\d+(?:\\.\\d*)?(?:[eE][+-]?\\d+)?|\\.\\...`; `_BIN = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b...`
  - self.* no __init__: `angle`, `disp`, `vars`, `ans`, `last_xy`
  - def `__init__`(self) L87-92
  - def `_to_rad`(self, x) L94-99
  - def `_from_rad`(self, x) L101-106
  - def `set_angle`(self, mode) L108-111
  - def `cycle_angle`(self) L113-116
  - def `set_display`(self, kind, n=None) L118-128
  - def `_prep`(self, expr) L132-147
  - def `_implicit_mul`(self, s) L151-172
  - def `_funcs`(self) L174-195
  - def `_tan`(self, x) L197-201
  - def `_pol`(self, x, y) L203-205
  - def `_rec`(self, r, th) L207-210
  - def `_ev`(self, n, fn) L216-252
  - def `evaluate`(self, expr) L254-270
  - def `calculate`(self, expr) L272-277
  - def `store`(self, name, value=None) L279-283
  - def `recall`(self, name) L285-286
  - def `m_plus`(self, value=None) L288-289
  - def `m_minus`(self, value=None) L291-292
  - def `clear_memory`(self) L294-296
  - def `format`(self, x) L298-314
  - def `_sci`(x, n) L317-328  @staticmethod
  - def `to_dms_text`(self, x=None) L330-331
  - def `to_fraction_text`(self, x=None, max_den=9999) L333-345
- def `_fixed`(x, n) L21-24
- def `_fact`(x) L31-34
- def `_npr`(n, r) L37-40
- def `_ncr`(n, r) L43-46
- def `_cbrt`(x) L49-50
- def `dms_to_deg`(d, m=0.0, s=0.0) L53-55
- def `deg_to_dms`(x) L58-71
- def `format_dms`(x) L74-77
- const `MODES_ANGLE` L17 = ('DEG', 'RAD', 'GRA')
- const `VARS` L18 = ('A', 'B', 'C', 'D', 'E', 'F', 'X', 'Y', 'M')
- const `_FUNC_NAMES` L80 = {'sin', 'cos', 'tan', 'asin', 'acos', 'atan', 'sinh', 'cosh', 'tanh', 'asinh', 'acosh',...

## `core/cmd_catalog_extra.py`  (35 linhas)
- const `EXTRA_COMMANDS` L3 = {'COGO': 'CogoPoints: COGO ON/OFF (desenho nativo dos pontos)', 'COGOSTYLE': 'CogoPoint...

## `core/cmd_suggest.py`  (169 linhas)
- def `strip_accents`(s) L28-29
- def `_norm`(s) L32-33
- def `applicable`(text) L36-41
- def `_valid`(name) L44-45
- def `collect_from_modules`(modules) L48-63
- def `build_catalog`(tables, registry=None, base_table=None, hidden=(), extra=None) L66-118
- def `_score`(token, e, recent) L121-148
- def `suggest`(catalog, text, history=(), limit=30) L151-164
- def `label`(item) L167-169
- const `NAME_RE` L13 = re.compile('^[A-Z][A-Z0-9_]{0,23}$')
- const `TOKEN_RE` L14 = re.compile('^[A-Za-z][A-Za-z0-9_]{0,23}$')
- const `BASE_DESC` L16 = {'LINE': 'Linha', 'PLINE': 'Polilinha', 'CIRCLE': 'Circulo', 'RECTANG': 'Retangulo', 'A...

## `core/cogo.py`  (485 linhas)
- class `_SP`() L43-50
  - atributos de classe: `z = 0.0`; `code = ''`; `desc = ''`; `ids = field(default_factory=list)`
- def `norm`(n) L23-24
- def `find_attr`(obj, *targets) L27-33
- def `call`(obj, *targets) L36-39
- def `_real_sp_class`(model=None) L53-69
- def `sp_class`(model=None) L72-76
- def `sp_dict`(model) L79-85
- def `is_point`(e) L88-89
- def `new_cp`(**kw) L92-95
- def `point_entities`(model) L98-99
- def `next_number`(model) L102-103
- def `_free_name`(used, base) L106-110
- def `ensure`(model, sp_cls=None) L113-156
- def `resolve_layer`(model, name) L159-182
- def `create`(model, name, x, y, z=0.0, code='', desc='', layer=LAYER_DEFAULT, sp_cls=None) L185-211
- def `remove`(model, name) L214-222
- def `set_attrs`(model, name, attrs=None, z_ortho=None, **fields) L225-240
- def `style`(model) L243-249
- def `parse_style`(tokens) L252-284
- def `marker_spec`(kind, size) L287-299
- def `label_lines`(model, e, st) L302-319
- def `render_point`(adapter, e, pen, color, qt) L322-351
- def `_san`(v) L355-356
- def `dxf_records`(model) L359-372
- def `dxf_inject`(text, records) L375-384
- def `parse_dxf_points`(text) L387-445
- def `_autotype`(v) L448-454
- def `apply_dxf_points`(model, pts) L457-473
- def `diag_lines`(model) L476-485
- const `APPID` L16 = 'VITACAD_COGO'
- const `LAYER_DEFAULT` L17 = 'TOPOPONTOS'
- const `MARKERS` L18 = ('cruz', 'x', 'ponto', 'circulo', 'quadrado', 'cruzcirculo')
- const `FIELDS` L19 = ('numero', 'nome', 'cota', 'desc', 'cod')
- const `DEFAULT_STYLE` L20 = {'marker': 'cruz', 'size': 10.0, 'labels': 'auto', 'fields': ['nome', 'cota'], 'auto_li...

## `core/cogo_cmd.py`  (467 linhas)
- class `PointSession`() L249-329
  - def `__init__`(self, cm, win) L250-252
  - def `prompt`(self) L254-256
  - def `begin`(self) L258-263
  - def `_next_name`(self) L265-274
  - def `create`(self, x, y, z=None) L276-290
  - def `on_point`(self, p) L292-294
  - def `submit`(self, text) L296-326
  - def `confirm`(self) L328-329
- class `PickSession`() L332-373
  - def `__init__`(self, cm, win) L333-334
  - def `begin`(self) L336-346
  - def `on_point`(self, p) L348-361
  - def `submit`(self, text) L363-370
  - def `confirm`(self) L372-373
- def `_rect`(x, y, w, h) L24-29
- def `_selected_points`(win) L32-34
- def `_ids_for`(win, tokens) L37-44
- def `_fmt_row`(r) L47-50
- def `_zoom`(win, rs) L53-61
- def `cmd_list`(win, args) L64-107
- def `_find_target`(win, token) L110-118
- def `_parse_edit`(args) L121-129
- def `cmd_edit`(win, args) L132-168
- def `cmd_group`(win, args) L171-209
- def `cmd_conv`(win, args) L212-235
- def `cmd_table`(win, args) L238-243
- def `register_names`() L376-381
- def `install`(win) L384-467
- const `NAMES` L10 = {'CPOINT', 'CPEDIT', 'CPLIST', 'CPGROUP', 'CPCONV', 'CPTABLE'}
- const `ARG_NAMES` L11 = {'CPOINT', 'CPEDIT', 'CPLIST', 'CPGROUP', 'CPCONV', 'CPTABLE'}
- const `OPT_RX` L12 = re.compile('^(z|cota|cod|codigo|desc|descricao|nome|prefixo)\\s*=\\s*(.*)$', re.I)
- const `NUM_SPLIT` L13 = re.compile('[;,\\s]+')
- const `HELP` L14 = {'CPOINT': 'CPOINT [Z=cota] [COD=codigo] [DESC=texto] [NOME=prefixo] - clique ou digite...
- const `HANDLERS` L246 = {'CPLIST': cmd_list, 'CPEDIT': cmd_edit, 'CPGROUP': cmd_group, 'CPCONV': cmd_conv, 'CPT...

## `core/cogo_table.py`  (375 linhas)
- def `split_args`(text) L27-33
- def `groups_of`(cp) L36-43
- def `row_of`(e) L46-51
- def `rows`(model) L54-56
- def `_num`(v) L59-64
- def `parse_filter`(text) L67-78
- def `_match_num`(cur, op, v) L81-91
- def `match`(row, preds) L94-112
- def `filter_rows`(rs, text) L115-117
- def `_natural`(s) L120-121
- def `sort_rows`(rs, field='number', desc=False) L124-136
- def `to_csv`(rs, sep=';', decimal='.') L139-152
- def `write_csv`(path, rs, sep=';', decimal='.') L155-158
- def `parse_groups`(value) L161-171
- def `edit_point`(model, eid, **f) L174-231
- def `group_counts`(model) L234-239
- def `add_to_group`(model, ids, gname) L242-253
- def `remove_from_group`(model, ids, gname) L256-268
- def `group_ids`(model, gname) L271-273
- def `delete_group`(model, gname) L276-277
- def `_natural_name`(n) L284-285
- def `detect_legacy`(model) L288-332
- def `convert_legacy`(model, only=None) L335-358
- def `bbox`(rs) L361-365
- def `zoom_rect`(rs, margin=0.15, min_size=20.0) L368-375
- const `GROUP_KEY` L10 = 'grupos'
- const `COLUMNS` L11 = (('number', 'No'), ('name', 'Nome'), ('x', 'E'), ('y', 'N'), ('z', 'Z'), ('z_ortho', 'Z...
- const `NUMERIC` L13 = {'number', 'x', 'y', 'z', 'z_ortho'}
- const `EDITABLE` L14 = ('number', 'name', 'x', 'y', 'z', 'z_ortho', 'code', 'desc', 'groups')
- const `FIELD_ALIAS` L15 = {'numero': 'number', 'num': 'number', 'no': 'number', 'nome': 'name', 'name': 'name', '...
- const `_NAME_RX` L19 = re.compile('^[\\w.+\\-]{1,40}$')
- const `_GROUP_RX` L20 = re.compile('^[A-Z0-9_\\-]{1,24}$')
- const `_FILTER_RX` L21 = re.compile('^([A-Za-z]+)(<=|>=|!=|=|~|<|>)(.*)$')
- const `_TOK_RX` L24 = re.compile('(?:[^\\s"\']|"[^"]*"|\'[^\']*\')+')

## `core/command_manager.py`  (688 linhas)
- class `CommandManager`(QObject) L74-688
  - atributos de classe: `request_import = Signal()`; `request_export = Signal()`
  - self.* no __init__: `_cmd`, `_step`, `_pts`, `_sel`, `_preview`, `_undo`, `_redo`, `_off_dist`, `_off_a`, `_off_target`, `_mirror_p1`, `_hatch_pattern`, `_hatch_angle`, `_hatch_spacing`, `_dim_target`
  - def `__init__`(self, state, model, adapter, scene, viewport, cli) L78-97
  - def `push_undo`(self) L99-100
  - def `pop_undo`(self) L102-104
  - def `start`(self, token) L106-134
  - def `_prompt`(self) L136-140
  - def `_finish`(self, msg=None) L142-151
  - def `cancel`(self, silent=False) L153-154
  - def `repeat_last`(self) L156-160
  - def `confirm`(self) L162-169
  - def `submit`(self, text) L171-279
  - def `_confirm_command`(self) L281-330
  - def `on_point`(self, p) L332-543
  - def `_accept_value`(self, val) L545-557
  - def `on_selection`(self, rect, crossing) L559-566
  - def `import_dxf`(self, path) L568-579
  - def `export_dxf`(self, path) L581-587
  - def `_push_undo`(self) L589-593
  - def `undo`(self) L595-602
  - def `redo`(self) L604-611
  - def `_cursor_dir`(self) L613-618
  - def `_linear_kind`(self, p1, p2, q) L620-622
  - def `_linear_value`(self, kind, p1, p2) L624-629
  - def `_clear_preview`(self) L631-634
  - def `_update_preview`(self) L636-688
- def `_t`(p) L70-71
- const `ALIASES` L15 = {'L': 'LINE', 'LINE': 'LINE', 'PL': 'PLINE', 'PLINE': 'PLINE', 'C': 'CIRCLE', 'CIRCLE':...
- const `UNSUPPORTED` L33 = set()
- const `SELECT_CMDS` L34 = {'ERASE', 'MOVE', 'COPY', 'ROTATE', 'MIRROR', 'TRIM', 'EXTEND'}
- const `LINEAR_DIMS` L35 = {'DIMLINEAR', 'DIMALIGNED'}
- const `RADIAL_DIMS` L36 = {'DIMRADIUS', 'DIMDIAMETER'}
- const `PROMPTS` L38 = {('LINE', 0): 'Specify first point:', ('LINE', 1): 'Specify next point or [Undo]:', ('P...

## `core/commands_ext.py`  (257 linhas)
- class `CommandManagerEx`(CommandManager) L32-257
  - atributos de classe: `request_layers = Signal()`; `request_properties = Signal()`; `request_blocks = Signal()`
  - self.* no __init__: `grips`, `_blk`, `_blk_pos`, `_blk_scale`, `_blk_rot`
  - def `__init__`(self, state, model, adapter, scene, viewport, cli) L37-43
  - def `_ext_prompt`(self) L45-46
  - def `start`(self, token) L48-67
  - def `start_insert`(self, block_name) L69-75
  - def `_finish`(self, msg=None) L77-80
  - def `submit`(self, text) L82-138
  - def `on_point`(self, p) L140-184
  - def `_create_insert`(self) L186-195
  - def `_confirm_command`(self) L197-233
  - def `on_selection`(self, rect, crossing) L235-242
  - def `_update_preview`(self) L244-257
- const `EXT_ALIASES` L12 = {'LA': 'LAYER', 'LAYER': 'LAYER', 'PR': 'PROPERTIES', 'PROPERTIES': 'PROPERTIES', 'MO':...
- const `EXT_PROMPTS` L20 = {('INSERT', 0): 'Enter block name or [?] :', ('INSERT', 1): 'Specify insertion point:',...

## `core/coordinates.py`  (46 linhas)
- class `CoordinateError`(ValueError) L16-17
- def `parse`(text: str, base=None, cursor_dir=None) L20-46
- const `NUM` L7 = '[+-]?(?:\\d+(?:\\.\\d*)?|\\.\\d+)(?:[eE][+-]?\\d+)?'
- const `_RE_XY` L8 = re.compile(f'^(?P<x>{NUM})\\s*,\\s*(?P<y>{NUM})(?:\\s*,\\s*(?P<z>{NUM}))?$')
- const `_RE_REL` L9 = re.compile(f'^@\\s*(?P<x>{NUM})\\s*,\\s*(?P<y>{NUM})(?:\\s*,\\s*(?P<z>{NUM}))?$')
- const `_RE_POL` L10 = re.compile(f'^@\\s*(?P<d>{NUM})\\s*<\\s*(?P<a>{NUM})$')
- const `_RE_APOL` L11 = re.compile(f'^(?P<d>{NUM})\\s*<\\s*(?P<a>{NUM})$')
- const `_RE_ABS` L12 = re.compile(f'^#\\s*(?P<x>{NUM})\\s*,\\s*(?P<y>{NUM})$')
- const `_RE_DDE` L13 = re.compile(f'^(?P<d>{NUM})$')

## `core/dimensor2_commands.py`  (40 linhas)
- class `CommandManagerDim2`(_Base) L31-40
  - atributos de classe: `request_dim2 = Signal(int)`
  - def `start`(self, token) L34-40
- const `D2_ALIASES` L17 = {'DIMENSOR2': 'PANEL', 'LEGAL2': 'PANEL', 'SHPIN': 'SHP', 'SHPOUT': 'SHP', 'SHP': 'SHP'...
- const `D2_TAB` L27 = {'PANEL': 0, 'SHP': 0, 'RETIFICA': 1, 'SIG': 2, 'ONR': 3, 'VISTORIA': 3, 'CROQUI': 4, '...

## `core/dimstyle_cmd.py`  (230 linhas)
- class `DStyle`() L29-208
  - self.* no __init__: `win`, `cm`, `path`
  - def `__init__`(self, win, store_path=None) L30-33
  - def `book`(self) L36-37  @property
  - def `log`(self, msg) L39-40
  - def `dims`(self) L42-43
  - def `save`(self) L45-49
  - def `run`(self, rest) L51-66
  - def `_arg`(self, args, i, what) L68-71
  - def `c_list`(self, args) L74-82
  - def `c_show`(self, args) L84-93
  - def `c_fields`(self, args) L95-101
  - def `c_diff`(self, args) L103-108
  - def `_mut`(self, fn, msg) L111-120
  - def `c_set`(self, args) L122-125
  - def `c_new`(self, args) L127-130
  - def `c_copy`(self, args) L132-134
  - def `c_rename`(self, args) L136-138
  - def `c_mod`(self, args) L140-154
  - def `c_delete`(self, args) L156-159
  - def `c_reset`(self, args) L161-163
  - def `c_apply`(self, args) L165-178
  - def `c_save`(self, args) L181-182
  - def `c_load`(self, args) L184-188
  - def `c_export`(self, args) L190-195
  - def `c_import`(self, args) L197-208
- def `_split`(rest) L22-26
- def `install`(win, store_path=None) L211-230
- const `ALIASES` L19 = {'DSTYLE': 'DSTYLE', 'ESTILOSCOTA': 'DSTYLE'}

## `core/dimstyle_mgr.py`  (203 linhas)
- class `_MemSettings`() L18-21
  - self.* no __init__: `d`
  - def `__init__`(self) L19-19
  - def `get`(self, k, default=None) L20-20
  - def `set`(self, k, v) L21-21
- class `ManagerModel`() L28-203
  - self.* no __init__: `win`, `cm`, `settings`, `_saver`, `pending`
  - def `__init__`(self, win, saver=None, settings=None) L29-37
  - def `book`(self) L41-42  @property
  - def `dims`(self) L44-45
  - def `names`(self) L47-48
  - def `usage`(self) L50-51
  - def `save`(self) L53-58
  - def `style_for_edit`(self, name) L61-66
  - def `set_field`(self, name, field, raw) L68-81
  - def `is_dirty`(self, name=None) L83-87
  - def `discard`(self, name=None) L89-94
  - def `reapply`(self, names) L96-107
  - def `commit`(self, update_dims=True) L109-126
  - def `_do`(self, fn) L129-136
  - def `set_current`(self, name) L138-141
  - def `new`(self, name, base=None) L143-144
  - def `copy`(self, src, name) L146-147
  - def `rename`(self, old, new) L149-157
  - def `delete`(self, name, replace_with=None) L159-165
  - def `reset`(self, name) L167-172
  - def `import_file`(self, path, mode='rename') L174-176
  - def `export_file`(self, path, names=None) L178-180
  - def `apply_all`(self, name) L182-183
  - def `apply_selected`(self, name) L185-187
  - def `_apply`(self, name, ids) L189-196
  - def `new_dims_enabled`(self) L199-200
  - def `set_new_dims_enabled`(self, on) L202-203
- def `_truthy`(v) L24-25
- const `OPT_NEW` L15 = 'dimstyle/new_use_style'

## `core/dimstyle_store.py`  (135 linhas)
- def `default_path`() L20-21
- def `_payload`(book, names=None) L24-26
- def `_write`(path, data) L29-40
- def `save_library`(book, path=None) L43-46
- def `_read_styles`(path) L49-73
- def `load_library`(book, path=None) L76-101
- def `export_file`(book, path, names=None) L104-106
- def `import_file`(book, path, mode='rename') L109-114
- def `install`(win, path=None) L117-135
- const `VERSION` L17 = 1

## `core/display_ops.py`  (114 linhas)
- class `Profile`() L22-34
  - atributos de classe: `ui_scale = 1.0`; `font_px = 12`; `icon_px = 16`; `icons_only = False`; `left_w = 340`; `right_w = 286`; `cli_h = 132`; `show_left = True`; `show_right = True`; `show_cli = True`; `maximize = False`; `mode = 'auto'`
- def `_clamp`(v, lo, hi) L37-38
- def `profile_from_scale`(s: float, avail_w: float=BASE_W, avail_h: float=BASE_H) -> Profile L41-53
- def `auto_profile`(avail_w: float, avail_h: float) -> Profile L56-61
- def `screen_key`(w: int, h: int, dpr: float=1.0) -> str L64-65
- def `to_json`(p: Profile) -> str L68-69
- def `from_json`(text: str, default: Profile | None=None) -> Profile L72-89
- def `scale_qss`(qss: str, ui_scale: float, font_px: int, base_font: int=BASE_FONT) -> str L96-114
- const `BASE_FONT` L16 = 12
- const `PRESETS` L17 = [('Compacto (72%)', 0.72), ('Pequeno (85%)', 0.85), ('Padrao (100%)', 1.0), ('Grande (1...
- const `_FONT_RX` L92 = re.compile('(font-size:\\s*)(\\d+)px')
- const `_PX_RX` L93 = re.compile('(?<![\\d.])(-?)(\\d+)px')

## `core/doc_ops.py`  (83 linhas)
- def `blank_model`(model) L15-26
- def `entity_bounds`(model, e) L29-38
- def `drawing_bounds`(model, ids=None) L41-47
- def `scene_rect_around`(cx, cy, half=WORLD_HALF) L50-52
- def `scene_rect_covering`(x, y, w, h, min_half=WORLD_HALF) L55-60
- def `display_name`(path) L63-64
- def `fingerprint`(model) -> str L67-83
- const `_DOC_ATTRS` L8 = ('dxf_units',)
- const `WORLD_MERCATOR_HALF` L11 = 20037508.342789244
- const `WORLD_HALF` L12 = 50000000.0

## `core/dxf.py`  (249 linhas)
- class `DxfError`(ValueError) L13-14
- def `_fmt`(v) L17-18
- def `_pairs`(text) L21-28
- def `_f`(data, code, default=0.0) L31-35
- def `_polar`(cx, cy, r, deg) L38-40
- def `dumps`(model) -> str L43-149
- def `save`(path, model) -> int L152-155
- def `loads`(text, model) -> dict L158-244
- def `load`(path, model) -> dict L247-249
- const `NL` L10 = chr(10)

## `core/dxf2000.py`  (376 linhas)
- class `_W`() L17-31
  - self.* no __init__: `out`, `h`
  - def `__init__`(self) L18-20
  - def `p`(self, code, val) L22-24
  - def `handle`(self) L26-28
  - def `text`(self) L30-31
- def `_f`(v) L34-35
- def `_pt`(w, code, x, y, z=0.0) L38-41
- def `dumps`(model) -> str L44-127
- def `_entity`(w, e, owner, blocks, block_handles) L130-201
- def `_hatch`(w, e, owner) L204-230
- def `save`(path, model) L233-236
- def `_pairs`(text) L239-246
- def `loads`(text, model) L249-371
- def `load`(path, model) L374-376
- const `NL` L14 = chr(10)

## `core/dxf_native.py`  (454 linhas)
- class `_W`() L18-32
  - self.* no __init__: `out`, `h`
  - def `__init__`(self) L19-21
  - def `p`(self, c, v) L23-25
  - def `hn`(self) L27-29
  - def `text`(self) L31-32
- def `_f`(v) L35-36
- def `_pt`(w, code, x, y, z=0.0) L39-42
- def `_dimstyle`(w, name, scale=1.0, txt=2.5, arrow=2.5, gap=0.8, exo=1.0, exe=1.5, dli=6.0, dec=2) L45-70
- def `_geom_in_block`(w, e, owner) L73-92
- def `_text_mid`(e) L95-100
- def `_dimension`(w, e, owner, blkname, style) L103-161
- def `geom_unit`(dx, dy) L164-166
- def `dumps`(model, style_name='VITACAD', style_kw=None) -> str L169-281
- def `_plain`(w, e, owner, bh) L284-335
- def `_hatch`(w, e, owner) L338-353
- def `save`(path, model, style_name='VITACAD', style_kw=None) L356-359
- def `_pairs`(text) L362-369
- def `loads`(text, model) L372-449
- def `load_dimensions`(path, model) L452-454
- const `NL` L15 = chr(10)

## `core/dxf_read.py`  (545 linhas)
- class `DxfReadError`(ValueError) L21-22
- class `Prim`() L26-35
  - atributos de classe: `pts = field(default_factory=list)`; `radius = 0.0`; `closed = False`; `text = ''`; `height = 0.0`; `rotation = 0.0`; `layer = '0'`; `aci = None`
- class `Drawing`() L39-42
  - atributos de classe: `layers = field(default_factory=dict)`; `prims = field(default_factory=list)`; `stats = field(default_factory=dict)`
- class `_Ent`() L77-104
  - atributos de classe: `__slots__ = ('kind', 'c', 'verts')`
  - self.* no __init__: `kind`, `c`, `verts`
  - def `__init__`(self, kind) L80-83
  - def `get`(self, code, default=None) L85-89
  - def `f`(self, code, default=0.0) L91-98
  - def `i`(self, code, default=0) L100-101
  - def `all`(self, code) L103-104
- class `_Ctx`() L242-245
  - self.* no __init__: `prims`
  - def `__init__`(self, blocks, stats, kinds) L243-245
- def `decode_bytes`(raw: bytes) -> str L45-55
- def `read_file`(path) -> str L58-60
- def `_pairs`(text) L63-74
- def `_split`(pairs, start) L107-119
- def `_group`(ents) L122-137
- def `aci_to_hex`(n: int) -> str L145-156
- def `clean_text`(s: str, mtext: bool=False) -> str L159-171
- def `_est_width`(text, h) L174-175
- def `mat_mul`(m2, m1) L181-185
- def `mat_pt`(m, p) L188-189
- def `_arc_pts`(cx, cy, r, a0, a1) L192-197
- def `bulge_points`(p1, p2, b, step_deg=5.0) L200-217
- def `_poly_from_verts`(verts, closed) L220-231
- def `_dedupe`(pts) L234-239
- def `_aci_of`(e, inherit) L248-254
- def `_convert`(e, ctx, M, layer_ctx, aci_ctx, depth) L257-418
- def `parse`(text: str) -> Drawing L421-480
- def `parse_file`(path) -> Drawing L483-484
- def `apply`(drawing: Drawing, model) -> dict L490-532
- def `summary_lines`(stats: dict) -> list L535-545
- const `MAX_DEPTH` L16 = 8
- const `MAX_MINSERT` L17 = 5000
- const `SKIP_SILENT` L18 = {'ATTDEF', 'SEQEND', 'VERTEX', 'BLOCK', 'ENDBLK', 'ENDSEC', 'EOF'}
- const `_ACI_BASE` L140 = {1: '#FF0000', 2: '#FFFF00', 3: '#00FF00', 4: '#00FFFF', 5: '#0000FF', 6: '#FF00FF', 7:...
- const `_ACI_SV` L142 = [(1, 1), (0.5, 1), (1, 0.65), (0.5, 0.65), (1, 0.5), (0.5, 0.5), (1, 0.3), (0.5, 0.3), ...
- const `IDENT` L178 = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
- const `_LT_OK` L487 = {'CONTINUOUS', 'DASHED', 'HIDDEN', 'CENTER', 'DASHDOT', 'PHANTOM', 'DOTTED'}

## `core/ext_commands.py`  (72 linhas)
- class `CommandManagerExt`(_Base) L13-72
  - atributos de classe: `request_calc = Signal()`; `request_appload = Signal()`; `request_ext_list = Signal()`; `request_ext_reload = Signal()`
  - self.* no __init__: `ext_host`
  - def `__init__`(self, state, model, adapter, scene, viewport, cli) L19-21
  - def `_ext_active`(self) L23-25
  - def `start`(self, token) L27-48
  - def `submit`(self, text) L50-54
  - def `on_point`(self, p) L56-60
  - def `confirm`(self) L62-66
  - def `cancel`(self, silent=False) L68-72

## `core/extensions.py`  (738 linhas)
- class `ExtensionError`(Exception) L42-43
- class `Request`() L47-52
  - atributos de classe: `default = None`; `keywords = ()`; `base = None`
- class `CommandDef`() L56-61
  - atributos de classe: `aliases = ()`
- class `LoadedExt`() L65-71
  - atributos de classe: `commands = field(default_factory=list)`; `menu_items = field(default_factory=list)`; `unload_hooks = field(default_factory=list)`
- class `ExtensionContext`() L74-101
  - def `__init__`(self, host, info) L77-79
  - def `api`(self) L82-83  @property
  - def `command`(self, name, alias=()) L85-91
  - def `menu_item`(self, label, command, path='Extensoes') L93-95
  - def `on_unload`(self, fn) L97-98
  - def `log`(self, msg) L100-101
- class `API`() L104-287
  - atributos de classe: `prompt = princ`
  - self.* no __init__: `_h`
  - def `__init__`(self, host) L107-108
  - def `getpoint`(self, prompt='Specify point: ', base=None, default=None) L111-112
  - def `getstring`(self, prompt='Enter text: ', default=None) L114-115
  - def `getreal`(self, prompt='Enter number: ', default=None) L117-118
  - def `getint`(self, prompt='Enter integer: ', default=None) L120-121
  - def `getkword`(self, prompt, keywords, default=None) L123-124
  - def `entsel`(self, prompt='Select object: ') L126-127
  - def `ssget`(self, prompt='Select objects: ') L129-130
  - def `princ`(self, msg='') L133-134
  - def `alert`(self, msg) L138-139
  - def `add_line`(self, p1, p2, layer=None) L142-143
  - def `add_circle`(self, center, radius, layer=None) L145-146
  - def `add_polyline`(self, pts, closed=False, layer=None) L148-149
  - def `add_rect`(self, p1, p2, layer=None) L151-152
  - def `add_arc`(self, p1, p2, p3, layer=None) L154-155
  - def `add_text`(self, pos, text, height=None, rotation_deg=0.0, layer=None) L157-162
  - def `erase`(self, ids) L164-166
  - def `move`(self, ids, dx, dy) L168-170
  - def `copy`(self, ids, dx, dy) L172-175
  - def `rotate`(self, ids, base, deg) L177-179
  - def `set_layer`(self, ids, layer) L181-186
  - def `entget`(self, eid) L189-196
  - def `entities`(self, kind=None, layer=None) L198-206
  - def `entlast`(self) L208-210
  - def `layers`(self) L212-214
  - def `current_layer`(self) L217-218  @property
  - def `current_layer`(self, name) L221-223  @current_layer.setter
  - def `getvar`(self, name) L225-229
  - def `setvar`(self, name, value) L231-235
  - def `command`(self, name) L238-240
  - def `regen`(self) L242-243
  - def `distance`(p1, p2) L247-248  @staticmethod
  - def `angle`(p1, p2) L251-252  @staticmethod
  - def `polar`(p, ang, dist) L255-256  @staticmethod
  - def `midpoint`(p1, p2) L259-260  @staticmethod
  - def `inters`(a1, a2, b1, b2, on_segments=True) L263-271  @staticmethod
  - def `rtos`(x, precision=4) L274-275  @staticmethod
  - def `angtos`(rad, precision=2) L278-279  @staticmethod
  - def `deg2rad`(d) L282-283  @staticmethod
  - def `rad2deg`(r) L286-287  @staticmethod
- class `ExtensionHost`() L298-723
  - self.* no __init__: `_refresh`, `manager`, `builtin`, `app_dir`, `user_dir`, `_alert`, `hooks`, `api`, `commands`, `aliases`, `loaded`, `pending`, `_run`, `_deferred`, `_sel`, `last_point`
  - def `__init__`(self, model, state=None, cli=None, refresh=None, manager=None, builtin_names=(), app_dir=None, user_dir=None, alert=None, hooks=None) L301-319
  - def `log`(self, msg) L321-323
  - def `alert`(self, msg) L325-329
  - def `changed`(self) L331-333
  - def `active`(self) L336-337  @property
  - def `_ensure_layer`(self, name) L339-343
  - def `_draw`(self, layer, fn) L345-356
  - def `has_command`(self, token) L358-360
  - def `_register_command`(self, info, name, func, aliases) L362-379
  - def `load_file`(self, path) L381-408
  - def `_drop`(self, path, info=None) L410-426
  - def `unload`(self, path_or_name) L428-435
  - def `reload_all`(self) L437-441
  - def `search_dirs`(self) L443-458
  - def `load_startup`(self) L460-475
  - def `read_autoload`(d) L478-487  @staticmethod
  - def `add_autoload`(self, path) L489-499
  - def `remove_autoload`(self, path) L501-519
  - def `menu_items`(self) L521-525
  - def `describe`(self) L527-535
  - def `run`(self, token) L537-565
  - def `_error`(self, name) L567-570
  - def `_advance`(self, value) L572-594
  - def `_prompt`(self) L596-604
  - def `_finish`(self, error=False) L606-626
  - def `cancel`(self) L628-636
  - def `_resume`(self, value) L638-640
  - def `feed_text`(self, text) L642-681
  - def `_parse_point`(self, t, base) L683-696
  - def `feed_point`(self, p) L698-723
- def `_pt`(p) L290-291
- def `_num`(text) L294-295
- def `_qpt`(p) L726-731
- def `default_user_dir`() L734-738
- const `API_VERSION` L36 = 1
- const `_NAME_RX` L37 = re.compile('^[A-Z][A-Z0-9_]{0,30}$')
- const `SETTABLE_VARS` L38 = ('grid', 'snap', 'ortho', 'osnap', 'polar', 'dynamic_input', 'grid_spacing', 'snap_spac...

## `core/fase3_commands.py`  (47 linhas)
- class `CommandManagerFase3`(_Base) L38-47
  - atributos de classe: `request_fase3 = Signal(int)`
  - def `start`(self, token) L41-47
- const `F3_ALIASES` L20 = {'FASE3': 'PANEL', 'ESPIRAL': 'ESPIRAL', 'CLOTHOID': 'ESPIRAL', 'SUPERELEV': 'SUPERELEV...
- const `F3_TAB` L33 = {'PANEL': 0, 'ESPIRAL': 0, 'SUPERELEV': 1, 'INTERSEC': 2, 'CADERNETA': 3, 'SERIAL': 4, ...

## `core/fase4_commands.py`  (193 linhas)
- class `CommandManagerFase4`(_Base) L56-193
  - atributos de classe: `request_fase4 = Signal(int)`
  - self.* no __init__: `history`, `_dan_pts`, `_dan_radius`, `_ord_base`, `_ord_axis`
  - def `__init__`(self, state, model, adapter, scene, viewport, cli) L59-65
  - def `_push_undo`(self) L68-72
  - def `pop_undo`(self) L74-76
  - def `begin_macro`(self, label) L78-79
  - def `end_macro`(self) L81-82
  - def `undo`(self) L84-92
  - def `redo`(self) L94-102
  - def `start`(self, token) L105-119
  - def `_f4_prompt`(self) L121-122
  - def `_finish`(self, msg=None) L124-126
  - def `submit`(self, text) L128-142
  - def `on_point`(self, p) L144-170
  - def `_do_dan`(self) L172-181
  - def `_confirm_command`(self) L183-193
- def `_t`(p) L52-53
- const `F4_ALIASES` L27 = {'FASE4': 'PANEL', 'LAYOUT': 'LAYOUT', 'LO': 'LAYOUT', 'PLOT': 'LAYOUT', 'VPORT': 'LAYO...
- const `F4_TAB` L40 = {'PANEL': 0, 'LAYOUT': 0, 'DIMANG': 1, 'DIMCONT': 1, 'DIMBASE': 1, 'DIMORD': 1, 'HATCH'...
- const `F4_PROMPTS` L42 = {('DIMANG', 0): 'Specify vertex:', ('DIMANG', 1): 'Specify first extension line point:'...

## `core/fieldbook.py`  (272 linhas)
- def `_f`(tok, default=0.0) L14-18
- def `_rec`(name, e, n, z, code='', desc='') L21-23
- def `detect`(text, filename='') L26-43
- def `parse_sdr33`(text) L46-83
- def `parse_gts7`(text) L86-117
- def `parse_nikon`(text) L120-146
- def `parse_jobxml`(text) L149-166
- def `parse_landxml`(text) L169-189
- def `parse_any`(text, filename='', fmt=None) L192-212
- def `export_landxml`(points, name='VitaCAD', datum='SIRGAS2000') L215-232
- def `export_sdr33`(points) L235-244
- def `observations_to_points`(res, station_xy=None, station_z=0.0, orient_az=0.0) L247-272
- const `NL` L11 = chr(10)

## `core/gpkg.py`  (697 linhas)
- class `GeoPackageError`(Exception) L37-38
- class `GeometryError`(GeoPackageError) L41-42
- class `GeoPackage`() L319-697
  - self.* no __init__: `_depth`
  - def `__init__`(self, conn, path, readonly=False) L320-322
  - def `_connect`(path, readonly) L326-337  @staticmethod
  - def `create`(cls, path, srs_id=-1, overwrite=False, meta=None) L340-379  @classmethod
  - def `open`(cls, path, readonly=False) L382-400  @classmethod
  - def `close`(self) L402-411
  - def `__enter__`(self) L413-414
  - def `__exit__`(self, *a) L416-417
  - def `transaction`(self) L421-437  @contextmanager
  - def `set_meta`(self, key, value) L440-441
  - def `get_meta`(self, key, default=None) L443-448
  - def `ensure_crs`(self, epsg) L450-457
  - def `crs_list`(self) L459-460
  - def `layers`(self) L463-474
  - def `columns`(self, table, geom_column='geom') L476-478
  - def `layer`(self, name) L480-484
  - def `create_layer`(self, name, geom_type, srs_id=None, columns=None, description='', z=False, identifier=None) L486-513
  - def `_layer_meta`(self, layer) L516-521
  - def `_prepare`(self, layer, geom, meta) L523-533
  - def `_prop_cols`(self, layer) L535-536
  - def `add_features`(self, layer, features) L538-554
  - def `_val`(v) L557-562  @staticmethod
  - def `update_feature`(self, layer, fid, geom=False, props=None) L564-584
  - def `delete_feature`(self, layer, fid) L586-591
  - def `_row`(self, r) L593-601
  - def `_load_bool_cols`(self, layer) L603-604
  - def `get_feature`(self, layer, fid) L606-610
  - def `iter_features`(self, layer, bbox=None, where=None, params=()) L612-622
  - def `count`(self, layer) L624-626
  - def `_touch`(self, layer) L628-640
  - def `check`(self) L643-691
  - def `info`(self) L693-697
- def `_coords_ok`(c) L46-52
- def `_dim_of`(geom) L55-76
- def `_check_shapes`(t, c) L79-93
- def `_wkb`(geom, dim) L96-131
- def `_all_xy`(geom) L134-146
- def `is_empty`(geom) L149-150
- def `pack_geometry`(geom, srs_id) L153-163
- def `_read_wkb`(buf, off) L166-216
- def `_header`(blob) L219-235
- def `unpack_geometry`(blob) L238-249
- def `blob_envelope`(blob) L252-262
- def `_st`(idx) L265-274
- def `_st_is_empty`(blob) L277-283
- def `_now`() L287-289
- def `_check_name`(name, what='nome') L292-297
- def `_q`(name) L300-301
- const `APPLICATION_ID` L25 = 1196444487
- const `USER_VERSION` L26 = 10300
- const `SCHEMA_VERSION` L27 = 1
- const `GEOM_TYPES` L28 = ('POINT', 'LINESTRING', 'POLYGON', 'MULTIPOINT', 'MULTILINESTRING', 'MULTIPOLYGON')
- const `COL_TYPES` L29 = {'TEXT': 'TEXT', 'INTEGER': 'INTEGER', 'REAL': 'REAL', 'BOOLEAN': 'BOOLEAN', 'DATETIME'...
- const `NAME_RE` L30 = re.compile('^[A-Za-z_][A-Za-z0-9_]{0,62}$')
- const `RESERVED_PREFIX` L31 = ('gpkg_', 'sqlite_', 'rtree_', 'vitacad_')
- const `_WKB` L32 = {'Point': 1, 'LineString': 2, 'Polygon': 3, 'MultiPoint': 4, 'MultiLineString': 5, 'Mul...
- const `_WKB_NAME` L33 = {v: k for k, v in _WKB.items()}
- const `_ENV_SIZE` L34 = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}
- const `_SCHEMA` L304 = ['CREATE TABLE gpkg_spatial_ref_sys (srs_name TEXT NOT NULL, srs_id INTEGER PRIMARY KEY...

## `core/gpkg_blocks.py`  (191 linhas)
- def `_fields`() L19-21
- def `serialize_template`(t) L24-31
- def `block_signature`(bd) L34-36
- def `_deps`(model, names) L39-47
- def `dumps_blocks`(model) L50-61
- def `loads_blocks`(raw, rep=None) L64-75
- def `insert_features`(e, uid, rep) L79-90
- def `insert_spec`(base, coords, extra, rep, where) L94-110
- def `same_insert`(e, s) L113-114
- def `_has_api`(model) L117-118
- def `filter_resolvable`(model, specs, rep) L121-142
- def `_file_sig`(d) L145-150
- def `_template`(i, d) L153-159
- def `ensure_block`(model, s, _seen=None) L162-182
- def `create_insert`(model, s) L185-191
- const `EPS` L16 = 1e-09

## `core/gpkg_bridge.py`  (658 linhas)
- class `Report`() L42-79
  - self.* no __init__: `_extra_warn`
  - def `__init__`(self) L43-45
  - def `bump`(self, table, key, n=1) L47-49
  - def `skip`(self, kind, n=1) L51-52
  - def `warn`(self, msg) L54-58
  - def `note`(self, msg) L60-62
  - def `lines`(self) L64-76
  - def `text`(self) L78-79
- def `_js`(obj) L34-35
- def `_now`() L38-39
- def `_dedupe`(pts, closed=False) L83-91
- def `_finite`(pts) L94-95
- def `_orient`(a, b, c) L98-99
- def `_self_intersects`(pts) L102-115
- def `_cols`(e, kind, uid) L118-120
- def `ensure_uids`(model) L123-140
- def `_survey`(model) L143-144
- def `entity_features`(e, rep) L148-232
- def `layers_meta`(model) L235-244
- def `ensure_std_layers`(gp) L247-264
- def `_update_rows`(gp, table, items) L267-273
- def `_delete_rows`(gp, table, fids) L276-280
- def `export_model`(model, gp, sync=False) L283-381
- def `_num`(x, default=0.0) L385-390
- def `_props`(raw, rep, where) L393-401
- def `_spec`(table, f, rep) L404-464
- def `read_specs`(gp, rep) L467-490
- def `_same`(e, s) L493-507
- def `plan_import`(model, gp, mode='merge') L510-548
- def `_ensure_layer`(model, name, meta_layers) L551-559
- def `_create`(model, s) L562-575
- def `_stamp`(e, uid, origin, created, used) L578-588
- def `apply_import`(model, items, mode='merge', cad_layers=None) L591-658
- const `PRIMARY` L25 = ('vc_parcelas', 'vc_limites', 'vc_pontos', 'vc_textos')
- const `ALL_TABLES` L26 = PRIMARY + ('vc_vertices',)
- const `CIRCLE_SEGMENTS` L27 = 72
- const `ARC_SEGMENTS` L28 = 64
- const `MAX_CROSS_CHECK` L29 = 600
- const `EPS` L30 = 1e-09
- const `MAX_WARNINGS` L31 = 40

## `core/gpkg_bridge_cmd.py`  (143 linhas)
- class `BridgeCmd`() L24-119
  - self.* no __init__: `win`, `cm`
  - def `__init__`(self, win) L25-27
  - def `log`(self, msg) L29-30
  - def `logs`(self, rep) L32-34
  - def `run`(self, sub, args) L36-43
  - def `_path`(args) L46-49  @staticmethod
  - def `c_export`(self, args) L51-75
  - def `_plan`(self, args) L77-86
  - def `c_previa`(self, args) L88-93
  - def `c_import`(self, args) L95-119
- def `install`(win) L122-143
- const `ALIASES` L20 = {'GPKG', 'GEOPACKAGE'}
- const `SUBS` L21 = {'EXPORT', 'EXPORTAR', 'IMPORT', 'IMPORTAR', 'PREVIA'}

## `core/gpkg_cmd.py`  (154 linhas)
- class `GpkgCmd`() L55-132
  - self.* no __init__: `win`, `cm`
  - def `__init__`(self, win) L56-58
  - def `log`(self, msg) L60-61
  - def `run`(self, rest) L63-78
  - def `c_new`(self, args) L80-97
  - def `c_info`(self, args) L99-110
  - def `c_check`(self, args) L112-120
  - def `c_crs`(self, args) L122-132
- def `create_project`(path, srs_id=-1, overwrite=False) L26-41
- def `_fmt_ext`(e) L44-45
- def `_split`(rest) L48-52
- def `install`(win) L135-154
- const `ALIASES` L19 = {'GPKG', 'GEOPACKAGE'}
- const `STD_COLUMNS` L21 = {'uid': 'TEXT', 'kind': 'TEXT', 'layer_cad': 'TEXT', 'origin': 'TEXT', 'created': 'TEXT...
- const `STD_LAYERS` L22 = {'vc_parcelas': 'POLYGON', 'vc_limites': 'LINESTRING', 'vc_vertices': 'POINT', 'vc_pont...

## `core/gpkg_crs.py`  (75 linhas)
- def `_utm_wkt`(code, base, geogcs, zone, south) L29-35
- def `crs_info`(epsg) L38-59
- def `register_custom`(epsg, name, wkt) L62-69
- def `supported`() L72-75
- const `_WGS84` L11 = 'GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",6378137,298.257223563,AUTHORITY["EP...
- const `_SIRGAS` L14 = 'GEOGCS["SIRGAS 2000",DATUM["Sistema_de_Referencia_Geocentrico_para_las_AmericaS_2000",...
- const `_SAD69` L18 = 'GEOGCS["SAD69",DATUM["South_American_Datum_1969",SPHEROID["GRS 1967 Modified",6378160,...
- const `GEOGRAPHIC` L21 = {4326: ('WGS 84', _WGS84), 4674: ('SIRGAS 2000', _SIRGAS), 4618: ('SAD69', _SAD69)}
- const `UTM_BRASIL` L22 = {}
- const `_custom` L26 = {}

## `core/gpkg_generic.py`  (494 linhas)
- class `GenericError`(Exception) L35-36
- class `Report`() L73-99
  - def `__init__`(self) L74-75
  - def `warn`(self, msg) L77-81
  - def `note`(self, msg) L83-85
  - def `lines`(self) L87-95
  - def `bumpk`(self, kind, what, n=1) L97-99
- def `_norm`(s) L39-42
- def `_num`(v) L45-52
- def `_name`(v) L55-60
- def `_attr`(v) L63-70
- def `guess_mapping`(columns) L103-121
- def `list_layers`(gp) L124-131
- def `layer_lines`(gp) L134-149
- def `parse_options`(tokens, columns=None) L152-196
- def `explode_geometry`(g, rep=None, where='') L200-235
- def `_finite_pts`(pts) L238-239
- def `_has_survey`(model) L243-244
- def `_unique`(name, taken) L247-253
- def `_layer_name`(table, opts) L256-258
- def `plan_layer`(model, gp, table, opts=None, path='') L261-376
- def `apply_plan`(model, plan) L380-418
- def `_safe_col`(name, taken) L422-432
- def `export_points`(model, gp, table=EXPORT_TABLE) L435-494
- const `STD_COLS` L17 = {'fid', 'geom', 'uid', 'kind', 'layer_cad', 'origin', 'created', 'props', 'parcela_uid'...
- const `GUESS` L19 = {'name': ('nome', 'name', 'ponto', 'pto', 'pt', 'id', 'label', 'identificador', 'numero...
- const `OPT_KEYS` L25 = {'nome': 'name', 'z': 'z', 'cota': 'z', 'codigo': 'code', 'desc': 'desc', 'descricao': ...
- const `MODES` L27 = ('atualizar', 'pular', 'novo')
- const `TIPOS` L28 = ('pontos', 'linhas', 'poligonos')
- const `EPS` L29 = 1e-09
- const `MAX_WARN` L30 = 30
- const `EXPORT_TABLE` L31 = 'pontos_topograficos'
- const `BASE_COLS` L32 = ('nome', 'cota', 'codigo', 'descricao')

## `core/gpkg_generic_cmd.py`  (160 linhas)
- def `_path`(arg) L23-25
- def `_logs`(win, lines) L28-30
- def `_refresh`(win) L33-47
- def `_pick_table`(gp, args) L50-59
- def `run`(win, sub, args) L62-112
- def `ptinfo`(win, arg) L115-135
- def `install`(win) L138-160
- const `SUBS` L20 = {'LAYERS': 'LAYERS', 'CAMADAS': 'LAYERS', 'GPREVIA': 'GPREVIA', 'GIMPORT': 'GIMPORT', '...

## `core/grips.py`  (134 linhas)
- class `GripManager`(QObject) L13-134
  - self.* no __init__: `items`, `selection`, `cold`, `_drag`, `_snapshot`, `_hover`
  - def `__init__`(self, model, adapter, scene, viewport, state, push_undo, log) L14-25
  - def `clear`(self) L27-32
  - def `sync`(self, ids) L34-51
  - def `_refresh_positions`(self, eid) L53-62
  - def `_scene_at`(self, pos) L64-65
  - def `_hit`(self, pos) L67-74
  - def `_paint`(self, item, color) L76-77
  - def `eventFilter`(self, obj, event) L79-134
- const `COLD` L8 = '#2D7FF9'
- const `HOT` L9 = '#FF3B30'
- const `HOVER` L10 = '#FFB020'

## `core/importers.py`  (109 linhas)
- def `_num`(tok, default=0.0) L18-22
- def `parse_points`(text, order='PNEZD', delim=',', skip_header=True) L25-55
- def `parse_gsi`(text) L58-92
- def `export_points`(points, order='PNEZD', delim=',', decimals=3) L95-102
- def `detect_format`(text, filename='') L105-109
- const `ORDERS` L7 = {'PNEZD': ('name', 'n', 'e', 'z', 'desc'), 'PENZD': ('name', 'e', 'n', 'z', 'desc'), 'P...

## `core/layout_ops.py`  (309 linhas)
- def `unit_mm`(lay) -> float L23-24
- def `set_unit`(lay, mm: float) -> None L27-28
- def `unit_name`(mm: float) -> str L31-35
- def `guess_unit_mm`(model) -> float L38-55
- def `model_rect`(vp, umm: float) L58-62
- def `mm_per_unit`(vp, umm: float) -> float L65-66
- def `std_scale_at_least`(n: float, presets=None) -> float L69-71
- def `fit_viewport`(vp, bounds, umm: float, margin: float=1.08, standard: bool=True) -> bool L74-82
- def `capture_view`(vp, view_rect, umm: float, standard: bool=True) -> None L85-90
- def `sheet`(lay) L93-96
- def `default_viewport`(lay, name='VP1') L99-102
- def `unique_name`(existing, base='Layout') L105-112
- def `next_layout_name`(existing) L115-119
- def `new_layout`(model, name=None, size='A3', landscape=True, umm=None, with_viewport=True) L122-137
- def `duplicate_layout`(model, name, new_name=None) L140-146
- def `rename_layout`(model, old, new) L149-159
- def `delete_layout`(model, name) L162-168
- def `add_viewport`(lay, name=None) L171-178
- def `vp_to_dict`(v) L182-185
- def `layout_to_dict`(lay) L188-192
- def `layout_from_dict`(d) L195-209
- def `layouts_to_json`(model) -> str L212-215
- def `apply_json`(model, text: str) -> int L218-228
- def `sidecar_path`(dxf_path: str) -> str L231-232
- def `save_sidecar`(model, dxf_path: str) -> str L235-239
- def `load_sidecar`(model, dxf_path: str) -> int L242-247
- def `frame_prims_no_vp`(lay) L250-254
- def `report`(lay) L257-266
- def `format_scale`(n) L274-279
- def `parse_scale`(text, default) L282-297
- def `nearest_standard`(n) L300-302
- def `capture_view_mode`(vp, view_rect, umm, mode='exact') L305-309
- const `UNITS` L15 = {'m': 1000.0, 'cm': 10.0, 'mm': 1.0}
- const `DEFAULT_UNIT_MM` L16 = 1000.0
- const `SCALE_PRESETS` L17 = [1, 2, 5, 10, 20, 25, 50, 100, 125, 200, 250, 500, 750, 1000, 1250, 1500, 2000, 2500, 5...
- const `TB_HEIGHT` L19 = 55.0
- const `SIDE_VERSION` L20 = 1
- const `SCALE_LIST` L270 = [0.01, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 25, 50, 75, 100, 125, 150, 200, 250, 300, 400, 5...

## `core/legal_commands.py`  (91 linhas)
- class `CommandManagerLegal`(_Base) L43-91
  - atributos de classe: `request_legal = Signal(int)`
  - self.* no __init__: `_per_pts`
  - def `__init__`(self, state, model, adapter, scene, viewport, cli) L46-48
  - def `start`(self, token) L50-64
  - def `_finish`(self, msg=None) L66-68
  - def `on_point`(self, p) L70-91
- def `_t`(p) L39-40
- const `LEGAL_ALIASES` L17 = {'LEGAL': 'LEGAL', 'DIMENSOR': 'LEGAL', 'LERMEMO': 'LERMEMO', 'MEMORIALIN': 'LERMEMO', ...
- const `LEGAL_TAB` L32 = {'LEGAL': 0, 'LERMEMO': 0, 'FECHAMENTO': 1, 'SOBREPOE': 2, 'DESMEM': 3, 'LAUDO': 3, 'SI...

## `core/legal_io.py`  (251 linhas)
- def `_zip_write`(path, entries, first_stored=None) L15-23
- def `write_ods`(path, sheets) L36-64
- def `read_ods`(path) L67-91
- def `sigef_sheets`(parcel, res=None) L94-119
- def `write_kml`(path, parcels, zone=0, south=True, datum='SIRGAS2000', kmz=False) L123-148
- def `read_kml`(path) L151-177
- def `write_docx`(path, text) L195-206
- def `read_docx`(path) L209-214
- def `write_rtf`(path, text) L217-226
- def `read_any_text`(path) L229-245
- def `write_text`(path, text) L248-251
- const `NL` L12 = chr(10)
- const `_ODS_MANIFEST` L27 = '<?xml version="1.0" encoding="UTF-8"?><manifest:manifest xmlns:manifest="urn:oasis:nam...
- const `_DOCX_CT` L181 = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.op...
- const `_DOCX_RELS` L188 = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://sc...

## `core/legal_reports.py`  (189 linhas)
- def `_t`(s) L12-13
- def `_br`(v, dec=3) L16-17
- def `memorial`(parcel, tabular=False, confrontantes=None) L20-58
- def `roteiro`(parcel) L61-80
- def `closure_report`(res, diag, title='DIAGNOSTICO DE FECHAMENTO') L83-110
- def `overlap_report`(pairs, gaps_res=None) L113-134
- def `subdivision_report`(chk, mother_label='MAE', part_labels=None) L137-158
- def `comparative_report`(label_a, pts_a, label_b, pts_b, tol=0.05) L161-189
- const `NL` L9 = chr(10)

## `core/list_ops.py`  (224 linhas)
- def `strip_accents`(s: str) -> str L24-25
- def `normalize_kind`(word) L28-35
- def `_r`(v, n=4) L38-39
- def `_pt`(p) L42-43
- def `_length`(pts, closed) L46-50
- def `_area`(pts) L53-59
- def `entity_data`(model, eid, vertex_limit=None, include_uid=False) L62-109
- def `_xyz`(label, p) L112-113
- def `format_entity`(model, eid, vertex_limit=30) L116-167
- def `select_ids`(model, ids=None, kind=None, layer=None) L170-181
- def `summary`(model, ids) L184-189
- def `summary_text`(model, ids) L192-194
- def `route_text`(text) L207-224
- const `KINDS` L14 = ['circle', 'line', 'polyline', 'arc', 'text', 'hatch', 'dimension', 'insert']
- const `LABELS` L15 = {'line': 'LINE', 'circle': 'CIRCLE', 'arc': 'ARC', 'polyline': 'LWPOLYLINE', 'text': 'T...
- const `_STEMS` L17 = [('circul', 'circle'), ('circle', 'circle'), ('circ', 'circle'), ('polilinh', 'polyline...
- const `_EXCLUDE` L198 = re.compile('tabela|quadro|roteiro|memorial|azimut|rumo|fecha|sobrepos|desmembr|utm|geog...
- const `_DATA` L199 = re.compile('coordenad|centro|liste|listar|lista\\b|quais|dados|propriedad|detalh|raio|d...
- const `_DRAW_VERBS` L203 = re.compile('\\b(desenhe|desenhar|desenha|crie|criar|trace|tracar|insira|inserir)\\b')
- const `_LIST_VERBS` L204 = re.compile('\\b(liste|listar|lista|list|conte|contar|quantos|quantas)\\b')

## `core/live_basemap.py`  (257 linhas)
- class `TileFetcher`() L151-257
  - self.* no __init__: `src`, `cache`, `ext`, `_fetch`, `_cv`, `_queue`, `_failed`, `_done`, `errors`, `fetched`, `_stop`, `_pause_until`, `_thread`, `_running`
  - def `__init__`(self, cfg, sid, fetch=None, delay_s=0.03, retry_s=60.0, clock=time.time) L154-170
  - def `_http`(self, url) L172-176
  - def `has`(self, x, y, z) L178-179
  - def `get`(self, x, y, z) L181-182
  - def `request`(self, tiles) L184-204
  - def `pending`(self) L206-208
  - def `pop_done`(self) L210-214
  - def `stop`(self) L216-220
  - def `join`(self, timeout=2.0) L222-225
  - def `_run`(self) L227-257
- def `choose_zoom`(scale_px_per_m, lat, min_zoom=0, max_zoom=19, bias=0) L25-31
- def `_to_wgs`(e, n, zone, south, datum, offset) L34-37
- def `plan_view`(bbox, scale, zone, south, datum, offset=(0.0, 0.0), min_zoom=0, max_zoom=19, cap=MAX_VISIBLE_TILES, bias=0, force_z=None) L40-73
- def `ancestor`(x, y, z, k) L76-83
- def `_n_cells`(z) L86-87
- def `tile_cells`(x, y, z, zone, south, datum, offset=(0.0, 0.0)) L90-116
- def `map_requirements`(cfg) L120-132
- def `enable_for_map`(cfg, accepted) L135-147
- const `MIN_LIVE_ZOOM` L19 = 3
- const `MAX_VISIBLE_TILES` L20 = 80
- const `MAX_QUEUE` L21 = 96
- const `TILE_PX` L22 = 256

## `core/osnap.py`  (34 linhas)
- def `make_provider`(model, state) L14-34
- const `PRIORITY` L10 = {'intersection': 0, 'endpoint': 1, 'midpoint': 2, 'center': 3, 'quadrant': 4, 'nearest'...

## `core/osnap_ext.py`  (219 linhas)
- def `closest_on_segment`(p, a, b) L20-26
- def `foot_on_segment`(p, a, b) L29-38
- def `seg_intersection`(a, b, c, d) L41-51
- def `seg_circle`(a, b, c, r) L54-70
- def `circle_circle`(c1, r1, c2, r2) L73-85
- def `circle_nearest`(q, c, r) L88-92
- def `circle_tangents`(base, c, r) L95-101
- def `_bbox_near`(model, e, px, py, R) L104-109
- def `find_snaps`(model, modes, px, py, radius, base=None, budget_s=0.01, clock=time.perf_counter) L112-194
- def `pick_best`(cands, px, py) L197-203
- def `make_provider`(model, state, hit_factory, point_factory, budget_s=0.01) L206-219
- const `PRIORITY` L14 = {'intersection': 0, 'endpoint': 1, 'midpoint': 2, 'center': 3, 'node': 3, 'insertion': ...
- const `EPS` L16 = 1e-09
- const `MAX_NEAR_SEGS` L17 = 80

## `core/osnap_ops.py`  (104 linhas)
- def `normalize`(modes) L43-46
- def `modes_to_osmode`(modes, osnap_on=True) L49-51
- def `osmode_to_modes`(value) L54-57
- def `parse_words`(words) L60-77
- def `label`(key, pt=True) L80-84
- def `describe`(modes, on=True) L87-90
- def `dumps`(modes) L93-94
- def `loads`(text, default=DEFAULT) L97-104
- const `MODES` L12 = [('endpoint', 1, 'Ponto final', 'Endpoint', 'END', False, 'Extremos de linhas, polilinh...
- const `KEYS` L24 = tuple((m[0] for m in MODES))
- const `BIT` L25 = {m[0]: m[1] for m in MODES}
- const `OFF_BIT` L26 = 16384
- const `DEFAULT` L27 = ('endpoint', 'midpoint', 'center', 'intersection')
- const `PRESETS` L28 = {'padrao': DEFAULT, 'todos': KEYS, 'nenhum': (), 'topografia': ('endpoint', 'node', 'in...
- const `_WORDS` L34 = {}

## `core/pedit_cmd.py`  (699 linhas)
- class `PeditSession`() L44-443
  - self.* no __init__: `cm`, `ids`, `multiple`, `stage`, `tol`, `join_ids`, `vidx`
  - def `__init__`(self, cm, tol=P.TOL_DEFAULT) L45-52
  - def `log`(self, msg) L55-56
  - def `prompt`(self, msg) L58-59
  - def `_upp`(self) L61-65
  - def `ok_entity`(self, eid) L67-72
  - def `entity`(self, eid=None) L74-75
  - def `highlight`(self, extra=()) L77-78
  - def `push`(self) L80-81
  - def `refresh`(self, ids) L83-84
  - def `finish`(self, msg=None) L86-87
  - def `start`(self, pre=(), multiple=False) L90-103
  - def `select_prompt`(self) L105-108
  - def `after_select`(self) L110-132
  - def `options`(self) L134-144
  - def `on_point`(self, p) L147-179
  - def `vertex_click`(self, p, xy, upp) L181-218
  - def `submit`(self, text) L220-259
  - def `confirm`(self) L261-275
  - def `do_convert`(self) L278-284
  - def `polylines`(self) L286-287
  - def `do_option`(self, up) L289-328
  - def `do_close`(self, close) L330-344
  - def `do_undo`(self) L346-352
  - def `start_join`(self) L355-363
  - def `candidates`(self, ids) L365-373
  - def `join_text`(self, up) L375-395
  - def `apply_join`(self) L397-417
  - def `join_multi`(self) L419-443
- class `DistChain`() L446-514
  - self.* no __init__: `cm`, `first`, `last`, `segs`, `total`
  - def `__init__`(self, cm, first) L449-454
  - def `prompt`(self) L456-457
  - def `activate`(self) L459-461
  - def `add`(self, p) L463-476
  - def `on_point`(self, p) L478-479
  - def `undo`(self) L481-491
  - def `close`(self) L493-496
  - def `finish`(self) L498-502
  - def `submit`(self, text) L504-514
- def `_xy`(p) L40-41
- def `_qt_defer`(fn) L517-522
- def `install`(win, canon=None, defer=None) L525-699
- const `PEDIT_ALIASES` L22 = {'PEDIT': 'PEDIT', 'PE': 'PEDIT', 'PEDITAR': 'PEDIT'}
- const `MULTIPLE_ALIASES` L23 = {'MULTIPLE': 'MULTIPLE', 'MULT': 'MULTIPLE', 'MULTIPLO': 'MULTIPLE'}
- const `PEDIT_NAMES` L24 = set(PEDIT_ALIASES)
- const `MULTIPLE_NAMES` L25 = set(MULTIPLE_ALIASES)
- const `MULTI_WORDS` L26 = {'M', 'MULTIPLE', 'MULT', 'MULTIPLO', 'MULTIPLOS', 'MULTIPLAS'}
- const `YES` L27 = {'', 'Y', 'YES', 'S', 'SIM'}
- const `NO` L28 = {'N', 'NO', 'NAO'}
- const `OPT` L29 = {'C': 'close', 'CLOSE': 'close', 'FECHAR': 'close', 'O': 'open', 'OPEN': 'open', 'ABRIR...
- const `UNSUPPORTED` L35 = {'W', 'WIDTH', 'LARGURA', 'ESPESSURA', 'S', 'SPLINE', 'F', 'FIT', 'DECURVE', 'E', 'EDIT...
- const `VERTEX_TOL_PX` L36 = 10.0
- const `PICK_TOL_PX` L37 = 6.0

## `core/pedit_ops.py`  (173 linhas)
- def `dist`(a, b) L16-17
- def `clean`(pts, eps=1e-12) L20-27
- def `entity_points`(model, e) L30-36
- def `is_closed_entity`(e) L39-40
- def `convert_in_place`(model, e) L43-52
- def `length`(pts, closed=False) L55-59
- def `area`(pts) L62-68
- def `set_closed`(pts, closed) L71-76
- def `reverse`(pts) L79-80
- def `join_chain`(base, cands, tol=TOL_DEFAULT) L83-112
- def `nearest_vertex`(pts, p, tol) L115-121
- def `nearest_segment`(pts, p, closed=False) L124-134
- def `_seg_dist`(p, a, b) L137-143
- def `insert_vertex`(pts, closed, p) L146-152
- def `delete_vertex`(pts, closed, idx) L155-160
- def `move_vertex`(pts, idx, p) L163-166
- def `summary`(pts, closed) L169-173
- const `ARC_SEGMENTS` L11 = 48
- const `TOL_DEFAULT` L12 = 0.001
- const `KINDS` L13 = ('line', 'polyline', 'arc')

## `core/plot_setup.py`  (100 linhas)
- class `PlotSetup`() L16-27
  - atributos de classe: `paper = 'A3'`; `landscape = True`; `margin = 10.0`; `unit = 'm'`; `scale_mode = 'fit_std'`; `scale_n = 100.0`; `style = 'color'`; `lw_mode = 'layer'`; `uniform_mm = 0.25`; `frame = False`; `copies = 1`
- class `Layout`() L31-42
- def `paper_size`(setup) L45-47
- def `window_bounds`(x1, y1, x2, y2) L50-51
- def `fit_scale`(avail_w, avail_h, w, h, unit_mm) L54-58
- def `compute_layout`(setup, bounds, paper=None) L61-72
- def `to_paper`(layout, bounds, x, y) L75-76
- def `_lum`(hexcolor) L79-83
- def `print_color`(hexcolor, style='color') L86-96
- def `scale_label`(n) L99-100
- const `PAPERS` L6 = {'A0': (841.0, 1189.0), 'A1': (594.0, 841.0), 'A2': (420.0, 594.0), 'A3': (297.0, 420.0...
- const `UNITS_MM` L9 = {'m': 1000.0, 'cm': 10.0, 'mm': 1.0}
- const `STD_SCALES` L10 = [1, 2, 2.5, 4, 5, 10, 20, 25, 40, 50, 75, 100, 125, 150, 200, 250, 300, 400, 500, 600, ...

## `core/plotting.py`  (46 linhas)
- def `render_rect`(scene, src_rect, px_w, px_h, background='#FFFFFF') L8-24
- def `plot_scene_pdf`(path, paper_scene, width_mm, height_mm, dpi=300, title='VitaCAD') L27-46

## `core/point_style.py`  (380 linhas)
- class `Library`() L249-366
  - self.* no __init__: `path`, `styles`, `current`
  - def `__init__`(self, path=None) L250-254
  - def `names`(self) L256-257
  - def `get`(self, name) L259-260
  - def `_key`(self, name) L262-266
  - def `_new_key`(self, name) L268-274
  - def `put`(self, name, style) L276-279
  - def `new`(self, name, base=None) L281-285
  - def `copy`(self, src, dst) L287-288
  - def `rename`(self, old, new) L290-299
  - def `delete`(self, name) L301-309
  - def `reset`(self, name) L311-317
  - def `set_current`(self, name) L319-322
  - def `save`(self) L324-340
  - def `load`(self) L342-366
- def `validate`(key, v) L32-84
- def `check_size`(st) L87-90
- def `normalize`(d=None) L93-98
- def `parse_opts`(tokens) L101-109
- def `parse_style_ext`(tokens) L112-116
- def `describe`(st) L119-123
- def `marker_parts`(kind, size, up=-1.0) L126-147
- def `_pen_with`(pen, color, qt) L150-156
- def `_render_point`(adapter, e, pen, color, qt) L159-213
- def `render_point`(adapter, e, pen, color, qt) L216-226
- def `install_core_patches`() L229-238
- def `valid_name`(n) L241-242
- def `default_path`() L245-246
- def `apply_to_model`(model, style, name='') L369-374
- def `model_style`(model) L377-380
- const `MARKERS_ALL` L10 = ('cruz', 'x', 'ponto', 'circulo', 'quadrado', 'cruzcirculo', 'cruzquadrado', 'xcirculo'...
- const `LABELS` L12 = ('auto', 'sim', 'nao')
- const `UNITS` L13 = ('px', 'un')
- const `FIELDS` L14 = C.FIELDS
- const `DEFAULTS` L15 = {'marker': 'cruzcirculo', 'size': 16.0, 'size_unit': 'px', 'labels': 'auto', 'fields': ...
- const `BUILTIN` L17 = {'PADRAO': {}, 'PEQUENO': {'marker': 'cruz', 'size': 8.0, 'text': 9}, 'TOPOGRAFIA': {'m...
- const `_NAME_RX` L25 = re.compile('^[\\w.+\\-]{1,40}$')
- const `_COLOR_RX` L26 = re.compile('^#[0-9A-Fa-f]{6}$')
- const `KEYS` L27 = {'marcador': 'marker', 'tamanho': 'size', 'unidade': 'size_unit', 'rotulos': 'labels', ...
- const `STATS` L29 = {'renders': 0, 'last_size': None, 'errors': 0, 'last_error': ''}

## `core/pos_import.py`  (221 linhas)
- class `PosError`(Exception) L21-22
- def `_alpha`(n) L25-31
- def `zone_for`(lon) L34-35
- def `latlon_to_utm`(lat, lon, zone=None, a=A_GRS80, f=F_GRS80) L38-53
- def `_tsec`(date, clock) L56-60
- def `_f`(tok) L63-67
- def `parse_pos`(path) L70-113
- def `select`(rows, q=(1,), ratio=3.0, sdmax=None, step=None, maxpts=2000) L116-150
- def `next_index`(existing, prefix) L153-160
- def `plan_points`(rows, prefix, start, zone=None, source='') L163-175
- def `parse_options`(tokens) L178-221
- const `QNAME` L16 = {1: 'fixa', 2: 'flutuante', 3: 'SBAS', 4: 'DGPS', 5: 'single', 6: 'PPP'}
- const `K0` L18 = 0.9996

## `core/preview_shapes.py`  (105 linhas)
- def `_fmt`(v) L19-20
- def `_ang`(a, b) L23-24
- def `shapes`(cmd, step, pts, cur, base=None) L27-85
- def `bounds`(prims) L88-105
- const `HANDLED` L16 = {'LINE', 'PLINE', 'ARC', 'CIRCLE', 'RECTANG', 'ZOOM', 'DIST', 'MOVE', 'COPY', 'ROTATE',...

## `core/propsinfo.py`  (364 linhas)
- def `g`(o, *names, default=None) L24-30
- def `fmt`(v, n=4) L33-37
- def `dms`(deg) L40-49
- def `xy`(p) L52-56
- def `pts_of`(e) L59-66
- def `seg_length`(pts, closed=False) L69-73
- def `poly_area`(pts) L76-84
- def `centroid`(pts) L87-101
- def `arc_from3`(p1, p2, p3) L104-120
- def `_color_text`(e, model) L123-129
- def `_lt_text`(e) L132-134
- def `_lw_text`(e) L137-142
- def `_survey_map`(model) L145-154
- def `_key`(k) L157-158
- def `point_section`(p, model=None) L161-195
- def `geometry_rows`(e) L198-259
- def `_ent_len`(e) L262-271
- def `_ent_area`(e) L274-280
- def `_general`(e, model, eid) L283-292
- def `drawing_summary`(model) L295-313
- def `build_sections`(model, ids) L316-356
- def `sections_text`(sections) L359-364
- const `QLABEL` L14 = {1: 'Fixa', 2: 'Flutuante', 3: 'SBAS', 4: 'DGPS', 5: 'Single', 6: 'PPP'}
- const `ATTR_LABELS` L15 = {'sdn': 'σ Norte (m)', 'sde': 'σ Este (m)', 'sdu': 'σ Altura (m)', 'sdne': 'σ NE (m)', ...

## `core/provenance.py`  (75 linhas)
- def `now`() -> str L16-17
- def `sha256_file`(path: str) -> str L20-28
- def `log`(model) -> list L31-36
- def `next_id`(lst) -> str L39-44
- def `add`(model, action, method='', source='', n=0, note='', with_hash=False) -> dict L47-53
- def `reset`(model) -> None L56-57
- def `find`(model, rec_id) L60-61
- def `describe`(rec) -> str L64-75
- const `APP` L13 = 'VitaCAD 1.0'

## `core/qsave_ops.py`  (68 linhas)
- def `_log`(win, msg) L10-16
- def `_backup_once`(win, path) L19-27
- def `qsave`(win, hook=None) L30-68
- const `BACKUP_SUFFIX` L7 = '.qsave.bak'

## `core/raster.py`  (44 linhas)
- def `world_path`(image_path) L10-12
- def `read_world`(path) L15-21
- def `write_world`(path, A, D, B, E, C, Ff) L24-28
- def `world_from_bounds`(ncols, nrows, xmin, ymax, pixel_size) L31-33
- def `transform_tuple`(w, ncols=0, nrows=0) L36-38
- def `footprint`(w, ncols, nrows) L41-44
- const `WORLD_EXT` L6 = {'.tif': '.tfw', '.tiff': '.tfw', '.jpg': '.jgw', '.jpeg': '.jgw', '.png': '.pgw', '.bm...

## `core/reports.py`  (143 linhas)
- def `_title`(t) L9-10
- def `traverse_report`(res, name='POLIGONAL') L13-34
- def `level_report`(res, name='NIVELAMENTO') L37-49
- def `area_report`(pts, names=None, title='AREA') L52-67
- def `division_report`(pa, pb, seg, target) L70-83
- def `volume_report`(vol, title='VOLUME') L86-100
- def `takeoff_report`(t) L103-120
- def `coordinate_report`(rows) L123-128
- def `to_html`(text, title='VitaCAD') L131-137
- def `save_text`(path, text) L140-143
- const `NL` L6 = chr(10)

## `core/rtk_async.py`  (318 linhas)
- class `_Cli`() L82-87
  - self.* no __init__: `_q`
  - def `__init__`(self, q) L83-84
  - def `log`(self, msg) L86-87
- class `_Proxy`() L90-92
  - self.* no __init__: `cli`
  - def `__init__`(self, q) L91-92
- class `JobManager`() L132-216
  - self.* no __init__: `sched`, `handlers`
  - def `__init__`(self, win, scheduler=None, handlers=None, interval_ms=100, log_every=15.0) L133-139
  - def `busy`(self) L142-143  @property
  - def `submit`(self, sub, args) L145-170
  - def `request_cancel`(self) L172-183
  - def `_status`(self, text) L185-191
  - def `_schedule`(self) L193-194
  - def `pump`(self) L196-216
- def `parse_progress`(line) L31-33
- def `make_run`(q, cancel, holder, status_every=1.0) L36-79
- def `_qt_scheduler`(ms, fn) L95-97
- def `_default_handlers`() L100-129
- def `epoch_times`(path) L220-251
- def `gap_stats`(times) L254-272
- def `gaps_lines`(path) L275-290
- def `install`(win, scheduler=None, handlers=None) L293-318
- const `NO_WINDOW` L26 = 134217728
- const `ASYNC_SUBS` L27 = ('PPK', 'PPP', 'CONVERT', 'LACUNAS', 'DEDUP')
- const `_PROG` L28 = re.compile('^processing\\s*:\\s*(\\d{4}/\\d\\d/\\d\\d \\d\\d:\\d\\d:\\d\\d)\\s+Q=(\\d)')

## `core/rtk_dedup.py`  (336 linhas)
- class `DedupError`(Exception) L23-24
- def `_chunks`(s) L27-28
- def `_fields`(lines, v3) L31-39
- def `read_header`(fin) L42-71
- def `_epochs_v2`(fin, per_sat) L74-108
- def `_epochs_v3`(fin) L111-141
- def `_eol`(line) L144-145
- def `_rebuild`(first, order, recs, v3) L148-165
- def `run`(src, dst=None) L168-226
- def `stats_line`(name, st) L229-231
- def `clean_path`(src) L234-236
- def `prepare`(src, log=print) L239-259
- def `dedup_command`(src, dst=None) L262-276
- def `_unq`(t) L279-280
- def `_q`(p) L283-284
- def `find_sibling_nav`(path) L287-300
- def `preprocess_args`(sub, args, log=print) L303-336
- const `DEDUP_SUFFIX` L17 = '_dedup'
- const `V3_EPOCH` L18 = re.compile('^>\\s+(\\d{4})\\s+(\\d+)\\s+(\\d+)\\s+(\\d+)\\s+(\\d+)\\s+([\\d.]+)\\s+(\\d...
- const `V3_REBUILD` L19 = re.compile('^(>\\s+\\d{4}(?:\\s+\\d+){4}\\s+[\\d.]+\\s+\\d)(\\s*\\d+)(.*)$', re.S)
- const `COMMENT` L20 = 'VitaCAD dedup: registros repetidos por epoca mesclados'

## `core/rtk_proc.py`  (494 linhas)
- def `parse_conf`(text) L35-43
- def `conf_dict`(lines) L46-47
- def `set_conf`(lines, updates) L50-61
- def `render_conf`(lines) L64-72
- def `summarize_conf`(text) L75-84
- def `navsys_value`(letters) L87-91
- def `_floats`(v, n, what) L99-106
- def `parse_options`(tokens) L109-152
- def `_find_models`(bin_dir) L156-157
- def `list_models`(bin_dir) L160-167
- def `_model_path`(bin_dir, kind, opts) L170-181
- def `_sibling_nav`(obs) L184-187
- def `_products`(folder, work) L190-204
- def `plan_run`(kind, rover, base, cfg, opts, bin_dir=None) L207-297
- def `execute`(plan, run=T.default_run) L300-316
- def `read_pos`(path) L323-342
- def `_pct`(v, p) L345-352
- def `_sd`(v) L355-359
- def `pos_stats`(path) L362-383
- def `stats_lines`(st) L386-398
- def `ecef_to_geodetic`(x, y, z) L402-413
- def `rinex_summary`(path) L416-472
- def `summary_lines`(path) L475-494
- const `MODES` L20 = {'cinematico': 'kinematic', 'estatico': 'static', 'estatico-inicial': 'static-start', '...
- const `PPK_MODES` L22 = ('cinematico', 'estatico', 'estatico-inicial')
- const `PPP_MODES` L23 = ('ppp-cin', 'ppp-est')
- const `NAVSYS_BITS` L24 = {'G': 1, 'S': 2, 'R': 4, 'E': 8, 'J': 16, 'C': 32, 'I': 64}
- const `FREQS` L25 = ('l1', 'l1+l2', 'l1+l2+l5')
- const `KEY_SUMMARY` L26 = ('pos1-posmode', 'pos1-frequency', 'pos1-soltype', 'pos1-elmask', 'pos1-navsys', 'pos1-...
- const `PATH_KEYS` L28 = ('file-satantfile', 'file-rcvantfile', 'file-dcbfile', 'file-geoidfile', 'file-ionofile...
- const `PROD_PATTERNS` L29 = ('*.sp3', '*.SP3', '*.eph', '*.EPH', '*.clk', '*.CLK', '*.clk_30s', '*.CLK_30S')
- const `Q_NAMES` L30 = {1: 'fixa', 2: 'flutuante', 3: 'SBAS', 4: 'DGPS', 5: 'simples', 6: 'PPP'}
- const `_KV` L31 = re.compile('^(\\s*)([\\w\\-]+)\\s*=([^#\\n]*)(#.*)?$')
- const `OPT_KEYS` L95 = ('modelo', 'modo', 'base', 'basexyz', 'hbase', 'hrover', 'el', 'sys', 'freq', 'atx', 'b...
- const `_DT` L320 = re.compile('^\\d{4}/\\d{2}/\\d{2}$')

## `core/rtk_proc_cmd.py`  (108 linhas)
- def `run_cmd`(win, sub, args, run=T.default_run) L25-88
- def `install`(win, run=T.default_run) L91-108
- const `SUBS` L22 = ('PPK', 'PPP', 'RESUMO', 'POSSTATS', 'MODELOS', 'CONF')

## `core/rtk_tools.py`  (290 linhas)
- class `RtkError`(Exception) L32-33
- def `user_dir`() L36-41
- def `config_path`() L44-45
- def `load_config`(path=None) L48-54
- def `save_config`(cfg, path=None) L57-63
- def `default_run`(argv, timeout=900) L66-69
- def `locate`(bin_dir) L73-88
- def `parse_formats`(help_text) L91-104
- def `probe`(exes, run=default_run) L107-116
- def `_sniff`(head) L120-136
- def `strip_compression`(name) L139-144
- def `detect_format`(path, formats=None) L147-172
- def `parse_options`(tokens) L179-204
- def `build_convbin_cmd`(exe, src, fmt, out_dir, opts=None) L207-223
- def `_decompress`(path, out_dir) L226-244
- def `convert`(path, cfg=None, opts=None, run=default_run) L247-290
- const `EXT_FORMAT` L18 = (('rtcm2', 'rtcm2'), ('rtcm3', 'rtcm3'), ('gps', 'nov'), ('ubx', 'ubx'), ('sbp', 'sbp')...
- const `RINEX_SHORT` L21 = re.compile('^\\d\\d[onghlpc]$')
- const `LABELS` L22 = {'rtcm2': 'RTCM 2', 'rtcm3': 'RTCM 3', 'nov': 'NovAtel OEM/4/V/6/7, OEMStar', 'ubx': 'u...
- const `PROPRIETARY` L26 = {'t01': 'Trimble', 't02': 'Trimble', 't04': 'Trimble', 'm00': 'Leica', 'mdb': 'Leica', ...
- const `COMPRESSED` L27 = ('.gz', '.zip')
- const `NAV_SUFFIX` L28 = ('obs', 'nav', 'gnav', 'hnav', 'qnav', 'lnav', 'cnav', 'inav', 'sbs')
- const `WIN` L29 = os.name == 'nt'
- const `OPT_KEYS` L176 = ('fmt', 'ver', 'freq', 'ts', 'te', 'ti', 'tr', 'dir', 'ro', 'excluir', 'hm')

## `core/rtk_tools_cmd.py`  (122 linhas)
- def `_fmt_size`(n) L23-24
- def `run_cmd`(win, sub, args, run=R.default_run) L27-98
- def `install`(win, run=R.default_run) L101-122
- const `SUBS` L20 = ('SETUP', 'INFO', 'FORMATOS', 'DETECT', 'CONVERT')

## `core/seed.py`  (103 linhas)
- def `_tpl`(kind, pts, radius=0.0, closed=False, layer='0', **kw) L9-13
- def `build_blocks`(model) L16-44
- def `seed_project`(model, variant: int=0) L47-103

## `core/serial_link.py`  (129 linhas)
- class `LoopbackLink`() L40-60
  - self.* no __init__: `payload`, `sent`, `opened`
  - def `__init__`(self, payload='') L43-46
  - def `open`(self) L48-50
  - def `close`(self) L52-53
  - def `write`(self, data) L55-57
  - def `read_dump`(self, idle=0.0) L59-60
- class `SerialLink`() L63-112
  - self.* no __init__: `port`, `profile`, `baud`, `timeout`, `_ser`
  - def `__init__`(self, port, profile='GENERIC', baud=None, timeout=2.0) L64-69
  - def `open`(self) L71-79
  - def `close`(self) L81-84
  - def `write`(self, data) L86-91
  - def `request`(self) L93-97
  - def `read_dump`(self, idle=1.5, max_seconds=60.0) L99-112
- def `available`() L24-29
- def `list_ports`() L32-37
- def `download`(port, profile='GENERIC', baud=None, timeout=2.0, link=None) L115-129
- const `PROFILES` L10 = {'LEICA_GSI': {'baud': 19200, 'bytesize': 8, 'parity': 'N', 'stopbits': 1, 'request': '...

## `core/shp.py`  (202 linhas)
- def `_header`(file_len_words, shape_type, bbox) L13-22
- def `_bbox_all`(polys) L25-28
- def `_ring_bbox`(poly) L31-34
- def `write_shp`(path, polygons, records=None, shape_type=SHP_POLYGON) L37-77
- def `write_dbf`(path, records) L85-123
- def `read_dbf`(path) L126-163
- def `read_shp`(path) L166-202
- const `SHP_POINT` L8 = 1
- const `SHP_POLYLINE` L9 = 3
- const `SHP_POLYGON` L10 = 5
- const `DBF_FIELDS` L80 = [('MATRICULA', 'C', 40, 0), ('AREA_M2', 'N', 18, 3), ('PROPRIET', 'C', 60, 0), ('MUNICI...

## `core/sigef_client.py`  (191 linhas)
- class `Job`() L19-28
  - atributos de classe: `payload = field(default_factory=dict)`; `status = 'PENDENTE'`; `created = 0.0`; `updated = 0.0`; `response_path = ''`; `note = ''`
- class `JobQueue`() L31-85
  - self.* no __init__: `jobs`, `path`
  - def `__init__`(self) L32-34
  - def `add`(self, kind, target, payload, note='') L36-40
  - def `mark`(self, jid, status, response_path='', note='') L42-52
  - def `list`(self, status=None) L54-56
  - def `save`(self, path) L58-63
  - def `load`(self, path, merge=False) L65-74
  - def `report`(self) L76-85
- class `OnlineClient`() L156-191
  - self.* no __init__: `endpoint`, `certfile`, `keyfile`, `cafile`, `allow_network`, `timeout`
  - def `__init__`(self, endpoint='', certfile='', keyfile='', cafile='', allow_network=False, timeout=15.0) L159-166
  - def `ready`(self) L168-169
  - def `_ctx`(self) L171-176
  - def `request`(self, path, data=None, method='GET') L178-191
- def `build_sigef_job`(parcel, zone=0) L88-93
- def `build_onr_job`(parcel, zone=0) L96-101
- def `parse_response`(path) L104-153
- const `NL` L15 = chr(10)

## `core/space_rules.py`  (51 linhas)
- def `normalize_mode`(value, default='smart') L24-28
- def `decide`(text, mode='smart', idle=True, cmd=None, join_stage=False) L31-51
- const `MODES` L17 = ('smart', 'texto', 'enter')
- const `ARG_COMMANDS` L18 = {'MULTIPLE', 'MULT', 'MULTIPLO', 'DSTYLE', 'ESTILOSCOTA', 'BASEMAP', 'MAP', 'MAPA', 'OS...
- const `TEXT_COMMANDS` L20 = {'TEXT', 'MTEXT', 'TABLE'}
- const `JOIN_TOL_WORDS` L21 = {'T', 'TOL', 'TOLERANCE', 'TOLERANCIA'}

## `core/survey_commands.py`  (231 linhas)
- class `CommandManagerTopo`(CommandManagerEx) L51-231
  - atributos de classe: `request_topo = Signal(int)`; `request_import_points = Signal()`; `request_export_points = Signal()`
  - self.* no __init__: `_tp_name`, `_tp_xy`
  - def `__init__`(self, state, model, adapter, scene, viewport, cli) L56-59
  - def `_tp_prompt`(self) L61-62
  - def `start`(self, token) L64-84
  - def `_finish`(self, msg=None) L86-88
  - def `submit`(self, text) L90-116
  - def `_create_point`(self, z) L118-127
  - def `on_point`(self, p) L129-173
  - def `_nearest_z`(self, xy) L175-181
  - def `_confirm_command`(self) L183-222
  - def `on_selection`(self, rect, crossing) L224-231
- def `_t`(p) L47-48
- const `TOPO_ALIASES` L15 = {'TOPO': 'TOPO', 'TOP': 'TOPO', 'PT': 'PT', 'PONTO': 'PT', 'IMPORTPTS': 'IMPORTPTS', 'E...
- const `PANEL_TAB` L31 = {'TOPO': 0, 'IMPORTPTS': 0, 'EXPORTPTS': 0, 'POLIG': 1, 'IRRAD': 1, 'NIVEL': 2, 'DIVARE...
- const `TOPO_PROMPTS` L35 = {('PT', 0): 'Specify point position:', ('PT', 1): 'Specify elevation <0>:', ('AREACALC'...

## `core/tiles.py`  (127 linhas)
- class `TileCache`() L46-74
  - self.* no __init__: `root`
  - def `__init__`(self, root='tile_cache') L47-48
  - def `path`(self, x, y, z, ext='png') L50-51
  - def `has`(self, x, y, z, ext='png') L53-54
  - def `get`(self, x, y, z, ext='png') L56-61
  - def `put`(self, x, y, z, data, ext='png') L63-68
  - def `count`(self) L70-74
- def `lonlat_to_tile`(lon, lat, z) L12-19
- def `tile_bounds`(x, y, z) L22-28
- def `tiles_for_bbox`(lon_w, lat_s, lon_e, lat_n, z) L31-43
- def `tile_affine`(x, y, z, zone, south=True, datum='SIRGAS2000', size=256) L77-100
- def `mosaic_plan`(lon_w, lat_s, lon_e, lat_n, z, zone, south=True, datum='SIRGAS2000', cache=None) L103-114
- def `fetch_tile`(url_template, x, y, z, timeout=8.0, allow_network=False) L117-127
- const `MAX_TILE_FETCH` L9 = 64

## `core/topo2_commands.py`  (256 linhas)
- class `CommandManagerTopo2`(_Base) L48-256
  - atributos de classe: `request_topo2 = Signal(int)`
  - self.* no __init__: `_f_lines`, `_mp_src`
  - def `__init__`(self, state, model, adapter, scene, viewport, cli) L51-54
  - def `start`(self, token) L56-70
  - def `_t2_prompt`(self) L72-81
  - def `_finish`(self, msg=None) L83-85
  - def `submit`(self, text) L87-117
  - def `on_point`(self, p) L119-164
  - def `_pick_toggle`(self, p, tol) L166-173
  - def `_do_scale`(self, factor) L175-191
  - def `_do_fillet`(self, radius) L193-223
  - def `_confirm_command`(self) L225-256
- def `_t`(p) L44-45
- const `T2_ALIASES` L18 = {'TOPO2': 'PANEL', 'MLINE': 'MLINE', 'ML': 'MLINE', 'MULTILINE': 'MLINE', 'MULTILINHA':...
- const `T2_TAB` L38 = {'PANEL': 0, 'FILLET': 0, 'ALIGN': 0, 'STRETCH': 0, 'SCALE': 0, 'MATCHPROP': 0, 'MLINE'...

## `core/uid_ops.py`  (358 linhas)
- def `new_uid`() -> str L27-28
- def `stamp`(e, origin: str) -> None L31-34
- def `install_stamping`(model, origin_fn) -> None L37-51
- def `ensure_uids`(model, origin_fn) L54-68
- def `uid_of`(model, eid) L71-73
- def `uids_of`(model, ids) L76-77
- def `index`(model) -> dict L80-81
- def `find`(model, text: str) L84-94
- def `geom_length`(e) -> float L98-110
- def `geom_area`(e) -> float L113-123
- def `describe`(model, eid) L126-136
- def `origins_summary`(model) L139-149
- def `ids_by_origin`(model, origin: str) L152-153
- def `report_rows`(model) L160-171
- def `write_csv`(path: str, rows) -> int L174-179
- def `entity_key`(e) -> str L183-186
- def `_pairs`(text: str) L189-193
- def `_xdata_pairs`(e) L196-197
- def `_inject`(pairs, extra) L200-213
- def `_shim`(model, ents) L216-218
- def `dumps_with_xdata`(model, dxf_module) -> str L221-242
- def `save_with_xdata`(path: str, model, dxf_module) -> dict L245-257
- def `parse_xdata_records`(text: str) L260-283
- def `apply_xdata`(model, text: str, new_ids) L286-320
- def `meta_path`(dxf_path: str) -> str L324-325
- def `save_meta`(model, dxf_path: str) -> str L328-337
- def `load_meta`(dxf_path: str) L340-348
- def `apply_meta`(model, ents: dict) -> int L351-358
- const `APPID` L20 = 'VITACAD'
- const `META_VERSION` L21 = 1
- const `SUPPORTED` L22 = {'LINE': {'line'}, 'CIRCLE': {'circle'}, 'ARC': {'arc'}, 'TEXT': {'text'}, 'POLYLINE': ...
- const `REPORT_COLS` L156 = ['uid', 'id', 'tipo', 'camada', 'origem', 'origem_descricao', 'criado', 'x', 'y', 'comp...

## `core/undo_named.py`  (98 linhas)
- class `UndoEntry`() L13-17
  - atributos de classe: `label = 'editar'`; `stamp = 0.0`; `macro = ''`; `items = 0`
- class `NamedHistory`() L20-98
  - self.* no __init__: `limit`, `undo_labels`, `redo_labels`, `_macro`, `_macro_depth`, `timeline`
  - def `__init__`(self, limit=100) L21-27
  - def `begin_macro`(self, label) L29-33
  - def `end_macro`(self) L35-40
  - def `in_macro`(self) L43-44  @property
  - def `push`(self, label, items=0) L46-56
  - def `pop`(self) L58-63
  - def `take_undo`(self) L65-71
  - def `take_redo`(self) L73-79
  - def `clear_redo`(self) L81-82
  - def `report`(self) L84-98

## `extensions/startup.py`  (13 linhas)
- def `register`(ext) L12-13

## `extensions/exemplos/linha_medida.py`  (20 linhas)
- def `register`(ext) L4-20

## `extensions/exemplos/retangulo_centro.py`  (22 linhas)
- def `register`(ext) L4-22

## `extensions/exemplos/soma_comprimentos.py`  (32 linhas)
- def `_len`(ent) L4-12
- def `register`(ext) L15-32

## `model/area_ops.py`  (137 linhas)
- def `area_gauss`(pts) -> float L7-16
- def `perimeter`(pts, closed=True) -> float L19-23
- def `centroid`(pts) L26-39
- def `_clip`(pts, nrm, t, keep_le=True) L42-57
- def `cut_segment`(pts, nrm, t) L60-75
- def `divide_by_normal`(pts, target_area, normal_deg, iterations=80) L78-99
- def `divide_parallel_to_side`(pts, target_area, side_index=0) L102-108
- def `divide_by_direction`(pts, target_area, line_direction_deg) L111-112
- def `divide_through_point`(pts, target_area, pivot, iterations=80) L115-137

## `model/cad_model.py`  (447 linhas)
- class `Entity`() L17-30
  - atributos de classe: `points = field(default_factory=list)`; `radius = 0.0`; `closed = False`; `layer = '0'`; `pattern = 'LINES'`; `hatch_angle = 45.0`; `hatch_spacing = 5.0`; `text = ''`; `height = 5.0`; `rotation = 0.0`; `dim_kind = 'aligned'`
- class `CADModel`() L33-447
  - self.* no __init__: `_ids`, `entities`, `layers`, `current_layer`
  - def `__init__`(self) -> None L34-38
  - def `_add`(self, kind, pts, radius=0.0, closed=False) -> int L40-44
  - def `line`(self, p1, p2) L46-47
  - def `circle`(self, c, r) L49-50
  - def `polyline`(self, pts, closed=False) L52-53
  - def `rect`(self, p1, p2) L55-58
  - def `arc`(self, p1, p2, p3) L60-61
  - def `arc_points`(self, e, n=32) L63-64
  - def `text`(self, pos, string, height=5.0, rotation=0.0) L66-70
  - def `hatch`(self, boundary, pattern='LINES', angle=45.0, spacing=5.0) L72-76
  - def `hatch_from`(self, boundary_id, pattern='LINES', angle=45.0, spacing=5.0) L78-88
  - def `dimension`(self, kind, p1, p2, q, value) L90-96
  - def `dimension_radial`(self, center, pick, radius, diameter=False) L98-104
  - def `erase`(self, ids) L106-108
  - def `translate`(self, ids, dx, dy) L110-114
  - def `rotate`(self, ids, base, deg) L116-124
  - def `copy`(self, ids, dx, dy) L126-136
  - def `mirror`(self, ids, p1, p2, erase_source=False) L138-153
  - def `offset`(self, ids, dist, side) L155-191
  - def `_offset_polyline`(self, pts, dist, side, closed) L193-214
  - def `_as_polyline_points`(self, e) L216-221
  - def `trim`(self, picked_id, click, cutting_ids) -> bool L223-265
  - def `_sub_polyline`(self, pts, params, s0, s1) L267-275
  - def `extend`(self, picked_id, click, boundary_ids) -> bool L277-297
  - def `_ray_nearest`(self, origin, direction, boundary_ids) L299-318
  - def `contains`(self, e, p) -> bool L320-326
  - def `boundary_at`(self, p) L328-337
  - def `bbox`(self, e) L339-358
  - def `bounds`(self) L360-364
  - def `select`(self, rect, crossing=False) L366-378
  - def `segments`(self, e) L380-397
  - def `distance`(self, e, p) L399-409
  - def `pick`(self, p, tol) L411-417
  - def `snap_points`(self, e) L419-441
  - def `snapshot`(self) L443-444
  - def `restore`(self, snap) L446-447
- const `Point` L13 = tuple[float, float]

## `model/cad_model_dim2.py`  (121 linhas)
- class `CADModelDim2`(_Base) L27-121
  - self.* no __init__: `divergences`, `croquis`, `current_layer`
  - def `__init__`(self) L28-35
  - def `_poly`(self, layer, pts, closed=False) L37-42
  - def `_txt`(self, layer, pos, s, h=None) L44-49
  - def `arrow`(self, p_from, p_to, head=None) L51-64
  - def `area_table`(self, rows, origin, row_h=None) L66-84
  - def `legend_box`(self, entries, origin, row_h=None) L86-99
  - def `mark_divergence`(self, p, label='DIVERGENCIA') L101-108
  - def `snapshot`(self) L110-113
  - def `restore`(self, snap) L115-121
- const `D2_LAYERS` L18 = [('CROQUI_SETA', '#FFB020', 'CONTINUOUS', 0.25), ('CROQUI_LEGENDA', '#E8D9A0', 'CONTINU...

## `model/cad_model_ext.py`  (418 linhas)
- class `Layer`() L15-23
  - atributos de classe: `color = '#FFFFFF'`; `linetype = 'CONTINUOUS'`; `lineweight = 0.25`; `visible = True`; `frozen = False`; `locked = False`; `plottable = True`
- class `BlockDef`() L27-31
  - atributos de classe: `base_point = (0.0, 0.0)`; `entities = field(default_factory=list)`; `description = ''`
- class `EntityEx`(Entity) L35-40
  - atributos de classe: `color = 'BYLAYER'`; `linetype = 'BYLAYER'`; `lineweight = -1.0`; `block_name = ''`; `scale = 1.0`
- class `Grip`() L44-47
- class `CADModelEx`(CADModel) L64-418
  - self.* no __init__: `layers`, `layer_order`, `blocks`, `ltscale`, `lineweight_display`, `text_height`, `dim_scale`, `hatch_angle`, `hatch_spacing`, `current_layer`
  - def `__init__`(self) -> None L65-78
  - def `layer_names`(self) L81-82  @property
  - def `add_layer`(self, name, color='#FFFFFF', linetype='CONTINUOUS', lineweight=0.25) L84-91
  - def `remove_layer`(self, name, reassign='0') -> int L93-104
  - def `rename_layer`(self, old, new) -> bool L106-123
  - def `move_layer`(self, name, delta) -> bool L125-133
  - def `z_of`(self, layer_name) -> float L135-139
  - def `layer_count`(self, name) -> int L141-142
  - def `_add`(self, kind, pts, radius=0.0, closed=False) -> int L144-148
  - def `effective`(self, e) L150-161
  - def `is_visible`(self, e) -> bool L163-165
  - def `is_editable`(self, e) -> bool L167-169
  - def `_xf`(pt, ins, s, rot) L172-176  @staticmethod
  - def `resolve`(self, e) L178-201
  - def `expanded_for_export`(self) L203-207
  - def `define_block`(self, name, ids, base_point, description='') L209-225
  - def `insert`(self, block_name, pos, scale=1.0, rotation=0.0) L227-233
  - def `explode`(self, eid) L235-246
  - def `block_usage`(self, name) -> int L248-250
  - def `delete_block`(self, name, purge_refs=False) -> bool L252-260
  - def `rename_block`(self, old, new) -> bool L262-272
  - def `grips`(self, e) L274-295
  - def `apply_grip`(self, eid, grip, newpos) -> bool L297-325
  - def `refresh_dim`(self, e) L327-340
  - def `dimension`(self, kind, p1, p2, q, value) L342-345
  - def `dimension_radial`(self, center, pick, radius, diameter=False) L347-350
  - def `text`(self, pos, string, height=None, rotation=0.0) L352-353
  - def `bbox`(self, e) L355-364
  - def `segments`(self, e) L366-371
  - def `distance`(self, e, p) L373-377
  - def `snap_points`(self, e) L379-385
  - def `pick`(self, p, tol) L387-395
  - def `select`(self, rect, crossing=False) L397-398
  - def `erase`(self, ids) L400-402
  - def `translate`(self, ids, dx, dy) L404-406
  - def `trim`(self, picked_id, click, cutting_ids) -> bool L408-412
  - def `extend`(self, picked_id, click, boundary_ids) -> bool L414-418
- const `Point` L11 = tuple[float, float]
- const `DEFAULT_LAYERS` L50 = [('0', '#F2F4F7', 'CONTINUOUS', 0.25), ('EIXOS', '#FF3B30', 'CENTER', 0.18), ('PAREDES'...

## `model/cad_model_fase3.py`  (134 linhas)
- class `CADModelFase3`(_Base) L35-134
  - self.* no __init__: `dimstyles`, `alignments`, `observations`, `fieldbooks`, `mosaics`, `smoothed`, `current_layer`
  - def `__init__`(self) L36-47
  - def `_poly`(self, layer, pts, closed=False) L49-54
  - def `_txt`(self, layer, pos, s, h=None, rot=0.0) L56-61
  - def `draw_alignment`(self, name, res, layer='VIA_ESPIRAL', label=True) L63-77
  - def `draw_smoothed_contours`(self, levels, iterations=2, label=True, spacing=120.0, index_every=5) L79-95
  - def `apply_dimstyle`(self, ids=None, name=None) L97-104
  - def `add_observations`(self, obs, source='') L106-109
  - def `snapshot`(self) L111-118
  - def `restore`(self, snap) L120-134
- const `F3_LAYERS` L23 = [('VIA_ESPIRAL', '#FF8A3D', 'CONTINUOUS', 0.25), ('VIA_SUPERELEV', '#A78BFA', 'DASHED',...

## `model/cad_model_fase4.py`  (282 linhas)
- class `CADModelFase4`(_Base) L40-282
  - self.* no __init__: `layouts`, `current_layout`, `hatch_assoc`, `hatch_rings`, `hatch_meta`, `groups`, `clouds`, `cloud_meta`, `_group_seq`, `current_layer`
  - def `__init__`(self) L41-57
  - def `_poly`(self, layer, pts, closed=False) L60-65
  - def `_line`(self, layer, a, b) L67-72
  - def `_txt`(self, layer, pos, s, h=None, rot=0.0) L74-79
  - def `draw_prims4`(self, prims) L81-88
  - def `new_group`(self, prefix='G') L90-94
  - def `add_pattern_hatch`(self, rings, pattern='ANSI31', scale=1.0, angle=0.0, boundary_ids=None, layer='HACHURA_PADRAO') L97-123
  - def `regen_hatch`(self, key) L125-153
  - def `regen_all_hatches`(self) L155-160
  - def `add_angular_dim`(self, vertex, p1, p2, radius, layer='COTA_ANGULAR') L163-173
  - def `add_ordinate_dim`(self, base, point, axis='X', leader=10.0, layer='COTA_ORDENADA') L175-184
  - def `add_dim_chain`(self, rows, layer='COTAS') L186-195
  - def `add_mtext`(self, text, origin, width, height=None, layer='TEXTOS') L198-204
  - def `add_table`(self, rows, origin, col_widths=None, row_h=8.0, text_h=3.0) L206-211
  - def `layout`(self, name=None) L214-218
  - def `draw_layout_frame`(self, name=None, origin=(0.0, 0.0)) L220-235
  - def `store_cloud`(self, name, pts, meta=None) L238-241
  - def `cloud_surface`(self, name, cell=1.0, max_points=4000) L243-254
  - def `snapshot`(self) L257-267
  - def `restore`(self, snap) L269-282
- const `F4_LAYERS` L26 = [('PAPEL_MOLDURA', '#F2F4F7', 'CONTINUOUS', 0.35), ('PAPEL_VIEWPORT', '#00D3E0', 'CONTI...

## `model/cad_model_legal.py`  (131 linhas)
- class `CADModelLegal`(_Base) L27-131
  - self.* no __init__: `registry`, `vertex_types`, `last_restitution`, `last_diagnosis`, `current_layer`
  - def `__init__`(self) L28-37
  - def `draw_perimeter`(self, pts, labels=None, layer='LEGAL_PERIMETRO', closed=True, mark=True, label_prefix='V') L39-59
  - def `draw_arc_samples`(self, samples, layer='LEGAL_RESTITUICAO') L61-66
  - def `draw_area_fill`(self, pts, layer='LEGAL_SOBREPOSICAO', solid=False) L68-76
  - def `parcel_from_polygon`(self, pts, matricula='', **kw) L78-82
  - def `register_polygon`(self, pts, matricula='', layer='LEGAL_MOSAICO', **kw) L84-89
  - def `set_vertex_type`(self, name, kind) L91-96
  - def `insert_virtual_vertices`(self, pts, spacing=None, count=0, kind='V') L98-113
  - def `snapshot`(self) L115-120
  - def `restore`(self, snap) L122-131
- const `LEGAL_LAYERS` L16 = [('LEGAL_PERIMETRO', '#00D3E0', 'CONTINUOUS', 0.35), ('LEGAL_VERTICES', '#FFB020', 'CON...

## `model/cad_model_topo.py`  (213 linhas)
- class `SurveyPoint`() L29-36
  - atributos de classe: `z = 0.0`; `code = ''`; `desc = ''`; `ids = field(default_factory=list)`
- class `CADModelTopo`(CADModelEx) L39-213
  - self.* no __init__: `survey_points`, `surfaces`, `alignments`, `traverses`, `level_runs`, `divisions`, `_pt_seq`, `current_layer`
  - def `__init__`(self) -> None L40-51
  - def `next_point_name`(self) -> str L54-59
  - def `add_survey_point`(self, name, x, y, z=0.0, code='', desc='', marker=None) L61-80
  - def `remove_survey_point`(self, name) -> bool L82-89
  - def `move_survey_point`(self, name, x, y, z=None) -> bool L91-96
  - def `point_list`(self) L98-99
  - def `points_xyz`(self, names=None) L101-104
  - def `import_points`(self, rows, prefix='', overwrite=True) L106-117
  - def `build_surface`(self, name='MDT', names=None) L120-126
  - def `get_tin`(self, name='MDT') L128-133
  - def `draw_contours`(self, levels, index_every=5, base_index=0) L135-153
  - def `draw_polyline_on`(self, layer, pts, closed=False) L155-160
  - def `draw_profile`(self, rows, origin=(0.0, 0.0), h_scale=1.0, v_scale=10.0, label='PERFIL') L162-172
  - def `draw_section`(self, samples, design_z, origin, v_scale=5.0, label='SECAO') L174-189
  - def `snapshot`(self) L192-200
  - def `restore`(self, snap) L202-213
- const `TOPO_LAYERS` L13 = [('TOPO_PONTOS', '#FFB020', 'CONTINUOUS', 0.18), ('TOPO_NOMES', '#E8D9A0', 'CONTINUOUS'...

## `model/cad_model_topo2.py`  (128 linhas)
- class `CADModelTopo2`(_Base) L39-128
  - self.* no __init__: `rasters`, `surfaces2`, `breaklines`, `lots`, `sheets`, `thematic`, `current_layer`
  - def `__init__`(self) L40-51
  - def `draw_poly_on`(self, layer, pts, closed=False) L53-58
  - def `draw_many`(self, layer, polys, closed=True) L60-65
  - def `draw_text_on`(self, layer, pos, text, height=None) L67-72
  - def `draw_prims`(self, prims) L74-81
  - def `draw_thematic`(self, cells, layer_prefix='TEMA_DECL_', solid=True) L83-96
  - def `store_surface`(self, name, pts) L98-102
  - def `surface_points`(self, name) L104-107
  - def `snapshot`(self) L109-116
  - def `restore`(self, snap) L118-128
- const `TOPO2_LAYERS` L14 = [('TOPO_MLINE', '#00D3E0', 'CONTINUOUS', 0.2), ('TOPO_TALUDE', '#C08A5A', 'CONTINUOUS',...

## `model/cad_tools.py`  (279 linhas)
- def `area`(pts) L7-16
- def `_unit`(dx, dy) L19-21
- def `fillet`(p1, corner, p2, radius) L24-50
- def `scale_points`(pts, base, factor) L53-55
- def `stretch_points`(pts, window, dx, dy) L58-70
- def `align_transform`(src, dst, allow_scale=True) L73-100
- def `apply_transform`(pts, par) L103-105
- def `offset_polyline`(pts, dist, side_sign=1.0, closed=False) L108-140
- def `multiline`(pts, offsets, closed=False) L143-152
- def `slope_ticks`(crest, toe, spacing=5.0, short_ratio=0.45) L155-177
- def `_nearest_on`(poly, p) L180-192
- def `subdivide_lots`(block, frontage, min_area, front_index=0, depth=None) L195-233
- def `_merge_bbox`(a, b) L236-242
- def `_clip_to_block`(subject, block) L245-279

## `model/clothoid.py`  (152 linhas)
- def `_simpson`(f, a, b, n) L11-19
- def `clothoid_point`(A, length, n=200) L22-32
- def `spiral_elements`(R, Ls, delta_deg) L35-56
- def `spiral_stations`(pi_station, el) L59-64
- def `_heading`(s, el, sign) L67-79
- def `scs_points`(ts_xy, az_in_deg, el, side=1.0, step=5.0) L82-99
- def `scs_report`(pi_xy, az_in, pi_station, R, Ls, delta, side=1.0, step=5.0) L102-111
- def `deflection_table`(el, stations, chord=20.0) L114-125
- def `_local_xy`(el, s) L128-136
- def `clothoid_report`(res) L139-152

## `model/contour_smooth.py`  (93 linhas)
- def `chaikin`(pts, iterations=2, closed=False) L7-22
- def `catmull_rom`(pts, samples=8, closed=False) L25-47
- def `_length`(pts) L50-51
- def `_at`(pts, target) L54-67
- def `label_contours`(levels, spacing=120.0, text_h=3.0, min_len=40.0, avoid=None, index_every=5) L70-93

## `model/coordparse.py`  (322 linhas)
- def `parse_number`(tok, prefer_thousands=True) L34-75
- def `_intdigits`(v) L92-93
- def `find_utm`(text) L96-156
- def `_f`(x, dflt=0.0) L179-183
- def `_geo_tokens`(text) L186-220
- def `find_geographic`(text) L223-265
- def `detect_zone`(text) L273-286
- def `find_coordinates`(text, datum='SIRGAS2000', zone=None) L289-322
- const `SEP_DEG` L20 = '°º˚'
- const `APOS` L21 = "'′’´`"
- const `QUOT` L22 = '"″”'
- const `MINUS` L23 = '-−–'
- const `LET` L24 = 'A-Za-zÀ-ÿ'
- const `_NUM` L26 = '(?:\\d{1,3}(?:[.\\u00a0\\u202f ]\\d{3})+(?:,\\d+)?|\\d{1,3}(?:,\\d{3})+(?:\\.\\d+)?|\\...
- const `_SIGNED` L29 = '[' + MINUS + '+]?\\s?' + _NUM
- const `_NOT_ANGLE` L30 = '(?!\\s*[' + SEP_DEG + APOS + QUOT + '])'
- const `_NOT_NEIGH` L31 = '(?![\\d' + '])'
- const `_LBL_L` L79 = '(?P<ax>[NELXY])(?![' + LET + '])'
- const `_LBL_W` L80 = '(?P<axw>(?i:norte|este|leste|northing|easting|north|east))(?![' + LET + '])'
- const `_PRE` L81 = re.compile('(?<![' + LET + '0-9])(?:' + _LBL_L + '|' + _LBL_W + ')\\s*(?P<eq>[=:])?\\s*...
- const `_POST` L83 = re.compile('(?<![\\d.,])(?P<num>' + _SIGNED + ')(?:\\s*m\\b)?\\s*(?P<ax>[NEL])(?![' + L...
- const `_KEY` L85 = re.compile('coordenad|coord\\b|coord\\.|amarr|utm|ponto\\s+de\\s+partida|\\bplan[ao]s?\...
- const `_UNLAB` L86 = re.compile('(?i:coordenadas?|coord\\.?)\\s*(?:(?i:planas?|utm|retangulares?)\\s*)?[:=(]...
- const `_AXIS_KIND` L88 = {'N': 'n', 'Y': 'n', 'E': 'e', 'L': 'e', 'X': 'e', 'norte': 'n', 'northing': 'n', 'nort...
- const `_HEMW` L160 = '(?i:sul|norte|leste|oeste|este|south|north|east|west)'
- const `_HEM` L161 = '(?:[NSEWOL](?![' + LET + '])|' + _HEMW + '(?![' + LET + ']))'
- const `_LABG` L162 = '(?P<lab>(?i:latitude|longitude|lat|lon|long|lng))\\.?\\s*[:=]?\\s*'
- const `_DMS` L163 = '(?P<d>\\d{1,3}(?:[.,]\\d+)?)\\s*[' + SEP_DEG + '](?:\\s*(?P<m>\\d{1,2}(?:[.,]\\d+)?)\\...
- const `_T1` L166 = re.compile('(?:' + _LABG + ')?(?:(?P<pre>' + _HEM + ')\\s*)?(?P<sg>[' + MINUS + '+])?\\...
- const `_T2` L168 = re.compile('(?:' + _LABG + ')?(?:(?P<pre>' + _HEM + ')\\s*(?P<sg>[' + MINUS + '+])?\\s*...
- const `_T3` L172 = re.compile('(?<![\\d.,])(?:' + _LABG + ')?(?:(?P<pre>' + _HEM + ')\\s*)?(?P<sg>[' + MIN...
- const `_EXCL` L174 = re.compile('(?i)(azimute|\\baz\\b\\.?|rumo|[\\u00e2a]ngulo|deflex|interno|externo|beari...
- const `_HEMVAL` L175 = {'n': 'N', 's': 'S', 'e': 'E', 'w': 'W', 'o': 'W', 'l': 'E', 'sul': 'S', 'norte': 'N', ...
- const `_ZONE` L269 = re.compile('(?i)(?:\\bfuso|\\bzona)\\s*(?:utm\\s*)?(\\d{1,2})\\b|\\butm\\s*(?:zona|fuso...
- const `_MC` L270 = re.compile('(?i)\\b(?:MC|meridiano\\s+central)[^\\d]{0,20}(\\d{1,3})\\s*[' + SEP_DEG + ...

## `model/coordsys.py`  (108 linhas)
- def `zone_from_lon`(lon: float) -> int L15-16
- def `central_meridian`(zone: int) -> float L19-20
- def `latlon_to_utm`(lat, lon, zone=None, south=True, datum='WGS84') L23-46
- def `utm_to_latlon`(easting, northing, zone, south=True, datum='WGS84') L49-71
- def `helmert2d`(src, dst) L74-103
- def `apply_helmert`(pts, par) L106-108
- const `DATUMS` L6 = {'WGS84': (6378137.0, 1.0 / 298.257223563), 'SIRGAS2000': (6378137.0, 1.0 / 298.2572221...
- const `K0` L12 = 0.9996

## `model/dim_advanced.py`  (91 linhas)
- def `_ang`(vertex, p) L11-12
- def `angular_elements`(vertex, p1, p2, radius) L15-36
- def `ordinate_elements`(base, point, axis='X', leader=10.0, elbow=4.0) L39-52
- def `continue_chain`(points, offset, kind='horizontal') L55-66
- def `baseline_stack`(origin, points, base_offset, step, kind='horizontal') L69-81
- def `dim_report`(rows, title='COTAS') L84-91

## `model/dim_render.py`  (147 linhas)
- class `StyledPrim`(Prim) L20-25
  - atributos de classe: `font = ''`; `bold = False`; `italic = False`; `color = 'BYLAYER'`; `filled = True`
- def `_unit`(dx, dy) L28-30
- def `_norm_rot`(rot) L33-38
- def `terminator`(kind, tip, u, size, color='BYLAYER') L41-63
- def `_text`(mid, rot, text, st, h, gap, off) L66-71
- def `_text_offset`(st, h, gap) L74-79
- def `styled_primitives`(e, st) L82-147
- const `HANDLED` L15 = ('aligned', 'horizontal', 'vertical', 'radius', 'diameter')
- const `DOT_SIDES` L16 = 14

## `model/dimension.py`  (95 linhas)
- class `Prim`() L9-15
  - atributos de classe: `points = field(default_factory=list)`; `text = ''`; `height = 5.0`; `rotation = 0.0`; `align = 'left'`
- def `_unit`(dx, dy) L18-20
- def `_norm_rot`(rot) L23-28
- def `_arrow`(tip, u, length, width) L31-36
- def `_text_prim`(mid, rot, text, h, gap) L39-43
- def `primitives`(e) L46-95

## `model/dimstyle.py`  (100 linhas)
- class `DimStyle`() L8-40
  - atributos de classe: `name = 'PADRAO'`; `text_height = 2.5`; `arrow_size = 2.5`; `ext_offset = 1.0`; `ext_overshoot = 1.5`; `gap = 0.8`; `decimals = 2`; `prefix = ''`; `suffix = ''`; `unit_scale = 1.0`; `layer = 'COTAS'`; `force_text_inside = False`
- class `StyleBook`() L56-100
  - self.* no __init__: `styles`, `current`
  - def `__init__`(self) L57-59
  - def `add`(self, st: DimStyle) L61-63
  - def `get`(self, name=None) L65-66
  - def `remove`(self, name) L68-71
  - def `names`(self) L73-74
  - def `format_value`(self, value, name=None) L76-79
  - def `apply_to_entity`(self, e, name=None) L81-100
- const `DEFAULT_STYLES` L43 = {'PADRAO': DimStyle(), 'TOPO_1000': DimStyle('TOPO_1000', 2.0, 2.0, 1.0, 1.5, 0.6, 3, '...

## `model/dimstyle_ext.py`  (379 linhas)
- class `StyleBookEx`(StyleBook) L221-379
  - self.* no __init__: `_builtin`
  - def `__init__`(self) L222-224
  - def `from_book`(cls, book) L227-232  @classmethod
  - def `find`(self, name) L235-240
  - def `_need`(self, name) L242-246
  - def `is_builtin`(self, name) L248-250
  - def `get`(self, name=None) L252-254
  - def `usage`(self, entities) L256-262
  - def `diff`(self, a, b) L264-266
  - def `new`(self, name, base=None, **changes) L269-279
  - def `duplicate`(self, src, new_name) L281-282
  - def `modify`(self, target, /, **changes) L284-293
  - def `set_current`(self, name) L295-297
  - def `rename`(self, old, new, entities=()) L299-317
  - def `delete`(self, name, entities=(), replace_with=None) L319-336
  - def `reset_to_builtin`(self, name) L338-343
  - def `merge`(self, styles, mode='rename') L345-366
  - def `format_value`(self, value, name=None) L369-370
  - def `format_angle`(self, deg, name=None) L372-373
  - def `apply_to_entity`(self, e, name=None) L375-379
- def `_num`(v) L67-79
- def `validate_field`(name, value) L82-138
- def `validate_name`(name) L141-149
- def `style_to_dict`(st) L152-153
- def `style_from_dict`(d) L156-172
- def `_group_int`(ip, sep) L175-181
- def `format_number`(st, value) L184-198
- def `format_angle`(st, deg) L201-218
- const `ARROWS` L17 = ('closed', 'open', 'tick', 'dot', 'none')
- const `ARROW_LABELS` L18 = {'closed': 'Seta fechada', 'open': 'Seta aberta', 'tick': 'Traco obliquo', 'dot': 'Pont...
- const `PLACEMENTS` L19 = ('above', 'centered', 'below')
- const `PLACEMENT_LABELS` L20 = {'above': 'Acima da linha', 'centered': 'Centralizado', 'below': 'Abaixo da linha'}
- const `ZERO_SUPPRESS` L21 = ('none', 'leading', 'trailing', 'both')
- const `ZERO_LABELS` L22 = {'none': 'Nenhuma', 'leading': 'Zeros a esquerda', 'trailing': 'Zeros a direita', 'both...
- const `ANGLE_UNITS` L23 = ('deg', 'dms', 'grad')
- const `ANGLE_LABELS` L24 = {'deg': 'Graus decimais', 'dms': 'Graus, minutos, segundos', 'grad': 'Grados'}
- const `COMMON_FONTS` L25 = ('Arial', 'Calibri', 'Consolas', 'Courier New', 'Segoe UI', 'Tahoma', 'Times New Roman'...
- const `NAME_BAD` L26 = re.compile('[<>/\\\\":;?*|=,`\\x00-\\x1f]')
- const `COLOR_RE` L27 = re.compile('^#[0-9A-Fa-f]{6}$')
- const `TRUE` L28 = {'1', 'true', 't', 'yes', 'y', 'sim', 's', 'on', 'verdadeiro'}
- const `FALSE` L29 = {'0', 'false', 'f', 'no', 'n', 'nao', 'off', 'falso'}
- const `FIELDS` L32 = [('description', 'Descricao', 'Geral', 'str', 120, None), ('layer', 'Camada das cotas',...
- const `FIELD_INFO` L64 = {f[0]: f for f in FIELDS}

## `model/geodesy.py`  (167 linhas)
- def `zone_from_lon`(lon) L15-16
- def `central_meridian`(zone) L19-20
- def `latlon_to_utm`(lat, lon, zone=None, south=True, datum='WGS84') L23-45
- def `utm_to_latlon`(easting, northing, zone, south=True, datum='WGS84') L48-69
- def `transpose_zone`(points, zone_from, zone_to, south=True, datum='WGS84') L72-79
- def `_ecef`(lat, lon, h, a, f) L82-88
- def `_from_ecef`(X, Y, Z, a, f) L91-101
- def `sgl_to_utm`(local_pts, origin_lat, origin_lon, origin_h=0.0, south=True, datum='WGS84') L104-119
- def `utm_to_sgl`(utm_pts, origin_lat, origin_lon, origin_h=0.0, south=True, datum='WGS84', zone=None) L122-136
- def `helmert2d`(src, dst) L139-162
- def `apply_helmert`(pts, par) L165-167
- const `DATUMS` L6 = {'WGS84': (6378137.0, 1.0 / 298.257223563, (0.0, 0.0, 0.0)), 'SIRGAS2000': (6378137.0, ...
- const `K0` L12 = 0.9996

## `model/geom.py`  (156 linhas)
- def `cross`(ax, ay, bx, by) L9-10
- def `seg_intersect`(p1, p2, p3, p4) L13-27
- def `line_intersect`(l1, l2) L30-39
- def `seg_distance`(p, a, b) L42-51
- def `circle_from_3pts`(p1, p2, p3) L54-62
- def `reflect_point`(p, a, b) L65-74
- def `polyline_params`(pts) L77-81
- def `point_at`(pts, params, target) L84-98
- def `nearest_param`(pts, params, p) L101-113
- def `seg_normal`(p1, p2, side) L116-125
- def `arc_data`(p1, p2, p3) L128-144
- def `arc_samples`(p1, p2, p3, n: int=32) L147-156
- const `Point` L6 = tuple[float, float]

## `model/hatch.py`  (58 linhas)
- def `hatch_lines`(boundary, angle_deg: float=45.0, spacing: float=5.0) L9-39
- def `point_in_polygon`(p, pts) -> bool L42-52
- def `circle_polygon`(center, radius, n: int=64) L55-58
- const `MAX_LINES` L6 = 4000

## `model/hatch_patterns.py`  (168 linhas)
- def `names`() L66-67
- def `_rot`(rings, ang) L70-73
- def `_unrot`(p, ang) L76-79
- def `_dashes`(x0, x1, dashes, phase) L82-114
- def `family_lines`(rings, angle, ox, oy, dx, dy, dashes, scale=1.0) L117-152
- def `pattern_lines`(rings, name='ANSI31', scale=1.0, angle_offset=0.0) L155-168
- const `MAX_SEGMENTS` L13 = 9000
- const `PATTERNS` L15 = {'SOLID': [], 'ANSI31': [(45.0, 0.0, 0.0, 0.0, 3.175, [])], 'ANSI32': [(45.0, 0.0, 0.0,...

## `model/intersection.py`  (111 linhas)
- def `_unit`(dx, dy) L8-10
- def `line_cross`(a, b, c, d) L13-22
- def `corner_fillet`(corner, dir_a, dir_b, radius) L25-52
- def `intersection_returns`(axis_a, axis_b, radius=8.0) L55-76
- def `turn_path`(entry_pt, entry_az_deg, exit_az_deg, radius=12.0, wheelbase=6.0, side=1.0) L79-98
- def `intersection_report`(res, radius) L101-111

## `model/legal.py`  (281 linhas)
- class `Element`() L120-131
  - atributos de classe: `kind = 'az'`; `angle = 0.0`; `dist = 0.0`; `quad = ''`; `side = ''`; `radius = 0.0`; `develop = 0.0`; `coord = None`; `vertex = ''`; `confront = ''`; `raw = ''`
- class `Restitution`() L135-147
  - atributos de classe: `points = field(default_factory=list)`; `legs = field(default_factory=list)`; `arcs = field(default_factory=list)`; `perimeter = 0.0`; `area = 0.0`; `closure = (0.0, 0.0)`; `linear_error = 0.0`; `precision = 0.0`; `angular_error = 0.0`; `internal_sum = 0.0`; `closed = False`; `warnings = field(default_factory=list)`
- def `num`(text, default=None) L17-30
- def `parse_angle`(text) L33-46
- def `dms`(deg, dec=2) L49-63
- def `rumo_to_az`(quad, ang) L66-77
- def `az_to_rumo`(az) L80-88
- def `polar`(p, az, dist) L91-93
- def `azimuth`(p1, p2) L96-97
- def `area_gauss`(pts) L100-109
- def `perimeter_of`(pts, closed=True) L112-116
- def `curve_geometry`(start, tangent_az, radius, develop, side) L150-170
- def `restitute`(start, elements, start_az=None, sense='CCW', close_to=None, names=None, closed=True) -> Restitution L173-257
- def `diagnose`(res, preset='Urbano (conferencia)', tol=None) L268-281
- const `DEGCH` L9 = chr(176) + chr(186)
- const `APOS` L10 = "'" + chr(8217)
- const `NUM` L11 = '\\d+(?:[.,]\\d+)?'
- const `_RE_DMS` L12 = re.compile('(\\d+)\\s*[' + DEGCH + ']\\s*(\\d+)?\\s*[' + APOS + ']?\\s*(' + NUM + ')?')
- const `_RE_DMS3` L13 = re.compile('^(\\d+)\\s+(\\d+)\\s+(' + NUM + ')$')
- const `QUADS` L14 = ('NE', 'SE', 'SW', 'NW')
- const `TOL_PRESETS` L260 = {'Urbano (conferencia)': {'linear': 0.1, 'angular_sec': 60.0, 'precisao': 10000.0}, 'Ru...

## `model/linetypes.py`  (19 linhas)
- def `pattern`(name: str, ltscale: float=1.0) -> list[float] L14-15
- def `weight_px`(mm: float) -> int L18-19
- const `LINETYPES` L4 = {'CONTINUOUS': [], 'DASHED': [6.0, 3.0], 'HIDDEN': [3.0, 2.0], 'CENTER': [14.0, 3.0, 3....
- const `LINEWEIGHTS` L9 = [0.0, 0.05, 0.09, 0.13, 0.15, 0.18, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5, 0.6, 0.7, 0.8, 1.0,...
- const `BY_VALUES` L11 = ('BYLAYER', 'BYBLOCK')

## `model/memoparse.py`  (224 linhas)
- def `_norm`(text) L36-40
- def `scan`(text, datum='SIRGAS2000', zone=None, _info=None) L43-70
- def `parse_memo`(text, datum='SIRGAS2000', zone=None) L73-154
- def `_declared_summary`(start, elements, tol=0.05) L157-196
- def `elements_to_text`(elements) L199-224
- const `N` L9 = '\\d+(?:[.,]\\d+)?'
- const `_ANGLE` L10 = '(?:' + N + '\\s*[' + DEGCH + '](?:\\s*' + N + "\\s*['\\u2032](?:\\s*" + N + '\\s*(?:\\...
- const `_PATTERNS` L13 = [('coord', re.compile('(?:coordenadas?|amarra\\w*)[^.]{0,80}?(?:e|este|east)\\s*[=:]?\\...

## `model/paperspace.py`  (134 linhas)
- class `Viewport`() L16-39
  - atributos de classe: `name = 'VP1'`; `x = 25.0`; `y = 20.0`; `w = 250.0`; `h = 200.0`; `center_x = 0.0`; `center_y = 0.0`; `scale = 1000.0`; `rotation = 0.0`; `frozen = ()`; `locked = False`
  - def `paper_rect`(self) L29-30
  - def `model_rect`(self) L32-36
  - def `px_per_unit`(self, dpi=150.0) L38-39
- class `Layout`() L43-63
  - atributos de classe: `name = 'Layout1'`; `size = 'A3'`; `landscape = True`; `margin = 10.0`; `left_bind = 25.0`; `title = 'VITACAD - PECA TECNICA'`; `owner = ''`; `place = ''`; `scale_note = '1:1000'`; `date = ''`; `viewports = field(default_factory=list)`
  - def `paper_size`(self) L56-58
  - def `drawable`(self) L60-63
- def `frame_prims`(layout) L66-100
- def `fit_viewport`(vp, model_bounds, margin=1.08, presets=None) L103-117
- def `layout_report`(layout) L124-134
- const `SIZES` L11 = {'A0': (1189.0, 841.0), 'A1': (841.0, 594.0), 'A2': (594.0, 420.0), 'A3': (420.0, 297.0...
- const `SCALE_PRESETS` L120 = [50, 100, 200, 250, 500, 750, 1000, 1250, 2000, 2500, 5000, 10000, 20000, 50000]

## `model/pointcloud.py`  (135 linhas)
- def `parse_xyz`(text, delim=None, skip_header=True) L14-42
- def `read_las`(path, max_points=MAX_READ) L45-78
- def `bbox`(pts) L81-87
- def `decimate`(pts, cell=1.0, keep='high') L90-103
- def `thin`(pts, max_points=20000) L106-110
- def `to_xyz`(pts) L113-114
- def `export_xyz`(pts, delim=' ', decimals=3) L117-122
- def `cloud_report`(pts, meta=None) L125-135
- const `MAX_READ` L11 = 2000000

## `model/quantities.py`  (94 linhas)
- def `takeoff`(model) L10-49
- def `coordinate_table`(points, decimals=3) L52-57
- def `memorial`(points, start_name=None, confrontations=None, area_m2=None) L60-90
- def `NL_JOIN`(seq) L93-94

## `model/rectify.py`  (141 linhas)
- def `_az`(a, b) L9-10
- def `_d`(a, b) L13-14
- def `_dms`(v) L17-24
- def `side_table`(poly) L27-34
- def `compare_perimeters`(desc_poly, surv_poly, tol_lin=0.1, tol_ang_deg=0.05) L37-66
- def `_area`(pts) L69-78
- def `fit_vertices`(desc_poly, surv_poly, tol=0.5, allow_scale=False) L81-101
- def `apply_fit`(poly, par) L104-105
- def `rectification_report`(cmp_res, fit=None, title='RETIFICACAO DE MATRICULA') L108-141

## `model/registry.py`  (120 linhas)
- class `Parcel`() L12-32
  - atributos de classe: `matricula = ''`; `transcricao = ''`; `proprietario = ''`; `logradouro = ''`; `quadra = ''`; `lote = ''`; `codigo_incra = ''`; `municipio = ''`; `uf = ''`; `natureza = 'URBANO'`; `datum = 'SIRGAS2000'`; `zone = 0`
  - def `label`(self) L31-32
- class `Registry`() L35-120
  - self.* no __init__: `parcels`, `path`
  - def `__init__`(self) L36-38
  - def `put`(self, p: Parcel) L40-45
  - def `remove`(self, key) L47-48
  - def `get`(self, key) L50-51
  - def `keys`(self) L53-54
  - def `search`(self, text='', field_name='') L56-70
  - def `at_point`(self, xy) L72-74
  - def `neighbors`(self, key, tol=0.5) L76-91
  - def `stats`(self) L93-98
  - def `save`(self, path) L100-107
  - def `load`(self, path, merge=False) L109-120

## `model/roadway.py`  (94 linhas)
- def `circular_curve`(delta_deg, radius) L7-19
- def `curve_stations`(pi_station, curve) L22-25
- def `deflection_table`(curve, chord=20.0) L28-37
- def `curve_points`(pc_xy, az_tangent_deg, curve, delta_sign=1.0, step=10.0) L40-54
- def `vertical_curve`(pvi_station, pvi_z, g1_pct, g2_pct, length) L57-81
- def `vertical_table`(vc, step=20.0) L84-94

## `model/roadwork.py`  (122 linhas)
- def `template_points`(template, design_z=0.0) L9-11
- def `road_template`(lane_width=3.5, lanes=2, cross_slope_pct=-2.0, shoulder=1.0, shoulder_slope_pct=-4.0, cut_ratio=1.0, fill_ratio=1.5, max_talude=8.0) L14-25
- def `design_elevation`(template, offset) L28-38
- def `section_volumes`(samples, template, grade_z) L41-66
- def `road_earthwork`(tin, axis, step=20.0, width=20.0, grade_start=100.0, grade_pct=0.0, template=None) L69-106
- def `service_note`(res, title='NOTA DE SERVICO - TERRAPLANAGEM') L109-122

## `model/sheet.py`  (112 linhas)
- def `sheet_polys`(size='A3', scale=1000.0, origin=(0.0, 0.0)) L10-44
- def `coord_grid`(bbox, step=100.0, cross=6.0, label_h=4.0) L47-69
- def `north_arrow`(pos, size=20.0) L72-77
- def `situation_plan`(parcel, origin, size=120.0, roads=None, labels=None) L80-100
- def `legend`(entries, origin, height=5.0, width=40.0) L103-112
- const `SIZES` L6 = {'A0': (1189.0, 841.0), 'A1': (841.0, 594.0), 'A2': (594.0, 420.0), 'A3': (420.0, 297.0...

## `model/sig_advanced.py`  (169 linhas)
- class `SpatialIndex`() L9-55
  - self.* no __init__: `cell`, `grid`, `items`
  - def `__init__`(self, cell=200.0) L10-13
  - def `_keys`(self, bbox) L15-23
  - def `build`(self, parcels) L25-37
  - def `candidates`(self, xy) L39-41
  - def `at`(self, xy) L43-49
  - def `near`(self, bbox) L51-55
- def `_inside`(p, poly) L58-68
- def `managerial_report`(registry) L71-91
- def `onr_payload`(parcel, zone=0, south=True, datum='SIRGAS2000') L94-115
- def `save_json`(path, obj) L118-121
- def `onr_xml`(parcel, zone=0, south=True, datum='SIRGAS2000') L124-137
- def `vistoria_kml`(parcel, zone=0, south=True, datum='SIRGAS2000') L140-161
- def `maps_url`(lat, lon, zoom=18) L164-165
- def `earth_url`(lat, lon, zoom=18) L168-169

## `model/superelev.py`  (106 linhas)
- def `superelev`(radius, speed=60.0, emax=8.0, table=None) L22-31
- def `runoff_length`(speed=60.0, e_pct=6.0, lanes=2, max_rel_slope_pct=0.5, lane_width=3.5) L34-42
- def `cross_slope`(station, ts, sc, cs, st, e_pct, crown_pct=-2.0) L45-60
- def `widening`(radius, speed=60.0, lanes=2, wheelbase=6.0, lane_width=3.5, front_overhang=1.2) L63-78
- def `superelev_table`(axis_len, ts, sc, cs, st, e_pct, crown=-2.0, step=10.0, radius=None, speed=60.0, lanes=2) L81-91
- def `superelev_report`(res, e_pct, speed, radius, lanes) L94-106
- const `TABLE` L12 = {30: [(30, 8.0), (45, 6.0), (70, 4.0), (110, 2.5), (200, 0.0)], 40: [(55, 8.0), (80, 6....

## `model/survey.py`  (217 linhas)
- class `Leg`() L54-58
  - atributos de classe: `angle_deg = 0.0`; `dist = 0.0`; `dz = 0.0`
- class `TraverseResult`() L62-78
  - atributos de classe: `raw = field(default_factory=list)`; `adjusted = field(default_factory=list)`; `sides = field(default_factory=list)`; `azimuths = field(default_factory=list)`; `perimeter = 0.0`; `closure = (0.0, 0.0)`; `linear_error = 0.0`; `precision = 0.0`; `angular_error = 0.0`; `method = 'BOWDITCH'`
  - def `report`(self) -> dict L74-78
- class `Sight`() L167-172
  - atributos de classe: `bs = None`; `isc = None`; `fs = None`; `dist = 0.0`
- class `LevelResult`() L176-186
  - atributos de classe: `rows = field(default_factory=list)`; `sum_bs = 0.0`; `sum_fs = 0.0`; `error = 0.0`; `adjusted = field(default_factory=list)`
  - def `report`(self) -> dict L183-186
- def `azimute`(p1, p2) -> float L8-10
- def `rumo`(az: float) L13-21
- def `dms`(deg: float) -> str L24-37
- def `horizontal_distance`(slope: float, dz=None, vert_deg=None) -> float L40-45
- def `polar_point`(base, az_deg: float, dist: float) L48-50
- def `bowditch`(coords, closure, perimeter) L81-90
- def `traverse_angles`(start, start_az, legs, closed=True, known_close=None, adjust=True) -> TraverseResult L93-132
- def `traverse_from_coords`(names, coords, known_close=None, adjust=True) -> TraverseResult L135-152
- def `irradiation`(station, orient_az, sights) L155-163
- def `level_run`(start_z, sights, close_z=None, adjust=True) -> LevelResult L189-217

## `model/survey_legal.py`  (142 linhas)
- class `FramedTraverse`() L50-61
  - atributos de classe: `raw = field(default_factory=list)`; `adjusted = field(default_factory=list)`; `azimuths = field(default_factory=list)`; `sides = field(default_factory=list)`; `perimeter = 0.0`; `closure = (0.0, 0.0)`; `linear_error = 0.0`; `precision = 0.0`; `angular_error = 0.0`; `angular_correction = 0.0`; `method = 'BOWDITCH'`
- def `trig_leveling`(station_z, hi, slope_dist, vert_deg, target_h=0.0, curvature=False) L11-19
- def `transito`(coords, closure, sums=None) L22-46
- def `framed_traverse`(start, end, az_start, az_end, legs, method='BOWDITCH') L64-103
- def `_bowditch`(coords, closure, per) L106-115
- def `stakeout`(station, orient_az, points) L118-130
- def `stakeout_ascii`(rows, delim=',', decimals=3) L133-142

## `model/terrain.py`  (249 linhas)
- class `TIN`() L58-81
  - self.* no __init__: `pts`, `tris`
  - def `__init__`(self, points) L59-61
  - def `elevation`(self, x, y) L63-74
  - def `bounds`(self) L76-81
- def `_circum`(a, b, c) L10-20
- def `triangulate`(pts) L23-55
- def `_chain`(segs, tol=1e-06) L84-112
- def `contours`(tin, interval, base=None) L115-138
- def `profile`(tin, path, step=10.0) L141-159
- def `cross_section`(tin, center, direction_deg, width, step=2.0) L162-174
- def `section_areas`(samples, design_z) L177-202
- def `volume_sections`(sections) L205-217
- def `volume_platform`(tin, boundary, platform_z, step=10.0) L220-249
- const `MAX_TIN_POINTS` L7 = 3000

## `model/terrain2.py`  (386 linhas)
- class `TIN2`(TIN) L114-192
  - self.* no __init__: `pts`, `breaklines`, `tris`
  - def `__init__`(self, points, breaklines=None, densify_step=0.0) L115-150
  - def `_z_near`(pts, q) L153-159  @staticmethod
  - def `triangle_at`(self, x, y) L161-172
  - def `gradient`(self, x, y) L174-184
  - def `slope`(self, x, y) L186-192
- def `_seg_dist`(p, a, b) L9-17
- def `dist_to_boundary`(p, poly) L20-22
- def `inside`(p, poly) L25-35
- def `densify`(polyline, step) L38-49
- def `_edge_set`(tris) L52-57
- def `_cross`(p1, p2, p3, p4) L60-70
- def `enforce_edges`(tris, pts, wanted, max_iter=400) L73-111
- def `_bbox`(poly) L199-202
- def `_runs`(x0, y0, step, nx, ny, classify, boundary=None, max_cells=250000) L205-231
- def `slope_map`(tin, boundary, step=5.0, classes=None) L234-254
- def `hypsometric_map`(tin, boundary, interval=5.0, step=5.0) L257-272
- def `flood_map`(tin, boundary, water_level, step=5.0) L275-302
- def `volume_between`(tin_a, tin_b, boundary, step=5.0) L305-331
- def `plateau_design`(x, y, origin, z0, gx_pct, gy_pct) L334-335
- def `plateau_volume`(tin, boundary, z0, gx_pct=0.0, gy_pct=0.0, step=5.0, cut_ratio=1.0, fill_ratio=1.5, ring_width=0.0) L338-386
- const `SLOPE_CLASSES` L195 = [(0.0, 5.0), (5.0, 10.0), (10.0, 20.0), (20.0, 45.0), (45.0, 75.0), (75.0, 1000000000.0)]

## `model/text_table.py`  (84 linhas)
- def `strip_codes`(text) L9-13
- def `wrap`(text, width, height, factor=0.62) L16-39
- def `mtext_prims`(text, origin, width, height, layer='TEXTOS', leading=1.35) L42-48
- def `table_prims`(rows, origin, col_widths=None, row_h=8.0, text_h=3.0, layer_grid='TABELA_GRADE', layer_text='TABELA_TEXTO', header=True) L51-84
- const `_CODES` L6 = re.compile('\\\\[A-Za-z][^;\\\\]*;|[{}]')

## `model/topology.py`  (275 linhas)
- class `OverlapResult`() L142-151
  - atributos de classe: `intersects = False`; `area = 0.0`; `method = ''`; `step = 0.0`; `err_est = 0.0`; `crossings = field(default_factory=list)`; `contained_a_in_b = False`; `contained_b_in_a = False`; `polygon = field(default_factory=list)`
- def `area`(pts) L13-22
- def `bbox`(pts) L25-28
- def `inside`(p, poly) L31-41
- def `_cross`(ax, ay, bx, by) L44-45
- def `seg_hit`(p1, p2, p3, p4) L48-62
- def `edges`(poly) L65-67
- def `boundary_crossings`(a, b) L70-77
- def `is_convex`(poly) L80-97
- def `clip_convex`(subject, clipper) L100-128
- def `_signed`(pts) L131-138
- def `overlap`(a, b, step=None, max_cells=400000) L154-208
- def `vertex_coincidence`(a, b, tol=0.05) L211-217
- def `gaps`(mosaic, parcels, step=None, max_cells=400000) L220-245
- def `check_subdivision`(mother, parts, step=None, area_tol=0.01) L248-275

## `tests/test_area_fillet.py`  (420 linhas)
- class `Sig`() L60-70
  - self.* no __init__: `fns`
  - def `__init__`(self) L61-62
  - def `connect`(self, f) L64-65
  - def `disconnect`(self, f) L67-70
- class `Pt`() L73-81
  - def `__init__`(self, x, y) L74-75
  - def `x`(self) L77-78
  - def `y`(self) L80-81
- class `Cli`() L84-93
  - def `__init__`(self) L85-87
  - def `log`(self, s) L89-90
  - def `prompt`(self, s) L92-93
- class `Adapter`() L96-104
  - def `__init__`(self) L97-98
  - def `set_selection`(self, ids) L100-101
  - def `add`(self, i) L103-104
- class `State`() L107-115
  - def `__init__`(self) L108-109
  - def `begin_command`(self, n) L111-112
  - def `end_command`(self) L114-115
- class `CM`() L118-165
  - self.* no __init__: `viewport`
  - def `__init__`(self) L119-126
  - def `start`(self, token) L128-129
  - def `submit`(self, text) L131-144
  - def `on_point`(self, p) L146-147
  - def `on_selection`(self, rect, crossing) L149-150
  - def `push_undo`(self) L152-153
  - def `_confirm_command`(self) L155-156
  - def `cancel`(self, silent=False) L158-159
  - def `_finish`(self, msg=None) L161-165
- def `test_poly_area_perimeter_and_intersection`() L11-17
- def `test_fillet_zero_extends_both_lines_to_the_corner`() L20-24
- def `test_fillet_zero_trims_crossing_lines_on_the_clicked_side`() L27-32
- def `test_fillet_radius_trims_to_tangent_points_and_builds_arc`() L35-41
- def `test_fillet_errors`() L44-48
- def `test_area_of_entities`() L51-57
- def `make`(monkeypatch=None) L168-175
- def `click`(cm, x, y) L178-179
- def `typ`(cm, text) L182-183
- def `enter`(cm) L186-187
- def `last`(cm) L190-191
- def `test_area_by_points_ghost_and_report`(monkeypatch) L194-207
- def `test_area_needs_three_points_and_undo`(monkeypatch) L210-227
- def `test_area_typed_coordinates_and_relative_base_point`(monkeypatch) L230-241
- def `test_area_add_and_subtract_accumulate`(monkeypatch) L244-260
- def `test_area_object_mode_all_circle_and_polyline`(monkeypatch) L263-277
- def `test_area_object_mode_errors_and_window_selection_ignored_in_point_mode`(monkeypatch) L280-294
- def `two_lines`(cm, a=((0, 0), (5, 0)), b=((7, 2), (7, 10))) L297-298
- def `test_fillet_pick_cursor_ghost_selection_and_radius_zero_joins`(monkeypatch) L301-316
- def `test_fillet_remembers_radius_and_builds_real_arc_on_line_layer`(monkeypatch) L319-337
- def `test_fillet_change_radius_with_r_and_errors_keep_geometry`(monkeypatch) L340-357
- def `test_fillet_rejects_non_lines_same_line_and_window`(monkeypatch) L360-373
- def `test_fillet_inline_radius_argument_and_enter_at_radius_prompt`(monkeypatch) L376-388
- def `test_install_is_idempotent_rewires_signals_and_passes_other_commands`(monkeypatch) L391-406
- def `test_install_survives_broken_window`(capsys) L409-411
- def `test_viewport_and_main_are_patched`() L414-420

## `tests/test_assistant.py`  (205 linhas)
- class `_State`() L11-12
  - atributos de classe: `active_command = None`
- class `_Adapter`() L15-20
  - self.* no __init__: `selected`
  - def `__init__`(self) L16-17
  - def `add`(self, eid) L19-20
- class `_Cmd`() L23-31
  - self.* no __init__: `n`
  - def `__init__`(self) L24-25
  - def `push_undo`(self) L27-28
  - def `pop_undo`(self) L30-31
- class `_VP`() L34-40
  - def `viewport`(self) L39-40
- def `_make`() L43-46
- def `test_catalog_closed_and_schemas`() L49-57
- def `test_provenance_blocks_fabricated_number`() L60-70
- def `test_settings_free_but_bounded`() L73-80
- def `test_unknown_arg_and_missing_required`() L83-89
- def `test_ref_must_exist`() L92-100
- def `test_sandbox_whitelist`() L103-109
- def `test_grammar_contains_all_tools_and_pseudo`() L112-118
- def `test_context_profiles_and_budget`() L121-129
- def `test_hardware_probe_shape`() L132-136
- def `test_rule_engine_never_guesses_selection`() L139-152
- def `test_segment_table_dry_then_apply`() L155-166
- def `test_measure_and_metrics_math`() L169-179
- def `test_runtime_blocks_and_audits`() L182-196
- def `test_runtime_unsupported_never_improvises`() L199-205

## `tests/test_assistant_busy.py`  (80 linhas)
- class `_Llm`() L10-16
  - self.* no __init__: `kw`
  - def `__init__`(self) L11-12
  - def `create_completion`(self, **kw) L14-16
- def `test_decide_ok_and_records_time`() L19-23
- def `test_decide_refuses_while_previous_attempt_is_finishing`() L26-35
- def `test_ask_does_not_reenter`() L38-62
- def `test_cancel_exception_maps_to_message`(monkeypatch) L65-75
- def `test_validator_still_catches_underscore_rules`() L78-80

## `tests/test_assistant_fix.py`  (141 linhas)
- class `_Ad`() L9-15
  - self.* no __init__: `selected`, `added`
  - def `__init__`(self) L10-12
  - def `add`(self, eid) L14-15
- class `_Cm`() L18-23
  - def `push_undo`(self) L19-20
  - def `pop_undo`(self) L22-23
- class `_VP`() L26-32
  - def `viewport`(self) L31-32
- class `_St`() L35-36
  - atributos de classe: `active_command = None`
- def `mk`() L39-41
- def `test_grammar_is_valid_for_llama_cpp`() L44-51
- def `test_validator_catches_the_original_bug`() L54-59
- def `test_run_in_thread_without_qt_app_is_direct`() L62-65
- def `test_decide_falls_back_without_grammar_when_invalid`(monkeypatch) L68-82
- def `test_ledger_accepts_both_numbers_of_a_comma_pair`() L85-88
- def `test_route_draw_examples`() L91-102
- def `test_ask_square_end_to_end_without_calling_the_model`() L105-120
- def `test_ask_circle_and_line_and_layer_error`() L123-134
- def `test_catalog_consistent_and_idempotent`() L137-141

## `tests/test_basemap_menu.py`  (265 linhas)
- class `_Meta`(type) L35-37
  - def `__getattr__`(cls, name) L36-37
- class `_Any`() L40-54
  - def `__init__`(self, *a, **k) L41-42
  - def `__getattr__`(self, name) L44-45
  - def `__call__`(self, *a, **k) L47-48
  - def `__iter__`(self) L50-51
  - def `__bool__`(self) L53-54
- class `Cli`() L81-86
  - self.* no __init__: `lines`
  - def `__init__`(self) L82-83
  - def `log`(self, s) L85-86
- class `Win`() L89-92
  - self.* no __init__: `run_basemap`
  - def `__init__`(self, cfg) L90-92
- class `FakeAction`() L139-151
  - self.* no __init__: `triggered`
  - def `__init__`(self, label) L140-142
  - def `setCheckable`(self, v) L144-145
  - def `setChecked`(self, v) L147-148
  - def `setEnabled`(self, v) L150-151
- class `FakeMenu`() L154-167
  - self.* no __init__: `items`
  - def `__init__`(self) L155-156
  - def `clear`(self) L158-159
  - def `addSeparator`(self) L161-162
  - def `addAction`(self, label) L164-167
- class `FakeTarget`(FakeMenu) L192-194
  - def `addAction`(self, a) L193-194
- class `FakeMenuAction`() L197-205
  - def `__init__`(self, text, menu=None) L198-199
  - def `text`(self) L201-202
  - def `menu`(self) L204-205
- class `FakeBar`() L208-213
  - self.* no __init__: `_a`
  - def `__init__`(self, acts) L209-210
  - def `actions`(self) L212-213
- def `test_ast_no_undefined_names`() L15-31
- def `_stub_module`(name) L57-65
- def `bm`(monkeypatch, tmp_path) L69-78  @pytest.fixture
- def `test_dispatch_net_provider_load_cancel_status`(bm) L95-117
- def `test_dispatch_without_basemap_command_is_safe`(bm) L120-125
- def `test_dispatch_swallows_errors`(bm, monkeypatch) L128-136
- def `test_rebuild_menu_and_triggers`(bm) L170-189
- def `test_find_targets_and_attach_once`(bm) L216-231
- def `test_attach_fallback_creates_top_menu`(bm) L234-242
- def `test_add_provider_dialog_ok_path`(bm) L245-265
- const `HERE` L11 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
- const `SRC` L12 = os.path.join(HERE, 'ui', 'basemap_menu.py')

## `tests/test_basemap_ops.py`  (140 linhas)
- def `cfg`(tmp_path) L9-10  @pytest.fixture
- def `test_network_off_by_default_and_toggle_persists`(cfg, tmp_path) L13-18
- def `test_menu_model_structure`(cfg) L21-30
- def `test_provider_labels_mark_restricted_and_licensed`(cfg) L33-39
- def `test_set_active_provider_free_source`(cfg) L42-46
- def `test_restricted_requires_confirmation`(cfg) L49-60
- def `test_add_provider_ok_and_persisted`(cfg, tmp_path) L63-70
- def `test_add_provider_rejects`(cfg, kw, frag) L84-87  @pytest.mark.parametrize('kw,frag', [(dict(sid='osm', url='https://a/{z}/{x}/{y}'), 'reservado'), (dict(sid='a b', url='https://a/{z}/{x}/{y}'), 'id invalido'), (dict(sid='ok', url='ftp://a/{z}/{x}/{y}'), 'URL'), (dict(sid='ok', url='https://a/semplaceholder'), '{z}'), (dict(sid='ok', url='https://a/{z}/{x}/{y}', ext='gif'), 'extensao'), (dict(sid='ok', url='https://a/{z}/{x}/{y}', min_zoom=10, max_zoom=3), 'zoom'), (dict(sid='ok', url='https://a/{z}/{x}/{y}', max_zoom=30), 'zoom'), (dict(sid='ok', url='https://a/{z}/{x}/{y}?k={key}'), 'chave'), (dict(sid='ok', url='https://a/{z}/{x}/{y}', scheme='wms'), 'esquema')])
- def `test_add_provider_with_key`(cfg) L90-92
- def `test_remove_provider`(cfg) L95-102
- def `test_apply_coord_settings`(cfg, tmp_path) L105-115
- def `test_parse_pixel`(txt, exp) L119-120  @pytest.mark.parametrize('txt,exp', [('1', 1.0), ('0,5', 0.5), ('2.5', 2.5), ('0', None), ('abc', None), ('5000', None), ('', None)])
- def `test_load_command`() L123-124
- def `test_cache_info_limited`(cfg, tmp_path) L127-135
- def `test_status_lines`(cfg) L138-140

## `tests/test_basemap_ui_static.py`  (99 linhas)
- class `_Cli`() L56-58
  - self.* no __init__: `lines`
  - def `__init__`(self) L57-57
  - def `log`(self, s) L58-58
- class `_Cm`() L61-63
  - self.* no __init__: `got`
  - def `__init__`(self) L62-62
  - def `start`(self, t) L63-63
- class `_Win`() L66-70
  - self.* no __init__: `model`
  - def `__init__`(self) L67-70
- def `test_ast_and_undefined_names`() L13-34
- def `ui`(monkeypatch) L38-53  @pytest.fixture
- def `test_commands_without_network`(ui, tmp_path, monkeypatch) L73-99
- const `HERE` L9 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
- const `SRC` L10 = os.path.join(HERE, 'ui', 'basemap_ui.py')

## `tests/test_basemaps.py`  (180 linhas)
- def `test_quadkey_known_value`() L13-14
- def `test_build_url_variants`() L17-23
- def `test_config_defaults_and_roundtrip`(tmp_path) L26-34
- def `test_add_source_rejects_bad`(tmp_path, sid, url) L39-42  @pytest.mark.parametrize('sid,url', [('osm', 'https://a/{z}/{x}/{y}'), ('', 'https://a/{z}/{x}/{y}'), ('ok', 'ftp://a/{z}/{x}/{y}'), ('ok', 'https://a/semplaceholder')])
- def `test_network_blocked_by_default_and_restricted_ack`(tmp_path) L45-55
- def `_png`(color=(10, 200, 30)) L58-62
- def `test_download_job_stub_and_cache`(tmp_path) L65-81
- def `test_download_job_limit`(tmp_path) L84-88
- def `test_download_cancel`(tmp_path) L91-99
- def `test_epsg_codes`() L102-106
- def `test_datum_shift_roundtrip_and_magnitude`() L109-121
- def `test_geoid_requires_user_value`() L124-128
- def `test_zoom_for_pixel`() L131-134
- def `_tile_color`(x, y) L137-138
- def `test_build_utm_raster_picks_right_tile`(tmp_path) L141-166
- def `test_raster_missing_tiles_transparent_and_limits`(tmp_path) L169-180

## `tests/test_bloco1_alias.py`  (99 linhas)
- def `src`(rel) L9-11
- def `node_of`(rel, name) L14-18
- def `dict_of`(rel, name) L21-24
- def `test_new_aliases_point_to_the_autocad_commands`(key, expected) L39-42  @pytest.mark.parametrize('key,expected', list(NEW.items()))
- def `test_old_st_and_fi_removed_and_other_topo2_aliases_kept`() L45-50
- def `test_alias_dicts_have_no_duplicate_keys`() L53-57
- def `test_each_new_alias_lives_in_exactly_one_command_table`() L60-66
- def `test_set_based_aliases_osnap_paper_space_dimstyle_appload`() L69-75
- def `test_save_aliases_untouched`() L78-80
- def `test_suggest_ui_passes_extra_catalog_and_main_installs_qsave_before_show`() L83-87
- def `test_extra_catalog_names_are_valid_and_searchable`() L90-99
- const `HERE` L6 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
- const `NEW` L27 = {('core/topo2_commands.py', 'T2_ALIASES'): {'S': 'STRETCH', 'F': 'FILLET', 'ML': 'MLINE...
- const `TABLES` L33 = [('core/command_manager.py', 'ALIASES'), ('core/commands_ext.py', 'EXT_ALIASES'), ('cor...

## `tests/test_calc.py`  (119 linhas)
- def `v`(expr) L8-9
- def `test_basic_and_precedence`() L12-19
- def `test_implicit_multiplication_and_constants`() L22-27
- def `test_angle_modes`() L30-40
- def `test_functions`() L43-55
- def `test_dms_input_and_output`() L58-62
- def `test_errors`() L65-71
- def `test_memory_ans_variables`() L74-87
- def `test_display_formats`() L90-102
- def `test_pol_rec_and_fraction`() L105-113
- def `test_exponent_notation_and_comma`() L116-119

## `tests/test_cmd_suggest.py`  (99 linhas)
- def `cat`() L16-17  @pytest.fixture
- def `names`(rows) L20-21
- def `test_catalog_groups_aliases_and_hides`(cat) L24-32
- def `test_prefix_filter_examples`(cat) L35-44
- def `test_exact_alias_and_case`(cat) L47-50
- def `test_description_search_accents`(cat) L53-56
- def `test_history_boost`(cat) L59-63
- def `test_not_applicable`(cat, txt) L67-68  @pytest.mark.parametrize('txt', ['', ' ', '10,20', '@5<30', '#1,2', 'list circle', '1', '-5', '(', 'A B', 'ç'])
- def `test_limit_and_unknown`(cat) L71-73
- def `test_collect_from_modules_filters_namespaces`() L76-83
- def `test_invalid_names_ignored`() L86-88
- def `test_label_format`(cat) L91-93
- def `test_core_commands_rank_first`(cat) L96-99
- const `BASE` L7 = {'L': 'LINE', 'LINE': 'LINE', 'PL': 'PLINE', 'PLINE': 'PLINE', 'C': 'CIRCLE', 'CIRCLE':...
- const `F3` L10 = {'FASE3': 'PANEL', 'ESPIRAL': 'ESPIRAL', 'CLOTHOID': 'ESPIRAL', 'MOSAICO': 'MOSAICO', '...
- const `LISTS` L11 = {'LIST', 'LI', 'LS'}
- const `REG` L12 = {'LAYER': ('Camadas', 'i'), 'LAYOUT': ('Layout', 'i'), 'LERMEMO': ('Ler memorial', 'x')...

## `tests/test_cmd_suggest_ui.py`  (243 linhas)
- class `_Meta`(type) L37-39
  - def `__getattr__`(cls, name) L38-39
- class `_Any`() L42-61
  - atributos de classe: `__ror__ = __or__`
  - def `__init__`(self, *a, **k) L43-44
  - def `__getattr__`(self, name) L46-47
  - def `__call__`(self, *a, **k) L49-50
  - def `__iter__`(self) L52-53
  - def `__bool__`(self) L55-56
  - def `__or__`(self, o) L58-59
- class `Sig`() L85-88
  - self.* no __init__: `fns`, `connect`
  - def `__init__`(self) L86-88
- class `Inp`() L91-102
  - self.* no __init__: `installed`
  - def `__init__`(self) L92-94
  - def `text`(self) L96-96
  - def `setText`(self, t) L97-97
  - def `setCursorPosition`(self, n) L98-98
  - def `width`(self) L99-99
  - def `mapToGlobal`(self, p) L100-100
  - def `hasFocus`(self) L101-101
  - def `installEventFilter`(self, o) L102-102
- class `Cli`() L105-114
  - self.* no __init__: `command_submitted`
  - def `__init__`(self) L106-108
  - def `log`(self, s) L110-110
  - def `_submit`(self) L112-114
- class `Popup`() L117-130
  - def `__init__`(self) L118-119
  - def `clear`(self) L121-121
  - def `addItem`(self, t) L122-122
  - def `setCurrentRow`(self, i) L123-123
  - def `setFixedSize`(self, w, h) L124-124
  - def `move`(self, x, y) L125-125
  - def `show`(self) L126-126
  - def `hide`(self) L127-127
  - def `row`(self, item) L128-128
  - def `underMouse`(self) L129-129
  - def `fontMetrics`(self) L130-130
- class `Win`() L136-141
  - self.* no __init__: `cli`, `commands`, `started`, `_tool_registry`
  - def `__init__`(self) L137-141
- def `test_ast_no_undefined_names`() L18-34
- def `_stub_module`(name) L64-72
- def `ui`(monkeypatch) L76-82  @pytest.fixture
- def `make`(ui) L144-151
- def `test_typing_shows_filtered_list`(ui) L154-163
- def `test_hidden_when_command_active_or_disabled_or_single_exact`(ui) L166-177
- def `test_keys_navigation_tab_enter_esc`(ui) L180-200
- def `test_click_submits`(ui) L203-208
- def `test_event_filter_dispatch`(ui, monkeypatch) L211-226
- def `test_install_and_toggle_command`(ui) L229-243
- const `HERE` L14 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
- const `SRC` L15 = os.path.join(HERE, 'ui', 'cmd_suggest_ui.py')
- const `BASE` L133 = {'L': 'LINE', 'LINE': 'LINE', 'PL': 'PLINE', 'PLINE': 'PLINE', 'C': 'CIRCLE', 'CIRCLE':...

## `tests/test_cogo.py`  (417 linhas)
- class `Ent`() L13-20
  - atributos de classe: `points = field(default_factory=list)`; `radius = 0.0`; `closed = False`; `layer = '0'`; `text = ''`
- class `Grip`() L24-27
- class `SP`() L31-38
  - atributos de classe: `z = 0.0`; `code = ''`; `desc = ''`; `ids = field(default_factory=list)`
- class `Model`() L41-116
  - def `__init__`(self) L42-43
  - def `add`(self, kind, pts, radius=0.0, closed=False) L45-48
  - def `add_survey_point`(self, name, x, y, z=0.0, code='', desc='', marker=None) L50-53
  - def `remove_survey_point`(self, name) L55-58
  - def `move_survey_point`(self, name, x, y, z=None) L60-62
  - def `point_list`(self) L64-65
  - def `points_xyz`(self, names=None) L67-68
  - def `copy`(self, ids, dx, dy) L70-81
  - def `mirror`(self, ids, p1, p2, erase_source=False) L83-84
  - def `erase`(self, ids) L86-88
  - def `translate`(self, ids, dx, dy) L90-94
  - def `rotate`(self, ids, base, deg) L96-97
  - def `explode`(self, eid) L99-100
  - def `snapshot`(self) L102-103
  - def `restore`(self, snap) L105-106
  - def `distance`(self, e, p) L108-109
  - def `snap_points`(self, e) L111-113
  - def `grips`(self, e) L115-116
- class `QPath`() L216-230
  - self.* no __init__: `ops`
  - def `__init__`(self) L217-218
  - def `moveTo`(self, x, y) L220-221
  - def `lineTo`(self, x, y) L223-224
  - def `addEllipse`(self, *a) L226-227
  - def `addRect`(self, *a) L229-230
- class `Item`() L233-247
  - def `__init__`(self, kind, **kw) L234-235
  - def `setFlag`(self, f, v) L237-238
  - def `setPos`(self, x, y) L240-241
  - def `setBrush`(self, b) L243-244
  - def `setTransform`(self, t) L246-247
- class `Scene`() L250-262
  - self.* no __init__: `items`
  - def `__init__`(self) L251-252
  - def `addPath`(self, path, pen, brush=None) L254-257
  - def `addSimpleText`(self, text, font) L259-262
- class `QFont`() L265-270
  - self.* no __init__: `px`
  - def `__init__`(self, f=None) L266-267
  - def `setPixelSize`(self, n) L269-270
- class `FakeDxf`() L338-343
  - def `dumps`(model) L339-340
  - def `loads`(text, model) L342-343
- def `fresh`() L119-125
- def `test_create_native_point_numbers_names_and_view`() L128-144
- def `test_copy_mirror_erase_translate_keep_view_consistent`() L147-167
- def `test_legacy_records_survive_and_missing_cp_is_repaired`() L170-179
- def `test_distance_snap_grips_for_points_and_passthrough`() L182-191
- def `test_cogo_off_returns_to_legacy_behavior`() L194-201
- def `test_set_attrs_and_remove`() L204-213
- def `test_render_markers_flags_and_labels`() L276-302
- def `test_parse_style`() L305-311
- def `test_dxf_records_inject_parse_roundtrip`() L314-335
- def `make_win`(model_cls=None) L346-361
- def `test_install_end_to_end_with_fakes`(monkeypatch) L364-403
- def `test_install_reports_missing_hooks_and_survives_garbage`(monkeypatch) L406-417
- const `QT` L273 = NS(Path=QPath, Brush=lambda c: ('brush', c), Color=lambda c: ('color', c), Font=QFont, ...

## `tests/test_cogo_add.py`  (42 linhas)
- class `Ent`() L9-13
  - atributos de classe: `points = field(default_factory=list)`; `layer = '0'`
- class `PrivateAddModel`() L16-24
  - def `__init__`(self) L18-19
  - def `_add`(self, kind, pts, radius=0.0, closed=False) L21-24
- def `test_create_works_when_the_adder_is_private`() L27-32
- def `test_create_reports_candidates_when_no_adder`() L35-42

## `tests/test_cogo_apply_name.py`  (30 linhas)
- def `real_like_module`() L6-16
- def `test_hook_installs_on_a_function_named_apply`() L19-24
- def `test_old_name_still_accepted`() L27-30

## `tests/test_cogo_d2.py`  (453 linhas)
- class `Sig`() L154-164
  - self.* no __init__: `fns`
  - def `__init__`(self) L155-156
  - def `connect`(self, f) L158-159
  - def `disconnect`(self, f) L161-164
- class `Pt`() L167-175
  - def `__init__`(self, x, y) L168-169
  - def `x`(self) L171-172
  - def `y`(self) L174-175
- class `Adapter`() L178-192
  - def `__init__`(self) L179-180
  - def `set_selection`(self, ids) L182-183
  - def `add`(self, i) L185-186
  - def `remove`(self, ids) L188-189
  - def `refresh`(self, ids=None) L191-192
- class `CM`() L195-244
  - self.* no __init__: `cli`, `state`, `zooms`, `viewport`
  - def `__init__`(self, model) L196-208
  - def `start`(self, token) L210-211
  - def `submit`(self, text) L213-223
  - def `on_point`(self, p) L225-226
  - def `push_undo`(self) L228-229
  - def `pop_undo`(self) L231-232
  - def `_confirm_command`(self) L234-235
  - def `cancel`(self, silent=False) L237-238
  - def `_finish`(self, msg=None) L240-244
- def `fresh`(patched=True) L17-22
- def `add`(m, name, x, y, z=0.0, code='', desc='') L25-26
- def `sample`() L29-33
- def `test_rows_filter_sort_and_csv`() L37-55
- def `test_write_csv_excel_bom`(tmp_path) L58-61
- def `test_edit_point_updates_record_and_is_atomic`() L65-82
- def `test_edit_point_respects_locked_layer`() L85-89
- def `test_groups_roundtrip_through_dxf_attrs`() L93-104
- def `legacy_model`() L108-113
- def `test_convert_legacy_from_records_and_from_saved_geometry`() L116-132
- def `test_convert_legacy_unnamed_and_duplicate_names_get_new_names`() L135-144
- def `test_zoom_rect_has_minimum_size`() L147-150
- def `make`(model=None) L247-252
- def `run`(win, text) L255-258
- def `test_cplist_filter_sort_csv_select_zoom`(tmp_path) L261-275
- def `test_cpedit_by_name_number_selection_and_errors`() L278-294
- def `test_cpedit_without_arguments_picks_a_point_and_clears_pick_state`() L297-306
- def `test_cpgroup_flows`() L309-324
- def `test_cpconv_check_convert_and_report`() L327-334
- def `test_cpoint_session_clicks_options_and_typed_coordinates`() L337-358
- def `test_install_idempotent_passthrough_and_space_rules`() L361-372
- def `test_install_survives_broken_window`(capsys) L375-377
- def `ctrl_win`() L381-384
- def `test_controller_filter_sort_edit_select_zoom_group_csv`(tmp_path) L387-406
- def `m_z`(win, eid) L409-410
- def `test_controller_converts_legacy_points`() L413-418
- def `test_ui_module_has_no_undefined_names_and_install_sets_opener`() L421-444
- def `test_patch_files_are_wired`() L447-453

## `tests/test_cogo_extra.py`  (225 linhas)
- class `Ent`() L12-16
  - atributos de classe: `points = field(default_factory=list)`; `layer = '0'`
- class `Model`() L19-31
  - self.* no __init__: `layers`, `add_layer`
  - def `__init__`(self, layers=None, with_add_layer=True) L20-26
  - def `add`(self, kind, pts, radius=0.0, closed=False) L28-31
- class `Drawing`() L78-80
  - self.* no __init__: `stats`
  - def `__init__`(self, stats) L79-80
- class `FakeVP`() L121-132
  - def `__init__`(self) L122-123
  - def `setCacheMode`(self, m) L125-126
  - def `resetCachedContent`(self) L128-129
  - def `apply_theme`(self, theme) L131-132
- class `Sig`() L135-144
  - self.* no __init__: `cb`
  - def `__init__`(self) L136-137
  - def `connect`(self, f) L139-140
  - def `emit`(self, *a) L142-144
- class `FakeItem`() L174-179
  - self.* no __init__: `visible`
  - def `__init__`(self) L175-176
  - def `setVisible`(self, v) L178-179
- class `FakeView`() L182-199
  - self.* no __init__: `vp`
  - def `__init__`(self, vp) L183-184
  - def `width`(self) L186-187
  - def `height`(self) L189-190
  - def `rect`(self) L192-193
  - def `grab`(self) L195-196
  - def `update`(self) L198-199
- def `test_resolve_layer_exact_normalized_created_and_impossible`() L34-40
- def `test_create_uses_the_points_layer_not_the_current_one`() L43-53
- def `test_default_marker_size_is_10`() L56-57
- def `test_parse_dxf_points_only_from_entities_section`() L60-65
- def `test_apply_dxf_points_creates_missing_layer_and_keeps_data`() L68-75
- def `fake_dxf_read`() L83-92
- def `test_patch_dxf_read_creates_cogopoints_and_fixes_stats`() L99-111
- def `test_patch_dxf_read_reports_missing_things`() L114-118
- def `test_patch_viewport_caches_background_and_resets_on_state_or_theme`() L147-157
- def `test_layer_lines_moves_points`() L160-171
- def `test_perf_lines_reports_and_restores_everything`() L202-225
- const `DXF` L95 = '0\nSECTION\n2\nENTITIES\n0\nPOINT\n8\nTOPO_PONTOS\n10\n1.5\n20\n2.5\n30\n3.5\n1001\nVI...

## `tests/test_cogo_names.py`  (55 linhas)
- def `test_sp_class_prefers_underscore_module_and_legacy_record_type`(monkeypatch) L10-27
- def `test_sp_class_scans_loaded_modules_and_falls_back`(monkeypatch) L30-40
- def `test_find_grip_with_underscore_module`(monkeypatch) L43-55

## `tests/test_cogo_osnap.py`  (13 linhas)
- def `test_add_mode_for_every_collection_type`() L6-13

## `tests/test_cogo_props.py`  (19 linhas)
- def `test_cogo_number_and_ortho_rows_in_point_section`() L8-19
- const `PI` L5 = pytest.importorskip('core.propsinfo')

## `tests/test_cogo_tools.py`  (244 linhas)
- class `Item`() L6-11
  - self.* no __init__: `visible`
  - def `__init__`(self) L7-8
  - def `setVisible`(self, v) L10-11
- class `View`() L14-40
  - self.* no __init__: `vp`
  - def `__init__`(self, vp) L15-16
  - def `width`(self) L18-19
  - def `height`(self) L21-22
  - def `rect`(self) L24-25
  - def `grab`(self) L27-30
  - def `update`(self) L32-33
  - def `installEventFilter`(self, f) L35-36
  - def `removeEventFilter`(self, f) L38-40
- class `FakeVP`() L46-86
  - self.* no __init__: `osnap_provider`
  - def `__init__`(self, st, watch, fail=False) L48-52
  - def `viewport`(self) L54-55
  - def `_grid_step`(self, s) L57-58
  - def `_scene_at`(self, p) L60-61
  - def `_constrain`(self, p) L63-64
  - def `mapToScene`(self, r) L66-67
  - def `resetCachedContent`(self) L69-70
  - def `cacheMode`(self) L72-73
  - def `installEventFilter`(self, f) L75-76
  - def `removeEventFilter`(self, f) L78-80
  - def `mousePressEvent`(self, me) L82-83
  - def `mouseReleaseEvent`(self, me) L85-86
- class `FakeEv`() L157-178
  - self.* no __init__: `pos`
  - def `__init__`(self, t, button=None, key=None, obj_pos=(10.0, 20.0)) L158-160
  - def `type`(self) L162-163
  - def `button`(self) L165-166
  - def `key`(self) L168-169
  - def `position`(self) L171-172
  - def `globalPosition`(self) L174-175
  - def `modifiers`(self) L177-178
- class `FakeQ`() L181-189
  - atributos de classe: `key_name = staticmethod(lambda k: k)`; `button_name = staticmethod(lambda b: b)`; `QMouseEvent = staticmethod(lambda t, lp, gp, btn, btns, mods: ('QME', t...`
- def `make_win`(fail=False) L89-100
- def `test_cache_lines_toggle_and_status`() L103-111
- def `test_perf_safe_finds_private_viewport_methods_logs_progressively_and_restores`() L114-123
- def `test_perf_reports_missing_methods_instead_of_crashing`() L126-133
- def `test_perf_safe_survives_a_failing_paint_and_skips_slow_variants`() L136-142
- def `test_pan_logic_follows_autocad`() L145-154
- def `make_pan`() L192-202
- def `test_pan_start_translates_left_drag_into_middle_button_and_exits_like_autocad`() L205-221
- def `test_pan_right_click_and_escape_exit_and_detach_when_command_changes`() L224-235
- def `test_pan_survives_a_failing_synthetic_event`() L238-244
- const `QT` L43 = NS(PointF=lambda x, y: NS(x=lambda: x, y=lambda: y), pump=lambda: None, CACHE_BACKGROUN...

## `tests/test_cogo_view.py`  (176 linhas)
- class `Rect`() L32-46
  - self.* no __init__: `_v`
  - def `__init__`(self, l, t, r, b) L33-34
  - def `left`(self) L36-37
  - def `top`(self) L39-40
  - def `right`(self) L42-43
  - def `bottom`(self) L45-46
- class `P`() L49-54
  - def `__init__`(self, x, y) L50-51
  - def `__sub__`(self, o) L53-54
- class `FakeVP`() L57-86
  - atributos de classe: `MAX_SCALE = 10000.0`
  - def `__init__`(self, scale=1.0, region=(0.0, 0.0, 10.0, 10.0)) L60-61
  - def `viewport`(self) L63-64
  - def `mapToScene`(self, r) L66-67
  - def `transform`(self) L69-70
  - def `_scene_at`(self, p) L72-73
  - def `_to_view`(self, p) L75-76
  - def `translate_pixels`(self, d) L78-79
  - def `scale`(self, a, b) L81-83
  - def `commit_view`(self) L85-86
- def `test_max_scale_depends_on_the_visible_coordinate`() L8-14
- def `test_finish_cm_uses_whatever_name_the_manager_has`() L17-29
- def `mk`(**kw) L89-90
- def `test_patch_view_limits_installs_a_dynamic_property_and_clamps_on_commit`() L93-106
- def `test_patch_view_limits_reports_missing_constant_and_survives_bad_geometry`() L109-120
- def `test_clamp_now_noop_without_helpers`() L123-132
- def `test_view_lines_flags_scrollbar_values_near_32_bits`() L135-147
- def `test_mouse_toggle_logs_and_removes_filter`() L150-176

## `tests/test_cogo_view_missing.py`  (10 linhas)
- def `test_patch_view_limits_without_viewport_is_only_a_warning`() L6-10

## `tests/test_condensar_vitacad.py`  (403 linhas)
- def `make_project`(tmp) L141-156
- def `run`(tmp, *extra) L159-160
- def `read`(tmp, name) L163-164
- def `rows`(tmp) L167-169
- def `cmds`(tmp) L172-174
- def `test_strip_code_keeps_names_and_strings_and_valid_python`() L177-186
- def `test_default_run_real_names_ignores_bak_dxf_oldmaps_and_backups`(tmp_path, capsys) L189-212
- def `test_evidence_excludes_self_aplicar_tests_and_backups`(tmp_path) L215-226
- def `test_evidence_levels_collisions_and_equivalences`(tmp_path) L229-246
- def `test_v21_lists_are_medium_self_not_strong_and_do_not_pollute_targets`(tmp_path) L249-259
- def `test_v21_single_letters_and_dxf_sections_are_ignored`(tmp_path) L262-270
- def `test_v21_sequence_dispatch_and_subs`(tmp_path) L273-283
- def `test_v21_alias_values_are_internal_targets_only`(tmp_path) L286-293
- def `test_shortcuts_with_labels_escape_and_standardkey`(tmp_path) L296-307
- def `test_commands_csv_and_02_comandos_levels`(tmp_path) L310-321
- def `test_exact_mode_and_exact_list`(tmp_path) L324-333
- def `test_parts_split_by_size`(tmp_path) L336-344
- def `test_autocad_table_integrity`() L347-356
- def `test_left_info_unwraps_calls_and_subscripts`() L359-362
- def `test_manifest_and_delta`(tmp_path) L365-379
- def `test_verificar_reports_syntax_errors_and_zip`(tmp_path, capsys) L382-391
- def `test_decode_handles_bom_and_cp1252_and_crlf_and_big_binary_is_hashed_not_read`(tmp_path) L394-403
- const `ROOT` L8 = pathlib.Path(__file__).resolve().parent.parent
- const `spec` L9 = importlib.util.spec_from_file_location('condensar_vitacad', ROOT / 'condensar_vitacad.py')
- const `CV` L10 = importlib.util.module_from_spec(spec)
- const `TOPO` L13 = '"Modelo topografico."\nfrom dataclasses import dataclass\n\n\n@dataclass\nclass Survey...
- const `CMDS` L45 = 'ALIASES = {"LA": "LAYER", "PR": "PROPERTIES"}\nEXT_COMMANDS = {"BLOCKS": "BLOCKS"}\n\n...
- const `TOPO2` L65 = 'T2_ALIASES = {"ST": "STRETCH", "STRETCH": "STRETCH", "FI": "FILLET", "FILLET": "FILLET...
- const `F4` L67 = 'F4_ALIASES = {"T": "TEXT", "TB": "TEXT", "TEXT": "TEXT", "MTEXT": "TEXT", "DAN": "DIMA...
- const `F3` L69 = 'F3_ALIASES = {"DIMSTYLE": "DIMSTYLE", "ESTILOCOTA": "DIMSTYLE"}\n'
- const `LISTUI` L71 = 'LIST_ALIASES = ("LI", "LIST", "LS")\n'
- const `BASEMAP` L73 = 'def run(sub):\n if sub == "LIST":\n return 1\n'
- const `SPACE` L77 = 'ARGCOMMANDS = {"BASEMAP", "OSNAP", "MULT"}\nSELECTCMDS = {"ERASE", "MOVE", "COPY"}\n'
- const `COORD` L80 = 'def f(h):\n if h == "W":\n return 1\n if h in ("N", "S", "E"):\n return 2\n'
- const `DXFREAD` L86 = 'def g(name):\n if name == "HEADER":\n return 1\n'
- const `RTK` L90 = 'SUBS = ("SETUP", "INFO")\n\n\ndef start(token):\n parts = token.split()\n if len(parts...
- const `D2` L100 = 'D2_ALIASES = {"EXPORTIMG": "EXPORT", "SHP": "SHP"}\n'
- const `UI` L102 = 'from PySide6.QtGui import QKeySequence, QShortcut\nfrom PySide6.QtCore import Qt\n\n\n...
- const `SELF` L116 = 'AUTOCAD_KEYS = ["Ctrl+C", "Ctrl+G", "F11"]\ndef x(cmd):\n if cmd == "JOIN":\n return 1\n'
- const `TEST` L121 = 'def test_um():\n assert 1\n\n\nclass TestGrupo:\n def test_dois(self):\n assert 2\n'
- const `EVIL_TEST` L129 = 'def test_x(cmd):\n assert cmd == "JOIN"\n'
- const `APLICAR` L132 = 'def main(name):\n if name == "BREAK":\n return 1\n'
- const `BACKUP_UI` L136 = 'def b(win):\n win.action("Grade", win.g, "Ctrl+G")\n'

## `tests/test_confirm.py`  (68 linhas)
- class `_Ad`() L8-12
  - atributos de classe: `selected = set()`
  - def `add`(self, eid) L11-12
- class `_Cm`() L15-20
  - def `push_undo`(self) L16-17
  - def `pop_undo`(self) L19-20
- class `_VP`() L23-29
  - def `viewport`(self) L28-29
- class `_St`() L32-33
  - atributos de classe: `active_command = None`
- def `mk`() L36-38
- def `test_classify`(t, exp) L46-47  @pytest.mark.parametrize('t,exp', [('continue', 'apply'), ('Continuar', 'apply'), ('sim', 'apply'), ('OK!', 'apply'), ('pode aplicar', 'apply'), ('aplicar', 'apply'), ('confirmo', 'apply'), ('descartar', 'discard'), ('Não', 'discard'), ('cancele isso', 'discard'), ('desenhe um quadrado de 10', None), ('continue o desenho do quadrado de 10 na origem', None), ('', None)])
- def `test_continue_applies_pending_square`() L50-58
- def `test_discard_and_no_pending`() L61-68

## `tests/test_coordparse.py`  (120 linhas)
- def `test_parse_number`(tok, exp) L12-14  @pytest.mark.parametrize('tok,exp', [('7.930.078,62', 7930078.62), ('7,930,078.62', 7930078.62), ('7 930 078,62', 7930078.62), ('7930078.62', 7930078.62), ('7930078,62', 7930078.62), ('510.000,00', 510000.0), ('510.000', 510000.0), ('510,000', 510000.0), ('-23,5475', -23.5475), ('−23.5475', -23.5475), ('0,500', 0.5), ('12,5', 12.5), ('7.930.078', 7930078.0), ('1.2.3', None), ('abc', None), ('', None), ('1,234.567,8', None)])
- def `test_parse_number_distance_not_thousands`() L17-18
- def `_one`(txt, **kw) L21-24
- def `test_utm_formats`(txt) L42-44  @pytest.mark.parametrize('txt', ['marco M-01, de coordenadas N 7.930.078,62 m e E 510.000,00 m, cravado', 'coordenadas E 510.000,00 m e N 7.930.078,62 m', 'E=510000.00 N=7930078.62', 'E: 510.000,00; N: 7.930.078,62', 'Este 510.000,00 m, Norte 7.930.078,62 m', 'N=7,930,078.62 m E=510,000.00 m', 'N 7 930 078,62 E 510 000,00', 'coordenadas 7.930.078,62 m N e 510.000,00 m E', 'coordenadas X 510.000,00 Y 7.930.078,62', 'coordenadas Y 7.930.078,62 X 510.000,00', 'coordenadas UTM (510.000,00; 7.930.078,62)', 'coordenadas planas 7930078,62 ; 510000,00', 'coord. L 510.000,00 m N 7.930.078,62 m'])
- def `test_xy_swapped_by_magnitude_warns`() L47-49
- def `test_no_false_positive`(txt) L58-60  @pytest.mark.parametrize('txt', ["rumo de N 45°30' E e distancia de 12,50 m", 'azimute de 55°56\'24" e distancia de 7,30 m, ate o marco M-02', 'Matricula nº 4.112, de propriedade de Maria, N 12 e E 7', 'area de 30.000,00 m2 e perimetro de 683,09 m'])
- def `test_geo_formats`(txt) L83-90  @pytest.mark.parametrize('txt', GEO_OK)
- def `test_geo_assumed_hemisphere_warns_only_when_missing`() L93-97
- def `test_geo_north_east_positive`() L100-102
- def `test_zone_detection_and_datum`() L105-113
- def `test_multiple_in_one_text_keep_order`() L116-120
- const `GEO_OK` L64 = ['coordenadas geográficas 23°32\'51,00" S e 46°37\'59,88" W', 'latitude 23°32\'51,00" S...

## `tests/test_dim_render.py`  (137 linhas)
- def `mk`(kind='aligned', p1=(0, 0), p2=(20, 0), q=(10, 6), val=20.0) L10-13
- def `style`(**kw) L16-18
- def `kinds`(prims) L21-21
- def `test_unhandled_kinds_return_none`() L24-30
- def `test_aligned_basic_structure_and_text`() L33-44
- def `test_scale_multiplies_sizes`() L47-51
- def `test_terminator_types`(arrow, expect) L56-60  @pytest.mark.parametrize('arrow,expect', [('closed', ['poly', 'poly']), ('open', ['line'] * 4), ('tick', ['line', 'line']), ('dot', ['poly', 'poly']), ('none', [])])
- def `test_terminator_geometry`() L63-72
- def `test_mixed_terminators_each_end`() L75-78
- def `test_short_dimension_puts_arrows_outside_with_stubs`() L81-89
- def `test_suppress_extension_lines`() L92-97
- def `test_text_placement_offsets`() L100-106
- def `test_horizontal_vertical_and_per_origin_direction`() L109-118
- def `test_radius_and_diameter_use_leader_terminator`() L121-130
- def `test_degenerate_inputs_do_not_crash`() L133-137

## `tests/test_dimensor2.py`  (117 linhas)
- def `test_shp_roundtrip`(tmp_path) L11-23
- def `test_rectify_compare_and_fit`() L26-38
- def `test_rectify_divergent`() L41-46
- def `test_spatial_index_and_report`() L49-76
- def `test_onr_and_vistoria`() L79-103
- def `test_model_dim2_croqui_and_undo`() L106-117

## `tests/test_dimstyle_cmd.py`  (154 linhas)
- class `Cli`() L11-13
  - self.* no __init__: `lines`
  - def `__init__`(self) L12-12
  - def `log`(self, s) L13-13
- class `Adapter`() L16-18
  - def `__init__`(self) L17-17
  - def `refresh`(self, ids) L18-18
- class `CM`() L21-29
  - def `__init__`(self, model) L22-24
  - def `push_undo`(self) L26-26
  - def `pop_undo`(self) L27-27
  - def `start`(self, t) L28-28
  - def `cancel`(self, silent=False) L29-29
- def `win`(tmp_path) L33-41  @pytest.fixture
- def `run`(w, text) L44-46
- def `last`(w) L49-49
- def `test_install_idempotent_and_passthrough`(win) L52-57
- def `test_list_show_fields`(win) L60-75
- def `test_new_mod_set_save_and_undo_stack`(win, tmp_path) L78-95
- def `test_copy_rename_delete_reset_diff`(win) L98-117
- def `test_apply_all_and_selection`(win) L120-133
- def `test_export_import_and_errors`(win, tmp_path) L136-154

## `tests/test_dimstyle_ext.py`  (215 linhas)
- def `dim_entities`(n=2, style='') L10-18
- def `test_new_fields_have_defaults_and_old_positional_construction_still_works`() L21-26
- def `test_builtins_include_new_br_styles`() L29-33
- def `test_validate_field_ok`(field, val, exp) L43-44  @pytest.mark.parametrize('field,val,exp', [('text_height', '2,5', 2.5), ('decimals', '3', 3), ('decimals', 2.0, 2), ('arrow_first', ' TICK ', 'tick'), ('text_bold', 'sim', True), ('text_bold', 'nao', False), ('text_color', '#ff0000', '#FF0000'), ('line_color', 'bylayer', 'BYLAYER'), ('decimal_sep', ',', ','), ('thousands_sep', ' ', ' '), ('font', 'Segoe UI', 'Segoe UI'), ('prefix', '~', '~'), ('layer', 'COTAS_2', 'COTAS_2'), ('angle_unit', 'dms', 'dms'), ('text_placement', 'centered', 'centered')])
- def `test_validate_field_rejects`(field, val) L53-55  @pytest.mark.parametrize('field,val', [('text_height', 0), ('text_height', 'abc'), ('text_height', float('nan')), ('text_height', True), ('decimals', 9), ('decimals', 1.5), ('arrow_first', 'seta'), ('text_bold', 'talvez'), ('text_color', 'red'), ('decimal_sep', ';'), ('thousands_sep', 'ab'), ('font', '  '), ('prefix', 'x' * 21), ('layer', 'A:B'), ('layer', ''), ('zero_suppress', 'x'), ('unit_scale', 0), ('scale', 0), ('nope', 1), ('angle_decimals', -1)])
- def `test_validate_name_rejects`(name) L59-61  @pytest.mark.parametrize('name', ['', '  ', 'a' * 41, 'a:b', 'a,b', 'a"b', 'a<b', 'a=b', 'a\tb'])
- def `test_style_from_dict_tolerant`() L64-69
- def `test_new_copy_modify_atomic`() L72-88
- def `test_current_and_get_fallbacks`() L91-97
- def `test_rename_updates_entities_and_current`() L100-111
- def `test_delete_rules`() L114-131
- def `test_reset_builtin_and_usage_and_diff`() L134-144
- def `test_merge_modes`() L147-156
- def `test_format_number`(kw, val, exp) L174-177  @pytest.mark.parametrize('kw,val,exp', [(dict(), 1234.5, '1234.50'), (dict(decimals=3, suffix=' m'), 12.3456, '12.346 m'), (dict(decimal_sep=',', thousands_sep='.', suffix=' m'), 1234567.891, '1.234.567,89 m'), (dict(zero_suppress='trailing', decimals=3), 2.5, '2.5'), (dict(zero_suppress='trailing', decimals=3), 2.0, '2'), (dict(zero_suppress='leading'), 0.5, '.50'), (dict(zero_suppress='both', decimals=3), 0.5, '.5'), (dict(rounding=0.05, decimals=2), 1.23, '1.25'), (dict(rounding=5, decimals=0), 12.0, '10'), (dict(unit_scale=1000, decimals=0, suffix=' mm'), 1.2346, '1235 mm'), (dict(prefix='~', decimals=1), -3.14, '~-3.1'), (dict(decimals=2), -0.001, '0.00'), (dict(decimals=0, thousands_sep=' '), 1500000, '1 500 000')])
- def `test_format_angle`() L180-188
- def `test_apply_to_entity_sets_style_name_and_uses_formatting`() L191-197
- def `test_from_book_keeps_styles_and_new_fields`() L200-206
- def `test_fields_table_consistent_with_dataclass`() L209-215

## `tests/test_dimstyle_mgr.py`  (151 linhas)
- class `Adapter`() L10-12
  - def `__init__`(self) L11-11
  - def `refresh`(self, ids) L12-12
- class `CM`() L15-19
  - def `__init__`(self, model) L16-17
  - def `push_undo`(self) L18-18
  - def `pop_undo`(self) L19-19
- def `mgr`() L23-29  @pytest.fixture
- def `dim`(mgr, style=None, v=10.0) L32-37
- def `test_pending_edits_validate_and_preview_without_touching_book`(mgr) L40-51
- def `test_commit_applies_all_updates_dims_saves_once_undo`(mgr) L54-66
- def `test_commit_without_updating_dims_and_save_error_reported`(mgr) L69-76
- def `test_commit_all_or_nothing_on_failure`(mgr, monkeypatch) L79-94
- def `test_new_copy_rename_delete_reset`(mgr) L97-118
- def `test_set_current_and_options`(mgr) L121-129
- def `test_apply_all_and_selected`(mgr) L132-141
- def `test_import_export_roundtrip`(mgr, tmp_path) L144-151

## `tests/test_dimstyle_model.py`  (24 linhas)
- def `test_model_uses_extended_book_and_snapshot_roundtrip`() L6-16
- def `test_apply_dimstyle_records_style_and_formats`() L19-24

## `tests/test_dimstyle_store.py`  (119 linhas)
- def `book`() L10-11
- def `test_roundtrip_library`(tmp_path) L14-26
- def `test_missing_file_keeps_defaults`(tmp_path) L29-32
- def `test_save_makes_backup_and_is_atomic`(tmp_path) L35-44
- def `test_corrupt_or_invalid_file_is_quarantined`(tmp_path, content) L48-56  @pytest.mark.parametrize('content', ['{nao e json', '[]', '{"styles": 5}', '{"version": 99, "styles": []}'])
- def `test_partially_invalid_entries_are_skipped_with_warnings`(tmp_path) L59-72
- def `test_empty_valid_list_keeps_defaults`(tmp_path) L75-80
- def `test_export_import_modes`(tmp_path) L83-103
- def `test_install_wraps_plain_book_and_loads`(tmp_path) L106-119

## `tests/test_dimstyle_ui.py`  (317 linhas)
- class `_Meta`(type) L37-38
  - def `__getattr__`(cls, name) L38-38
- class `_Any`() L41-53
  - atributos de classe: `__ror__ = __or__`
  - def `__init__`(self, *a, **k) L42-42
  - def `__getattr__`(self, name) L43-43
  - def `__call__`(self, *a, **k) L44-44
  - def `__iter__`(self) L45-45
  - def `__bool__`(self) L46-46
  - def `__or__`(self, o) L47-47
  - def `reject`(self) L49-49
  - def `__ge__`(self, o) L50-50
  - def `__le__`(self, o) L51-51
  - def `__gt__`(self, o) L52-52
  - def `__lt__`(self, o) L53-53
- class `Cli`() L77-79
  - self.* no __init__: `lines`
  - def `__init__`(self) L78-78
  - def `log`(self, s) L79-79
- class `Scene`() L82-86
  - self.* no __init__: `calls`
  - def `__init__`(self) L83-83
  - def `addLine`(self, *a) L84-84
  - def `addPath`(self, *a) L85-85
  - def `addSimpleText`(self, text, font) L86-86
- class `TextItem`() L89-92
  - def `boundingRect`(self) L90-90
  - def `setTransform`(self, t) L91-91
  - def `setBrush`(self, b) L92-92
- class `Adapter`() L95-102
  - self.* no __init__: `refreshed`, `_build_one`
  - def `__init__`(self) L96-99
  - def `_path`(self, pts, close) L101-101
  - def `refresh`(self, ids) L102-102
- class `CM`() L105-111
  - def `__init__`(self, model) L106-107
  - def `push_undo`(self) L108-108
  - def `pop_undo`(self) L109-109
  - def `start`(self, t) L110-110
  - def `cancel`(self, silent=False) L111-111
- class `Menu`() L114-121
  - self.* no __init__: `items`
  - def `__init__`(self) L115-115
  - def `addSeparator`(self) L116-116
  - def `addAction`(self, label) L117-121
- def `test_ast_no_undefined_names`() L18-34
- def `_stub`(name) L56-64
- def `ui`(monkeypatch) L68-74  @pytest.fixture
- def `make_win`(menu=True) L124-133
- def `test_install_needs_phase_5a`(ui, capsys) L136-141
- def `test_install_menu_commands_and_idempotent`(ui, monkeypatch) L144-166
- def `test_install_without_dimension_menu_still_works`(ui, monkeypatch) L169-173
- def `test_new_dimensions_get_current_style_when_enabled`(ui, monkeypatch) L176-191
- def `test_render_hook_uses_styled_primitives_only_for_styled_dims`(ui, monkeypatch) L194-223
- def `test_draw_styled_creates_items_for_each_primitive_kind`(ui) L226-237
- def `test_dialog_builds_edits_and_saves`(ui, monkeypatch) L240-258
- def `test_dialog_actions`(ui, monkeypatch) L261-308
- def `test_open_dialog_never_raises`(ui, monkeypatch) L311-317
- const `HERE` L14 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
- const `SRC` L15 = os.path.join(HERE, 'ui', 'dimstyle_ui.py')

## `tests/test_display.py`  (57 linhas)
- def `test_auto_profile_by_resolution`() L12-21
- def `test_font_does_not_shrink_like_layout`() L24-26
- def `test_json_roundtrip_and_bad_input`() L29-36
- def `test_screen_key`() L39-40
- def `test_scale_qss_keeps_font_and_thin_borders`() L43-49
- def `test_real_template_scales_and_stays_valid`() L52-57
- const `_SRC` L8 = open(os.path.join(os.path.dirname(__file__), '..', 'ui', 'style.py'), encoding='utf-8')...
- const `TEMPLATE` L9 = re.search('TEMPLATE = """(.*?)"""', _SRC, re.S).group(1)

## `tests/test_entity_table.py`  (131 linhas)
- class `_Ad`() L11-16
  - self.* no __init__: `selected`
  - def `__init__`(self) L12-13
  - def `add`(self, eid) L15-16
- class `_Cm`() L19-24
  - def `push_undo`(self) L20-21
  - def `pop_undo`(self) L23-24
- class `_VP`() L27-33
  - def `viewport`(self) L32-33
- class `_St`() L36-37
  - atributos de classe: `active_command = None`
- def `mk`() L40-47
- def `test_route_table_examples`() L50-59
- def `test_table_goes_beside_the_drawing_not_on_top_of_it`() L62-72
- def `test_tables_do_not_list_themselves_and_condensed_style`() L75-83
- def `test_origin_in_text_moves_pending_before_applying`() L86-93
- def `test_redraw_without_pending_repeats_last_request_at_origin`() L96-102
- def `test_filters_short_uid_and_errors`() L105-112
- def `test_redraw_without_pending_repeats_last_request`() L115-122
- def `test_classify`(t, exp) L130-131  @pytest.mark.parametrize('t,exp', [('continue desenhe na tela', 'redraw'), ('desenhe isso', 'apply'), ('desenhe', 'redraw'), ('agora desenhe no desenho', 'redraw'), ('continue', 'apply'), ('continue desenhe na tela na origem de coordenada 1000,1000', 'redraw'), ('desenhe um quadrado de 10 na origem 5,5', None), ('desenhe um quadrado de 10', None), ('nao', 'discard')])

## `tests/test_entrega123.py`  (153 linhas)
- def `fresh`() L9-12
- def `P`(*pairs) L15-19
- def `dxf`(entities, blocks=(), layers=()) L22-35
- def `line`(x1, y1, x2, y2, layer='0') L38-39
- def `test_blank_model_keeps_identity_and_clears`() L42-48
- def `test_fingerprint_and_bounds`() L51-63
- def `test_utm_import_layers_and_extent`() L66-81
- def `test_bulge`() L84-89
- def `test_insert_nested`() L92-99
- def `test_dimension_mtext_arc_unknown`() L102-111
- def `test_old_polyline_and_errors`() L114-122
- def `test_roundtrip_with_existing_writer`(tmp_path) L125-131
- def `test_plot_layout`() L134-145
- def `test_print_colors`() L148-153

## `tests/test_examples_ext.py`  (39 linhas)
- def `test_startup_and_examples_load`(tmp_path) L8-14
- def `test_lm_and_somalin_and_rcentro`(tmp_path) L17-39
- const `EX` L5 = pathlib.Path(__file__).resolve().parent.parent / 'extensions'

## `tests/test_extensions.py`  (264 linhas)
- class `FakeCli`() L11-18
  - atributos de classe: `prompt = log`
  - self.* no __init__: `lines`
  - def `__init__`(self) L12-13
  - def `log`(self, m) L15-16
- class `FakeEnt`() L21-24
  - def `__init__`(self, i, kind, pts, layer, r=0.0, closed=False, text='', h=0.0) L22-24
- class `FakeModel`() L27-63
  - def `__init__`(self) L28-29
  - def `_add`(self, kind, pts, **k) L31-34
  - def `line`(self, a, b) L36-37
  - def `circle`(self, c, r) L39-40
  - def `polyline`(self, pts, closed=False) L42-43
  - def `rect`(self, a, b) L45-46
  - def `text`(self, pos, s, h=5.0, rot=0.0) L48-49
  - def `add_layer`(self, n) L51-52
  - def `erase`(self, ids) L54-56
  - def `pick`(self, p, tol) L58-63
- class `FakeManager`() L66-77
  - def `__init__`(self) L67-68
  - def `begin_macro`(self, n) L70-71
  - def `end_macro`(self) L73-74
  - def `start`(self, n) L76-77
- def `make`(tmp_path, builtin=('LINE', 'ZOOM')) L80-85
- def `write`(path, code) L88-92
- def `test_load_run_with_points_and_layer`(tmp_path) L112-129
- def `test_relative_and_polar_points`(tmp_path) L132-139
- def `test_cancel_and_invalid_input`(tmp_path) L142-150
- def `test_input_kinds_keyword_real_string_select`(tmp_path) L153-182
- def `test_builtin_conflict_and_bad_extension`(tmp_path) L185-197
- def `test_runtime_error_does_not_crash`(tmp_path) L200-216
- def `test_startup_autoload_unload_reload`(tmp_path) L219-230
- def `test_api_helpers_and_vars`(tmp_path) L233-251
- def `test_deferred_native_command`(tmp_path) L254-264
- const `EXT` L95 = '\ndef register(ext):\n @ext.command("LINHA2", alias="L2")\n def linha2(api):\n # Desen...

## `tests/test_fase3.py`  (194 linhas)
- def `test_clothoid_point_and_theta`() L13-18
- def `test_spiral_elements_and_stations`() L21-29
- def `test_scs_geometry_closure`() L32-39
- def `test_superelev_and_widening`() L42-50
- def `test_intersection_and_turn`() L53-65
- def `test_sdr33_and_gts7_and_nikon`() L68-81
- def `test_landxml_roundtrip_and_jobxml`() L84-94
- def `test_observation_reduction`() L97-103
- def `test_serial_simulator`() L106-113
- def `test_tiles_math_and_cache`(tmp_path) L116-128
- def `test_sigef_queue_offline`(tmp_path) L131-143
- def `test_dimstyle_and_smoothing`() L146-157
- def `test_dxf2000_roundtrip`(tmp_path) L160-181
- def `test_model_fase3_undo_compat`() L184-194

## `tests/test_fase4.py`  (165 linhas)
- def `test_pattern_lines_and_islands`() L12-25
- def `test_angular_and_ordinate`() L28-36
- def `test_continue_and_baseline`() L39-46
- def `test_paperspace_viewport_scale`() L49-61
- def `test_pointcloud_xyz_and_decimate`() L64-75
- def `test_las_invalid`(tmp_path) L78-82
- def `test_mtext_and_table`() L85-92
- def `test_named_history_and_macro`() L95-109
- def `test_model_fase4_hatch_assoc_and_undo`() L112-130
- def `test_model_fase4_table_cloud_layout`() L133-142
- def `test_dxf_native_roundtrip`(tmp_path) L145-165

## `tests/test_gpkg.py`  (284 linhas)
- def `test_pack_unpack_roundtrip`(geom) L25-32  @pytest.mark.parametrize('geom', [{'type': 'Point', 'coordinates': (1.5, -2.5)}, {'type': 'Point', 'coordinates': (1.0, 2.0, 3.0)}, {'type': 'LineString', 'coordinates': [(0.0, 0.0), (1.0, 1.0), (2.0, 0.0)]}, {'type': 'LineString', 'coordinates': [(0.0, 0.0, 1.0), (1.0, 1.0, 2.0)]}, POLY, {'type': 'Polygon', 'coordinates': [RING, [(2.0, 2.0), (4.0, 2.0), (4.0, 4.0), (2.0, 2.0)]]}, {'type': 'MultiPoint', 'coordinates': [(0.0, 0.0), (5.0, 5.0)]}, {'type': 'MultiLineString', 'coordinates': [[(0.0, 0.0), (1.0, 1.0)], [(5.0, 5.0), (6.0, 7.0)]]}, {'type': 'MultiPolygon', 'coordinates': [[RING], [[(20.0, 20.0), (30.0, 20.0), (30.0, 30.0), (20.0, 20.0)]]]}])
- def `test_header_layout_and_envelope`() L35-43
- def `test_empty_geometry`() L46-49
- def `test_big_endian_wkb_is_read`() L52-56
- def `test_invalid_geometries_rejected`(geom) L67-69  @pytest.mark.parametrize('geom', [{'type': 'Point', 'coordinates': ()}, {'type': 'Point', 'coordinates': (1.0, float('nan'))}, {'type': 'Point', 'coordinates': (1.0,)}, {'type': 'Point', 'coordinates': (True, 1.0)}, {'type': 'LineString', 'coordinates': [(0.0, 0.0)]}, {'type': 'Polygon', 'coordinates': [[(0, 0), (1, 0), (1, 1)]]}, {'type': 'Polygon', 'coordinates': [[(0, 0), (1, 0), (1, 1), (0, 1)]]}, {'type': 'LineString', 'coordinates': [(0, 0), (1, 1, 5)]}, {'type': 'Circle', 'coordinates': (0, 0)}, {'type': 'MultiLineString', 'coordinates': [[(0, 0)]]}])
- def `test_bad_blobs`() L72-77
- def `gp`(tmp_path) L82-85  @pytest.fixture
- def `test_create_standard_structure`(tmp_path) L88-102
- def `test_open_rejects_non_gpkg`(tmp_path) L105-116
- def `test_layer_creation_rules`(gp) L119-138
- def `test_feature_crud_and_extent`(gp) L141-162
- def `test_type_and_dimension_enforced`(gp) L165-183
- def `test_transaction_all_or_nothing`(gp) L186-202
- def `test_readonly_and_reopen`(tmp_path) L205-216
- def `test_check_detects_problems`(tmp_path) L219-232
- def `test_gdal_reads_our_file`(tmp_path) L241-259
- def `test_we_read_and_edit_gdal_file_with_spatial_index`(tmp_path) L262-284
- const `RING` L9 = [(0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0), (0.0, 0.0)]
- const `POLY` L10 = {'type': 'Polygon', 'coordinates': [RING]}
- const `gpd` L236 = pytest.importorskip('geopandas')
- const `shapely` L237 = pytest.importorskip('shapely')

## `tests/test_gpkg_blocks.py`  (158 linhas)
- def `mk`() L10-13
- def `make_blocks`(m) L16-25
- def `gp`(tmp_path) L29-32  @pytest.fixture
- def `feats`(gp, t) L35-36
- def `geom_of`(m, e) L39-40
- def `test_export_inserts_as_points_with_block_definitions`(gp) L43-57
- def `test_export_only_nested_use_still_exports_dependency`(gp) L60-65
- def `test_roundtrip_into_empty_model_recreates_blocks_and_inserts`(gp) L68-91
- def `test_merge_updates_insert_by_uid_and_unchanged_detection`(gp) L94-107
- def `test_existing_block_with_different_definition_is_kept_with_warning`(gp) L110-121
- def `test_unknown_block_and_model_without_blocks_are_skipped`(gp) L124-138
- def `test_replace_when_uid_kind_changes_and_bad_props`(gp) L141-158

## `tests/test_gpkg_bridge.py`  (328 linhas)
- def `mkmodel`(stamp=True) L10-14
- def `draw`(m) L17-25
- def `gp`(tmp_path) L29-32  @pytest.fixture
- def `feats`(gp, t) L35-36
- def `by_uid`(gp, t) L39-40
- def `test_export_mapping_geometry_attrs_and_uid`(gp) L44-70
- def `test_export_assigns_uids_when_missing_and_dedupes_copies`(gp) L73-81
- def `test_losses_reported_and_degenerate_entities`(gp) L84-100
- def `test_survey_points_exported_as_points_not_markers`(gp) L103-113
- def `test_reexport_updates_by_uid_without_duplicates`(gp) L116-128
- def `test_entity_moving_between_layers_and_sync`(gp) L131-148
- def `test_export_is_all_or_nothing`(gp, monkeypatch) L151-171
- def `test_missing_std_layers_are_created`(tmp_path) L174-180
- def `snapshot_model`(m) L184-189
- def `test_roundtrip_export_import_into_empty_model`(gp) L192-214
- def `test_import_merge_updates_by_uid_and_detects_changes`(gp) L217-237
- def `test_import_new_feature_added_in_qgis_and_foreign_layers`(gp) L240-262
- def `test_import_append_creates_copies_with_new_uids`(gp) L265-276
- def `test_import_kind_change_replaces_entity_and_duplicate_uids_in_file`(gp) L279-294
- def `test_import_survey_point_update_and_name_collision`(gp) L297-312
- def `test_gdal_reads_exported_file`(gp) L315-328

## `tests/test_gpkg_bridge_cmd.py`  (142 linhas)
- class `Cli`() L10-12
  - self.* no __init__: `lines`
  - def `__init__`(self) L11-11
  - def `log`(self, s) L12-12
- class `Adapter`() L15-19
  - def `__init__`(self) L16-16
  - def `add`(self, i) L17-17
  - def `remove`(self, ids) L18-18
  - def `refresh`(self, ids=None) L19-19
- class `CM`() L22-28
  - def `__init__`(self) L23-24
  - def `start`(self, t) L25-25
  - def `cancel`(self, silent=False) L26-26
  - def `push_undo`(self) L27-27
  - def `pop_undo`(self) L28-28
- def `win`(tmp_path, monkeypatch) L32-38  @pytest.fixture
- def `run`(w, text) L41-42
- def `txt`(w) L45-45
- def `draw`(w) L48-54
- def `test_install_idempotent_and_passthrough`(win) L57-63
- def `test_export_creates_file_and_reports`(win, tmp_path) L66-81
- def `test_export_errors`(win, tmp_path) L84-96
- def `test_sync_flag_and_no_epsg`(win, tmp_path) L99-106
- def `test_previa_changes_nothing_and_import_applies_with_undo`(win, tmp_path) L109-127
- def `test_import_failure_pops_undo_and_missing_file`(win, tmp_path, monkeypatch) L130-142

## `tests/test_gpkg_cmd.py`  (111 linhas)
- class `Cli`() L9-11
  - self.* no __init__: `lines`
  - def `__init__`(self) L10-10
  - def `log`(self, s) L11-11
- class `CM`() L14-17
  - def `__init__`(self) L15-15
  - def `start`(self, t) L16-16
  - def `cancel`(self, silent=False) L17-17
- def `win`(tmp_path, monkeypatch) L21-25  @pytest.fixture
- def `run`(w, text) L28-30
- def `txt`(w) L33-33
- def `test_install_idempotent_and_passthrough`(win) L36-44
- def `test_new_info_check_flow`(win, tmp_path) L47-65
- def `test_new_without_epsg_and_errors`(win, tmp_path) L68-84
- def `test_quoted_path_with_spaces`(win, tmp_path) L87-92
- def `test_check_reports_problems_and_crs_command`(win, tmp_path) L95-111

## `tests/test_gpkg_crs.py`  (45 linhas)
- def `test_special_and_geographic`() L6-11
- def `test_utm_definitions`(code, name, cm, fn) L19-23  @pytest.mark.parametrize('code,name,cm,fn', [(31978, 'SIRGAS 2000 / UTM zone 18S', -75, 10000000), (31983, 'SIRGAS 2000 / UTM zone 23S', -45, 10000000), (31985, 'SIRGAS 2000 / UTM zone 25S', -33, 10000000), (29193, 'SAD69 / UTM zone 23S', -45, 10000000), (32723, 'WGS 84 / UTM zone 23S', -45, 10000000), (32633, 'WGS 84 / UTM zone 33N', 15, 0)])
- def `test_unknown_and_custom`() L26-40
- def `test_supported_list_has_brazil_sets`() L43-45

## `tests/test_gpkg_generic.py`  (280 linhas)
- class `_Cli`() L201-206
  - self.* no __init__: `out`
  - def `__init__`(self) L202-203
  - def `log`(self, s) L205-206
- class `_Adapter`() L209-213
  - atributos de classe: `synced = 0`
  - def `sync`(self) L212-213
- class `_CM`() L216-227
  - def `__init__`(self) L217-218
  - def `start`(self, token) L220-221
  - def `cancel`(self, silent=False) L223-224
  - def `push_undo`(self) L226-227
- class `_Win`() L230-232
  - def `__init__`(self, model) L231-232
- def `pt`(x, y) L7-8
- def `gp`(tmp_path) L12-22  @pytest.fixture
- def `plan`(model, gp, table='obra__vc_vertices', opts=None) L25-26
- def `test_guess_mapping_accents_and_attrs`() L29-35
- def `test_layers_listing_and_lines`(gp) L38-44
- def `test_import_points_with_attrs_then_idempotent_and_update`(gp) L47-66
- def `test_modes_prefix_and_duplicates`(gp) L69-85
- def `test_auto_names_and_explicit_mapping`(gp) L88-94
- def `test_bad_values_warn_and_skip_geometry_less`(gp) L97-102
- def `test_options_parsing_and_errors`(gp) L105-114
- def `test_lines_and_polygons_import_reimport_update`(tmp_path) L117-145
- def `test_explode_geometry_multi_and_z`() L148-156
- def `test_snapshot_keeps_attrs_for_undo`(gp) L159-165
- def `test_export_points_roundtrip_and_update`(gp) L168-186
- def `test_export_errors`(gp) L189-198
- def `test_command_wrapper_end_to_end`(gp, tmp_path, monkeypatch) L235-268
- def `test_command_without_topo_model_is_clear`(gp, tmp_path, monkeypatch) L271-280

## `tests/test_legal.py`  (232 linhas)
- def `test_num_and_angle`() L16-22
- def `test_rumo_roundtrip`() L25-30
- def `test_restitute_closed_square_by_azimuth`() L33-42
- def `test_restitute_internal_angles_ccw`() L45-52
- def `test_restitute_deflection_and_closure_error`() L55-61
- def `test_curve_geometry_quarter`() L64-72
- def `test_memoparse_full_text`() L75-92
- def `test_memoparse_rumo_and_deflection`() L95-100
- def `test_topology_overlap_and_gaps`() L103-115
- def `test_topology_concave_grid`() L118-122
- def `test_subdivision_ok_and_divergent`() L125-133
- def `test_geodesy_roundtrip_and_zone`() L136-146
- def `test_sgl_roundtrip`() L149-157
- def `test_trig_leveling_and_stakeout`() L160-167
- def `test_framed_traverse_and_transito`() L170-177
- def `test_registry_and_model_legal`(tmp_path) L180-196
- def `test_io_ods_kml_docx_rtf`(tmp_path) L199-220
- def `test_reports`() L223-232
- const `D` L13 = chr(176)

## `tests/test_list.py`  (125 linhas)
- class `_Ad`() L11-16
  - self.* no __init__: `selected`
  - def `__init__`(self) L12-13
  - def `add`(self, eid) L15-16
- class `_Cm`() L19-24
  - def `push_undo`(self) L20-21
  - def `pop_undo`(self) L23-24
- class `_VP`() L27-33
  - def `viewport`(self) L32-33
- class `_St`() L36-37
  - atributos de classe: `active_command = None`
- def `mk`() L40-49
- def `test_entity_data_values`() L52-66
- def `test_format_entity_autocad_style`() L69-75
- def `test_select_and_summary_and_kinds`() L78-87
- def `test_route_text_pt_br`() L90-96
- def `test_tool_registered_and_consistent`() L99-104
- def `test_assistant_lists_circle_centers`() L107-116
- def `test_assistant_selection_only`() L119-125

## `tests/test_live_basemap.py`  (181 linhas)
- def `cfg`(tmp_path) L17-20  @pytest.fixture
- def `test_choose_zoom_monotonic_and_clamped`() L23-27
- def `test_choose_zoom_pixel_scale_matches_tile_resolution`() L30-33
- def `test_plan_view_covers_center_and_respects_cap`() L36-44
- def `test_plan_view_rejects_far_from_zone_and_invalid`() L47-51
- def `test_ancestor_geometry`() L54-59
- def `test_tile_cells_affine_accuracy`(z, tol) L63-81  @pytest.mark.parametrize('z,tol', [(18, 0.01), (16, 0.03), (14, 0.2), (12, 1.0), (8, 25.0)])
- def `test_tile_cells_offset_and_datum_shift`() L84-89
- def `_png`() L92-97
- def `test_map_requirements_and_enable`(cfg) L100-114
- def `test_fetcher_blocked_without_permission`(cfg) L117-120
- def `test_fetcher_downloads_caches_and_reports`(cfg) L123-138
- def `test_fetcher_rejects_non_image_and_backs_off`(cfg) L141-155
- def `test_fetcher_replaces_queue_and_stop`(cfg) L158-172
- def `test_fetcher_restricted_needs_license`(cfg) L175-181

## `tests/test_live_basemap_ui.py`  (268 linhas)
- class `_Meta`(type) L39-41
  - def `__getattr__`(cls, name) L40-41
- class `_Any`() L44-58
  - def `__init__`(self, *a, **k) L45-46
  - def `__getattr__`(self, name) L48-49
  - def `__call__`(self, *a, **k) L51-52
  - def `__iter__`(self) L54-55
  - def `__bool__`(self) L57-58
- class `Cli`() L85-90
  - self.* no __init__: `lines`
  - def `__init__`(self) L86-87
  - def `log`(self, s) L89-90
- class `Rect`() L93-101
  - self.* no __init__: `v`
  - def `__init__`(self, x0, y0, x1, y1) L94-95
  - def `left`(self) L97-97
  - def `top`(self) L98-98
  - def `right`(self) L99-99
  - def `bottom`(self) L100-100
  - def `boundingRect`(self) L101-101
- class `VP`() L104-110
  - def `__init__`(self, h=600) L105-106
  - def `rect`(self) L108-108
  - def `height`(self) L109-109
  - def `update`(self) L110-110
- class `View`() L113-118
  - def `__init__`(self, vis, scale=2.0) L114-115
  - def `mapToScene`(self, r) L117-117
  - def `viewport`(self) L118-118
- class `Painter`() L121-128
  - self.* no __init__: `calls`
  - def `__init__`(self) L122-123
  - def `__getattr__`(self, name) L125-128
- class `Win`() L131-133
  - def `__init__`(self, cfg, vis) L132-133
- class `Box`() L194-203
  - atributos de classe: `answer = True`
  - def `question`(cls, *a, **k) L202-203  @classmethod
- def `test_ast_no_undefined_names`() L20-36
- def `_stub_module`(name) L61-69
- def `lm_mod`(monkeypatch, tmp_path) L73-82  @pytest.fixture
- def `_tiles_png`() L136-137
- def `_setup`(lm_mod, allow=False) L140-148
- def `test_paint_draws_cached_tiles_and_requests_missing`(lm_mod) L151-166
- def `test_paint_uses_ancestor_while_child_missing`(lm_mod) L169-178
- def `test_paint_disabled_or_out_of_zone_draws_nothing`(lm_mod) L181-191
- def `test_set_enabled_confirms_network_and_license`(lm_mod) L206-219
- def `test_enable_without_prompt_when_already_allowed`(lm_mod) L222-229
- def `test_commands`(lm_mod) L232-253
- def `test_install_wraps_commands_and_sets_hook`(lm_mod) L256-268
- const `HERE` L16 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
- const `SRC` L17 = os.path.join(HERE, 'ui', 'live_basemap_ui.py')

## `tests/test_live_hook.py`  (21 linhas)
- def `test_draw_background_hook_after_fill_and_guarded`() L8-14
- def `test_main_installs_live_map`() L17-21
- const `HERE` L5 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

## `tests/test_memoparse_br.py`  (105 linhas)
- def `test_real_excerpt_start_and_elements`() L20-30
- def `_ring`(n=40, r=60.0, e0=510000.0, n0=7930000.0) L33-35
- def `_fmt_br`(v) L38-40
- def `_memo`(pts, style='BR') L43-57
- def `test_full_ring_closes_and_matches_declared`() L60-71
- def `test_declared_divergence_warns`() L74-77
- def `test_start_geographic_converted_with_warning`() L80-86
- def `test_no_start_warns`() L89-91
- def `test_legacy_e_first_still_works`() L94-97
- def `test_coord_only_elements_still_work`() L100-105
- const `REAL` L10 = 'Inicia-se a descrição deste perímetro no marco M-01, de coordenadas N 7.930.078,62 m e...

## `tests/test_mundo_utm.py`  (67 linhas)
- def `_src`(rel) L13-14
- def `_contains`(r, x0, y0, x1, y1) L17-18
- def `test_world_constants_cover_mercator_square_with_margin`() L21-24
- def `test_utm_extremes_of_every_zone_fit`() L27-34
- def `test_antimeridian_alaska_to_russia_span`() L37-41
- def `test_min_scale_allows_whole_planet_in_1000px`() L44-46
- def `test_initial_scene_covers_planet`() L49-53
- def `test_property_spin_accepts_utm_coordinates`() L56-61
- def `test_zoom_window_recenters_scene`() L64-67
- const `HERE` L9 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
- const `MERC` L10 = 20037508.342789244

## `tests/test_osnap_ext.py`  (154 linhas)
- def `best`(m, modes, p, R=3.0, base=None) L13-14
- def `test_geometry_helpers`() L17-34
- def `test_basic_modes_as_before`() L37-46
- def `test_intersection_line_line_and_priority`() L49-55
- def `test_intersection_polyline_and_no_false_vertex_hit`() L58-64
- def `test_intersection_line_circle_and_circle_circle`() L67-77
- def `test_nearest_and_perpendicular_tangent`() L80-96
- def `test_node_survey_points_and_insertion`() L99-113
- def `test_hidden_layers_and_hatch_text_ignored_for_geometric_modes`() L116-128
- def `test_time_budget_degrades_gracefully`() L131-137
- def `test_provider_wrapper`() L140-154
- const `ALL` L10 = ('endpoint', 'midpoint', 'center', 'node', 'quadrant', 'intersection', 'insertion', 'pe...

## `tests/test_osnap_ops.py`  (50 linhas)
- def `test_bits_roundtrip_autocad_values`() L6-15
- def `test_normalize_orders_and_filters`() L18-20
- def `test_parse_words`(words, exp) L30-31  @pytest.mark.parametrize('words,exp', [(['END', 'mid'], ('endpoint', 'midpoint')), (['intersecao', 'Perpendicular'], ('intersection', 'perpendicular')), (['all'], O.KEYS), (['TODOS'], O.KEYS), (['none'], ()), (['padrao'], O.DEFAULT), (['ALL', 'NONE', 'END'], ('endpoint',)), (['topografia'], O.normalize(O.PRESETS['topografia'])), (['Ponto final', 'tan'], ('endpoint', 'tangent'))])
- def `test_parse_words_invalid`() L34-36
- def `test_describe_and_persistence`() L39-44
- def `test_every_mode_has_label_and_base_flag`() L47-50

## `tests/test_osnap_ui.py`  (251 linhas)
- class `_Meta`(type) L36-38
  - def `__getattr__`(cls, name) L37-38
- class `_Any`() L41-60
  - atributos de classe: `__ror__ = __or__`
  - def `__init__`(self, *a, **k) L42-43
  - def `__getattr__`(self, name) L45-46
  - def `__call__`(self, *a, **k) L48-49
  - def `__iter__`(self) L51-52
  - def `__bool__`(self) L54-55
  - def `__or__`(self, o) L57-58
- class `Sig`() L84-87
  - self.* no __init__: `fns`, `connect`
  - def `__init__`(self) L85-87
- class `State`() L90-92
  - def `__init__`(self) L91-92
- class `Cli`() L95-100
  - self.* no __init__: `lines`
  - def `__init__`(self) L96-97
  - def `log`(self, s) L99-100
- class `Store`() L103-111
  - self.* no __init__: `d`
  - def `__init__`(self, d=None) L104-105
  - def `get`(self, k, default=None) L107-108
  - def `set`(self, k, v) L110-111
- class `FAct`() L114-121
  - self.* no __init__: `triggered`
  - def `__init__`(self, label) L115-117
  - def `setCheckable`(self, v) L119-119
  - def `setChecked`(self, v) L120-120
  - def `setToolTip`(self, t) L121-121
- class `FMenu`() L124-134
  - self.* no __init__: `items`
  - def `__init__`(self) L125-125
  - def `clear`(self) L126-126
  - def `addSeparator`(self) L127-127
  - def `addAction`(self, label) L129-132
  - def `acts`(self) L134-134
- def `test_ast_no_undefined_names`() L17-33
- def `_stub_module`(name) L63-71
- def `ui`(monkeypatch) L75-81  @pytest.fixture
- def `make`(ui, store=None) L137-139
- def `test_load_defaults_and_saved`(ui) L142-148
- def `test_set_modes_toggle_and_persist`(ui) L151-164
- def `test_menu_reflects_state_and_triggers`(ui) L167-184
- def `test_osmode_and_osnap_commands`(ui) L187-200
- def `test_hit_arrow_zone`(ui) L203-206
- def `test_arrow_filter_opens_menu_only_on_arrow`(ui, monkeypatch) L209-222
- def `test_install_wires_provider_button_menu_and_commands`(ui, monkeypatch) L225-251
- const `HERE` L13 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
- const `SRC` L14 = os.path.join(HERE, 'ui', 'osnap_ui.py')

## `tests/test_paperspace.py`  (89 linhas)
- def `mk`() L9-12
- def `test_scale_and_rect_units`() L15-25
- def `test_fit_and_capture_standard_scale`() L28-37
- def `test_layout_crud_and_order`() L40-53
- def `test_json_roundtrip`(tmp_path) L56-71
- def `test_undo_snapshot_keeps_layouts`() L74-80
- def `test_frame_without_viewports_and_report`() L83-89

## `tests/test_patch_prompt_basemaps_pdf.py`  (60 linhas)
- def `test_draw_requests_not_listing`(txt) L15-16  @pytest.mark.parametrize('txt', ['desenhe um circulo de raio 5 em 10,20', 'crie um circulo de raio 5', 'desenhe um quadrado de 10 na origem', 'trace uma linha de 0,0 a 10,10'])
- def `test_list_requests_still_route`(txt, kind) L22-24  @pytest.mark.parametrize('txt,kind', [('conte quantos circulos tem na tela e a coordenada do centro de cada um', 'circle'), ('liste os circulos com coordenadas', 'circle'), ('quais as coordenadas do centro de cada circulo', 'circle')])
- def `test_enum_choices_in_examples`() L27-36
- def `test_pdf_code_uses_print_fallback`() L39-45
- def `test_print_fallback_logic`(attrs) L49-60  @pytest.mark.parametrize('attrs', [('print_',), ('print',)])
- const `HERE` L10 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

## `tests/test_pedit_cmd.py`  (455 linhas)
- class `Pt`() L11-16
  - def `__init__`(self, x, y) L12-12
  - def `x`(self) L13-13
  - def `y`(self) L14-14
  - def `__eq__`(self, o) L15-15
  - def `__hash__`(self) L16-16
- class `Sig`() L19-28
  - self.* no __init__: `fns`
  - def `__init__`(self) L20-20
  - def `connect`(self, f) L21-21
  - def `disconnect`(self, f) L22-25
  - def `emit`(self, *a) L26-28
- class `Cli`() L31-34
  - def `__init__`(self) L32-32
  - def `log`(self, s) L33-33
  - def `prompt`(self, s) L34-34
- class `Adapter`() L37-42
  - def `__init__`(self) L38-38
  - def `set_selection`(self, ids) L39-39
  - def `refresh`(self, ids) L40-40
  - def `remove`(self, ids) L41-41
  - def `sync`(self) L42-42
- class `State`() L45-48
  - def `__init__`(self) L46-46
  - def `begin_command`(self, n) L47-47
  - def `end_command`(self) L48-48
- class `CM`() L51-131
  - self.* no __init__: `viewport`
  - def `__init__`(self) L54-64
  - def `repeat_last`(self) L66-66
  - def `confirm`(self) L68-69
  - def `_push_undo`(self) L71-71
  - def `undo`(self) L73-78
  - def `start`(self, token) L80-89
  - def `_finish`(self, msg=None) L91-95
  - def `cancel`(self, silent=False) L97-97
  - def `submit`(self, text) L99-113
  - def `_confirm_command`(self) L115-117
  - def `on_point`(self, p) L119-131
- class `Win`() L134-137
  - self.* no __init__: `commands`
  - def `__init__`(self) L135-137
- def `canon`(t) L140-141
- def `w`() L145-148  @pytest.fixture
- def `ids_of`(cm, kind) L151-151
- def `clk`(w, x, y) L154-154
- def `typ`(w, t) L155-155
- def `test_install_idempotent_and_rewires_signals`(w) L158-165
- def `test_pedit_convert_line_close_and_summary`(w) L168-193
- def `test_pedit_decline_convert_exits`(w) L196-202
- def `test_pedit_arc_conversion_notes_approximation`(w) L205-211
- def `test_pedit_closed_loop_join_all_with_tolerance`(w) L214-229
- def `test_pedit_join_nothing_touches`(w) L232-242
- def `test_pedit_reverse_vertex_insert_move_delete`(w) L245-272
- def `test_pedit_delete_blocked_when_too_few`(w) L275-282
- def `test_pedit_unsupported_and_invalid_options`(w) L285-294
- def `test_pedit_preselection_and_multiple_mode`(w) L297-308
- def `test_pedit_multiple_click_toggle_and_close`(w) L311-326
- def `test_pedit_all_rejects_unsupported_and_locked`(w) L329-340
- def `test_pedit_esc_cancels_and_undo_chain`(w) L343-350
- def `test_dist_multiple_sums_and_total`(w) L353-369
- def `test_dist_multiple_command_and_option_forms`(w) L372-385
- def `test_dist_plain_unchanged`(w) L388-393
- def `test_dist_prompt_mentions_multiple`(monkeypatch) L396-407
- def `test_multiple_repeats_command_until_esc`(w) L410-425
- def `test_multiple_stops_when_other_command_started_or_invalid`(w) L428-436
- def `test_aliases_exported_for_suggestions`() L439-440
- def `test_space_on_empty_line_acts_as_enter_in_chain_and_pedit_only`(w) L443-455

## `tests/test_pedit_ops.py`  (78 linhas)
- def `test_clean_and_lengths`() L9-14
- def `test_convert_line_arc_polyline_keep_id_layer_color`() L17-33
- def `test_set_closed_reverse`() L36-41
- def `test_join_chain_orientations_and_closing`() L44-52
- def `test_join_chain_prepend_and_tolerance_and_ignore`() L55-63
- def `test_vertex_ops`() L66-78

## `tests/test_point_style.py`  (476 linhas)
- class `QPath`() L110-124
  - self.* no __init__: `ops`
  - def `__init__`(self) L111-112
  - def `moveTo`(self, x, y) L114-115
  - def `lineTo`(self, x, y) L117-118
  - def `addEllipse`(self, *a) L120-121
  - def `addRect`(self, *a) L123-124
- class `QPen`() L127-132
  - self.* no __init__: `color`
  - def `__init__`(self, other=None) L128-129
  - def `setColor`(self, c) L131-132
- class `QFont`() L135-146
  - def `__init__`(self, f=None) L136-137
  - def `setFamily`(self, f) L139-140
  - def `setBold`(self, b) L142-143
  - def `setPixelSize`(self, n) L145-146
- class `Item`() L149-163
  - def `__init__`(self, kind, **kw) L150-151
  - def `setFlag`(self, f, v) L153-154
  - def `setPos`(self, x, y) L156-157
  - def `setBrush`(self, b) L159-160
  - def `setTransform`(self, t) L162-163
- class `Scene`() L166-178
  - self.* no __init__: `items`
  - def `__init__`(self) L167-168
  - def `addPath`(self, path, pen, brush=None) L170-173
  - def `addSimpleText`(self, text, font) L175-178
- class `Adapter`() L243-253
  - def `__init__`(self, model=None, items=None, fail=False) L244-245
  - def `refresh`(self, ids=None) L247-250
  - def `rebuild`(self) L252-253
- class `Box`() L256-261
  - def `__init__`(self, w, h) L257-258
  - def `boundingRect`(self) L260-261
- def `model`() L17-21
- def `mk`(m, name, x, y, z=0.0) L24-25
- def `test_validate_normalize_and_parse_opts`() L28-44
- def `test_marker_parts_cover_every_marker_and_triangle_points_up_on_screen`() L47-59
- def `test_library_builtins_crud_and_persistence`(tmp_path) L62-85
- def `test_library_survives_corrupt_and_partial_files`(tmp_path) L88-97
- def `test_apply_to_model_updates_the_dict_cogo_uses`() L100-107
- def `drawn`(style, selected=False, z=591.2) L185-190
- def `test_render_px_marker_ignores_zoom_and_text_uses_font_and_colors`() L193-199
- def `test_render_units_mode_scales_with_zoom_and_dot_is_filled_separately`() L202-209
- def `test_render_selected_point_keeps_selection_colors_and_labels_can_be_off`() L212-216
- def `test_render_falls_back_to_original_drawing_when_new_one_fails`(monkeypatch) L219-229
- def `test_install_core_patches_extends_markers_and_parse_style`(monkeypatch) L232-240
- def `make_win`(tmp_path, with_hooks=True, adapter=None) L264-276
- def `test_manager_apply_update_capture_modified_and_summary`(tmp_path) L279-293
- def `test_verify_rebuilds_scene_when_symbol_keeps_old_size_and_reports`(tmp_path) L296-310
- def `test_refresh_errors_are_reported_not_swallowed`(tmp_path, capsys) L313-318
- def `test_command_lines_all_subcommands`(tmp_path) L321-340
- def `test_diag_reports_patch_gancho_legacy_and_panel`(tmp_path, monkeypatch) L343-356
- def `test_find_props_panel_uses_the_real_attribute_names`(monkeypatch) L359-368
- def `test_install_wires_panel_rows_d2_repair_hooks_command_and_is_idempotent`(tmp_path, monkeypatch) L371-410
- def `test_install_logs_when_panel_is_missing_and_cogostyle_is_captured`(tmp_path, monkeypatch) L413-431
- def `test_install_survives_broken_window`(capsys) L434-436
- def `test_ui_module_has_no_undefined_names_and_files_are_wired`() L439-464
- def `test_real_attribute_names_used_by_the_project_still_exist`() L467-476
- const `QT` L181 = types.SimpleNamespace(Path=QPath, Pen=QPen, Brush=lambda c: ('brush', c), Color=lambda ...

## `tests/test_point_style_layers.py`  (214 linhas)
- class `QPath`() L20-34
  - self.* no __init__: `ops`
  - def `__init__`(self) L21-22
  - def `moveTo`(self, x, y) L24-25
  - def `lineTo`(self, x, y) L27-28
  - def `addEllipse`(self, *a) L30-31
  - def `addRect`(self, *a) L33-34
- class `QFont`() L37-48
  - def `__init__`(self, f=None) L38-39
  - def `setFamily`(self, f) L41-42
  - def `setBold`(self, b) L44-45
  - def `setPixelSize`(self, n) L47-48
- class `Item`() L51-71
  - self.* no __init__: `kind`
  - def `__init__`(self, kind) L52-53
  - def `setFlag`(self, f, v) L55-56
  - def `setPos`(self, x, y) L58-59
  - def `setBrush`(self, b) L61-62
  - def `setTransform`(self, t) L64-65
  - def `setData`(self, k, v) L67-68
  - def `setZValue`(self, z) L70-71
- class `Scene`() L74-82
  - def `addPath`(self, path, pen, brush=None) L75-76
  - def `addSimpleText`(self, text, font) L78-79
  - def `removeItem`(self, it) L81-82
- class `Adapter`() L89-117
  - def `__init__`(self, m) L91-92
  - def `_pen`(self, e, locked=False) L94-95
  - def `_build_one`(self, e, pen, color) L97-98
  - def `_build`(self, e) L100-104
  - def `add`(self, eid) L106-109
  - def `remove`(self, ids) L111-113
  - def `refresh`(self, ids=None) L115-117
- def `model`() L13-17
- def `make`(hide=None) L120-138
- def `fake_qt`(monkeypatch) L142-143  @pytest.fixture(autouse=True)
- def `test_hidden_layers_detected_for_off_and_frozen`() L146-152
- def `test_route_points_draws_points_directly_and_delegates_other_kinds`() L155-166
- def `test_install_routes_wraps_report_diag_trace_and_layer_command`() L169-187
- def `test_install_logs_direct_drawing_and_trace_reports_failures`() L190-196
- def `test_install_survives_route_failure_and_missing_manager`(monkeypatch, capsys) L199-207
- def `test_wired_in_main`() L210-214
- const `QT` L85 = types.SimpleNamespace(Path=QPath, Brush=lambda c: c, Color=lambda c: c, Font=QFont, Tra...

## `tests/test_pos_import.py`  (217 linhas)
- class `FakeModel`() L111-139
  - self.* no __init__: `fail_at`
  - def `__init__`(self) L113-115
  - def `_new`(self, kind, **kw) L117-120
  - def `add_survey_point`(self, name, x, y, z=0.0, code='', desc='', marker=None) L122-128
  - def `remove_survey_point`(self, name) L130-133
  - def `add_layer`(self, name, color, lt, lw) L135-136
  - def `draw_polyline_on`(self, layer, pts, closed=False) L138-139
- def `pos_line`(sec, q=1, ratio=8.5, lat=-18.757106496, lon=-44.895489763, h=584.8856, ns=13, sd=0.0044) L17-20
- def `write`(tmp, rows, head=HEAD, name='ppk_GE.pos') L23-26
- def `test_utm_central_meridian_and_known_values`() L29-37
- def `test_utm_against_pyproj_when_available`() L40-46
- def `test_zone_and_nonstandard_longitude`() L49-51
- def `test_parse_pos_and_errors`(tmp_path) L54-68
- def `test_select_default_filter_step_and_cap`() L71-86
- def `test_names_and_plan`() L89-98
- def `test_parse_options`() L101-108
- def `make_win`(model=None) L142-148
- def `posfile`(tmp, n=60, q_every=0) L151-153
- def `test_run_creates_points_attrs_and_trajectory_old_mode`(tmp_path) L156-166
- def `test_run_name_continuation_and_cap`(tmp_path) L169-180
- def `test_run_test_mode_no_match_and_errors`(tmp_path) L183-193
- def `test_run_failure_rolls_back`(tmp_path) L196-203
- def `test_install_routes_command_and_passthrough`(tmp_path) L206-217
- const `HEAD` L10 = '% program : RTKLIB ver.demo5\n% inp file : Rover.obs\n% obs start : 2026/07/04 16:56:1...

## `tests/test_pos_props.py`  (34 linhas)
- def `model_with_point`(attrs_on_point=None, side=None) L9-14
- def `test_point_attrs_from_side_registry_and_linetype_text`() L17-23
- def `test_attrs_on_point_win_over_registry_and_missing_registry_ok`() L26-34
- const `PI` L5 = pytest.importorskip('core.propsinfo')

## `tests/test_preview_hook.py`  (19 linhas)
- def `test_draw_foreground_hook_guarded_and_before_crosshair`() L7-13
- def `test_main_installs_ghost`() L16-19
- const `HERE` L4 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

## `tests/test_preview_shapes.py`  (73 linhas)
- def `kinds`(r) L8-9
- def `test_unhandled_returns_none`() L12-15
- def `test_line_pline`() L18-24
- def `test_circle_and_rect_labels`() L27-33
- def `test_dist_ruler_readout`() L36-42
- def `test_arc_stages`() L45-51
- def `test_move_rotate_mirror_need_base`() L54-61
- def `test_bounds`() L64-68
- def `test_all_handled_commands_have_a_branch`() L71-73

## `tests/test_preview_ui.py`  (223 linhas)
- class `_Meta`(type) L34-36
  - def `__getattr__`(cls, name) L35-36
- class `_Any`() L39-58
  - atributos de classe: `__ror__ = __or__`
  - def `__init__`(self, *a, **k) L40-41
  - def `__getattr__`(self, name) L43-44
  - def `__call__`(self, *a, **k) L46-47
  - def `__iter__`(self) L49-50
  - def `__bool__`(self) L52-53
  - def `__or__`(self, o) L55-56
- class `P`() L83-86
  - def `__init__`(self, x, y) L84-84
  - def `x`(self) L85-85
  - def `y`(self) L86-86
- class `Cli`() L89-91
  - self.* no __init__: `lines`
  - def `__init__`(self) L90-90
  - def `log`(self, s) L91-91
- class `Painter`() L94-101
  - self.* no __init__: `calls`
  - def `__init__`(self) L95-95
  - def `__getattr__`(self, name) L97-101
- class `Vp`() L104-106
  - self.* no __init__: `updates`
  - def `__init__`(self) L105-105
  - def `update`(self) L106-106
- class `View`() L109-114
  - def `__init__`(self) L110-112
  - def `viewport`(self) L113-113
  - def `_to_view`(self, pt) L114-114
- class `CM`() L117-125
  - self.* no __init__: `old_updates`, `old_clears`, `started`
  - def `__init__`(self) L118-121
  - def `_update_preview`(self) L123-123
  - def `_clear_preview`(self) L124-124
  - def `start`(self, t) L125-125
- def `test_ast_no_undefined_names`() L15-31
- def `_stub_module`(name) L61-69
- def `ui`(monkeypatch) L73-80  @pytest.fixture
- def `make`(ui) L128-131
- def `test_install_wires_hook_and_is_idempotent`(ui) L134-138
- def `test_line_ghost_computed_and_repaint_only_on_change`(ui) L141-152
- def `test_unhandled_command_uses_old_preview`(ui) L155-160
- def `test_no_command_clears`(ui) L163-173
- def `test_move_uses_state_base_point`(ui) L176-182
- def `test_toggle_command_and_old_fallback`(ui) L185-196
- def `test_paint_draws_each_primitive_and_skips_when_panning`(ui) L199-217
- def `test_signature_cheap_for_long_polyline`(ui) L220-223
- const `HERE` L11 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
- const `SRC` L12 = os.path.join(HERE, 'ui', 'preview_ui.py')

## `tests/test_prompt_examples.py`  (61 linhas)
- def `test_args_exist_and_tools_known`() L12-23
- def `test_numbers_come_from_request`() L26-32
- def `test_block_and_selection_filters_missing_tools`() L35-42
- def `test_every_json_line_parses`() L45-48
- def `test_register_idempotent_and_env_off`(monkeypatch) L51-57
- def `test_prompt_size_reasonable`() L60-61
- const `NUM` L9 = re.compile('-?\\d+(?:\\.\\d+)?')

## `tests/test_propsboard_static.py`  (43 linhas)
- def `_tree`() L8-10
- def `test_module_compiles_and_has_entry_points`() L13-15
- def `test_no_undefined_names`() L18-37
- def `test_install_does_not_depend_on_one_attribute_name`() L40-43
- const `SRC` L5 = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ui', 'propsb...

## `tests/test_propsinfo.py`  (128 linhas)
- def `E`(i, kind, pts, **kw) L9-12
- def `model`(*ents, points=None, layers=None) L15-16
- def `sec`(secs, title) L19-20
- def `test_line_rows`() L23-30
- def `test_polyline_closed_open_and_hatch`() L33-43
- def `test_circle_arc_text_insert_dimension`() L46-63
- def `test_colinear_arc_and_degenerate_entities_do_not_raise`() L66-72
- def `test_survey_point_section_with_attrs_and_height_flag`() L75-90
- def `test_multi_selection_and_empty_selection`() L93-109
- def `test_underscore_variants_color_and_weights`() L112-120
- def `test_helpers`() L123-128

## `tests/test_qsave.py`  (200 linhas)
- class `Cli`() L7-12
  - self.* no __init__: `lines`
  - def `__init__`(self) L8-9
  - def `log`(self, s) L11-12
- class `CM`() L15-31
  - def `__init__`(self, write=True, boom=False) L16-17
  - def `export_dxf`(self, path) L19-25
  - def `cancel`(self, silent=False) L27-28
  - def `start`(self, token) L30-31
- class `Ps`() L34-39
  - self.* no __init__: `saved`
  - def `__init__`(self) L35-36
  - def `save_sidecar`(self, p) L38-39
- class `Win`() L42-56
  - self.* no __init__: `_doc_path`
  - def `__init__`(self, path=None, **kw) L43-46
  - def `_on_save`(self) L48-50
  - def `_mark_clean`(self) L52-53
  - def `_set_title`(self) L55-56
- class `FakeMenu`() L135-146
  - def `__init__`(self, acts) L136-137
  - def `actions`(self) L139-140
  - def `insertAction`(self, before, act) L142-143
  - def `addAction`(self, act) L145-146
- class `QWin`(Win) L149-163
  - self.* no __init__: `added_actions`, `menu`, `_bar`
  - def `__init__`(self, QAction, with_menu=True) L150-157
  - def `addAction`(self, a) L159-160
  - def `menuBar`(self) L162-163
- def `test_without_current_file_falls_back_to_save_dialog`() L59-61
- def `test_saves_in_place_makes_one_backup_and_updates_state`(tmp_path) L64-75
- def `test_failures_return_false_and_do_not_mark_clean`(tmp_path) L78-84
- def `test_hook_and_sidecar_errors_do_not_break_save`(tmp_path) L87-93
- def `_fake_qt`(monkeypatch) L96-132
- def `test_install_wires_command_shortcut_and_file_menu`(monkeypatch, tmp_path) L166-183
- def `test_install_skips_shortcut_when_already_used_and_survives_missing_menu`(monkeypatch) L186-192
- def `test_install_never_raises_without_qt`(monkeypatch, capsys) L195-200

## `tests/test_qt_messages.py`  (8 linhas)
- def `test_filters_only_known_harmless_messages`() L4-8

## `tests/test_rtk_async.py`  (246 linhas)
- class `Sched`() L65-70
  - self.* no __init__: `fns`
  - def `__init__`(self) L66-67
  - def `__call__`(self, ms, fn) L69-70
- class `Cli`() L73-79
  - def `__init__`(self) L74-75
  - def `log`(self, s) L77-79
- class `CM`() L82-90
  - self.* no __init__: `started`
  - def `__init__`(self) L83-84
  - def `start`(self, t) L86-87
  - def `cancel`(self, silent=False) L89-90
- class `Win`() L93-102
  - self.* no __init__: `statusBar`
  - def `__init__`(self, status=False) L94-102
- def `_prog`(n, start=0, step=1) L13-14
- def `run_with`(q=None, cancel=None, **kw) L17-19
- def `test_parse_progress`() L22-25
- def `test_streaming_run_filters_progress_and_keeps_messages`() L28-36
- def `test_streaming_run_returns_exit_code_and_detects_backward_pass`() L39-45
- def `test_streaming_run_cancel_and_timeout`() L48-62
- def `drain`(mgr, sched, timeout=30) L105-113
- def `test_job_runs_in_background_and_logs_only_on_main_thread`() L116-132
- def `test_second_job_is_refused_and_cancel_works`() L135-152
- def `test_errors_in_handler_are_reported_not_raised`() L155-167
- def `test_install_routes_commands`() L170-184
- def `_h`(content, label) L187-188
- def `_rinex3`(path, epochs) L191-198
- def `test_gap_diagnostics_detect_bursts_and_gaps`(tmp_path) L201-220
- def `test_gap_diagnostics_rinex2`(tmp_path) L223-229
- def `test_default_handlers_wiring_with_real_modules`() L232-246
- const `PY` L10 = sys.executable

## `tests/test_rtk_dedup.py`  (222 linhas)
- def `lab`(content, label) L9-10
- def `fld`(v=None) L13-14
- def `hdr2`(ntypes=5, eol='\n') L17-20
- def `sat2`(vals, per_sat=1, eol='\n') L23-28
- def `epoch2`(sec, sats, flag=0, eol='\n', per_sat=1) L31-40
- def `hdr3`(eol='\n') L43-45
- def `epoch3`(sec, sats, flag=0, eol='\n') L48-52
- def `write`(p, text) L55-58
- def `read`(p) L61-63
- def `make_v2`(eol='\n', n=3, per_sat=1) L66-77
- def `test_v2_merge_union_best_record_and_exact_copy`(tmp_path) L80-93
- def `test_v2_two_lines_per_sat_and_continuation_header`(tmp_path) L96-107
- def `test_v3_merge_crlf_preserved_and_header_count`(tmp_path) L110-120
- def `test_event_epochs_and_truncation_pass_through`(tmp_path) L123-131
- def `test_prepare_no_dups_dups_reuse_and_errors`(tmp_path) L134-150
- def `test_preprocess_args`(tmp_path) L153-174
- def `test_dedup_command`(tmp_path) L177-185
- def `test_performance_and_find_nav`(tmp_path) L188-197
- def `test_wiring_in_rtk_async_after_patch`(tmp_path, monkeypatch) L200-222

## `tests/test_rtk_proc.py`  (292 linhas)
- class `_Cli`() L237-242
  - self.* no __init__: `out`
  - def `__init__`(self) L238-239
  - def `log`(self, s) L241-242
- class `_CM`() L245-253
  - self.* no __init__: `started`
  - def `__init__`(self) L246-247
  - def `start`(self, t) L249-250
  - def `cancel`(self, silent=False) L252-253
- class `_Win`() L256-258
  - def `__init__`(self) L257-258
- def `env`(tmp_path, monkeypatch) L50-74  @pytest.fixture
- def `test_conf_parse_set_render_roundtrip`() L77-84
- def `test_summarize_conf_flags_missing_paths`(tmp_path) L87-93
- def `test_navsys_and_options`() L96-108
- def `test_plan_ppk_overrides_and_defaults`(env) L111-129
- def `test_plan_ppk_errors`(env) L132-147
- def `test_plan_ppp_products_and_cleanups`(env) L150-168
- def `test_pos_stats_values`(env) L171-185
- def `test_execute_logs_and_rerun_backup`(env) L188-203
- def `_h`(content, label) L206-207
- def `test_rinex_summary_and_geodetic`(env) L210-234
- def `test_commands_end_to_end`(env) L261-292
- const `PPK_CONF` L9 = '# rtkpost options (2023/07/29 20:37:05, v.demo5 b34h)\n\npos1-posmode =kinematic # (0:...
- const `PPP_CONF` L34 = PPK_CONF.replace('=kinematic ', '=ppp-kine ').replace('pos1-sateph =brdc ', 'pos1-satep...
- const `POS` L39 = '% program : RTKPOST ver.demo5 b34h\n% obs start : 2026/12/04 10:00:00.0 GPST (week2397...

## `tests/test_rtk_tools.py`  (253 linhas)
- class `_Cli`() L189-194
  - self.* no __init__: `out`
  - def `__init__`(self) L190-191
  - def `log`(self, s) L193-194
- class `_CM`() L197-205
  - self.* no __init__: `started`
  - def `__init__`(self) L198-199
  - def `start`(self, t) L201-202
  - def `cancel`(self, silent=False) L204-205
- class `_Win`() L208-210
  - def `__init__`(self) L209-210
- def `tools`(tmp_path, monkeypatch) L37-61  @pytest.fixture
- def `test_parse_formats_from_real_convbin_help`() L64-67
- def `test_locate_in_folder_or_bin`(tools) L70-73
- def `test_detect_by_extension_and_proprietary`(tmp_path) L76-84
- def `test_detect_by_signature`(tmp_path) L87-103
- def `test_parse_options_and_cmd_builder`() L106-115
- def `test_convert_ubx_end_to_end`(tools) L118-127
- def `test_convert_unicore_by_extension_and_override_and_notes`(tools) L130-144
- def `test_convert_compressed_inputs`(tools) L147-158
- def `test_convert_errors`(tools) L161-178
- def `test_config_roundtrip`(tools) L181-186
- def `test_commands_end_to_end`(tools) L213-244
- def `test_setup_warns_when_unicore_missing`(tools) L247-253
- const `CONVBIN_HELP` L9 = '\n Synopsis\n\n convbin [option ...] file\n\n file input receiver binary log file\n -t...

## `tests/test_space_key.py`  (213 linhas)
- class `_Meta`(type) L33-35
  - def `__getattr__`(cls, name) L34-35
- class `_Any`() L38-45
  - atributos de classe: `__ror__ = __or__`
  - def `__init__`(self, *a, **k) L39-39
  - def `__getattr__`(self, name) L40-40
  - def `__call__`(self, *a, **k) L41-41
  - def `__iter__`(self) L42-42
  - def `__bool__`(self) L43-43
  - def `__or__`(self, o) L44-44
- class `Sig`() L72-76
  - self.* no __init__: `fns`
  - def `__init__`(self) L73-73
  - def `connect`(self, f) L74-74
  - def `emit`(self, *a) L75-76
- class `Inp`() L79-83
  - def `__init__`(self) L80-80
  - def `text`(self) L81-81
  - def `insert`(self, s) L82-82
  - def `installEventFilter`(self, f) L83-83
- class `Cli`() L86-97
  - self.* no __init__: `repeat_last_requested`
  - def `__init__`(self) L87-91
  - def `log`(self, s) L93-93
  - def `_submit`(self) L95-97
- class `Store`() L100-103
  - self.* no __init__: `d`
  - def `__init__`(self, d=None) L101-101
  - def `get`(self, k, default=None) L102-102
  - def `set`(self, k, v) L103-103
- class `Act`() L106-116
  - self.* no __init__: `toggled`
  - def `__init__`(self, text) L107-109
  - def `text`(self) L110-110
  - def `setCheckable`(self, v) L111-111
  - def `blockSignals`(self, v) L112-112
  - def `setChecked`(self, v) L113-116
- def `test_ast_no_undefined_names`() L14-30
- def `_stub`(name) L48-56
- def `ui`(monkeypatch) L60-69  @pytest.fixture
- def `make`(ui, store=None, menu=True) L119-131
- def `key`(win, mods=0, auto=False, k='SP') L134-136
- def `press`(win, text, **kw) L139-142
- def `test_install_uses_event_filter_only_and_is_idempotent`(ui) L145-150
- def `test_space_behaviours`(ui) L153-167
- def `test_ctrl_shift_and_autorepeat`(ui) L170-178
- def `test_modes_command_persistence_and_legacy_key`(ui) L181-196
- def `test_menu_hook_controls_mode_and_replaces_old_handler`(ui) L199-213
- const `HERE` L10 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
- const `SRC` L11 = os.path.join(HERE, 'ui', 'space_key.py')

## `tests/test_space_rules.py`  (30 linhas)
- def `test_decide`(text, mode, kw, exp) L23-24  @pytest.mark.parametrize('text,mode,kw,exp', [('', 'smart', {}, 'repeat'), ('', 'texto', {}, 'repeat'), ('', 'enter', {}, 'repeat'), ('   ', 'smart', {}, 'literal'), ('L', 'smart', {}, 'enter'), ('PLINE', 'smart', {}, 'enter'), ('10,20', 'smart', dict(idle=False, cmd='LINE'), 'enter'), ('U', 'smart', dict(idle=False, cmd='PLINE'), 'enter'), ('MULTIPLE', 'smart', {}, 'literal'), ('mult', 'smart', {}, 'literal'), ('DSTYLE', 'smart', {}, 'literal'), ('BASEMAP', 'smart', {}, 'literal'), ('OSNAP', 'smart', {}, 'literal'), ('ESPACO', 'smart', {}, 'literal'), ('MULTIPLE', 'smart', dict(idle=False, cmd='LINE'), 'enter'), ('DSTYLE NEW', 'smart', {}, 'literal'), ('MOD Meu x=1', 'smart', {}, 'literal'), ('abc ', 'smart', {}, 'literal'), ('ola', 'smart', dict(idle=False, cmd='TEXT'), 'literal'), ('ola', 'smart', dict(idle=False, cmd='mtext'), 'literal'), ('ola', 'smart', dict(idle=False, cmd='LINE'), 'enter'), ('T', 'smart', dict(idle=False, cmd='PEDIT', join_stage=True), 'literal'), ('tol', 'smart', dict(idle=False, cmd='PEDIT', join_stage=True), 'literal'), ('T', 'smart', dict(idle=False, cmd='PEDIT', join_stage=False), 'enter'), ('L', 'texto', {}, 'literal'), ('10,20', 'texto', dict(idle=False, cmd='LINE'), 'literal'), ('L', 'enter', {}, 'enter'), ('MULTIPLE', 'enter', {}, 'enter'), ('a b', 'enter', {}, 'enter')])
- def `test_normalize_mode`() L27-30

## `tests/test_topo.py`  (206 linhas)
- def `test_azimute_and_rumo`() L13-19
- def `test_horizontal_distance`() L22-24
- def `test_traverse_closed_square`() L27-33
- def `test_bowditch_distributes_error`() L36-41
- def `test_irradiation`() L44-48
- def `test_level_run_closure`() L51-56
- def `test_level_run_error_adjusted`() L59-64
- def `test_area_perimeter_centroid`() L67-71
- def `test_division_half`() L74-79
- def `test_division_by_direction`() L82-85
- def `test_tin_and_contours`() L88-95
- def `test_section_areas_and_volume`() L98-105
- def `test_volume_platform_flat`() L108-113
- def `test_utm_roundtrip`() L116-122
- def `test_helmert_identity_and_shift`() L125-132
- def `test_circular_curve_elements`() L135-141
- def `test_vertical_curve_extreme`() L144-150
- def `test_importers_csv_and_gsi`() L153-162
- def `test_model_topo_points_and_undo_compat`() L165-177
- def `test_model_topo_contours_and_takeoff`() L180-193
- def `test_reports_and_memorial`() L196-206

## `tests/test_topo2.py`  (132 linhas)
- def `_flat`(z) L11-12
- def `_ramp`() L15-16
- def `test_tin2_slope`() L19-23
- def `test_breaklines_keep_edge`() L26-31
- def `test_slope_map_areas`() L34-39
- def `test_flood_map`() L42-47
- def `test_volume_between_and_plateau`() L50-59
- def `test_fillet_right_angle`() L62-68
- def `test_multiline_and_stretch_and_align`() L71-80
- def `test_slope_ticks_and_lots`() L83-89
- def `test_road_template_and_earthwork`() L92-99
- def `test_sheet_and_grid`() L102-108
- def `test_raster_world`(tmp_path) L111-119
- def `test_model_topo2_layers_and_undo`() L122-132

## `tests/test_ui_groups.py`  (88 linhas)
- def `registry`() L13-22
- def `test_registry_is_complete`() L25-26
- def `test_every_command_is_listed_exactly_once_or_superseded`() L29-34
- def `test_layout_has_no_duplicates_and_hides_superseded`() L37-45
- def `test_unassigned_goes_to_outros`() L48-53
- def `test_old_menu_and_toolbar_names_match_patch_sources`() L56-63
- def `test_calculator_key_tables_are_consistent`() L66-88
- const `UI` L7 = pathlib.Path(__file__).resolve().parent.parent / 'ui'
- const `FILES` L8 = {'main_window_topo.py': 'TOPO_TOOLS', 'main_window_legal.py': 'LEGAL_TOOLS', 'main_wind...

## `tests/test_uid.py`  (131 linhas)
- def `mk`(origin='seed') L11-15
- def `test_new_entities_get_uid_and_origin`() L18-22
- def `test_copy_gets_new_uid_original_keeps`() L25-33
- def `test_snapshot_restore_keeps_uids`() L36-42
- def `test_find_and_index_and_describe`() L45-52
- def `test_xdata_roundtrip_matches_uids_and_loads_in_old_reader`() L55-74
- def `test_save_with_xdata_writes_valid_file`(tmp_path) L77-83
- def `test_provenance_and_meta_roundtrip`(tmp_path) L86-106
- def `test_origins_summary_report_and_csv`(tmp_path) L109-122
- def `test_geometry_helpers`() L125-131

## `tests/test_vitacad.py`  (198 linhas)
- def `test_coordinates`(text, base, direction, expected) L26-29  @pytest.mark.parametrize('text,base,direction,expected', [('100,50', None, None, (100, 50)), ('@50,0', (10, 10), None, (60, 10)), ('@100<45', (0, 0), None, (70.710678, 70.710678)), ('100<45', (10, 10), None, (70.710678, 70.710678)), ('#100,50', (10, 10), None, (100, 50)), ('@100<-45', (0, 0), None, (70.710678, -70.710678)), ('-20,-30', None, None, (-20, -30)), ('1e2,2.5', None, None, (100, 2.5)), ('100', (0, 0), 30.0, (86.60254, 50))])
- def `test_coordinate_invalid`() L32-34
- def `test_geom_intersections`() L37-45
- def `test_hatch_lines`() L48-56
- def `test_model_ops`() L59-74
- def `test_offset_closed_polyline`() L77-83
- def `test_boundary_and_hatch_from`() L86-93
- def `test_dxf_roundtrip`(tmp_path) L96-108
- def `test_dxf_missing_section`() L111-113
- def `test_layers`() L116-126
- def `test_visibility_and_lock`() L129-140
- def `test_effective_style`() L143-150
- def `test_blocks_define_insert_explode`() L153-163
- def `test_seed_and_block_usage`() L166-174
- def `test_grips`() L177-187
- def `test_dimension_refresh`() L190-198

## `tests/test_zoom_longe.py`  (41 linhas)
- def `_contains`(r, x, y, w, h) L12-13
- def `test_scene_rect_covers_utm_drawing`() L16-21
- def `test_scene_rect_grows_for_huge_extents`() L24-26
- def `test_scene_rect_degenerate`() L29-31
- def `test_viewport_zoom_window_uses_helper`() L34-41
- const `HERE` L9 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

## `ui/assistant_panels.py`  (457 linhas)
- class `AssistantPanel`(QWidget) L58-457
  - atributos de classe: `changed = Signal()`
  - self.* no __init__: `ai`, `ex`, `tabs`
  - def `__init__`(self, model, adapter, commands, viewport, state, window=None, parent=None) L61-77
  - def `show_tab`(self, i) L79-81
  - def `_t_chat`(self) L84-108
  - def `_refresh_status`(self) L110-116
  - def `_sync_chat`(self) L118-126
  - def `_ask`(self) L128-136
  - def `_apply`(self) L138-144
  - def `_discard`(self) L146-149
  - def `_ex_table`(self) L151-154
  - def `_ex_utm`(self) L156-158
  - def `_t_catalog`(self) L161-186
  - def `_refresh_catalog`(self) L188-201
  - def `_show_schema`(self) L203-211
  - def `_show_grammar`(self) L213-214
  - def `_export_catalog`(self) L216-224
  - def `_t_context`(self) L227-248
  - def `_set_profile`(self, name) L250-253
  - def `_refresh_ctx`(self) L255-259
  - def `_t_model`(self) L262-314
  - def `_probe`(self) L316-335
  - def `_pick_gguf`(self) L337-341
  - def `_profile`(self) L343-349
  - def `_load`(self) L351-355
  - def `_unload`(self) L357-360
  - def `_set_prefer`(self, on) L362-364
  - def `_t_rules`(self) L367-397
  - def `_set_strict`(self, on) L399-401
  - def `_apply_rules`(self) L403-408
  - def `_t_audit`(self) L411-426
  - def `_refresh_audit`(self) L428-432
  - def `_audit_detail`(self) L434-442
  - def `_export_audit`(self) L444-450
  - def `_export_audit_txt`(self) L452-457
- def `_lb`(t, obj='muted') L17-20
- def `_btn`(t, fn, obj='') L23-28
- def `_scroll`(w) L31-36
- def `_table`(headers) L39-46
- def `_fill`(t, rows) L49-55

## `ui/basemap_menu.py`  (420 linhas)
- class `AddProviderDialog`(QDialog) L194-237
  - self.* no __init__: `win`, `c_scheme`, `c_ext`, `msg`
  - def `__init__`(self, win) L195-228
  - def `_ok`(self) L230-237
- class `BasemapDialog`(QDialog) L240-420
  - self.* no __init__: `win`, `cfg`
  - def `__init__`(self, win) L241-256
  - def `_tab_providers`(self) L258-274
  - def `_tab_net`(self) L276-312
  - def `_tab_cache`(self) L314-326
  - def `_fill`(self) L328-345
  - def `_sel`(self) L347-349
  - def `_show_detail`(self, _i=0) L351-358
  - def `_use`(self) L360-365
  - def `_add`(self) L367-369
  - def `_remove`(self) L371-376
  - def `_license`(self) L378-384
  - def `_key`(self) L386-395
  - def `_net`(self, on) L397-398
  - def `_apply`(self) L400-409
  - def `_load`(self) L411-413
  - def `_cancel`(self) L415-416
  - def `_cache_calc`(self) L418-420
- def `_cfg`(win) L27-31
- def `_norm`(text) L34-36
- def `_pixel`(win) L39-43
- def `_set_pixel`(win, v) L46-50
- def `_ask_license`(parent, row) L53-57
- def `_log`(win, msg) L60-64
- def `_run`(win, arg) L67-72
- def `dispatch`(win, key, payload=None, checked=None, parent=None) L75-103
- def `_rebuild`(win, menu) L106-126
- def `build_menu`(win) L129-134
- def `_find_targets`(win) L137-155
- def `_attach`(win, menu, final=False) L158-180
- def `install`(win) L183-191
- const `TITLE` L24 = 'Imagens de mapa'

## `ui/basemap_ui.py`  (223 linhas)
- def `_cfg`(win) L27-31
- def `_extent`(win) L34-47
- def `_build`(win, cfg, plan, sid, pixel) L50-67
- def `_carregar`(win, cfg, arg) L70-132
- def `run_basemap`(win, arg='') L135-204
- def `install`(win) L207-223
- const `ALIASES` L18 = {'BASEMAP', 'FUNDO', 'SATELITE'}
- const `HELP` L19 = ['BASEMAP STATUS | LISTA | USAR <id> | ADD <id> <url{z}{x}{y}> [xyz|tms|quadkey] | REMO...

## `ui/calculator.py`  (328 linhas)
- class `_Key`(QPushButton) L56-105
  - def `__init__`(self, kid, main, shift, alpha, parent=None) L57-64
  - def `paintEvent`(self, _e) L66-105
- class `CalculatorDialog`(QDialog) L108-328
  - atributos de classe: `send_to_command = Signal(str)`
  - self.* no __init__: `engine`, `_shift`, `_alpha`, `_hyp`, `_store_pending`, `_recall_pending`, `_fresh`, `_frac_view`
  - def `__init__`(self, parent=None, engine=None) L111-121
  - def `_build`(self) L123-167
  - def `_refresh_flags`(self) L169-177
  - def `_ins`(self, text) L179-186
  - def `press`(self, kid) L188-222
  - def `_alpha_var`(self, name) L224-231
  - def `_act`(self, a) L233-237
  - def `_fn_eq`(self) L239-240
  - def `_fn_del`(self) L242-244
  - def `_fn_ac`(self) L246-250
  - def `_fn_rcl`(self) L252-255
  - def `_fn_sto`(self) L257-260
  - def `_fn_m_plus`(self) L262-264
  - def `_fn_m_minus`(self) L266-268
  - def `_fn_to_dms`(self) L270-271
  - def `_fn_sd`(self) L273-278
  - def `_equals`(self) L280-293
  - def `_mode_menu`(self) L295-313
  - def `_plain_result`(self) L315-316
  - def `_copy`(self) L318-319
  - def `_send`(self) L321-322
  - def `keyPressEvent`(self, e) L324-328
- const `OPS` L15 = ('+', '×', '÷', '*', '/', '^', '²', '³', '⁻¹', '−')
- const `ROWS` L18 = [[('shift', 'SHIFT', '', ''), ('alpha', 'ALPHA', '', ''), ('left', '◄', '', ''), ('righ...
- const `ACT` L40 = {'inv': ('⁻¹', '!'), 'sqrt': ('√(', '∛('), 'sq': ('²', '³'), 'pow': ('^', 'root('), 'lo...
- const `ALPHA` L52 = {'neg': 'A', 'dms': 'B', 'hyp': 'C', 'sin': 'D', 'cos': 'E', 'tan': 'F', 'rp': 'X', 'co...

## `ui/cmd_suggest_ui.py`  (232 linhas)
- class `Suggester`(QObject) L35-207
  - self.* no __init__: `win`, `cli`, `enabled`, `items`, `index`, `explicit`, `_catalog`, `_catalog_t`, `popup`
  - def `__init__`(self, win) L36-54
  - def `_load_enabled`(self) L57-62
  - def `set_enabled`(self, on) L64-72
  - def `catalog`(self) L75-108
  - def `_command_active`(self) L111-113
  - def `on_text`(self, text) L115-126
  - def `_render`(self) L128-144
  - def `hide`(self) L146-148
  - def `visible`(self) L150-151
  - def `handle_key`(self, name) L154-173
  - def `_complete`(self, name, submit=False) L175-182
  - def `_clicked`(self, item) L184-190
  - def `_maybe_hide`(self) L192-197
  - def `eventFilter`(self, obj, ev) L199-207
- def `_key_name`(ev) L25-32
- def `install`(win) L210-232
- const `ALIASES` L20 = {'SUGESTOES', 'SUGGEST'}
- const `VISIBLE_ROWS` L21 = 8
- const `CATALOG_TTL` L22 = 5.0

## `ui/cogo_extra.py`  (206 linhas)
- def `_qt`() L15-22
- def `_find_dxf_read`() L25-34
- def `patch_dxf_read`(report, module='auto') L37-83
- def `patch_viewport`(win, report, qt=None) L86-115
- def `layer_lines`(win, args) L118-132
- def `perf_lines`(win, qt=None, clock=time.perf_counter, n=5) L135-206

## `ui/cogo_install.py`  (307 linhas)
- class `State`() L57-58
  - atributos de classe: `enabled = True`
- def `_find_grip`() L23-34
- def `_add_mode`(st, name, modes) L37-44
- def `_qt`() L47-54
- def `_patch`(cls, target, make, report, replace=False) L61-79
- def `_post_ensure`(orig) L82-90
- def `_pre_ensure`(orig) L93-100
- def `patch_model`(mcls, report, grip_cls=None) L103-140
- def `patch_adapter`(acls, qt, report) L143-150
- def `patch_dxf`(D, report) L153-181
- def `_cmd_style`(win, args) L184-199
- def `_cmd_diag`(win, report, dxf) L202-215
- def `install`(win, qt=None, dxf_module='auto', grip_cls='auto') L218-307
- const `NODE` L20 = 'node'

## `ui/cogo_table_ui.py`  (322 linhas)
- class `TableController`() L13-114
  - self.* no __init__: `win`
  - def `__init__`(self, win) L15-18
  - def `refresh`(self) L20-28
  - def `set_filter`(self, text) L30-32
  - def `sort_by`(self, field) L34-39
  - def `cell_text`(self, row, field) L41-51
  - def `edit`(self, eid, field, text) L53-67
  - def `select`(self, ids) L69-70
  - def `zoom`(self, ids) L72-83
  - def `export_csv`(self, path, sep=';', decimal='.') L85-88
  - def `group`(self, ids, name, remove=False) L90-99
  - def `convert_legacy`(self) L101-114
- class `Opener`() L240-251
  - def `__init__`(self, win) L241-242
  - def `open`(self, filter_text='') L244-251
- def `_build_dialog`(win, ctrl) L117-237
- def `_add_point_rows`(panel, win, ctrl) L254-288
- def `install`(win) L291-322
- const `MAX_ROWS` L8 = 5000
- const `HEADERS` L9 = [c[1] for c in T.COLUMNS]
- const `FIELDS` L10 = [c[0] for c in T.COLUMNS]

## `ui/cogo_tools.py`  (265 linhas)
- class `PanLogic`() L169-184
  - self.* no __init__: `active`
  - def `__init__`(self, active) L172-173
  - def `decide`(self, kind, button=None, key=None) L175-184
- def `_qt`() L18-27
- def `_need`(obj, name) L30-34
- def `cache_lines`(win, args, qt=None) L37-47
- def `_top`(pr, n=8) L50-58
- def `_perf`(win, qt, clock, budget_ms, say) L61-144
- def `perf_safe`(win, qt=None, clock=time.perf_counter, budget_ms=1500.0) L147-162
- def `_qt_pan`() L187-201
- def `_make_filter`(win, logic, qt, leave) L204-234
- def `pan_start`(win, qt=None) L237-265
- const `PAN_EXIT_KEYS` L166 = ('enter', 'return', 'space', 'escape')

## `ui/cogo_view.py`  (164 linhas)
- def `max_scale_for`(mag, base, limit=LIMIT) L16-17
- def `finish_cm`(cm) L20-34
- def `_visible_mag`(vp) L37-40
- def `clamp_now`(vp, name, qt=None) L43-59
- def `_pointf`() L62-64
- def `patch_view_limits`(win, report, qt=None) L67-102
- def `view_lines`(win) L105-121
- def `describe_mouse`(kind, button, obj) L124-125
- def `mouse_toggle`(win, qt=None) L128-164
- const `LIMIT` L13 = 1800000000.0

## `ui/command_line.py`  (95 linhas)
- class `_Input`(QLineEdit) L9-28
  - atributos de classe: `escape_pressed = Signal()`; `space_pressed = Signal()`; `history_requested = Signal(int)`
  - def `keyPressEvent`(self, e: QKeyEvent) L14-28
- class `CommandLineWidget`(QWidget) L31-95
  - atributos de classe: `command_submitted = Signal(str)`; `cancel_requested = Signal()`; `repeat_last_requested = Signal()`; `prompt = log`
  - self.* no __init__: `history`, `input`, `_hist`, `_hi`
  - def `__init__`(self, parent=None) L36-58
  - def `_on_space`(self) L60-64
  - def `_submit`(self) L66-73
  - def `_browse`(self, step) L75-79
  - def `append_text_and_focus`(self, text) L81-83
  - def `take_text`(self) L85-88
  - def `log`(self, msg) L90-93

## `ui/dimensor2_panels.py`  (531 linhas)
- class `Dimensor2Panel`(QWidget) L25-531
  - atributos de classe: `changed = Signal()`
  - self.* no __init__: `_report`, `_fit`, `tabs`, `out`
  - def `__init__`(self, model, adapter, commands, viewport, window=None, parent=None) L28-49
  - def `_log`(self, m) L51-52
  - def `_show`(self, txt) L54-56
  - def `_sync`(self, ids=None) L58-65
  - def `_sel_poly`(self) L67-72
  - def `_reg`(self) L74-78
  - def `_cur_parcel`(self) L80-87
  - def `_fill_keys`(self) L89-101
  - def `_tab_shp`(self) L104-123
  - def `_shp_pick`(self) L125-128
  - def `_shp_in`(self) L130-160
  - def `_shp_out`(self) L162-181
  - def `_shp_sel`(self) L183-193
  - def `_tab_rect`(self) L196-224
  - def `_rc_pair`(self) L226-232
  - def `_rc_run`(self) L234-243
  - def `_rc_fit`(self) L245-259
  - def `_rc_apply`(self) L261-277
  - def `_rc_mark`(self) L279-300
  - def `_tab_sig`(self) L303-327
  - def `_sg_index`(self) L329-335
  - def `_sg_at`(self) L337-341
  - def `_sg_near`(self) L343-353
  - def `_sg_report`(self) L355-356
  - def `_tab_onr`(self) L359-374
  - def `_onr_json`(self) L376-389
  - def `_onr_xml`(self) L391-400
  - def `_vis_kml`(self) L402-414
  - def `_open_url`(self, which) L416-425
  - def `_vis_maps`(self) L427-428
  - def `_vis_earth`(self) L430-431
  - def `_tab_croqui`(self) L434-456
  - def `_cq_arrow`(self) L458-471
  - def `_cq_table`(self) L473-482
  - def `_cq_legend`(self) L484-494
  - def `_tab_export`(self) L497-509
  - def `_ex_img`(self, fmt) L511-523
  - def `_ex_txt`(self) L525-531
- def `_sp`(v=0.0, dec=4) L16-22

## `ui/dimstyle_ui.py`  (572 linhas)
- class `_Store`() L36-51
  - self.* no __init__: `q`
  - def `__init__`(self) L37-38
  - def `get`(self, key, default=None) L40-45
  - def `set`(self, key, value) L47-51
- class `StylePreview`(QWidget) L140-222
  - self.* no __init__: `mgr`, `name`
  - def `__init__`(self, mgr, parent=None) L141-145
  - def `set_style`(self, name) L147-149
  - def `samples`(self, st) L151-162
  - def `paintEvent`(self, ev) L164-222
- class `DimStyleDialog`(QDialog) L226-512
  - self.* no __init__: `cur`, `rows`, `editors`, `_loading`, `lst`, `info`, `tabs`, `preview`, `status`, `chk_new`, `chk_upd`
  - def `__init__`(self, win, mgr) L227-293
  - def `_make_editor`(self, f) L296-350
  - def `_edited`(self, name, value) L352-358
  - def `_label`(self, n, usage) L361-364
  - def `_refresh_list`(self, select=None, reload=True) L366-380
  - def `_on_row`(self, i) L382-384
  - def `_select`(self, name) L386-399
  - def `_warn`(self, msg) L402-403
  - def `_ask_name`(self, title, default='') L405-407
  - def `_guard`(self, fn, select=None) L409-416
  - def `_cur`(self) L418-420
  - def `_new`(self) L422-425
  - def `_copy`(self) L427-430
  - def `_rename`(self) L432-435
  - def `_delete`(self) L437-450
  - def `_reset`(self) L452-457
  - def `_import`(self) L459-469
  - def `_export`(self) L471-477
  - def `_save`(self) L479-490
  - def `_apply_all`(self) L492-496
  - def `_apply_sel`(self) L498-502
  - def `reject`(self) L504-512
- def `_col`(c, default) L55-56
- def `_text_item`(ad, pr, color) L59-72
- def `draw_styled`(ad, prims, pen, color, selected=False) L75-91
- def `install_render`(win) L94-115
- def `install_new_dims`(win, mgr) L118-136
- def `open_dialog`(win, mgr) L515-524
- def `_find_menu`(win, name) L527-531
- def `install`(win) L534-572
- const `OPEN_NAMES` L27 = {'DIMSTYLE', 'ESTILOCOTA', 'DDIM', 'D'}
- const `DSTYLE_NAMES` L28 = {'DSTYLE', 'ESTILOSCOTA'}
- const `LABELS` L29 = {'arrow_first': X.ARROW_LABELS, 'arrow_second': X.ARROW_LABELS, 'arrow_leader': X.ARROW...
- const `SEPS` L31 = {'decimal_sep': [('.', 'Ponto (.)'), (',', 'Virgula (,)')], 'thousands_sep': [('', 'Nen...
- const `GROUP_ORDER` L33 = ['Linhas e setas', 'Texto', 'Unidades', 'Unidades angulares', 'Geral']

## `ui/display_settings.py`  (358 linhas)
- class `DisplayDialog`(QDialog) L117-246
  - self.* no __init__: `win`, `scr`, `start`, `_loading`, `cb_preset`, `sp_scale`, `sp_font`, `cb_icon`, `ck_icons_only`, `ck_left`, `ck_right`, `ck_cli`, `ck_max`, `_timer`
  - def `__init__`(self, win) L118-186
  - def `_fill`(self, p) L188-201
  - def `_collect`(self) L203-209
  - def `_changed`(self, *_) L211-213
  - def `_preview`(self) L215-216
  - def `_preset`(self, i) L218-227
  - def `_auto`(self) L229-235
  - def `_cancel`(self) L237-239
  - def `_ok`(self) L241-246
- def `_ts_int`(style) L30-32
- def `_settings`() L35-36
- def `_screen`(win) L39-45
- def `_avail`(scr) L48-50
- def `_key`(scr) L53-55
- def `load_profile`(scr) L58-65
- def `save_profile`(scr, p) L68-70
- def `reset_profile`(scr) L73-75
- def `apply_profile`(win, p) L78-107
- def `fit_window`(win, scr, allow_maximize=True) L110-114
- def `_safe`(fn) L249-256
- def `open_dialog`(win) L260-261  @_safe
- def `bump`(win, delta) L265-274  @_safe
- def `restore_auto`(win) L278-283  @_safe
- def `toggle_icons_only`(win, flag) L287-291  @_safe
- def `_on_screen_changed`(win, scr) L295-302  @_safe
- def `_hook_screen_change`(win) L305-308
- def `_add_menu`(win) L311-339
- def `install`(win, app=None) L342-358
- const `_TS` L25 = {0: Qt.ToolButtonStyle.ToolButtonIconOnly, 1: Qt.ToolButtonStyle.ToolButtonTextOnly, 2:...

## `ui/fase3_panels.py`  (759 linhas)
- class `Fase3Panel`(QWidget) L44-759
  - atributos de classe: `changed = Signal()`
  - self.* no __init__: `queue`, `cache`, `_report`, `_last_scs`, `tabs`, `out`
  - def `__init__`(self, model, adapter, commands, viewport, window=None, parent=None) L47-78
  - def `_show`(self, t) L80-82
  - def `_save`(self, ext) L84-90
  - def `_sync`(self, ids=None) L92-99
  - def `_sel_poly`(self, closed=False) L101-107
  - def `_sel_two_axes`(self) L109-115
  - def `_wrap`(self, inner) L117-122
  - def `_t_spiral`(self) L125-149
  - def `_do_spiral`(self) L151-161
  - def `_draw_spiral`(self) L163-172
  - def `_t_super`(self) L175-196
  - def `_do_super`(self) L198-217
  - def `_t_inter`(self) L220-240
  - def `_do_inter`(self) L242-252
  - def `_draw_inter`(self) L254-263
  - def `_do_turn`(self) L265-280
  - def `_t_book`(self) L283-311
  - def `_bk_pick`(self) L313-318
  - def `_bk_import`(self) L320-351
  - def `_bk_reduce`(self) L353-370
  - def `_bk_export`(self, ext) L372-389
  - def `_t_serial`(self) L392-414
  - def `_se_ports`(self) L416-427
  - def `_se_download`(self) L429-456
  - def `_t_annot`(self) L459-480
  - def `_an_smooth`(self) L482-508
  - def `_an_style`(self, only_sel=False) L510-521
  - def `_t_tiles`(self) L524-549
  - def `_ti_plan`(self) L551-566
  - def `_ti_load`(self) L568-593
  - def `_ti_fetch`(self) L595-618
  - def `_t_sigef`(self) L621-641
  - def `_sg_parcel`(self) L643-652
  - def `_sg_job`(self, kind) L654-673
  - def `_sg_resp`(self) L675-706
  - def `_sg_save`(self) L708-713
  - def `_sg_open`(self) L715-719
  - def `_t_dxf`(self) L722-731
  - def `_dx_out`(self) L733-743
  - def `_dx_in`(self) L745-759
- def `_sp`(v=0.0, dec=4, lo=-1000000000000.0, hi=1000000000000.0) L20-26
- def `_si`(v=0, lo=-1000000, hi=1000000) L29-33
- def `_btn`(t, fn, obj='') L36-41

## `ui/fase4_panels.py`  (688 linhas)
- class `Fase4Panel`(QWidget) L52-688
  - atributos de classe: `changed = Signal()`
  - self.* no __init__: `_report`, `paper_scene`, `_cloud_items`, `tabs`, `out`
  - def `__init__`(self, model, adapter, commands, viewport, window=None, parent=None) L55-83
  - def `show_tab`(self, i) L85-87
  - def `_show`(self, t) L89-91
  - def `_save`(self, ext) L93-99
  - def `_sync`(self, ids=None) L101-108
  - def `_sel_poly`(self, closed=True) L110-116
  - def `_sel_all_rings`(self) L118-131
  - def `_t_layout`(self) L134-174
  - def `_lo_make`(self) L176-196
  - def `_lo_fit`(self) L198-211
  - def `_lo_preview`(self) L213-252
  - def `_paper_transform`(vp, pm) L255-259  @staticmethod
  - def `_lo_frame`(self) L261-271
  - def `_lo_pdf`(self) L273-287
  - def `_t_dims`(self) L290-316
  - def `_dm_pts`(self) L318-323
  - def `_dm_cont`(self) L325-334
  - def `_dm_base`(self) L336-346
  - def `_dm_ord`(self) L348-364
  - def `_t_hatch`(self) L367-387
  - def `_hp_apply`(self) L389-408
  - def `_ring_area`(r) L411-418  @staticmethod
  - def `_hp_regen`(self) L420-426
  - def `_t_text`(self) L429-457
  - def `_tx_mtext`(self) L459-468
  - def `_tx_table`(self) L470-483
  - def `_tx_areas`(self) L485-498
  - def `_t_cloud`(self) L501-521
  - def `_pc_pick`(self) L523-527
  - def `_pc_load`(self) L529-552
  - def `_pc_draw`(self) L554-567
  - def `_pc_tin`(self) L569-582
  - def `_pc_export`(self) L584-594
  - def `_t_undo`(self) L597-609
  - def `_un_show`(self) L611-613
  - def `_un_undo`(self) L615-618
  - def `_un_redo`(self) L620-623
  - def `_un_macro`(self, start) L625-635
  - def `_t_dxf`(self) L638-655
  - def `_dx_out`(self) L657-672
  - def `_dx_in`(self) L674-688
- def `_sp`(v=0.0, dec=3, lo=-1000000000000.0, hi=1000000000000.0) L20-26
- def `_si`(v=0, lo=-1000000, hi=1000000) L29-33
- def `_btn`(t, fn, obj='') L36-41
- def `_scroll`(w) L44-49

## `ui/file_ops.py`  (491 linhas)
- def `_hook`(win, name, *args, **kw) L25-35
- def `_safe`(fn) L39-54
- def `_sync_layer_combo`(self) L57-68
- def `_fingerprint`(self) L71-79
- def `_dirty`(self) L82-83
- def `_mark_clean`(self) L86-87
- def `_set_title`(self) L90-91
- def `_confirm_discard`(self, action='continuar') L94-105
- def `items_rect`(win, ids=None) L108-119
- def `_fit_view`(self, margin=0.06) L122-138
- def `_refresh_extra`(self) L141-148
- def `_reset_scene_extras`(self) L151-157
- def `new_drawing`(self) L160-184
- def `_on_new`(self) L188-193  @_safe
- def `_log_stats`(self, st) L196-201
- def `_on_open`(self) L205-209  @_safe
- def `open_dxf`(self, path) L212-245
- def `_on_import_merge`(self) L249-269  @_safe
- def `_on_save`(self) L273-293  @_safe
- def `_on_delete`(self) L298-322  @_safe
- def `pick_window`(win, done) L326-403
- def `_on_print`(self, state=None) L407-432  @_safe
- def `install`(win) L444-491
- const `NEW_ALIASES` L22 = {'NEW', 'QNEW', 'NOVO'}
- const `PRINT_ALIASES` L36 = {'PRINT', 'IMPRIMIR', 'PLOTAR'}
- const `_METHODS` L435 = {'_dirty': _dirty, '_mark_clean': _mark_clean, '_set_title': _set_title, '_fingerprint'...

## `ui/icons.py`  (152 linhas)
- def `icon`(name: str, color: str='#D6DCE6') -> QIcon L8-110
- def `block_preview`(block, size: int=52) -> QPixmap L113-152

## `ui/layout_manager.py`  (272 linhas)
- class `LayoutManagerDialog`(QDialog) L22-272
  - self.* no __init__: `_loading`, `cb`, `cb_size`, `cb_orient`, `sp_margin`, `sp_bind`, `cb_unit`, `tbl`, `ck_std`
  - def `__init__`(self, ps, win) L23-95
  - def `_sp`(lo, hi, v) L98-103  @staticmethod
  - def `_fill_combo`(self, sel=None) L105-111
  - def `_lay`(self) L113-114
  - def `_on_combo`(self, name) L116-118
  - def `_load`(self, name) L121-147
  - def `_write`(self, lay) L149-166
  - def `_apply`(self) L168-173
  - def `_apply_clicked`(self) L175-178
  - def `_new`(self) L181-185
  - def `_dup`(self) L187-194
  - def `_ren`(self) L196-208
  - def `_del`(self) L210-220
  - def `_row`(self) L223-225
  - def `_add_vp`(self) L227-238
  - def `_del_vp`(self) L240-246
  - def `_capture`(self) L248-257
  - def `_fit`(self) L259-272
- def `_num`(txt, default) L15-19
- const `COLS` L12 = ['Nome', 'X (mm)', 'Y (mm)', 'Larg (mm)', 'Alt (mm)', 'Escala 1:N', 'Centro E', 'Centro...

## `ui/legal_panels.py`  (1036 linhas)
- class `LegalPanel`(QWidget) L77-1036
  - atributos de classe: `changed = Signal()`; `report_ready = Signal(str)`
  - self.* no __init__: `_res`, `_diag`, `_start`, `_elements`, `_ov_pairs`, `_gaps`, `_chk`, `tabs`
  - def `__init__`(self, model, adapter, commands, viewport, parent=None) L81-105
  - def `_sync`(self, ids=None) L108-115
  - def `_log`(self, m) L117-118
  - def `_sel_poly`(self) L120-125
  - def `show_tab`(self, i) L127-129
  - def `_emit`(self, text) L131-133
  - def `_tab_memo`(self) L136-178
  - def `_memo_open`(self) L180-190
  - def `_memo_parse`(self) L192-211
  - def `_fill_elements`(self, elements) L213-223
  - def `_manual_elements`(self) L225-250
  - def `_memo_calc`(self) L252-274
  - def `_memo_draw`(self) L276-290
  - def `_memo_register`(self) L292-309
  - def `_tab_closure`(self) L312-337
  - def `_cl_from_sel`(self) L339-352
  - def `_update_closure`(self) L354-379
  - def `_cl_report`(self) L381-386
  - def `_tab_overlap`(self) L389-412
  - def `_ov_all`(self) L414-432
  - def `_ov_sel`(self) L434-451
  - def `_ov_gaps`(self) L453-468
  - def `_ov_draw`(self) L470-487
  - def `_ov_report`(self) L489-492
  - def `_tab_subdiv`(self) L495-526
  - def `_sd_check`(self) L528-553
  - def `_sd_report`(self) L555-561
  - def `_cm_take_sel`(self) L563-565
  - def `_cm_run`(self) L567-580
  - def `_tab_sig`(self) L583-633
  - def `_sig_key`(self) L635-640
  - def `refresh_sig`(self) L642-662
  - def `_sg_add`(self) L664-677
  - def `_sg_update`(self) L679-693
  - def `_sg_del`(self) L695-699
  - def `_sg_zoom`(self) L701-708
  - def `_sg_save`(self) L710-715
  - def `_sg_load`(self) L717-722
  - def `_sg_neighbors`(self) L724-734
  - def `_sg_ods_out`(self) L736-747
  - def `_sg_ods_in`(self) L749-771
  - def `_sg_kml_out`(self) L773-781
  - def `_sg_kml_in`(self) L783-808
  - def `_tab_geo`(self) L811-859
  - def `_lo_calc`(self) L861-878
  - def `_lo_export`(self) L880-889
  - def `_gz_fuso`(self) L891-903
  - def `_gz_sgl`(self) L905-917
  - def `_nt_calc`(self) L919-925
  - def `_tab_reports`(self) L928-957
  - def `_cur_parcel`(self) L959-969
  - def `_rp_mem`(self) L971-976
  - def `_rp_mem_tab`(self) L978-982
  - def `_rp_roteiro`(self) L984-988
  - def `_save_dialog`(self, name, filt) L990-992
  - def `_rp_txt`(self) L994-998
  - def `_rp_rtf`(self) L1000-1004
  - def `_rp_docx`(self) L1006-1010
  - def `_rp_pdf`(self) L1012-1022
  - def `_vp_apply`(self) L1024-1036
- def `_lb`(t, obj='muted') L25-28
- def `_sp`(v=0.0, lo=-1000000000000.0, hi=1000000000000.0, step=1.0, dec=3) L31-38
- def `_btn`(t, slot, obj='') L41-46
- def `_scroll`(w) L49-54
- def `_tab`(headers) L57-64
- def `_fill`(t, rows) L67-74
- const `TABS` L21 = ['Restituicao/LerMemo', 'Fechamento', 'Sobreposicao', 'Desmembramento', 'SIG Cartorial'...

## `ui/list_ui.py`  (209 linhas)
- class `ListDialog`(QDialog) L32-61
  - self.* no __init__: `txt`
  - def `__init__`(self, win, title, text) L33-55
  - def `_save`(self) L57-61
- def `_parse`(arg) L64-78
- def `run_list`(win, arg='') L81-135
- def `space_is_enter`() L139-140
- def `set_space_enter`(flag) L143-144
- def `_setup_space`(win) L147-161
- def `_add_menu`(win) L164-185
- def `install`(win) L188-209
- const `LIST_ALIASES` L26 = {'LIST', 'LI', 'LS'}
- const `MAX_ENTITIES` L27 = 300
- const `CLI_MAX_LINES` L28 = 14
- const `SPACE_KEY` L29 = 'cli/space_enter'

## `ui/live_basemap_ui.py`  (306 linhas)
- class `LiveMap`() L38-257
  - self.* no __init__: `win`, `enabled`, `opacity`, `bias`, `fetcher`, `_sid`, `_images`, `_cells`, `_last_msg`, `timer`, `button`
  - def `__init__`(self, win) L39-52
  - def `_log`(self, msg) L55-59
  - def `_viewport`(self) L61-62
  - def `_refresh`(self) L64-68
  - def `_sync_button`(self) L70-74
  - def `set_enabled`(self, on) L77-112
  - def `toggle`(self) L114-115
  - def `_ensure_fetcher`(self) L117-125
  - def `_img`(self, x, y, z) L128-139
  - def `_cells_for`(self, cfg, x, y, z) L141-148
  - def `paint`(self, painter, rect) L151-202
  - def `_attribution`(self, painter, src) L204-213
  - def `_tick`(self) L216-226
  - def `command`(self, arg='') L229-257
- def `_decode`(data) L26-28
- def `_cfg`(win) L31-35
- def `_decorate_menu`(win, lm) L260-274
- def `install`(win) L277-306
- const `ALIASES` L22 = {'MAP', 'MAPA'}
- const `MAX_IMAGES` L23 = 400

## `ui/main_window.py`  (368 linhas)
- class `VitaCADMainWindow`(QMainWindow) L41-365
  - self.* no __init__: `accent`, `views`, `_variant`, `state`, `model`, `scene`, `adapter`, `viewport`, `cli`, `dock_cli`, `status`, `commands`, `grips`, `layers_panel`, `props_panel`, `blocks_panel`, `draft_panel`, `tabs`, `dock_left`, `dock_right`
  - def `__init__`(self) L42-106
  - def `_connect`(self) L108-139
  - def `_on_selection`(self, ids) L141-143
  - def `_after_model_change`(self) L145-151
  - def `_show_tab`(self, index) L153-155
  - def `_apply_accent`(self, color) L157-163
  - def `_sync_layer_combo`(self) L165-170
  - def `_run`(self, name) L172-174
  - def `_on_open`(self) L176-181
  - def `_on_save`(self) L183-187
  - def `_export_png`(self) L189-197
  - def `_save_view`(self, name) L199-204
  - def `_restore_view`(self, name) L206-209
  - def `_delete_view`(self, name) L211-213
  - def `_reset_defaults`(self) L215-235
  - def `_randomize`(self) L237-244
  - def `_action`(self, text, slot, shortcut=None, tip=None, ic=None) L246-258
  - def `_build_toolbars`(self) L260-296
  - def `_build_menus`(self) L298-344
  - def `_build_shortcuts`(self) L346-354
  - def `_toggle_cli`(self) L356-358
  - def `_clean_screen`(self) L360-365
- const `DRAW` L31 = [('Line', 'line', 'LINE'), ('Polyline', 'polyline', 'PLINE'), ('Circle', 'circle', 'CIR...
- const `MODIFY` L34 = [('Erase', 'erase', 'ERASE'), ('Copy', 'copy', 'COPY'), ('Mirror', 'mirror', 'MIRROR'),...
- const `DIMS` L37 = [('Linear', 'dim', 'DIMLINEAR'), ('Aligned', 'dim', 'DIMALIGNED'), ('Radius', 'dim', 'D...
- const `AutoCAD2008MainWindow` L368 = VitaCADMainWindow

## `ui/main_window_assistant.py`  (61 linhas)
- class `VitaCADAssistantWindow`(_Base) L16-58
  - self.* no __init__: `assistant_panel`
  - def `__init__`(self) L17-41
  - def `_wrap_toolbars`(self) L43-53
  - def `_show_ai`(self, i) L55-58
- const `AI_TOOLS` L11 = [('Assistente', 'properties', 0), ('Catalogo de ferramentas', 'blocks', 1), ('Contexto ...
- const `VitaCADFullWindow` L61 = VitaCADAssistantWindow

## `ui/main_window_dim2.py`  (56 linhas)
- class `VitaCADDim2Window`(_BaseWindow) L27-53
  - self.* no __init__: `dim2_panel`
  - def `__init__`(self) L28-47
  - def `_show_dim2`(self, i) L49-53
- const `D2_TOOLS` L21 = [('Shapefile', 'open', 'SHPIN'), ('Retificacao', 'properties', 'RETIFICA'), ('SIG avanc...
- const `VitaCADFullWindow` L56 = VitaCADDim2Window

## `ui/main_window_ext.py`  (263 linhas)
- class `VitaCADExtWindow`(_Base) L30-260
  - self.* no __init__: `_calc`, `_ext_menu`
  - def `__init__`(self) L31-41
  - def `_builtin_names`(self) L44-63
  - def `_build_ext_host`(self) L65-80
  - def `_ext_refresh`(self) L82-84
  - def `_ext_alert`(self, msg) L86-87
  - def `appload_dialog`(self) L89-100
  - def `ext_list`(self) L102-107
  - def `ext_reload`(self) L109-112
  - def `_open_ext_folder`(self) L114-116
  - def `show_calculator`(self) L119-127
  - def `_build_util_menu`(self) L130-141
  - def `_insert_before_help`(self, menu) L143-149
  - def `_rebuild_ext_menu`(self) L151-170
  - def `_tool_registry`(self) L173-184
  - def `_remove_old_ui`(self) L186-208
  - def `_run_extra`(self, cmd) L210-215
  - def `_consolidate_ui`(self) L217-260
- const `CALC_SHORTCUT` L27 = 'Ctrl+Shift+K'
- const `VitaCADFullWindow` L263 = VitaCADExtWindow

## `ui/main_window_fase3.py`  (82 linhas)
- class `VitaCADFase3Window`(_BaseWindow) L36-79
  - self.* no __init__: `_tile_items`, `fase3_panel`
  - def `__init__`(self) L37-56
  - def `_show_f3`(self, i) L58-62
  - def `place_tile`(self, data, affine, name) L64-79
- const `F3_TOOLS` L24 = [('Espiral / Clothoid', 'arc', 'ESPIRAL'), ('Superelevacao', 'polyline', 'SUPERELEV'), ...
- const `VitaCADFullWindow` L82 = VitaCADFase3Window

## `ui/main_window_fase4.py`  (87 linhas)
- class `VitaCADFase4Window`(_BaseWindow) L38-84
  - self.* no __init__: `_cloud_items`, `fase4_panel`
  - def `__init__`(self) L39-58
  - def `_show_f4`(self, i) L60-63
  - def `place_cloud`(self, pts, name, size=0.6) L65-84
- const `F4_TOOLS` L24 = [('Layout / Paper Space', 'save', 'LAYOUT'), ('Plotar PDF', 'save', 'PLOT'), ('Cota ang...
- const `VitaCADFullWindow` L87 = VitaCADFase4Window

## `ui/main_window_legal.py`  (85 linhas)
- class `VitaCADLegalWindow`(_BaseWindow) L47-82
  - self.* no __init__: `legal_panel`
  - def `__init__`(self) L48-60
  - def `_show_legal`(self, index) L62-65
  - def `_build_legal_toolbar`(self) L67-72
  - def `_build_legal_menu`(self) L74-82
- const `_MODEL_NAMES` L17 = ('CADModelTopo', 'CADModelEx')
- const `_CMD_NAMES` L18 = ('CommandManagerTopo', 'CommandManagerEx')
- const `_ORIG` L19 = {}
- const `LEGAL_TOOLS` L30 = [('LerMemo / Restituicao', 'properties', 'LERMEMO'), ('Fechamento', 'dim', 'FECHA'), ('...
- const `AutoCAD2008LegalWindow` L85 = VitaCADLegalWindow

## `ui/main_window_topo.py`  (72 linhas)
- class `VitaCADTopoWindow`(VitaCADMainWindow) L21-69
  - self.* no __init__: `topo_panel`
  - def `__init__`(self) L22-35
  - def `_show_topo`(self, index) L37-40
  - def `_import_pts`(self) L42-44
  - def `_export_pts`(self) L46-48
  - def `_build_topo_toolbar`(self) L50-55
  - def `_build_topo_menu`(self) L57-69
- const `TOPO_TOOLS` L11 = [('Pontos', 'properties', 'TOPO'), ('Poligonal', 'polyline', 'POLIG'), ('Nivelamento', ...
- const `AutoCAD2008TopoWindow` L72 = VitaCADTopoWindow

## `ui/main_window_topo2.py`  (108 linhas)
- class `VitaCADTopo2Window`(_BaseWindow) L36-105
  - self.* no __init__: `_raster_items`, `topo2_panel`
  - def `__init__`(self) L37-58
  - def `_show_topo2`(self, i) L60-63
  - def `_raster_dialog`(self) L65-71
  - def `add_raster`(self, path, pixel=1.0, xmin=0.0, ymax=0.0, use_world=True, opacity=0.8) L73-105
- const `T2_TOOLS` L25 = [('Multilinha', 'polyline', 'MLINE'), ('Taludes', 'hatch', 'TALUDE'), ('Fillet', 'arc',...
- const `AutoCAD2008Topo2Window` L108 = VitaCADTopo2Window

## `ui/osnap_ui.py`  (276 linhas)
- class `_Store`() L33-48
  - self.* no __init__: `q`
  - def `__init__`(self) L34-35
  - def `get`(self, key, default=None) L37-42
  - def `set`(self, key, value) L44-48
- class `_ArrowFilter`(QObject) L51-66
  - def `__init__`(self, ctl, btn) L54-56
  - def `eventFilter`(self, obj, ev) L58-66
- class `OsnapController`() L69-180
  - self.* no __init__: `win`, `state`, `store`, `menu`
  - def `__init__`(self, win, store=None) L70-74
  - def `_log`(self, msg) L76-80
  - def `load`(self) L82-86
  - def `save`(self, *_a) L88-90
  - def `modes`(self) L92-93
  - def `set_modes`(self, modes, announce=True) L95-99
  - def `toggle_mode`(self, key, on) L101-107
  - def `set_master`(self, on) L109-111
  - def `command`(self, name, arg='') L113-138
  - def `fill_menu`(self, menu) L140-162
  - def `build_menu`(self) L164-169
  - def `popup_at`(self, widget, above=True) L171-177
  - def `open_dialog`(self) L179-180
- class `OsnapDialog`(QDialog) L183-229
  - self.* no __init__: `ctl`, `boxes`, `master`
  - def `__init__`(self, ctl) L184-218
  - def `_preset`(self, modes) L220-223
  - def `_ok`(self) L225-229
- def `hit_arrow`(x, width, zone=ARROW_ZONE) L28-30
- def `_find_menu`(win, name) L232-236
- def `install`(win) L239-276
- const `ALIASES` L23 = {'OSNAP', 'OS'}
- const `OSMODE_ALIASES` L24 = {'OSMODE'}
- const `ARROW_ZONE` L25 = 20

## `ui/panels.py`  (771 linhas)
- class `SliderRow`(QWidget) L35-66
  - atributos de classe: `changed = Signal(float)`
  - self.* no __init__: `step`, `suffix`, `val`, `slider`
  - def `__init__`(self, title, value, lo, hi, step=1.0, suffix='', parent=None) L38-56
  - def `_on`(self, v) L58-61
  - def `set_value`(self, v) L63-66
- class `SpinRow`(QWidget) L69-85
  - atributos de classe: `changed = Signal(float)`
  - self.* no __init__: `spin`
  - def `__init__`(self, title, value, lo, hi, step=1.0, dec=2, parent=None) L72-81
  - def `set_value`(self, v) L83-85
- class `ComboRow`(QWidget) L88-109
  - atributos de classe: `changed = Signal(str)`
  - self.* no __init__: `combo`
  - def `__init__`(self, title, items, current, parent=None) L91-103
  - def `set_value`(self, v) L105-109
- class `LayerPanel`(QWidget) L112-307
  - atributos de classe: `layers_changed = Signal()`; `current_changed = Signal(str)`
  - self.* no __init__: `search`, `filter`, `sort`, `table`, `rename_edit`, `info`
  - def `__init__`(self, model, adapter, commands, parent=None) L116-174
  - def `_names`(self) L176-193
  - def `_selected_name`(self) L195-200
  - def `_apply`(self) L202-204
  - def `refresh`(self) L206-241
  - def `_toggle`(self, name, attr, value) L243-245
  - def `_set_lt`(self, name, value) L247-249
  - def `_pick_color`(self, name) L251-256
  - def `_new`(self) L258-266
  - def `_set_current_from_item`(self, item) L268-273
  - def `_set_current`(self) L275-280
  - def `_rename`(self) L282-287
  - def `_delete`(self) L289-301
  - def `_reorder`(self, delta) L303-307
- class `PropertiesPanel`(QWidget) L310-505
  - atributos de classe: `changed = Signal()`
  - self.* no __init__: `sel`, `header`, `form`
  - def `__init__`(self, model, adapter, commands, viewport, parent=None) L313-345
  - def `set_selection`(self, ids) L347-349
  - def `_entities`(self) L351-352
  - def `_apply_style`(self, attr, value) L354-362
  - def `_apply_geom`(self, fn) L364-374
  - def `rebuild`(self) L376-461
  - def `_delete`(self) L463-470
  - def `_duplicate`(self) L472-481
  - def `_explode`(self) L483-492
  - def `_front`(self) L494-495
  - def `_zoom`(self) L497-505
- class `BlockPanel`(QWidget) L508-594
  - atributos de classe: `changed = Signal()`
  - self.* no __init__: `search`, `list`, `name_edit`, `info`
  - def `__init__`(self, model, adapter, commands, parent=None) L511-550
  - def `_current`(self) L552-554
  - def `refresh`(self) L556-569
  - def `_insert`(self) L571-574
  - def `_rename`(self) L576-582
  - def `_delete`(self) L584-594
- class `DraftingPanel`(QWidget) L597-771
  - atributos de classe: `accent_changed = Signal(str)`; `reset_requested = Signal()`; `randomize_requested = Signal()`; `export_dxf_requested = Signal()`; `export_png_requested = Signal()`; `view_save_requested = Signal(str)`; `view_restore_requested = Signal(str)`; `view_delete_requested = Signal(str)`
  - self.* no __init__: `grid_sp`, `snap_sp`, `cross`, `pick`, `aper`, `polar`, `gstyle`, `lts`, `lwt`, `aa`, `ucs`, `dyn`, `txt`, `dims`, `hsp`, `hang`, `accent`, `accent_btn`, `views`, `view_name`
  - def `__init__`(self, model, state, adapter, viewport, parent=None) L607-709
  - def `_set_state`(self, attr, value) L711-713
  - def `_set_lts`(self, v) L715-717
  - def `_set_lwt`(self, on) L719-721
  - def `_set_aa`(self, on) L723-726
  - def `_set_dims`(self, v) L728-733
  - def `_set_hatch`(self, v) L735-740
  - def `_set_hatch_angle`(self, v) L742-747
  - def `_custom_accent`(self) L749-753
  - def `set_views`(self, names) L755-758
  - def `sync_defaults`(self) L760-771
- def `_label`(text, obj='h1') L19-22
- def `_spin`(value, lo=-1000000000.0, hi=1000000000.0, step=1.0, dec=3) L25-32
- const `ACCENTS` L14 = ['#00D3E0', '#2D7FF9', '#3DDC84', '#FFB020', '#FF4FD8', '#FF3B30', '#A78BFA']
- const `PALETTE` L15 = ['BYLAYER', 'BYBLOCK', '#FFFFFF', '#FF3B30', '#FFB020', '#3DDC84', '#00D3E0', '#2D7FF9'...

## `ui/paper_space.py`  (782 linhas)
- class `ViewportItem`(QGraphicsItem) L66-159
  - self.* no __init__: `_ready`, `_pushed`, `_resizing`
  - def `__init__`(self, ps, lay, vp, H, interactive, style) L67-82
  - def `boundingRect`(self) L84-85
  - def `paint`(self, painter, option, widget=None) L87-114
  - def `_push_once`(self) L116-119
  - def `itemChange`(self, change, value) L121-128
  - def `mousePressEvent`(self, event) L130-137
  - def `mouseMoveEvent`(self, event) L139-150
  - def `mouseReleaseEvent`(self, event) L152-159
- class `PaperView`(QGraphicsView) L201-277
  - self.* no __init__: `ps`, `_pan`, `_last`
  - def `__init__`(self, scene, ps) L202-213
  - def `fit_sheet`(self) L215-221
  - def `wheelEvent`(self, event) L223-232
  - def `mousePressEvent`(self, event) L234-241
  - def `mouseDoubleClickEvent`(self, event) L243-252
  - def `mouseMoveEvent`(self, event) L254-262
  - def `mouseReleaseEvent`(self, event) L264-270
  - def `keyPressEvent`(self, event) L272-277
- class `PaperSpace`(QObject) L280-716
  - self.* no __init__: `win`, `model`, `current`, `active_vp`, `_built`, `_names`, `_busy`, `scene`, `view`, `items`
  - def `__init__`(self, win) L281-293
  - def `_build_ui`(self) L296-304
  - def `_build_ui_inner`(self, win, vpw) L306-355
  - def `layout`(self) L358-359
  - def `push_undo`(self) L361-365
  - def `ensure_default`(self) L367-379
  - def `fresh_default`(self) L381-386
  - def `refresh_tabs`(self) L389-403
  - def `_tab_changed`(self, i) L405-414
  - def `_tab_menu`(self, pos) L416-428
  - def `_rename_tab`(self, i) L430-442
  - def `show_model`(self) L445-450
  - def `show_layout`(self, name=None) L453-470  @_guard
  - def `rebuild`(self, keep_selection=None) L472-485
  - def `reset`(self) L487-496
  - def `on_model_changed`(self) L498-513
  - def `_sync_scale_combo`(self) L516-531
  - def `apply_scale_text`(self, text) L534-546  @_guard
  - def `new_layout`(self) L549-554  @_guard
  - def `duplicate`(self, name) L557-561  @_guard
  - def `delete_layout`(self, name) L564-576  @_guard
  - def `selected_vp`(self) L578-583
  - def `add_viewport`(self) L586-597  @_guard
  - def `delete_selected`(self) L600-609  @_guard
  - def `fit_selected`(self) L612-628  @_guard
  - def `enter_selected`(self) L631-636  @_guard
  - def `enter_viewport`(self, vp) L639-658  @_guard
  - def `capture_into_active`(self, mode='exact') L661-685  @_guard
  - def `manage`(self) L688-693  @_guard
  - def `print_layout`(self) L696-698  @_guard
  - def `save_sidecar`(self, dxf_path) L701-706
  - def `load_sidecar`(self, dxf_path) L708-716
- def `_guard`(fn) L29-43
- def `_pen`(color, width_mm, cosmetic=False, dash=False) L46-52
- def `_text_item`(scene, text, x, y_bottom, height_mm, color='#000000') L55-63
- def `populate_scene`(scene, ps, lay, interactive, style=SCREEN_STYLE) L162-198
- def `install`(win) L724-761
- def `_add_menu`(win, ps) L764-782
- const `SCREEN_STYLE` L25 = ('color', 'layer', 0.25)
- const `HANDLE` L26 = 5.0
- const `PS_ALIASES` L720 = {'PSPACE', 'PS', 'PAPER', 'PAPERSPACE', 'LAYOUTS'}
- const `MS_ALIASES` L721 = {'MSPACE', 'MS', 'MODELO', 'MODEL'}

## `ui/point_style_layers.py`  (190 linhas)
- def `point_layers`(model) L11-22
- def `hidden_layers`(model) L25-26
- def `drawn_count`(win) L29-32
- def `layer_lines`(win) L35-48
- def `warning_lines`(win) L51-57
- def `show_layers`(win) L60-80
- def `_build_one_name`(adapter) L84-85
- def `route_points`(win, qt=None) L88-107
- def `trace`(win) L110-140
- def `install`(win) L143-190
- const `SUBS` L7 = {'LAYER', 'LAYERS', 'CAMADA', 'CAMADAS'}
- const `NAMES` L8 = {'POINTSTYLE', 'PTSTYLE', 'DDPTYPE', 'ESTILOPONTO'}

## `ui/point_style_ui.py`  (713 linhas)
- class `StyleManager`() L62-196
  - self.* no __init__: `win`, `lib`, `last_error`
  - def `__init__`(self, win, lib=None) L64-67
  - def `current`(self) L70-71  @property
  - def `refresh_points`(self) L73-86
  - def `verify`(self, ids) L88-109
  - def `apply_current`(self, refresh=True) L111-113
  - def `set_current`(self, name) L115-118
  - def `update_current`(self, **fields) L120-127
  - def `save_as_current`(self, name, style) L129-131
  - def `capture`(self) L133-139
  - def `modified`(self) L141-145
  - def `summary`(self, name=None) L147-149
  - def `report`(self) L151-162
  - def `diag`(self) L164-196
- def `split_args`(text) L12-18
- def `find_props_panel`(win) L29-38
- def `measure`(win) L41-59
- def `command_lines`(mgr, args) L199-252
- def `_find_menu`(win, name) L255-262
- def `_draw_marker`(painter, ops, dot, cx, cy, QPointF, QRectF, fill) L265-279
- def `_marker_icon`(kind, color='#DDE3EE') L282-293
- def `_preview_pixmap`(st, w=300, h=150) L296-324
- def `_build_dialog`(win, mgr) L327-569
- def `open_dialog`(win, mgr) L572-586
- def `_safe`(win, mgr, **f) L589-596
- def `_add_rows`(panel, win, mgr) L599-630
- def `_wrap_rebuild`(panel, fn, flag) L633-645
- def `install`(win, lib=None) L648-713
- const `_TOK_RX` L9 = re.compile('(?:[^\\s"\']|"[^"]*"|\'[^\']*\')+')
- const `NAMES` L21 = {'POINTSTYLE', 'PTSTYLE', 'DDPTYPE', 'ESTILOPONTO'}
- const `HELP` L22 = 'POINTSTYLE [LIST | SHOW | DIAG | SET <estilo> | NEW <nome> [base] | COPY <a> <b> | REN...
- const `MARKER_LABELS` L24 = {'cruz': 'Cruz', 'x': 'X', 'ponto': 'Ponto', 'circulo': 'Circulo', 'quadrado': 'Quadrad...

## `ui/posimport.py`  (135 linhas)
- def `_m`(obj, *names) L21-26
- def `_unq`(t) L29-30
- def `run`(win, args) L33-110
- def `install`(win) L113-135
- const `USAGE` L16 = 'Uso: RTK POSIMP <arquivo.pos> [q=1] [ratio=3] [sdmax=m] [passo=s] [max=2000] [prefixo=...
- const `LAYER_TRAJ` L18 = 'PPK_TRAJETORIA'

## `ui/preview_ui.py`  (179 linhas)
- class `GhostOverlay`() L30-141
  - self.* no __init__: `win`, `enabled`, `prims`, `_sig`, `_pens`
  - def `__init__`(self, win) L31-36
  - def `_load_enabled`(self) L38-42
  - def `set_enabled`(self, on) L44-55
  - def `compute`(self, cm) L58-65
  - def `signature`(prims) L68-75  @staticmethod
  - def `set`(self, prims) L77-86
  - def `_pen`(self, style) L89-98
  - def `paint`(self, painter) L100-129
  - def `_label`(self, painter, p, text) L131-141
- def `_xy`(p) L26-27
- def `install`(win) L144-179
- const `ALIASES` L20 = {'FANTASMA', 'GHOST'}
- const `MAX_PX` L21 = 60000.0
- const `STYLES` L22 = {'rubber': ('#00D3E0', 1.2, Qt.PenStyle.DashLine), 'fixed': ('#B8C4D6', 1.0, Qt.PenStyl...

## `ui/print_dialog.py`  (452 linhas)
- class `PlotDialog`(QDialog) L41-452
  - self.* no __init__: `win`, `pick_requested`, `_printers`, `cb_source`, `cb_printer`, `cb_paper`, `cb_orient`, `sp_margin`, `cb_area`, `btn_pick`, `sp_win`, `win_row`, `cb_unit`, `scales`, `cb_scale`, `sp_scale`, `cb_style`, `cb_lw`, `sp_lw`, `ck_frame`, `sp_copies`, `info`
  - def `__init__`(self, win, state=None) L42-147
  - def `get_state`(self) L150-157
  - def `set_state`(self, s) L159-190
  - def `_request_pick`(self) L192-194
  - def `_layout`(self) L197-199
  - def `_sync_layout_widgets`(self) L201-212
  - def `_view_rect`(self) L215-217
  - def `_defaults_from_drawing`(self) L219-231
  - def `_area_rect`(self) L233-243
  - def `_setup`(self) L245-253
  - def `_has_content`(self) L255-257
  - def `_refresh`(self, *_) L259-285
  - def `_make_printer`(self, pdf_path=None) L288-309
  - def `_paint`(self, printer) L311-312
  - def `_begin`(self, printer) L314-319
  - def `_end`(self, sel) L321-325
  - def `_paint_model`(self, printer) L327-368
  - def `_paint_layout`(self, printer) L370-402
  - def `_preview`(self) L405-418
  - def `_safe_paint`(self, printer) L420-424
  - def `_do_print`(self) L426-452
- def `_spin`(lo, hi, val, dec=3, step=1.0) L31-38
- const `PDF_LABEL` L22 = 'PDF (arquivo)'
- const `MODEL_LABEL` L23 = 'Modelo'
- const `_PAGE_IDS` L24 = {'A0': QPageSize.PageSizeId.A0, 'A1': QPageSize.PageSizeId.A1, 'A2': QPageSize.PageSize...
- const `AREAS` L27 = ['Extensao do desenho', 'Tela (vista atual)', 'Selecao', 'Janela (coordenadas)']
- const `STYLES` L28 = [('Colorido (branco vira preto)', 'color'), ('Preto e branco', 'mono'), ('Tons de cinza...

## `ui/print_render.py`  (53 linhas)
- def `qcolor`(c, style) L10-13
- def `prepare_items`(win, style, lw_mode, uniform_mm, k) L16-45
- def `restore_items`(saved) L48-53

## `ui/propsboard.py`  (220 linhas)
- class `Board`(QTreeWidget) L30-81
  - self.* no __init__: `panel`, `sections`
  - def `__init__`(self, panel) L31-48
  - def `fill`(self, sections) L50-69
  - def `_copy_item`(self, item, col) L71-73
  - def `_menu`(self, pos) L75-81
- def `_warn`(where) L26-27
- def `_fix_labels`(panel) L84-95
- def `_signature`(panel) L98-107
- def `refresh`(panel, force=False) L110-121
- def `_find_panel`(win) L124-136
- def `_command_lines`(win, token) L139-154
- def `install`(win) L157-220
- const `MIN_LABEL_W` L23 = 96

## `ui/qsave.py`  (80 linhas)
- def `_hook`() L10-15
- def `_err`(exc) L18-26
- def `_place`(win, act) L29-46
- def `install`(win) L49-80
- const `ALIASES` L6 = {'QSAVE'}
- const `SHORTCUT` L7 = 'Ctrl+S'

## `ui/qt_messages.py`  (38 linhas)
- def `should_suppress`(msg) L22-24
- def `install`() L27-38
- const `SUPPRESS` L15 = ('Failed to create a precise timer', 'QWindowsWindow::setGeometry: Unable to set geomet...

## `ui/space_key.py`  (156 linhas)
- class `_Store`() L25-40
  - self.* no __init__: `q`
  - def `__init__`(self) L26-27
  - def `get`(self, key, default=None) L29-34
  - def `set`(self, key, value) L36-40
- class `SpaceKey`(QObject) L43-128
  - self.* no __init__: `win`, `cli`, `store`, `mode`, `menu_action`
  - def `__init__`(self, win, store=None) L44-53
  - def `set_mode`(self, mode, quiet=False) L55-70
  - def `context`(self) L72-75
  - def `on_space`(self) L77-85
  - def `eventFilter`(self, obj, ev) L87-104
  - def `hook_menu`(self) L106-128
- def `install`(win, store=None, hook_delay_ms=600) L131-156
- const `ALIASES` L20 = {'ESPACO', 'SPACEMODE'}
- const `MODE_KEY` L21 = 'cli/space_mode'
- const `LEGACY_KEY` L22 = 'cli/space_enter'

## `ui/status_bar.py`  (49 linhas)
- class `CADStatusBar`(QStatusBar) L12-49
  - self.* no __init__: `state`, `coords`, `buttons`, `iso`
  - def `__init__`(self, state, parent=None) L13-37
  - def `_on_state`(self, name, value) L39-46
  - def `set_coordinates`(self, x, y) L48-49
- const `FLAGS` L8 = [('SNAP', 'snap'), ('GRID', 'grid'), ('ORTHO', 'ortho'), ('POLAR', 'polar'), ('OSNAP', ...

## `ui/style.py`  (98 linhas)
- def `build_qss`(accent: str='#00D3E0') -> str L92-95
- const `TEMPLATE` L4 = '\n* { outline: none; }\nQWidget { background: #14181F; color: #D6DCE6; font-size: 12px...
- const `QSS` L98 = build_qss()

## `ui/topo2_panels.py`  (446 linhas)
- class `Topo2Panel`(QWidget) L52-446
  - atributos de classe: `changed = Signal()`
  - self.* no __init__: `_report`, `tabs`, `_fields`, `out`
  - def `__init__`(self, model, adapter, commands, viewport, window=None, parent=None) L55-79
  - def `_build_tab`(self, name, specs, runner) L81-104
  - def `_params`(self, name, keys) L106-107
  - def `_run`(self, name, keys, runner) L109-117
  - def `show_tab`(self, i) L119-121
  - def `_sync`(self, ids=None) L123-129
  - def `_sel_poly`(self, closed=True) L131-136
  - def `_sel_two`(self) L138-144
  - def `_tin`(self, name='MDT') L146-153
  - def `_save_txt`(self) L155-160
  - def `_save_csv`(self) L162-167
  - def `_ops`(self) L170-232
  - def `_op_edit`(self, p) L234-255
  - def `_op_mline`(self, p) L257-275
  - def `_op_theme`(self, p) L277-315
  - def `_op_volume`(self, p) L317-355
  - def `_op_road`(self, p) L357-379
  - def `_op_lots`(self, p) L381-405
  - def `_op_sheet`(self, p) L407-436
  - def `_op_raster`(self, p) L438-446
- def `_mk_field`(spec) L16-37
- def `_val`(kind, w) L40-49

## `ui/topo_panels.py`  (1027 linhas)
- class `TopoPanel`(QWidget) L76-1027
  - atributos de classe: `changed = Signal()`; `report_ready = Signal(str)`
  - self.* no __init__: `_last_traverse`, `_last_level`, `_last_volume`, `_last_poly`, `tabs`
  - def `__init__`(self, model, adapter, commands, viewport, parent=None) L80-103
  - def `_sync`(self, ids=None) L106-113
  - def `_log`(self, msg) L115-116
  - def `_selected_polygon`(self) L118-127
  - def `show_tab`(self, index) L129-131
  - def `_tab_points`(self) L134-179
  - def `_delim`(self) L181-183
  - def `refresh_points`(self) L185-201
  - def `_pt_name_sel`(self) L203-208
  - def `_pt_add`(self) L210-217
  - def `_pt_load`(self) L219-228
  - def `_pt_del`(self) L230-239
  - def `_pt_zoom`(self) L241-247
  - def `_pt_import`(self) L249-270
  - def `_pt_export`(self) L272-280
  - def `_tab_traverse`(self) L283-320
  - def `_tv_calc`(self) L322-358
  - def `_tv_apply`(self) L360-377
  - def `_tv_report`(self) L379-383
  - def `_tab_level`(self) L386-412
  - def `_lv_calc`(self) L414-442
  - def `_lv_apply`(self) L444-460
  - def `_lv_report`(self) L462-466
  - def `_tab_area`(self) L469-499
  - def `_ar_read`(self) L501-515
  - def `_ar_report`(self) L517-523
  - def `_ar_divide`(self) L525-552
  - def `_tab_surface`(self) L555-589
  - def `_sf_tin`(self) L591-599
  - def `_get_tin`(self) L601-603
  - def `_sf_contours`(self) L605-619
  - def `_sf_profile`(self) L621-640
  - def `_sf_sections`(self) L642-684
  - def `_sf_vol_platform`(self) L686-696
  - def `_sf_vol_sections`(self) L698-708
  - def `_tab_curves`(self) L711-753
  - def `_ch_calc`(self) L755-776
  - def `_cv_calc`(self) L778-801
  - def `_cv_draw`(self) L803-816
  - def `_tab_coords`(self) L819-861
  - def `_co_fwd`(self) L863-869
  - def `_co_inv`(self) L871-877
  - def `_hm_calc`(self) L879-902
  - def `_hm_apply`(self) L904-919
  - def `_tab_takeoff`(self) L922-937
  - def `_tk_calc`(self) L939-953
  - def `_tk_export`(self) L955-962
  - def `_tk_report`(self) L964-968
  - def `_tab_reports`(self) L971-986
  - def `_rp_memorial`(self) L988-1006
  - def `_rp_quadro`(self) L1008-1013
  - def `_rp_txt`(self) L1015-1020
  - def `_rp_html`(self) L1022-1027
- def `_lb`(text, obj='muted') L24-27
- def `_sp`(value=0.0, lo=-1000000000.0, hi=1000000000.0, step=1.0, dec=3) L30-37
- def `_btn`(text, slot, obj='') L40-45
- def `_scroll`(inner) L48-53
- def `_table`(headers) L56-63
- def `_fill`(t, rows) L66-73
- const `TABS` L20 = ['Pontos', 'Poligonal', 'Nivelamento', 'Areas', 'Superficie', 'Curvas', 'Coordenadas', ...

## `ui/ui_groups.py`  (87 linhas)
- def `assigned_commands`() L52-57
- def `build_layout`(registry) L60-87
- const `OLD_MENUS` L9 = {'Topografia', 'Legal', 'Topo 2', 'Legal 2', 'Fase 3', 'Fase 4'}
- const `OLD_TOOLBARS` L10 = {'Topo', 'Legal', 'Topo2', 'Legal2', 'Fase3', 'Fase4'}
- const `SUPERSEDED` L12 = {'DXF2000': 'DXFNATIVE'}
- const `GROUPS` L14 = [{'key': 'topo', 'menu': '&Topografia', 'bar': 'Topografia', 'sections': [('Levantament...

## `ui/uid_ui.py`  (345 linhas)
- class `ProvDialog`(QDialog) L115-180
  - atributos de classe: `COLS = ['Origem', 'Entidades', 'Data/hora', 'Acao', 'Metodo', 'A...`
  - self.* no __init__: `win`, `tbl`
  - def `__init__`(self, win, pick=False) L118-144
  - def `_fill`(self) L146-161
  - def `_select`(self) L163-174
  - def `_export`(self) L176-180
- def `_guard`(fn) L28-39
- def `_show_in_model`(win, ids) L42-57
- def `cmd_uid`(win) L61-70  @_guard
- def `cmd_find`(win, text=None) L74-88  @_guard
- def `cmd_report`(win) L92-99  @_guard
- def `cmd_select_origin`(win, origin=None) L103-112  @_guard
- def `cmd_provlog`(win) L184-185  @_guard
- def `_xdata_enabled`() L189-190
- def `install`(win) L193-326
- def `_add_menu`(win) L329-345
- const `UID_COMMANDS` L25 = {'UID', 'FINDUID', 'UIDREPORT', 'PROVLOG', 'SELORIGIN'}

## `ui/width_guard.py`  (116 linhas)
- def `fix_widget`(root) L23-46
- def `_count`(win) L49-55
- def `apply_all`(win) L58-66
- def `_tick`(win) L69-74
- def `diag`(win, top=8) L77-92
- def `install`(win) L95-116
- const `_DOCKS` L20 = ('dock_left', 'dock_right')
