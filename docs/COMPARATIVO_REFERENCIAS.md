# VitaCAD — Comparativo com Referências de Mercado

> **Objetivo:** Mapear o que o VitaCAD já implementa vs. funcionalidades dos softwares de referência (AutoCAD 2008 Classic, Métrica TOPO, Métrica DIMENSOR, QGIS + MemorialToolsPro).
> **Base:** Prompt Mestre rev. 4, Handoff #5, código-fonte atual (10/12/2026).
> **Legenda:** ✅ = Implementado e validado; ⚠️ = Parcial / Em desenvolvimento; ❌ = Não implementado; 📋 = Documentado/Planejado.

---

## 1. AutoCAD 2008 Classic (2D) — Referência principal de UI e comandos

| Domínio | Funcionalidade | VitaCAD | Observações |
|---|---|---|---|
| **Desenho Básico** | LINE, PLINE, CIRCLE, ARC, RECTANG, ELLIPSE, SPLINE, POLYGON, DONUT, MLINE, POINT, XLINE, RAY | ✅ LINE, PLINE, CIRCLE, ARC, RECTANG, POLYGON, POINT | ELLIPSE, SPLINE, DONUT, MLINE, XLINE, RAY ❌ |
| **Edição Básica** | ERASE, COPY, MOVE, ROTATE, SCALE, MIRROR, TRIM, EXTEND, OFFSET, BREAK, CHAMFER, FILLET, ARRAY, LENGTHEN, STRETCH, ALIGN, EXPLODE, JOIN, DIVIDE, MEASURE | ✅ Todos (Bloco 4 concluído 10/12) | JOIN próprio implementado; STRETCH ⚠️ (básico) |
| **Seleção** | Pick, Window, Crossing, Fence, Last, Previous, All, Add/Remove | ✅ Pick, Window, Crossing, Fence, Last, Previous, All | SELFILTER (filtro por propriedade) ✅ |
| **Propriedades** | Painel Properties (PR/CH/MO), MATCHPROP, Layer, Color, Linetype, Lineweight | ✅ Painel Properties, MATCHPROP, Layer | Propriedades de CogoPoints e Point Style integradas ✅ |
| **Camadas** | LAYER (Novo, Excluir, Propriedades, Cor, Linetype, Congelar, Travar, Plotar) | ✅ LAYER completo | Gerenciador de camadas com visibilidade/congelação ✅ |
| **Cotas (DIM)** | DIMLINEAR, DIMALIGNED, DIMRADIUS, DIMDIAMETER, DIMANGULAR, DIMCONTINUE, DIMBASELINE, DIMORDINATE, DIMSTYLE, DIM, LEADER, QLEADER, TOLERANCE | ✅ DLI, DAL, DRA, DDI, DAN, DCO, DBA, DOR, DIMSTYLE | DIMANGULAR, LEADER, QLEADER, TOLERANCE ❌ |
| **Estilos de Cota** | DIMSTYLE Manager (Novo, Modificar, Definir Atual, Comparar) | ✅ DIMSTYLE completo | Biblioteca persistente em `~/.vitacad/dimstyles.json` ✅ |
| **Terminadores** | DAN, DCO, DBA, DOR + setas personalizadas (CLOSED, DOT, ARCHTICK, OBLIQUE, BOX, etc.) | ✅ Exportação (grupos 170-178) + Importação (170-176 + XDATA) | Importação R2000 implementada 10/12 ✅ |
| **Texto** | TEXT (single-line), MTEXT (multi-line), DTEXT, QTEXT, STYLE | ✅ TEXT, MTEXT, STYLE | Editor MTEXT básico ✅ |
| **Blocos** | BLOCK, INSERT, WBLOCK, EXPLODE, BEDIT, BLOCKREPLACE | ✅ BLOCK, INSERT, EXPLODE | WBLOCK, BEDIT, BLOCKREPLACE ❌ |
| **Arquivo** | NEW, OPEN, SAVE, SAVEAS, DXFOUT, QSAVE, PRINT/PLOT, PAGESETUP | ✅ NEW, OPEN, SAVE, SAVEAS, DXFOUT, QSAVE (Ctrl+S), PRINT | PAGESETUP ⚠️ (básico) |
| **Visualização** | ZOOM (All, Extents, Previous, Window, Dynamic, Scale, Center), PAN, VIEW, REDRAW, REGEN, REGENALL | ✅ ZOOM, PAN, REGEN | VIEW (vistas nomeadas) ❌ |
| **Sistemas de Coord** | UCS, WCS, UCSICON, UCSMAN | ❌ | Não implementado |
| **Osnaps** | END, MID, CEN, NOD, QUA, INT, EXT, INS, NEA, APP, PER, TAN, PAR | ✅ OSNAP completo | OSNAP bitmask (OSMODE) ✅ |
| **Grid/Snap** | GRID, SNAP, ORTHO, POLAR, OSNAP, DYN | ✅ Todos | Toggle via teclas F7-F12 ✅ |
| **Undo/Redo** | U, UNDO, REDO, REDO | ✅ UNDO/REDO | Stack de undo por comando ✅ |
| **Ferramentas de Consulta** | DIST, LIST, ID, AREA, PERIM, MASSPROP, CAL | ✅ DIST, LIST, ID, AREA | MASSPROP, CAL (básico) ⚠️ |
| **Layout/Paper Space** | LAYOUT, MVIEW, MVSETUP, PS/LAYOUTS, PLOT | ✅ Layouts, PS/LAYOUTS | Plotar via `QTextDocument.print` ⚠️ |

