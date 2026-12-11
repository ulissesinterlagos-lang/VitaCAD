# Pendências do VitaCAD (atualizado em 10/12/2026, noite — sessão de estabilização + Bloco 4 + CPOINT fix + DIMSTYLE import)

## 0. Confirmações curtas (sem código novo)
- `python -m pytest tests -q -rs`: **1487 aprovados, 2 pulados, 0 falhas** (esperado: só 2 pulados do IBGE/width_guard).
- Abrir no AutoCAD uma via gerada com `VIA GERAR NOME=AV1 SECAO=COLETORA4F HATCH=ON` + `VIA SINAL AV1` (rodar `DXFCHECK` antes) e relatar. O erro "expected group code 98" do HATCH solido foi corrigido em `core/dxf_hatch2.py` **e** nos writers `core/dxf_native.py` / `core/dxf2000.py` (removido o grupo 47 antes do 98 em HATCH edge-based; ordem corrigida para `92=1, 93=n, 72=1` antes de cada aresta). O erro "Error in DIMSTYLE Table" foi corrigido em `core/dxf_native.py` (grupos 170-176 com strings "_CLOSED" removidos da tabela; terminadores mantidos apenas em XDATA).
- `VIAEIXO`: corrigido o handler de `point_clicked` (usava SignalInstance em vez do slot `cm.on_point`). Confirmar que ENTER finaliza o comando e Esc cancela sem traceback.
- Reabrir no VitaCAD os DXF R12/2000/nativo com rótulos de CogoPoints e confirmar que **não duplicam**.
- Relatar `VIA JANELA` (janela de vias) e a janela de quantitativos de vias (comando `VIAQUANT`).

## 1. Bloco IV — Vias e Sinalização
**CONCLUÍDO** — todas as etapas (IV-A a IV-G) entregues e aplicadas.
- IV-A: Via paramétrica (`VIA GERAR` etc.) — aplicado, `VIA GERAR` funciona no app do usuário (hachura só com `HATCH=ON`)
- IV-B: Desenho ponto a ponto com fantasma e grips (`VIAEIXO`/`VIA EIXO`) — aplicado; correção de `point_clicked` nesta sessão
- IV-C: Marcas longitudinais/transversais/canalização/estacionamento/setas `VIA SINAL` + `VIA SINAL DIAG/REFRESH` — aplicado, completo (todas as marcas MBST Vol. IV)
- IV-D: Biblioteca de placas (MBST Vol. I–III e VIII) + `VIA PLACA` — aplicado
- IV-E: Quantitativos por via + orçamento (`model/via_quant.py`, `ui/via_quant_ui.py`) — aplicado
- IV-F: Interseções, swept path, semáforo, DVP/DVU, LOS — **aplicado (09/12)** — `model/trafego.py` reescrito, `core/trafego_cmd.py`, `core/trafego_diag.py`, 69 testes
- IV-G: Persistência da via no DXF/GPKG (UID, sidecar, reaplicação automática `VIA SINAL`) — **aplicado (09/12)** — `model/via_persist.py`, `core/via_sinal_persist.py`, hook `after_import`

## 2. Blocos seguintes
- **Bloco V:** **CONCLUÍDO (09/12)** — integração `assistente_cad_suite` (9 tools, 28 blocos, DSL renderer, decision_log, 35 testes)
- **Bloco VI:** **CONCLUÍDO (09/12)** — dicionário de ajuda `AJUDA/HELP` com modo/exemplo para todos os comandos, `AJUDA LACUNAS`, 23 testes de cobertura
- **Bloco VII:** ver `ROTEIRO.md` (fila técnica herdada)

