# VitaCAD - FASE 4

## Implementado
| Pendencia da Fase 3 | Comando | Modulo |
|---|---|---|
| Paper Space / Layouts A0-A4 | LAYOUT / PSPACE | model/paperspace.py |
| Viewports com escala 1:N e enquadramento | VPORT | paperspace.Viewport / fit_viewport |
| Preview da prancha e plotagem PDF | PLOT | core/plotting.py + painel |
| Cota angular | DAN / DIMANG | model/dim_advanced.py |
| Cota continua (cadeia) | DCO / DIMCONT | dim_advanced.continue_chain |
| Cota de base (baseline) | DBA / DIMBASE | dim_advanced.baseline_stack |
| Cota ordenada (datum X/Y) | DOR / DIMORD | dim_advanced.ordinate_elements |
| DIMSTYLE nativo no DXF R2000 | DXFNATIVE | core/dxf_native.py |
| DIMENSION nativo (aligned/rotated/radial/diametric) | DXFNATIVE | dxf_native._dimension |
| Hachura com ilhas (even-odd) | HATCHISL | model/hatch_patterns.py |
| Padroes ANSI31-38 / ISO02-13 / BRICK / EARTH / CONCRETE / GRAVEL | HPATTERN | hatch_patterns.PATTERNS |
| Hachura associativa + regeneracao | HATCHASSOC | CADModelFase4.regen_hatch |
| Undo nomeado por comando | UNDOHIST | core/undo_named.py |
| Macro-agrupamento de undo | MACRO | NamedHistory.begin_macro / end_macro |
| Nuvem de pontos LAS 1.2/1.4 (fmt 0-3) | CLOUD / LAS | model/pointcloud.py |
| Nuvem XYZ / PTS / CSV + decimacao + thinning | CLOUD | pointcloud.decimate / thin |
| Superficie (MDT) a partir da nuvem | CLOUD | CADModelFase4.cloud_surface |
| MTEXT com quebra e codigos | MTEXT / T | model/text_table.py |
| TABLE com grade e celulas | TABLE / TB | text_table.table_prims |

## Decisoes de arquitetura (nao regressivas)
- Cotas angulares e ordenadas sao materializadas com kinds ja suportados
  (`line`, `polyline`, `text`), agrupadas em `groups`. Nenhum renderizador
  precisou mudar.
- Hachuras com padrao/ilhas sao decompostas em segmentos `line` agrupados,
  permitindo any padrao ANSI/ISO e recorte even-odd sem alterar o adapter.
  `SOLID` sem ilhas continua usando a entidade `hatch` nativa (preenchimento).
- Nuvem de pontos e desenhada como **um unico** `QGraphicsPathItem`
  (`place_cloud`), evitando dezenas de milhares de entidades.
- `CADModelFase4.snapshot()` aceita todos os formatos anteriores.

## Avisos tecnicos
1. **Escala de plotagem**: 1 mm no papel = N/1000 m no modelo (modelo em metros).
   Se o desenho estiver em milimetros, ajuste a escala do viewport.
2. **Preview do viewport** usa rasterizacao em ~110 dpi; o PDF usa 300 dpi.
   Para linhas muito finas em escala pequena, aumente o dpi no codigo.
3. **Padroes de hachura**: valores base em mm convertidos de polegadas.
   O `scale` do painel multiplica o espacamento; confira visualmente antes
   de emitir peca.
4. **LAS**: suportados formatos de ponto 0-3. Formatos 4-10 (waveform, NIR)
   sao recusados explicitamente em vez de lidos incorretamente.
5. **DXF nativo**: cotas angulares/ordenadas saem explodidas (linha+texto);
   apenas aligned/rotated/radial/diametric usam `DIMENSION` nativo.
6. **Decimacao da nuvem** mantem o ponto de maior cota por celula; para
   volumetria de precisao, use a nuvem completa com celula menor.

## Pendencias remanescentes (Fase 5)
- `AcDbAngularDimension` / `AcDbOrdinateDimension` nativos no DXF.
- Hachura associativa nativa no DXF (grupo persistente + `AcDbHatch` com ilhas).
- Viewport nativo do Paper Space no DXF (`AcDbViewport` em *Paper_Space).
- Editor de texto no local (in-place) com alca de edicao.
- Nuvem de pontos: LAZ (comprimido), E57, colorizacao por intensidade/classe.
- Plotagem em lote (batch) de multiplos layouts e assinatura digital de PDF.
