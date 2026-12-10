# COMPATIBILIDADE COM O AUTOCAD 2024 (guia de atalhos) - v2.1

Metodo: status por DETECCAO em AST, com evidencia em niveis. IMPLEMENTADO = alias/comando registrado como CHAVE de dicionario/tupla de alias (forte); IMPLEMENTADO_MEDIA = despacho por literal, lista de nomes ou so alvo interno (confirmar); COLISAO_ALIAS = o alias existe mas aponta para outro comando; POSSIVEL_FRACA = so como argumento/subcomando (provavel falso positivo); AUSENTE_OU_NAO_DETECTADO = pode existir por menu/UI: conferir antes de implementar; FORA_DE_ESCOPO_3D = nao se aplica a um CAD 2D.
Arquivos fora da evidencia: o proprio script, mapear_vitacad.py, aplicar_*.py, diag_*.py, tests/, _backup*/, space_v2/, extensions/exemplos/.

Resumo: AUSENTE_OU_NAO_DETECTADO=109, COLISAO_ALIAS=3, FORA_DE_ESCOPO_3D=39, IMPLEMENTADO=64, IMPLEMENTADO_MEDIA=2, POSSIVEL_FRACA=8

## Colisoes de alias (decidir: manter o alias do VitaCAD ou adotar o do AutoCAD)

- `GEO`: GEO->UTM no VitaCAD (AutoCAD: GEOGRAPHICLOCATION)
- `LAS`: LAS->CLOUD no VitaCAD (AutoCAD: LAYERSTATE)
- `MEA`: MEA->MEASURE (MEDIR EM INTERVALOS) no VitaCAD (AutoCAD: MEASUREGEOM)

## Comando existe, alias do AutoCAD diferente ou ausente

- `J` (JOIN): alias do VitaCAD diverge: J->JOIN (UNIR OBJETOS)
- `AR` (ARRAY): alias do VitaCAD diverge: AR->ARRAY (MATRIZ)
- `BR` (BREAK): alias do VitaCAD diverge: BR->BREAK (QUEBRAR OBJETO)
- `CHA` (CHAMFER): alias do VitaCAD diverge: CHA->CHAMFER (CHANFRO)
- `DIV` (DIVIDE): alias do VitaCAD diverge: DIV->DIVIDE (DIVIDIR EM N PARTES)
- `LEN` (LENGTHEN): alias do VitaCAD diverge: LEN->LENGTHEN (ALONGAR/ENCURTAR)
- `ME` (MEASURE): comando existe; alias ME nao registrado
- `POL` (POLYGON): alias do VitaCAD diverge: POL->POLYGON (POLIGONO REGULAR)
- `PRINT` (PLOT): alias do VitaCAD diverge: PRINT->IMPRIMIR
- `PS` (PSPACE): alias do VitaCAD diverge: PS->PAPERSPACE

## Aliases e comandos