## 3. DXF / AutoCAD
- **Corrigido nesta sessão (10/12):** HATCH solido (group code 98 no AutoCAD): `core/dxf_hatch2.py` não adiciona/mantem o grupo 47 para contorno edge-based (`92=1` + `72=1`), evitando o erro "expected group code 98". Os writers `core/dxf2000.py` e `core/dxf_native.py` agora gravam HATCH edge-based **sem 47 antes do 98** com ordem `92=1, 93=n, 72=1` antes de cada aresta (regra AutoCAD: 75,76,98 abre; com 47 antes do 98 -> "expected group code 98"). Testes `tests/test_dxf_hatch.py` atualizados.
- **Corrigido nesta sessão (10/12):** DIMSTYLE Table no DXF Nativo: `core/dxf_native.py` gravava grupos 170-176 com strings `"_CLOSED"` que o AutoCAD rejeita. Removidos da tabela; terminadores mantidos apenas em XDATA (1000/1001) com nomes legíveis. DXF Nativo gera agora 2199 linhas sem grupos inválidos.
- **Importador DXF R2000 — Terminadores DIMSTYLE (10/12):** `core/dxf2000.py` — parsing tabela DIMSTYLE na seção TABLES, leitura grupos 170-176 + XDATA VitaCAD (`VITACAD_COGO`), mapeia nomes bloco AutoCAD (`CLOSED`, `DOT`, `ARCHTICK`, `OBLIQUE`, `BOX`, `DATUM`, `INTEGRAL`, `NONE`) → terminadores VitaCAD (`closed`, `dot`, `archtick`, `oblique`, `box`, `datum`, `integral`, `none`), cria estilo se não existir.
- Outras entidades no AutoCAD real (DIMENSION, TEXT, INSERT, LWPOLYLINE) em desenhos maiores: tratar caso a caso com a mensagem e a linha, acrescentando regra ao `DXFCHECK` e pós-processador.
- Cosméticos do D3: UF em branco no `HGEOHNOR VALIDAR` (casar a coluna "Unidade da Federação (UF)" pelo início), rótulo de UNDO "Undo: ZOOM", `dxf_native.loads` sem leitura de POINT, altura do rótulo fixa (`DXFPONTOS ALTURA=`; o símbolo do Point Style não vira `PDMODE` sozinho).
- UID só vai no DXF R12 (R2000/nativo não gravam XDATA/UID).

## 4. MMQ — **CONCLUÍDO (09/12)**
3 falhas antigas de `tests/test_mmq.py` **CORRIGIDAS**:
- `test_mmq_simple_square`: line search falhava; causa raiz: unidade do σ do azimute (era graus, agora **segundos** — 3″ = 3/3600°) + Jacobiano do azimute validado (N→E, convenção topográfica).
- `test_mmq_outlier_detection`: outlier não era detectado; causa: peso do azimute mal escalado (era graus, agora **segundos** → peso ~4,7 bi vs 365) + teste de Baarda usava `sigma_post` (inflado pelo outlier), corrigido para **σ a priori** (1/√weight).
- `test_mmq_precision_report`: DOF=0 retornava vazio; corrigido para calcular precisão relativa com **σ a priori** (matriz Qxx via σ a priori).
**Resultado:** 4/4 testes MMQ passando; suíte completa: **1487 aprovados / 2 pulados / 0 falhas**.

## 5. CogoPoints / Point Style
- D1–D3 entregues. Sem confirmação visual relatada de `CPTABLE`, `CPCONV`, `CPOINT`, `CPGROUP`, `CPEDIT` por clique (Fase 1 foi dada como concluída pelo usuário).
- Altitude elipsoidal dos pontos PPK → ortométrica via `HGEOHNOR` (fase 2H, validada; falta integrar ao fluxo PPK/POSIMP).
- **Estilo de ponto no DXF/GPKG:** **CONCLUÍDO (09/12)** — `$PDMODE`/`$PDSIZE` via biblioteca Point Style (mapeamento 14 marcadores → PDMODE AutoCAD).
- **CPOINT bug fix (10/12):** `_next_name()` — `NOME=exato` usa nome exato (auto-numera se conflitar), `PREFIXO=prefixo` usa prefixo com auto-numeração (comportamento anterior), help/prompt atualizados.

## 6. GNSS (dados brutos — a cargo do usuário, com equipamento)
- Rover F9P por Bluetooth a 38400 bps perde ≈ 76 % das épocas a 5 Hz: gravar a 1 Hz, desligar GLONASS/BeiDou no rover, usar nav externo; neste par rover/base, GLONASS reduz a fixação (`sys=GE`).
- **2G-2b PPP produtos precisos (IBGE): CONCLUÍDO (09/12)** — template `GNSS/f9p_ppp_ibge.conf`
- **2G-3 Importação .pos → pontos: CONCLUÍDO (09/12)** — comando `RTK POSIMP`, 12 testes
- **2G-4 RTK tempo real (NTRIP): CONCLUÍDO (09/12)** — `core/rtk_ntrip.py`, cliente NTRIP + streaming, `RTK TEMPOREAL`, 11 testes (fix: 8 bugs em `_make_request`, `connect`, `_send_gga` duplicado, `_gga_interval`/`buffer_size`, `_parse_rtcm_buffer`, MSMTYPES duplicatas, `_reconnect` ausente)

## 7. Herdadas sem confirmação de aplicação
- `polish_1d`, `gpkg_blocks`, `rtk_2g1` (convbin); 1E (importação genérica do GeoPackage: pontos do QGIS com nome, cota e sigmas).
- Do handoff antigo: erro ao exportar memorial em PDF (`QTextDocument.print`), imagens de satélite de fundo com datums, prompt inicial para os modelos GGUF.