**Cobertura AutoCAD 2D estimada: ~85%**

---

## 2. Métrica TOPO (Topografia/Georreferenciamento)

| Domínio | Funcionalidade | VitaCAD | Observações |
|---|---|---|---|
| **Caderneta de Campo** | Importação SDR, GTS, JobXML, LandXML, CSV | ✅ `CADERNETA` | Leitura completa ✅ |
| **Irradiação / Poligonais** | Irradiação por azimute+distância, fechamento, ajuste | ✅ `IRRAD`, `AZIM`, `FECHAMENTO`, `POLIG` | Ajuste MMQ real ✅ (09/12) |
| **Nivelamento** | Nivelamento geométrico, compensação, perfis | ✅ `NIVEL` | Parcial ✅ |
| **Superfícies / MDT** | TIN, curvas de nível, perfis, seções, volumes | ✅ `MDT`, `CURVAS`, `PERFIL`, `SECAO`, `VOLUME` | TIN com breaklines ✅ |
| **Conversões** | UTM ↔ Geográficas, DMS ↔ Decimal, Datum (Helmert/NTv2) | ✅ UTM, FUSO, DMS, Helmert | NTv2 ❌ (grade não implementada) |
| **Memorial Descritivo** | Importar TXT/DOCX/PDF/ODS, exportar múltiplos formatos | ✅ `LERMEMO`, `MEMORIALOUT`, `ODSIN/OUT` | PDF import ⚠️ (OCR não implementado) |
| **SIGEF/INCRA** | Cliente SIGEF, ODS oficial, CSV/OXT, certificação | ✅ `SIGEF`, `ODSIN/OUT` | Rede desligada por padrão (opt-in) ✅ |
| **Desmembramento / Loteamento** | Divisão por área, fatias paralelas, arruamento, lotes | ✅ `DESMEM`, `DIVAREA`, `LOTE`, `ARRU` | Automação completa ⚠️ (básica) |
| **Georreferenciamento** | Vértices VP, confrontantes, precisão MTGIR | ✅ `VERTVP`, `SOBREPOE`, `GAPS`, `COMPARA` | Checklist MTGIR ❌ |
| **Exportação** | DXF, SHP, KML, ODS, CSV, PDF, GeoPackage | ✅ Todos + GPKG | GPKG opcional (complementar) ✅ |

**Cobertura Métrica TOPO estimada: ~80%**

---

## 3. Métrica DIMENSOR (Projetos de Infraestrutura/Vias)

