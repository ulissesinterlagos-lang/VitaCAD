# VitaCAD - FASE 2 DIMENSOR

## Implementado
| Inventario Metrica DIMENSOR | Comando | Modulo |
|---|---|---|
| Importacao/exportacao shapefile (.SHP/.SHX/.DBF/.PRJ) | SHPIN / SHPOUT | core/shp.py |
| Retificacao de matricula (comparacao lado a lado) | RETIFICA | rectify.compare_perimeters |
| Divergencias lineares e angulares por lado | RETIFICA | rectify + mark_divergence |
| Ajuste geometrico / encaixe de poligonos | ENCAIXE | rectify.fit_vertices / apply_fit |
| Indice espacial e busca por ponto | SIGADV | sig_advanced.SpatialIndex |
| Busca de vizinhos / confrontantes | SIGADV | registry.neighbors |
| Relatorio gerencial do SIG | GERENCIAL | sig_advanced.managerial_report |
| Pacote ONR RIB/SAEC (JSON + XML, offline) | ONR | sig_advanced.onr_payload / onr_xml |
| Vistoria virtual (KML + abrir Maps/Earth) | VISTORIA | sig_advanced.vistoria_kml |
| Croqui: setas, legendas, quadro de areas | CROQUI2 | CADModelDim2.arrow/legend_box/area_table |
| Exportacao JPG / TIF / PNG / TXT | EXPORTIMG | painel Legal2 |

## Limites declarados (dependem de rede, certificado ou hardware)
- **Consulta/extracao automatica do portal SIGEF**: exige sessao autenticada.
  O VitaCAD le o `.ODS`/`.SHP` que voce baixar do portal.
- **Envio/consulta ONR (RIB/SAEC)**: exige certificado digital e contrato.
  O VitaCAD gera o **pacote** (JSON/XML) para submissao manual.
- **Mosaicos de satelite / Street View**: o VitaCAD apenas abre o navegador
  externo na coordenada correta; nao baixa nem armazena imagens de terceiros.
- **.DWG nativo**: formato proprietario. Use DXF.

## Avisos tecnicos
1. O `.prj` gerado assume **SIRGAS2000 geografico**. Se o SIG estiver em UTM,
   reprojete antes de exportar ou ajuste o `.prj` manualmente.
2. O pareamento de vertices na retificacao e por **proximidade**; revise os
   pares antes de aplicar o encaixe.
3. Todo parecer gerado e **preliminar**: a decisao registral e do oficial,
   com observancia da especialidade objetiva e subjetiva.