| Alias | Comando | Cat. | Status | Onde | Observacao |
|---|---|---|---|---|---|
| A | ARC | CAD2D | IMPLEMENTADO | core/command_manager.py |  |
| Z | ZOOM | CAD2D | IMPLEMENTADO | core/command_manager.py |  |
| W | WBLOCK | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| S | STRETCH | CAD2D | IMPLEMENTADO | core/topo2_commands.py |  |
| X | EXPLODE | CAD2D | IMPLEMENTADO | core/commands_ext.py |  |
| E | ERASE | CAD2D | IMPLEMENTADO | core/command_manager.py |  |
| D | DIMSTYLE | CAD2D | IMPLEMENTADO | core/cmd_catalog_extra.py;core/command_manager.py;core/fase3_commands.py |  |
| C | CIRCLE | CAD2D | IMPLEMENTADO | core/command_manager.py |  |
| R | REDRAW | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| F | FILLET | CAD2D | IMPLEMENTADO | core/topo2_commands.py |  |
| V | VIEW | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| T | MTEXT | CAD2D | IMPLEMENTADO | core/fase4_commands.py |  |
| G | GROUP | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| B | BLOCK | CAD2D | IMPLEMENTADO | core/commands_ext.py |  |
| H | HATCH | CAD2D | IMPLEMENTADO | core/command_manager.py |  |
| J | JOIN | CAD2D | IMPLEMENTADO | core/cmd_catalog_extra.py | alias do VitaCAD diverge: J->JOIN (UNIR OBJETOS) |
| M | MOVE | CAD2D | IMPLEMENTADO | core/command_manager.py |  |
| I | INSERT | CAD2D | IMPLEMENTADO | core/commands_ext.py |  |
| O | OFFSET | CAD2D | IMPLEMENTADO | core/command_manager.py |  |
| L | LINE | CAD2D | IMPLEMENTADO | core/command_manager.py |  |
| P | PAN | CAD2D | IMPLEMENTADO | core/cmd_catalog_extra.py;core/command_manager.py |  |
| Q | QSAVE | CAD2D | IMPLEMENTADO | core/cmd_catalog_extra.py;core/command_manager.py;ui/qsave.py |  |
| AA | AREA | CAD2D | IMPLEMENTADO | core/survey_commands.py |  |
| ADC | ADCENTER | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| AL | ALIGN | CAD2D | IMPLEMENTADO | core/topo2_commands.py |  |
| AP | APPLOAD | UI | IMPLEMENTADO | core/cmd_catalog_extra.py;core/command_manager.py |  |
| AR | ARRAY | CAD2D | IMPLEMENTADO | core/cmd_catalog_extra.py | alias do VitaCAD diverge: AR->ARRAY (MATRIZ) |
| ARR | ACTRECORD | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| ARM | ACTUSERMESSAGE | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| ARU | ACTUSERINPUT | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| ARS | ACTSTOP | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| ATI | ATTIPEDIT | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| ATT | ATTDEF | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| ATE | ATTEDIT | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| BC | BCLOSE | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| BE | BEDIT | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| BH | HATCH | CAD2D | IMPLEMENTADO | core/command_manager.py |  |
| BO | BOUNDARY | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| BR | BREAK | CAD2D | IMPLEMENTADO | core/cmd_catalog_extra.py | alias do VitaCAD diverge: BR->BREAK (QUEBRAR OBJETO) |
| BS | BSAVE | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| BVS | BVSTATE | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| CAM | CAMERA | 3D | FORA_DE_ESCOPO_3D |  |  |
| CBAR | CONSTRAINTBAR | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| CH | PROPERTIES | UI | IMPLEMENTADO | core/commands_ext.py |  |
| CHA | CHAMFER | CAD2D | IMPLEMENTADO | core/cmd_catalog_extra.py | alias do VitaCAD diverge: CHA->CHAMFER (CHANFRO) |
| CHK | CHECKSTANDARDS | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| CLI | COMMANDLINE | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| COL | COLOR | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| CO | COPY | CAD2D | IMPLEMENTADO | core/command_manager.py |  |
| CT | CTABLESTYLE | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| CUBE | NAVVCUBE | 3D | FORA_DE_ESCOPO_3D |  |  |
| CYL | CYLINDER | 3D | FORA_DE_ESCOPO_3D |  |  |
| DAN | DIMANGULAR | CAD2D | IMPLEMENTADO | core/fase4_commands.py |  |
| DAR | DIMARC | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| DBA | DIMBASELINE | CAD2D | IMPLEMENTADO | core/fase4_commands.py |  |
| DBC | DBCONNECT | REF | AUSENTE_OU_NAO_DETECTADO |  |  |
| DCE | DIMCENTER | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| DCO | DIMCONTINUE | CAD2D | IMPLEMENTADO | core/fase4_commands.py |  |
| DCON | DIMCONSTRAINT | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| DDA | DIMDISASSOCIATE | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| DDI | DIMDIAMETER | CAD2D | IMPLEMENTADO | core/command_manager.py |  |
| DED | DIMEDIT | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| DI | DIST | CAD2D | IMPLEMENTADO | core/command_manager.py |  |
| DIV | DIVIDE | CAD2D | IMPLEMENTADO | core/cmd_catalog_extra.py | alias do VitaCAD diverge: DIV->DIVIDE (DIVIDIR EM N PARTES) |
| DJL | DIMJOGLINE | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| DJO | DIMJOGGED | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| DL | DATALINK | REF | AUSENTE_OU_NAO_DETECTADO |  |  |
| DLU | DATALINKUPDATE | REF | AUSENTE_OU_NAO_DETECTADO |  |  |
| DO | DONUT | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| DOR | DIMORDINATE | CAD2D | IMPLEMENTADO | core/fase4_commands.py |  |
| DOV | DIMOVERRIDE | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| DR | DRAWORDER | CAD2D | IMPLEMENTADO | core/selection_tools.py |  |
| DRA | DIMRADIUS | CAD2D | IMPLEMENTADO | core/command_manager.py |  |
| DRE | DIMREASSOCIATE | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| DRM | DRAWINGRECOVERY | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| DS | DSETTINGS | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| DT | TEXT | CAD2D | IMPLEMENTADO | core/fase4_commands.py |  |
| DV | DVIEW | 3D | FORA_DE_ESCOPO_3D |  |  |
| DX | DATAEXTRACTION | REF | AUSENTE_OU_NAO_DETECTADO |  |  |
| ED | DDEDIT | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| EL | ELLIPSE | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| EPDF | EXPORTPDF | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| ER | EXTERNALREFERENCES | REF | AUSENTE_OU_NAO_DETECTADO |  |  |
| EX | EXTEND | CAD2D | IMPLEMENTADO | core/command_manager.py |  |
| EXIT | QUIT | UI | POSSIVEL_FRACA | core/pedit_cmd.py | so como argumento/subcomando; provavel falso positivo |
| EXP | EXPORT | CAD2D | IMPLEMENTADO_MEDIA | core/dimensor2_commands.py | so como alvo interno de outro alias; confirmar |
| EXT | EXTRUDE | 3D | FORA_DE_ESCOPO_3D |  |  |
| FI | FILTER | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| FS | FSMODE | CAD2D | POSSIVEL_FRACA | core/fieldbook.py | so como argumento/subcomando; provavel falso positivo |
| FSHOT | FLATSHOT | 3D | FORA_DE_ESCOPO_3D |  |  |
| GCON | GEOCONSTRAINT | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| GD | GRADIENT | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| GEO | GEOGRAPHICLOCATION | REF | COLISAO_ALIAS | core/survey_commands.py | GEO->UTM no VitaCAD (AutoCAD: GEOGRAPHICLOCATION) |
| HE | HATCHEDIT | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| HI | HIDE | 3D | FORA_DE_ESCOPO_3D |  |  |
| IAD | IMAGEADJUST | REF | AUSENTE_OU_NAO_DETECTADO |  |  |
| IAT | IMAGEATTACH | REF | AUSENTE_OU_NAO_DETECTADO |  |  |
| ICL | IMAGECLIP | REF | AUSENTE_OU_NAO_DETECTADO |  |  |
| ID | ID | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| IM | IMAGE | REF | AUSENTE_OU_NAO_DETECTADO |  |  |
| IMP | IMPORT | CAD2D | POSSIVEL_FRACA | core/gpkg_bridge_cmd.py | so como argumento/subcomando; provavel falso positivo |
| IN | INTERSECT | 3D | FORA_DE_ESCOPO_3D |  |  |
| INF | INTERFERE | 3D | FORA_DE_ESCOPO_3D |  |  |
| IO | INSERTOBJ | REF | AUSENTE_OU_NAO_DETECTADO |  |  |
| JOG | DIMJOGGED | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| LA | LAYER | CAD2D | IMPLEMENTADO | core/commands_ext.py |  |
| LAS | LAYERSTATE | CAD2D | COLISAO_ALIAS | core/fase4_commands.py | LAS->CLOUD no VitaCAD (AutoCAD: LAYERSTATE) |
| LE | QLEADER | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| LEN | LENGTHEN | CAD2D | IMPLEMENTADO | core/cmd_catalog_extra.py | alias do VitaCAD diverge: LEN->LENGTHEN (ALONGAR/ENCURTAR) |
| LESS | MESHSMOOTHLESS | 3D | FORA_DE_ESCOPO_3D |  |  |
| LI | LIST | CAD2D | IMPLEMENTADO | ui/list_ui.py |  |
| LO | LAYOUT | CAD2D | IMPLEMENTADO | core/fase4_commands.py |  |
| LT | LINETYPE | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| LTS | LTSCALE | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| LW | LWEIGHT | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| MA | MATCHPROP | CAD2D | IMPLEMENTADO | core/topo2_commands.py |  |
| MAT | MATERIALS | 3D | FORA_DE_ESCOPO_3D |  |  |
| ME | MEASURE | CAD2D | IMPLEMENTADO | core/cmd_catalog_extra.py | comando existe; alias ME nao registrado |
| MEA | MEASUREGEOM | CAD2D | COLISAO_ALIAS | core/cmd_catalog_extra.py | MEA->MEASURE (MEDIR EM INTERVALOS) no VitaCAD (AutoCAD: MEASUREGEOM) |
| MI | MIRROR | CAD2D | IMPLEMENTADO | core/command_manager.py |  |
| ML | MLINE | CAD2D | IMPLEMENTADO | core/topo2_commands.py |  |
| MLA | MLEADERALIGN | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| MLC | MLEADERCOLLECT | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| MLD | MLEADER | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| MLE | MLEADEREDIT | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| MLS | MLEADERSTYLE | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| MO | PROPERTIES | UI | IMPLEMENTADO | core/commands_ext.py |  |
| MORE | MESHSMOOTHMORE | 3D | FORA_DE_ESCOPO_3D |  |  |
| MS | MSPACE | CAD2D | IMPLEMENTADO | ui/paper_space.py |  |
| MSM | MARKUP | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| MT | MTEXT | CAD2D | IMPLEMENTADO | core/fase4_commands.py |  |
| MV | MVIEW | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| NORTH | GEOGRAPHICLOCATION | REF | AUSENTE_OU_NAO_DETECTADO |  |  |
| NSHOT | NEWSHOT | 3D | FORA_DE_ESCOPO_3D |  |  |
| NVIEW | NEWVIEW | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| OP | OPTIONS | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| ORBIT | 3DORBIT | 3D | FORA_DE_ESCOPO_3D |  |  |
| OS | OSNAP | UI | IMPLEMENTADO | ui/osnap_ui.py |  |
| PA | PASTESPEC | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| PAR | PARAMETERS | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| PARAM | BPARAMETER | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| PATCH | SURFPATCH | 3D | FORA_DE_ESCOPO_3D |  |  |
| PC | POINTCLOUD | REF | IMPLEMENTADO | core/fase4_commands.py |  |
| PCATTACH | POINTCLOUDATTACH | REF | AUSENTE_OU_NAO_DETECTADO |  |  |
| PCINDEX | POINTCLOUDINDEX | REF | AUSENTE_OU_NAO_DETECTADO |  |  |
| PE | PEDIT | CAD2D | IMPLEMENTADO | core/pedit_cmd.py |  |
| PL | PLINE | CAD2D | IMPLEMENTADO | core/command_manager.py |  |
| PO | POINT | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| POFF | HIDEPALETTES | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| POL | POLYGON | CAD2D | IMPLEMENTADO | core/cmd_catalog_extra.py | alias do VitaCAD diverge: POL->POLYGON (POLIGONO REGULAR) |
| PON | SHOWPALETTES | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| PR | PROPERTIES | UI | IMPLEMENTADO | core/commands_ext.py |  |
| PRE | PREVIEW | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| PRINT | PLOT | CAD2D | IMPLEMENTADO | core/fase4_commands.py;ui/file_ops.py | alias do VitaCAD diverge: PRINT->IMPRIMIR |
| PS | PSPACE | CAD2D | IMPLEMENTADO | core/fase4_commands.py;ui/paper_space.py | alias do VitaCAD diverge: PS->PAPERSPACE |
| PSOLID | POLYSOLID | 3D | FORA_DE_ESCOPO_3D |  |  |
| PU | PURGE | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| PYR | PYRAMID | 3D | FORA_DE_ESCOPO_3D |  |  |
| QC | QUICKCALC | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| QCUI | QUICKCUI | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| QP | QUICKPROPERTIES | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| QSAVE | QSAVE | CAD2D | IMPLEMENTADO | core/cmd_catalog_extra.py;core/command_manager.py;ui/qsave.py |  |
| QVD | QVDRAWING | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| QVDC | QVDRAWINGCLOSE | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| QVL | QVLAYOUT | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| QVLC | QVLAYOUTCLOSE | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| RA | REDRAWALL | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| RC | RENDERCROP | 3D | FORA_DE_ESCOPO_3D |  |  |
| RE | REGEN | CAD2D | IMPLEMENTADO | core/command_manager.py |  |
| REA | REGENALL | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| REC | RECTANG | CAD2D | IMPLEMENTADO | core/command_manager.py |  |
| REG | REGION | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| REN | RENAME | CAD2D | POSSIVEL_FRACA | ui/point_style_ui.py | so como argumento/subcomando; provavel falso positivo |
| REV | REVOLVE | 3D | FORA_DE_ESCOPO_3D |  |  |
| RO | ROTATE | CAD2D | IMPLEMENTADO | core/command_manager.py |  |
| RP | RENDERPRESETS | 3D | FORA_DE_ESCOPO_3D |  |  |
| RPR | RPREF | 3D | FORA_DE_ESCOPO_3D |  |  |
| RR | RENDER | 3D | FORA_DE_ESCOPO_3D |  |  |
| RW | RENDERWIN | 3D | FORA_DE_ESCOPO_3D |  |  |
| SC | SCALE | CAD2D | IMPLEMENTADO | core/topo2_commands.py |  |
| SCR | SCRIPT | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| SEC | SECTION | 3D | FORA_DE_ESCOPO_3D |  |  |
| SET | SETVAR | CAD2D | POSSIVEL_FRACA | ui/point_style_ui.py | so como argumento/subcomando; provavel falso positivo |
| SHA | SHADEMODE | 3D | FORA_DE_ESCOPO_3D |  |  |
| SL | SLICE | 3D | FORA_DE_ESCOPO_3D |  |  |
| SN | SNAP | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| SO | SOLID | CAD2D | POSSIVEL_FRACA | core/command_manager.py | so como argumento/subcomando; provavel falso positivo |
| SP | SPELL | CAD2D | POSSIVEL_FRACA | core/command_manager.py | so como argumento/subcomando; provavel falso positivo |
| SPE | SPLINEDIT | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| SPL | SPLINE | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| SPLANE | SECTIONPLANE | 3D | FORA_DE_ESCOPO_3D |  |  |
| SPLAY | SEQUENCEPLAY | 3D | FORA_DE_ESCOPO_3D |  |  |
| SSM | SHEETSET | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| ST | STYLE | CAD2D | POSSIVEL_FRACA | core/fieldbook.py | so como argumento/subcomando; provavel falso positivo |
| STA | STANDARDS | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| SU | SUBTRACT | 3D | FORA_DE_ESCOPO_3D |  |  |
| TA | TEXTALIGN | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| TB | TABLE | CAD2D | IMPLEMENTADO | core/fase4_commands.py |  |
| TEDIT | TEXTEDIT | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| TH | THICKNESS | 3D | FORA_DE_ESCOPO_3D |  |  |
| TI | TILEMODE | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| TO | TOOLBAR | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| TOL | TOLERANCE | CAD2D | IMPLEMENTADO_MEDIA | core/pedit_cmd.py | despacho por literal ou lista de nomes; confirmar |
| TOR | TORUS | 3D | FORA_DE_ESCOPO_3D |  |  |
| TP | TOOLPALETTES | UI | AUSENTE_OU_NAO_DETECTADO |  |  |
| TR | TRIM | CAD2D | IMPLEMENTADO | core/command_manager.py |  |
| TS | TABLESTYLE | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| UC | UCSMAN | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| UN | UNITS | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| UNHIDE | UNISOLATEOBJECTS | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| UNI | UNION | 3D | FORA_DE_ESCOPO_3D |  |  |
| VGO | VIEWGO | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| VP | DDVPOINT | 3D | FORA_DE_ESCOPO_3D |  |  |
| VPLAY | VIEWPLAY | 3D | FORA_DE_ESCOPO_3D |  |  |
| VS | VSCURRENT | 3D | FORA_DE_ESCOPO_3D |  |  |
| VSM | VISUALSTYLES | 3D | FORA_DE_ESCOPO_3D |  |  |
| WE | WEDGE | 3D | FORA_DE_ESCOPO_3D |  |  |
| WHEEL | NAVSWHEEL | 3D | FORA_DE_ESCOPO_3D |  |  |
| XA | XATTACH | REF | AUSENTE_OU_NAO_DETECTADO |  |  |
| XB | XBIND | REF | AUSENTE_OU_NAO_DETECTADO |  |  |
| XC | XCLIP | REF | AUSENTE_OU_NAO_DETECTADO |  |  |
| XL | XLINE | CAD2D | AUSENTE_OU_NAO_DETECTADO |  |  |
| XR | XREF | REF | AUSENTE_OU_NAO_DETECTADO |  |  |
| ZEBRA | ANALYSISZEBRA | 3D | FORA_DE_ESCOPO_3D |  |  |
| ZIP | ETRANSMIT | UI | AUSENTE_OU_NAO_DETECTADO |  |  |

