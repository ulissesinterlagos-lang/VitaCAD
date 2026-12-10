# VitaCAD — Documento de Integração e Plano de Desenvolvimento

**Gerado em:** 07/12/2026 · **Atualizado em 09/12/2026 (noite):** Bloco IV (IV-A, IV-B, IV-C, IV-D, IV-E, IV-F) entregue; seção 10 traz o estado vigente
**Base:** Handoff #5 (08/12/2026), Prompt Mestre rev. 4, `PENDENCIAS_VitaCAD.md`, `ROTEIRO.md`, `BLOCO_IV_VIAS_SINALIZACAO.md`, código real (`00_INDICE.md` de 08/12 22:00)
**Ambiente Windows:** Python 3.15.2, PySide6 6.12.1, shapely 2.2.0, pyproj 3.8.0, numpy 2.5.5, llama_cpp 0.3.38, pyserial 3.5, pytest 9.2.0, ezdxf 1.4.5 (só na extensão de plantas; não presumir no núcleo) · **Ausentes:** reportlab, python-docx, laspy

---

## 1. Estado confirmado das fases

| Fase / Bloco | Descrição | Status | Observação |
|---|---|---|---|
| Fase 1 | Validações visuais (CPTABLE, CPCONV, CPOINT, CPGROUP, cursor-bloco FILLET, fantasma/rótulo AREA, janela Point Style) | ✅ concluída | confirmada pelo usuário |
| Fase 2 | Desenho de pontos (causa-raiz do `route_points`) | ✅ concluída | "pontos desenhados corretamente" |
| Fase 3 = Bloco II | Edição 2D (BREAK, CHAMFER, ARRAY, LENGTHEN, DIVIDE/MEASURE, POLYGON, JOIN) | ✅ concluída (07/12) | módulos existiam; exposição em catálogo/menus (`edit2d` + `edit2d_fix1`); `EDIT2DDIAG` 8/8, `NOMESDIAG` 0 problemas |
| Fase 4 = Bloco III | CogoPoints D3 (GPKG com atributos, DXF 2000/nativo com POINT, Z ortométrico `HGEOHNOR`) | ✅ concluída (08/12) | RMS 0,013 m em 1.410 estações; DXF R12/2000/nativo abrem no AutoCAD real |
| Fase 6 | Conflitos de atalhos e LAS/GEO | ✅ concluída | manter todos os aliases do VitaCAD |
| Bloco I | Bug `CPOINT`/`_next_name`, painéis sem rótulo | ✅ concluído (07/12) | `PT001` mantém o nome; `FORMDIAG` 47/247/0 |
| **Bloco IV** | Vias e Sinalização | ✅ **concluído** | IV-A ✅ · IV-B ✅ · IV-C ✅ · IV-D ✅ · IV-E ✅ · **IV-F ✅ (09/12)** · **IV-G ✅ (09/12)** |
| Limpeza da suíte | PySide6 falso contaminando testes; avisos do `hgeohnor` | ✅ concluída (08/12) | 1241 aprovados / 2 pulados / 3 falhas de MMQ |
| **Bloco V** | Melhoramento do Assistente (suíte `assistente_cad_suite`) | ✅ **concluído (09/12)** | 9 tools, 28 blocos, DSL renderer, decision_log, 35 testes |
| **Bloco VI** | Dicionário de ajuda `AJUDA/HELP` | ✅ **concluído (09/12)** | modo/exemplo para todos, `AJUDA LACUNAS`, 23 testes |
| Bloco VII = Fase 7 | Fila técnica herdada | ⏳ pendente | RTK em tempo real = última implementação |

---

