# SIMBOLOS (classes, metodos, funcoes, constantes) - nomes e assinaturas reais


## `aplicar_ajuste_janelas.py`  (98 linhas)
- def `transform`(text) L31-44
- def `wr`(path, data) L47-50
- def `main`(argv) L53-94
- const `TARGET` L10 = os.path.join('ui', 'via_dialog.py')
- const `TAG` L11 = '_ajustar_tamanho'
- const `METHODS` L13 = ' def _scroll(self, widget):\n sa = QScrollArea()\n sa.setWidgetResizable(True)\n sa.se...
- const `PLAIN` L15 = ((' self.resize(980, 720)\n', ' self.setMinimumSize(560, 360)\n self._ajustar_tamanho()...
- const `SECTION` L28 = re.compile('^ # -+ aba secoes\\r?\\n', re.M)

## `aplicar_hatch3.py`  (67 linhas)
- def `main`(argv) L13-63
- const `TAG` L8 = '# hatch3'
- const `BLOCK` L9 = '{i}try: ' + TAG + '\n{i} from core import dxf_hatch3\n{i} dxf_hatch3.install()\n{i}exc...

## `aplicar_limpeza_testes.py`  (138 linhas)
- def `stub_guard`(text) L20-28
- def `_sub`(text, pares, marca) L31-38
- def `hgeo_test`(text) L41-61
- def `hgeo_core`(text) L64-65
- def `sync_test`(text) L68-71
- def `wr`(path, data) L78-81
- def `main`(argv) L84-134
- const `BLOCO` L14 = re.compile('(?m)^(for mod in \\[[^\\n]*\\]:\\n sys\\.modules\\[mod\\] = types\\.ModuleT...
- const `GUARDA` L15 = 'try: # usa o PySide6 real quando instalado; os modulos falsos so entram se nao houver ...
- const `TAG` L17 = '_REAL_QT'
- const `STEPS` L74 = (('tests/test_break.py', stub_guard), ('tests/test_cogo_cpoint_fix.py', stub_guard), ('...

## `aplicar_selecao.py`  (64 linhas)
- def `main`(argv) L12-60
- const `TAG` L7 = '# selecao'
- const `BLOCK` L8 = '{i}try: ' + TAG + '\n{i} from core import selection_tools\n{i} selection_tools.install...

## `aplicar_tudo.py`  (115 linhas)
- def `fix_selection`(text) L24-29
- def `fix_test`(text) L32-39
- def `fix_main`(text) L42-49
- def `wr`(path, data) L55-58
- def `main`(argv) L61-111
- const `OLD_CB` L11 = 'r = antigo(*a, **k) if callable(antigo) else None'
- const `NEW_CB` L12 = 'r = antigo(*a, **k) if (callable(antigo) and (a or k)) else None'
- const `TEST_BODY` L13 = 'def test_command_manager_names_exist_in_real_source():\n import pathlib\n src = (pathl...
- const `TEST_RE` L18 = re.compile('^def test_command_manager_names_exist_in_real_source\\(\\):\\r?\\n(?:(?:[ \...
- const `TAG` L19 = '# sync'
- const `BLOCK` L20 = '{i}try: ' + TAG + '\n{i} from core import command_sync\n{i} command_sync.install(win)\...
- const `STEPS` L52 = (('core/selection_tools.py', fix_selection, False), ('tests/test_via_cmd.py', fix_test,...

## `aplicar_viadialog.py`  (63 linhas)
- def `wr`(path, data) L12-15
- def `main`(argv) L18-59
- const `TAG` L7 = '# viadialog'
- const `BLOCK` L8 = '{i}try: ' + TAG + '\n{i} from ui import via_dialog\n{i} via_dialog.install(win)\n{i}ex...

## `aplicar_viahatch.py`  (63 linhas)
- def `main`(argv) L11-59
- const `TAG` L6 = '# viahatch'
- const `BLOCK` L7 = '{i}try: ' + TAG + '\n{i} from core import via_hatch_faixas\n{i} via_hatch_faixas.insta...

## `aplicar_viaquant.py`  (64 linhas)
- def `wr`(path, data) L12-15
- def `main`(argv) L18-60
- const `TAG` L7 = '# viaquant'
- const `BLOCK` L8 = '{i}try: ' + TAG + '\n{i} from ui import via_quant_ui\n{i} via_quant_ui.install(win)\n{...

## `aplicar_viasinal.py`  (65 linhas)
- def `wr`(path, data) L13-16
- def `main`(argv) L19-61
- const `TAG` L7 = '# viasinal'
- const `BLOCK` L8 = '{i}try: ' + TAG + '\n{i} from core import via_sinal_cmd\n{i} via_sinal_cmd.install(win...
- const `NEEDED` L10 = ('core/via_sinal_cmd.py', 'model/via_sinal.py', 'model/via_quant.py', 'core/via_cmd.py')

## `aplicar_viasinal_diag.py`  (65 linhas)
- def `wr`(path, data) L13-16
- def `main`(argv) L19-61
- const `TAG` L7 = '# viasinaldiag'
- const `BLOCK` L8 = '{i}try: ' + TAG + '\n{i} from core import via_sinal_diag\n{i} via_sinal_diag.install(w...
- const `NEEDED` L10 = ('core/via_sinal_diag.py',)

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

## `dxf_hatch_diag.py`  (288 linhas)
- def `read_pairs`(text) L14-18
- def `sections`(ps) L21-32
- def `split_entities`(sec) L35-43
- def `model_space_handle`(tables) L46-55
- def `f`(x) L58-62
- def `seg_cross`(a, b, c, d) L65-68
- def `self_intersections`(pts, cap=2500) L71-95
- def `area`(pts) L98-100
- def `parse_hatch`(ent) L103-190
- def `analyze`(text, detail=3) L193-266
- def `main`(argv) L269-284
- const `PATTERN_ONLY` L11 = {'52', '41', '77', '78', '79', '53', '43', '44', '45', '46'}

## `hatch_variantes.py`  (95 linhas)
- def `pairs_of`(text) L18-24
- def `join`(ps, nl, trail) L27-29
- def `tail`(var, seed, hascmds) L32-39
- def `rewrite`(ps, var) L42-71
- def `main`(argv) L74-91
- const `NOTES` L9 = {'A': 'cauda: 75,76, 52,41,77,78 (padrao vazio), 47, 98', 'B': 'cauda: 75,76, 52,41,77,...

## `main.py`  (346 linhas)
- def `main`() -> int L9-342

## `adapters/scene_adapter.py`  (170 linhas)
- class `SceneAdapter`() L17-170
  - self.* no __init__: `scene`, `model`, `items`, `selected`, `selection_color`, `on_selection_changed`, `_font`
  - def `__init__`(self, scene: QGraphicsScene, model) L18-25
  - def `font`(self) L28-29  @property
  - def `_pen`(self, e, locked=False) L31-45
  - def `_path`(self, pts, close=False) L47-53
  - def `_text_item`(self, pos, text, height, rotation, color, center=False) L55-65
  - def `_build_one`(self, e, pen, color) L67-108
  - def `_build`(self, e) L110-127
  - def `add`(self, eid) L129-132
  - def `remove`(self, ids) L134-137
  - def `refresh`(self, ids=None) L139-141
  - def `rebuild`(self) L143-149
  - def `set_selection`(self, ids) L151-157
  - def `sync`(self) L159-163
  - def `draw_order`(self, ids, front=True) L165-170

## `archive/patches/aplicar_ajuste_janelas.py`  (98 linhas)
- def `transform`(text) L31-44
- def `wr`(path, data) L47-50
- def `main`(argv) L53-94
- const `TARGET` L10 = os.path.join('ui', 'via_dialog.py')
- const `TAG` L11 = '_ajustar_tamanho'
- const `METHODS` L13 = ' def _scroll(self, widget):\n sa = QScrollArea()\n sa.setWidgetResizable(True)\n sa.se...
- const `PLAIN` L15 = ((' self.resize(980, 720)\n', ' self.setMinimumSize(560, 360)\n self._ajustar_tamanho()...
- const `SECTION` L28 = re.compile('^ # -+ aba secoes\\r?\\n', re.M)

## `archive/patches/aplicar_assistente_fix.py`  (67 linhas)
- def `_p`(rel) L14-15
- def `_read`(rel) L18-19
- def `main`() L22-63
- const `ROOT` L7 = os.path.dirname(os.path.abspath(__file__))
- const `NEW_FILES` L8 = ['assistant/boot.py', 'assistant/llm_safety.py', 'assistant/tools_draw.py']
- const `PROMPTS` L9 = [('["call_" + t.name for t in tools]', '["call-" + t.name.replace("_", "-") for t in to...
- const `TEST_EDIT` L10 = [('assert ("call_" + t.name + " ::=") in g', 'assert ("call-" + t.name.replace("_", "-"...
- const `HOOK` L11 = '\n\n# extensoes do assistente: desenho por coordenadas, procedencia e protecao do back...

## `archive/patches/aplicar_basemap_menu.py`  (138 linhas)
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

## `archive/patches/aplicar_bloco1.py`  (172 linhas)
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

## `archive/patches/aplicar_bloco1_fixes.py`  (175 linhas)
- def `_p`(rel: str) -> str L46-47
- def `_log`(msg: str) -> None L50-56
- def `_read`(rel: str) L59-68
- def `_encode`(bom: bool, eol: str, tx: str) -> bytes L71-73
- def `plan`() L76-113
- def `reverter`() -> int L116-128
- def `main`() -> int L131-171
- const `ROOT` L7 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L8 = 'bloco1_fixes'
- const `NEW_FILES` L9 = ['ui/form_labels.py', 'tests/test_bloco1_fixes.py']
- const `EDITS` L14 = [('core/cogo_cmd.py', 'if pre not in used:', ' while "%s%d" % (pre, i) in used:', ' if ...

## `archive/patches/aplicar_bloco2.py`  (159 linhas)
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

## `archive/patches/aplicar_cmd_suggest.py`  (133 linhas)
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

## `archive/patches/aplicar_cogo_add.py`  (121 linhas)
- def `_p`(rel) L16-17
- def `_read`(rel) L20-25
- def `log`(msg) L28-34
- def `plan`() L37-69
- def `main`() L72-117
- const `ROOT` L10 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L11 = 'cogo_add'
- const `NEW_FILES` L12 = ['tests/test_cogo_add.py']
- const `EDITS` L13 = [('core/cogo.py', 'adder = call(model,', ' eid = model.add("point", [(float(x), float(y...

## `archive/patches/aplicar_cogo_cpoint_fix.py`  (211 linhas)
- def `read_file`(path) L12-14
- def `write_file`(path, content) L16-18
- def `apply_patch`(check_only=False, revert=False) L142-199
- def `main`() L201-208
- const `FILE` L8 = 'core/cogo_cmd.py'
- const `BAK_SUF` L9 = '.bak.cpointfix'
- const `ANCHORS` L22 = {'submit_old': ' def submit(self, text):\r\n t = (text or "").strip()\r\n if not t:\r\n...

## `archive/patches/aplicar_cogo_d1.py`  (147 linhas)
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

## `archive/patches/aplicar_cogo_d12.py`  (123 linhas)
- def `_p`(rel) L18-19
- def `_read`(rel) L22-27
- def `log`(msg) L30-36
- def `plan`() L39-71
- def `main`() L74-119
- const `ROOT` L12 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L13 = 'cogo_d12'
- const `NEW_FILES` L14 = ['ui/cogo_extra.py', 'tests/test_cogo_extra.py']
- const `EDITS` L15 = [('core/cogo.py', 'def resolve_layer(', 'def create(model, name, x, y, z=0.0, code="", ...

## `archive/patches/aplicar_cogo_d2.py`  (147 linhas)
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

## `archive/patches/aplicar_cogo_d3.py`  (141 linhas)
- def `_tbl`(h) L7-8
- def `_appid`(h) L9-16
- def `prel`(rel) L33-34
- def `log`(msg) L35-41
- def `read`(rel) L42-50
- def `plan`() L51-83
- def `encode`(bom, eol, tx) L84-86
- def `reverter`() L87-99
- def `main`() L100-139
- const `ROOT` L4 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L5 = 'cogo_d3'
- const `NEWFILES` L6 = ['core/hnor_grid.py', 'core/hnor_cmd.py', 'core/cogo_d3.py', 'tests/test_cogo_d3.py']
- const `EDITS` L17 = [('core/dxf2000.py', '_pt(w, 10, x, y, z)', '_pt(w, 10, x); _pt(w, 20, y); _pt(w, 30, z...

## `archive/patches/aplicar_cogo_d3_fix1.py`  (119 linhas)
- def `prel`(rel) L11-12
- def `log`(msg) L13-19
- def `read`(rel) L20-28
- def `plan`() L29-61
- def `encode`(bom, eol, tx) L62-64
- def `reverter`() L65-77
- def `main`() L78-117
- const `ROOT` L4 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L5 = 'cogo_d3_fix1'
- const `NEWFILES` L6 = ['core/cogo_d3.py', 'tests/test_cogo_d3_fix1.py']
- const `EDITS` L7 = [('main.py', 'cogo_d3.patch_dxf2000', 'hnor_cmd.install(win)', 'hnor_cmd.install(win)\n...

## `archive/patches/aplicar_cogo_fix2.py`  (118 linhas)
- def `_p`(rel) L17-18
- def `_read`(rel) L21-26
- def `log`(msg) L29-35
- def `plan`() L38-66
- def `main`() L69-114
- const `ROOT` L12 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L13 = 'cogo_fix2'
- const `EDITS` L14 = [('tests/test_cogo.py', '"0\\nSECTION\\n2\\nENTITIES\\n0\\nPOINT\\n8\\nX\\n10\\nabc', '...

## `archive/patches/aplicar_cogo_fix3.py`  (121 linhas)
- def `_p`(rel) L16-17
- def `_read`(rel) L20-25
- def `log`(msg) L28-34
- def `plan`() L37-69
- def `main`() L72-117
- const `ROOT` L10 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L11 = 'cogo_fix3'
- const `NEW_FILES` L12 = ['tests/test_cogo_apply_name.py']
- const `EDITS` L13 = [('ui/cogo_extra.py', 'C.find_attr(M, "apply", "applydrawing")', 'C.find_attr(M, "parse...

## `archive/patches/aplicar_cogo_fix4.py`  (117 linhas)
- def `_p`(rel) L16-17
- def `_read`(rel) L20-25
- def `log`(msg) L28-34
- def `plan`() L37-65
- def `main`() L68-113
- const `ROOT` L11 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L12 = 'cogo_fix4'
- const `EDITS` L13 = [('tests/test_cogo.py', 'def test_install_end_to_end_with_fakes(monkeypatch):', 'def te...

## `archive/patches/aplicar_cogo_fix5.py`  (130 linhas)
- def `_p`(rel) L18-19
- def `_read`(rel) L22-27
- def `log`(msg) L30-36
- def `plan`() L39-78
- def `main`() L81-126
- const `ROOT` L12 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L13 = 'cogo_fix5'
- const `NEW_FILES` L14 = ['ui/cogo_tools.py', 'tests/test_cogo_tools.py']
- const `EDITS` L15 = [('ui/cogo_install.py', None, ' X.patch_dxf_read(report)\n X.patch_viewport(win, report...

## `archive/patches/aplicar_cogo_fix6.py`  (124 linhas)
- def `_p`(rel) L19-20
- def `_read`(rel) L23-28
- def `log`(msg) L31-37
- def `plan`() L40-72
- def `main`() L75-120
- const `ROOT` L13 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L14 = 'cogo_fix6'
- const `NEW_FILES` L15 = ['ui/cogo_view.py', 'tests/test_cogo_view.py']
- const `EDITS` L16 = [('ui/cogo_tools.py', 'cogo_view as V', 'from core import cogo as C\n', 'from core impo...

## `archive/patches/aplicar_cogo_fix7.py`  (121 linhas)
- def `_p`(rel) L16-17
- def `_read`(rel) L20-25
- def `log`(msg) L28-34
- def `plan`() L37-69
- def `main`() L72-117
- const `ROOT` L10 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L11 = 'cogo_fix7'
- const `NEW_FILES` L12 = ['tests/test_cogo_view_missing.py']
- const `EDITS` L13 = [('ui/cogo_view.py', 'aviso: sem win.viewport (zoom maximo', ' vp = win.viewport\n cls ...

## `archive/patches/aplicar_cogo_osnap.py`  (122 linhas)
- def `_p`(rel) L17-18
- def `_read`(rel) L21-26
- def `log`(msg) L29-35
- def `plan`() L38-70
- def `main`() L73-118
- const `ROOT` L11 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L12 = 'cogo_osnap'
- const `NEW_FILES` L13 = ['tests/test_cogo_osnap.py']
- const `EDITS` L14 = [('ui/cogo_install.py', 'def _add_mode(', 'def _qt():\n', 'def _add_mode(st, name, mode...

## `archive/patches/aplicar_dimstyle.py`  (132 linhas)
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

## `archive/patches/aplicar_dimstyle_ui.py`  (132 linhas)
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

## `archive/patches/aplicar_dxf_appid.py`  (118 linhas)
- def `prel`(rel) L11-12
- def `log`(msg) L13-19
- def `read`(rel) L20-28
- def `plan`() L29-60
- def `encode`(bom, eol, tx) L61-63
- def `reverter`() L64-76
- def `main`() L77-116
- const `ROOT` L4 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L5 = 'dxf_appid'
- const `NEWFILES` L6 = ['core/dxf_appid.py', 'tests/test_dxf_appid.py']
- const `EDITS` L7 = [('main.py', 'dxf_appid.install', 'hnor_cmd.install(win)', 'hnor_cmd.install(win)\n fro...

## `archive/patches/aplicar_dxf_hatch.py`  (118 linhas)
- def `prel`(rel) L11-12
- def `log`(msg) L13-19
- def `read`(rel) L20-28
- def `plan`() L29-60
- def `encode`(bom, eol, tx) L61-63
- def `reverter`() L64-76
- def `main`() L77-116
- const `ROOT` L4 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L5 = 'dxf_hatch'
- const `NEWFILES` L6 = ['core/dxf_hatch.py', 'tests/test_dxf_hatch.py']
- const `EDITS` L7 = [('main.py', 'dxf_hatch.install', 'dxf_check.install_command(win)', 'dxf_check.install_...

## `archive/patches/aplicar_dxf_labels.py`  (118 linhas)
- def `prel`(rel) L11-12
- def `log`(msg) L13-19
- def `read`(rel) L20-28
- def `plan`() L29-60
- def `encode`(bom, eol, tx) L61-63
- def `reverter`() L64-76
- def `main`() L77-116
- const `ROOT` L4 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L5 = 'dxf_labels'
- const `NEWFILES` L6 = ['core/dxf_labels.py', 'tests/test_dxf_labels.py']
- const `EDITS` L7 = [('main.py', 'dxf_labels.install', 'dxf_appid.install()', 'dxf_appid.install()\n from c...

## `archive/patches/aplicar_dxf_labels2000.py`  (118 linhas)
- def `prel`(rel) L11-12
- def `log`(msg) L13-19
- def `read`(rel) L20-28
- def `plan`() L29-60
- def `encode`(bom, eol, tx) L61-63
- def `reverter`() L64-76
- def `main`() L77-116
- const `ROOT` L4 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L5 = 'dxf_labels2000'
- const `NEWFILES` L6 = ['core/dxf_labels2000.py', 'tests/test_dxf_labels2000.py']
- const `EDITS` L7 = [('main.py', 'dxf_labels2000.install', 'dxf_hatch.install()', 'dxf_hatch.install()\n fr...

## `archive/patches/aplicar_dxf_layer_fix2.py`  (133 linhas)
- def `prel`(rel) L26-27
- def `log`(msg) L28-34
- def `read`(rel) L35-43
- def `plan`() L44-75
- def `encode`(bom, eol, tx) L76-78
- def `reverter`() L79-91
- def `main`() L92-131
- const `ROOT` L4 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L5 = 'dxf_layer_fix2'
- const `NEWFILES` L6 = ['tests/test_dxf_layer_fix2.py']
- const `OBJECTS` L7 = 'w.p(0, "SECTION"); w.p(2, "OBJECTS")\n w.p(0, "DICTIONARY"); w.p(5, "C"); w.p(330, "0"...
- const `EDITS` L18 = [('core/dxf2000.py', 'w.p(390, "F")', 'w.p(2, n); w.p(70, 0); w.p(62, 7); w.p(6, "CONTI...

## `archive/patches/aplicar_dxf_tables.py`  (118 linhas)
- def `prel`(rel) L11-12
- def `log`(msg) L13-19
- def `read`(rel) L20-28
- def `plan`() L29-60
- def `encode`(bom, eol, tx) L61-63
- def `reverter`() L64-76
- def `main`() L77-116
- const `ROOT` L4 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L5 = 'dxf_tables'
- const `NEWFILES` L6 = ['core/dxf_tables.py', 'core/dxf_check.py', 'tests/test_dxf_tables.py', 'tests/test_dxf...
- const `EDITS` L7 = [('main.py', 'dxf_tables.install', 'dxf_labels.install_command(win)', 'dxf_labels.insta...

## `archive/patches/aplicar_edit2d.py`  (177 linhas)
- def `prel`(rel) L55-56
- def `logmsg`(msg) L59-65
- def `read`(rel) L68-76
- def `encode`(bom, eol, tx) L79-81
- def `plan`() L84-114
- def `reverter`() L117-129
- def `main`() L132-173
- const `ROOT` L5 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L6 = 'edit2d'
- const `NEW_FILES` L7 = ['ui/panel_names.py', 'ui/edit2d_menu.py', 'tests/test_edit2d_names.py']
- const `REQUIRES` L8 = ['main.py', 'core/cmd_catalog_extra.py', 'ui/ui_groups.py', 'core/break_cmd.py', 'core/...
- const `CAT_ANCHOR` L9 = ' "AP": "APPLOAD (carregar extensao .py)",'
- const `CAT_NEW` L10 = CAT_ANCHOR + '\n' + ' "BREAK": "Quebrar objeto em 1 ou 2 pontos (edicao 2D)",\n "BR": "...
- const `MAIN_ANCHOR` L37 = ' print("VitaCAD: JOIN indisponivel:", exc)'
- const `MAIN_NEW` L38 = MAIN_ANCHOR + '\n try:\n from ui import edit2d_menu\n edit2d_menu.install(win)\n except...
- const `EDITS` L49 = [('core/cmd_catalog_extra.py', '"EDIT2DDIAG"', CAT_ANCHOR, CAT_NEW), ('main.py', 'edit2...

## `archive/patches/aplicar_escala.py`  (55 linhas)
- def `main`() L15-51
- const `ROOT` L8 = os.path.dirname(os.path.abspath(__file__))
- const `LAYOUT_OPS_ADD` L10 = '\n\n# ---- escala por lista (v3.2) ----\nSCALE_LIST = [0.01, 0.1, 0.2, 0.5, 1, 2, 5, 1...
- const `EDITS` L12 = {'ui/paper_space.py': [('QMessageBox, QStackedWidget, QTabBar, QToolBar, QVBoxLayout, Q...

## `archive/patches/aplicar_exibicao.py`  (46 linhas)
- def `main`() L14-42
- const `ROOT` L8 = os.path.dirname(os.path.abspath(__file__))
- const `TARGET` L9 = os.path.join(ROOT, 'main.py')
- const `NEW_FILES` L10 = ['core/display_ops.py', 'ui/display_settings.py']
- const `EDITS` L11 = [(' win = VitaCADMainWindow()\n win.show()\n', ' win = VitaCADMainWindow()\n try: # exi...

## `archive/patches/aplicar_fantasma.py`  (137 linhas)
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

## `archive/patches/aplicar_gpkg.py`  (132 linhas)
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

## `archive/patches/aplicar_gpkg_1e.py`  (129 linhas)
- def `_p`(rel) L20-21
- def `_read`(rel) L24-29
- def `log`(msg) L32-38
- def `plan`() L41-77
- def `main`() L80-125
- const `ROOT` L14 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L15 = 'gpkg_1e'
- const `NEW_FILES` L16 = ['core/gpkg_generic.py', 'core/gpkg_generic_cmd.py', 'tests/test_gpkg_generic.py']
- const `EDITS` L17 = [('main.py', 'gpkg_generic_cmd.install(win)', ' win.show()\n', ' try: # GeoPackage 1E: ...

## `archive/patches/aplicar_gpkg_blocks.py`  (123 linhas)
- def `_p`(rel) L18-19
- def `_read`(rel) L22-27
- def `log`(msg) L30-36
- def `plan`() L39-71
- def `main`() L74-119
- const `ROOT` L12 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L13 = 'gpkg_blocks'
- const `NEW_FILES` L14 = ['core/gpkg_blocks.py', 'tests/test_gpkg_blocks.py']
- const `EDITS` L15 = [('core/gpkg_bridge.py', 'gpkg_blocks.insert_features', ' rep.skip({"hatch": "hachura",...

## `archive/patches/aplicar_gpkg_bridge.py`  (132 linhas)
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

## `archive/patches/aplicar_hatch2.py`  (103 linhas)
- def `p`(rel) L14-15
- def `log`(msg) L18-24
- def `plan`() L27-52
- def `reverter`() L55-64
- def `main`() L67-99
- const `ROOT` L5 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L6 = 'hatch2'
- const `NEWFILES` L7 = ['core/dxf_hatch2.py', 'tests/test_dxf_hatch2.py']
- const `OLD` L8 = 'win.show()'
- const `NEW` L9 = 'try:\n from core import dxf_hatch2\n dxf_hatch2.install()\n except Exception as exc:\n...
- const `MARK` L11 = 'dxf_hatch2.install()'

## `archive/patches/aplicar_hatch3.py`  (67 linhas)
- def `main`(argv) L13-63
- const `TAG` L8 = '# hatch3'
- const `BLOCK` L9 = '{i}try: ' + TAG + '\n{i} from core import dxf_hatch3\n{i} dxf_hatch3.install()\n{i}exc...

## `archive/patches/aplicar_ivf.py`  (295 linhas)
- def `log`(msg: str) L94-97
- def `sha256_file`(path: Path) -> str L100-105
- def `backup_file`(path: Path) -> Path L108-112
- def `restore_backup`(path: Path) -> bool L115-122
- def `check_anchor`(filepath: Path, anchor_old: str) -> bool L125-128
- def `apply_patch`(filepath: Path, anchor_old: str, anchor_new: str) -> bool L131-144
- def `revert_patch`(filepath: Path) -> bool L147-149
- def `create_new_files`(dry_run: bool=False) -> bool L152-162
- def `check_all`() -> bool L165-192
- def `apply_all`(dry_run: bool=False) -> bool L195-217
- def `revert_all`() -> bool L220-237
- def `compile_check`() -> bool L240-262
- def `main`() L265-291
- const `ROOT` L16 = Path(__file__).parent.resolve()
- const `BACKUP_SUFFIX` L17 = '.bak.ivf'
- const `LOG_FILE` L18 = ROOT / 'aplicar_ivf.log'
- const `NOVOS_ARQUIVOS` L24 = [('model/trafego.py', 'model/trafego.py'), ('core/trafego_cmd.py', 'core/trafego_cmd.py...
- const `ALTERACOES` L36 = [('main.py', ' try: # viaplacas\n from core import via_placas_cmd\n via_placas_cmd.inst...

## `archive/patches/aplicar_ivg.py`  (259 linhas)
- def `log`(msg: str) L65-68
- def `sha256_file`(path: Path) -> str L71-76
- def `backup_file`(path: Path) -> Path L79-83
- def `restore_backup`(path: Path) -> bool L86-93
- def `check_anchor`(filepath: Path, anchor_old: str) -> bool L96-99
- def `apply_patch`(filepath: Path, anchor_old: str, anchor_new: str) -> bool L102-115
- def `revert_patch`(filepath: Path) -> bool L118-120
- def `create_new_files`(dry_run: bool=False) -> bool L123-133
- def `check_all`() -> bool L136-161
- def `apply_all`(dry_run: bool=False) -> bool L164-184
- def `revert_all`() -> bool L187-202
- def `compile_check`() -> bool L205-227
- def `main`() L230-255
- const `ROOT` L16 = Path(__file__).parent.resolve()
- const `BACKUP_SUFFIX` L17 = '.bak.ivg'
- const `LOG_FILE` L18 = ROOT / 'aplicar_ivg.log'
- const `NOVOS_ARQUIVOS` L24 = [('model/via_persist.py', 'model/via_persist.py'), ('core/via_sinal_persist.py', 'core/...
- const `ALTERACOES` L34 = [('main.py', ' try: # viaquant\n from ui import via_quant_ui\n via_quant_ui.install(win...

## `archive/patches/aplicar_limpeza_testes.py`  (138 linhas)
- def `stub_guard`(text) L20-28
- def `_sub`(text, pares, marca) L31-38
- def `hgeo_test`(text) L41-61
- def `hgeo_core`(text) L64-65
- def `sync_test`(text) L68-71
- def `wr`(path, data) L78-81
- def `main`(argv) L84-134
- const `BLOCO` L14 = re.compile('(?m)^(for mod in \\[[^\\n]*\\]:\\n sys\\.modules\\[mod\\] = types\\.ModuleT...
- const `GUARDA` L15 = 'try: # usa o PySide6 real quando instalado; os modulos falsos so entram se nao houver ...
- const `TAG` L17 = '_REAL_QT'
- const `STEPS` L74 = (('tests/test_break.py', stub_guard), ('tests/test_cogo_cpoint_fix.py', stub_guard), ('...

## `archive/patches/aplicar_list.py`  (72 linhas)
- def `_read`(rel) L15-17
- def `main`() L20-68
- const `ROOT` L9 = os.path.dirname(os.path.abspath(__file__))
- const `NEW_FILES` L10 = ['core/list_ops.py', 'assistant/tools_list.py', 'ui/list_ui.py']
- const `REQUIRED` L11 = [(' win._doc_clean_fp = win._fingerprint()\n', ' try: # comando LIST + ferramenta list_...
- const `OPTIONAL` L12 = {'ui/file_ops.py': [(' from ui.print_dialog import PlotDialog\n self.commands.cancel(si...

## `archive/patches/aplicar_live_basemap.py`  (138 linhas)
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

## `archive/patches/aplicar_memorial_coords.py`  (139 linhas)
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

## `archive/patches/aplicar_mmq.py`  (354 linhas)
- def `log`(msg: str) L169-172
- def `sha256_file`(path: Path) -> str L175-180
- def `backup_file`(path: Path) -> Path L183-187
- def `restore_backup`(path: Path) -> bool L190-197
- def `check_anchor`(filepath: Path, anchor_old: str) -> bool L200-203
- def `apply_patch`(filepath: Path, anchor_old: str, anchor_new: str) -> bool L206-219
- def `revert_patch`(filepath: Path) -> bool L222-224
- def `create_new_files`(dry_run: bool=False) -> bool L227-237
- def `check_all`() -> bool L240-265
- def `apply_all`(dry_run: bool=False) -> bool L268-288
- def `revert_all`() -> bool L291-306
- def `compile_check`() -> bool L309-322
- def `main`() L325-350
- const `ROOT` L16 = Path(__file__).parent.resolve()
- const `BACKUP_SUFFIX` L17 = '.bak.mmq'
- const `LOG_FILE` L18 = ROOT / 'aplicar_mmq.log'
- const `ALTERACOES` L24 = [('model/mmq.py', ' def add_distance(self, from_idx: int, to_idx: int, distance: float,...
- const `NOVOS_ARQUIVOS` L164 = [('tests/test_mmq.py', 'tests/test_mmq.py')]

## `archive/patches/aplicar_mundo_utm.py`  (133 linhas)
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

## `archive/patches/aplicar_osnap.py`  (133 linhas)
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

## `archive/patches/aplicar_pedit.py`  (132 linhas)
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

## `archive/patches/aplicar_pointstyle.py`  (140 linhas)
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

## `archive/patches/aplicar_pointstyle_fix1.py`  (129 linhas)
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

## `archive/patches/aplicar_pointstyle_fix2.py`  (133 linhas)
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

## `archive/patches/aplicar_polish_1d.py`  (118 linhas)
- def `_p`(rel) L16-17
- def `_read`(rel) L20-25
- def `log`(msg) L28-34
- def `plan`() L37-66
- def `main`() L69-114
- const `ROOT` L11 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L12 = 'polish_1d'
- const `EDITS` L13 = [('ui/qt_messages.py', '"QFont::setPointSize', ' "QWindowsWindow::setGeometry: Unable t...

## `archive/patches/aplicar_prompt_basemaps_pdf.py`  (184 linhas)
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

## `archive/patches/aplicar_qt_msgs.py`  (37 linhas)
- def `main`() L11-33
- const `ROOT` L6 = os.path.dirname(os.path.abspath(__file__))
- const `TARGET` L7 = os.path.join(ROOT, 'main.py')
- const `EDITS` L8 = [(' app = QApplication(sys.argv)\n', ' try: # silencia avisos inofensivos do Qt (ui/qt_...

## `archive/patches/aplicar_quadro_props.py`  (129 linhas)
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

## `archive/patches/aplicar_rtk_2g1.py`  (125 linhas)
- def `_p`(rel) L20-21
- def `_read`(rel) L24-29
- def `log`(msg) L32-38
- def `plan`() L41-73
- def `main`() L76-121
- const `ROOT` L14 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L15 = 'rtk_2g1'
- const `NEW_FILES` L16 = ['core/rtk_tools.py', 'core/rtk_tools_cmd.py', 'tests/test_rtk_tools.py']
- const `EDITS` L17 = [('main.py', 'rtk_tools_cmd.install(win)', ' win.show()\n', ' try: # RTKLIB 2G-1: confi...

## `archive/patches/aplicar_rtk_2g2.py`  (129 linhas)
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

## `archive/patches/aplicar_rtk_2g2b.py`  (129 linhas)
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

## `archive/patches/aplicar_rtk_dedup.py`  (129 linhas)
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

## `archive/patches/aplicar_rtk_posimp.py`  (129 linhas)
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

## `archive/patches/aplicar_selecao.py`  (64 linhas)
- def `main`(argv) L12-60
- const `TAG` L7 = '# selecao'
- const `BLOCK` L8 = '{i}try: ' + TAG + '\n{i} from core import selection_tools\n{i} selection_tools.install...

## `archive/patches/aplicar_space_v2.py`  (100 linhas)
- def `_p`(rel, base=ROOT) L17-18
- def `log`(msg) L21-27
- def `_rb`(path) L30-32
- def `main`() L35-96
- const `ROOT` L12 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L13 = 'space_v2'
- const `FILES` L14 = ['ui/space_key.py', 'tests/test_space_key.py']

## `archive/patches/aplicar_traceback_fix.py`  (250 linhas)
- def `log`(msg) L91-96
- def `atomic_write`(path, text) L99-110
- def `backup`(path) L113-117
- def `compila`(arquivos) L120-130
- def `conteudo_arquivo`(path) L133-134
- def `ja_aplicado`(texto, ancora_depois) L137-138
- def `aplicar_um`(arquivo_rel, ancora_antes, ancora_depois, acao, conteudo_inserir, check) L141-190
- def `reverter`() L193-206
- def `_arquivos_patch`() L209-214
- def `main`(argv) L217-246
- const `TAG` L25 = 'traceback_fix'
- const `ROOT` L26 = Path(__file__).resolve().parent
- const `LOG_PATH` L27 = ROOT / ('aplicar_%s.log' % TAG)
- const `PATCHES` L32 = [('model/trafego.py', 'return [f"Veículo inválido. Use: {\', \'.join([v.value for v in ...

## `archive/patches/aplicar_tudo.py`  (115 linhas)
- def `fix_selection`(text) L24-29
- def `fix_test`(text) L32-39
- def `fix_main`(text) L42-49
- def `wr`(path, data) L55-58
- def `main`(argv) L61-111
- const `OLD_CB` L11 = 'r = antigo(*a, **k) if callable(antigo) else None'
- const `NEW_CB` L12 = 'r = antigo(*a, **k) if (callable(antigo) and (a or k)) else None'
- const `TEST_BODY` L13 = 'def test_command_manager_names_exist_in_real_source():\n import pathlib\n src = (pathl...
- const `TEST_RE` L18 = re.compile('^def test_command_manager_names_exist_in_real_source\\(\\):\\r?\\n(?:(?:[ \...
- const `TAG` L19 = '# sync'
- const `BLOCK` L20 = '{i}try: ' + TAG + '\n{i} from core import command_sync\n{i} command_sync.install(win)\...
- const `STEPS` L52 = (('core/selection_tools.py', fix_selection, False), ('tests/test_via_cmd.py', fix_test,...

## `archive/patches/aplicar_uid.py`  (47 linhas)
- def `main`() L16-43
- const `ROOT` L9 = os.path.dirname(os.path.abspath(__file__))
- const `TARGET` L10 = os.path.join(ROOT, 'ui', 'file_ops.py')
- const `NEW_FILES` L11 = ['core/provenance.py', 'core/uid_ops.py', 'ui/uid_ui.py']
- const `EDITS` L13 = [('NEW_ALIASES = {"NEW", "QNEW", "NOVO"}\n', 'NEW_ALIASES = {"NEW", "QNEW", "NOVO"}\n\n...

## `archive/patches/aplicar_v.py`  (309 linhas)
- def `log`(msg: str) L98-101
- def `sha256_file`(path: Path) -> str L104-109
- def `sha256_dir`(path: Path) -> str L112-122
- def `backup_file`(path: Path) -> Path L125-129
- def `restore_backup`(path: Path) -> bool L132-139
- def `check_anchor`(filepath: Path, anchor_old: str) -> bool L142-145
- def `apply_patch`(filepath: Path, anchor_old: str, anchor_new: str) -> bool L148-161
- def `revert_patch`(filepath: Path) -> bool L164-166
- def `create_new_files`(dry_run: bool=False) -> bool L169-182
- def `check_all`() -> bool L185-210
- def `apply_all`(dry_run: bool=False) -> bool L213-233
- def `revert_all`() -> bool L236-251
- def `compile_check`() -> bool L254-277
- def `main`() L280-305
- const `ROOT` L16 = Path(__file__).parent.resolve()
- const `BACKUP_SUFFIX` L17 = '.bak.v'
- const `LOG_FILE` L18 = ROOT / 'aplicar_v.log'
- const `NOVOS_ARQUIVOS` L24 = [('assistente/cad_suite/', 'assistente/cad_suite/'), ('assistente/integration.py', 'ass...
- const `ALTERACOES` L36 = [('main.py', ' try: # trafego_diag (Bloco IV-F - diagnóstico, embrulho mais externo)\n ...

## `archive/patches/aplicar_vi.py`  (323 linhas)
- def `log`(msg: str) L129-132
- def `sha256_file`(path: Path) -> str L135-140
- def `backup_file`(path: Path) -> Path L143-147
- def `restore_backup`(path: Path) -> bool L150-157
- def `check_anchor`(filepath: Path, anchor_old: str) -> bool L160-163
- def `apply_patch`(filepath: Path, anchor_old: str, anchor_new: str) -> bool L166-179
- def `revert_patch`(filepath: Path) -> bool L182-184
- def `create_new_files`(dry_run: bool=False) -> bool L187-197
- def `check_all`() -> bool L200-225
- def `apply_all`(dry_run: bool=False) -> bool L228-248
- def `revert_all`() -> bool L251-266
- def `compile_check`() -> bool L269-291
- def `main`() L294-319
- const `ROOT` L16 = Path(__file__).parent.resolve()
- const `BACKUP_SUFFIX` L17 = '.bak.vi'
- const `LOG_FILE` L18 = ROOT / 'aplicar_vi.log'
- const `NOVOS_ARQUIVOS` L24 = [('tests/test_help_cobertura.py', 'tests/test_help_cobertura.py')]
- const `ALTERACOES` L31 = [('core/help.py', '"""VitaCAD - dicionario centralizado de ajuda (AJUDA/HELP)."""\nfrom...

## `archive/patches/aplicar_via.py`  (107 linhas)
- def `p`(rel) L14-15
- def `log`(msg) L18-24
- def `encode`(bom, eol, tx) L27-29
- def `plan`() L32-57
- def `reverter`() L60-69
- def `main`() L72-103
- const `ROOT` L5 = os.path.dirname(os.path.abspath(__file__))
- const `TAG` L6 = 'via'
- const `NEWFILES` L7 = ['model/via_param.py', 'core/via_cmd.py', 'tests/test_via_param.py', 'tests/test_via_cm...
- const `OLD` L8 = 'win.show()'
- const `NEW` L9 = 'try:\n from core import via_cmd\n via_cmd.install(win)\n except Exception as exc:\n pr...
- const `MARK` L11 = 'via_cmd.install(win)'

## `archive/patches/aplicar_viadialog.py`  (63 linhas)
- def `wr`(path, data) L12-15
- def `main`(argv) L18-59
- const `TAG` L7 = '# viadialog'
- const `BLOCK` L8 = '{i}try: ' + TAG + '\n{i} from ui import via_dialog\n{i} via_dialog.install(win)\n{i}ex...

## `archive/patches/aplicar_viahatch.py`  (63 linhas)
- def `main`(argv) L11-59
- const `TAG` L6 = '# viahatch'
- const `BLOCK` L7 = '{i}try: ' + TAG + '\n{i} from core import via_hatch_faixas\n{i} via_hatch_faixas.insta...

## `archive/patches/aplicar_viaquant.py`  (64 linhas)
- def `wr`(path, data) L12-15
- def `main`(argv) L18-60
- const `TAG` L7 = '# viaquant'
- const `BLOCK` L8 = '{i}try: ' + TAG + '\n{i} from ui import via_quant_ui\n{i} via_quant_ui.install(win)\n{...

## `archive/patches/aplicar_viasinal.py`  (65 linhas)
- def `wr`(path, data) L13-16
- def `main`(argv) L19-61
- const `TAG` L7 = '# viasinal'
- const `BLOCK` L8 = '{i}try: ' + TAG + '\n{i} from core import via_sinal_cmd\n{i} via_sinal_cmd.install(win...
- const `NEEDED` L10 = ('core/via_sinal_cmd.py', 'model/via_sinal.py', 'model/via_quant.py', 'core/via_cmd.py')

## `archive/patches/aplicar_viasinal_diag.py`  (65 linhas)
- def `wr`(path, data) L13-16
- def `main`(argv) L19-61
- const `TAG` L7 = '# viasinaldiag'
- const `BLOCK` L8 = '{i}try: ' + TAG + '\n{i} from core import via_sinal_diag\n{i} via_sinal_diag.install(w...
- const `NEEDED` L10 = ('core/via_sinal_diag.py',)

## `archive/patches/aplicar_width_guard.py`  (40 linhas)
- def `main`() L11-36
- const `ROOT` L6 = os.path.dirname(os.path.abspath(__file__))
- const `TARGET` L7 = os.path.join(ROOT, 'main.py')
- const `EDITS` L8 = [(' win.show()\n', ' try: # largura dos paineis laterais (ui/width_guard.py)\n from ui ...

## `archive/patches/aplicar_zoom_longe.py`  (133 linhas)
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

## `archive/patches/fix_install.py`  (20 linhas)
- const `new_content` L5 = content[:-1] + '\n\ndef install(win):\n """Instala o comando CERTIFICACAO no gerenciado...

## `archive/patches/fix_install2.py`  (20 linhas)
- const `new_content` L5 = content[:-1] + '\n\ndef install(win):\n """Instala o comando CERTIFICACAO no gerenciado...

## `archive/patches/fix_install3.py`  (9 linhas)
- const `new_content` L5 = content[:-1] + '\n\ndef install(win):\n """Instala o comando CERTIFICACAO no gerenciado...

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

## `assistente/blocos_nativos.py`  (414 linhas)
- def `_carregar_biblioteca`() -> Dict[str, Any] L22-29
- def `_geometria_bloco`(nome: str) -> List[Dict[str, Any]] L40-67
- def `_geometria_esquadria`(params: Dict) -> List[Dict] L70-96
- def `_geometria_louca`(params: Dict) -> List[Dict] L99-108
- def `_geometria_estrutura`(params: Dict) -> List[Dict] L111-120
- def `_geometria_fundacao`(params: Dict) -> List[Dict] L123-132
- def `_geometria_eletrica`(params: Dict) -> List[Dict] L135-143
- def `_geometria_hidraulica`(params: Dict) -> List[Dict] L146-148
- def `criar_bloco_nativo`(model, nome: str, ponto_base: Tuple[float, float]=(0, 0), rotacao: float=0.0, escala: float=1.0) -> Optional[str] L155-215
- def `_transformar_ponto`(p, x0, y0, cos_r, sin_r, escala) L218-223
- def `inserir_bloco_com_auditoria`(win, nome: str, insercao: Tuple[float, float], rotacao: float=0.0, parede: str='') -> List[str] L226-261
- def `listar_blocos`() -> List[Dict[str, Any]] L264-277
- def `buscar_blocos_por_categoria`(categoria: str) -> List[Dict] L280-281
- def `buscar_blocos_por_regra`(regra_id: str) -> List[Dict] L284-285
- def `executar`(win, rest: str) -> List[str] L302-371
- def `install`(win) L374-410
- const `BIBLIOTECA_PATH` L19 = os.path.join(os.path.dirname(__file__), 'cad_suite', 'config', 'biblioteca_blocos.json')
- const `BIBLIOTECA` L32 = _carregar_biblioteca()
- const `BLOCOS_POR_NOME` L33 = {b['nome']: b for b in BIBLIOTECA.get('blocos', [])}
- const `HELP_BLOCOS` L292 = '\nBLOCOS ASSISTENTE:\n BLOCOS LISTA -- lista todos os 28 blocos\n BLOCOS CATEGORIA <ca...

## `assistente/decision_log_persist.py`  (297 linhas)
- class `DecisionLogPersist`() L36-96
  - self.* no __init__: `projeto`, `caminho`, `log`
  - def `__init__`(self, projeto: str) L39-43
  - def `_carregar`(self) -> None L45-54
  - def `_salvar`(self) -> None L56-70
  - def `registrar`(self, tipo: str, regra: str, pedido: str, posicao_assistente: str, decisao_final: str, status_ficha: str, termo: bool=False) -> Dict[str, Any] L72-79
  - def `obter_todas`(self) -> List[Dict[str, Any]] L81-82
  - def `obter_por_regra`(self, regra_id: str) -> List[Dict[str, Any]] L84-85
  - def `obter_por_tipo`(self, tipo: str) -> List[Dict[str, Any]] L87-88
  - def `exportar_json`(self) -> str L90-91
  - def `limpar`(self) -> None L93-96
- def `_caminho_log`(projeto: str) -> Path L21-29
- def `obter_log`(projeto: str) -> DecisionLogPersist L106-110
- def `limpar_logs_ativos`() -> None L113-114
- def `hook_after_new`(win) L121-124
- def `hook_before_import`(win, path, kind='open') L127-130
- def `hook_after_import`(win, path, kind='open') L133-135
- def `hook_after_save`(win, path) L138-141
- def `executar`(win, rest: str) -> List[str] L160-239
- def `install`(win) L242-294
- const `_logs_ativos` L103 = {}
- const `HELP_DECISION_LOG` L148 = '\nDECISION_LOG:\n DECISION_LOG NOVO <projeto> -- inicia novo log\n DECISION_LOG REGIST...

## `assistente/dsl_renderer.py`  (327 linhas)
- def `_camada`(model, nome_dsl: str, cor: Optional[int]=None) -> str L42-49
- def `_ponto_para_tupla`(p) -> Tuple[float, float] L52-54
- def `render_polilinha_fechada`(model, el: Dict[str, Any], camada_nome: str, offset_parede: Optional[float]=None) -> List[str] L61-82
- def `render_retangulo`(model, el: Dict[str, Any], camada_nome: str) -> List[str] L85-110
- def `render_bloco`(model, el: Dict[str, Any], camada_nome: str, biblioteca_blocos: Dict[str, Any]) -> List[str] L113-141
- def `render_cota`(model, el: Dict[str, Any], camada_nome: str) -> List[str] L144-165
- def `render_texto`(model, el: Dict[str, Any], camada_nome: str) -> List[str] L168-187
- def `render_hachura`(model, el: Dict[str, Any], camada_nome: str) -> List[str] L190-195
- def `render_dsl`(model, dsl: Dict[str, Any], biblioteca_blocos: Optional[Dict]=None) -> List[str] L212-265
- def `_carregar_biblioteca_blocos`() -> Dict[str, Any] L268-278
- def `install`(win) L285-317
- const `TIPO_MAPEAMENTO` L16 = {'polilinha_fechada': 'polyline', 'retangulo': 'rectangle', 'bloco': 'insert', 'cota': ...
- const `LAYER_PADRAO` L25 = {'LOTE': 'LOTE', 'PAREDE_EXT': 'PAREDE_EXT', 'PAREDE_INT': 'PAREDE_INT', 'ESQUADRIA': '...
- const `RENDERERS` L202 = {'polilinha_fechada': render_polilinha_fechada, 'retangulo': render_retangulo, 'bloco':...

## `assistente/integration.py`  (390 linhas)
- def `tool_analisar_pedido`(texto: str) -> Dict[str, Any] L30-47
- def `tool_verificar_viabilidade`(programa: Dict[str, Any], lote: List[float], recuos: Dict[str, float]) -> Dict[str, Any] L50-69
- def `tool_auditar_ambiente`(amb: Dict[str, Any]) -> Dict[str, Any] L72-83
- def `tool_auditar_caso_uc001`() -> Dict[str, Any] L86-98
- def `tool_propor_correcoes`(apontamentos: List[Dict[str, Any]]) -> Dict[str, Any] L101-112
- def `tool_aplicar_correcao`(proposta_id: str, aceite: bool) -> Dict[str, Any] L115-134
- def `tool_orcar`(dsl: Dict[str, Any], bdi_pct: float=25.0) -> Dict[str, Any] L137-149
- def `tool_gerar_dsl_uc001`() -> Dict[str, Any] L152-167
- def `tool_registrar_decisao`(tipo: str, regra: str, pedido: str, posicao_assistente: str, decisao_final: str, status_ficha: str, termo: bool=False) -> Dict[str, Any] L170-187
- def `_detectar_lacunas`(texto: str) -> List[M.Lacuna] L194-208
- def `_erro_tool`(nome: str, exc: Exception) -> Dict[str, Any] L211-218
- def `executar_assistente`(win, rest: str) -> List[str] L239-324
- def `install`(win) L331-390
- const `HELP_ASSISTENTE_TOOLS` L225 = '\nASSISTENTE TOOLS (suíte assistente_cad_suite):\n analisar_pedido <texto>\n verificar...

## `assistente/cad_suite/modules/auditoria.py`  (50 linhas)
- def `auditar_ambiente`(amb: dict) -> FichaAuditoria L6-22
- def `auditar_circulacao`(largura_corredor: float) -> FichaAuditoria L25-28
- def `auditar_uc001`() -> FichaAuditoria L31-43
- def `consolidar`(*fichas: FichaAuditoria) -> FichaAuditoria L46-50

## `assistente/cad_suite/modules/correcao_assistida.py`  (44 linhas)
- class `PropostaCorrecao`() L7-14
  - atributos de classe: `impacto = field(default_factory=list)`; `risco = 'baixo'`; `reversivel = True`; `aceita = False`
- def `gerar_propostas`(apontamentos: List[dict]) -> List[PropostaCorrecao] L27-37
- def `aplicar`(proposta: PropostaCorrecao, snapshot: dict, aplicar_fn: Callable) -> dict L40-44
- const `CATALOGO` L17 = {'R-003': ['ampliar quarto tomando área vizinha', 'reorientar layout', 'reduzir program...

## `assistente/cad_suite/modules/decision_log.py`  (29 linhas)
- class `DecisionLog`() L7-29
  - self.* no __init__: `projeto`, `decisoes`
  - def `__init__`(self, projeto: str) L8-10
  - def `registrar`(self, tipo: str, regra: str, pedido: str, posicao_assistente: str, decisao_final: str, status_ficha: str, termo: bool=False) -> None L12-25
  - def `to_json`(self) -> str L27-29

## `assistente/cad_suite/modules/fatico.py`  (36 linhas)
- def `saudacao`() -> str L3-4
- def `parafrese`(entrada: str) -> str L7-8
- def `anunciar_etapa`(etapa: str) -> str L11-12
- def `perguntar_lacuna`(lacuna: str, sugestao: str) -> str L15-17
- def `reprovar`(regra: str, minimo: str, alternativa: str) -> str L20-22
- def `entrega`(resumo: str, pendencias: int) -> str L25-30
- def `termo_dispensa`(data_hora: str) -> str L33-36

## `assistente/cad_suite/modules/inferencia.py`  (40 linhas)
- class `ResultadoInferencia`() L9-15
  - atributos de classe: `parafrese = ''`; `lacunas = field(default_factory=list)`; `premissas = field(default_factory=list)`; `viavel = False`; `ficha = field(default_factory=FichaAuditoria)`; `mensagens = field(default_factory=list)`
- def `pipeline`(entrada: str, detectar_lacunas: Callable, adotar_premissas: Callable, verificar_viabilidade: Callable, dimensionar: Callable, auditar: Callable) -> ResultadoInferencia L18-40

## `assistente/cad_suite/modules/modelos.py`  (66 linhas)
- class `Status`(Enum) L7-11
  - atributos de classe: `APROVADO = 'aprovado'`; `ALERTA = 'alerta'`; `REPROVADO = 'reprovado'`; `PENDENTE = 'pendente'`
- class `Premissa`() L15-19
- class `Lacuna`() L23-25
- class `Verificacao`() L29-34
  - atributos de classe: `detalhe = ''`; `coordenada = None`
- class `FichaAuditoria`() L38-51
  - atributos de classe: `verificacoes = field(default_factory=list)`
  - def `add`(self, v: Verificacao) -> None L41-42
  - def `resumo`(self) -> dict L44-48
  - def `tem_reprovado`(self) -> bool L50-51
- class `RegistroTreino`() L55-66
  - atributos de classe: `lacunas = field(default_factory=list)`; `premissas = field(default_factory=list)`; `raciocinio = field(default_factory=list)`; `verificacoes_aplicadas = field(default_factory=list)`; `pendencias_usuario = field(default_factory=list)`; `resultado = ''`; `saida_dsl = ''`; `requer_confirmacao_humana = True`

## `assistente/cad_suite/modules/orcamento.py`  (65 linhas)
- def `contar_blocos`(dsl: dict, prefixo: str) -> int L14-21
- def `_area_poligono`(v) L24-30
- def `_perimetro_poligono`(v) L33-39
- def `extrair_quantidades`(dsl: dict, pe_direito: float=2.6) -> dict L42-52
- def `orcamento`(qt: dict, bdi_pct: float=25.0) -> dict L55-65
- const `PRECOS_REF` L7 = {'alvenaria_m2': 180.0, 'laje_vb': 18500.0, 'cobertura_m2': 250.0, 'porta_un': 450.0, '...

## `assistente/cad_suite/modules/regras.py`  (106 linhas)
- def `_v`(regra, criterio, ok, detalhe) L5-6
- def `r001_iluminacao`(area_piso: float, area_janela: float) -> Verificacao L9-13
- def `r002_ventilacao`(area_piso: float, area_abertura: float) -> Verificacao L16-19
- def `r_banheiro_ventilacao`(area_abertura: float, exaustao_mecanica: bool=False) -> Verificacao L22-30
- def `r003_dormitorio`(area: float, menor_dim: float) -> Verificacao L33-36
- def `r004_banheiro`(area: float) -> Verificacao L39-40
- def `r005_corredor`(largura: float) -> Verificacao L43-44
- def `r015_escada`(piso: float, espelho: float) -> Verificacao L47-51
- def `r022_porta_pcd`(vao_livre: float) -> Verificacao L54-56
- def `r031_laje`(lx_m: float, h_cm: float) -> Verificacao L59-61
- def `r038_pilar`(menor_dim_cm: float) -> Verificacao L64-65
- def `r046_iluminacao_eletrica`(area_m2: float) -> float L68-75
- def `r047_tug_por_perimetro`(perimetro_m: float) -> int L78-81
- def `r060_pressao_max`(kpa: float) -> Verificacao L84-85
- def `r060_pressao_min`(kpa: float) -> Verificacao L88-89
- def `r063_declividade_esgoto`(dn_mm: float, decl_pct: float) -> Verificacao L92-95
- def `r078_fossa_septica`(n: int, c: float, tfp: float, k: float, lfx: float) -> float L98-100
- def `r094_raio_minimo`(v_kmh: float, raio_m: float, e: float=0.08, f: float=0.15) -> Verificacao L103-106

## `assistente/cad_suite/modules/viabilidade.py`  (22 linhas)
- class `Programa`() L6-8
  - atributos de classe: `fator_circulacao = 0.15`
- def `verificar_programa`(programa: Programa, lote: tuple, recuos: dict) -> dict L11-22

## `assistente/cad_suite/scripts/build_zip.py`  (12 linhas)
- const `ROOT` L5 = pathlib.Path(__file__).resolve().parents[1]
- const `OUT` L6 = ROOT.parent / 'assistente_cad_suite.zip'

## `assistente/cad_suite/tests/run_tests.py`  (135 linhas)
- def `checar`(teste_id, cond, msg) L17-20
- def `_intersecta`(r1, r2) L23-26
- def `_ret_pilar`(p) L29-32
- def `run_pipeline_dummy`() L35-52
- def `run_caso`(t) L55-114
- def `test_auditoria_uc001`() L117-121
- def `main`() L124-131
- const `FALHAS` L13 = []
- const `SUITE` L14 = pathlib.Path(__file__).resolve().parents[1]

## `assistente/cad_suite/tests/test_regras.py`  (93 linhas)
- def `test_r001_reprova_janela_insuficiente`() L10-12
- def `test_r001_aprova_duas_janelas`() L15-17
- def `test_banheiro_nao_usa_regra_geral`() L20-24
- def `test_banheiro_ventilacao_036_aprova`() L27-28
- def `test_banheiro_ventilacao_insuficiente`() L31-32
- def `test_banheiro_exaustao_mecanica_alerta`() L35-37
- def `test_r003_aprova_quarto_13_5`() L40-41
- def `test_r003_reprova_menor_dimensao`() L44-45
- def `test_r005_corredor`() L48-50
- def `test_r015_blondel`() L53-55
- def `test_r031_laje`() L58-60
- def `test_r046_iluminacao_eletrica`() L63-65
- def `test_r047_tug`() L68-69
- def `test_r060_limites`() L72-74
- def `test_r063_declividade`() L77-79
- def `test_r078_fossa`() L82-83
- def `test_r094_raio`() L86-88
- def `test_auditoria_uc001_sem_reprovados`() L91-93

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

## `core/array_cmd.py`  (474 linhas)
- class `_Pt`() L17-25
  - def `__init__`(self, x, y) L18-19
  - def `x`(self) L21-22
  - def `y`(self) L24-25
- class `ArraySession`() L68-391
  - self.* no __init__: `cm`, `array_type`, `path_count`, `align_path`
  - def `__init__`(self, cm) L69-77
  - def `_sync`(self) L79-83
  - def `prompt`(self) L85-93
  - def `begin`(self) L95-101
  - def `on_point`(self, p) L103-139
  - def `submit`(self, text) L141-332
  - def `execute`(self) L334-388
  - def `_finish`(self) L390-391
- def `mkpt`(x, y) L28-33
- def `xy`(p) L36-39
- def `num`(text) L42-46
- def `fmt`(v) L49-50
- def `set_pick`(cm, on) L53-61
- def `_log`(cm, msg) L64-65
- def `_patch_shapes`() L394-406
- def `install`(win) L409-474
- const `ARRAY_NAMES` L11 = {'ARRAY', 'AR'}
- const `RECT_WORDS` L12 = {'R', 'RECTANGULAR', 'RETANGULAR'}
- const `POLAR_WORDS` L13 = {'P', 'POLAR'}
- const `PATH_WORDS` L14 = {'PA', 'PATH', 'CAMINHO'}

## `core/array_ops.py`  (154 linhas)
- def `array_rectangular`(entities, base_pt, rows, cols, row_dist, col_dist) L9-40
- def `array_polar`(entities, center_pt, count, angle_fill) L43-83
- def `array_path`(entities, path_pts, count, align=True) L86-154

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

## `core/break_cmd.py`  (325 linhas)
- class `_Pt`() L15-23
  - def `__init__`(self, x, y) L16-17
  - def `x`(self) L19-20
  - def `y`(self) L22-23
- class `BreakSession`() L66-239
  - self.* no __init__: `cm`
  - def `__init__`(self, cm) L67-69
  - def `_sync`(self) L71-82
  - def `prompt`(self) L84-90
  - def `begin`(self) L92-98
  - def `on_point`(self, p) L100-134
  - def `submit`(self, text) L136-171
  - def `execute`(self) L173-236
  - def `_finish`(self) L238-239
- def `mkpt`(x, y) L26-31
- def `xy`(p) L34-37
- def `num`(text) L40-44
- def `fmt`(v) L47-48
- def `set_pick`(cm, on) L51-59
- def `_log`(cm, msg) L62-63
- def `_patch_shapes`() L242-257
- def `install`(win) L260-325
- const `BREAK_NAMES` L11 = {'BREAK', 'BR'}
- const `ALL_WORDS` L12 = {'ALL', 'TODOS'}

## `core/break_ops.py`  (226 linhas)
- def `break_line`(line_pts, break_pts) L8-66
- def `break_arc`(arc_pts, break_pts) L69-111
- def `break_circle`(circle_pts, radius, break_pts) L114-144
- def `break_polyline`(poly_pts, break_pts, closed) L147-189
- def `break_entity`(entity, break_pts) L192-226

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

## `core/chamfer_cmd.py`  (389 linhas)
- class `_Pt`() L19-27
  - def `__init__`(self, x, y) L20-21
  - def `x`(self) L23-24
  - def `y`(self) L26-27
- class `ChamferSession`() L72-306
  - self.* no __init__: `cm`, `trim_mode`, `multiple`
  - def `__init__`(self, cm) L73-78
  - def `_sync`(self) L80-85
  - def `prompt`(self) L87-95
  - def `begin`(self) L97-103
  - def `on_point`(self, p) L105-135
  - def `submit`(self, text) L137-207
  - def `execute`(self) L209-285
  - def `replace_polyline_segment`(self, poly_entity, new_seg) L287-300
  - def `confirm`(self) L302-303
  - def `_finish`(self) L305-306
- def `mkpt`(x, y) L30-35
- def `xy`(p) L38-41
- def `num`(text) L44-48
- def `fmt`(v) L51-54
- def `set_pick`(cm, on) L57-65
- def `_log`(cm, msg) L68-69
- def `_patch_shapes`() L309-321
- def `install`(win) L324-389
- const `CHAMFER_NAMES` L11 = {'CHAMFER', 'CHA', 'CHANFRO'}
- const `DIST_WORDS` L12 = {'D', 'DISTANCE', 'DISTANCIA', 'D1', 'D2'}
- const `MULTIPLE_WORDS` L13 = {'M', 'MULTIPLE', 'MULTIPLO'}
- const `POLYLINE_WORDS` L14 = {'P', 'POLYLINE', 'POLI', 'POLILINHA'}
- const `TRIM_WORDS` L15 = {'T', 'TRIM', 'APARAR'}
- const `UNDO_WORDS` L16 = {'U', 'UNDO', 'DESFAZER'}

## `core/chamfer_ops.py`  (169 linhas)
- def `chamfer_lines`(line1_pts, pick1, line2_pts, pick2, dist1, dist2=None) L8-128
- def `chamfer_line_polyline`(line_pts, pick_line, poly_pts, pick_poly, dist1, dist2=None) L131-146
- def `chamfer_polyline_polyline`(poly1_pts, pick1, poly2_pts, pick2, dist1, dist2=None) L149-169

## `core/cmd_catalog_extra.py`  (104 linhas)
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

## `core/cogo.py`  (496 linhas)
- class `_SP`() L44-51
  - atributos de classe: `z = 0.0`; `code = ''`; `desc = ''`; `ids = field(default_factory=list)`
- def `norm`(n) L24-25
- def `find_attr`(obj, *targets) L28-34
- def `call`(obj, *targets) L37-40
- def `_real_sp_class`(model=None) L54-70
- def `sp_class`(model=None) L73-77
- def `sp_dict`(model) L80-86
- def `is_point`(e) L89-90
- def `new_cp`(**kw) L93-96
- def `point_entities`(model) L99-100
- def `next_number`(model) L103-104
- def `_free_name`(used, base) L107-111
- def `ensure`(model, sp_cls=None) L114-157
- def `resolve_layer`(model, name) L160-183
- def `create`(model, name, x, y, z=0.0, code='', desc='', layer=LAYER_DEFAULT, sp_cls=None) L186-212
- def `remove`(model, name) L215-223
- def `set_attrs`(model, name, attrs=None, z_ortho=None, **fields) L226-241
- def `style`(model) L244-250
- def `parse_style`(tokens) L253-285
- def `marker_spec`(kind, size) L288-300
- def `label_lines`(model, e, st) L303-320
- def `render_point`(adapter, e, pen, color, qt) L323-352
- def `_san`(v) L356-357
- def `dxf_records`(model) L360-383
- def `dxf_inject`(text, records) L386-395
- def `parse_dxf_points`(text) L398-456
- def `_autotype`(v) L459-465
- def `apply_dxf_points`(model, pts) L468-484
- def `diag_lines`(model) L487-496
- const `APPID` L17 = 'VITACAD_COGO'
- const `LAYER_DEFAULT` L18 = 'TOPOPONTOS'
- const `MARKERS` L19 = ('cruz', 'x', 'ponto', 'circulo', 'quadrado', 'cruzcirculo')
- const `FIELDS` L20 = ('numero', 'nome', 'cota', 'desc', 'cod')
- const `DEFAULT_STYLE` L21 = {'marker': 'cruz', 'size': 10.0, 'labels': 'auto', 'fields': ['nome', 'cota'], 'auto_li...

## `core/cogo_cmd.py`  (562 linhas)
- class `PointSession`() L251-410
  - def `__init__`(self, cm, win) L252-254
  - def `prompt`(self) L256-258
  - def `begin`(self) L260-265
  - def `_next_name`(self) L267-291
  - def `create`(self, x, y, z=None) L293-307
  - def `on_point`(self, p) L309-311
  - def `submit`(self, text) L313-407
  - def `confirm`(self) L409-410
- class `PickSession`() L413-463
  - def `__init__`(self, cm, win) L414-415
  - def `begin`(self) L417-427
  - def `on_point`(self, p) L429-451
  - def `submit`(self, text) L453-460
  - def `confirm`(self) L462-463
- def `_rect`(x, y, w, h) L26-31
- def `_selected_points`(win) L34-36
- def `_ids_for`(win, tokens) L39-46
- def `_fmt_row`(r) L49-52
- def `_zoom`(win, rs) L55-63
- def `cmd_list`(win, args) L66-109
- def `_find_target`(win, token) L112-120
- def `_parse_edit`(args) L123-131
- def `cmd_edit`(win, args) L134-170
- def `cmd_group`(win, args) L173-211
- def `cmd_conv`(win, args) L214-237
- def `cmd_table`(win, args) L240-245
- def `register_names`() L466-471
- def `install`(win) L474-562
- const `NAMES` L10 = {'CPOINT', 'CPEDIT', 'CPLIST', 'CPGROUP', 'CPCONV', 'CPTABLE'}
- const `ARG_NAMES` L11 = {'CPOINT', 'CPEDIT', 'CPLIST', 'CPGROUP', 'CPCONV', 'CPTABLE'}
- const `OPT_RX` L12 = re.compile('^(z|cota|cod|codigo|desc|descricao|nome|prefixo)\\s*=\\s*(.*?)$', re.I)
- const `NUM_SPLIT` L13 = re.compile('[;,\\s]+')
- const `PURE_NUM_RX` L15 = re.compile('^[+-]?\\d+(\\.\\d+)?$')
- const `HELP` L16 = {'CPOINT': 'CPOINT [Z=cota] [COD=codigo] [DESC=texto] [NOME=exato] [PREFIXO=prefixo] - ...
- const `HANDLERS` L248 = {'CPLIST': cmd_list, 'CPEDIT': cmd_edit, 'CPGROUP': cmd_group, 'CPCONV': cmd_conv, 'CPT...

## `core/cogo_d3.py`  (123 linhas)
- def `_plain`(v) L10-11
- def `sync`(model) L14-20
- def `point_props`(sp) L23-37
- def `spec_extra`(extra) L40-53
- def `same_extra`(sp, sv) L56-64
- def `apply_extra`(model, name, sv) L67-89
- def `patch_dxf2000`(module=None) L92-123
- const `EPS` L7 = 1e-06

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

## `core/command_manager.py`  (1054 linhas)
- class `CommandManager`(QObject) L86-1054
  - atributos de classe: `request_import = Signal()`; `request_export = Signal()`
  - self.* no __init__: `_cmd`, `_step`, `_pts`, `_sel`, `_preview`, `_undo`, `_redo`, `_off_dist`, `_off_a`, `_off_target`, `_mirror_p1`, `_hatch_pattern`, `_hatch_angle`, `_hatch_spacing`, `_dim_target`
  - def `__init__`(self, state, model, adapter, scene, viewport, cli) L90-109
  - def `push_undo`(self) L111-112
  - def `pop_undo`(self) L114-116
  - def `start`(self, token) L118-161
  - def `_prompt`(self) L163-167
  - def `_finish`(self, msg=None) L169-178
  - def `cancel`(self, silent=False) L180-181
  - def `repeat_last`(self) L183-187
  - def `confirm`(self) L189-196
  - def `submit`(self, text) L198-381
  - def `_confirm_command`(self) L383-432
  - def `on_point`(self, p) L434-645
  - def `_accept_value`(self, val) L647-659
  - def `on_selection`(self, rect, crossing) L661-668
  - def `import_dxf`(self, path) L670-681
  - def `export_dxf`(self, path) L683-689
  - def `_push_undo`(self) L691-695
  - def `undo`(self) L697-704
  - def `redo`(self) L706-713
  - def `_cursor_dir`(self) L715-720
  - def `_linear_kind`(self, p1, p2, q) L722-724
  - def `_linear_value`(self, kind, p1, p2) L726-731
  - def `_clear_preview`(self) L733-736
  - def `_update_preview`(self) L738-790
  - def `_handle_projectmode`(self, token) L793-826
  - def `_handle_certificacao`(self, token) L828-877
  - def `_handle_trafego`(self, token) L879-1054
- def `_t`(p) L82-83
- const `ALIASES` L15 = {'L': 'LINE', 'LINE': 'LINE', 'PL': 'PLINE', 'PLINE': 'PLINE', 'C': 'CIRCLE', 'CIRCLE':...
- const `UNSUPPORTED` L45 = set()
- const `SELECT_CMDS` L46 = {'ERASE', 'MOVE', 'COPY', 'ROTATE', 'MIRROR', 'TRIM', 'EXTEND'}
- const `LINEAR_DIMS` L47 = {'DIMLINEAR', 'DIMALIGNED'}
- const `RADIAL_DIMS` L48 = {'DIMRADIUS', 'DIMDIAMETER'}
- const `PROMPTS` L50 = {('LINE', 0): 'Specify first point:', ('LINE', 1): 'Specify next point or [Undo]:', ('P...

## `core/command_sync.py`  (422 linhas)
- def `parse_table`(src=None) L179-189
- def `short_desc`(text) L195-198
- def `norm`(s) L201-203
- def `alias_map`() L206-211
- def `wrap_catalog`(orig) L215-248
- def `_tables_alias`() L252-263
- def `_resolve_to_canonical`(H, cmd: str) -> str L266-280
- def `wrap_help`(H, orig) L283-342
- def `_find_menu`(mb, key) L346-351
- def `attach_menus`(win) L354-371
- def `diag_lines`(win) L374-386
- def `install`(win) L389-422
- const `TABLE_SRC` L15 = '# canon | aliases | categoria | ajuda ("" = usa a ajuda ja existente do canonico)\nHAT...
- const `MENUS` L155 = (('topografia', 'CogoPoints', (('CPOINT', 'Criar ponto...'), ('CPEDIT', 'Editar ponto.....
- const `HIDDEN` L176 = {'DXF2000', 'DXFR2000'}
- const `ROWS` L192 = parse_table()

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

## `core/diag_sistema.py`  (223 linhas)
- def `try_import`(module_name: str) -> Tuple[bool, str] L103-109
- def `run_diagnostics`(verbose: bool=False) -> Dict[str, any] L112-145
- def `format_diagnostics`(results: Dict[str, any], show_ok: bool=False) -> List[str] L148-190
- def `install`(win) L193-223
- const `MODULES_TO_CHECK` L13 = [('ui.qt_messages', 'Filtro mensagens Qt', False), ('ui.display_settings', 'Exibição ad...
- const `CORE_MODULES` L92 = [('ui.main_window_ext', 'Janela principal'), ('cad_viewport', 'Viewport'), ('core.comma...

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

## `core/divide_cmd.py`  (325 linhas)
- class `_Pt`() L18-26
  - def `__init__`(self, x, y) L19-20
  - def `x`(self) L22-23
  - def `y`(self) L25-26
- class `DivideMeasureSession`() L69-234
  - self.* no __init__: `cm`, `cmd_name`, `value`, `use_block`, `block_name`
  - def `__init__`(self, cm, cmd_name) L70-76
  - def `_sync`(self) L78-89
  - def `prompt`(self) L91-98
  - def `begin`(self) L100-106
  - def `on_point`(self, p) L108-128
  - def `submit`(self, text) L130-171
  - def `execute`(self) L173-231
  - def `_finish`(self) L233-234
- def `mkpt`(x, y) L29-34
- def `xy`(p) L37-40
- def `num`(text) L43-47
- def `fmt`(v) L50-51
- def `set_pick`(cm, on) L54-62
- def `_log`(cm, msg) L65-66
- def `_patch_shapes`() L237-249
- def `install`(win) L252-325
- const `DIVIDE_NAMES` L11 = {'DIVIDE', 'DIV', 'DIVIDIR'}
- const `MEASURE_NAMES` L12 = {'MEASURE', 'MEA', 'MED', 'MEDIR'}
- const `BLOCK_WORDS` L13 = {'B', 'BLOCK', 'BLOCO'}
- const `YES_WORDS` L14 = {'S', 'SIM', 'Y', 'YES'}
- const `NO_WORDS` L15 = {'N', 'NAO', 'NÃO', 'NO'}

## `core/divide_ops.py`  (176 linhas)
- def `divide_entity`(entity_pts, entity_kind, segments) L8-77
- def `measure_entity`(entity_pts, entity_kind, length) L80-176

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

## `core/dxf2000.py`  (795 linhas)
- class `_W`() L17-31
  - self.* no __init__: `out`, `h`
  - def `__init__`(self) L18-20
  - def `p`(self, code, val) L22-24
  - def `handle`(self) L26-28
  - def `text`(self) L30-31
- def `_f`(v) L34-35
- def `_pt`(w, code, x, y, z=0.0) L38-41
- def `_san`(v) L44-45
- def `_xdata_cogopoint`(w, e, cp) L48-59
- def `_dimstyle`(w, name, scale=1.0, txt=2.5, arrow=2.5, gap=0.8, exo=1.0, exe=1.5, dli=6.0, dec=2, arrow_first=None, arrow_second=None, arrow_leader=None, arrow_angular=None, arrow_continue=None, arrow_baseline=None, arrow_ordinate=None) L62-108
- def `_geom_in_block`(w, e, owner) L111-130
- def `_dimension`(w, e, owner, blkname, style) L133-203
- def `dumps`(model, style_name='VITACAD', style_kw=None) -> str L206-388
- def `_entity`(w, e, owner, blocks, block_handles) L391-472
- def `_hatch`(w, e, owner) L475-517
- def `save`(path, model) L520-523
- def `_apply_dimstyle_terminators`(model, name, terminators) L526-564
- def `_pairs`(text) L567-574
- def `loads`(text, model) L577-790
- def `load`(path, model) L793-795
- const `NL` L14 = chr(10)

## `core/dxf_appid.py`  (143 linhas)
- def `_pairs`(text) L14-21
- def `_join`(pairs, nl, tail) L24-26
- def `appids_used`(text) L29-35
- def `ensure_appids`(text) L38-83
- def `_safe`(fn, text) L86-91
- def `_find`(obj, *targets) L94-101
- def `install`(report=None) L104-143
- const `_depth` L11 = [0]

## `core/dxf_check.py`  (200 linhas)
- def `_pairs`(text) L14-19
- def `_hex`(v) L22-26
- def `check_text`(text) L29-138
- def `check_file`(path) L141-150
- def `report`(path, limit=25) L153-163
- def `install_command`(win) L166-200
- const `TABLES9` L10 = ['VPORT', 'LTYPE', 'LAYER', 'STYLE', 'VIEW', 'UCS', 'APPID', 'DIMSTYLE', 'BLOCK_RECORD']
- const `REFCODES` L11 = ('330', '340', '350', '390')

## `core/dxf_hatch.py`  (222 linhas)
- def `_pairs`(text) L14-21
- def `_join`(pairs, nl, tail) L24-25
- def `_k`(p) L28-29
- def `_f`(v) L32-33
- def `_hatch_spans`(ps) L36-47
- def `_first`(ent, code, default=None) L50-54
- def `_is_broken`(ent) L57-67
- def `_rebuild`(ent) L70-105
- def `fix_hatches`(text) L108-121
- def `check_hatches`(text) L124-176
- def `_safe`(text) L179-184
- def `install`(report=None) L187-222

## `core/dxf_hatch2.py`  (142 linhas)
- def `_pairs`(text) L16-23
- def `_join`(ps, nl, tail) L26-28
- def `fix_solid`(text) L31-51
- def `_fix_entity`(ent) L54-71
- def `check_solid`(text) L74-97
- def `safe`(text) L100-105
- def `install`(report=None) L108-142
- const `PATTERN_ONLY` L13 = {'52', '41', '77', '78', '79', '53', '43', '44', '45', '46'}

## `core/dxf_hatch3.py`  (161 linhas)
- def `_pairs`(text) L18-26
- def `_join`(ps, nl, trail) L29-31
- def `_fix_entity`(ent) L34-62
- def `fix_hatches`(text) L65-83
- def `safe`(text) L86-90
- def `_fix_file`(path) L93-108
- def `_wrap_dumps`(fn) L111-116
- def `_wrap_save`(fn) L119-126
- def `_candidates`() L129-134
- def `install`(verbose=True) L137-161
- const `PATTERN_ONLY` L14 = ('52', '41', '77', '78')
- const `SKIP_WORDS` L15 = ('hatch', 'check', 'table', 'label', 'appid', 'read', 'cmd', 'fix')

## `core/dxf_hatch_read.py`  (344 linhas)
- def `_norm`(s) L17-18
- def `_find`(obj, name) L21-25
- def `_pairs`(text) L28-33
- def `_f`(x, d=0.0) L36-40
- def `_entities`(ps) L43-61
- def `_arc_points`(cx, cy, r, a0, a1, ccw, n=24) L64-72
- def `_ellipse_points`(cx, cy, mx, my, ratio, a0, a1, ccw, n=24) L75-85
- def `parse_hatch`(ent) L88-159
- def `parse_hatches`(text) L162-172
- def `sanitize_for_loads`(text) L175-206
- def `_ensure_layer`(model, drawing, dxfread, name) L209-227
- def `create_hatch`(model, h, drawing=None, dxfread=None) L230-256
- def `_wrap_parse`(orig) L259-269
- def `_wrap_apply`(orig, dxfread) L272-303
- def `_wrap_loads`(orig) L306-311
- def `install`(verbose=True) L314-344

## `core/dxf_labels.py`  (328 linhas)
- def `config_path`() L20-21
- def `get_cfg`() L24-33
- def `save_cfg`() L36-44
- def `_cogo`() L47-49
- def `_pairs`(text) L52-59
- def `_join`(pairs, nl, tail) L62-63
- def `_k`(ps, i) L66-67
- def `label_text`(cp, fields) L70-83
- def `collect`(model, cfg=None) L86-101
- def `text_records`(items) L104-108
- def `_section_end`(ps, name) L111-116
- def `ensure_layer`(ps, name=LAYER) L119-141
- def `set_header`(ps, var, code, value) L144-152
- def `process`(text, model, cfg=None) L155-181
- def `_find`(obj, *targets) L184-190
- def `cleanup_on_import`(model) L193-198
- def `install`(report=None) L201-255
- def `run`(args) L265-296
- def `install_command`(win) L299-328
- const `LAYER` L14 = 'TOPO_PONTOS_TXT'
- const `DEFAULTS` L15 = {'rotulos': True, 'altura': 2.0, 'pdmode': None, 'pdsize': None}
- const `_depth` L16 = [0]
- const `_state` L17 = {'cfg': None}
- const `HELP` L258 = ['DXFPONTOS [STATUS] | ROTULOS=ON|OFF | ALTURA=<unid> | PDMODE=<0-4,32,64 somados|AUTO>...

## `core/dxf_labels2000.py`  (209 linhas)
- def `_DL`() L13-15
- def `_pairs`(text) L18-25
- def `_join`(pairs, nl, tail) L28-29
- def `_k`(p) L32-33
- def `_hex`(v) L36-40
- def `_handles`(ps) L43-50
- def `_section`(ps, name) L53-58
- def `_model_space_handle`(ps) L61-74
- def `_layer_table`(ps) L77-85
- def `process_r2000`(text, model, cfg=None) L88-187
- def `install`(report=None) L190-209

## `core/dxf_native.py`  (617 linhas)
- class `_W`() L18-32
  - self.* no __init__: `out`, `h`
  - def `__init__`(self) L19-21
  - def `p`(self, c, v) L23-25
  - def `hn`(self) L27-29
  - def `text`(self) L31-32
- def `_f`(v) L35-36
- def `_pt`(w, code, x, y, z=0.0) L39-42
- def `_san`(v) L45-46
- def `_xdata_cogopoint`(w, e, cp) L49-60
- def `_write_dimstyle_from_model`(w, st) L63-109
- def `_dimstyle`(w, name, scale=1.0, txt=2.5, arrow=2.5, gap=0.8, exo=1.0, exe=1.5, dli=6.0, dec=2, arrow_first=None, arrow_second=None, arrow_leader=None, arrow_angular=None, arrow_continue=None, arrow_baseline=None, arrow_ordinate=None, line_color='BYLAYER', text_color='BYLAYER', text_bold=False, text_italic=False, font='Arial', text_placement='above', ext_offset=1.0, ext_overshoot=1.5, suppress_ext1=False, suppress_ext2=False, decimals=2, unit_scale=1.0, prefix='', suffix='', angle_unit='deg', angle_decimals=0, zero_suppress='none', decimal_sep='.', thousands_sep='', rounding=0.0, force_text_inside=False, layer='COTAS', description='') L111-134
- def `_geom_in_block`(w, e, owner) L137-156
- def `_text_mid`(e) L159-164
- def `_dimension`(w, e, owner, blkname, style) L167-225
- def `geom_unit`(dx, dy) L228-230
- def `_get_point_style_pdmode_pdsize`(model) L233-243
- def `dumps`(model, style_name='VITACAD', style_kw=None) -> str L246-427
- def `_plain`(w, e, owner, bh) L430-491
- def `_hatch`(w, e, owner) L494-516
- def `save`(path, model, style_name='VITACAD', style_kw=None) L519-522
- def `_pairs`(text) L525-532
- def `loads`(text, model) L535-612
- def `load_dimensions`(path, model) L615-617
- const `NL` L15 = chr(10)

## `core/dxf_read.py`  (591 linhas)
- class `DxfReadError`(ValueError) L21-22
- class `Prim`() L26-35
  - atributos de classe: `pts = field(default_factory=list)`; `radius = 0.0`; `closed = False`; `text = ''`; `height = 0.0`; `rotation = 0.0`; `layer = '0'`; `aci = None`
- class `Drawing`() L39-43
  - atributos de classe: `layers = field(default_factory=dict)`; `prims = field(default_factory=list)`; `stats = field(default_factory=dict)`; `dimstyles = field(default_factory=list)`
- class `_Ent`() L78-105
  - atributos de classe: `__slots__ = ('kind', 'c', 'verts')`
  - self.* no __init__: `kind`, `c`, `verts`
  - def `__init__`(self, kind) L81-84
  - def `get`(self, code, default=None) L86-90
  - def `f`(self, code, default=0.0) L92-99
  - def `i`(self, code, default=0) L101-102
  - def `all`(self, code) L104-105
- class `_Ctx`() L243-246
  - self.* no __init__: `prims`
  - def `__init__`(self, blocks, stats, kinds) L244-246
- def `decode_bytes`(raw: bytes) -> str L46-56
- def `read_file`(path) -> str L59-61
- def `_pairs`(text) L64-75
- def `_split`(pairs, start) L108-120
- def `_group`(ents) L123-138
- def `aci_to_hex`(n: int) -> str L146-157
- def `clean_text`(s: str, mtext: bool=False) -> str L160-172
- def `_est_width`(text, h) L175-176
- def `mat_mul`(m2, m1) L182-186
- def `mat_pt`(m, p) L189-190
- def `_arc_pts`(cx, cy, r, a0, a1) L193-198
- def `bulge_points`(p1, p2, b, step_deg=5.0) L201-218
- def `_poly_from_verts`(verts, closed) L221-232
- def `_dedupe`(pts) L235-240
- def `_aci_of`(e, inherit) L249-255
- def `_convert`(e, ctx, M, layer_ctx, aci_ctx, depth) L258-419
- def `parse`(text: str) -> Drawing L422-486
- def `parse_file`(path) -> Drawing L489-490
- def `apply`(drawing: Drawing, model) -> dict L496-551
- def `_parse_dimstyle_record`(e) L554-578
- def `summary_lines`(stats: dict) -> list L581-591
- const `MAX_DEPTH` L16 = 8
- const `MAX_MINSERT` L17 = 5000
- const `SKIP_SILENT` L18 = {'ATTDEF', 'SEQEND', 'VERTEX', 'BLOCK', 'ENDBLK', 'ENDSEC', 'EOF'}
- const `_ACI_BASE` L141 = {1: '#FF0000', 2: '#FFFF00', 3: '#00FF00', 4: '#00FFFF', 5: '#0000FF', 6: '#FF00FF', 7:...
- const `_ACI_SV` L143 = [(1, 1), (0.5, 1), (1, 0.65), (0.5, 0.65), (1, 0.5), (0.5, 0.5), (1, 0.3), (0.5, 0.3), ...
- const `IDENT` L179 = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
- const `_LT_OK` L493 = {'CONTINUOUS', 'DASHED', 'HIDDEN', 'CENTER', 'DASHDOT', 'PHANTOM', 'DOTTED'}

## `core/dxf_tables.py`  (245 linhas)
- def `_pairs`(text) L15-22
- def `_join`(pairs, nl, tail) L25-26
- def `_k`(p) L29-30
- def `_hex`(v) L33-37
- def `_handles`(ps) L40-47
- def `_bounds`(ps) L50-67
- def `_vport`(h, bounds) L70-82
- def `_table`(name, th, count, records=()) L85-90
- def `_ltype`(h, name) L93-95
- def `_appid`(h, name) L98-99
- def `_dimstyle_table`(th, rh) L102-117
- def `fix_r2000`(text) L120-215
- def `_safe`(text) L218-223
- def `install`(report=None) L226-245
- const `CANON` L12 = ['VPORT', 'LTYPE', 'LAYER', 'STYLE', 'VIEW', 'UCS', 'APPID', 'DIMSTYLE', 'BLOCK_RECORD']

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

## `core/gpkg_bridge.py`  (661 linhas)
- class `Report`() L43-80
  - self.* no __init__: `_extra_warn`
  - def `__init__`(self) L44-46
  - def `bump`(self, table, key, n=1) L48-50
  - def `skip`(self, kind, n=1) L52-53
  - def `warn`(self, msg) L55-59
  - def `note`(self, msg) L61-63
  - def `lines`(self) L65-77
  - def `text`(self) L79-80
- def `_js`(obj) L35-36
- def `_now`() L39-40
- def `_dedupe`(pts, closed=False) L84-92
- def `_finite`(pts) L95-96
- def `_orient`(a, b, c) L99-100
- def `_self_intersects`(pts) L103-116
- def `_cols`(e, kind, uid) L119-121
- def `ensure_uids`(model) L124-141
- def `_survey`(model) L144-145
- def `entity_features`(e, rep) L149-233
- def `layers_meta`(model) L236-245
- def `ensure_std_layers`(gp) L248-265
- def `_update_rows`(gp, table, items) L268-274
- def `_delete_rows`(gp, table, fids) L277-281
- def `export_model`(model, gp, sync=False) L284-383
- def `_num`(x, default=0.0) L387-392
- def `_props`(raw, rep, where) L395-403
- def `_spec`(table, f, rep) L406-466
- def `read_specs`(gp, rep) L469-492
- def `_same`(e, s) L495-509
- def `plan_import`(model, gp, mode='merge') L512-550
- def `_ensure_layer`(model, name, meta_layers) L553-561
- def `_create`(model, s) L564-577
- def `_stamp`(e, uid, origin, created, used) L580-590
- def `apply_import`(model, items, mode='merge', cad_layers=None) L593-661
- const `PRIMARY` L26 = ('vc_parcelas', 'vc_limites', 'vc_pontos', 'vc_textos')
- const `ALL_TABLES` L27 = PRIMARY + ('vc_vertices',)
- const `CIRCLE_SEGMENTS` L28 = 72
- const `ARC_SEGMENTS` L29 = 64
- const `MAX_CROSS_CHECK` L30 = 600
- const `EPS` L31 = 1e-09
- const `MAX_WARNINGS` L32 = 40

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

## `core/gpkg_generic.py`  (426 linhas)
- class `GenericError`(Exception) L22-23
- class `Report`() L50-72
  - def `__init__`(self) L51-52
  - def `warn`(self, msg) L53-57
  - def `note`(self, msg) L58-60
  - def `lines`(self) L61-69
  - def `bumpk`(self, kind, what, n=1) L70-72
- def `_norm`(s) L24-27
- def `_num`(v) L28-35
- def `_name`(v) L36-41
- def `_attr`(v) L42-49
- def `guess_mapping`(columns) L73-90
- def `list_layers`(gp) L91-98
- def `layer_lines`(gp) L99-114
- def `parse_options`(tokens, columns=None) L115-158
- def `explode_geometry`(g, rep=None, where='') L159-189
- def `_finite_pts`(pts) L190-191
- def `_has_survey`(model) L192-193
- def `_unique`(name, taken) L194-200
- def `_layer_name`(table, opts) L201-203
- def `plan_layer`(model, gp, table, opts=None, path='') L204-318
- def `apply_plan`(model, plan) L319-356
- def `_safe_col`(name, taken) L357-367
- def `export_points`(model, gp, table=EXPORT_TABLE) L368-426
- const `STD_COLS` L6 = {'fid', 'geom', 'uid', 'kind', 'layer_cad', 'origin', 'created', 'props', 'parcela_uid'...
- const `GUESS` L8 = {'name': ('nome', 'name', 'ponto', 'pto', 'pt', 'id', 'label', 'identificador', 'numero...
- const `OPT_KEYS` L14 = {'nome': 'name', 'z': 'z', 'cota': 'z', 'codigo': 'code', 'desc': 'desc', 'descricao': ...
- const `MODES` L16 = ('atualizar', 'pular', 'novo')
- const `TIPOS` L17 = ('pontos', 'linhas', 'poligonos')
- const `EPS` L18 = 1e-09
- const `MAX_WARN` L19 = 30
- const `EXPORT_TABLE` L20 = 'pontos_topograficos'
- const `BASE_COLS` L21 = ('nome', 'cota', 'codigo', 'descricao')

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

## `core/help.py`  (583 linhas)
- def `_merge_help`(source: dict, prefix: str='') L422-432
- def `get_help`(command=None) L455-476
- def `format_help_entry`(cmd: str, entry: dict | str) -> str L479-490
- def `list_all_help`() -> list[str] L493-518
- def `get_lacunas`() -> list[str] L521-534
- def `get_help_cmd`(cmd_manager) L537-555
- def `install_help`(win) L558-583
- const `CORE_HELP` L16 = {'LINE': {'modo': 'linha', 'exemplo': 'LINE (clique p1, p2... Enter)', 'descricao': 'Cr...
- const `ALL_HELP` L420 = {}

## `core/hgeohnor.py`  (554 linhas)
- class `GTXGrid`() L38-195
  - self.* no __init__: `n_lon`, `n_lat`, `lon_min`, `lat_min`, `delta_lon`, `delta_lat`, `data_ns`, `data_ew`, `loaded`
  - def `__init__`(self) L41-50
  - def `load_gtx`(self, filepath: str) -> bool L52-137
  - def `interpolate_bilinear`(self, lon: float, lat: float) -> Tuple[float, float] L139-195
- class `HGeoHNOR`() L198-374
  - self.* no __init__: `grade_path`, `gtx_grid`, `crs_grade`, `_carregado`
  - def `__init__`(self, grade_path: str='') L201-212
  - def `carregar`(self, grade_path: str) -> bool L214-234
  - def `esta_carregado`(self) -> bool L236-237
  - def `_utm_para_latlon`(self, x: float, y: float, fuso: int=23, hemisferio: str='S') -> Tuple[float, float] L239-249
  - def `_latlon_para_utm`(self, lon: float, lat: float) -> Tuple[float, float, int] L251-265
  - def `_obter_fuso_utm`(self, x: float, y: float) -> int L267-274
  - def `converter`(self, x: float, y: float, z_elip: float, fuso: int=None) -> float L276-323
  - def `converter_lote`(self, pontos: List[Tuple[float, float, float]], fuso: int=None) -> List[float] L325-327
  - def `validar_com_pontos_ibge`(self, pontos_validacao: List[dict]) -> dict L329-374
- def `get_hgeohnor`(grade_path: str='') -> HGeoHNOR L381-388
- def `converter_elip_para_orto`(x: float, y: float, z_elip: float, grade_path: str='') -> float L391-394
- def `aplicar_hgeohnor_em_cogopoints`(model, grade_path: str='') -> int L397-439
- def `criar_pontos_validacao_ibge_exemplo`() -> List[dict] L442-469
- def `diag_hgeohnor`(model, grade_path: str='') -> List[str] L473-499
- def `cmd_hgeohnor`(win, args) L508-554
- const `_instancia_global` L378 = None
- const `HELP_HGEOHNOR` L503 = {'HGEOHNOR': 'HGEOHNOR CARREGAR <arquivo.gtx> | CONVERTER x y z_elip [fuso] | APLICAR [...

## `core/hnor_cmd.py`  (278 linhas)
- def `_split`(args) L23-31
- def `_model`() L34-41
- def `_crs`(win, opts) L44-65
- def `_ll`(e, n, crs) L68-70
- def `_num`(s) L73-74
- def `cmd_carregar`(win, args) L77-104
- def `cmd_status`(win, args) L107-122
- def `cmd_converter`(win, args) L125-140
- def `cmd_aplicar`(win, args) L143-190
- def `cmd_validar`(win, args) L193-222
- def `cmd_limpar`(win, args) L225-231
- def `run`(win, args) L238-247
- def `install`(win) L250-278
- const `NAMES` L10 = {'HGEOHNOR'}
- const `HELP` L11 = ['HGEOHNOR CARREGAR <pasta|arquivo> - le as grades hgeoHNOR do IBGE (fatores-conversao,...
- const `_STATE` L20 = {'model': None}
- const `SUBS` L234 = {'CARREGAR': cmd_carregar, 'STATUS': cmd_status, 'DIAG': cmd_status, 'CONVERTER': cmd_c...

## `core/hnor_grid.py`  (316 linhas)
- class `HnorError`(ValueError) L23-24
- class `OutOfGrid`(HnorError) L27-28
- class `HnorGrid`() L39-81
  - def `__init__`(self, name, lon0, lat_top, dlon, dlat, nx, ny, values, path='') L40-45
  - def `lon_span`(self) L48-49  @property
  - def `lat_min`(self) L52-53  @property
  - def `extent`(self) L55-56
  - def `_node`(self, ix, iy) L58-60
  - def `contains`(self, lon, lat) L62-64
  - def `at`(self, lon, lat) L66-77
  - def `stats`(self) L79-81
- class `Region`() L146-148
  - def `__init__`(self, name, grid, sigma=None, polygon=None) L147-148
- class `HnorModel`() L151-181
  - self.* no __init__: `regions`, `sources`
  - def `__init__`(self) L152-154
  - def `add`(self, region) L156-157
  - def `pick`(self, lon, lat) L159-166
  - def `factor`(self, lon, lat) L168-177
  - def `ortho`(self, h, lon, lat) L179-181
- def `_fold`(s) L31-32
- def `norm_lon`(lon) L35-36
- def `load_xyz`(path, name=None) L84-120
- def `load_polygon`(path) L123-132
- def `in_polygon`(lon, lat, poly) L135-143
- def `discover`(folder) L184-202
- def `build`(spec) L205-216
- def `config_path`() L219-220
- def `save_config`(spec, path=None) L223-228
- def `load_config`(path=None) L231-236
- def `_num`(s) L239-241
- def `parse_validation_csv`(path) L244-286
- def `validate`(model, rows, tol=0.05) L289-316
- const `CONFIG_NAME` L18 = 'hgeohnor.json'
- const `NODATA` L19 = (-9999.0, -99999.0, 9999.0, 99999.0, -88.8888)
- const `CONVENTION` L20 = 'HN = h - fator (fator = valor interpolado na grade hgeoHNOR)'

## `core/importers.py`  (109 linhas)
- def `_num`(tok, default=0.0) L18-22
- def `parse_points`(text, order='PNEZD', delim=',', skip_header=True) L25-55
- def `parse_gsi`(text) L58-92
- def `export_points`(points, order='PNEZD', delim=',', decimals=3) L95-102
- def `detect_format`(text, filename='') L105-109
- const `ORDERS` L7 = {'PNEZD': ('name', 'n', 'e', 'z', 'desc'), 'PENZD': ('name', 'e', 'n', 'z', 'desc'), 'P...

## `core/join_cmd.py`  (294 linhas)
- class `_Pt`() L14-22
  - def `__init__`(self, x, y) L15-16
  - def `x`(self) L18-19
  - def `y`(self) L21-22
- class `JoinSession`() L65-211
  - self.* no __init__: `cm`
  - def `__init__`(self, cm) L66-68
  - def `_sync`(self) L70-74
  - def `prompt`(self) L76-78
  - def `begin`(self) L80-86
  - def `on_point`(self, p) L88-107
  - def `submit`(self, text) L109-133
  - def `execute`(self) L135-208
  - def `_finish`(self) L210-211
- def `mkpt`(x, y) L25-30
- def `xy`(p) L33-36
- def `num`(text) L39-43
- def `fmt`(v) L46-47
- def `set_pick`(cm, on) L50-58
- def `_log`(cm, msg) L61-62
- def `_patch_shapes`() L214-226
- def `install`(win) L229-294
- const `JOIN_NAMES` L11 = {'JOIN', 'J', 'JUNTAR'}

## `core/join_ops.py`  (320 linhas)
- def `join_collinear_lines`(lines, tol=1e-09) L8-118
- def `join_arcs`(arcs, tol=1e-09) L121-200
- def `arc_data`(arc_pts) L203-238
- def `join_polylines`(polylines, tol=1e-09) L241-320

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

## `core/lengthen_cmd.py`  (341 linhas)
- class `_Pt`() L15-23
  - def `__init__`(self, x, y) L16-17
  - def `x`(self) L19-20
  - def `y`(self) L22-23
- class `LengthenSession`() L66-258
  - self.* no __init__: `cm`, `mode`, `value`
  - def `__init__`(self, cm) L67-71
  - def `_sync`(self) L73-84
  - def `prompt`(self) L86-95
  - def `begin`(self) L97-103
  - def `on_point`(self, p) L105-129
  - def `submit`(self, text) L131-208
  - def `execute`(self) L210-255
  - def `_finish`(self) L257-258
- def `mkpt`(x, y) L26-31
- def `xy`(p) L34-37
- def `num`(text) L40-44
- def `fmt`(v) L47-48
- def `set_pick`(cm, on) L51-59
- def `_log`(cm, msg) L62-63
- def `_patch_shapes`() L261-273
- def `install`(win) L276-341
- const `LENGTHEN_NAMES` L11 = {'LENGTHEN', 'LEN', 'ALONGAR'}
- const `MODE_WORDS` L12 = {'DE', 'DELTA', 'D', 'P', 'PERCENT', 'PERCENTUAL', 'T', 'TOTAL', 'TL', 'DY', 'DYNAMIC',...

## `core/lengthen_ops.py`  (170 linhas)
- def `lengthen_line`(line_pts, mode, value, pick_pt) L8-67
- def `lengthen_arc`(arc_pts, mode, value, pick_pt) L70-145
- def `lengthen_polyline`(poly_pts, mode, value, pick_pt) L148-170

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

## `core/point_style.py`  (435 linhas)
- class `Library`() L304-421
  - self.* no __init__: `path`, `styles`, `current`
  - def `__init__`(self, path=None) L305-309
  - def `names`(self) L311-312
  - def `get`(self, name) L314-315
  - def `_key`(self, name) L317-321
  - def `_new_key`(self, name) L323-329
  - def `put`(self, name, style) L331-334
  - def `new`(self, name, base=None) L336-340
  - def `copy`(self, src, dst) L342-343
  - def `rename`(self, old, new) L345-354
  - def `delete`(self, name) L356-364
  - def `reset`(self, name) L366-372
  - def `set_current`(self, name) L374-377
  - def `save`(self) L379-395
  - def `load`(self) L397-421
- def `validate`(key, v) L70-122
- def `check_size`(st) L125-128
- def `normalize`(d=None) L131-136
- def `get_pdmode_pdsize`(style_dict) L139-153
- def `parse_opts`(tokens) L156-164
- def `parse_style_ext`(tokens) L167-171
- def `describe`(st) L174-178
- def `marker_parts`(kind, size, up=-1.0) L181-202
- def `_pen_with`(pen, color, qt) L205-211
- def `_render_point`(adapter, e, pen, color, qt) L214-268
- def `render_point`(adapter, e, pen, color, qt) L271-281
- def `install_core_patches`() L284-293
- def `valid_name`(n) L296-297
- def `default_path`() L300-301
- def `apply_to_model`(model, style, name='') L424-429
- def `model_style`(model) L432-435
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
- const `MARKER_TO_PDMODE` L35 = {'cruz': 2, 'x': 3, 'ponto': 0, 'circulo': 4, 'quadrado': 64, 'cruzcirculo': 35, 'cruzq...
- const `MARKER_DEFAULT_PDSIZE` L52 = {'cruz': 1.0, 'x': 1.0, 'ponto': 0.0, 'circulo': 1.0, 'quadrado': 1.0, 'cruzcirculo': 1...

## `core/polygon_cmd.py`  (366 linhas)
- class `_Pt`() L17-25
  - def `__init__`(self, x, y) L18-19
  - def `x`(self) L21-22
  - def `y`(self) L24-25
- class `PolygonSession`() L68-283
  - self.* no __init__: `cm`, `mode`, `inscribed`, `radius`
  - def `__init__`(self, cm) L69-74
  - def `_sync`(self) L76-79
  - def `prompt`(self) L81-98
  - def `begin`(self) L100-106
  - def `on_point`(self, p) L108-130
  - def `submit`(self, text) L132-229
  - def `execute`(self) L231-280
  - def `_finish`(self) L282-283
- def `mkpt`(x, y) L28-33
- def `xy`(p) L36-39
- def `num`(text) L42-46
- def `fmt`(v) L49-50
- def `set_pick`(cm, on) L53-61
- def `_log`(cm, msg) L64-65
- def `_patch_shapes`() L286-298
- def `install`(win) L301-366
- const `POLYGON_NAMES` L11 = {'POLYGON', 'POL', 'POLIGONO'}
- const `INSCRIBED_WORDS` L12 = {'I', 'INSCRIBED', 'INSCRITO'}
- const `CIRCUMSCRIBED_WORDS` L13 = {'C', 'CIRCUMSCRIBED', 'CIRCUNSCRITO'}
- const `EDGE_WORDS` L14 = {'E', 'EDGE', 'ARESTA', 'LADO'}

## `core/polygon_ops.py`  (123 linhas)
- def `polygon_regular`(center, num_sides, radius, inscribed=True, rotation=0) L7-43
- def `polygon_edge`(p1, p2, num_sides) L46-97
- def `polygon_area`(points) L100-110
- def `polygon_perimeter`(points) L113-123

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

## `core/project_mode.py`  (139 linhas)
- class `ProjectMode`(Enum) L12-15
  - atributos de classe: `DXF = 'dxf'`; `GIS = 'gpkg'`; `HYBRID = 'hibrido'`
- class `ProjectConfig`() L18-41
  - self.* no __init__: `mode`, `gpkg_path`, `sync_on_save`, `auto_link_entities`
  - def `__init__`(self, mode: ProjectMode=ProjectMode.DXF) L21-25
  - def `to_dict`(self) L27-33
  - def `from_dict`(cls, data: dict) L36-41  @classmethod
- def `config_path`() -> str L45-46
- def `load_config`() -> ProjectConfig L49-59
- def `save_config`(cfg: ProjectConfig) L62-67
- def `apply_mode`(model: CADModel, cfg: ProjectConfig) L70-82
- def `get_mode`(model: CADModel) -> ProjectMode L85-87
- def `set_mode`(model: CADModel, mode: ProjectMode, gpkg_path: str=None) L90-96
- def `toggle_mode`(model: CADModel) L99-109
- def `install`(win) L112-132
- def `_reapply_project_mode`(win) L135-139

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

## `core/rtk_ntrip.py`  (530 linhas)
- class `NtripError`(Exception) L39-40
- class `NtripClient`() L86-310
  - self.* no __init__: `host`, `port`, `mountpoint`, `user`, `password`, `nmea`, `gga_interval`, `timeout`, `reconnect_delay`, `max_reconnect`, `user_agent`, `on_rtcm`, `on_status`, `_sock`, `_running`, `_thread`, `_stop_event`, `_reconnect_count`, `_last_gga`, `_position`, `_buffer`, `_buffer_size`, `_stats`
  - def `__init__`(self, host: str, port: int, mountpoint: str, user: str, password: str, nmea: str='GPGGA', gga_interval: int=5, timeout: int=10, reconnect: int=5, max_reconnect: int=5, user_agent: str='NTRIP VitaCAD/1.0', on_rtcm: Optional[Callable[[bytes], None]]=None, on_status: Optional[Callable[[str], None]]=None) L89-123
  - def `set_position`(self, lat: float, lon: float, alt: float=0.0) L125-127
  - def `_make_request`(self) -> bytes L129-139
  - def `_make_gga`(self) -> str L141-153
  - def `_send_gga`(self, sock: Optional[socket.socket]=None) L155-169
  - def `connect`(self) -> bool L171-191
  - def `_read_loop`(self) L193-229
  - def `_parse_rtcm_buffer`(self) -> list L231-247
  - def `start`(self, lat: float=None, lon: float=None, alt: float=0.0) L249-256
  - def `_reconnect`(self) L258-269
  - def `_run`(self) L271-296
  - def `stop`(self) L298-307
  - def `get_stats`(self) -> dict L309-310
- class `RtcmProcessor`() L313-339
  - atributos de classe: `MSMTYPES = {1001: 'L1-only GPS', 1002: 'Extended L1-only GPS', 1003:...`
  - def `decode_msm`(payload: bytes, msg_type: int) -> dict L336-339  @staticmethod
- class `RealTimeProcessor`() L342-437
  - self.* no __init__: `win`, `cfg`, `ntrip`, `rtklib_bin`, `process`, `_running`, `_thread`, `_stop_event`, `_queue`, `_position`
  - def `__init__`(self, win, config: dict=None) L345-355
  - def `setup`(self, opts: dict) -> bool L357-373
  - def `start_ntrip`(self, opts: dict) L375-406
  - def `_on_rtcm`(self, data: bytes) L408-409
  - def `_on_status`(self, msg: str) L411-412
  - def `start_streaming`(self, opts: dict) L414-422
  - def `_run_streaming`(self, opts: dict) L424-430
  - def `stop`(self) L432-437
- def `parse_ntrip_url`(url: str) -> Tuple[str, int, str, str, str] L43-48
- def `parse_gga`(lat: float, lon: float, alt: float=0.0) -> str L51-63
- def `parse_rtcm3`(stream: bytes) -> List[Tuple[int, bytes]] L66-83
- def `run_rtk_rt`(win, sub, args) L444-494
- def `install`(win) L497-530
- const `NTRIP_DEFAULTS` L26 = {'port': 2101, 'timeout': 10, 'reconnect': 5, 'max_reconnect': 5, 'nmea': 'GPGGA', 'gga...
- const `RTCM3_PREAMBLE` L37 = 211
- const `RTK_RT_SUBS` L442 = ('INICIAR', 'PARAR', 'STATUS', 'POSICAO', 'CONFIG')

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

## `core/selection_tools.py`  (521 linhas)
- class `DrawOrderSession`() L108-213
  - self.* no __init__: `cm`, `sel`, `phase`, `op`
  - def `__init__`(self, cm, pre=()) L109-113
  - def `prompt`(self) L115-122
  - def `begin`(self) L124-131
  - def `_pick`(self, p) L133-135
  - def `on_point`(self, p) L137-154
  - def `on_selection`(self, rect, crossing) L156-164
  - def `submit`(self, text) L166-183
  - def `choose`(self, op) L185-191
  - def `confirm`(self) L193-203
  - def `apply`(self, ref) L205-213
- def `_log`(cm, msg) L23-27
- def `_xy`(p) L30-33
- def `_modifiers`() L36-44
- def `_set_pick`(cm, on) L47-52
- def `_set_selection`(cm, ids) L55-57
- def `z_efetivo`(model, e) L61-68
- def `reordenar`(model, ids, op, ref=None) L71-97
- def `hatch_ids`(model) L100-101
- def `text_ids`(model) L104-105
- def `run_simple`(cm, ids, op, nome, qual) L216-228
- def `rotulo_tipo`(e) L232-241
- def `categorias`(model, ids) L244-253
- def `filtrar`(model, ids, tipos_ok, camadas_ok) L256-262
- def `abrir_filtro`(win) L265-338
- def `instalar_botao`(win) L341-373
- def `_ativar_z`(adapter) L377-390
- def `install`(win) L393-521
- const `CMDS` L16 = {'DRAWORDER': 'DRAWORDER', 'DR': 'DRAWORDER', 'HATCHTOBACK': 'HATCHTOBACK', 'TEXTTOFRON...
- const `OPT_WORDS` L18 = {'F': 'F', 'FRONT': 'F', 'FRENTE': 'F', 'B': 'B', 'BACK': 'B', 'FUNDO': 'B', 'TRAS': 'B...
- const `OPT_TEXT` L20 = {'F': 'frente', 'B': 'fundo', 'A': 'acima do objeto de referencia', 'U': 'abaixo do obj...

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

## `core/trafego_cmd.py`  (516 linhas)
- def `_parse_float`(s: str, default: float) -> float L31-35
- def `_parse_int`(s: str, default: int) -> int L38-42
- def `_parse_bool`(s: str, default: bool) -> bool L45-51
- def `executar_dvu`(win, args) L54-66
- def `executar_dvp`(win, args) L69-94
- def `executar_lrv`(win, args) L97-114
- def `executar_los_pista_simples`(win, args) L117-145
- def `executar_los_multiplas_faixas`(win, args) L148-178
- def `executar_los_autoestrada`(win, args) L181-208
- def `executar_los_semaforo`(win, args) L211-235
- def `executar_los_nao_semaforo`(win, args) L238-257
- def `executar_swept`(win, args) L260-324
- def `executar_semaforo`(win, args) L327-352
- def `executar_intersecao_validar`(win, args) L355-381
- def `executar_veiculos_lista`(win, args) L384-395
- def `executar_capacidade`(win, args) L398-412
- def `executar`(win, rest: str) L415-444
- def `executar_los_dispatch`(win, args) L447-461
- def `install`(win) L464-516
- const `HELP` L12 = ['TRAFEGO DVU <velocidade_kmh> <visibilidade_disponivel_m> -- verifica proibição de ult...

## `core/trafego_diag.py`  (117 linhas)
- def `_call`(obj: Any, name: str, default=None) L9-16
- def `diagnostico`(win) -> list[str] L19-74
- def `refresh`(win) -> list[str] L77-87
- def `install`(win) L90-117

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

## `core/via_cmd.py`  (378 linhas)
- def `_num`(s) L39-40
- def `kv`(args) L43-51
- def `estado`(model) L54-59
- def `_convert`(k, v, fator) L62-66
- def `aplicar_chaves`(sec, kw) L69-107
- def `_eixo_selecionado`(win) L110-117
- def `_camada`(model, nome, cor) L120-126
- def `_desenhar`(win, res, opts) L129-159
- def `_sincronizar`(win, ids) L162-174
- def `_gerar`(win, nome, defn, log) L177-191
- def `executar`(win, rest) L194-346
- def `install`(win) L349-378
- const `HELP` L15 = ['VIA SECOES | VIA SECAO <nome> [chave=valor ...] | VIA NORMAS | VIA VALIDAR [secao]', ...
- const `CAMADAS` L22 = {'PISTA': '#FFFFFF', 'FAIXAS': '#FFB020', 'SARJETA': '#00D3E0', 'MEIOFIO': '#FF3B30', '...
- const `LINHA_CAMADA` L24 = {'DIV_FAIXA': 'FAIXAS', 'LIMITE_FAIXAS': 'PISTA', 'LIMITE_ACOSTAMENTO': 'PISTA', 'LIMIT...
- const `SECAO_KEYS` L27 = {'FAIXAS': ('faixas', 'lista'), 'ACOST': ('acostamento', 'num'), 'ESTAC': ('estacioname...
- const `GLOBAIS` L33 = {'CANTEIRO': 'canteiro', 'ABAUL': 'abaulamento', 'VEL': 'velocidade'}
- const `UNIDADES` L34 = {'M': 1.0, 'CM': 0.01, 'MM': 0.001}
- const `CHAVES_EM_METROS` L35 = {'CANTEIRO', 'ACOST', 'ESTAC', 'SARJETA', 'SARJ_ESP', 'MF_LARG', 'MF_ALT', 'MF_BASE', '...
- const `PRESET_CHAVES` L36 = {'MF': V.PRESETS_MEIO_FIO, 'SARJ': V.PRESETS_SARJETA}

## `core/via_eixo_cmd.py`  (292 linhas)
- class `_EixoSession`() L41-164
  - self.* no __init__: `win`, `model`, `adapter`, `scene`, `viewport`, `state`, `cli`, `cm`, `pts`, `preview_items`, `_old_point_clicked`, `active`
  - def `__init__`(self, win) L43-55
  - def `_log`(self, msg) L57-62
  - def `start`(self) L64-78
  - def `_desenhar_preview`(self) L80-98
  - def `_limpar_preview`(self) L100-108
  - def `adicionar_ponto`(self, x, y) L110-120
  - def `finalizar`(self) L122-150
  - def `cancelar`(self) L152-164
- def `_xy`(p) L23-26
- def `_pt_dist`(a, b) L37-38
- def `executar`(win, rest, log) L167-186
- def `_install_start`(win) L189-281
- def `install`(win) L284-292
- const `HELP` L29 = ['VIAEIXO | VIA EIXO - Desenha o eixo da via ponto a ponto.', ' Clique para adicionar v...

## `core/via_hatch_faixas.py`  (131 linhas)
- def `_norm`(s) L15-16
- def `_find`(obj, name) L19-23
- def `_layer`(mod, model, nome, cor) L26-40
- def `hachurar_faixas`(mod, win, res, opts) L43-65
- def `_wrap`(mod, orig) L68-90
- def `_sincronizar`(win, ids) L93-105
- def `install`(verbose=True) L108-131
- const `FAIXAS` L12 = (('MEIOFIO', 'MEIOFIO_HACH', '#FF3B30'), ('SARJETA', 'SARJETA_HACH', '#00D3E0'))

## `core/via_placas_cmd.py`  (331 linhas)
- def `_placas_pos`(model) L35-38
- def `_num`(s) L41-42
- def `_kv`(args) L45-53
- def `_eixo_selecionado`(win) L56-65
- def `_posicoes_da_via`(model, nome_via) L68-69
- def `executar`(win, rest, log) L72-273
- def `_install_start`(win) L276-320
- def `install`(win) L323-331
- const `HELP` L20 = ['VIA PLACA LIST | VIA PLACA BUSCAR <codigo> | VIA PLACA INCLUIR <codigo> <nome> <categ...

## `core/via_sinal_cmd.py`  (234 linhas)
- def `_ids`(model) L70-73
- def `apagar_marcas`(win, nome) L76-84
- def `desenhar`(win, ms) L87-103
- def `model_layer`(model) L106-107
- def `executar`(win, rest) L110-169
- def `_wrap_quant`() L172-191
- def `install`(win) L194-234
- const `HELP` L60 = ['VIA SINAL <via> [EIXO=...] [LMS=...] [LBO=ON|OFF] [LFO4=ON|OFF] [LCO=ON|OFF] [MFR=ON|...

## `core/via_sinal_diag.py`  (105 linhas)
- def `_call`(obj, name, default=None) L12-19
- def `_flags`(model, nome) L22-25
- def `diagnostico`(win) L28-64
- def `refresh`(win) L67-77
- def `install`(win) L80-105

## `core/via_sinal_persist.py`  (174 linhas)
- def `_hook_reaplicar_sinal`(win, path, kind='open') L8-148
- def `install_hooks`(win) L151-165
- def `install`(win) L168-170

## `extensions/gerador_plantas_topograficas.py.py`  (1591 linhas)
- def `garantir_dependencias`() L43-86
- def `parse_memorial`(filepath) L92-229
- def `formatar_rotulo_confrontante`(confrontante_raw, comp_segmento_mm) L235-249
- def `calcular_transformacao_desenho`(vertices, box_x, box_y, box_w, box_h, margem_pct=0.28) L252-275
- def `orientacao_poligono`(pts) L278-285
- def `_latlon_to_tile`(lat, lon, zoom) L288-293
- def `_tile_to_latlon`(xtile, ytile, zoom) L296-301
- def `baixar_mosaico_satelite`(vertices, zoom=ZOOM_SATELITE, raio_tiles=1) L304-335
- def `desenhar_localizacao_satelite`(ax, vertices, croqui_x, croqui_y, croqui_w, croqui_h, zoom=ZOOM_SATELITE) L338-368
- def `desenhar_localizacao_esquematico`(ax, vertices, segmentos, croqui_x, croqui_y, croqui_w, croqui_h) L371-407
- def `dados_anuencia_segmento`(seg) L413-443
- def `gerar_pdf_anuencias`(dados, pdf) L446-520
- def `gerar_pdf`(dados, output_pdf) L526-822
- def `_hex_rgb`(cor) L828-830
- def `_pt_mm`(tamanho_pt) L833-834
- def `_ps_linha`(layout, p1, p2, layer, color=7, lineweight=25, linetype='CONTINUOUS') L837-839
- def `_ps_retangulo`(layout, x, y, w, h, layer='10_PRANCHA_MOLDURA', lw=25, color=7, preenchimento=None, layer_fill='14_PRANCHA_PREENCHIMENTOS') L842-849
- def `_ps_text`(layout, texto, x, y, fontsize_pt=6.0, layer='11_PRANCHA_TEXTOS', align=None, rotation=0.0, color=7, bold=False, rgb=None) L852-864
- def `_ps_mtext`(layout, texto, x, y, fontsize_pt=6.0, width=80, layer='11_PRANCHA_TEXTOS', rotation=0.0, color=7, attachment=5, rgb=None) L867-880
- def `_ps_poligono`(layout, pontos, layer, fill_rgb=None, line_color=7, lineweight=40) L883-891
- def `_ps_configurar_a3`(layout, nome='ISO_A3') L894-897
- def `_ps_desenhar_croqui`(layout, dados, x, y, w, h) L900-928
- def `_ps_desenhar_mapa_principal`(layout, dados, desenho) L931-988
- def `_ps_desenhar_prancha`(layout, dados) L991-1232
- def `_ps_desenhar_folha_anuencias`(layout, dados, grupo, pagina, total, inicio_numero) L1235-1311
- def `gerar_dxf`(dados, output_dxf) L1314-1431
- def `register`(ext) L1437-1591
- const `ESRI_SAT_URL` L17 = 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/...
- const `ZOOM_SATELITE` L21 = 17
- const `DEPENDENCIAS` L23 = {'ezdxf': 'ezdxf', 'matplotlib': 'matplotlib', 'PIL': 'pillow', 'pyproj': 'pyproj', 're...
- const `ezdxf` L32 = None
- const `TextEntityAlignment` L33 = None
- const `patches` L34 = None
- const `PdfPages` L35 = None
- const `plt` L36 = None
- const `Image` L37 = None
- const `Transformer` L38 = None
- const `requests` L39 = None
- const `_TO_LATLON` L40 = None

## `extensions/startup.py`  (13 linhas)
- def `register`(ext) L12-13

## `extensions/exemplos/linha_medida.py`  (20 linhas)
- def `register`(ext) L4-20

## `extensions/exemplos/retangulo_centro.py`  (22 linhas)
- def `register`(ext) L4-22

## `extensions/exemplos/soma_comprimentos.py`  (32 linhas)
- def `_len`(ent) L4-12
- def `register`(ext) L15-32

## `model/app_rl.py`  (454 linhas)
- class `Bioma`(Enum) L17-24
  - atributos de classe: `AMAZONIA = 'amazonia'`; `CERRADO = 'cerrado'`; `MATA_ATLANTICA = 'mata_atlantica'`; `CAATINGA = 'caatinga'`; `PANTANAL = 'pantanal'`; `PAMPAS = 'pampas'`
- class `Rio`() L28-34
  - atributos de classe: `tipo = 'perene'`; `trechos = field(default_factory=list)`
- class `APPArea`() L38-44
- class `RLInfo`() L48-57
  - atributos de classe: `area_rl_existente_ha = 0.0`; `deficit_ha = 0.0`; `excedente_ha = 0.0`; `status = 'PENDENTE'`
- class `APPItem`() L61-67
- class `APPRLResultado`() L71-89
- class `Bioma`(Enum) L92-98
  - atributos de classe: `AMAZONIA = 'amazonia'`; `CERRADO = 'cerrado'`; `MATA_ATLANTICA = 'mata_atlantica'`; `CAATINGA = 'caatinga'`; `PANTANAL = 'pantanal'`; `PAMPAS = 'pampas'`
- class `APPRLResultado`() L277-295
- def `largura_faixa_margem`(largura_rio_m: float) -> float L113-124
- def `area_poligono`(pontos: List[Tuple[float, float]]) -> float L127-136
- def `buffer_poligono`(pontos: List[Tuple[float, float]], distancia: float) -> List[Tuple[float, float]] L139-185
- def `identificar_rios`(model) -> List[Dict] L188-243
- def `calcular_buffer_rio`(pontos: List[Tuple[float, float]], largura_rio: float) -> List[Tuple[float, float]] L246-253
- def `identificar_apps_encostas`(model) -> List[Dict] L256-261
- def `identificar_apps_topo_morro`(model) -> List[Dict] L264-268
- def `identificar_apps_outras`(model) -> List[Dict] L271-273
- def `analisar_app_rl`(model, bioma: str='mata_atlantica', fuso_utm: int=23) -> Dict L298-385
- def `analisar_app_rl_completo`(model, bioma: str='mata_atlantica') -> Dict L388-454
- const `RL_POR_BIOMA` L102 = {'amazonia': 0.8, 'cerrado': 0.35, 'mata_atlantica': 0.2, 'caatinga': 0.2, 'pantanal': ...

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

## `model/cartas_anuencia.py`  (728 linhas)
- class `StatusAnuencia`(Enum) L17-22
  - atributos de classe: `PENDENTE = 'pendente'`; `ENVIADA = 'enviada'`; `ASSINADA = 'assinada'`; `RECUSADA = 'recusada'`; `VENCIDA = 'vencida'`
- class `TipoImovel`(Enum) L25-27
  - atributos de classe: `RURAL = 'rural'`; `URBANO = 'urbano'`
- class `Confrontante`() L31-50
  - atributos de classe: `cpf_cnpj = ''`; `rg = ''`; `endereco = ''`; `telefone = ''`; `email = ''`; `imovel_descricao = ''`; `matricula = ''`; `area_ha = 0.0`; `confrontacao = ''`; `status = 'PENDENTE'`; `data_envio = None`; `data_resposta = None`
- class `ModeloCarta`() L54-58
  - atributos de classe: `variaveis = field(default_factory=list)`
- class `Anuencia`() L62-82
  - atributos de classe: `imovel_objeto_matricula = ''`; `imovel_objeto_localizacao = ''`; `modelo_usado = 'PADRAO'`; `conteudo_gerado = ''`; `status = 'PENDENTE'`; `data_criacao = field(default_factory=lambda: datetime.now().strftime('%d...`; `data_envio = None`; `data_resposta = None`; `data_vencimento = None`; `assinatura_confrontante = ''`; `assinatura_testemunha1 = ''`; `assinatura_testemunha2 = ''`
- class `StatusAnuencia`(Enum) L85-90
  - atributos de classe: `PENDENTE = 'PENDENTE'`; `ENVIADA = 'ENVIADA'`; `ASSINADA = 'ASSINADA'`; `RECUSADA = 'RECUSADA'`; `VENCIDA = 'VENCIDA'`
- class `ModeloCarta`() L93-225
  - atributos de classe: `MODELO_PADRAO = 'CARTA DE ANUÊNCIA DE CONFRONTANTE\n\nIlmo(a). Sr(a). {no...`; `MODELO_URBANO = 'CARTA DE ANUÊNCIA DE CONFRONTANTE - IMÓVEL URBANO\n\nIlm...`; `MODELO_RURAL = 'CARTA DE ANUÊNCIA DE CONFRONTANTE - IMÓVEL RURAL\n\nIlmo...`
  - def `get_modelos_disponiveis`() -> Dict[str, str] L209-215  @staticmethod
  - def `get_template`(tipo: str) -> str L218-225  @staticmethod
- class `Confrontante`() L463-479
  - atributos de classe: `cpf_cnpj = ''`; `rg = ''`; `endereco = ''`; `telefone = ''`; `email = ''`; `imovel_descricao = ''`; `matricula = ''`; `area_ha = 0.0`; `confrontacao = ''`; `status = 'PENDENTE'`; `data_envio = None`; `data_resposta = None`
- class `Anuencia`() L483-502
  - atributos de classe: `imovel_objeto_matricula = ''`; `imovel_objeto_localizacao = ''`; `modelo_usado = 'PADRAO'`; `conteudo_gerado = ''`; `status = 'PENDENTE'`; `data_criacao = field(default_factory=lambda: datetime.now().strftime('%d...`; `data_envio = None`; `data_resposta = None`; `data_vencimento = None`; `assinatura_confrontante = ''`; `assinatura_testemunha1 = ''`; `assinatura_testemunha2 = ''`
- class `GerenciadorAnuencias`() L505-615
  - self.* no __init__: `pasta_base`, `anuencias`
  - def `__init__`(self, pasta_base: str='./anuencias') L508-512
  - def `criar_anuencia`(self, confrontante: Confrontante, imovel_objeto: str, imovel_area_ha: float, imovel_matricula: str='', imovel_localizacao: str='', modelo: str='PADRAO') -> Anuencia L514-543
  - def `_gerar_conteudo`(self, anuencia: Anuencia) -> str L545-580
  - def `salvar`(self, anuencia) L582-585
  - def `atualizar_status`(self, anuencia_id: str, status: str) L587-595
  - def `listar_pendentes`(self) -> List[Anuencia] L597-598
  - def `listar_todas`(self) -> List[Anuencia] L600-601
  - def `gerar_relatorio`(self) -> str L603-615
- def `gerar_carta`(modelo: str, variaveis: Dict[str, str]) -> str L315-325
- def `gerar_carta_anuencia`(confrontante: Dict, proprietario: Dict, imovel: Dict, modelo: str='PADRAO', dados_extras: Dict=None) -> str L328-435
- def `gerar_lote_anuencias`(confrontantes: List[Dict], proprietario: Dict, imovel: Dict, modelo: str='PADRAO', pasta_saida: str='./cartas_anuencia') -> List[str] L438-458
- def `cmd_anuencia`(win, args) L624-653
- def `cmd_anuencia`(win, args) L662-690
- def `cmd_anuencia`(win, args) L699-728
- const `VARIAVEIS_PADRAO` L229 = {'nome_confrontante': '', 'nacionalidade': 'brasileiro(a)', 'estado_civil': '', 'profis...
- const `HELP_ANUENCIA` L619 = {'ANUENCIA': 'ANUENCIA NOVA <confrontante> <imovel> <area> [modelo] | LISTAR | STATUS <...
- const `ANUENCIA_HELP` L657 = {'ANUENCIA': 'ANUENCIA NOVA <confrontante> <imovel> <area> [modelo] | LISTAR | STATUS <...
- const `ANUENCIA_HELP` L694 = {'ANUENCIA': 'ANUENCIA NOVA <confrontante> <imovel> <area> [modelo] | LISTAR | STATUS <...

## `model/certificacao.py`  (615 linhas)
- class `TipoImovel`(Enum) L17-20
  - atributos de classe: `RURAL = 'rural'`; `URBANO = 'urbano'`; `MISTO = 'misto'`
- class `ClassePrecisao`(Enum) L23-29
  - atributos de classe: `A = 'A'`; `B = 'B'`; `C = 'C'`; `D = 'D'`; `ESPECIAL = 'E'`
- class `ResultadoVerificacao`() L33-41
  - atributos de classe: `detalhes = ''`; `valor_esperado = None`; `valor_encontrado = None`; `referencia_mtgir = ''`
- class `ChecklistResultado`() L45-57
  - atributos de classe: `observacoes = field(default_factory=list)`
- class `ClassePrecisaoInvalida`(Exception) L60-61
- def `determinar_classe_precisao`(area_ha: float) -> ClassePrecisao L64-73
- def `tolerancia_fechamento_linear`(classe: ClassePrecisao, perimetro_m: float) -> float L76-85
- def `install`(win) L88-96
- def `tolerancia_fechamento_angular`(classe: ClassePrecisao, n_vertices: int) -> float L99-109
- def `precisao_posicao_vertices`(classe: ClassePrecisao) -> float L112-120
- def `densidade_marcos`(area_ha: float) -> Tuple[int, float] L123-135
- def `verificar_datum`(model: CADModel) -> ResultadoVerificacao L138-173
- def `verificar_fuso_utm`(model: CADModel) -> ResultadoVerificacao L176-213
- def `verificar_fechamento_poligonal`(model: CADModel, classe: ClassePrecisao) -> List[ResultadoVerificacao] L216-303
- def `verificar_area`(model: CADModel, classe: ClassePrecisao) -> ResultadoVerificacao L306-336
- def `verificar_marcos`(model: CADModel, area_ha: float) -> ResultadoVerificacao L339-362
- def `verificar_vertices_duplicados`(model: CADModel) -> ResultadoVerificacao L365-392
- def `verificar_sobreposicoes`(model: CADModel) -> ResultadoVerificacao L395-405
- def `executar_checklist_mtgir`(model: CADModel, tipo_imovel: TipoImovel=TipoImovel.RURAL, classe_forcada: Optional[ClassePrecisao]=None) -> ChecklistResultado L408-513
- def `gerar_relatorio_checklist`(resultado: ChecklistResultado) -> str L516-549
- def `cmd_certificacao`(win, args) L558-598
- def `install`(win) L607-615
- const `HELP_CERTIFICACAO` L553 = {'CERTIFICACAO': 'CERTIFICACAO MTGIR [RURAL|URBANO] [CLASSE=A|B|C|D] | CHECKLIST | RELA...
- const `CERTIFICACAO_HELP` L602 = {'CERTIFICACAO': 'CERTIFICACAO MTGIR RURAL|URBANO [CLASSE=A|B|C|D] | CHECKLIST | RELATO...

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

## `model/dimstyle.py`  (129 linhas)
- class `DimStyle`() L8-44
  - atributos de classe: `name = 'PADRAO'`; `text_height = 2.5`; `arrow_size = 2.5`; `ext_offset = 1.0`; `ext_overshoot = 1.5`; `gap = 0.8`; `decimals = 2`; `prefix = ''`; `suffix = ''`; `unit_scale = 1.0`; `layer = 'COTAS'`; `force_text_inside = False`
- class `StyleBook`() L85-129
  - self.* no __init__: `styles`, `current`
  - def `__init__`(self) L86-88
  - def `add`(self, st: DimStyle) L90-92
  - def `get`(self, name=None) L94-95
  - def `remove`(self, name) L97-100
  - def `names`(self) L102-103
  - def `format_value`(self, value, name=None) L105-108
  - def `apply_to_entity`(self, e, name=None) L110-129
- const `DEFAULT_STYLES` L47 = {'PADRAO': DimStyle(), 'TOPO_1000': DimStyle(name='TOPO_1000', text_height=2.0, arrow_s...

## `model/dimstyle_ext.py`  (383 linhas)
- class `StyleBookEx`(StyleBook) L225-383
  - self.* no __init__: `_builtin`
  - def `__init__`(self) L226-228
  - def `from_book`(cls, book) L231-236  @classmethod
  - def `find`(self, name) L239-244
  - def `_need`(self, name) L246-250
  - def `is_builtin`(self, name) L252-254
  - def `get`(self, name=None) L256-258
  - def `usage`(self, entities) L260-266
  - def `diff`(self, a, b) L268-270
  - def `new`(self, name, base=None, **changes) L273-283
  - def `duplicate`(self, src, new_name) L285-286
  - def `modify`(self, target, /, **changes) L288-297
  - def `set_current`(self, name) L299-301
  - def `rename`(self, old, new, entities=()) L303-321
  - def `delete`(self, name, entities=(), replace_with=None) L323-340
  - def `reset_to_builtin`(self, name) L342-347
  - def `merge`(self, styles, mode='rename') L349-370
  - def `format_value`(self, value, name=None) L373-374
  - def `format_angle`(self, deg, name=None) L376-377
  - def `apply_to_entity`(self, e, name=None) L379-383
- def `_num`(v) L71-83
- def `validate_field`(name, value) L86-142
- def `validate_name`(name) L145-153
- def `style_to_dict`(st) L156-157
- def `style_from_dict`(d) L160-176
- def `_group_int`(ip, sep) L179-185
- def `format_number`(st, value) L188-202
- def `format_angle`(st, deg) L205-222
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
- const `FIELD_INFO` L68 = {f[0]: f for f in FIELDS}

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

## `model/mmq.py`  (695 linhas)
- class `MMQResult`() L21-43
  - atributos de classe: `adjusted_coords = field(default_factory=list)`; `residuals = field(default_factory=list)`; `covariance_matrix = field(default_factory=list)`; `sigma_post = 0.0`; `degrees_of_freedom = 0`; `chi2_test_passed = False`; `outlier_indices = field(default_factory=list)`; `correlation_matrix = field(default_factory=list)`; `relative_precision = field(default_factory=list)`; `warnings = field(default_factory=list)`; `method = 'MMQ_PARAMETRICO'`
- class `Observation`() L46-53
  - atributos de classe: `weight = 1.0`; `sigma = 0.0`
- class `Station`() L56-64
  - atributos de classe: `fixed = False`; `x = 0.0`; `y = 0.0`
- class `MMQEngine`() L66-625
  - self.* no __init__: `stations`, `observations`, `n_params`, `idx_map`, `use_numpy`
  - def `__init__`(self, use_numpy: bool=True) L69-74
  - def `add_station`(self, idx: int, name: str, x: float, y: float, fixed: bool=False) L76-79
  - def `add_distance`(self, from_idx: int, to_idx: int, distance: float, sigma: float=0.003, weight: float=None) L81-92
  - def `add_azimuth`(self, from_idx: int, to_idx: int, azimuth_deg: float, sigma: float=5.0, weight: float=None) L94-107
  - def `add_angle`(self, at_idx: int, from_idx: int, to_idx: int, angle_deg: float, sigma: float=5.0, weight: float=1.0) L109-116
  - def `_build_idx_map`(self) L118-126
  - def `_initial_approx`(self) -> List[float] L128-135
  - def `_compute_f_and_J`(self, x: List[float]) -> Tuple[List[float], List[List[float]]] L137-224
  - def `_solve_normal_equations`(self, N, u, lambda_lm: float=0.0) L226-282
  - def `adjust`(self, max_iter: int=20, tol: float=1e-06) -> MMQResult L284-366
  - def `_finalize_result`(self, x: List[float]) -> MMQResult L368-574
  - def `_invert_matrix`(self, A: List[List[float]]) -> Optional[List[List[float]]] L576-625
- def `mmq_adjust`(stations: List[Dict], observations: List[Dict], max_iter: int=20, tol: float=1e-06, use_numpy: bool=True) -> MMQResult L628-659

## `model/orcamento.py`  (194 linhas)
- def `_norm`(s) L26-28
- def `norm_un`(u) L31-33
- def `parse_numero`(s) L36-47
- def `_decodificar`(raw) L50-56
- def `ler_tabela_csv`(path, data_base='', uf='', fonte='') L59-63
- def `ler_tabela_texto`(texto, data_base='', uf='', fonte='') L66-110
- def `calcular`(totais, chaves, itens, vinculos, bdi=0.0) L113-145
- def `escrever_csv`(path, orc) L148-163
- def `estado_para_json`(estado) L166-167
- def `estado_de_json`(d) L170-174
- def `novo_estado`() L177-178
- def `obter_estado`(model) L181-184
- def `salvar_json`(path, estado) L187-189
- def `carregar_json`(path) L192-194
- const `CAMPOS` L13 = {'codigo': ('codigo', 'cod', 'codigo do item', 'item', 'codigo da composicao', 'codigo ...
- const `_UN` L22 = {'m2': 'm2', 'm²': 'm2', 'm3': 'm3', 'm³': 'm3', 'm': 'm', 'ml': 'm', 'un': 'un', 'und'...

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

## `model/trafego.py`  (1355 linhas)
- class `DVPResultado`() L130-141
  - atributos de classe: `observacoes = ''`
- class `TipoInfraestrutura`(Enum) L213-218
  - atributos de classe: `RODOVIA_PISTA_SIMPLES = 'rodovia_pista_simples'`; `RODOVIA_MULTIPLAS_FAIXAS = 'rodovia_multiplas_faixas'`; `AUTOESTRADA = 'autoestrada'`; `INTERSECAO_SEMAFORIZADA = 'intersecao_semaforizada'`; `INTERSECAO_NAO_SEMAFORIZADA = 'intersecao_nao_semaforizada'`
- class `NivelServico`(Enum) L221-227
  - atributos de classe: `A = 'A'`; `B = 'B'`; `C = 'C'`; `D = 'D'`; `E = 'E'`; `F = 'F'`
- class `ResultadoLOS`() L231-244
  - atributos de classe: `v_c_ratio = None`; `velocidade_media_kmh = None`; `densidade_veic_km_faixa = None`; `atraso_medio_s_veic = None`; `fluxo_veic_h = None`; `capacidade_veic_h = None`; `descricao = ''`; `procedimento = ''`; `edicao_hcm = ''`; `parametros = field(default_factory=dict)`
- class `CategoriaVeiculoDNIT`(Enum) L702-707
  - atributos de classe: `VP = 'VP'`; `CO = 'CO'`; `O = 'O'`; `SR = 'SR'`; `RE = 'RE'`
- class `VeiculoProjetoDNIT`() L711-729
  - atributos de classe: `entre_eixos_m = None`; `balanco_dianteiro_m = None`; `balanco_traseiro_m = None`; `angulo_esterco_maximo_graus = None`; `posicoes_eixos_m = None`; `fonte = 'DNIT IPR 718'`; `edicao = '2ª edição, 2005'`; `status_validacao = 'parcial'`; `observacoes = ''`
- class `PontoTrajetoria`() L830-835
  - atributos de classe: `tempo = 0.0`
- class `TrajetoriaVeiculo`() L839-847
  - atributos de classe: `tempo_total = 0.0`; `velocidade_media_kmh = 0.0`; `avisos = field(default_factory=list)`
- class `FaseSemaforo`() L1057-1063
  - atributos de classe: `duracao_max_s = 0.0`; `amarelo_s = 3.0`; `vermelho_todos_s = 2.0`
- class `CicloSemaforico`() L1067-1093
  - atributos de classe: `offset_s = 0.0`
  - def `duracao_total_minima_s`(self) -> float L1073-1077  @property
  - def `validar`(self) -> List[str] L1079-1093
- class `IntersecaoGeometrica`() L1189-1196
  - atributos de classe: `ilhas = field(default_factory=list)`; `raio_central_m = None`; `velocidade_diretriz_kmh = 60.0`; `avisos = field(default_factory=list)`
- def `dvu_tabela`(velocidade_kmh: int) -> int L33-42
- def `verificar_proibicao_ultrapassagem`(velocidade_kmh: int, visibilidade_disponivel_m: float) -> Tuple[bool, str] L45-60
- def `largura_lrv`(velocidade_kmh: float) -> float L67-76
- def `cadencia_lrv`(velocidade_kmh: float) -> Tuple[float, float] L79-84
- def `atrito_longitudinal`(velocidade_kmh: float) -> float L106-126
- def `calcular_dvp_analitico`(velocidade_kmh: float, tempo_reacao_s: float=2.5, coef_atrito: Optional[float]=None, gradiente: float=0.0, usar_tabela_atrito: bool=True) -> DVPResultado L144-197
- def `dvp_tabela_referencia`(velocidade_kmh: int) -> Optional[int] L200-206
- def `capacidade_faixa_basica`(largura_faixa_m: float=3.5, tipo_terreno: str='plano', percentual_pesados: float=0.1, faixa_exclusiva: bool=False, velocidade_livre_kmh: float=80.0, hcm_edicao: str='HCM 2010/2016') -> float L247-293
- def `calcular_los_rodovia_pista_simples`(fluxo_veic_h: float, fluxo_direcao_principal_veic_h: float, n_faixas: int=1, largura_faixa_m: float=3.5, largura_acostamento_m: float=1.5, velocidade_livre_kmh: float=80.0, percentual_pesados: float=0.1, tipo_terreno: str='plano', distribuicao_direcional: float=0.6, hcm_edicao: str='HCM 2010/2016') -> ResultadoLOS L296-377
- def `calcular_los_rodovia_multiplas_faixas`(fluxo_veic_h: float, n_faixas: int, largura_faixa_m: float=3.5, largura_acostamento_direito_m: float=2.5, largura_acostamento_esquerdo_m: float=1.0, velocidade_livre_kmh: float=100.0, percentual_pesados: float=0.1, tipo_terreno: str='plano', hcm_edicao: str='HCM 2010/2016') -> ResultadoLOS L380-461
- def `calcular_los_autoestrada`(fluxo_veic_h: float, n_faixas: int, largura_faixa_m: float=3.6, velocidade_livre_kmh: float=110.0, percentual_pesados: float=0.12, hcm_edicao: str='HCM 2010/2016') -> ResultadoLOS L464-537
- def `calcular_los_intersecao_semaforizada`(fluxos_movimento: Dict[str, float], saturacoes_movimento: Dict[str, float], tempos_perdidos_fase: float=4.0, tempo_ciclo_desejado: float=120.0, min_verde_s: float=7.0, hcm_edicao: str='HCM 2010/2016') -> Tuple[Dict[str, ResultadoLOS], Dict[str, Any]] L540-636
- def `calcular_los_intersecao_nao_semaforizada`(fluxo_movimento_veic_h: float, capacidade_movimento_veic_h: float, hcm_edicao: str='HCM 2010/2016') -> ResultadoLOS L639-695
- def `_interpolar_caminho`(caminho: List[Tuple[float, float]], passo_m: float=0.5) -> List[Tuple[float, float]] L850-867
- def `_angulo_segmento`(p1: Tuple[float, float], p2: Tuple[float, float]) -> float L870-871
- def `_raio_curvatura_3pontos`(p1, p2, p3) -> float L874-882
- def `calcular_trajetoria_ackermann`(veiculo: VeiculoProjetoDNIT, caminho: List[Tuple[float, float]], velocidade_kmh: float=20.0, passo_tempo: float=0.1) -> TrajetoriaVeiculo L885-985
- def `_convex_hull`(pontos: List[Tuple[float, float]]) -> List[Tuple[float, float]] L988-1016
- def `verificar_interferencia_swept`(envelope: List[Tuple[float, float]], obstaculos: List[List[Tuple[float, float]]]) -> List[Dict[str, Any]] L1019-1049
- def `calcular_tempos_semaforo_webster`(fluxos: Dict[str, float], saturacoes: Dict[str, float], tempo_ciclo_desejado: float=120.0, tempo_perdido_fase_s: float=4.0, min_verde_s: float=7.0, hcm_edicao: str='HCM 2010/2016') -> CicloSemaforico L1096-1141
- def `verificar_visibilidade_semaforo`(pos_semaforo: Tuple[float, float], pos_observador: Tuple[float, float], obstaculos: List[List[Tuple[float, float]]], altura_olhos_m: float=1.2, altura_semaforo_m: float=3.0, distancia_min_m: float=30.0, distancia_max_m: float=150.0) -> Tuple[bool, str] L1144-1181
- def `validar_intersecao_basica`(inter: IntersecaoGeometrica, hcm_edicao: str='HCM 2010/2016') -> List[str] L1199-1237
- def `faixa_velocidade`(velocidade_kmh: float) -> int L1254-1261
- def `cadencias_validas`(velocidade_kmh: float) -> List[Tuple[float, float]] L1264-1267
- def `cadencia_padrao_velocidade`(velocidade_kmh: float) -> Tuple[float, float] L1270-1274
- def `rotulo_faixa_velocidade`(velocidade_kmh: float) -> str L1277-1279
- def `resultado_para_dict`(obj: Any) -> Dict[str, Any] L1286-1301
- def `gerar_relatorio_rastreabilidade`(resultados: List[Any], titulo: str='Relatório de Tráfego - VitaCAD') -> str L1304-1321
- def `install`(win) L1348-1355
- const `DVU_M` L21 = {40: 140, 50: 160, 60: 180, 70: 210, 80: 245, 90: 280, 100: 320, 110: 355}
- const `ATRITO_LONGITUDINAL` L93 = {40: 0.39, 50: 0.36, 60: 0.33, 70: 0.32, 80: 0.31, 90: 0.3, 100: 0.3, 110: 0.29, 120: 0...
- const `VEICULOS_DNIT` L733 = {CategoriaVeiculoDNIT.VP: VeiculoProjetoDNIT(codigo=CategoriaVeiculoDNIT.VP, descricao=...
- const `VEICULOS_ESPECIAIS` L783 = {'O-14': {'descricao': 'Ônibus articulado 14m', 'comprimento_total_m': 14.0, 'largura_m...
- const `CADENCIAS_MBST` L1246 = (((1.0, 2.0, '1:2'), (2.0, 4.0, '1:2'), (2.0, 6.0, '1:3')), ((3.0, 6.0, '1:2'), (4.0, 8...
- const `PADRAO_IDX` L1251 = (1, 3, 0)
- const `HELP_TRAFEGO` L1328 = {'TRAFEGO': 'TRAFEGO DVU <velocidade> <visibilidade> | TRAFEGO DVP <velocidade> [t_reac...

## `model/via_param.py`  (444 linhas)
- class `Lado`() L59-74
  - atributos de classe: `faixas = field(default_factory=lambda: [3.5])`; `acostamento = 0.0`; `estacionamento = 0.0`; `sarjeta = 0.3`; `sarjeta_incl = 5.0`; `meio_fio_larg = 0.15`; `meio_fio_altura = 0.15`; `meio_fio_tipo = 'reto'`; `meio_fio_base = 0.0`; `meio_fio_total = 0.0`; `sarjeta_esp = 0.0`; `passeio = 2.0`
- class `Secao`() L78-84
  - atributos de classe: `nome = 'LOCAL2F'`; `esq = field(default_factory=Lado)`; `dir = field(default_factory=Lado)`; `canteiro = 0.0`; `abaulamento = 2.0`; `velocidade = 40.0`
- class `ViaGerada`() L346-353
  - atributos de classe: `linhas = field(default_factory=dict)`; `poligonos = field(default_factory=dict)`; `alcas = field(default_factory=list)`; `avisos = field(default_factory=list)`; `comprimento = 0.0`; `meta = field(default_factory=dict)`
- def `largura_linha`(tipo, v_kmh) L49-55
- def `secao_de_dict`(d) L87-90
- def `secao_para_dict`(s) L93-137
- def `padroes`() L140-145
- def `perfil_lado`(sec, lado) L148-180
- def `largura_total`(sec) L183-184
- def `validar`(sec) L187-210
- def `_d`(a, b) L213-214
- def `arredondar`(pts, raio, passo_ang=5.0) L217-261
- def `_tang`(pts, i) L264-267
- def `deslocar`(pts, d, limite_mitra=4.0) L270-290
- def `estacionar`(pts, passo) L293-315
- def `_ponto_em`(pts, s) L318-326
- def `raio_local`(pts, s, total, d=5.0) L329-332
- def `gerar`(eixo, sec, raio=0.0, passo=10.0, lbo_recuo=0.15, alcas=True, placas=True, tipo_via='urbana', placa_larg=0.5, curva_r_max=1000.0, afast_placa=None) L356-411
- def `_alcas_placas`(res, pts, sec, perf, passo, tipo_via, larg, curva_r, afast_fixo) L414-434
- def `_alca`(est, x, y, az, off, lado, nome, uso, desc, fonte, z, extra=None) L437-444
- const `MARCAS` L15 = {'LFO-1': (0.1, 0.15, MBST4 + ' 4.1.1 p.11'), 'LFO-2': (0.1, 0.15, MBST4 + ' 4.1.2 p.13...
- const `LBO_RECUO` L23 = (0.1, 0.2)
- const `LBO_BARREIRA` L24 = {'urbana': 0.3, 'rural': 0.5}
- const `MVE_DIST_MEIOFIO` L25 = {'auto': 2.2, 'comercial': 2.7}
- const `FAIXA_LARG` L26 = {'adjacente_guia': (3.0, 3.5), 'nao_adjacente': (2.7, 3.5), 'rodovia': (3.0, 3.5), 'exc...
- const `CICLOFAIXA_MIN` L27 = {'unico': 1.5, 'duplo': 2.5}
- const `PRESETS_MEIO_FIO` L32 = {'SUDECAP_A': {'meio_fio_larg': 0.12, 'meio_fio_base': 0.142, 'meio_fio_total': 0.3, 'm...
- const `PRESETS_SARJETA` L36 = {'SUDECAP_A': {'sarjeta': 0.5, 'sarjeta_esp': 0.1, 'sarjeta_incl': 3.0}, 'SUDECAP_B': {...
- const `PLACA` L41 = {'urbana': {'afast': 0.3, 'afast_curva': 0.4, 'alt_borda': (2.0, 2.5), 'alt_suspensa': ...
- const `PLACA_ANGULO` L45 = (93.0, 95.0)
- const `PLACA_DIAM` L46 = {'urbana_min': 0.4, 'urbana_rec': 0.5, 'transito_rapido_rec': 0.75}
- const `USOS` L335 = {'EIXO': ('LFO', 'linha de divisao de fluxos opostos sobre o eixo', MBST4 + ' 4.1 (colo...

## `model/via_persist.py`  (511 linhas)
- class `ViaPersistida`() L21-42
  - atributos de classe: `raio = 0.0`; `passo = 10.0`; `lbo = 0.15`; `hatch = False`; `alcas = True`; `tipo = 'urbana'`; `placa_larg = 0.5`; `afast = None`; `sinal = None`; `eixo_id = None`; `comprimento = 0.0`; `alcas_lista = field(default_factory=list)`
- class `SidecarVias`() L106-142
  - atributos de classe: `versao = 1`; `data_exportacao = field(default_factory=lambda: datetime.now().isoformat())`; `vias = field(default_factory=dict)`; `secoes = field(default_factory=dict)`
  - def `to_json`(self, pretty: bool=True) -> str L113-121
  - def `_vp_para_dict`(vp: ViaPersistida) -> Dict[str, Any] L124-127  @staticmethod
  - def `from_json`(cls, json_str: str) -> 'SidecarVias' L130-142  @classmethod
- def `_gerar_uid`() -> str L45-47
- def `via_para_persistida`(nome: str, defn: Dict[str, Any]) -> ViaPersistida L50-73
- def `persistida_para_via`(vp: ViaPersistida) -> Dict[str, Any] L76-98
- def `escrever_via_dxf_r12`(vp: ViaPersistida, handle: str=None) -> List[str] L152-180
- def `escrever_via_dxf_2000`(vp: ViaPersistida) -> List[str] L183-200
- def `ler_via_dxf_xdata`(xdata_pairs: List[Tuple[int, str]]) -> Optional[ViaPersistida] L203-215
- def `criar_tabelas_vias_gpkg`(conn) -> None L258-262
- def `salvar_via_gpkg`(conn, vp: ViaPersistida) -> None L265-289
- def `salvar_secao_gpkg`(conn, nome: str, sec: V.Secao) -> None L292-299
- def `carregar_vias_gpkg`(conn) -> Tuple[Dict[str, ViaPersistida], Dict[str, V.Secao]] L302-335
- def `exportar_vias_para_sidecar`(model, caminho: str) -> Tuple[int, int] L342-354
- def `importar_vias_de_sidecar`(model, caminho: str) -> Tuple[int, int] L357-372
- def `sincronizar_uids_dxf`(model, entidades_uids: Dict[str, str]) -> int L375-387
- def `reaplicar_sinalizacao`(model, adapter, vias_secoes) -> List[str] L394-495
- const `APPID_VIA` L149 = 'VITACAD_VIA'
- const `GPKG_VIAS_TABLE` L222 = 'vc_vias'
- const `GPKG_VIAS_SECOES_TABLE` L223 = 'vc_vias_secoes'
- const `GPKG_VIAS_SCHEMA` L225 = "\nCREATE TABLE IF NOT EXISTS {table} (\n uid TEXT PRIMARY KEY,\n nome TEXT NOT NULL UN...
- const `GPKG_VIAS_SECOES_SCHEMA` L250 = '\nCREATE TABLE IF NOT EXISTS {table} (\n nome TEXT PRIMARY KEY,\n secao_json TEXT NOT ...

## `model/via_placas.py`  (246 linhas)
- class `Placa`() L53-65
  - atributos de classe: `tipo = ''`; `formato = 'RETANGULO'`; `largura = 0.0`; `altura = 0.0`; `diametro = 0.0`; `lado = 0.0`; `fonte = ''`; `confirmado = False`
- class `PlacaPosicionada`() L69-81
  - atributos de classe: `z = 0.0`; `altura_inst = None`; `acao = 'IMPLANTAR'`; `fonte = ''`
- def `_placa`(codigo, nome, categoria, tipo='', formato='RETANGULO', largura=0.0, altura=0.0, diametro=0.0, lado=0.0, fonte='', confirmado=False) L88-92
- def `placas_por_categoria`(categoria: str) -> List[Placa] L173-175
- def `placas_nao_confirmadas`() -> List[Placa] L178-180
- def `placas_confirmadas`() -> List[Placa] L183-185
- def `buscar_placa`(codigo: str) -> Optional[Placa] L188-190
- def `incluir_placa`(placa: Placa) -> Optional[str] L193-204
- def `apagar_placa`(codigo: str) -> bool L207-209
- def `posicao_padrao`(tipo_via: str='urbana') -> dict L212-214
- def `dimensoes`(placa: Placa) -> str L217-232
- def `resumo_biblioteca`() -> str L235-246
- const `MBST1` L29 = 'MBST Vol. I (2022)'
- const `MBST2` L30 = 'MBST Vol. II (2022)'
- const `MBST3` L31 = 'MBST Vol. III (2022)'
- const `MBST8` L32 = 'MBST Vol. VIII (2022)'
- const `CATEGORIAS` L34 = ('REGULAMENTACAO', 'ADVERTENCIA', 'INDICACAO', 'OBRAS')
- const `FORMATOS` L35 = ('RETANGULO', 'QUADRADO', 'CIRCULO', 'TRIANGULO', 'OCTOGONO', 'TRIANGULO_INVERTIDO', 'L...
- const `PLACA_POSICAO` L38 = {'urbana': {'afast': 0.3, 'afast_curva': 0.4, 'alt_borda': (2.0, 2.5), 'alt_suspensa': ...
- const `PLACAS_BIBLIOTECA` L96 = {}
- const `_PLACAS_R` L99 = [('R-1', 'PARE', 'REGULAMENTACAO', 'PARE', 'OCTOGONO', 0.0, 0.0, 0.9, 0.0, MBST1 + ' 4....
- const `_PLACAS_A` L125 = [('A-1', 'CURVA PERIGOSA A DIREITA', 'ADVERTENCIA', 'CURVA_DIR', 'TRIANGULO', 0.0, 0.0,...
- const `_PLACAS_I` L149 = [('I-1', 'ESTACIONAMENTO', 'INDICACAO', 'ESTAC', 'RETANGULO', 0.6, 0.4, 0.0, 0.0, MBST1...
- const `_PLACAS_OB` L163 = [('OB-1', 'OBRAS A FRENTE', 'OBRAS', 'OBRA', 'LOSANGO', 0.0, 0.0, 0.0, 0.6, MBST1 + ' 7...

## `model/via_quant.py`  (149 linhas)
- def `poly_area`(pts) L27-31
- def `poly_len`(pts) L34-35
- def `gerar_res`(defn, sec) L38-41
- def `_lado`(nome) L44-45
- def `quantificar_res`(via, sec, res) L48-90
- def `quantificar_modelo`(model) L93-114
- def `totais`(rows) L117-122
- def `por_via`(rows) L125-130
- def `escrever_csv`(path, rows) L133-140
- def `texto_totais`(rows) L143-149
- const `CHAVES` L11 = {'EIXO_M': ('Extensao do eixo', 'm'), 'PAV_M2': ('Pavimento da pista (area entre as bor...
- const `ORDEM` L24 = list(CHAVES)

## `model/via_sinal.py`  (532 linhas)
- def `faixa_vel`(v) L91-93
- def `cadencias_validas`(v) L96-98
- def `cadencia_padrao`(v) L101-104
- def `largura_marca`(tipo, v, sub_tipo=None) L107-146
- def `cadencia_marca`(tipo, v, sub_tipo=None) L149-168
- def `comprimento`(pts) L171-172
- def `trecho`(pts, s0, s1) L175-192
- def `espaco_ajustado`(total, traco, espaco) L195-198
- def `tracejar`(pts, traco, espaco, ajustar=False) L201-215
- def `faixa_poligono`(pts, w) L218-222
- def `zebrado_poligono`(pts, w, angulo=45.0, espaçamento=0.5) L225-232
- def `_num`(s) L235-236
- def `configurar`(kw, sec) L239-328
- def `_marca`(tipo, nome, lado, ref, pts, w, tracejada, cad, ajustar) L331-335
- def `_marca_zebrada`(tipo, nome, lado, ref, pts, w, angulo, espacamento) L338-343
- def `_seta_poligono`(tipo, pts_ref, v, tipo_via='URBANA') L346-351
- def `marcas`(res, sec, cfg, lbo_recuo=0.15) L354-509
- def `quantificar`(via, ms) L512-532
- const `MBST4` L20 = 'MBST Vol. IV'
- const `CADENCIAS` L23 = (((1.0, 2.0, '1:2'), (2.0, 4.0, '1:2'), (2.0, 6.0, '1:3')), ((3.0, 6.0, '1:2'), (4.0, 8...
- const `PADRAO` L28 = (1, 3, 0)
- const `ROTULO_FAIXA` L29 = ('ate 60 km/h', 'acima de 60 e abaixo de 80 km/h', '80 km/h ou mais')
- const `CAMADA` L32 = {'LFO': 'SH_LFO', 'LMS': 'SH_LMS', 'LBO': 'SH_LBO', 'LFO4': 'SH_LFO4', 'LCO': 'SH_LCO',...
- const `COR` L42 = {'LFO': '#FFC800', 'LMS': '#FFFFFF', 'LBO': '#FFFFFF', 'LFO4': '#FFC800', 'LCO': '#FFC8...
- const `CHAVES` L54 = {'SH_LFO_M': ('Sinalizacao horizontal - LFO (extensao pintada)', 'm'), 'SH_LFO_M2': ('S...
- const `EIXOS` L80 = ('LFO-1', 'LFO-2', 'LFO-3', 'LFO-4', 'LCO', 'MFR', 'NENHUMA')
- const `LMSS` L81 = ('LMS-1', 'LMS-2', 'NENHUMA')
- const `MARCAS_LONGITUDINAIS` L84 = ('LFO-1', 'LFO-2', 'LFO-3', 'LFO-4', 'LCO', 'MFR', 'MFE', 'MFP', 'MCI')
- const `MARCAS_TRANSVERSais` L85 = ('LRE', 'LDP', 'FTP-1', 'FTP-2', 'LRV', 'MCC', 'MAC', 'MAE', 'MCF')
- const `MARCAS_CANALIZACAO` L86 = ('LCA', 'ZPA')
- const `MARCAS_ESTACIONAMENTO` L87 = ('LPP', 'MVE', 'MER')
- const `MARCAS_SETAS` L88 = ('PEM', 'MOF', 'IMC')

## `tests/conftest.py`  (9 linhas)
- const `TESTS_DIR` L4 = Path(__file__).resolve().parent
- const `ROOT_DIR` L5 = TESTS_DIR.parent

## `tests/test_aplicar_ajuste_janelas.py`  (26 linhas)
- def `test_transform_applies_every_anchor_once_and_is_idempotent`() L8-13
- def `test_missing_or_duplicated_anchor_changes_nothing`() L16-20
- def `test_crlf_preserved_and_methods_indented_like_class_body`() L23-26
- const `CTX` L3 = 'class X:\n def a(self):\n'
- const `SAMPLE` L4 = CTX + ''.join((old if i != 2 else old for i, (old, _n) in enumerate(A.PLAIN))).replace(...

## `tests/test_aplicar_hatch3.py`  (45 linhas)
- def `mk`(tmp_path, text=MAIN, newline=None) L8-13
- def `test_apply_idempotent_revert`(tmp_path, monkeypatch) L16-25
- def `test_crlf_and_anchor_errors`(tmp_path, monkeypatch) L28-45
- const `MAIN` L5 = 'import sys\n\ndef main():\n app = 1\n win = 2\n try:\n pass\n except Exception as exc:...

## `tests/test_aplicar_limpeza_testes.py`  (48 linhas)
- def `test_guard_wraps_block_once_keeps_rest_and_is_idempotent`() L10-16
- def `test_hgeo_edits_and_pytest_import`() L19-26
- def `test_core_and_sync_edits`() L29-35
- def `test_main_check_apply_revert_and_crlf`(tmp_path, monkeypatch) L38-48
- const `BLOCO_TESTE` L5 = "import sys, os, types\nclass _Qt: pass\nfor mod in ['PySide6', 'PySide6.QtCore']:\n sy...

## `tests/test_aplicar_selecao.py`  (42 linhas)
- def `mk`(tp, text=MAIN) L6-11
- def `test_apply_idempotent_revert`(tmp_path, monkeypatch) L14-23
- def `test_crlf_and_errors`(tmp_path, monkeypatch) L26-42
- const `MAIN` L3 = 'def main():\n app = 1\n win = 2\n\n win.show()\n return app.exec()\n'

## `tests/test_aplicar_tudo.py`  (52 linhas)
- def `mk`(tp, main=MAIN, crlf=False) L9-16
- def `test_apply_check_idempotent_revert`(tmp_path, monkeypatch) L19-32
- def `test_crlf_preserved_and_errors`(tmp_path, monkeypatch) L35-52
- const `MAIN` L3 = 'def main():\n app = 1\n win = 2\n\n win.show()\n return app.exec()\n'
- const `SEL` L4 = 'class X:\n def f(self):\n def mudou(*a, **k):\n r = antigo(*a, **k) if callable(antigo...
- const `TEST` L5 = 'import pytest\n\ndef test_a():\n assert 1\n\ndef test_command_manager_names_exist_in_r...

## `tests/test_aplicar_viadialog.py`  (42 linhas)
- def `mk`(tp, text=MAIN) L6-11
- def `test_apply_idempotent_revert`(tmp_path, monkeypatch) L14-23
- def `test_crlf_and_errors`(tmp_path, monkeypatch) L26-42
- const `MAIN` L3 = 'def main():\n app = 1\n win = 2\n\n win.show()\n return app.exec()\n'

## `tests/test_aplicar_viahatch.py`  (42 linhas)
- def `mk`(tp, text=MAIN) L6-11
- def `test_apply_idempotent_revert`(tmp_path, monkeypatch) L14-23
- def `test_crlf_and_errors`(tmp_path, monkeypatch) L26-42
- const `MAIN` L3 = 'def main():\n app = 1\n win = 2\n\n win.show()\n return app.exec()\n'

## `tests/test_aplicar_viaquant.py`  (36 linhas)
- def `mk`(tp, text=MAIN) L6-12
- def `test_apply_idempotent_revert_crlf_and_errors`(tmp_path, monkeypatch) L15-36
- const `MAIN` L3 = 'def main():\n app = 1\n win = 2\n\n win.show()\n return app.exec()\n'

## `tests/test_aplicar_viasinal.py`  (36 linhas)
- def `mk`(tp, text=MAIN, files=A.NEEDED) L6-12
- def `test_apply_idempotent_revert_crlf_and_missing_files`(tmp_path, monkeypatch) L15-36
- const `MAIN` L3 = 'def main():\n app = 1\n win = 2\n\n win.show()\n return app.exec()\n'

## `tests/test_aplicar_viasinal_diag.py`  (25 linhas)
- def `test_apply_idempotent_revert_crlf_missing`(tmp_path, monkeypatch) L6-25
- const `MAIN` L3 = 'def main():\n win = 2\n win.show()\n return 0\n'

## `tests/test_app_rl.py`  (159 linhas)
- class `MockEntity`() L17-23
  - self.* no __init__: `kind`, `points`, `layer`, `name`, `width`
  - def `__init__`(self, kind, points, layer='', name='', width=None) L18-23
- class `MockModel`() L25-27
  - self.* no __init__: `entities`
  - def `__init__`(self, entities) L26-27
- def `test_largura_faixa_margem`() L29-40
- def `test_area_poligono`() L42-57
- def `test_rl_por_bioma`() L59-67
- def `test_largura_faixa_margem_detalhado`() L69-80
- def `test_bioma_enum`() L82-90
- def `test_area_poligono_complexo`() L92-105
- def `test_identificar_rios_basico`() L107-128
- def `test_R_dict`() L130-139
- def `test_area_quadrado`() L141-147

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

## `tests/test_assistente_integration.py`  (432 linhas)
- class `TestAssistenteSuiteCarregamento`() L12-53
  - def `test_modulos_importam`(self) L15-29
  - def `test_config_carrega`(self) L31-43
  - def `test_dsl_carrega`(self) L45-53
- class `TestFatico`() L56-81
  - def `test_saudacao`(self) L59-62
  - def `test_parafrese`(self) L64-68
  - def `test_entrega_com_rodape`(self) L70-74
  - def `test_termo_dispensa`(self) L76-81
- class `TestInferencia`() L84-143
  - def `test_pipeline_sem_lacunas`(self) L87-114
  - def `test_pipeline_com_lacunas`(self) L116-143
- class `TestViabilidade`() L146-166
  - def `test_programa_cabe_no_lote`(self) L149-158
  - def `test_programa_nao_cabe`(self) L160-166
- class `TestAuditoria`() L169-190
  - def `test_auditar_banheiro`(self) L172-177
  - def `test_auditar_dormitorio`(self) L179-183
  - def `test_auditar_caso_uc001`(self) L185-190
- class `TestCorrecaoAssistida`() L193-234
  - def `test_gerar_propostas`(self) L196-206
  - def `test_aplicar_sem_aceite_nao_muda`(self) L208-220
  - def `test_aplicar_com_aceite_muda`(self) L222-234
- class `TestOrcamento`() L237-265
  - def `test_extrair_quantidades`(self) L240-255
  - def `test_orcamento_calcula`(self) L257-265
- class `TestDecisionLog`() L268-288
  - def `test_registrar_e_listar`(self) L271-279
  - def `test_to_json`(self) L281-288
- class `TestDecisionLogPersist`() L291-321
  - def `test_persistencia_arquivo`(self, tmp_path) L294-321
- class `TestBlocosNativos`() L324-348
  - def `test_biblioteca_carrega`(self) L327-329
  - def `test_categorias`(self) L331-335
  - def `test_regras_vinculadas`(self) L337-341
  - def `test_geometria_porta`(self) L343-348
- class `TestDSLRenderer`() L351-370
  - def `test_carrega_dsl_uc001`(self) L354-362
  - def `test_renderers_existem`(self) L364-370
- class `TestDecisionLogPersistIntegracao`() L373-397
  - def `test_hook_after_new`(self) L376-380
  - def `test_hook_before_import`(self) L383-388
  - def `test_hook_after_save`(self) L390-397
- class `TestIntegrationCommands`() L400-428
  - def `test_tool_analisar_pedido`(self) L403-408
  - def `test_tool_verificar_viabilidade`(self) L410-416
  - def `test_tool_auditar_ambiente`(self) L418-421
  - def `test_tool_orcar`(self) L423-428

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

## `tests/test_bloco1_alias.py`  (101 linhas)
- def `src`(rel) L9-11
- def `node_of`(rel, name) L14-18
- def `dict_of`(rel, name) L21-24
- def `test_new_aliases_point_to_the_autocad_commands`(key, expected) L39-42  @pytest.mark.parametrize('key,expected', list(NEW.items()))
- def `test_old_st_and_fi_removed_and_other_topo2_aliases_kept`() L45-50
- def `test_alias_dicts_have_no_duplicate_keys`() L53-57
- def `test_each_new_alias_lives_in_exactly_one_command_table`() L60-66
- def `test_set_based_aliases_osnap_paper_space_dimstyle_appload`() L69-75
- def `test_save_aliases_untouched`() L78-82
- def `test_suggest_ui_passes_extra_catalog_and_main_installs_qsave_before_show`() L85-89
- def `test_extra_catalog_names_are_valid_and_searchable`() L92-101
- const `HERE` L6 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
- const `NEW` L27 = {('core/topo2_commands.py', 'T2_ALIASES'): {'S': 'STRETCH', 'F': 'FILLET', 'ML': 'MLINE...
- const `TABLES` L33 = [('core/command_manager.py', 'ALIASES'), ('core/commands_ext.py', 'EXT_ALIASES'), ('cor...

## `tests/test_bloco1_fixes.py`  (225 linhas)
- class `_FakeLabel`() L41-72
  - self.* no __init__: `_text`, `_w`, `_min_w`, `_vis`, `policy`, `shown`
  - def `__init__`(self, text, width=0, visible=True) L42-48
  - def `text`(self) L50-51
  - def `width`(self) L53-54
  - def `minimumWidth`(self) L56-57
  - def `setMinimumWidth`(self, v) L59-62
  - def `setSizePolicy`(self, h, v) L64-65
  - def `isVisible`(self) L67-68
  - def `show`(self) L70-72
- class `_FakeItem`() L75-80
  - self.* no __init__: `_w`
  - def `__init__`(self, w) L76-77
  - def `widget`(self) L79-80
- class `_FakeForm`() L83-109
  - atributos de classe: `ItemRole = types.SimpleNamespace(LabelRole=0, FieldRole=1)`; `RowWrapPolicy = types.SimpleNamespace(DontWrapRows=1)`; `FieldGrowthPolicy = types.SimpleNamespace(ExpandingFieldsGrow=2)`
  - self.* no __init__: `_labels`, `_parent`, `wrap`, `growth`
  - def `__init__`(self, labels, parent=None) L88-92
  - def `rowCount`(self) L94-95
  - def `itemAt`(self, row, role) L97-100
  - def `parentWidget`(self) L102-103
  - def `setRowWrapPolicy`(self, p) L105-106
  - def `setFieldGrowthPolicy`(self, p) L108-109
- class `_FakeSizePolicy`() L112-113
  - atributos de classe: `Policy = types.SimpleNamespace(Preferred=5)`
- class `_FakeSignal`() L116-125
  - self.* no __init__: `fns`
  - def `__init__`(self) L117-118
  - def `connect`(self, fn) L120-121
  - def `emit`(self, *a) L123-125
- class `_FakeTab`() L128-130
  - self.* no __init__: `currentChanged`
  - def `__init__`(self) L129-130
- def `test_cogo_cmd_next_name_source_has_no_conflict_check`() L13-19
- def `test_cogo_cmd_next_name_exact_when_unused`() L22-38
- def `test_fix_form_sets_min_width_and_skips_empty_labels`() L133-144
- def `test_diag_lines_reports_forms_and_zero_width`() L147-155
- def `test_install_wires_commands_tabs_and_is_idempotent`(monkeypatch) L158-202
- def `test_form_labels_ast_no_undefined_names`() L205-225
- const `HERE` L10 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

## `tests/test_break.py`  (136 linhas)
- class `_Qt`() L6-7
  - atributos de classe: `Key_Escape = 16777216`; `Key_Space = 32`; `Key_Up = 16777235`; `Key_Down = 16777237`
- class `_QLineEdit`() L9-9
- class `_QTextEdit`() L10-10
- class `_QVBoxLayout`() L11-11
- class `_QWidget`() L12-12
- class `_QFont`() L13-13
- class `_QKeyEvent`() L14-14
- class `FakeCM`() L36-59
  - self.* no __init__: `logs`, `_cmd`, `_step`, `_pts`, `_sel`, `state`, `cli`, `viewport`, `outer`
  - def `__init__`(self) L37-56
  - def `push_undo`(self) L57-57
  - def `pop_undo`(self) L58-58
  - def `_finish`(self, msg=None) L59-59
- class `FakeWin`() L61-73
  - self.* no __init__: `model`, `adapter`, `viewport`, `state`, `commands`
  - def `__init__`(self) L62-73
- class `FakeEntity`() L75-82
  - self.* no __init__: `kind`, `points`, `layer`, `radius`, `closed`, `id`
  - def `__init__`(self, kind, points, layer='0', radius=1.0, closed=False) L76-82
- def `test_break_line_one_point`() L84-92
- def `test_break_line_two_points`() L94-102
- def `test_break_arc`() L104-111
- def `test_break_circle`() L113-120
- def `test_break_polyline`() L122-128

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

## `tests/test_cogo_cpoint_fix.py`  (148 linhas)
- class `_Qt`() L6-10
  - atributos de classe: `Key_Escape = 16777216`; `Key_Space = 32`; `Key_Up = 16777235`; `Key_Down = 16777237`
- class `_QLineEdit`() L12-12
- class `_QTextEdit`() L13-13
- class `_QVBoxLayout`() L14-14
- class `_QWidget`() L15-15
- class `_QFont`() L16-16
- class `_QKeyEvent`() L17-17
- class `FakeCM`() L38-56
  - self.* no __init__: `logs`, `_cmd`, `_step`, `_pts`, `_sel`, `state`, `cli`, `outer`
  - def `__init__`(self) L39-53
  - def `push_undo`(self) L54-54
  - def `pop_undo`(self) L55-55
  - def `_finish`(self, msg=None) L56-56
- class `FakeWin`() L58-63
  - self.* no __init__: `model`, `adapter`
  - def `__init__`(self) L59-63
- def `test_opt_rx_not_greedy`() L65-76
- def `test_submit_multiple_options_and_coords`() L78-100
- def `test_submit_options_then_coords_separate`() L102-122
- def `test_submit_case_insensitive_options`() L124-141

## `tests/test_cogo_d2.py`  (454 linhas)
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
- def `test_cpoint_session_clicks_options_and_typed_coordinates`() L337-359
- def `test_install_idempotent_passthrough_and_space_rules`() L362-373
- def `test_install_survives_broken_window`(capsys) L376-378
- def `ctrl_win`() L382-385
- def `test_controller_filter_sort_edit_select_zoom_group_csv`(tmp_path) L388-407
- def `m_z`(win, eid) L410-411
- def `test_controller_converts_legacy_points`() L414-419
- def `test_ui_module_has_no_undefined_names_and_install_sets_opener`() L422-445
- def `test_patch_files_are_wired`() L448-454

## `tests/test_cogo_d3.py`  (306 linhas)
- class `FakeCli`() L199-204
  - self.* no __init__: `lines`
  - def `__init__`(self) L200-201
  - def `log`(self, s) L203-204
- class `FakeCM`() L207-221
  - self.* no __init__: `undo`
  - def `__init__`(self) L208-209
  - def `push_undo`(self) L211-212
  - def `pop_undo`(self) L214-215
  - def `cancel`(self, silent=False) L217-218
  - def `start`(self, token) L220-221
- class `FakeAdapter`() L224-228
  - atributos de classe: `selected = set()`
  - def `refresh`(self, ids) L227-228
- def `fresh`() L14-18
- def `add`(m, name, x, y, z=0.0, code='', desc='') L21-22
- def `sample`() L25-32
- def `test_dxf_points_written_with_xyz_and_appid`(mod) L37-45  @pytest.mark.parametrize('mod', [dxf2000, dxf_native])
- def `test_dxf_points_roundtrip_xdata`(mod) L49-58  @pytest.mark.parametrize('mod', [dxf2000, dxf_native])
- def `gp`(tmp_path) L63-66  @pytest.fixture
- def `test_gpkg_props_keep_cogo_fields`(gp) L69-75
- def `test_gpkg_legacy_point_props_unchanged`(gp) L78-83
- def `test_gpkg_roundtrip_restores_cogo_fields`(gp) L86-96
- def `test_gpkg_merge_detects_attr_only_change`(gp) L99-109
- def `test_d3_helpers_ignore_files_without_extras`() L112-117
- def `write_grid`(path, lon0, lat_top, n, step, fn) L121-126
- def `hdir`(tmp_path) L130-137  @pytest.fixture
- def `test_grid_bilinear_exact_on_linear_field`(hdir) L140-149
- def `test_discover_polygon_selects_region_and_default`(hdir) L152-163
- def `test_load_rejects_irregular_grid`(tmp_path) L166-170
- def `test_two_grids_without_polygon_is_an_error`(hdir) L173-178
- def `test_validate_csv_ibge_layout`(hdir, tmp_path) L181-195
- def `mkwin`(model) L231-236
- def `cmdenv`(hdir, monkeypatch, tmp_path) L240-244  @pytest.fixture
- def `test_cmd_requires_grid_then_loads_and_converts`(cmdenv) L247-255
- def `test_cmd_aplicar_writes_z_ortho_and_undo_marker`(cmdenv, monkeypatch) L258-273
- def `test_cmd_validar_writes_log`(cmdenv, tmp_path) L276-284
- def `test_install_intercepts_only_hgeohnor`(cmdenv) L287-295
- def `test_real_ibge_residuals`() L302-306  @pytest.mark.skipif(not REAL or not os.path.isdir(REAL or ''), reason='defina VITACAD_HNOR_DIR (pasta hgeoHNOR2025) para validar com a planilha do IBGE')
- const `REAL` L298 = os.environ.get('VITACAD_HNOR_DIR')

## `tests/test_cogo_d3_fix1.py`  (71 linhas)
- def `fresh`() L9-13
- def `sample`() L16-24
- def `orig_loads`(monkeypatch) L28-31  @pytest.fixture
- def `test_r2000_loader_alone_skips_points`(orig_loads) L34-40
- def `test_patch_restores_points_from_r2000`(orig_loads) L43-53
- def `test_patch_is_idempotent_and_load_path_uses_it`(orig_loads, tmp_path) L56-62
- def `test_patch_without_points_changes_nothing`(orig_loads) L65-71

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

## `tests/test_command_sync.py`  (177 linhas)
- class `Sig`() L78-83
  - self.* no __init__: `fns`
  - def `__init__`(self) L79-80
  - def `connect`(self, f) L82-83
- class `Act`() L86-97
  - def `__init__`(self, text, menu=None) L87-88
  - def `text`(self) L90-91
  - def `menu`(self) L93-94
  - def `setToolTip`(self, t) L96-97
- class `Menu`() L100-115
  - def `__init__`(self, title='') L101-102
  - def `actions`(self) L104-105
  - def `addMenu`(self, title) L107-110
  - def `addAction`(self, label) L112-115
- class `Bar`(Menu) L118-119
- class `FakeWin`() L122-135
  - self.* no __init__: `bar`, `cli`, `_started`, `commands`, `_run`
  - def `__init__`(self, with_menus=True) L123-132
  - def `menuBar`(self) L134-135
- def `test_table_has_no_duplicate_names_and_every_row_is_complete`() L14-21
- def `test_catalog_adds_missing_names_and_fills_descriptions`() L24-32
- def `test_catalog_hidden_names_are_not_resurrected_and_wrapper_does_not_mutate_extra`() L35-39
- def `test_help_resolves_aliases_adds_sections_and_keeps_unknown_message`(monkeypatch) L42-61
- def `test_install_updates_polygon_help_and_is_idempotent`(monkeypatch) L64-75
- def `test_menus_created_in_right_hosts_run_commands_and_are_not_duplicated`() L138-150
- def `test_menu_fallback_to_tools_or_new_menu_when_host_missing`() L153-156
- def `test_every_menu_command_has_help_and_no_command_is_listed_twice`() L159-165
- def `test_names_used_exist_in_real_sources`() L168-177
- const `ROOT` L11 = pathlib.Path(__file__).resolve().parent.parent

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

## `tests/test_display.py`  (570 linhas)
- def `test_auto_profile_by_resolution`() L525-534
- def `test_font_does_not_shrink_like_layout`() L537-539
- def `test_json_roundtrip_and_bad_input`() L542-549
- def `test_screen_key`() L552-553
- def `test_scale_qss_keeps_font_and_thin_borders`() L556-562
- def `test_real_template_scales_and_stays_valid`() L565-570
- const `TEMPLATE` L8 = '\n/* ===== RESET & BASE ===== */\n* {\n outline: none;\n}\n\nQWidget {\n background: #...

## `tests/test_dxf_appid.py`  (91 linhas)
- def `dxf`(tables_extra=(), nl='\n') L11-12
- def `tables`(text) L15-17
- def `appid_names`(text) L20-22
- def `test_creates_table_when_missing_and_registers_used`() L25-32
- def `test_adds_only_missing_to_existing_table_and_updates_count`() L35-42
- def `test_crlf_and_no_trailing_newline_are_preserved`() L45-50
- def `test_noop_cases`() L53-60
- def `test_install_wraps_dumps_and_dumps_with_xdata_without_double_table`(monkeypatch) L63-86
- def `test_failure_in_postprocess_returns_original`(monkeypatch) L89-91
- const `HEAD` L6 = ['0', 'SECTION', '2', 'HEADER', '9', '$ACADVER', '1', 'AC1009', '0', 'ENDSEC']
- const `TABLES0` L7 = ['0', 'SECTION', '2', 'TABLES', '0', 'TABLE', '2', 'LAYER', '70', '1', '0', 'LAYER', '2...
- const `ENTS` L8 = ['0', 'SECTION', '2', 'ENTITIES', '0', 'POINT', '8', 'TOPO', '10', '1.0', '20', '2.0', ...

## `tests/test_dxf_check.py`  (94 linhas)
- def `model`(cls) L15-19
- def `like_real_project`(mod, cls) L22-29
- def `test_raw_r2000_is_rejected_and_fixed_one_is_clean`(mod, cls) L33-38  @pytest.mark.parametrize('mod,cls', [(dxf2000, CADModelFase3), (dxf_native, CADModelFase4)])
- def `test_detects_layer_without_390_and_line_number`() L41-45
- def `test_detects_unregistered_appid_r12`() L48-53
- def `test_detects_duplicate_handles_dangling_refs_and_handseed`() L56-62
- def `test_structure_errors`() L65-68
- def `test_report_and_file`(tmp_path) L71-78
- def `test_command_only_intercepts_dxfcheck`(tmp_path) L81-94
- const `OBJ` L9 = ['0', 'SECTION', '2', 'OBJECTS', '0', 'DICTIONARY', '5', 'C', '330', '0', '100', 'AcDbD...

## `tests/test_dxf_hatch.py`  (165 linhas)
- def `pairs`(text) L12-14
- def `build`(mod, cls) L17-22
- def `hatch_entities`(text) L25-37
- def `test_writer_hatch_now_correct_format`(mod, cls) L41-50  @pytest.mark.parametrize('mod,cls', MODELS)
- def `test_fixed_structure_matches_autocad`(mod, cls) L54-71  @pytest.mark.parametrize('mod,cls', MODELS)
- def `test_pattern_hatch_has_rotated_line_family`() L74-91
- def `test_everything_else_is_untouched`(mod, cls) L95-108  @pytest.mark.parametrize('mod,cls', MODELS)
- def `test_loader_reads_fixed_file`() L111-116
- def `test_untouched_inputs`() L119-126
- def `test_grammar_detects_97_without_330_and_missing_parts`() L129-136
- def `test_failure_returns_original`(monkeypatch) L139-142
- def `test_install_wraps_writers_and_check_once`(monkeypatch) L145-165
- const `MODELS` L9 = [(dxf2000, CADModelFase3), (dxf_native, CADModelFase4)]

## `tests/test_dxf_hatch2.py`  (97 linhas)
- def `mk`(solid=True, extra_pattern=True) L6-16
- def `txt`(groups, nl='\n', tail=True) L19-21
- def `codes`(t, which='HATCH') L24-31
- def `test_solid_loses_pattern_only_groups_and_keeps_47_98`() L34-44
- def `test_solid_without_47_gets_it`() L47-52
- def `test_pattern_hatch_and_other_text_untouched`() L55-60
- def `test_crlf_and_no_trailing_newline_preserved`() L63-67
- def `test_two_hatches_and_everything_else_unchanged`() L70-75
- def `test_failure_returns_original`(monkeypatch) L78-80
- def `test_install_wraps_writers_and_check`(monkeypatch) L83-97

## `tests/test_dxf_hatch3.py`  (113 linhas)
- def `doc`(*ents, nl='\n') L13-15
- def `codes`(text) L18-20
- def `_mods`(monkeypatch, names) L23-28
- def `test_edge_path_loses_47_and_is_idempotent`() L31-36
- def `test_edge_path_with_empty_pattern_data_cleaned`() L39-43
- def `test_polyline_path_gets_47_and_keeps_existing`() L46-52
- def `test_only_hatch_touched_and_crlf_kept`() L55-62
- def `test_pattern_mixed_and_garbage_untouched`() L65-75
- def `test_install_wraps_dumps_once_and_finds_underscore_names`(monkeypatch) L78-85
- def `test_save_wrapper_fixes_written_file`(monkeypatch, tmp_path) L88-102
- def `test_install_ignores_helper_modules_and_prints`(monkeypatch, capsys) L105-113
- const `EDGE` L6 = ['0', 'HATCH', '5', '15C', '330', '153', '100', 'AcDbEntity', '8', '0', '100', 'AcDbHat...
- const `POLY` L9 = ['0', 'HATCH', '5', '15D', '330', '153', '100', 'AcDbEntity', '8', '0', '100', 'AcDbHat...

## `tests/test_dxf_hatch_diag.py`  (84 linhas)
- def `tbl`(ms='1F') L4-6
- def `edges`(pts, close=True) L9-15
- def `hatch`(pts, owner='1F', solid=True, close=True, extra=False, with47=False) L18-26
- def `poly_hatch`(with47=True) L29-34
- def `doc`(ents, ms='1F') L37-39
- def `test_good_edge_hatch_and_good_polyline_hatch_have_no_findings`() L45-49
- def `test_47_rule_measured_in_autocad`() L52-54
- def `test_no_hatch_open_boundary_owner_pattern_groups_and_98`() L57-64
- def `test_self_intersection_detected`() L67-69
- def `test_r12_has_no_block_record_complaint`() L72-75
- def `test_main_exit_codes`(tmp_path, capsys) L78-84
- const `SQ` L42 = [(0, 0), (10, 0), (10, 10), (0, 10)]

## `tests/test_dxf_hatch_read.py`  (182 linhas)
- class `FakeLayer`() L108-110
  - self.* no __init__: `color`
  - def `__init__`(self, c='FFF') L109-110
- class `FakeModel`() L113-123
  - def `__init__`(self) L114-115
  - def `add_layer`(self, name, color='FFFFFF', lt='CONTINUOUS', lw=0.25) L117-118
  - def `hatch`(self, pts, pattern='LINES', angle=45.0, spacing=5.0) L120-123
- def `block`(pairs) L9-10
- def `doc`(*ents) L34-36
- def `pairs_of`(e) L39-40
- def `test_parse_user_edge_block_ignores_elevation_and_seed`() L43-46
- def `test_polyline_path_pattern_arc_and_island`() L49-58
- def `test_garbage_and_non_entities_hatch_ignored`() L61-64
- def `loads_like_dxf2000`(text) L67-93
- def `test_sanitize_fixes_the_loads_bug`() L96-105
- def `fake_dxfread`(monkeypatch) L126-140
- def `test_install_and_apply_create_hatches_and_fix_stats`(monkeypatch) L143-154
- def `test_failures_do_not_break_import`(monkeypatch) L157-170
- def `test_dxf2000_loads_receives_sanitized_text`(monkeypatch) L173-182
- const `NL` L6 = '\n'
- const `USER_EDGE` L13 = [('0', 'HATCH'), ('5', '15C'), ('330', '153'), ('100', 'AcDbEntity'), ('8', 'VIA_PAVIME...
- const `POLY` L20 = [('0', 'HATCH'), ('8', 'L2'), ('2', 'SOLID'), ('70', '1'), ('91', '1'), ('92', '7'), ('...
- const `PATTERN` L22 = [('0', 'HATCH'), ('8', 'P'), ('2', 'ANSI31'), ('70', '0'), ('91', '1'), ('92', '1'), ('...
- const `ARC` L26 = [('0', 'HATCH'), ('8', 'A'), ('2', 'SOLID'), ('70', '1'), ('91', '1'), ('92', '1'), ('9...
- const `ISLAND` L29 = USER_EDGE[:-6] + [('92', '1'), ('93', '3'), ('72', '1'), ('10', '3'), ('20', '7'), ('11...

## `tests/test_dxf_labels.py`  (178 linhas)
- class `E`() L21-23
  - def `__init__`(self, i, x, y, cp, layer='TOPO_PONTOS', kind='point') L22-23
- class `M`() L26-34
  - self.* no __init__: `entities`, `erased`
  - def `__init__`(self, ents) L27-29
  - def `erase`(self, ids) L31-34
- def `dxf`(nl='\n') L12-13
- def `pairs`(t) L16-18
- def `stub`(labels='auto', fields=('nome', 'cota')) L37-41
- def `env`(monkeypatch, tmp_path) L45-51  @pytest.fixture(autouse=True)
- def `model`() L54-56
- def `test_label_text_follows_fields`() L59-63
- def `test_process_adds_text_layer_and_keeps_rest`() L66-75
- def `test_height_option_and_layer_not_duplicated_if_present`() L78-83
- def `test_noop_cases`(monkeypatch) L86-96
- def `test_pdmode_pdsize_inserted_and_replaced`() L99-107
- def `test_crlf_preserved`() L110-112
- def `test_process_never_raises`(monkeypatch) L115-117
- def `test_cleanup_on_import_removes_only_label_texts`() L120-122
- def `test_install_wraps_everything_once`(monkeypatch) L125-149
- def `test_command_options_and_persistence`() L152-161
- def `test_install_command_intercepts_only_dxfpontos`(monkeypatch) L164-178
- const `HEAD` L6 = ['0', 'SECTION', '2', 'HEADER', '9', '$ACADVER', '1', 'AC1009', '0', 'ENDSEC']
- const `TAB` L7 = ['0', 'SECTION', '2', 'TABLES', '0', 'TABLE', '2', 'LAYER', '70', '2', '0', 'LAYER', '2...
- const `ENT` L9 = ['0', 'SECTION', '2', 'ENTITIES', '0', 'POINT', '8', 'TOPO_PONTOS', '10', '100.0', '20'...

## `tests/test_dxf_labels2000.py`  (156 linhas)
- class `StubDL`(types.SimpleNamespace) L13-14
- def `stub`(monkeypatch) L18-22  @pytest.fixture(autouse=True)
- def `pairs`(text) L25-27
- def `model`(cls) L30-34
- def `with_plotstyle`(text) L37-41
- def `records`(ps, name) L44-52
- def `entities_end`(ps) L55-57
- def `test_text_entities_layer_owner_and_handles`(mod, cls) L61-75  @pytest.mark.parametrize('mod,cls', MODELS)
- def `test_layer_registered_with_plotstyle_and_count`(mod, cls) L79-87  @pytest.mark.parametrize('mod,cls', MODELS)
- def `test_entities_and_later_sections_unchanged_and_idempotent`(mod, cls) L91-103  @pytest.mark.parametrize('mod,cls', MODELS)
- def `test_switches_pdmode_and_off`(stub) L106-117
- def `test_untouched_and_failures`(stub, monkeypatch) L120-127
- def `test_loader_reads_labeled_file`(stub) L130-135
- def `test_install_wraps_both_writers_once`(monkeypatch, stub) L138-150
- def `test_real_dxf_labels_names_exist`() L153-156
- const `MODELS` L9 = [(dxf2000, CADModelFase3), (dxf_native, CADModelFase4)]
- const `ITEMS` L10 = [(511001.0, 7926001.0, 2.0, 'P1 574.200'), (511011.0, 7926011.0, 2.0, 'P2 600.000')]

## `tests/test_dxf_layer_fix2.py`  (72 linhas)
- def `pairs`(txt) L7-9
- def `layer_records`(txt) L12-29
- def `test_every_layer_record_has_plotstyle_handle`(mod, cls) L36-43  @pytest.mark.parametrize('mod,cls', MODELS)
- def `test_objects_section_defines_plotstyle_placeholder`(mod, cls) L47-54  @pytest.mark.parametrize('mod,cls', MODELS)
- def `test_handles_stay_unique`(mod, cls) L58-63  @pytest.mark.parametrize('mod,cls', MODELS)
- def `test_r2000_still_reads_back`() L66-72
- const `MODELS` L32 = [(dxf2000, CADModelFase3), (dxf_native, CADModelFase4)]

## `tests/test_dxf_tables.py`  (165 linhas)
- def `pairs`(text) L12-14
- def `build`(mod, cls, appid_extra=False) L17-34
- def `table_names`(text) L37-39
- def `count_records`(text, table) L42-51
- def `handles`(text) L54-56
- def `test_all_nine_tables_in_autocad_order`(mod, cls) L60-61  @pytest.mark.parametrize('mod,cls', MODELS)
- def `test_counts_handles_and_handseed`(mod, cls) L65-86  @pytest.mark.parametrize('mod,cls', MODELS)
- def `test_appid_gets_every_1001_without_duplicate_table`(mod, cls) L90-102  @pytest.mark.parametrize('mod,cls', MODELS)
- def `test_idempotent_and_other_sections_untouched`(mod, cls) L106-110  @pytest.mark.parametrize('mod,cls', MODELS)
- def `test_vport_centered_on_drawing`(mod, cls) L114-120  @pytest.mark.parametrize('mod,cls', MODELS)
- def `test_duplicate_tables_are_left_alone`() L123-126
- def `test_r12_and_foreign_text_untouched`() L129-133
- def `test_crlf_preserved`() L136-138
- def `test_loader_still_reads_fixed_file`() L141-146
- def `test_failure_returns_original`(monkeypatch) L149-151
- def `test_install_wraps_both_writers_once`(monkeypatch) L154-165
- const `MODELS` L9 = [(dxf2000, CADModelFase3), (dxf_native, CADModelFase4)]

## `tests/test_edit2d_diag_fix.py`  (57 linhas)
- def `src`(rel) L10-12
- def `mkwin`(sg) L15-21
- def `test_suggester_catalog_is_a_plain_method`() L24-27
- def `test_diag_reads_catalog_when_it_is_a_method`() L30-34
- def `test_diag_lists_missing_commands_from_method_catalog`() L37-40
- def `test_diag_still_accepts_a_plain_dict_catalog`() L43-45
- def `test_diag_reports_catalog_error_without_crashing`() L48-57
- const `HERE` L5 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

## `tests/test_edit2d_names.py`  (277 linhas)
- class `FakeLabel`() L80-86
  - self.* no __init__: `t`
  - def `__init__`(self, t) L81-82
  - def `text`(self) L83-84
  - def `setText`(self, t) L85-86
- class `FakePanel`() L89-93
  - self.* no __init__: `labels`
  - def `__init__`(self, *labels) L90-91
  - def `findChildren`(self, cls) L92-93
- class `FakeTabs`() L96-104
  - def `__init__`(self, panels, texts) L97-98
  - def `indexOf`(self, p) L99-100
  - def `tabText`(self, i) L101-102
  - def `setTabText`(self, i, t) L103-104
- class `FakeAction`() L107-117
  - def `__init__`(self, t, menu=None, sep=False) L108-109
  - def `text`(self) L110-111
  - def `setText`(self, t) L112-113
  - def `menu`(self) L114-115
  - def `isSeparator`(self) L116-117
- class `FakeToolbar`() L120-130
  - def `__init__`(self, title, labels=()) L121-122
  - def `windowTitle`(self) L123-124
  - def `setWindowTitle`(self, t) L125-126
  - def `findChildren`(self, cls) L127-128
  - def `addWidget`(self, w) L129-130
- class `FakeMenu`() L133-143
  - def `__init__`(self, title='', parent=None) L134-135
  - def `addAction`(self, a) L136-137
  - def `actions`(self) L138-139
  - def `insertMenu`(self, before, menu) L140-141
  - def `addMenu`(self, menu) L142-143
- class `FakeButton`() L146-155
  - self.* no __init__: `menu`
  - def `__init__`(self) L149-150
  - def `setText`(self, t) L151-151
  - def `setToolButtonStyle`(self, s) L152-152
  - def `setPopupMode`(self, m) L153-153
  - def `setMenu`(self, m) L154-154
  - def `setToolTip`(self, t) L155-155
- class `FakeWin`() L163-189
  - self.* no __init__: `p`, `tabs`, `group`, `acts`, `bar`, `mb`, `cli`, `commands`
  - def `__init__`(self, with_group=True) L164-177
  - def `menuBar`(self) L178-179
  - def `findChildren`(self, cls) L180-181
  - def `findChild`(self, cls, name) L182-183
  - def `_action`(self, label, slot, tip=None, ic=None) L184-185
  - def `_run`(self, c) L186-187
  - def `_insert_before_help`(self, m) L188-189
- def `src`(rel) L13-15
- def `const`(rel, name) L18-22
- def `test_command_module_names_are_real`() L25-29
- def `test_catalog_extra_lists_all_commands_and_diag`() L32-42
- def `test_tab_attrs_and_old_texts_exist_in_window_sources`() L45-51
- def `test_header_and_action_texts_exist_in_sources`() L54-61
- def `test_group_menu_bar_and_aliases_exist`() L64-71
- def `test_main_installs_new_modules_before_show`() L74-77
- def `patched`(monkeypatch) L193-196  @pytest.fixture
- def `tables`() L199-201
- def `test_panel_names_apply_and_idempotent`(patched) L204-216
- def `test_panel_names_reports_missing_panel`(patched) L219-224
- def `test_panel_names_install_and_diag_command`(patched, monkeypatch) L227-236
- def `test_edit2d_menu_inserted_before_first_separator`(patched) L239-248
- def `test_edit2d_menu_falls_back_without_group`(patched) L251-256
- def `test_edit2d_diag_runs_and_passes_other_commands`(patched) L259-267
- def `test_edit2d_commands_dispatch_through_run`(patched) L270-277
- const `HERE` L7 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
- const `QT` L158 = types.SimpleNamespace(Qt=types.SimpleNamespace(ToolButtonStyle=types.SimpleNamespace(To...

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

## `tests/test_hatch_variantes.py`  (51 linhas)
- def `doc`(nl='\n') L10-12
- def `tags`(text) L15-17
- def `test_variants_have_expected_tails`() L20-28
- def `test_polyline_variants_have_4_vertices_and_edges_variants_keep_them`() L31-39
- def `test_crlf_preserved_and_main`(tmp_path, capsys) L42-51
- const `BLOCK` L3 = ['0', 'HATCH', '5', '15C', '330', '153', '100', 'AcDbEntity', '8', '0', '100', 'AcDbHat...

## `tests/test_help_cobertura.py`  (212 linhas)
- class `TestHelpEstrutura`() L6-39
  - def `test_all_help_nao_vazio`(self) L9-11
  - def `test_todos_tem_estrutura_dict`(self) L13-19
  - def `test_nenhum_modo_legado_inesperado`(self) L21-27
  - def `test_todos_tem_exemplo`(self) L29-34
  - def `test_todos_tem_descricao`(self) L36-39
- class `TestHelpModos`() L42-50
  - def `test_modos_validos`(self) L45-50
- class `TestHelpComandosEspecificos`() L53-88
  - def `test_comandos_bloco_v`(self) L56-62
  - def `test_comandos_bloco_vi`(self) L64-68
  - def `test_comandos_via`(self) L70-74
  - def `test_comandos_trafego`(self) L76-81
  - def `test_ajuda_lacunas_existe`(self) L83-88
- class `TestHelpFuncaoGetHelp`() L91-122
  - def `test_get_help_sem_argumento_lista_todos`(self) L94-99
  - def `test_get_help_comando_existente`(self) L101-108
  - def `test_get_help_comando_inexistente`(self) L110-115
  - def `test_get_help_alias`(self) L117-122
- class `TestHelpLacunas`() L125-139
  - def `test_get_lacunas_retorna_lista`(self) L128-131
  - def `test_lacunas_formato`(self) L134-139
- class `TestHelpFormatoSaida`() L142-160
  - def `test_format_help_entry`(self) L145-151
  - def `test_list_all_help_agrupa_por_modo`(self) L153-160
- class `TestHelpIntegracao`() L163-173
  - def `test_all_help_contem_comandos_reais`(self) L166-173
- class `TestHelpComandosBlocoIVF`() L176-188
  - def `test_trafego_subcomandos_tem_ajuda`(self) L179-188
- class `TestHelpComandosBlocoIVG`() L191-196
  - def `test_decision_log_tem_ajuda`(self) L194-196
- class `TestHelpComandosAssistente`() L199-208
  - def `test_assistente_tools_tem_ajuda`(self) L202-208

## `tests/test_hgeohnor.py`  (112 linhas)
- class `_Qt`() L7-8
  - atributos de classe: `Key_Escape = 16777216`; `Key_Space = 32`; `Key_Up = 16777235`; `Key_Down = 16777237`
- class `_QLineEdit`() L10-10
- class `_QTextEdit`() L11-11
- class `_QVBoxLayout`() L12-12
- class `_QWidget`() L13-13
- class `_QFont`() L14-14
- class `_QKeyEvent`() L15-15
- def `test_hgeohnor_sem_grade`() L35-44
- def `test_hgeohnor_singleton`() L46-55
- def `test_converter_elip_para_orto`() L57-65
- def `test_criar_pontos_validacao_ibge_exemplo`() L67-77
- def `test_validar_com_pontos_ibge`() L79-88
- def `test_diag_hgeohnor`() L90-103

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

## `tests/test_mmq.py`  (137 linhas)
- def `test_mmq_simple_square`() L9-54
- def `test_mmq_outlier_detection`() L57-78
- def `test_mmq_precision_report`() L81-101
- def `test_mmq_covariance_matrix`() L104-129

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

## `tests/test_no_pyside_stubs.py`  (18 linhas)
- def `test_no_test_file_replaces_pyside6_unconditionally`() L8-18
- const `TESTS` L4 = pathlib.Path(__file__).resolve().parent
- const `PADRAO` L5 = re.compile('^(sys\\.modules\\[.*PySide6.*\\]\\s*=|for mod in \\[.*PySide6)', re.M)

## `tests/test_orcamento.py`  (75 linhas)
- def `test_parse_numero`() L15-20
- def `test_ler_tabela_with_warnings_and_defaults`() L23-32
- def `test_ler_tabela_cp1252_file`(tmp_path) L35-39
- def `test_calcular_links_pending_units_factor_and_bdi`() L45-58
- def `test_json_roundtrip_and_csv`(tmp_path) L61-75
- const `TAB` L5 = 'Codigo;Descricao;Unidade;Preco Unitario;Data-Base;UF\nA1;Pavimento CBUQ;m2;R$ 1.234,56...
- const `CH` L42 = {'PAV_M2': ('Pavimento', 'm2'), 'MEIOFIO_M': ('Meio-fio', 'm'), 'PLACA_UN': ('Placas', ...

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

## `tests/test_project_mode.py`  (100 linhas)
- class `_Qt`() L10-11
  - atributos de classe: `Key_Escape = 16777216`; `Key_Space = 32`; `Key_Up = 16777235`; `Key_Down = 16777237`
- class `_QLineEdit`() L13-13
- class `_QTextEdit`() L14-14
- class `_QVBoxLayout`() L15-15
- class `_QWidget`() L16-16
- class `_QFont`() L17-17
- class `_QKeyEvent`() L18-18
- def `test_config_roundtrip`() L41-59
- def `test_mode_enum`() L62-67
- def `test_config_from_dict`() L70-82
- def `test_toggle_mode_sequence`() L85-92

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

## `tests/test_rtk_ntrip.py`  (141 linhas)
- class `TestNtripUrlParsing`() L8-28
  - def `test_parse_ntrip_url_valida`(self) L11-19
  - def `test_parse_ntrip_url_invalida`(self) L21-28
- class `TestNtripClient`() L31-53
  - def `test_instancia_ntrip_client`(self) L34-47
  - def `test_set_position`(self) L49-53
- class `TestRtcmParsing`() L56-73
  - def `test_parse_rtcm3_preambulo`(self) L59-65
  - def `test_parse_rtcm3_buffer_vazio`(self) L67-73
- class `TestRtcmProcessor`() L76-86
  - def `test_msmtypes_contem_tipos_comuns`(self) L79-86
- class `TestRealTimeProcessor`() L89-106
  - def `test_setup_sem_bin_dir`(self) L92-97
  - def `test_setup_com_bin_dir`(self) L99-106
- class `TestRtkCommands`() L109-137
  - def `test_comando_rtk_tempor_help`(self) L112-125
  - def `test_comando_invalido`(self) L127-137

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

## `tests/test_selection_tools.py`  (316 linhas)
- class `Sig`() L10-24
  - self.* no __init__: `fns`
  - def `__init__`(self) L11-12
  - def `connect`(self, f) L14-15
  - def `disconnect`(self, f) L17-20
  - def `emit`(self, *a) L22-24
- class `Rect`() L27-41
  - self.* no __init__: `_v`
  - def `__init__`(self, l, t, r, b) L28-29
  - def `left`(self) L31-32
  - def `top`(self) L34-35
  - def `right`(self) L37-38
  - def `bottom`(self) L40-41
- class `Pt`() L44-52
  - def `__init__`(self, x, y) L45-46
  - def `x`(self) L48-49
  - def `y`(self) L51-52
- class `Adapter`() L55-72
  - self.* no __init__: `_built`
  - def `__init__`(self) L56-58
  - def `set_selection`(self, ids) L60-63
  - def `rebuild`(self) L65-66
  - def `_build`(self, e) L68-72
- def `make`() L75-127
- def `order`(m) L130-131
- def `test_reordenar_front_back_above_under_and_identity`() L134-149
- def `test_above_takes_reference_z_and_default_when_unset`() L152-160
- def `test_hatchtoback_and_texttofront_and_undo`() L163-174
- def `test_drawing_with_nothing_to_move_logs`() L177-183
- def `test_drawing_order_session_front_via_all_enter_option`() L186-198
- def `test_drawing_order_session_above_reference_by_clicks`() L201-218
- def `test_drawing_order_uses_preselection_and_enter_means_back_and_escape`() L221-231
- def `test_ctrl_shift_click_toggles_and_plain_click_is_original`(monkeypatch) L234-250
- def `test_ctrl_window_adds_shift_window_removes_plain_original`(monkeypatch) L253-266
- def `test_modifier_click_is_ignored_inside_other_commands`(monkeypatch) L269-275
- def `test_install_is_idempotent_and_routes_other_commands`(monkeypatch) L278-287
- def `test_adapter_build_applies_draw_z`() L290-296
- def `test_filter_categories_and_apply`() L299-310
- def `test_qt_parts_compile_and_modifiers_fallback_without_qt`() L313-316

## `tests/test_selection_tools_names.py`  (25 linhas)
- def `read`(rel) L6-8
- def `test_names_used_by_selection_tools_exist_in_real_sources`() L11-25
- const `ROOT` L3 = pathlib.Path(__file__).resolve().parent.parent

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

## `tests/test_trafego.py`  (385 linhas)
- class `TestDVU`() L7-38
  - def `test_dvu_tabela_valores_oficiais`(self) L10-19
  - def `test_dvu_tabela_velocidade_inexistente_levanta_erro`(self) L21-26
  - def `test_verificar_proibicao_ultrapassagem_proibir`(self) L28-32
  - def `test_verificar_proibicao_ultrapassagem_permitir`(self) L34-38
- class `TestLRV`() L41-66
  - def `test_largura_lrv_cortes_corretos`(self) L44-52
  - def `test_cadencia_lrv_usa_tabela_mbst`(self) L54-66
- class `TestDVP`() L69-105
  - def `test_calcular_dvp_analitico_basico`(self) L72-83
  - def `test_dvp_gradiente_aclive_reduz_distancia`(self) L85-89
  - def `test_dvp_gradiente_declive_aumenta_distancia`(self) L91-95
  - def `test_atrito_longitudinal_interpolacao`(self) L97-105
- class `TestCapacidadeELOS`() L108-166
  - def `test_capacidade_faixa_basica_valores_razoaveis`(self) L111-115
  - def `test_capacidade_faixa_exclusiva_maior`(self) L117-121
  - def `test_los_rodovia_pista_simples_retorna_los_valido`(self) L123-132
  - def `test_los_rodovia_multiplas_faixas_retorna_los_valido`(self) L134-141
  - def `test_los_autoestrada_retorna_los_valido`(self) L143-149
  - def `test_los_semaforizado_retorna_dict`(self) L151-160
  - def `test_los_nao_semaforizado_saturado_retorna_F`(self) L162-166
- class `TestVeiculosDNIT`() L169-199
  - def `test_veiculos_dnit_tem_5_categorias`(self) L172-178
  - def `test_dimensoes_dnit_conferem_tabela`(self) L180-192
  - def `test_veiculos_especiais_tem_status_pendente`(self) L194-199
- class `TestSweptPath`() L202-224
  - def `test_calcular_trajetoria_ackermann_retorna_trajetoria`(self) L205-214
  - def `test_verificar_interferencia_swept_detecta_conflito`(self) L216-224
- class `TestSemaforo`() L227-261
  - def `test_calcular_tempos_semaforo_webster_ciclo_valido`(self) L230-236
  - def `test_validar_ciclo_semaforico_detecta_erros`(self) L238-247
  - def `test_amarelo_minimo_3s`(self) L249-254
  - def `test_vermelho_todos_minimo_2s`(self) L256-261
- class `TestIntersecao`() L264-304
  - def `test_validar_intersecao_basica_retorna_avisos`(self) L267-279
  - def `test_validar_intersecao_angulo_obliquo_avisa`(self) L281-292
  - def `test_validar_intersecao_faixa_estreita_avisa`(self) L294-304
- class `TestCadenciaMBST`() L307-332
  - def `test_faixa_velocidade_cortes`(self) L310-316
  - def `test_cadencia_padrao_acordada`(self) L318-322
  - def `test_cadencias_validas_lista_correta`(self) L324-332
- class `TestRastreabilidade`() L335-364
  - def `test_resultado_para_dict_serializa_dataclass`(self) L338-349
  - def `test_gerar_relatorio_rastreabilidade_json_valido`(self) L351-364
- class `TestConvexHull`() L367-381
  - def `test_convex_hull_quadrado`(self) L370-375
  - def `test_convex_hull_pontos_colineares`(self) L377-381

## `tests/test_trafego_cmd.py`  (309 linhas)
- class `TestTrafegoCmdInstalacao`() L7-47
  - def `test_instalacao_registra_alias`(self) L10-29
  - def `test_instalacao_idempotente`(self) L31-47
- class `TestTrafegoCmdSubcomandos`() L50-240
  - def `win_mock`(self) L54-68  @pytest.fixture
  - def `test_dvu_proibir`(self, win_mock) L70-76
  - def `test_dvu_permitir`(self, win_mock) L78-82
  - def `test_dvu_velocidade_invalida`(self, win_mock) L84-88
  - def `test_dvp_calculo_basico`(self, win_mock) L90-97
  - def `test_dvp_com_parametros`(self, win_mock) L99-105
  - def `test_lrv_retorna_largura_e_cadencia`(self, win_mock) L107-113
  - def `test_los_pista_simples`(self, win_mock) L115-123
  - def `test_los_multiplas_faixas`(self, win_mock) L125-131
  - def `test_los_autoestrada`(self, win_mock) L133-138
  - def `test_los_semaforo`(self, win_mock) L140-148
  - def `test_los_nao_semaforo`(self, win_mock) L150-154
  - def `test_swept_veiculo_dnit`(self, win_mock) L156-166
  - def `test_swept_veiculo_especial`(self, win_mock) L168-174
  - def `test_swept_veiculo_desconhecido`(self, win_mock) L176-181
  - def `test_semaforo_webster`(self, win_mock) L183-190
  - def `test_intersecao_validar`(self, win_mock) L192-204
  - def `test_intersecao_angulo_obliquo_avisa`(self, win_mock) L206-219
  - def `test_veiculos_lista`(self, win_mock) L221-228
  - def `test_capacidade`(self, win_mock) L230-234
  - def `test_subcomando_desconhecido`(self, win_mock) L236-240
- class `TestTrafegoCmdStartWrapper`() L243-263
  - def `test_start_intercepta_trafego`(self) L246-263
- class `TestTrafegoDiagInstalacao`() L266-305
  - def `test_instalacao_registra_diag`(self) L269-280
  - def `test_diag_e_refresh_interceptados`(self) L282-305

## `tests/test_trafego_diag.py`  (193 linhas)
- class `TestTrafegoDiag`() L6-113
  - def `win_com_entidades_trafego`(self) L10-51  @pytest.fixture
  - def `test_diagnostico_lista_entidades_trafego`(self, win_com_entidades_trafego) L53-64
  - def `test_diagnostico_verifica_model_trafego_carregado`(self, win_com_entidades_trafego) L66-74
  - def `test_diagnostico_sem_adapter_itens`(self) L76-90
  - def `test_refresh_chama_rebuild_e_update`(self, win_com_entidades_trafego) L92-100
  - def `test_refresh_sem_rebuild_retorna_erro`(self) L102-113
- class `TestTrafegoDiagInstall`() L116-189
  - def `test_install_registra_flag`(self) L119-134
  - def `test_install_idempotente`(self) L136-152
  - def `test_start_intercepta_diag_e_refresh`(self) L154-189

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

## `tests/test_via_cmd.py`  (196 linhas)
- class `Cli`() L8-13
  - self.* no __init__: `lines`
  - def `__init__`(self) L9-10
  - def `log`(self, m) L12-13
- class `Cm`() L16-27
  - def `__init__`(self, model) L17-18
  - def `push_undo`(self) L20-21
  - def `cancel`(self, silent=False) L23-24
  - def `start`(self, token) L26-27
- class `Ad`() L30-38
  - def `__init__`(self) L31-32
  - def `add`(self, i) L34-35
  - def `remove`(self, ids) L37-38
- def `make`() L41-44
- def `eixo`(win, m, pts=((0, 0), (100, 0), (100, 80))) L47-50
- def `test_real_model_api_names_used_by_the_command`() L53-56
- def `test_command_manager_names_exist_in_real_source`() L59-63
- def `test_help_secoes_e_edicao_de_secao`() L64-74
- def `test_gerar_exige_selecao_e_desenha_camadas_e_alcas`() L77-90
- def `test_hatch_e_alcas_off`() L93-98
- def `test_apagar_regerar_lista_e_diag`() L101-112
- def `test_alcas_csv_e_normas`(tmp_path) L115-125
- def `test_salvar_carregar_roundtrip`(tmp_path) L128-141
- def `test_subcomando_desconhecido_e_wrapper_install`() L144-155
- def `test_falha_interna_e_relatada_sem_levantar`(monkeypatch) L158-163
- def `test_secao_unidades_cm_e_presets_sudecap`() L166-177
- def `test_gerar_com_opcoes_de_placas`() L180-187
- def `test_exporta_dxf_r12_e_r2000_sem_erro`() L190-196

## `tests/test_via_dialog.py`  (195 linhas)
- class `Cli`() L15-20
  - self.* no __init__: `lines`
  - def `__init__`(self) L16-17
  - def `log`(self, m) L19-20
- def `make`() L23-32
- def `eixo`(win, m, pts=((0, 0), (100, 0), (100, 80))) L35-38
- def `test_parse_faixas`() L41-45
- def `test_lado_roundtrip_and_secao_do_formulario_mirror`() L48-62
- def `test_modelos_sudecap_fill_fields_and_text`() L65-72
- def `test_comando_gerar_syntax_and_end_to_end_with_hatch`() L75-95
- def `test_save_load_export_with_spaces_in_path`(tmp_path) L98-114
- def `test_install_routes_via_and_help`(monkeypatch) L117-131
- def `_real_qt`() L134-143
- def `test_dialog_builds_and_edits_with_real_qt`() L146-183
- def `test_names_used_exist_in_real_sources`() L186-195

## `tests/test_via_eixo_cmd.py`  (256 linhas)
- class `_FakeCursor`() L10-17
  - self.* no __init__: `x_`, `y_`
  - def `__init__`(self, x, y) L11-13
  - def `x`(self) L14-15
  - def `y`(self) L16-17
- class `_FakeViewport`() L20-26
  - self.* no __init__: `cursor_scene_pos`, `point_clicked`, `coordinates_changed`, `cancel_command`, `viewport`
  - def `__init__`(self) L21-26
- class `_FakeState`() L29-35
  - self.* no __init__: `pick_only`
  - def `__init__`(self) L30-31
  - def `begin_command`(self, name) L32-33
  - def `end_command`(self) L34-35
- class `_FakeEntity`() L38-43
  - self.* no __init__: `id`, `kind`, `points`, `layer`
  - def `__init__`(self, eid, kind, points, layer='0') L39-43
- class `_FakeModel`() L46-70
  - self.* no __init__: `entities`, `layers`, `current_layer`, `_next_id`, `_undid`
  - def `__init__`(self) L47-52
  - def `add_layer`(self, nome, cor) L53-55
  - def `polyline`(self, pts, closed=False) L56-60
  - def `line`(self, p1, p2) L61-65
  - def `erase`(self, ids) L66-68
  - def `push_undo`(self) L69-70
- class `_FakeAdapter`() L73-84
  - self.* no __init__: `model`, `added`, `removed`, `selection`
  - def `__init__`(self, model) L74-78
  - def `add`(self, eid) L79-80
  - def `remove`(self, eids) L81-82
  - def `set_selection`(self, ids) L83-84
- class `_FakeCli`() L87-91
  - self.* no __init__: `linhas`
  - def `__init__`(self) L88-89
  - def `log`(self, msg) L90-91
- class `_FakeCommands`() L94-119
  - self.* no __init__: `model`, `state`, `adapter`, `cli`, `_cmd`, `_step`, `_pts`, `_sel`, `_via_eixo_installed`, `_via_eixo_sess`, `_undid`
  - def `__init__`(self, model, state, adapter, cli) L95-106
  - def `cancel`(self, silent=True) L107-108
  - def `start`(self, token) L109-110
  - def `end_command`(self) L111-115
  - def `_finish`(self, msg=None) L116-117
  - def `push_undo`(self) L118-119
- class `_FakeWin`() L122-130
  - self.* no __init__: `model`, `state`, `viewport`, `adapter`, `scene`, `cli`, `commands`
  - def `__init__`(self) L123-130
- def `test_iniciar_sem_argumentos`() L133-142
- def `test_ajuda`() L145-153
- def `test_iniciar_sessao`() L156-164
- def `test_adicionar_pontos`() L167-178
- def `test_finalizar_cria_polilinha`() L181-198
- def `test_finalizar_com_menos_de_2_pontos_falha`() L201-212
- def `test_cancelar_limpa_estado`() L215-225
- def `test_preview_desenha_linha_elastica`() L228-239
- def `test_opcao_desconhecida`() L242-247
- def `test_nomes_reais_conferidos`() L250-256

## `tests/test_via_hatch_faixas.py`  (96 linhas)
- class `Layer`() L7-9
  - self.* no __init__: `color`
  - def `__init__`(self, c) L8-9
- class `Model`() L12-22
  - def `__init__`(self) L13-14
  - def `add_layer`(self, name, color='FFFFFF', lt='CONTINUOUS', lw=0.25) L16-17
  - def `hatch`(self, pts, pattern='LINES', angle=45.0, spacing=5.0) L19-22
- def `res`() L25-28
- def `fake_mod`(monkeypatch) L31-54
- def `mkwin`() L57-59
- def `test_real_key_with_underscore_meio_fio_gets_hatch_with_hash_colors`(monkeypatch) L62-73
- def `test_off_failure_and_sincronizar`(monkeypatch) L76-96

## `tests/test_via_param.py`  (139 linhas)
- def `area`(pts) L6-7
- def `test_perfil_coletora_offsets_and_cotas`() L10-19
- def `test_perfil_with_median_shoulder_parking`() L22-30
- def `test_secao_dict_roundtrip`() L33-37
- def `test_gerar_reta_linhas_poligonos_e_alcas`() L40-53
- def `test_alcas_off_and_short_axis`() L56-60
- def `test_curva_concordancia_comprimento_e_raio`() L63-78
- def `test_aviso_raio_menor_que_largura`() L81-83
- def `test_deslocar_mitra_e_estacionar_azimute`() L86-92
- def `test_validar_contra_mbst_e_nbr9050`() L95-101
- def `test_largura_linha_por_velocidade`() L104-106
- def `test_alcas_de_placas_urbana_reta_e_curva`() L109-119
- def `test_placas_rural_override_e_aviso_de_calcada`() L122-131
- def `test_presets_sudecap_e_valores_livres`() L134-139

## `tests/test_via_persist.py`  (358 linhas)
- class `TestViaPersistida`() L12-72
  - def `test_criar_via_persistida`(self) L15-32
  - def `test_via_para_persistida`(self) L34-58
  - def `test_persistida_para_via`(self) L60-72
- class `TestSidecarVias`() L75-121
  - def `test_sidecar_serializacao`(self) L78-91
  - def `test_sidecar_desserializacao`(self) L93-109
  - def `test_sidecar_com_secoes`(self) L111-121
- class `TestExportImportSidecar`() L124-190
  - def `test_exportar_vias_para_sidecar`(self) L127-164
  - def `test_importar_vias_de_sidecar`(self) L166-190
- class `TestGPKG`() L193-248
  - def `test_schema_criacao_tabelas`(self) L196-202
  - def `test_salvar_carregar_gpkg`(self) L204-248
- class `TestDXF`() L251-277
  - def `test_ler_via_dxf_xdata`(self) L254-269
  - def `test_ler_via_dxf_xdata_invalido`(self) L271-277
- class `TestReaplicarSinalizacao`() L280-331
  - def `test_reaplicar_sinalizacao_sem_vias`(self) L283-291
  - def `test_reaplicar_sinalizacao_sem_sinal`(self) L293-302
  - def `test_reaplicar_sinalizacao_ja_existente`(self) L304-331
- class `TestUID`() L334-354
  - def `test_gerar_uid_unico`(self) L337-340
  - def `test_sincronizar_uids_dxf`(self) L342-354

## `tests/test_via_placas.py`  (156 linhas)
- def `test_biblioteca_nao_vazia`() L9-11
- def `test_placas_tem_categorias_validas`() L14-17
- def `test_placas_tem_formatos_validos`() L20-23
- def `test_placas_nao_confirmadas_inicialmente`() L26-29
- def `test_buscar_placa_existente`() L32-38
- def `test_buscar_placa_inexistente`() L41-43
- def `test_buscar_placa_case_insensitive`() L46-49
- def `test_placas_por_categoria`() L52-56
- def `test_dimensoes_circulo`() L59-63
- def `test_dimensoes_retangulo`() L66-70
- def `test_incluir_placa_valida`() L73-83
- def `test_incluir_placa_codigo_vazio`() L86-90
- def `test_incluir_placa_categoria_invalida`() L93-97
- def `test_incluir_placa_formato_invalido`() L100-104
- def `test_incluir_placa_circular_sem_diametro`() L107-111
- def `test_apagar_placa`() L114-120
- def `test_apagar_placa_inexistente`() L123-125
- def `test_posicao_padrao`() L128-134
- def `test_resumo_biblioteca`() L137-141
- def `test_nomes_reais_conferidos`() L144-156

## `tests/test_via_placas_cmd.py`  (165 linhas)
- class `_FakeCli`() L11-15
  - self.* no __init__: `linhas`
  - def `__init__`(self) L12-13
  - def `log`(self, msg) L14-15
- class `_FakeModel`() L18-27
  - self.* no __init__: `entities`, `vias`, `vias_secoes`, `via_placas_pos`
  - def `__init__`(self) L19-23
  - def `push_undo`(self) L24-25
  - def `erase`(self, ids) L26-27
- class `_FakeCommands`() L30-35
  - self.* no __init__: `start`, `_vc_placas_installed`
  - def `__init__`(self) L31-33
  - def `cancel`(self, silent=True) L34-35
- class `_FakeWin`() L38-44
  - self.* no __init__: `model`, `cli`, `selected`, `adapter`, `commands`
  - def `__init__`(self) L39-44
- def `_instalar`(win) L47-48
- def `test_help_sem_subcomando`() L51-58
- def `test_list_placas`() L61-68
- def `test_buscar_placa_existente`() L71-76
- def `test_buscar_placa_inexistente`() L79-84
- def `test_incluir_placa`() L87-95
- def `test_incluir_placa_args_insuficientes`() L98-103
- def `test_apagar_placa_inexistente`() L106-111
- def `test_posicionar_sem_via`() L114-119
- def `test_posicionar_placa_inexistente`() L122-128
- def `test_posicionar_valido`() L131-141
- def `test_inventario_sem_placas`() L144-149
- def `test_subcomando_desconhecido`() L152-157
- def `test_nomes_reais_conferidos`() L160-165

## `tests/test_via_quant.py`  (99 linhas)
- class `Cli`() L54-59
  - self.* no __init__: `lines`
  - def `__init__`(self) L55-56
  - def `log`(self, m) L58-59
- def `_res`(nome='COLETORA4F', pts=((0, 0), (100, 0)), **kw) L12-14
- def `_soma`(rows, chave, lado=None) L17-18
- def `test_straight_collector_known_values`() L21-36
- def `test_median_and_sarjeta_volume`() L39-44
- def `test_curve_lengths_follow_the_arc`() L47-51
- def `make`() L62-67
- def `test_model_totals_warnings_and_csv`(tmp_path) L70-89
- def `test_names_used_exist_in_real_sources`() L92-99

## `tests/test_via_quant_ui.py`  (96 linhas)
- class `Cli`() L11-16
  - self.* no __init__: `lines`
  - def `__init__`(self) L12-13
  - def `log`(self, m) L15-16
- def `_win`() L19-26
- def `test_install_routes_commands_and_text_output`(monkeypatch) L29-45
- def `test_every_item_key_has_description_unit_and_help_text`() L48-51
- def `_real_qt`() L54-63
- def `test_dialog_flow_with_real_qt`() L66-96

## `tests/test_via_sinal.py`  (160 linhas)
- class `Cli`() L87-92
  - self.* no __init__: `lines`
  - def `__init__`(self) L88-89
  - def `log`(self, m) L91-92
- def `straight`(nome='COLETORA4F', v=None, n=100.0) L14-18
- def `test_cadence_table_and_defaults_agreed_with_user`() L21-25
- def `test_geometry_helpers`() L28-39
- def `cfg`(**kw) L42-46
- def `test_marks_on_straight_collector_default_speed_50`() L49-60
- def `test_width_by_speed_lfo2_lfo3_and_lbo_off`() L63-69
- def `test_configurar_errors_and_warnings`() L72-84
- def `make`() L95-105
- def `hatches`(m, layer=None) L108-109
- def `test_command_draws_replaces_and_erases`() L112-128
- def `test_quantities_flow_into_via_quant_and_install_routes_apagar`() L131-147
- def `test_names_used_exist_in_real_sources`() L150-160

## `tests/test_via_sinal_diag.py`  (79 linhas)
- class `It`() L6-17
  - def `__init__`(self, z=1.0, vis=True, w=10.0) L7-8
  - def `isVisible`(self) L10-11
  - def `zValue`(self) L13-14
  - def `sceneBoundingRect`(self) L16-17
- def `mkwin`(ents, items, layers) L20-31
- def `E`(layer, kind='hatch', drawz=None) L34-35
- def `test_diag_reports_model_vs_scene_and_flags`() L38-52
- def `test_diag_without_hatches_or_adapter_and_refresh`() L55-62
- def `test_install_routes_only_its_commands_and_is_idempotent`() L65-79

## `tests/test_via_sinal_persist.py`  (175 linhas)
- class `TestViaSinalPersistHook`() L8-155
  - def `win_com_vias`(self) L12-55  @pytest.fixture
  - def `test_hook_instala_em_win_hooks`(self) L57-68
  - def `test_hook_nao_duplica`(self) L70-79
  - def `test_hook_reaplica_sinalizacao`(self, win_com_vias) L81-103
  - def `test_hook_nao_duplica_se_ja_existem_marcas`(self, win_com_vias) L105-115
  - def `test_hook_sem_vias_com_sinal`(self) L117-132
  - def `test_hook_sem_model_vias`(self) L134-143
  - def `test_hook_erro_nao_propaga`(self, win_com_vias) L145-155
- class `TestInstall`() L158-171
  - def `test_install_chama_install_hooks`(self) L161-171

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

## `tests/test_width_guard.py`  (100 linhas)
- class `Pol`() L17-22
  - self.* no __init__: `h`
  - def `__init__`(self) L18-19
  - def `setHorizontalPolicy`(self, p) L21-22
- class `FL`() L25-52
  - self.* no __init__: `sp`
  - def `__init__`(self, text, minw=0, flags=None) L26-28
  - def `text`(self) L30-31
  - def `setWordWrap`(self, v) L33-34
  - def `sizePolicy`(self) L36-37
  - def `setSizePolicy`(self, sp) L39-40
  - def `minimumWidth`(self) L42-43
  - def `setMinimumWidth`(self, w) L45-46
  - def `textInteractionFlags`(self) L48-49
  - def `setTextInteractionFlags`(self, f) L51-52
- def `_wg`() L6-14
- def `test_short_labels_keep_width_policy_and_long_ones_stay_ignored`() L55-67
- def `_real_qt`() L70-79
- def `test_label_beside_stretching_spin_is_visible_in_narrow_dock`() L82-100

## `tests/test_zoom_longe.py`  (41 linhas)
- def `_contains`(r, x, y, w, h) L12-13
- def `test_scene_rect_covers_utm_drawing`() L16-21
- def `test_scene_rect_grows_for_huge_extents`() L24-26
- def `test_scene_rect_degenerate`() L29-31
- def `test_viewport_zoom_window_uses_helper`() L34-41
- const `HERE` L9 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

## `tools/add_install.py`  (13 linhas)
- const `new_content` L5 = content.replace('}', '}\n\ndef install(win):\n """Instala o comando CERTIFICACAO no ger...

## `tools/condensar_vitacad.py`  (762 linhas)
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

## `tools/diag_qtfont.py`  (29 linhas)
- def `handler`(mode, ctx, msg) L19-24

## `tools/dxf_hatch_diag.py`  (288 linhas)
- def `read_pairs`(text) L14-18
- def `sections`(ps) L21-32
- def `split_entities`(sec) L35-43
- def `model_space_handle`(tables) L46-55
- def `f`(x) L58-62
- def `seg_cross`(a, b, c, d) L65-68
- def `self_intersections`(pts, cap=2500) L71-95
- def `area`(pts) L98-100
- def `parse_hatch`(ent) L103-190
- def `analyze`(text, detail=3) L193-266
- def `main`(argv) L269-284
- const `PATTERN_ONLY` L11 = {'52', '41', '77', '78', '79', '53', '43', '44', '45', '46'}

## `tools/estabilizacao_a.py`  (1689 linhas)
- class `StepResult`() L421-424
  - atributos de classe: `details = ''`
- class `Context`() L428-451
  - atributos de classe: `backup_dir = None`; `results = field(default_factory=list)`; `candidates = field(default_factory=list)`
  - def `record`(self, name: str, status: str, details: str='') -> None L440-451
- def `run`(args: Sequence[str], *, cwd: Path, check: bool=True, capture: bool=True) -> subprocess.CompletedProcess[str] L454-479
- def `git`(ctx: Context, *args: str, check: bool=True) -> subprocess.CompletedProcess[str] L482-483
- def `has_expected_files`(path: Path) -> bool L486-487
- def `detect_repo_root`(start: Path) -> Path L490-522
- def `ensure_expected_repository`(ctx: Context) -> None L525-536
- def `ensure_git_available`(ctx: Context) -> None L539-541
- def `current_branch`(ctx: Context) -> str L544-546
- def `working_tree_changes`(ctx: Context) -> list[str] L549-551
- def `ensure_working_tree_policy`(ctx: Context) -> None L554-574
- def `ensure_branch_and_tag`(ctx: Context) -> None L577-609
- def `create_backup`(ctx: Context) -> None L612-658
- def `write_if_changed`(ctx: Context, relative: str, content: str) -> bool L661-673
- def `update_configuration_files`(ctx: Context) -> None L676-698
- def `tracked_files`(ctx: Context) -> list[str] L701-703
- def `is_cleanup_candidate`(relative: str) -> bool L706-710
- def `inventory_artifacts`(ctx: Context) -> None L713-746
- def `clean_git_index`(ctx: Context) -> None L749-801
- def `replace_exact`(text: str, old: str, new: str, label: str) -> str L804-811
- def `replace_regex`(text: str, pattern: str, replacement: str, label: str, *, flags: int=0) -> str L814-828
- def `stabilize_ntrip_source`(source: str) -> str L831-1186
- def `update_ntrip`(ctx: Context) -> None L1189-1209
- def `create_tests`(ctx: Context) -> None L1212-1226
- def `validate_python_syntax`(ctx: Context) -> None L1229-1255
- def `module_available`(module_name: str) -> bool L1258-1272
- def `run_specific_tests`(ctx: Context) -> None L1275-1309
- def `run_full_test_suite`(ctx: Context) -> None L1312-1347
- def `run_ruff_check`(ctx: Context) -> None L1350-1397
- def `create_commits`(ctx: Context) -> None L1400-1479
- def `build_report`(ctx: Context, error: str | None=None) -> str L1482-1555
- def `write_report`(ctx: Context, error: str | None=None) -> None L1558-1567
- def `parse_args`() -> argparse.Namespace L1570-1613
- def `main`() -> int L1616-1685
- const `BRANCH_NAME` L42 = 'estabilizacao-a'
- const `TAG_NAME` L43 = 'pre-estabilizacao-a'
- const `REPORT_NAME` L44 = 'relatorio_estabilizacao_a.md'
- const `EXPECTED_FILES` L46 = ('main.py', 'core/rtk_ntrip.py', 'requirements.txt')
- const `ARTIFACT_PATTERNS` L52 = (re.compile('(^|/)aplicar_.*\\.py$', re.IGNORECASE), re.compile('(^|/)fix_install\\d*\\...
- const `PROTECTED_PREFIXES` L64 = ('tests/fixtures/', 'ui/resources/', 'docs/assets/')
- const `GITIGNORE_CONTENT` L71 = '\n# Python\n__pycache__/\n*.py[cod]\n*$py.class\n.pytest_cache/\n.mypy_cache/\n.ruff_c...
- const `REQUIREMENTS_MINIMAL` L220 = 'PySide6>=6.6\n'
- const `REQUIREMENTS_OPTIONAL` L225 = '# Porta serial/USB para estação total e receptores GNSS.\npyserial>=3.5\n\n# Imagens d...
- const `REQUIREMENTS_ASSISTANT` L235 = '# Inferência local com modelos GGUF.\n# Sem esta dependência, o assistente deve contin...
- const `REQUIREMENTS_DEV` L242 = '-r requirements.txt\n-r requirements-optional.txt\n\npytest>=8.0\npytest-cov>=5.0\npyt...
- const `REQUIREMENTS_ALL` L253 = '-r requirements.txt\n-r requirements-optional.txt\n-r requirements-assistant.txt\n'
- const `NTRIP_TESTS` L260 = '\nimport base64\nimport re\nfrom unittest.mock import patch\n\nfrom core.rtk_ntrip imp...

## `tools/hatch_variantes.py`  (95 linhas)
- def `pairs_of`(text) L18-24
- def `join`(ps, nl, trail) L27-29
- def `tail`(var, seed, hascmds) L32-39
- def `rewrite`(ps, var) L42-71
- def `main`(argv) L74-91
- const `NOTES` L9 = {'A': 'cauda: 75,76, 52,41,77,78 (padrao vazio), 47, 98', 'B': 'cauda: 75,76, 52,41,77,...

## `tools/healthcheck.py`  (210 linhas)
- def `run_cmd`(cmd: List[str], cwd: Path=None) -> Tuple[int, str, str] L23-33
- def `check_python_version`() -> Tuple[bool, str] L36-43
- def `check_imports`(modules: List[str]) -> List[Tuple[str, bool, str]] L46-55
- def `check_pytest`() -> Tuple[bool, str] L58-68
- def `check_ruff`() -> Tuple[bool, str] L71-77
- def `check_git_status`() -> Tuple[bool, str] L80-87
- def `main`() L90-206
- const `REPO_ROOT` L19 = Path(__file__).parent.parent

## `tools/mapear_vitacad.py`  (182 linhas)
- def `sha`(b) L21-22
- def `outline`(text) L25-51
- def `main`() L54-179
- const `SKIP_DIRS` L14 = {'__pycache__', '.git', '.venv', 'venv', 'node_modules', '.pytest_cache', 'build', 'dis...
- const `TEXT_EXT` L16 = {'.py', '.md', '.txt', '.json', '.toml', '.ini', '.cfg', '.qss', '.bat', '.ps1', '.csv'...
- const `BIN_NOTE` L17 = {'.dxf', '.png', '.jpg', '.pdf', '.zip', '.gguf', '.pyc', '.exe', '.dll', '.ods', '.docx'}
- const `MAX_FILE_KB` L18 = 600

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

## `ui/calculator.py`  (331 linhas)
- class `_Key`(QPushButton) L56-108
  - def `__init__`(self, kid, main, shift, alpha, parent=None) L57-64
  - def `paintEvent`(self, _e) L66-108
- class `CalculatorDialog`(QDialog) L111-331
  - atributos de classe: `send_to_command = Signal(str)`
  - self.* no __init__: `engine`, `_shift`, `_alpha`, `_hyp`, `_store_pending`, `_recall_pending`, `_fresh`, `_frac_view`
  - def `__init__`(self, parent=None, engine=None) L114-124
  - def `_build`(self) L126-170
  - def `_refresh_flags`(self) L172-180
  - def `_ins`(self, text) L182-189
  - def `press`(self, kid) L191-225
  - def `_alpha_var`(self, name) L227-234
  - def `_act`(self, a) L236-240
  - def `_fn_eq`(self) L242-243
  - def `_fn_del`(self) L245-247
  - def `_fn_ac`(self) L249-253
  - def `_fn_rcl`(self) L255-258
  - def `_fn_sto`(self) L260-263
  - def `_fn_m_plus`(self) L265-267
  - def `_fn_m_minus`(self) L269-271
  - def `_fn_to_dms`(self) L273-274
  - def `_fn_sd`(self) L276-281
  - def `_equals`(self) L283-296
  - def `_mode_menu`(self) L298-316
  - def `_plain_result`(self) L318-319
  - def `_copy`(self) L321-322
  - def `_send`(self) L324-325
  - def `keyPressEvent`(self, e) L327-331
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

## `ui/cogo_install.py`  (314 linhas)
- class `State`() L57-58
  - atributos de classe: `enabled = True`
- def `_find_grip`() L23-34
- def `_add_mode`(st, name, modes) L37-44
- def `_qt`() L47-54
- def `_patch`(cls, target, make, report, replace=False) L61-79
- def `_post_ensure`(orig) L82-90
- def `_pre_ensure`(orig) L93-100
- def `patch_model`(mcls, report, grip_cls=None) L103-140
- def `patch_adapter`(acls, qt, report) L143-157
- def `patch_dxf`(D, report) L160-188
- def `_cmd_style`(win, args) L191-206
- def `_cmd_diag`(win, report, dxf) L209-222
- def `install`(win, qt=None, dxf_module='auto', grip_cls='auto') L225-314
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

## `ui/dimstyle_ui.py`  (574 linhas)
- class `_Store`() L38-53
  - self.* no __init__: `q`
  - def `__init__`(self) L39-40
  - def `get`(self, key, default=None) L42-47
  - def `set`(self, key, value) L49-53
- class `StylePreview`(QWidget) L142-224
  - self.* no __init__: `mgr`, `name`
  - def `__init__`(self, mgr, parent=None) L143-147
  - def `set_style`(self, name) L149-151
  - def `samples`(self, st) L153-164
  - def `paintEvent`(self, ev) L166-224
- class `DimStyleDialog`(QDialog) L228-514
  - self.* no __init__: `cur`, `rows`, `editors`, `_loading`, `lst`, `info`, `tabs`, `preview`, `status`, `chk_new`, `chk_upd`
  - def `__init__`(self, win, mgr) L229-295
  - def `_make_editor`(self, f) L298-352
  - def `_edited`(self, name, value) L354-360
  - def `_label`(self, n, usage) L363-366
  - def `_refresh_list`(self, select=None, reload=True) L368-382
  - def `_on_row`(self, i) L384-386
  - def `_select`(self, name) L388-401
  - def `_warn`(self, msg) L404-405
  - def `_ask_name`(self, title, default='') L407-409
  - def `_guard`(self, fn, select=None) L411-418
  - def `_cur`(self) L420-422
  - def `_new`(self) L424-427
  - def `_copy`(self) L429-432
  - def `_rename`(self) L434-437
  - def `_delete`(self) L439-452
  - def `_reset`(self) L454-459
  - def `_import`(self) L461-471
  - def `_export`(self) L473-479
  - def `_save`(self) L481-492
  - def `_apply_all`(self) L494-498
  - def `_apply_sel`(self) L500-504
  - def `reject`(self) L506-514
- def `_col`(c, default) L57-58
- def `_text_item`(ad, pr, color) L61-74
- def `draw_styled`(ad, prims, pen, color, selected=False) L77-93
- def `install_render`(win) L96-117
- def `install_new_dims`(win, mgr) L120-138
- def `open_dialog`(win, mgr) L517-526
- def `_find_menu`(win, name) L529-533
- def `install`(win) L536-574
- const `OPEN_NAMES` L27 = {'DIMSTYLE', 'ESTILOCOTA', 'DDIM', 'D'}
- const `DSTYLE_NAMES` L28 = {'DSTYLE', 'ESTILOSCOTA'}
- const `LABELS` L29 = {'arrow_first': X.ARROW_LABELS, 'arrow_second': X.ARROW_LABELS, 'arrow_leader': X.ARROW...
- const `SEPS` L33 = {'decimal_sep': [('.', 'Ponto (.)'), (',', 'Virgula (,)')], 'thousands_sep': [('', 'Nen...
- const `GROUP_ORDER` L35 = ['Linhas e setas', 'Texto', 'Unidades', 'Unidades angulares', 'Geral']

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

## `ui/edit2d_menu.py`  (156 linhas)
- def `_norm`(text) L34-36
- def `_qt`() L39-42
- def `build_menu`(win, q) L45-49
- def `find_group_menu`(win) L52-56
- def `attach_menu`(win, q) L59-85
- def `read_catalog`(sg) L88-90
- def `diag_lines`(win) L93-119
- def `_hook_diag`(win) L122-140
- def `install`(win) L143-156
- const `MENU_TITLE` L8 = 'Edição 2D'
- const `GROUP_MENU` L9 = 'cad avancado'
- const `GROUP_BAR` L10 = 'grp_cad'
- const `DIAG_NAME` L11 = 'EDIT2DDIAG'
- const `COMMANDS` L12 = (('Quebrar (BREAK)', 'BREAK', 'trim'), ('Chanfro (CHAMFER)', 'CHAMFER', 'offset'), ('Ma...
- const `MODULES` L22 = (('core.break_cmd', 'BREAK_NAMES', 'BREAK'), ('core.chamfer_cmd', 'CHAMFER_NAMES', 'CHA...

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

## `ui/form_labels.py`  (189 linhas)
- def `_warn`(where: str) -> None L10-14
- def `_label_role`(qform_cls) L17-19
- def `fix_form`(form, min_w: int=MIN_LABEL_W, qform_cls=None, qsizepolicy_cls=None) -> int L22-67
- def `fix_all_forms`(win, min_w: int=MIN_LABEL_W, qform_cls=None, qsizepolicy_cls=None) -> tuple[int, int] L70-83
- def `diag_lines`(win, qform_cls=None) -> list[str] L86-127
- def `install`(win) -> bool L130-189
- const `MIN_LABEL_W` L6 = 96
- const `ALIASES` L7 = {'FORMDIAG': 'FORMDIAG', 'FORMFIX': 'FORMFIX'}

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

## `ui/main_window.py`  (397 linhas)
- class `VitaCADMainWindow`(QMainWindow) L42-394
  - self.* no __init__: `accent`, `views`, `_variant`, `state`, `model`, `scene`, `adapter`, `viewport`, `cli`, `dock_cli`, `status`, `commands`, `grips`, `layers_panel`, `props_panel`, `blocks_panel`, `draft_panel`, `tabs`, `dock_left`, `dock_right`
  - def `__init__`(self) L43-107
  - def `_connect`(self) L109-140
  - def `_on_selection`(self, ids) L142-144
  - def `_after_model_change`(self) L146-152
  - def `_show_tab`(self, index) L154-156
  - def `_apply_accent`(self, color) L158-164
  - def `_sync_layer_combo`(self) L166-171
  - def `_run`(self, name) L173-175
  - def `_on_open`(self) L177-182
  - def `_on_save`(self) L184-188
  - def `_export_png`(self) L190-198
  - def `_save_view`(self, name) L200-205
  - def `_restore_view`(self, name) L207-210
  - def `_delete_view`(self, name) L212-214
  - def `_reset_defaults`(self) L216-236
  - def `_randomize`(self) L238-245
  - def `_action`(self, text, slot, shortcut=None, tip=None, ic=None) L247-259
  - def `_build_toolbars`(self) L261-297
  - def `_build_menus`(self) L299-358
  - def `_build_shortcuts`(self) L360-368
  - def `_show_info_dialog`(self, title, text) L370-384
  - def `_toggle_cli`(self) L386-388
  - def `_clean_screen`(self) L389-394
- const `DRAW` L32 = [('Line', 'line', 'LINE'), ('Polyline', 'polyline', 'PLINE'), ('Circle', 'circle', 'CIR...
- const `MODIFY` L35 = [('Erase', 'erase', 'ERASE'), ('Copy', 'copy', 'COPY'), ('Mirror', 'mirror', 'MIRROR'),...
- const `DIMS` L38 = [('Linear', 'dim', 'DIMLINEAR'), ('Aligned', 'dim', 'DIMALIGNED'), ('Radius', 'dim', 'D...
- const `AutoCAD2008MainWindow` L397 = VitaCADMainWindow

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

## `ui/panel_names.py`  (189 linhas)
- def `_norm`(text) L44-46
- def `_qt`() L49-52
- def `rename_tabs`(win) L55-73
- def `rename_headers`(win, q) L76-87
- def `rename_actions`(win, q) L90-97
- def `rename_group`(win, q) L100-117
- def `add_aliases`(tables=None) L120-134
- def `apply`(win, tables=None) L137-144
- def `report_lines`(rep) L147-153
- def `_hook_diag`(win) L156-174
- def `install`(win) L177-189
- const `CAD` L7 = 'CAD Avançado'
- const `TAB_NAMES` L8 = (('topo_panel', 'Topo', 'Topografia'), ('legal_panel', 'Legal', 'Legal e Memorial'), ('...
- const `HEADERS` L17 = {'VITACAD TOPO - FASE 2': 'VITACAD - TERRENO E LOTES', 'VITACAD DIMENSOR - FASE 2': 'VI...
- const `PANEL_ACTIONS` L23 = {'Painel Topo': 'Painel Topografia', 'Painel Topo 2': 'Painel Terreno e Lotes', 'Painel...
- const `GROUP_MENU` L35 = ('cad avancado', 'CAD A&vançado')
- const `GROUP_BAR` L36 = ('grp_cad', 'CAD avancado', ' ' + CAD + ' ')
- const `NEW_ALIASES` L37 = (('core.fase3_commands', 'F3_ALIASES', 'CAMPOVIAS', 'PANEL'), ('core.fase4_commands', '...
- const `DIAG_NAME` L41 = 'NOMESDIAG'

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

## `ui/panels_enhanced.py`  (558 linhas)
- class `SectionCard`(QFrame) L37-71
  - self.* no __init__: `_lay`, `_content_lay`
  - def `__init__`(self, title: str='', icon: str='', parent=None) L40-65
  - def `add_widget`(self, w: QWidget, stretch: int=0) L67-68
  - def `add_layout`(self, lay) L70-71
- class `ToolbarRow`(QWidget) L74-84
  - def `__init__`(self, buttons: list, parent=None) L77-84
- class `InfoBar`(QLabel) L87-94
  - def `__init__`(self, text: str='') L90-94
- class `LayerPanelEnhanced`(QWidget) L99-558
  - atributos de classe: `layers_changed = Signal()`; `current_changed = Signal(str)`; `search = None`; `filter = None`; `sort = None`; `table = None`; `rename_edit = None`; `info = None`; `model = None`; `adapter = None`; `commands = None`
  - self.* no __init__: `search`, `filter`, `sort`, `table`, `rename_edit`, `info`
  - def `__init__`(self, model, adapter, commands, parent=None) L103-187
  - def `_build_root`(self) L189-198
  - def `_section_title`(self, text: str, icon: str='') -> QLabel L200-204
  - def `_make_card`(self, title: str, icon: str='') -> QFrame L206-234
  - def `_h_line`(self) L236-243
  - def `_add_layout_to_card`(self, card, lay) L245-246
  - def `_add_widget_to_card`(self, card, w, stretch=0) L248-249
  - def `_root_add`(self, w) L251-253
  - def `_make_search_card`(self) L255-293
  - def `_make_table_card`(self) L295-328
  - def `_make_actions_card`(self) L330-364
  - def `_toolbar_row`(self, buttons: list) L366-375
  - def `_make_info_bar`(self) L377-382
  - def `_make_btn`(self, text, obj_name, slot) L384-389
  - def `_toolbar_row`(self, buttons: list) L391-400
  - def `_make_btn`(self, text, obj_name, slot) L402-407
  - def `_names`(self) L410-427
  - def `_selected_name`(self) L429-434
  - def `_apply`(self) L436-438
  - def `refresh`(self) L440-481
  - def `_toggle`(self, name, attr, value) L483-485
  - def `_set_lt`(self, name, value) L487-489
  - def `_pick_color`(self, name) L491-496
  - def `_new`(self) L498-506
  - def `_set_current_from_item`(self, item) L508-513
  - def `_set_current`(self) L515-520
  - def `_rename`(self) L522-527
  - def `_delete`(self) L529-541
  - def `_reorder`(self, delta) L543-547
- def `section_title`(text: str, icon: str='') -> QLabel L21-25
- def `h_line`() -> QFrame L28-34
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

## `ui/preview_ui.py`  (183 linhas)
- class `GhostOverlay`() L34-145
  - self.* no __init__: `win`, `enabled`, `prims`, `_sig`, `_pens`
  - def `__init__`(self, win) L35-40
  - def `_load_enabled`(self) L42-46
  - def `set_enabled`(self, on) L48-59
  - def `compute`(self, cm) L62-69
  - def `signature`(prims) L72-79  @staticmethod
  - def `set`(self, prims) L81-90
  - def `_pen`(self, style) L93-102
  - def `paint`(self, painter) L104-133
  - def `_label`(self, painter, p, text) L135-145
- def `_xy`(p) L26-31
- def `install`(win) L148-183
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

## `ui/style.py`  (14 linhas)
- def `build_qss`(accent: str='#00D3E0') -> str L9-11
- const `TEMPLATE` L8 = ''
- const `QSS` L14 = build_qss()

## `ui/style_enhanced.py`  (577 linhas)
- def `build_enhanced_qss`(accent: str='#00D3E0') -> str L48-573
- def `build_qss`(accent: str='#00D3E0') -> str L575-577
- const `PALETA_BASE` L7 = {'bg_deepest': '#0A0D11', 'bg_deep': '#0E1318', 'bg_card': '#12181F', 'bg_raised': '#16...
- const `PALETTE_CAD` L42 = ['BYLAYER', 'BYBLOCK', '#FFFFFF', '#FF3B30', '#FFB020', '#3DDC84', '#00D3E0', '#2D7FF9'...
- const `ACCENTS` L45 = ['#00D3E0', '#2D7FF9', '#3DDC84', '#FFB020', '#FF4FD8', '#FF3B30', '#A78BFA']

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

## `ui/via_dialog.py`  (899 linhas)
- def `parse_faixas`(texto) L39-43
- def `valores_do_lado`(lado) L46-51
- def `lado_dos_valores`(valores, base) L54-61
- def `secao_do_formulario`(nome, globais, vals_d, vals_e, espelhar, base) L64-71
- def `aplicar_modelo`(valores, tipo, nome) L74-83
- def `modelos_texto`() L86-100
- def `comando_gerar`(o) L103-111
- def `linhas_vias`(model) L114-121
- def `secoes_em_uso`(model) L124-127
- def `resumo_secao`(sec) L130-133
- def `exportar_alcas_csv`(model, path, nome=None) L136-147
- def `salvar_json`(model, path) L150-159
- def `carregar_json`(model, path) L162-178
- def `abrir`(win) L182-196
- def `_construir`(win) L199-837
- def `_menu_acao`(win) L841-857
- def `install`(win) L860-899
- const `CAMPOS` L16 = (('faixas', 'Faixas de rolamento (m, separadas por virgula)', 'lista', 0, 0, 0, 0, 'Da ...
- const `GLOBAIS` L32 = (('canteiro', 'Canteiro central (m)', 0.0, 30.0, 0.1, 2, '0 = sem canteiro. Largura tot...

## `ui/via_quant_ui.py`  (373 linhas)
- def `linhas_texto`(model) L16-18
- def `_fmt`(x, casas=3) L21-22
- def `abrir`(win) L25-39
- def `_construir`(win) L42-296
- def `_norm`(s) L303-305
- def `_menu_acao`(win) L308-323
- def `install`(win) L326-373
- const `HELP_VIAQUANT` L299 = 'VIAQUANT - Quantitativos e orcamento das vias. Abre a janela (aliases QUANTVIA, ORCVIA...

## `ui/width_guard.py`  (112 linhas)
- def `fix_label`(lb) L12-22
- def `fix_widget`(root) L25-43
- def `_count`(win) L46-52
- def `apply_all`(win) L55-63
- def `_tick`(win) L66-71
- def `diag`(win, top=8) L74-89
- def `install`(win) L92-112
- const `_DOCKS` L7 = ('dock_left', 'dock_right')
- const `LONG_TEXT` L8 = 28
- const `KEEP_MIN` L9 = 110
