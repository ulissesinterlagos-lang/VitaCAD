# COMANDOS, ALIASES E ATALHOS DETECTADOS (por AST)

Forca da evidencia: FORTE = chave de dicionario *ALIASES ou tupla/conjunto *ALIASES; MEDIA = despacho (name/cmd/command/token/tok/h/head/first ou parts[0]/words[0]/tokens[0] == ou in literal) ou lista de nomes (*COMMANDS/*NAMES/*CMDS); ALVO = so valor de um dicionario de alias; SUB = constante *SUBS; FRACA = literal comparado com up/op/sub/t/verb/arg ou parts[1]: costuma ser subcomando. Arquivos de evidencia excluidos: veja 00_INDICE.md.

## Aliases/nomes FORTES em `core/cmd_catalog_extra.py`
- `EXTRA_COMMANDS`: APPLOAD->Carregar extensao (.py), CALC->Calculadora (Ctrl+Shift+K), COGO->CogoPoints: COGO ON/OFF (desenho nativo dos pontos), COGOCACHE->CogoPoints: cache de desenho, COGOCAMADA->CogoPoints: camada dos pontos, COGODIAG->CogoPoints: diagnostico, COGOLAYER->CogoPoints: camada dos pontos, COGOMOUSE->CogoPoints: alterna o modo de mouse, COGOPERF->CogoPoints: modo de desempenho seguro, COGOSTYLE->CogoPoints: estilo dos pontos, COGOVIEW->CogoPoints: visualizacao, CPCONV->CogoPoints: converter pontos antigos (cruz+texto), CPEDIT->CogoPoints: editar ponto (nome, cota, cod, desc, grupos), CPGROUP->CogoPoints: grupos de pontos, CPLIST->CogoPoints: listar, filtrar e exportar CSV, CPOINT->CogoPoints: criar pontos (clique ou x,y,z), CPTABLE->CogoPoints: tabela de pontos editavel, DDPTYPE->Estilo dos pontos (igual ao POINTSTYLE), ESTILOPONTO->Estilo dos pontos (igual ao POINTSTYLE), EXTLIST->Listar extensoes carregadas, EXTRELOAD->Recarregar extensoes, FINDUID->Localizar entidade por UID, PAN->Pan (deslocar a vista), POINTSTYLE->Estilo dos pontos: simbolo, tamanho, fonte (menu Format > Point Style), PROVLOG->Log de proveniencia, PTSTYLE->Estilo dos pontos (igual ao POINTSTYLE), QSAVE->Salvar no arquivo atual (Ctrl+S), RTK->RTKLIB: SETUP INFO FORMATOS DETECT CONVERT PPK PPP RESUMO POSSTATS MODELOS CONF LACUNAS DEDUP POSIMP CANCELAR, SELORIGIN->Selecionar entidades por origem, UID->UID e proveniencia das entidades, UIDREPORT->Relatorio de UID e proveniencia
## Aliases/nomes FORTES em `core/cogo_table.py`
- `FIELD_ALIAS`: camada->layer, cod->code, code->code, codigo->code, cota->z, desc->desc, descricao->desc, e->x, este->x, grupo->groups, grupos->groups, layer->layer, leste->x, n->y, name->name, no->number, nome->name, norte->y, num->number, numero->number, x->x, y->y, z->z, zortho->z_ortho, zorto->z_ortho
## Aliases/nomes FORTES em `core/command_manager.py`
- `ALIASES`: A->ARC, ARC->ARC, BH->HATCH, C->CIRCLE, CIRCLE->CIRCLE, CO->COPY, COPY->COPY, CP->COPY, DAL->DIMALIGNED, DDI->DIMDIAMETER, DEL->ERASE, DI->DIST, DIM->DIMLINEAR, DIMALIGNED->DIMALIGNED, DIMDIAMETER->DIMDIAMETER, DIMLINEAR->DIMLINEAR, DIMRADIUS->DIMRADIUS, DIST->DIST, DLI->DIMLINEAR, DRA->DIMRADIUS, DXFIN->DXFIN, DXFOUT->DXFOUT, E->ERASE, ERASE->ERASE, EX->EXTEND, EXTEND->EXTEND, H->HATCH, HATCH->HATCH, L->LINE, LINE->LINE, M->MOVE, MI->MIRROR, MIRROR->MIRROR, MOVE->MOVE, O->OFFSET, OFFSET->OFFSET, OPEN->DXFIN, PL->PLINE, PLINE->PLINE, RE->REGEN, REC->RECTANG, RECTANG->RECTANG, REDO->REDO, REGEN->REGEN, RO->ROTATE, ROTATE->ROTATE, SAVE->DXFOUT, SAVEAS->DXFOUT, TR->TRIM, TRIM->TRIM, U->UNDO, UNDO->UNDO, Z->ZOOM, ZOOM->ZOOM
## Aliases/nomes FORTES em `core/commands_ext.py`
- `EXT_ALIASES`: -BLOCK->BLOCK, B->BLOCK, BLOCK->BLOCK, BLOCKS->BLOCKS, BM->BLOCKS, CH->PROPERTIES, DDINSERT->INSERT, EXPLODE->EXPLODE, I->INSERT, INSERT->INSERT, LA->LAYER, LAYER->LAYER, MO->PROPERTIES, PR->PROPERTIES, PROPERTIES->PROPERTIES, X->EXPLODE
## Aliases/nomes FORTES em `core/dimensor2_commands.py`
- `D2_ALIASES`: CROQUI2->CROQUI, DIMENSOR2->PANEL, ENCAIXE->RETIFICA, EXPORTIMG->EXPORT, GERENCIAL->SIG, LEGAL2->PANEL, ONR->ONR, QUADROAREA->CROQUI, RETIFICA->RETIFICA, RETIFICACAO->RETIFICA, RIB->ONR, SAEC->ONR, SETA->CROQUI, SHAPEFILE->SHP, SHP->SHP, SHPIN->SHP, SHPOUT->SHP, SIG2->SIG, SIGADV->SIG, STREETVIEW->VISTORIA, VISTORIA->VISTORIA
## Aliases/nomes FORTES em `core/dimstyle_cmd.py`
- `ALIASES`: DSTYLE->DSTYLE, ESTILOSCOTA->DSTYLE
## Aliases/nomes FORTES em `core/fase3_commands.py`
- `F3_ALIASES`: CADERNETA->CADERNETA, CLOTHOID->ESPIRAL, DESCARREGAR->SERIAL, DIMSTYLE->DIMSTYLE, DXF2000->DXF2000, DXFR2000->DXF2000, ESPIRAL->ESPIRAL, ESTILOCOTA->DIMSTYLE, FASE3->PANEL, FILA->SIGEF, GIRO->INTERSEC, GTS->CADERNETA, INTERSEC->INTERSEC, JOBXML->CADERNETA, LANDXML->CADERNETA, MOSAICO->MOSAICO, ONRJOB->SIGEF, ROTULARCURVAS->SUAVIZAR, SDR->CADERNETA, SERIAL->SERIAL, SIGEF->SIGEF, SUAVIZAR->SUAVIZAR, SUPERELEV->SUPERELEV, SUPERLARGURA->SUPERELEV, TILES->MOSAICO
## Aliases/nomes FORTES em `core/fase4_commands.py`
- `F4_ALIASES`: CLOUD->CLOUD, DAN->DIMANG, DBA->DIMBASE, DCO->DIMCONT, DIMANG->DIMANG, DIMANGULAR->DIMANG, DIMBASE->DIMBASE, DIMBASELINE->DIMBASE, DIMCONT->DIMCONT, DIMCONTINUE->DIMCONT, DIMORD->DIMORD, DIMORDINATE->DIMORD, DOR->DIMORD, DT->TEXT, DXFDIM->DXF, DXFNATIVE->DXF, FASE4->PANEL, HATCHASSOC->HATCH, HATCHISL->HATCH, HISTORY->UNDO, HPATTERN->HATCH, LAS->CLOUD, LAYOUT->LAYOUT, LO->LAYOUT, MACRO->UNDO, MT->TEXT, MTEXT->TEXT, PAPER->LAYOUT, PC->CLOUD, PLOT->LAYOUT, POINTCLOUD->CLOUD, PSPACE->LAYOUT, T->TEXT, TABLE->TEXT, TB->TEXT, UNDOHIST->UNDO, VPORT->LAYOUT
## Aliases/nomes FORTES em `core/gpkg_bridge_cmd.py`
- `ALIASES`: GEOPACKAGE->GEOPACKAGE, GPKG->GEOPACKAGE
## Aliases/nomes FORTES em `core/gpkg_cmd.py`
- `ALIASES`: GEOPACKAGE->GEOPACKAGE, GPKG->GEOPACKAGE
## Aliases/nomes FORTES em `core/legal_commands.py`
- `LEGAL_ALIASES`: CARTORIO->SIG, COMPARA->LAUDO, DESMEM->DESMEM, DESMEMBRAMENTO->DESMEM, DIMENSOR->LEGAL, FECHA->FECHAMENTO, FECHAMENTO->FECHAMENTO, FUSO->FUSO, GAPS->SOBREPOE, KMLIN->KMLIN, KMLOUT->KMLOUT, LAUDO->LAUDO, LEGAL->LEGAL, LERMEMO->LERMEMO, LOCACAO->LOCACAO, MEMORIALIN->LERMEMO, MEMORIALOUT->MEMORIALOUT, MOSAICO->SIG, NIVELTRIG->NIVELTRIG, ODSIN->ODSIN, ODSOUT->ODSOUT, PERIMAZ->PERIMAZ, POLIGENQ->POLIGENQ, REMEMB->DESMEM, RESTITUI->LERMEMO, ROTEIRO->ROTEIRO, SGL->SGL, SIG->SIG, SOBREPOE->SOBREPOE, SOBREPOSICAO->SOBREPOE, STAKEOUT->LOCACAO, VERTVP->VERTVP
## Aliases/nomes FORTES em `core/pedit_cmd.py`
- `PEDIT_ALIASES`: PE->PEDIT, PEDIT->PEDIT, PEDITAR->PEDIT
- `MULTIPLE_ALIASES`: MULT->MULTIPLE, MULTIPLE->MULTIPLE, MULTIPLO->MULTIPLE
## Aliases/nomes FORTES em `core/rtk_proc.py`
- `Q_NAMES`: 1->fixa, 2->flutuante, 3->SBAS, 4->DGPS, 5->simples, 6->PPP
## Aliases/nomes FORTES em `core/survey_commands.py`
- `TOPO_ALIASES`: AA->AREACALC, AREA->AREACALC, AREACALC->AREACALC, AZIM->AZIM, AZIMUTE->AZIM, CURVAH->CURVAH, CURVAS->CURVAS, CURVAV->CURVAV, DIST3D->DIST3D, DIVAREA->DIVAREA, DIVISAO->DIVAREA, EXPORTPTS->EXPORTPTS, GEO->UTM, HELMERT->HELMERT, IMPORTPTS->IMPORTPTS, IRRAD->IRRAD, MDT->MDT, MEMORIAL->MEMORIAL, NIVEL->NIVEL, NIVELAMENTO->NIVEL, PERFIL->PERFIL, PERIM->PERIM, POLIG->POLIG, POLIGONAL->POLIG, PONTO->PT, PT->PT, QUADRO->QUADRO, QUANT->QUANT, QUANTITATIVOS->QUANT, SECAO->SECAO, TOP->TOPO, TOPO->TOPO, UTM->UTM, VOLUME->VOLUME
## Aliases/nomes FORTES em `core/topo2_commands.py`
- `T2_ALIASES`: AL->ALIGN, ALIGN->ALIGN, ALINHAR->ALIGN, ARRU->ARRU, ARRUAMENTO->ARRU, BREAKLINE->BREAKLINE, CONCORD->FILLET, CROQUI->SITUACAO, DECLIV->DECLIV, DECLIVIDADE->DECLIV, ESCALAR->SCALE, ESTICAR->STRETCH, F->FILLET, FILLET->FILLET, FOLHA->FOLHA, GEORREF->RASTER, HIPSO->HIPSO, HIPSOMETRICO->HIPSO, IGUALAR->MATCHPROP, IMAGEM->RASTER, INCRA->FOLHA, INUNDA->INUNDA, INUNDACAO->INUNDA, LOTE->LOTE, LOTEAMENTO->LOTE, MA->MATCHPROP, MATCHPROP->MATCHPROP, ML->MLINE, MLINE->MLINE, MULTILINE->MLINE, MULTILINHA->MLINE, PLATAFORMA->PLATO, PLATO->PLATO, PRANCHA->FOLHA, RASTER->RASTER, S->STRETCH, SC->SCALE, SCALE->SCALE, SITUACAO->SITUACAO, STRETCH->STRETCH, TALUDE->TALUDE, TALUDES->TALUDE, TOPO2->PANEL, VIAS->ARRU, VOL2MDT->VOL2MDT, VOLUME2->VOL2MDT
## Aliases/nomes FORTES em `ui/basemap_ui.py`
- `ALIASES`: BASEMAP->SATELITE, FUNDO->SATELITE, SATELITE->SATELITE
## Aliases/nomes FORTES em `ui/cmd_suggest_ui.py`
- `ALIASES`: SUGESTOES->SUGESTOES, SUGGEST->SUGESTOES
## Aliases/nomes FORTES em `ui/file_ops.py`
- `NEW_ALIASES`: NEW->QNEW, NOVO->QNEW, QNEW->QNEW
- `PRINT_ALIASES`: IMPRIMIR->IMPRIMIR, PLOTAR->IMPRIMIR, PRINT->IMPRIMIR
## Aliases/nomes FORTES em `ui/list_ui.py`
- `LIST_ALIASES`: LI->LIST, LIST->LIST, LS->LIST
## Aliases/nomes FORTES em `ui/live_basemap_ui.py`
- `ALIASES`: MAP->MAPA, MAPA->MAPA
## Aliases/nomes FORTES em `ui/osnap_ui.py`
- `ALIASES`: OS->OSNAP, OSNAP->OSNAP
- `OSMODE_ALIASES`: OSMODE->OSMODE
## Aliases/nomes FORTES em `ui/paper_space.py`
- `PS_ALIASES`: LAYOUTS->PAPERSPACE, PAPER->PAPERSPACE, PAPERSPACE->PAPERSPACE, PS->PAPERSPACE, PSPACE->PAPERSPACE
- `MS_ALIASES`: MODEL->MSPACE, MODELO->MSPACE, MS->MSPACE, MSPACE->MSPACE
## Aliases/nomes FORTES em `ui/preview_ui.py`
- `ALIASES`: FANTASMA->FANTASMA, GHOST->FANTASMA
## Aliases/nomes FORTES em `ui/qsave.py`
- `ALIASES`: QSAVE->QSAVE
## Aliases/nomes FORTES em `ui/space_key.py`
- `ALIASES`: ESPACO->SPACEMODE, SPACEMODE->SPACEMODE

## Despacho por literal / listas de nomes (MEDIA) por arquivo
- `core/area_fillet_cmd.py`: AA, AREA, AREACALC, CONCORD, FILLET
- `core/cogo_cmd.py`: CHECK, CPCONV, CPEDIT, CPGROUP, CPLIST, CPOINT, CPTABLE, SEL
- `core/command_manager.py`: ARC, CIRCLE, COPY, DIMALIGNED, DIMDIAMETER, DIST, DXFIN, DXFOUT, ERASE, EXTEND, HATCH, LINE, MIRROR, MOVE, OFFSET, PLINE, RECTANG, REDO, REGEN, ROTATE, TRIM, UNDO, ZOOM
- `core/commands_ext.py`: BLOCK, BLOCKS, EXPLODE, INSERT, LAYER, PROPERTIES
- `core/fase4_commands.py`: DIMANG, DIMORD
- `core/legal_commands.py`: PERIMAZ
- `core/pedit_cmd.py`: TOL, TOLERANCE, TOLERANCIA
- `core/preview_shapes.py`: ARC, CIRCLE, COPY, DIST, LINE, MIRROR, MOVE, PLINE, RECTANG, ROTATE, ZOOM
- `core/rtk_async.py`: RTK
- `core/rtk_proc_cmd.py`: RTK
- `core/rtk_tools_cmd.py`: RTK
- `core/space_rules.py`: BASEMAP, DSTYLE, ESPACO, ESTILOSCOTA, FANTASMA, GEOPACKAGE, GHOST, GPKG, MAP, MAPA, MTEXT, MULT, MULTIPLE, MULTIPLO, OSMODE, OSNAP, SUGESTOES, SUGGEST, TABLE, TEXT
- `core/survey_commands.py`: AREACALC, AZIM, DIST3D, EXPORTPTS, IMPORTPTS, PERIM, PT
- `core/topo2_commands.py`: FILLET, MATCHPROP, SCALE
- `model/dimstyle.py`: PADRAO
- `ui/cogo_install.py`: COGO, COGOCACHE, COGOCAMADA, COGODIAG, COGOLAYER, COGOMOUSE, COGOPERF, COGOSTYLE, COGOVIEW, PAN
- `ui/dimstyle_ui.py`: DDIM, DIMSTYLE, DSTYLE, ESTILOCOTA, ESTILOSCOTA
- `ui/osnap_ui.py`: DESLIGAR, LIGAR, OFF, ON, OSMODE
- `ui/point_style_layers.py`: DDPTYPE, ESTILOPONTO, POINTSTYLE, PTSTYLE
- `ui/point_style_ui.py`: COGOSTYLE, DDPTYPE, DIALOG, ESTILOPONTO, GERENCIADOR, JANELA, POINTSTYLE, PTSTYLE
- `ui/posimport.py`: RTK
- `ui/uid_ui.py`: FINDUID, PROVLOG, SELORIGIN, UID, UIDREPORT

## Subcomandos declarados em constantes *SUBS
- `core/gpkg_bridge_cmd.py`: EXPORT, EXPORTAR, IMPORT, IMPORTAR, PREVIA
- `core/rtk_async.py`: CONVERT, DEDUP, LACUNAS, PPK, PPP
- `core/rtk_proc_cmd.py`: CONF, MODELOS, POSSTATS, PPK, PPP, RESUMO
- `core/rtk_tools_cmd.py`: CONVERT, DETECT, FORMATOS, INFO, SETUP
- `ui/point_style_layers.py`: CAMADA, CAMADAS, LAYER, LAYERS

## Literais como argumento/subcomando (FRACA) por arquivo
- `core/calc_engine.py`: FIX, NORM, SCI
- `core/cogo_cmd.py`: ADD, DEL, DELETE, DROP, LIST, NEW, REMOVE, SEL, SHOW
- `core/command_manager.py`: ALL, ANGLE, CLOSE, EXTENTS, LINES, PREVIOUS, SEL, SELECT, SIM, SOLID, SP, SPACING, TODOS, YES
- `core/commands_ext.py`: ALL, LIST, TODOS
- `core/dimstyle_cmd.py`: REPLACE, SUBSTITUIR
- `core/dxf2000.py`: ARC, CIRCLE, HATCH, INSERT, LINE, LWPOLYLINE, TEXT
- `core/dxf_read.py`: BLOCK, ENDBLK, LAYER
- `core/ext_commands.py`: AP, APPLOAD, CAL, CALC, EXTLIST, EXTRELOAD
- `core/fieldbook.py`: CO, COORD, F1, F2, FS, MP, NEZ, PT, SS, ST, STN, STNPT, TR
- `core/gpkg_generic_cmd.py`: GEXPORT, GIMPORT, GPKG, GPREVIA, LAYERS, PTINFO
- `core/pedit_cmd.py`: ALL, CLOSE, DESFAZER, EXIT, FECHAR, MULTIPLE, MULTIPLO, MULTIPLOS, SAIR, TODOS, TOTAL, TUDO, UNDO
- `core/rtk_async.py`: CANCEL, CANCELAR
- `core/rtk_dedup.py`: PPK
- `core/rtk_proc.py`: PPK, PPP
- `core/rtk_proc_cmd.py`: CONF, MODELOS, POSSTATS, PPK, PPP, RESUMO
- `core/rtk_tools_cmd.py`: CONVERT, DETECT, FORMATOS, INFO, SETUP
- `core/survey_commands.py`: ALL, TODOS
- `core/topo2_commands.py`: ALL, TODOS
- `ui/basemap_ui.py`: ADD, AJUDA, ALT, ALTITUDE, CANCEL, CANCELAR, CARREGAR, CHAVE, CRS, DATUM, FONTES, FUSO, HELP, KEY, LICENCA, LICENSE, LIMPAR, LIST, LISTA, LOAD, NET, OFFSET, ON, REDE, REMOVE, REMOVER, SIM, STATUS, USAR, USE, ZONE
- `ui/calculator.py`: NORM
- `ui/cmd_suggest_ui.py`: OFF, ON
- `ui/cogo_install.py`: OFF, ON
- `ui/dimstyle_ui.py`: NAO, NOVAS, OFF, ON, SIM
- `ui/fase3_panels.py`: SIGEF
- `ui/live_basemap_ui.py`: DESLIGAR, FADE, LIGAR, OFF, ON, OPACIDADE, QUALIDADE, STATUS, TOGGLE
- `ui/point_style_ui.py`: ATUAL, COPIAR, COPY, DELETE, DIAG, EXCLUIR, LIST, LISTA, MOD, MODIFICAR, NEW, NOVO, RENAME, RENOMEAR, RESET, RESTAURAR, SET, SHOW
- `ui/posimport.py`: POSIMP, POSPTS
- `ui/preview_ui.py`: OFF, ON
- `ui/uid_ui.py`: FINDUID, PROVLOG, SELORIGIN, UID, UIDREPORT

## Atalhos de teclado por arquivo (tecla [rotulo da acao])
- `cad_viewport.py`: Esc, F10, F12, F3, F5, F7, F8, F9
- `core/fieldbook.py`: F1, F2
- `core/grips.py`: Esc
- `ui/calculator.py`: Esc
- `ui/cmd_suggest_ui.py`: Esc
- `ui/cogo_tools.py`: Esc
- `ui/command_line.py`: Esc
- `ui/main_window.py`: Ctrl+0 [Clean Screen], Ctrl+1 [Painel Gerenciador], Ctrl+2 [Painel Controles], Ctrl+3 [Blocos], Ctrl+N [Novo], Ctrl+O [Abrir DXF], Ctrl+P [Imprimir], Ctrl+Q [Sair], Ctrl+Shift+S [Exportar DXF], Ctrl+Y [Redo], Ctrl+Z [Undo], F1, F10, F12, F2, F3, F5, F7, F8, F9
- `ui/main_window_assistant.py`: Ctrl+I [Painel do Assistente]
- `ui/main_window_dim2.py`: Ctrl+7 [Painel Legal2]
- `ui/main_window_ext.py`: Ctrl+Shift+K
- `ui/main_window_fase3.py`: Ctrl+8 [Painel Fase 3]
- `ui/main_window_fase4.py`: Ctrl+9 [Painel Fase 4]
- `ui/main_window_legal.py`: Ctrl+5 [Painel Legal]
- `ui/main_window_topo.py`: Ctrl+4 [Painel Topo]
- `ui/main_window_topo2.py`: Ctrl+6 [Painel Topo2]
- `ui/qsave.py`: Ctrl+S
- `ui/ui_groups.py`: Ctrl+4, Ctrl+5, Ctrl+6, Ctrl+7, Ctrl+8, Ctrl+9