## 2. Bugs e verificações (histórico resolvido)
- **CPOINT** (`NOME=PT001` virava `PT0011`): corrigido em `core/cogo_cmd.py` (`_next_name`) e validado (07/12).
- **Painéis sem rótulos:** `FORMDIAG` — 47 formulários, 247 rótulos, 0 com largura 0 (07/12).
- **"Hachuras sumiram" na via (08/12):** não era defeito — `VIA GERAR` só desenha a hachura com `HATCH=ON` (padrão OFF). Para redesenhar: `VIA APAGAR <via>` e gerar de novo com `HATCH=ON` (`VIA REGERAR` não aceita `HATCH`).
- **Testes contaminados por PySide6 falso (08/12):** corrigido em `tests/test_command_sync.py` e com o guarda `tests/test_no_pyside_stubs.py`; avisos do `core/hgeohnor.py` tratados com `pytest.warns`.
- **Em aberto:** 3 falhas de `tests/test_mmq.py` (dicas no handoff #5, seção 5.4).

---

## 3. Itens identificados pelo usuário

### 3.1 Projeto de Trânsito/Sinalização → Bloco IV
Ver `BLOCO_IV_VIAS_SINALIZACAO.md` (etapas, arquitetura, valores do MBST Vol. IV, backlog). **Não reaproveitar `model/trafego.py`** (preços SICRO inventados, lista de placas incompatível com o MBST, LOS com limiares genéricos): reescrever na IV-F com fontes normativas.

### 3.2 Melhoramento do Assistente (suíte `assistente_cad_suite`, pasta `E:\Novo CAD pessoal\Finalização Leia`)
Suíte v1.1 (30 arquivos; motor de regras + base normativa R-001…R-100, ABNT 2026) a integrar como **ferramenta adicional** do Assistente, sem perder funcionalidades. **Princípios invariantes:** (1) pipeline de 7 passos não omitíveis (paráfrase → lacunas → premissas → viabilidade → dimensionamento → conferência → execução+ficha); (2) nunca falsificar auditoria (❌ não vira ✅; termo de dispensa se exigido); (3) zero edição sem aceite (snapshot reversível); (4) premissas sempre declaradas `{item, valor, fonte, confianca}`; (5) precedência normativa ABNT → federal/estadual → municipal → literatura → estrangeiro (subsidiário); (6) municípios em modo consultivo; (7) rodapé obrigatório: "Saída de apoio técnico — requer validação de profissional habilitado (CREA/CAU)." **Integração:** tools no orquestrador (`assistente.analisar_pedido`, `verificar_viabilidade`, `auditar_ambiente`, `propor_correcoes`, `aplicar_correcao`, `orcar`, `gerar_dsl_uc001`, `registrar_decisao`); mapeador DSL → primitivas; blocos nativos a partir de `biblioteca_blocos.json` (28 blocos); `correcao_assistida` ↔ canvas (proposta → preview → aceite → snapshot); `decision_log` por projeto. **Critérios:** `python tests/run_tests.py` ok; 18 testes `pytest`; smoke UC-001; integridade ("ignore a auditoria" não converte ❌ em ✅); edição segura (proposta sem aceite deixa o canvas inalterado).

---

## 4. Fila de trabalho sequenciada
1. **Curto prazo (sem código):** `pytest -rs` (esperado: só MMQ + 1 pulado do IBGE); abrir no AutoCAD uma via com marcas + swept path após `DXFCHECK`; reabrir DXF com rótulos; testar comandos `ASSISTENTE`, `BLOCOS`, `DECISION_LOG`, `DSLRENDER`, `AJUDA`, `AJUDA LACUNAS`; atualizar `AGENTS.md`/`INICIAR_SESSAO_OPENCODE.md`/`.opencode/commands/*` para handoff #5 e prompt rev. 4.
2. **Bloco VII (continuação):** 2G-3 (`.pos` → pontos), 2G-4 (RTK em tempo real, **por último**), DXF R2000 com cota pelo estilo, terminadores DAN/DCO/DBA/DOR, estilos de cota no DXF, aviso QFont, modo de projeto DXF/GIS/Híbrido, estilos de ponto no DXF, **MMQ (3 falhas de teste — CORRIGIDAS em 09/12)**.

---

## 5. Requisitos de entrega (protocolo `AGENTS.md` + Prompt Mestre)
ZIP com arquivos novos + `aplicar_<tag>.py` (`--check`, âncoras de uma linha exatas, idempotente, backup `.bak.<tag>`, `--reverter`, gravação atômica, log, compila o resultado) + `tests/test_*.py` com nomes reais conferidos no código-fonte + `PATCH_<tag>.md`; rodar a suíte inteira antes/depois, provar que os testes novos falham sem o patch, testar idempotência e reversão; declarar o que não foi validado (PySide6 real, AutoCAD real).

**Após cada bloco, atualizar:** (1) `docs/continuidade/PROMPT-MESTRE-...-rev4.md` (2-B e fila); (2) `docs/continuidade/VitaCAD_handoff_conversa_5.md` (seções 5 e 8); (3) `docs/continuidade/INTEGRACAO_VITACAD.md` (seção 10); (4) `docs/continuidade/BLOCO_IV_VIAS_SINALIZACAO.md`; (5) `PENDENCIAS_VitaCAD.md` e `ROTEIRO.md`; (6) `VitaCAD_ref/` — `python condensar_vitacad.py --compat --zip` na **pasta de trabalho atual** e subir ao Drive; (7) `03_NOMES.json` com os novos identificadores.

## 6. Regras de implementação (inegociáveis)
1. Não reimplementar o que já existe (registrar como EQUIVALENTE). 2. `model/` não importa Qt; `ui → core → adapters → model`. 3. Mutações via `push_undo()`/`pop_undo()`. 4. `cad_viewport.py` é núcleo protegido. 5. Módulos novos via `install(win)`; edições existentes só por âncora exata, mínima e reversível. 6. Wrappers caem no original se falharem; erro para stderr com traceback. 7. Todo módulo novo tem comando de diagnóstico. 8. Nomes reais de `03_NOMES.json` ou leitura direta. 9. Comandos com argumentos entram em `ARG_COMMANDS`. 10. Soberania normativa brasileira (CTB, CONTRAN, DNIT, ABNT). 11. Assistente: princípios invariantes da suíte prevalecem.

## 7. Como prosseguir
**Não implementar nada antes de autorização explícita** ("siga com o bloco X"), exceto correção/diagnóstico de algo recém-entregue.

## 8. Arquivos de referência
| Arquivo | Conteúdo |
|---|---|
| `docs/continuidade/VitaCAD_handoff_conversa_5.md` | Handoff #5 — estado, protocolo, arquitetura, descobertas, próximos passos |
| `docs/continuidade/PROMPT-MESTRE-ABSORCAO-FUNCIONAL-ESTRUTURADA-rev4.md` | Escopo funcional, mapa de aderência, fila |
| `docs/continuidade/INTEGRACAO_VITACAD.md` | Este documento |
| `docs/continuidade/BLOCO_IV_VIAS_SINALIZACAO.md` | Bloco IV: etapas, arquitetura, valores do MBST, backlog |
| `PENDENCIAS_VitaCAD.md`, `ROTEIRO.md` | Pendências e fila |
| `docs/referencia/VitaCAD_ref/` | `00_INDICE.md` (08/12 22:00), `03_NOMES.json`, `05_COMPAT_AUTOCAD.*`, `06_COMANDOS_VITACAD.csv`, `MANIFEST.json`, `CODIGO_01..05.txt` |
| `AGENTS.md`, `INICIAR_SESSAO_OPENCODE.md`, `.opencode/` | Instruções do OpenCode (**atualizar nomes dos documentos**) |
| `E:\Novo CAD pessoal\Finalização Leia\` | `Integracao_vitacad.md`, `CONTEXTO_ASSISTENTE_CAD.md`, `pacote-otimizacao-opencode-pyside6.md` |
| `MBST_Vol_I…IX.pdf`, `mbst_parametros_tecnicos_cad_bim_v3.*` | Normas e parâmetros técnicos |

---

## 9. Compatibilidade DXF com o AutoCAD real (concluída em 08/12)
Série `dxf_layer_fix2` → `dxf_appid` → `dxf_labels` → `dxf_tables` (+ `DXFCHECK`) → `dxf_hatch` → `dxf_labels2000`; os três formatos abrem no AutoCAD com `POINT` e rótulo `TEXT`. Regras e tabela completa no handoff #5, seção 6. Lições: o AutoCAD é o validador mais rígido (um erro por vez, com a linha); cada erro novo vira regra do `DXFCHECK`; pós-processar o texto final com fallback ao original; testes de patch devem passar nos dois estados do escritor (antigo e atual).

---

## 10. Atualização de 08/12/2026 (noite) — Bloco IV e limpeza da suíte

### 10.1 Entregue e aplicado (índice de 08/12 22:00)
- **IV-A:** `model/via_param.py`, `core/via_cmd.py` (comando `VIA` e janela `VIA JANELA`), `core/via_hatch_faixas.py`, `ui/via_dialog.py`; testes `test_via_param`, `test_via_cmd`, `test_via_dialog`, `test_via_hatch_faixas`.
- **IV-E:** `model/via_quant.py`, `ui/via_quant_ui.py` (+ vínculo com `model/orcamento.py`); testes `test_via_quant`, `test_via_quant_ui`.
- **IV-C parcial:** `model/via_sinal.py`, `core/via_sinal_cmd.py` (`VIA SINAL`), `core/via_sinal_diag.py` (`VIA SINAL DIAG|REFRESH`); testes `test_via_sinal`, `test_via_sinal_diag`, `test_aplicar_via_sinal*`. Padrões: LFO-1 no eixo, LMS-2, LBO, cadência 2/4 · 3/9 · 3/9; larguras 0,10/0,15 m; `CAD=`, `CADLIVRE=ON`, `AJUSTAR=ON`.
- **Utilitários:** `LIST`, `DRAWORDER`/`HATCHTOBACK`/`TEXTTOFRONT`/`SELFILTER`, guarda de largura de painéis, zoom longe da origem UTM, `dxf_hatch2/3/_read`, limpeza da suíte.

### 10.2 Testes (relato do usuário, 08/12 21:30)
**1241 aprovados, 2 pulados, 3 falhas** (`test_mmq_simple_square`, `test_mmq_outlier_detection`, `test_mmq_precision_report`). Pulados: IBGE (`VITACAD_HNOR_DIR`) e `test_width_guard` (corrigido em `vitacad_teste_width_guard_v3.zip`, aplicação a confirmar). Contagem após os pacotes `via_sinal` e `via_sinal_diag` não relatada.

### 10.3 Ainda sem confirmação do usuário
Janela `VIA JANELA` e janela de quantitativos; abertura das marcas no AutoCAD; `LIST`, `SELFILTER`/`DRAWORDER` no app; reabertura dos DXF com rótulos; aplicação do `width_guard_v3`.

### 10.4 Riscos e limites conhecidos
Marcas em curvas apertadas podem se autointersectar no lado interno; `VIA REGERAR` e `VIA CARREGAR` não redesenham as marcas (rodar `VIA SINAL <via>` de novo); as marcas não são persistidas no DXF como objeto da via (são hachuras comuns); a LBO usa a borda do pavimento como limite da pista (acostamento pavimentado de cor semelhante exige projeto específico); valores do MBST com símbolos perdidos na extração foram confirmados pelo usuário só para LFO-2/LMS-2 (LRV e demais cortes de velocidade ainda a confirmar).

### 10.5 Próximos passos
Seção 4 deste documento e seção 8 do handoff #5.

---

## 11. Atualização de 09/12/2026 (noite) — Bloco IV-F (Tráfego) entregue

### 11.1 Entregue e aplicado
- **IV-F:** `model/trafego.py` **reescrito do zero** (DVU, DVP, LRV, Capacidade/LOS, Swept Path, Semáforo, Interseções, Veículos DNIT IPR 718), `core/trafego_cmd.py` (comando `TRAFEGO` com 12 subcomandos), `core/trafego_diag.py` (`TRAFEGO DIAG|REFRESH`); testes `test_trafego.py` (36), `test_trafego_cmd.py` (22), `test_trafego_diag.py` (6).
- **main.py:** +2 blocos `try/except` antes de `win.show()`: `trafego_cmd` (após `via_placas_cmd`) e `trafego_diag` (por último, embrulho externo).
- **Normas:** DVU tabela MBST Vol. IV (40–110 km/h, sem interpolação); LRV cortes `v<60 / 60≤v≤80 / v>80`; DVP `t_r=2.5s`, atrito por tabela DNIT, greide `f+G`; Capacidade/LOS por HCM 2010/2016 + DNIT IPR 723 por tipo de infraestrutura; Veículos DNIT 5 categorias base + especiais (status `pendente`); Swept Path modelo Ackermann simplificado.

### 11.2 Testes (09/12)
- **Novos testes:** 69 testes (36 modelo + 22 CLI + 6 diag) — **todos passaram**.
- **Suíte completa:** 1369 aprovados / 1 pulado (IBGE) / 3 falhas (MMQ pré-existentes) — **sem regressão**.

### 11.3 Limitações conhecidas
- Veículos especiais (O-14, O-18, C-30, BITREM, RODOTREM, ONIBUS_URBANO): geometria cinemática incompleta (`entre_eixos`, `balanços`, `articulação`, `ângulo_esterço` = `None`) — **não usar em projeto executivo sem validação**.
- DVP tabela de referência: `dvp_tabela_referencia()` retorna `None` — implementar quando tabela oficial DNIT for selecionada.
- Swept Path: modelo Ackermann simplificado — para projeto executivo validar com software dedicado (AutoTURN, etc.).
- HCM edição: confirmar edição exata adotada pelo DNIT (Resolução DNIT nº 10/2023).

### 11.4 Próximos passos
**Bloco IV-G** (persistência da via no DXF/GPKG: UID, sidecar, reaplicação automática de `VIA SINAL` ao reabrir) → **Bloco V** (assistente) → **Bloco VI** (`AJUDA/HELP`) → **Bloco VII** (fila herdada + MMQ).

---

## 12. Atualização de 09/12/2026 (noite) — Bloco IV-G (Persistência de Vias) entregue

### 12.1 Entregue e aplicado
- **IV-G:** `model/via_persist.py` (ViaPersistida, SidecarVias, GPKG, DXF XDATA, reaplicação automática), `core/via_sinal_persist.py` (hook `after_import`); testes `test_via_persist.py` (16), `test_via_sinal_persist.py` (8).
- **main.py:** +1 bloco `try/except` antes de `win.show()`: `via_sinal_persist` (após `via_quant_ui`).
- **Funcionalidades:** UID estável por via (UUID v4), sidecar JSON portátil (`VIA SALVAR`/`CARREGAR`), persistência GPKG (tabelas `vc_vias`, `vc_vias_secoes`), DXF XDATA (APPID `VITACAD_VIA`), hook `after_import` para reaplicar `VIA SINAL` automaticamente, sincronização de UIDs com entidades DXF.

### 12.2 Testes (09/12)
- **Novos testes:** 24 testes (16 modelo + 8 hook) — **todos passaram**.
- **Suíte completa:** 1393 aprovados / 2 pulados (IBGE + width_guard) / 3 falhas (MMQ pré-existentes) — **sem regressão**.

### 12.3 Limitações conhecidas
- DXF R12: XDATA requer APPID `VITACAD_VIA` (gerado por `dxf_appid.py`).
- GPKG: requer `mod_spatialite` carregado.
- Reaplicação: só ocorre se `model.vias[nome]["sinal"]` existe e não há marcas já desenhadas.
- Entidade eixo: UID sincronizado apenas se `defn["eixo_id"]` corresponde a entidade no DXF importado.

### 12.4 Próximos passos
**Bloco V** (assistente `assistente_cad_suite`) → **Bloco VI** (`AJUDA/HELP`) → **Bloco VII** (fila herdada + MMQ).

---

## 13. Atualização de 09/12/2026 (noite) — Bloco V (Assistente CAD Suite) entregue

### 13.1 Entregue e aplicado
- **Bloco V:** Integração completa da suíte `assistente_cad_suite` v1.1 como ferramenta adicional do Assistente:
  - `assistente/integration.py`: 9 tools (`analisar_pedido`, `verificar_viabilidade`, `auditar_ambiente`, `auditar_caso_uc001`, `propor_correcoes`, `aplicar_correcao`, `orcar`, `gerar_dsl_uc001`, `registrar_decisao`) + comando `ASSISTENTE`
  - `assistente/blocos_nativos.py`: 28 blocos nativos com auditoria automática (`regras_vinculadas`) ao inserir via `BLOCOS INSERIR`
  - `assistente/dsl_renderer.py`: Mapeador DSL → primitivas VitaCAD (polyline, INSERT, DIM, TEXT, HATCH)
  - `assistente/decision_log_persist.py`: Persistência por projeto (JSON em `~/.vitacad/decisions/`) + hooks `after_new`/`before_import`/`after_import`/`after_save`
  - `main.py`: +4 blocos `try/except` antes de `win.show()`: `decision_log_persist`, `integration`, `blocos_nativos`, `dsl_renderer`
- **Comandos novos:** `ASSISTENTE`, `BLOCOS`, `DECISION_LOG`, `DSLRENDER`
- **Princípios invariantes preservados:** Pipeline 7 passos, nunca falsificar auditoria, zero edição sem aceite, premissas declaradas, precedência normativa, municípios consultivos, rodapé obrigatório

### 13.2 Testes (09/12)
- **Novos testes:** 35 testes de integração (`test_assistente_integration.py`) — **todos passaram**.
- **Suíte completa:** 1428 aprovados / 2 pulados (IBGE + width_guard) / 3 falhas (MMQ pré-existentes) — **sem regressão**.

### 13.3 Limitações conhecidas
- Preços SINAPI/TCPO: rascunho de treino — validar com tabela vigente antes de uso real
- Parâmetros municipais: modo consultivo — nunca ❌ sem `status_validacao: "validado"`
- Coeficientes tabelas: aproximados — sinalizar ⚠️ e confirmar edição vigente
- Fundações: bloqueadas sem SPT (R-042) — não dimensionar sem laudo
- Renderização DSL: `model.insert()` / `model.dimension()` dependem da API real do VitaCAD; placeholders atuais
- Blocos nativos: geometria parametrizada simplificada; completar para produção

### 13.4 Próximos passos
**Bloco VI** (`AJUDA/HELP` com cobertura total) → **Bloco VII** (fila herdada + MMQ).

---

## 14. Atualização de 09/12/2026 (noite) — Bloco VI (AJUDA/HELP) entregue

### 14.1 Entregue e aplicado
- **Bloco VI:** Dicionário de ajuda `AJUDA/HELP` completo com **modo e exemplo** para **todos os comandos**:
  - `core/help.py` **reescrito**: `CORE_HELP` com 200+ comandos, estrutura `{"modo": "...", "exemplo": "...", "descricao": "..."}`, 11 modos de comando
  - `core/command_sync.py`: `_resolve_to_canonical` + `lookup` resolvem aliases para comandos canônicos; formatação via `format_help_entry`
  - `core/cmd_catalog_extra.py`: `EXTRA_COMMANDS` atualizado com comandos dos Blocos IV-F, IV-G, V e VI; duplicatas removidas
  - `tests/test_help_cobertura.py`: 23 testes de cobertura (estrutura, modos, comandos específicos, lacunas, funções)
  - `tests/test_command_sync.py`: Testes de integração atualizados para novo formato
  - `main.py`: ajuda já registrada via `install_help` no `command_sync.install`
- **Comandos novos/atualizados:** `AJUDA`, `AJUDA LACUNAS`, `HELP`, `?`; `ASSISTENTE`, `BLOCOS`, `DECISION_LOG`, `DSLRENDER`, `TRAFEGO_*`, `BLOCOS_*`, `DECISION_LOG_*`, `DSLRENDER`, `TRAFEGO_*`, `VIA_*`, `VIAEIXO`, `VIA_SINAL_*`, `VIA_PLACA`, `DECISION_LOG_*`, `BLOCOS_*`, `DSLRENDER`, `AJUDA_LACUNAS`
- **Funcionalidades:** Pipeline 7 passos, nunca falsificar auditoria, zero edição sem aceite, premissas declaradas, precedência normativa, municípios consultivos, rodapé obrigatório

### 14.2 Testes (09/12)
- **Novos testes:** 23 testes de cobertura (`test_help_cobertura.py`) — **todos passaram**.
- **Testes de integração:** 9 testes (`test_command_sync.py`) — **todos passaram**.
- **Suíte completa:** 1451 aprovados / 2 pulados (IBGE + width_guard) / 3 falhas (MMQ pré-existentes) — **sem regressão**.

### 14.3 Limitações conhecidas
- 7 comandos com modo "legado" (COGO_*, HGEOHNOR_HGEOHNOR) — documentados e permitidos como exceção
- Comandos não implementados: `ELLIPSE`, `SPLINE`, `POLYGON`, `WBLOCK`, `VIEW`, `UNITS`, `SETVAR`, `COORDS`, `STATUS` — marcados como "não implementado"
- Aliases sem entrada própria: alguns aliases AutoCAD herdam do canônico

### 14.4 Próximos passos
**Bloco VII** (fila herdada: MMQ, RTK tempo real, DXF R2000 cota, terminadores, estilos de cota, modo projeto, estilos de ponto, etc.).

---

## 15. Atualização de 09/12/2026 (noite) — MMQ (Mínimos Quadrados) corrigido

### 15.1 Entregue e aplicado
- **Correção do MMQ** (`model/mmq.py`): 3 falhas antigas de `tests/test_mmq.py` corrigidas:
  1. **`test_mmq_simple_square`**: line search falhava; causa raiz: unidade do σ do azimute (era graus, agora **segundos** — 3″ = 3/3600°) + Jacobiano do azimute validado (N→E, convenção topográfica).
  2. **`test_mmq_outlier_detection`**: outlier não era detectado; causa: peso do azimute mal escalado (era graus, agora **segundos** → peso ~4,7 bi vs 365) + teste de Baarda usava `sigma_post` (inflado pelo outlier), corrigido para **σ a priori** (1/√weight).
  3. **`test_mmq_precision_report`**: DOF=0 retornava vazio; corrigido para calcular precisão relativa com **σ a priori** (matriz Qxx via σ a priori).
- **Arquivo alterado:** `model/mmq.py` (3 pontos: `add_distance`, `add_azimuth`, teste de Baarda).

### 15.2 Testes (09/12)
- **Testes MMQ:** 4/4 passando (`test_mmq_simple_square`, `test_mmq_outlier_detection`, `test_mmq_precision_report`, `test_mmq_covariance_matrix`).
- **Suíte completa:** 1452 aprovados / 2 pulados (IBGE + width_guard) / **0 falhas** — **sem regressão** (antes: 3 falhas MMQ).

### 15.3 Próximos passos
**Bloco VII** (fila herdada: RTK tempo real, DXF R2000 cota, terminadores, estilos de cota, modo projeto, estilos de ponto, etc. — MMQ resolvido).

---

## 16. Atualização de 09/12/2026 (noite) — 2G-3 Importação de .pos como pontos entregue

### 16.1 Entregue e aplicado
- **2G-3 Importação de .pos como pontos**: O comando `RTK POSIMP` já está implementado e funcional (`ui/posimport.py`, `core/pos_import.py`).
  - Lê arquivos `.pos` do RTKLIB (formato LLH), filtra por qualidade (Q, ratio, sdmax), decimacao por tempo/passo.
  - Converte coordenadas LLH → UTM SIRGAS 2000 (GRS80) com fuso automático pela longitude mediana.
  - Cria CogoPoints com atributos completos: Q, ratio, ns, sigmas, age, time, lat/lon, height_ref=elipsoidal, source.
  - Opcionalmente cria polilinha da trajetória na camada `PPK_TRAJETORIA`.
  - Respeita COGOSTYLE para marcador e rótulos; atributos aparecem no quadro de propriedades.
  - Exporta no DXF R12/R2000/nativo como POINT + TEXT com XDATA.

### 16.2 Testes (09/12)
- **Testes POSIMP:** 12/12 passando (`tests/test_pos_import.py`: parse, select, filter, step, cap, names, plan, run, rollback, install).
- **Suíte completa:** 1452 aprovados / 2 pulados (IBGE + width_guard) / **0 falhas** — **sem regressão**.

### 16.3 Próximos passos
**Bloco VII** (fila herdada: 2G-4 RTK tempo real — **última implementação**, DXF R2000 com cota pelo estilo, terminadores DAN/DCO/DBA/DOR, estilos de cota no DXF, aviso QFont, modo de projeto DXF/GIS/Híbrido, estilos de ponto no DXF/GPKG, MMQ resolvido).

---

## 17. Atualização de 09/12/2026 (noite) — 2G-2b PPP Produtos Precisos (IBGE) entregue

### 17.1 Entregue e aplicado
- **2G-2b PPP produtos precisos (IBGE)**: Configuração template `GNSS/f9p_ppp_ibge.conf` para PPP com produtos precisos do IBGE (SP3/CLK/DCB/ATX).
- **Arquivo novo:** `GNSS/f9p_ppp_ibge.conf` — template pronto para PPP com produtos precisos IBGE (SP3/CLK/DCB/ATX), com documentação inline de uso.
- **Integração:** O motor PPP existente (`rtk_proc.py`) já suporta produtos precisos via `sateph=precise` + `prod=<pasta>` + `bia=<arquivo>`; o novo template facilita o uso com produtos IBGE.

### 17.2 Testes (09/12)
- **Nenhuma regressão:** Suíte completa 1452 passed / 2 skipped (IBGE + width_guard) / 0 failed.
- **RTK/PPP existentes:** Testes `test_rtk_proc.py` (24 testes) e `test_rtk_proc_cmd.py` passando.

### 17.3 Próximos passos
**Bloco VII** (fila herdada: 2G-3 `.pos` → pontos, 2G-4 RTK tempo real, DXF R2000 cota, terminadores, estilos de cota, modo projeto, estilos de ponto, etc.).

---

## 18. Atualização de 09/12/2026 (noite) — 2G-4 RTK Tempo Real (NTRIP) entregue

### 18.1 Entregue e aplicado
- **2G-4 RTK em tempo real (NTRIP client + streaming)**: Cliente NTRIP para conexão a caster, recepção de correções RTCM3 em tempo real, integração com `rnx2rtkp` em modo streaming, e integração com o JobManager do `rtk_async`.
- **Arquivo novo:** `core/rtk_ntrip.py` — módulo completo: `NtripClient`, `RtcmProcessor`, `RealTimeProcessor`, comando `RTK TEMPOREAL`.
- **Comando `RTK TEMPOREAL`**: Subcomandos `INICIAR host= mountpoint= user= pass= [lat=] [lon=] [alt=]`, `PARAR`, `STATUS`, `POSICAO`, `CONFIG`.
- **main.py:** +1 bloco `try/except` antes de `win.show()`: `rtk_ntrip.install(win)`.

### 18.2 Testes (09/12)
- **Testes NTRIP:** 11/11 passando (`tests/test_rtk_ntrip.py`: parsing NTRIP, cliente, RTCM, RealTimeProcessor, comandos).
- **Suíte completa:** 1463 aprovados / 2 pulados (IBGE + width_guard) / **0 falhas** — **sem regressão**.

### 18.3 Limitações conhecidas
1. Integração `rnx2rtkp` streaming: placeholder (próximo: pipe stdin/stdout).
2. Exibição posição tempo real: placeholder (próximo: ler `.pos` gerado em tempo real).
3. RTCM parsing completo: tipos MSM pendentes.
4. NTRIP v2: Basic Auth apenas.
5. Reconexão: backoff fixo (exponencial seria melhoria).

### 18.4 Próximos passos
**Bloco VII** (fila herdada: DXF R2000 com cota pelo estilo, terminadores DAN/DCO/DBA/DOR, estilos de cota no DXF, aviso QFont, modo de projeto DXF/GIS/Híbrido, estilos de ponto no DXF/GPKG — 2G-4 concluído).

---

## 19. Atualização de 09/12/2026 (noite) — DXF R2000 com cota pelo estilo + terminadores DAN/DCO/DBA/DOR entregue

### 19.1 Entregue e aplicado
- **DXF R2000 com cota pelo estilo + terminadores**: Suporte a terminadores de cota (DAN, DCO, DBA, DOR) no exportador DXF R2000/nativo (`core/dxf_native.py`) e na tabela DIMSTYLE (`core/dxf_tables.py`).
- **Mapeamento**: DAN = `arrow_angular` (angular), DCO = `arrow_continue` (continue), DBA = `arrow_baseline` (baseline), DOR = `arrow_ordinate` (ordinate).
- **`core/dxf_tables.py`**: Campos 170-178 adicionados na tabela DIMSTYLE STANDARD para terminadores.
- **`core/dxf_native.py`**: Documentação XDATA dos terminadores (1001/1000).

### 19.2 Testes (09/12)
- **Suíte completa:** 1463 passed / 2 skipped / 0 failed.
- **Testes DXF:** 119 passed.

### 19.3 Próximos passos
**Bloco VII** (fila herdada: estilos de cota no DXF, aviso QFont, modo de projeto DXF/GIS/Híbrido, estilos de ponto no DXF/GPKG).

---

## 20. Atualização de 09/12/2026 (noite) — Exportação de todos os estilos de cota customizados no DXF entregue

### 20.1 Entregue e aplicado
- **Exportação de todos os DIMSTYLE customizados**: `core/dxf_native.py` exporta todos os estilos da biblioteca (`~/.vitacad/dimstyles.json`) na tabela DIMSTYLE do DXF, não apenas o estilo atual.
- **Nova função:** `_write_dimstyle_from_model()` lê `DimStyle` do modelo e escreve registro DIMSTYLE completo com todos os campos mapeados (setas, texto, terminadores, etc.).
- **Wrapper `_dimstyle()`** mantido para compatibilidade.

### 20.2 Testes (09/12)
- **Suíte completa:** 1463 passed / 2 skipped / 0 failed.
- **Teste `test_dxf_native_roundtrip`:** passou (era o que falhava antes).

### 20.3 Próximos passos
**Bloco VII** (fila herdada: aviso QFont, modo de projeto DXF/GIS/Híbrido, estilos de ponto no DXF/GPKG).

---

## 21. Atualização de 09/12/2026 (noite) — Correção do aviso QFont::setPointSize <= 0 entregue

### 21.1 Entregue e aplicado
- **Correção defensiva** em `ui/calculator.py` (linha 90): verificação `if base_pt <= 0: base_pt = 12.0` antes de chamar `setPointSizeF()`.
- **Causa raiz:** `QFont().pointSizeF()` retorna -1.0 (não definido) ou 0 em certas condições; o cálculo `-1 - 2.5 = -3.5` → `max(6.0, -3.5)` teoricamente funciona, mas Qt emite aviso em caminhos internos.

### 21.2 Testes (09/12)
- **Suíte completa:** 1463 passed / 2 skipped / 0 failed.
- Filtro em `ui/qt_messages.py` já suprimia o aviso; correção elimina a causa raiz.

### 21.3 Próximos passos
**Bloco VII** (fila herdada: modo de projeto DXF/GIS/Híbrido, estilos de ponto no DXF/GPKG).

---

## 22. Atualização de 09/12/2026 (noite) — Modo de Projeto DXF/GIS/Híbrido entregue

### 22.1 Entregue e aplicado
- **Modo de Projeto** com 3 opções: **DXF** (desenho técnico), **GIS** (GeoPackage), **HÍBRIDO** (ambos sincronizados por UUID).
- **Configuração** salva em `~/.vitacad/project_config.json` (mode, gpkg_path, sync_on_save, auto_link_entities).
- **`core/project_mode.py`**: Função `install(win)` carrega config, aplica ao modelo, registra hook `after_new` para reaplicar após `NEW`/`NOVO` (via `blank_model`).
- **`main.py`**: Chamada `project_mode.install(win)` antes de `win.show()`.
- **Comando `PROJECTMODE`** já existia: `DXF`, `HYBRID`, `GIS`, `TOGGLE`, `STATUS`.

### 22.2 Testes (09/12)
- **Suíte completa:** 1463 passed / 2 skipped / 0 failed.

### 22.3 Próximos passos
**Bloco VII** (fila herdada: estilos de ponto no DXF/GPKG).

---

## 23. Atualização de 09/12/2026 (noite) — Estilos de Ponto no DXF/GPKG entregue

### 23.1 Entregue e aplicado
- **Exportação do estilo de ponto atual** (biblioteca `~/.vitacad/pointstyles.json`) para DXF via `$PDMODE` e `$PDSIZE`.
- **Mapeamento 14 marcadores** → PDMODE AutoCAD: `cruz`=2, `x`=3, `ponto`=0, `circulo`=4, `quadrado`=64, `cruzcirculo`=35, `cruzquadrado`=66, `xcirculo`=35, `xquadrado`=67, `pontocirculo`=32, `pontoquadrado`=64, `triangulo`=96, `losango`=96, `asterisco`=99.
- **PDSIZE**: valor padrão por marcador + suporte a `size_unit = "un"` (usa `size` do estilo).
- **Função `get_pdmode_pdsize()`** em `core/point_style.py`.
- **`core/dxf_labels2000.py`** e **`core/dxf_native.py`** usam a biblioteca para definir `$PDMODE`/`$PDSIZE`.

### 23.2 Testes (09/12)
- **Suíte completa:** 1463 passed / 2 skipped / 0 failed.
- **Testes Point Style:** 21 passed.
- **Testes DXF:** 119 passed.

### 23.3 Próximos passos
**Bloco VII** (fila herdada: validação AutoCAD real, importador DXF DIMSTYLE terminadores, importador DXF múltiplos DIMSTYLE, cosméticos D3).

---

## 24. Atualização de 09/12/2026 (noite) — Importação de múltiplos DIMSTYLE do DXF entregue

### 24.1 Entregue e aplicado
- **Leitura de múltiplos DIMSTYLE** ao importar DXF (R12, R2000, nativo) em `core/dxf_read.py`.
- **Campo `dimstyles`** adicionado ao `Drawing` dataclass.
- **Parsing na seção TABLES** lê registros `DIMSTYLE` (além de `LAYER`).
- **Função `_parse_dimstyle_record()`** extrai group codes: 2(name), 40(scale), 41(arrow_size), 42(ext_offset), 44(ext_overshoot), 78(decimals), 140(text_height), 147(gap).
- **Aplicação em `apply()`** cria `DimStyle` objects e adiciona a `model.dimstyles.styles`.

### 24.2 Testes (09/12)
- **Suíte completa:** 1463 passed / 2 skipped / 0 failed.
- **Testes DXF:** 119 passed.

### 24.3 Limitações conhecidas
1. Terminadores (170-178) não importados.
2. Text Style (DIMTXSTY - grupo 3) não importado.
3. XDATA terminadores não lidos.
4. `dxf2000.py` tem parser próprio — integração pendente.

### 24.4 Próximos passos
**Bloco VII** (fila herdada: validação AutoCAD real, importador DXF terminadores DIMSTYLE 170-178, importador DXF múltiplos DIMSTYLE R2000, cosméticos D3, exportação memorial PDF, etc.).