## Teclas e atalhos

| Tecla | Funcao no AutoCAD | Status | Onde | Uso no VitaCAD (rotulo) |
|---|---|---|---|---|
| F1 | Ajuda | DETECTADO | core/fieldbook.py;ui/main_window.py |  |
| F2 | Janela de texto | DETECTADO | core/fieldbook.py;ui/main_window.py |  |
| F3 | Object snap | DETECTADO | cad_viewport.py;ui/main_window.py |  |
| F4 | 3D osnap | NAO_DETECTADO |  |  |
| F5 | Isoplano | DETECTADO | cad_viewport.py;ui/main_window.py |  |
| F6 | UCS dinamico | NAO_DETECTADO |  |  |
| F7 | Grade | DETECTADO | cad_viewport.py;ui/main_window.py |  |
| F8 | Ortho | DETECTADO | cad_viewport.py;ui/main_window.py |  |
| F9 | Snap | DETECTADO | cad_viewport.py;ui/main_window.py |  |
| F10 | Polar | DETECTADO | cad_viewport.py;ui/main_window.py |  |
| F11 | Object snap tracking | NAO_DETECTADO |  |  |
| F12 | Dynamic input | DETECTADO | cad_viewport.py;ui/main_window.py |  |
| Ctrl+D | Coordenadas | NAO_DETECTADO |  |  |
| Ctrl+G | Grade | NAO_DETECTADO |  |  |
| Ctrl+E | Ciclar isoplanos | NAO_DETECTADO |  |  |
| Ctrl+F | Osnaps correntes | NAO_DETECTADO |  |  |
| Ctrl+H | Pick style | NAO_DETECTADO |  |  |
| Ctrl+Shift+H | Ocultar paletas | NAO_DETECTADO |  |  |
| Ctrl+I | Coords | DETECTADO | ui/main_window_assistant.py | Painel do Assistente |
| Ctrl+Shift+I | Infer constraints | NAO_DETECTADO |  |  |
| Ctrl+0 | Clean screen | DETECTADO | ui/main_window.py | Clean Screen |
| Ctrl+1 | Propriedades | DETECTADO | ui/main_window.py | Painel Gerenciador |
| Ctrl+2 | Design Center | DETECTADO | ui/main_window.py | Painel Controles |
| Ctrl+3 | Tool palette | DETECTADO | ui/main_window.py | Blocos |
| Ctrl+4 | Sheet set | DETECTADO | ui/main_window_topo.py;ui/ui_groups.py | Painel Topo |
| Ctrl+8 | QuickCalc | DETECTADO | ui/main_window_fase3.py;ui/ui_groups.py | Painel Fase 3 |
| Ctrl+9 | Linha de comando | DETECTADO | ui/main_window_fase4.py;ui/ui_groups.py | Painel Fase 4 |
| Ctrl+C | Copiar | NAO_DETECTADO |  |  |
| Ctrl+X | Recortar | NAO_DETECTADO |  |  |
| Ctrl+V | Colar | NAO_DETECTADO |  |  |
| Ctrl+Shift+C | Copiar com ponto base | NAO_DETECTADO |  |  |
| Ctrl+Shift+V | Colar como bloco | NAO_DETECTADO |  |  |
| Ctrl+Z | Desfazer | DETECTADO | ui/main_window.py | Undo |
| Ctrl+Y | Refazer | DETECTADO | ui/main_window.py | Redo |
| Ctrl+[ | Cancelar comando | NAO_DETECTADO |  |  |
| Esc | Cancelar comando | DETECTADO | cad_viewport.py;core/grips.py;ui/calculator.py |  |
| Ctrl+N | Novo | DETECTADO | ui/main_window.py | Novo |
| Ctrl+S | Salvar | DETECTADO | ui/qsave.py |  |
| Ctrl+O | Abrir | DETECTADO | ui/main_window.py | Abrir DXF |
| Ctrl+P | Plotar | DETECTADO | ui/main_window.py | Imprimir |
| Ctrl+Tab | Proximo desenho | NAO_DETECTADO |  |  |
| Ctrl+Shift+Tab | Desenho anterior | NAO_DETECTADO |  |  |
| Ctrl+PgUp | Aba anterior | NAO_DETECTADO |  |  |
| Ctrl+PgDown | Proxima aba | NAO_DETECTADO |  |  |
| Ctrl+Q | Sair | DETECTADO | ui/main_window.py | Sair |
| Ctrl+A | Selecionar tudo | NAO_DETECTADO |  |  |