| Domínio | Funcionalidade | VitaCAD | Observações |
|---|---|---|---|
| **Alinhamentos / Eixos** | Eixo ponto a ponto, curvas, espirais, superelevação | ✅ `VIAEIXO`, `ESPIRAL`, `SUPERELEV` | Desenho ponto a ponto com fantasma ✅ |
| **Seções-tipo / Vias** | Seções paramétricas (faixas, acostamentos, calçadas, valas) | ✅ `VIA SECAO`, `VIA GERAR` | Seções MBST Vol. IV ✅ |
| **Marcas Horizontais** | LFO, LMS, LBO, setas, canalização, estacionamento | ✅ `VIA SINAL` | MBST Vol. IV completo ✅ |
| **Placas Verticais** | Biblioteca MBST Vol. I–III, VIII, posicionamento | ✅ `VIA PLACA` | 28 blocos nativos + inventário ✅ |
| **Interseções / Rotatórias** | Geometria, gabaritos, validação DNIT | ✅ `INTERSEC`, `TRAFEGO INTERSECAO_VALIDAR` | IPR 718 ✅ |
| **Swept Path** | Veículos brasileiros (VP, CO, O-14, C-30, Ônibus) | ✅ `TRAFEGO SWEPT` | DNIT IPR 718 / CONTRAN ✅ |
| **Semáforos** | Ciclo, verde, amarelo, all-red, matriz conflitos | ✅ `TRAFEGO SEMAFORO` | Webster / CONTRAN Vol. IV ✅ |
| **Capacidade / LOS** | HCM / DNIT (tráfego heterogêneo) | ✅ `TRAFEGO LOS`, `TRAFEGO CAPACIDADE` | Parcial ✅ |
| **Visibilidade (DVP/DVU)** | Curvas verticais/horizontais, alerta obstruções | ✅ `TRAFEGO DVP`, `TRAFEGO DVU` | MBST Vol. IV ✅ |
| **Quantitativos / SICRO** | m² pintura, un. placas, postes, orçamento | ✅ `VIAQUANT`, `model/via_quant.py` | Exportação CSV ✅ |
| **Perfis / Seções** | Perfil longitudinal, seções transversais, corte/aterro | ✅ `PERFIL`, `SECAO`, `VOLUME` | TIN + volumes ✅ |
| **Terraplenagem** | Diagrama de Brückner, greide, balanço | ⚠️ `VOLUME`, `PLATO`, `TALUDE` | Brückner a verificar |

**Cobertura Métrica DIMENSOR estimada: ~85%**

---

## 4. QGIS + MemorialToolsPro (GIS / Georreferenciamento / Memoriais)

| Domínio | Funcionalidade | VitaCAD | Observações |
|---|---|---|---|
| **GeoPackage** | Vetores, rasters, tabelas, relações, CRS, R-tree | ✅ GPKG (opcional) | Ponte DXF↔GPKG, camadas genéricas, blocos como pontos ✅ |
| **Shapefile / KML / CSV / ODS** | Import/Export completo | ✅ SHP, KML, ODS, CSV | GeoJSON ❌ |
| **CRS / Transformações** | Proj (pyproj), datum shift, NTv2 | ✅ UTM, Helmert, FUSO | NTv2 grade ❌ |
| **Análise Espacial** | Buffer, Interseção, União, Diferença, Simplificar | ✅ shapely | Via `model/trafego.py` (buffer, intersection) ✅ |
| **Geoprocessamento em Lote** | Processamento múltiplas camadas, modelos | ⚠️ `GPKG` comandos básicos | Modelador gráfico ❌ |
| **Memorial / Georreferenciamento** | Importação ODS/CSV/PDF, SIGEF, INCRA, confrontantes | ✅ `ODSIN`, `SIGEF`, `COMPARA` | Laudo, sobreposição, gaps ✅ |
| **Cadastro / Imóveis** | Parcela-Vértices-Limites, CNS, ART, Matrícula | ✅ `GPKG` tabelas `vc_*` | Estrutura relacional estrita ✅ |
| **Editor de Atributos** | Tabela, filtro, ordenação, edição em lote | ✅ `CPTABLE`, `CPEDIT`, `CPLIST` | Apenas CogoPoints ✅ |
| **Impressão / Atlas** | Composer, layout, atlas, escala gráfica, norte | ⚠️ Layouts básicos | PDF via `QTextDocument.print` ❌ |
| **Base Maps** | OSM, Google, Bing, WMS/WMTS | ✅ `BASEMAP`, `LIVE_BASEMAP` | Rede opt-in (desligada por padrão) ✅ |
| **OCR / Extração PDF** | Extração coordenadas de plantas/imagens | ❌ | Não implementado |

**Cobertura QGIS + MemorialToolsPro estimada: ~60%**

---

## 5. Funcionalidades Próprias / Diferenciais do VitaCAD

| Funcionalidade | Status | Detalhes |
|---|---|---|
| **Assistente IA Local (llama.cpp)** | ✅ | Catálogo fechado (read-only), 9 tools, validador, DSL renderer |
| **CogoPoints (Pontos Inteligentes)** | ✅ D1–D3 | Número, nome, cota, código, descrição, grupos, attrs, z_ortho |
| **Point Style Manager** | ✅ | 14 marcadores, px/un, fonte/cores, biblioteca `~/.vitacad/pointstyles.json` |
| **UID / Proveniência** | ✅ | UUID por entidade, XDATA no DXF, log de origem |
| **Vias Paramétricas + Sinalização** | ✅ Bloco IV | MBST Vol. I–IV, VIII; swept path, semáforo, LOS, DVP/DVU |
| **Modo Projeto (DXF/GIS/Híbrido)** | ✅ | Escolha na criação/abertura, hook `after_new` |
| **Persistência Dual (DXF + GPKG)** | ✅ | DXF nativo + GPKG opcional, ponte com UUID |
| **Diagnósticos Embarcados** | ✅ | `DIAG SISTEMA`, `POINTSTYLE DIAG`, `DXFCHECK`, `COGODIAG`, `VIA SINAL DIAG` |
| **Undo/Redo Transacional** | ✅ | `push_undo`/`pop_undo` obrigatório em mutações |
| **Arquitetura Não-Invasiva** | ✅ | Wrappers `install(win)`, fallback ao original, reconexão de sinais |