## 8. Fase 0 — Estabilização repositório (10/12) — **CONCLUÍDO**
- `.gitignore` completo (scripts de patch, backups, logs, zips, gpkgs de teste, modelos GGUF)
- `archive/` com 161 artefatos históricos (`patches/`, `zips/`, `logs/`, `baks/`, `old_docs/`, `gpkg_test/`, `_backup_entrega_123/`)
- `requirements.txt` (mínimo) + `requirements-optional.txt` + `requirements-gis.txt` + `requirements-assistant.txt` + `requirements-dev.txt` + `requirements-all.txt`
- `DIAG SISTEMA` — diagnóstico de 75 módulos (7 core + 68 opcionais), comando `DIAG SISTEMA [VERBOSE]`
- `tools/healthcheck.py` — verifica Python, imports (75 módulos), pytest, ruff, git status; modos `--quick`, `--ci`
- `README.md` conciso + `docs/INDICE.md` navegável
- `condensar_vitacad.py --compat --zip` regenera `VitaCAD_ref/`

## 9. Bloco 4 — Comandos 2D edição estilo AutoCAD (10/12) — **CONCLUÍDO**
| Comando | Módulo | Funcionalidade |
|---|---|---|
| `BREAK` / `BR` | `core/break_cmd.py` | Quebra entidade em 1 ou 2 pontos (line, arc, circle, polyline) |
| `CHAMFER` / `CHA` | `core/chamfer_cmd.py` | Chanfro entre linhas/polilinhas (dist=0 = junta no canto) |
| `ARRAY` / `AR` | `core/array_cmd.py` | Array retangular, polar, caminho |
| `LENGTHEN` / `LEN` | `core/lengthen_cmd.py` | Alongar/encurtar (Delta, Percent, Total, Dynamic) |
| `DIVIDE` / `DIV` | `core/divide_cmd.py` | Divide em N segmentos iguais (pontos ou blocos) |
| `MEASURE` / `MEA` | `core/divide_cmd.py` | Marcas a cada distância L |
| `POLYGON` / `POL` | `core/polygon_cmd.py` | Polígono regular (Centro/Aresta, Inscrito/Circunscrito) |
| `JOIN` / `J` | `core/join_cmd.py` | Junta linhas/arcos/polinhas colineares/contíguas |

Todos com `_ops.py` puro + `_cmd.py` sessão completa, fantasma via `preview_shapes`, `pick_only`, `current_layer` fix.

## 10. CPOINT bug fix (10/12) — **CONCLUÍDO**
- `_next_name()` corrigido: `NOME=exato` usa nome exato sem auto-numeração (se conflitar, auto-numera o próprio nome); `PREFIXO=prefixo` usa prefixo com auto-numeração (comportamento anterior).
- Help e prompt do comando atualizados.

## 11. Importador DXF R2000 — Terminadores DIMSTYLE (10/12) — **CONCLUÍDO**
- Parsing da tabela DIMSTYLE na seção TABLES do DXF R2000
- Leitura de terminadores padrão DXF (grupos 170-176)
- Leitura de XDATA VitaCAD (APPID `VITACAD_COGO` + 1000=`arrow_xxx=valor`)
- Mapeia nomes de bloco AutoCAD (`CLOSED`, `DOT`, `ARCHTICK`, `OBLIQUE`, `BOX`, `DATUM`, `INTEGRAL`, `NONE` e variantes `_CLOSED`, etc.) → terminadores VitaCAD
- Cria estilo no modelo se não existir

## 12. Concluído desde 05/12 (para não reabrir)
Blocos I, II e III; série DXF/AutoCAD (incluindo correção do HATCH solido group code 98 em `dxf_hatch2`); D3/hgeoHNOR; limpeza da suíte (1257 aprovados / 1 pulado IBGE / 1 falha MMQ no ambiente do agente); **Bloco IV: IV-A, IV-B, IV-C completa, IV-D, IV-E, IV-F**; `LIST`, `DRAWORDER`/`HATCHTOBACK`/`TEXTTOFRONT`/`SELFILTER`; fases 1, 2 e 6.
**Concluído em 09/12:** Bloco IV-G, Bloco V, Bloco VI, MMQ, 2G-2b, 2G-3, 2G-4, DXF R2000 cota + terminadores, exportação DIMSTYLE customizados, QFont, Modo Projeto, Point Style no DXF, Importação DIMSTYLE.
**Correções de 09/12 (esta sessão):** DIMSTYLE Table no DXF Nativo, HATCH edge-based ordem dos grupos, VIAEIXO point_clicked, preview_ui _xy, decision_log hooks, testes atualizados.
**Correções de 10/12 (esta sessão):** Fase 0 estabilização, Bloco 4 comandos 2D, CPOINT bug fix, DIMSTYLE import R2000.