# Roteiro VitaCAD (fila de pendências e decisões) — atualizado em 09/12/2026 (noite)

## Entregue
1C GeoPackage; 1D ponte DXF↔GPKG; blocos como pontos; 1E camadas genéricas e atributos de pontos; 2G-1 RTKLIB (configuração, conversão); 2G-2 PPK/PPP + RESUMO/POSSTATS/MODELOS/CONF; **2G-2b PPP produtos precisos (IBGE)**; **2H hgeoHNOR (D3)**; CogoPoints D1–D3; Point Style; blocos 1 e 2 (alias AutoCAD, QSAVE, AREA, FILLET); edição 2D (BREAK, CHAMFER, ARRAY, LENGTHEN, DIVIDE/MEASURE, POLYGON, JOIN); compatibilidade DXF com o AutoCAD real (R12, R2000, nativo — **HATCH group code 98 corrigido em 09/12 em `dxf_hatch2`; grupo 47 removido de edge-based em `dxf_native`/`dxf2000`; ordem dos grupos corrigida para `92=1, 93=n, 72=1` antes de cada aresta; DIMSTYLE 170-176 removidos da tabela DXF Nativo (valores "_CLOSED" rejeitados pelo AutoCAD); nomes de terminadores mantidos apenas em XDATA**); `LIST`, `DRAWORDER`/`HATCHTOBACK`/`TEXTTOFRONT`/`SELFILTER`; **Bloco IV completo: IV-A (vias), IV-B (VIAEIXO/VIA EIXO, correção de `point_clicked` nesta sessão), IV-C completa (todas as marcas horizontais MBST Vol. IV), IV-D (biblioteca de placas MBST Vol. I–III e VIII com VIA PLACA), IV-E (quantitativos), IV-F (interseções, swept path, semáforo, DVP/DVU, LOS — `model/trafego.py` reescrito), IV-G (persistência DXF/GPKG: UID, sidecar, reaplicação automática `VIA SINAL`)**; **Bloco V completo: integração `assistente_cad_suite` (9 tools, 28 blocos nativos, DSL renderer, decision_log, 35 testes)**; **Bloco VI completo: dicionário de ajuda `AJUDA/HELP` com modo/exemplo para todos os comandos, `AJUDA LACUNAS`, 23 testes de cobertura**; limpeza da suíte de testes; **MMQ (4/4 testes passando — 3 falhas corrigidas em 09/12)**; **2G-3 Importação .pos → pontos (RTK POSIMP, 12 testes)**; **2G-4 RTK tempo real (NTRIP client + streaming, 11 testes)**; **DXF R2000 com cota pelo estilo + terminadores DAN/DCO/DBA/DOR**; **Exportação de todos os DIMSTYLE customizados no DXF**; **Correção aviso QFont**; **Modo de Projeto DXF/GIS/Híbrido**; **Estilos de Ponto no DXF/GPKG ($PDMODE/$PDSIZE via biblioteca)**; **Importação de múltiplos DIMSTYLE do DXF**; **RTK TEMPOREAL `setup()` prioriza `self.cfg` → `opts` → `T.load_config()` (correção de teste)**.

## Fila (nesta ordem; cada bloco só com autorização "siga com o bloco X")
1. **Confirmações sem código** (ver `PENDENCIAS_VitaCAD.md`, seção 0) e higiene dos documentos/`AGENTS.md`.
2. **Itens de prioridade média/baixa:**
   - DXF R2000 — validação completa no AutoCAD real (alta)
   - Importador DXF — leitura terminadores DIMSTYLE (grupos 170-178: DAN/DCO/DBA/DOR) (média)
   - Importador DXF — leitura múltiplos DIMSTYLE no R2000 (`dxf2000.py`) (média)
   - Cosméticos D3: UF em branco no `HGEOHNOR VALIDAR` (baixa)
   - Estilos de ponto — exportação completa para GPKG (baixa)
   - Estilos de ponto — importação no DXF/GPKG (baixa)
   - Exportação memorial PDF (`QTextDocument.print`) (baixa)
   - `polish_1d`, `gpkg_blocks`, `rtk_2g1` (baixa)