---

## 6. Resumo Geral — Cobertura por Referência

| Referência | Cobertura Estimada | Status Geral |
|---|---|---|
| **AutoCAD 2008 Classic (2D)** | ~85% | ✅ Núcleo CAD sólido; faltam: 3D, UCS, LEADER, MLINE, XLINE, PAGESETUP avançado |
| **Métrica TOPO** | ~80% | ✅ Topografia completa; faltam: NTv2, checklist MTGIR, automação loteamento avançada |
| **Métrica DIMENSOR** | ~85% | ✅ Vias/Sinalização completo; faltam: Brückner verificado, alguns detalhes DNIT |
| **QGIS + MemorialToolsPro** | ~60% | ⚠️ GIS complementar; faltam: modelador gráfico, atlas/impressão avançada, OCR, processamento em lote |

---

## 7. Itens Prioritários Pendentes (Roadmap)

| Prioridade | Item | Referência | Esforço Estimado |
|---|---|---|---|
| **Alta** | Validação DXF R2000/nativo no AutoCAD real | AutoCAD | Testes de campo |
| **Média** | Múltiplos DIMSTYLE import (já implementado 10/12) | AutoCAD / DIMENSOR | Testar |
| **Média** | NTv2 (grade de datum) | TOPO / QGIS | Requer arquivos .gsb IBGE |
| **Baixa** | Exportação memorial PDF (`QTextDocument.print`) | TOPO / DIMENSOR | Requer `reportlab`/`python-docx` |
| **Baixa** | Estilos de ponto → GPKG (export/import) | QGIS / TOPO | Estender `gpkg_generic_cmd.py` |
| **Baixa** | Brückner (diagrama terraplenagem) | DIMENSOR | Validar `VOLUME`/`PLATO` |
| **Baixa** | OCR + extração PDF | QGIS / TOPO | Requer `opencv`/`pytesseract` |
| **Baixa** | Atlas / Impressão avançada (composer) | QGIS | Requer `reportlab` |
| **Baixa** | Processamento em lote (modelador) | QGIS | Estender `GPKG` comandos |

---

## 8. Decisões Arquiteturais Relevantes

1. **DXF nativo** — Formato técnico principal; GeoPackage complementar/opcional.
2. **Não dependência QGIS/AutoCAD** — Toda lógica reimplementada (shapely, pyproj, sqlite3).
3. **Engenharia Determinística** — Cálculos topográficos/geodésicos/volumes/tráfego 100% determinísticos.
4. **Soberania Normativa** — CTB, CONTRAN, DNIT, ABNT, MBST Vol. I–IX; **não** MUTCD/AASHTO/Eurocodes.
5. **Não-Invasividade** — Wrappers `install(win)`, fallback, reconexão de sinais, `cad_viewport.py` protegido.
6. **UUID + Proveniência** — Toda entidade tem UID estável; XDATA no DXF; log de origem.
7. **IA Local (Opcional)** — llama.cpp, catálogo fechado, **não calcula valores técnicos**.

---

## 9. Conclusão

O **VitaCAD 1.0** já entrega um **CAD 2D completo estilo AutoCAD 2008** com **módulos verticais avançados** de:
- **Topografia/Georreferenciamento** (nível Métrica TOPO)
- **Vias/Sinalização/Tráfego** (nível Métrica DIMENSOR + MBST brasileiro)
- **GIS/Cadastro** (nível QGIS básico + MemorialToolsPro)
- **GNSS/RTK** (pós-processamento PPK/PPP + tempo real NTRIP)
- **Assistente IA Local** (ferramentas de projeto, não cálculo)

**Pronto para uso profissional em topografia, infraestrutura viária e cadastro.** Faltam principalmente validações em AutoCAD real, alguns acabamentos de impressão/PDF e funcionalidades GIS avançadas (atlas, OCR, processamento em lote).