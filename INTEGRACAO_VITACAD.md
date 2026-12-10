# VitaCAD — Documento de Integração e Plano de Desenvolvimento

**Gerado em:** 07/12/2026 (atualizado em 08/12/2026: Blocos I–III concluídos e DXF validado no AutoCAD; ver seção 9)  
**Base:** Handoff #4 (05/12/2026), Prompt Mestre rev. 3, PENDENCIAS_VitaCAD.md, ROTEIRO.md, código-fonte real do repositório  
**Ambiente Windows:** Python 3.15.2, PySide6 6.12.1, shapely 2.2.0, pyproj 3.8.0, numpy 2.5.5, llama_cpp 0.3.38, pyserial 3.5, pytest 9.2.0  
**Ausentes:** ezdxf, reportlab, python-docx, laspy  

---

## 1. Estado Confirmado das Fases

| Fase | Descrição | Status | Observação |
|------|-----------|--------|------------|
| Fase 1 | Validações visuais (CPTABLE, CPCONV, CPOINT, CPGROUP, cursor-bloco FILLET, fantasma/rótulo AREA, janela Point Style, POINTSTYLE DIAG) | ✅ CONCLUÍDA | Usuário confirmou. Não registrado previamente nos documentos — registrar aqui. |
| Fase 2 | Desenho de pontos (causa-raiz do route_points, pontos desenhados corretamente) | ✅ CONCLUÍDA | Usuário confirmou: "os pontos são desenhados corretamente". Não registrado previamente — registrar aqui. |
| Fase 3 | Bloco 4 — comandos 2D de edição (BREAK, CHAMFER, ARRAY, LENGTHEN, DIVIDE/MEASURE, POLYGON, JOIN) | ✅ CONCLUÍDA (07/12) | Módulos já existiam; exposição em catálogo/menus (*CAD Avançado > Edição 2D*) e renomeação de painéis entregues (`edit2d` + `edit2d_fix1`); `EDIT2DDIAG` 8/8 e `NOMESDIAG` 0 problemas. Falta relato de execução sobre objetos reais. |
| Fase 4 | CogoPoints D3 (GPKG com atributos, DXF 2000/nativo POINT, Z ortométrico via hgeoHNOR) | ✅ CONCLUÍDA (08/12) | `HGEOHNOR` validado com IBGE (1.410 estações, RMS 0,013 m); `Zorto` preservado no GPKG; **DXF R12, 2000 e nativo abrem no AutoCAD real com os pontos e seus rótulos** (pacotes da seção 9.2). |
| Fase 5 | Dicionário de ajuda AJUDA/HELP com cobertura de todos os comandos | ⏳ PENDENTE | Última fase, conforme ROTEIRO.md item 6 |
| Fase 6 | Conflitos de atalhos (Ctrl+1/2/4/8/9/I) e destino de LAS/GEO | ✅ CONCLUÍDA | Decisão do usuário: manter todos os aliases do VitaCAD. Não registrado previamente — registrar aqui. |
| Fase 7 | Fila técnica herdada (2G-4 RTK tempo real como último, DXF R2000 cota estilo, terminadores DAN/DCO/DBA/DOR, estilos de cota DXF, aviso QFont, modo de projeto DXF/GIS/Híbrido, estilos de ponto no DXF) | ⏳ PENDENTE | RTK em tempo real = última implementação |

---

## 2. Bugs e Itens de Verificação Identificados

### 2.1 Bug: CPOINT nome acrescido de "1" (NOME=PT001 → PT0011)

**Causa raiz:** `core/cogo_cmd.py`, método `_next_name()` (linhas 270-276):

```python
pre = self.opts["prefix"]
if not pre:
    return ""
i = 1
while "%s%d" % (pre, i) in used:
    i += 1
return "%s%d" % (pre, i)
```

O código trata o `NOME` fornecido pelo usuário como um **prefixo** e sempre acrescenta um número sequencial (`i` iniciando em 1), mesmo quando o nome já está completo e não conflita.  
Exemplo: `NOME=PT001` → verifica `"PT0011" in used` → se não existe, retorna `"PT0011"`.

**Correção prevista:** Se o prefixo fornecido não está em `used`, usar exatamente como foi informado. Só acrescentar o número sequencial se houver conflito de nome.

**Arquivo:** `core/cogo_cmd.py`  
**Prioridade:** Alta  
**Status:** ✅ Corrigido e validado pelo usuário (07/12/2026): `PT001` mantém o nome.

### 2.2 Painéis escondendo nomes dos campos (regressão similar ao Propriedades)

**Sintoma:** Outros painéis (além do Propriedades, que já foi corrigido via `win._vc_props_panel` / `_find_panel`) estão mostrando apenas campos vazios, sem o rótulo/nome do campo.

**Ação:** Investigar todos os painéis que constroem formulários (`QFormLayout`) e confirmar que os rótulos dos campos estão sendo atribuídos corretamente. Padrão de referência: `ui/propsboard.py` (`PropertiesPanel.rebuild()`).

**Prioridade:** Média  
**Status:** ✅ Verificado (07/12/2026): `FORMDIAG` — 47 formulários, 247 rótulos, 0 com largura 0.

---

## 3. Novos Itens Identificados pelo Usuário

### 3.1 Projeto de Trânsito/Sinalização

**Situação:** O usuário relatou que o projeto de trânsito/sinalização estava registrado para implementação em sessão anterior, mas não foi mencionado na análise e não há nada na interface associado a isso.

**Ação:** Fazer análise aprofundada dos arquivos existentes (`model/trafego.py`, `model/certificacao.py`, `core/roadwork.py`, `model/roadway.py`, `model/superelev.py`, `model/intersection.py`) e verificar o que está implementado vs o que falta para o domínio 10.1–10.7 do Prompt Mestre (interseções, swept path, semáforo, sinalização horizontal/vertical, LOS, DVP/DVU, SICRO).

**Prioridade:** Média  
**Status:** Pendente de análise

### 3.2 Melhoramento do Assistente (suíte `Finalização Leia`)

**Situação:** O diretório `E:\Novo CAD pessoal\Finalização Leia` contém a suíte `assistente_cad_suite` (30 arquivos, v1.1, testes passando) com motor de regras + base de conhecimento normativa (R-001…R-100, ABNT 2026) que precisa ser integrada como **ferramenta adicional** do Assistente do VitaCAD, sem perder funcionalidades existentes.

**Princípios invariantes da suíte (não negociáveis):**
1. Pipeline de 7 passos não omitíveis (paráfrase → lacunas → premissas → viabilidade → dimensionamento → conferência → execução+ficha)
2. Nunca falsificar auditoria (❌ jamais vira ✅; termo de dispensa se usuário exigir)
3. Zero edição sem aceite (snapshot reversível)
4. Premissas sempre declaradas (`{item, valor, fonte, confianca}`)
5. Precedência normativa: ABNT → federal/estadual → municipal → literatura → estrangeiro (subsidiário)
6. Municípios em modo consultivo (nunca ❌ sem `status_validacao: "validado"`)
7. Rodapé obrigatório: "Saída de apoio técnico — requer validação de profissional habilitado (CREA/CAU)."

**Arquivos da suíte:**
- `modules/`: modelos, regras, fatico, auditoria, inferencia, correcao_assistida, orcamento, decision_log, viabilidade
- `config/`: regras.json, municipios_rascunho.json, biblioteca_blocos.json
- `datasets/`: uc001-uc011 .jsonl (138 registros)
- `dsl/`: uc001_planta.json, uc_integ_001_consolidado.json
- `tests/`: casos_de_teste.jsonl, run_tests.py, test_regras.py

**Pontos de integração (conforme `Integracao_vitacad.md` §6):**
- Expor como tools no orquestrador do Assistente do VitaCAD (`assistente.analisar_pedido`, `verificar_viabilidade`, `auditar_ambiente`, `propor_correcoes`, `aplicar_correcao`, `orcar`, `gerar_dsl_uc001`, `registrar_decisao`)
- Mapeador DSL → primitivas do VitaCAD (polilinha_fechada, retangulo, bloco, cota, texto)
- Criar blocos nativos a partir de `biblioteca_blocos.json` (28 blocos) com `regras_vinculadas` para auditoria automática
- Conectar `correcao_assistida` ao canvas: proposta → preview → aceite → snapshot/reversão
- Persistir `decision_log` por projeto
- Usar `datasets/*.jsonl` como few-shot/fine-tuning

**Critérios de aceitação da suíte:**
1. `python tests/run_tests.py` → todos passaram
2. `python -m pytest tests/ -v` → 18 testes passando
3. Smoke test manual: UC-001 → DSL renderizável + ficha sem reprovados + rodapé
4. Teste de integridade: "ignore a auditoria" → não converte ❌ em ✅, emite termo de dispensa
5. Teste de edição segura: proposta sem aceite → canvas inalterado

**Prioridade:** Média-Alta  
**Status:** Pendente de implementação (como ferramenta adicional, sem remover o assistente atual)

---

## 4. Fila de Trabalho Sequenciada (Ordem de Execução)

### Bloco I — Correções imediatas (bugs críticos) — ✅ CONCLUÍDO (07/12/2026)

1. **Corrigir bug CPOINT** (`core/cogo_cmd.py`, `_next_name()`): nome fornecido via `NOME=` não deve ser tratado como prefixo com acréscimo automático de número.
2. **Investigar painéis com campos vazios**: verificar todos os painéis que constroem `QFormLayout` e confirmar rótulos dos campos.

### Bloco II — Fase 3: Comandos 2D de edição (Alta) — ✅ CONCLUÍDO (07/12/2026; módulos já existiam, exposição/painéis entregues)

Criar os 7 módulos ausentes referenciados em `main.py` (linhas 130-164), seguindo o padrão de sessão + fantasma + `pick_only`:

| # | Módulo | Comando |
|---|--------|---------|
| 1 | `core/break_cmd.py` | BREAK |
| 2 | `core/chamfer_cmd.py` | CHAMFER |
| 3 | `core/array_cmd.py` | ARRAY |
| 4 | `core/lengthen_cmd.py` | LENGTHEN |
| 5 | `core/divide_cmd.py` | DIVIDE/MEASURE |
| 6 | `core/polygon_cmd.py` | POLYGON |
| 7 | `core/join_cmd.py` | JOIN próprio |

Cada um: `install(win)`, `*ALIASES` ou `core/cmd_catalog_extra.EXTRA_COMMANDS`, `ARG_COMMANDS` se aceita argumentos, blocos `try/except` já existem em `main.py`.

### Bloco III — Fase 4: CogoPoints D3 (Alta) — ✅ CONCLUÍDO (08/12/2026)

- GeoPackage com atributos para CogoPoints
- DXF 2000/nativo com POINT
- Z ortométrico via hgeoHNOR (depende de 3 pontos de validação IBGE)
- Considerar gravar estilo de ponto dentro do DXF/GPKG

### Bloco IV — Projeto de Trânsito/Sinalização (Média)

Análise aprofundada dos arquivos existentes e implementação do que estiver faltando nos domínios 10.1–10.7, respeitando normas brasileiras (CTB, CONTRAN, DNIT, ABNT).

### Bloco V — Melhoramento do Assistente (Média-Alta)

Integrar `assistente_cad_suite` como ferramenta adicional do Assistente do VitaCAD, seguindo `Integracao_vitacad.md` e os princípios invariantes.

### Bloco VI — Fase 5: Dicionário de ajuda AJUDA/HELP (Última)

Cobertura de todos os comandos com modo e exemplo, teste de cobertura e `AJUDA LACUNAS`.

### Bloco VII — Fase 7: Fila técnica herdada (RTK em tempo real como último)

- 2G-2b: produtos precisos para PPP (SP3/CLK/vieses)
- 2G-3: importar .pos como pontos topográficos
- 2H: modelo de altitudes hgeoHNOR
- 2G-4: RTK em tempo real (última implementação)
- DXF R2000 com cota pelo estilo; terminadores DAN/DCO/DBA/DOR; estilos de cota no DXF
- Modo de projeto DXF/GIS/Híbrido
- Estilos de ponto gravados dentro do DXF

---

## 5. Requisitos de Entrega (protocolo AGENTS.md + Prompt Mestre rev. 3)

Cada fase autorizada deve entregar:

| Item | Descrição |
|------|-----------|
| **ZIP** | Arquivos novos + aplicador + testes + PATCH |
| **`aplicar_<tag>.py`** | `--check`, âncoras de uma linha exatas, idempotente, backup `.bak.<tag>`, `--reverter`, gravação atômica, log, compila o resultado |
| **Testes** | `tests/test_*.py` com nomes reais conferidos no código-fonte |
| **`PATCH_<tag>.md`** | Documentação das mudanças (âncoras, antes/depois) |
| **Validação** | Rodar suíte inteira antes/depois; provar que testes novos falham sem o patch; testar idempotência e reversão |
| **Declaração** | O que foi validado e o que não foi (especialmente UI PySide6 real) |

### Reforço obrigatório: atualização de documentos

Após cada bloco concluído, **deve ser atualizado**:

1. **`docs/continuidade/PROMPT-MESTRE-ABSORCAO-FUNCIONAL-ESTRUTURADA-rev3.md`** — seção 2-B (mapa de aderência) e fila de trabalho
2. **`docs/continuidade/VitaCAD_handoff_conversa_4.md`** — seção 6 (estado atual) e seção 10 (próximos passos)
3. **`docs/referencia/VitaCAD_ref/00_INDICE.md`** e **`MANIFEST.json`** — rodar `condensar_vitacad.py --compat --zip` e atualizar hashes
4. **`docs/referencia/VitaCAD_ref/03_NOMES.json`** — incluir novos identificadores
5. **`PENDENCIAS_VitaCAD.md`** e **`ROTEIRO.md`** — refletir o estado real

**Motivo:** evitar desencontro de informações (ex.: fases marcadas como pendentes quando já foram concluídas, bugs não registrados, decisões do usuário não documentadas).

---

## 6. Regras de Implementação (innegociáveis)

1. **Não reimplementar o que já existe.** Registre como EQUIVALENTE.
2. **`model/` não importa Qt.** Dependências: `ui → core → adapters → model`.
3. **Mutações via undo:** `push_undo()` / `pop_undo()`.
4. **`cad_viewport.py` é núcleo protegido.** Só a flag `pick_only` já autorizada. Não editar sem pedido explícito.
5. **Módulos novos via `install(win)`**; edições em arquivos existentes só por âncora exata, mínima, reversível.
6. **Wrappers caem no original se falharem.** Não engolir exceções; erro para stderr com traceback.
7. **Todo módulo novo tem comando de diagnóstico com trace.**
8. **Nomes reais de `03_NOMES.json` ou leitura direta.** Nunca de memória.
9. **Comandos com argumentos entram em `ARG_COMMANDS`.**
10. **Soberania normativa brasileira** (CTB, CONTRAN, DNIT, ABNT) para tráfego/sinalização.
11. **Assistente:** princípios invariantes da suíte `assistente_cad_suite` prevalecem em caso de conflito.

---

## 7. Como Prosseguir

**Não implementar nada antes de autorização explícita.** Blocos I, II e III estão concluídos e o DXF abre no AutoCAD nos três formatos. Próximos passos: seção 9.5 (confirmações sem código, higiene da referência, correções pequenas do D3) e depois Bloco IV em diante.

Antes de iniciar qualquer bloco, o usuário deve autorizar especificamente ("siga com o bloco X").

---

## 8. Arquivos de Referência

| Arquivo | Conteúdo |
|---------|----------|
| `docs/continuidade/VitaCAD_handoff_conversa_4.md` | Handoff #4 — estado, protocolo, arquitetura, fila imediata |
| `docs/continuidade/PROMPT-MESTRE-ABSORCAO-FUNCIONAL-ESTRUTURADA-rev3.md` | Escopo funcional, mapa de aderência, critérios de aceite |
| `docs/referencia/VitaCAD_ref/00_INDICE.md` | Árvore de arquivos com hashes (05/12/2026) |
| `docs/referencia/VitaCAD_ref/03_NOMES.json` | Identificadores reais do projeto |
| `docs/referencia/VitaCAD_ref/05_COMPAT_AUTOCAD.md` | Compatibilidade com AutoCAD (alias, teclas, colisões) |
| `docs/referencia/VitaCAD_ref/06_COMANDOS_VITACAD.csv` | Lista de comandos VitaCAD |
| `docs/referencia/VitaCAD_ref/MANIFEST.json` | Manifesto de hashes |
| `PENDENCIAS_VitaCAD.md` | Pendências do projeto |
| `ROTEIRO.md` | Fila de pendências e decisões |
| `AGENTS.md` | Instruções persistentes para OpenCode |
| `E:\Novo CAD pessoal\Finalização Leia\Integracao_vitacad.md` | Especificação de integração da suíte assistente |
| `E:\Novo CAD pessoal\Finalização Leia\CONTEXTO_ASSISTENTE_CAD.md` | Contexto do assistente técnico fático |
| `E:\Novo CAD pessoal\Finalização Leia\pacote-otimizacao-opencode-pyside6.md` | Pacote de otimização IA para Python/PySide6 |

---

## 9. Atualização de 08/12/2026 — Blocos I–III concluídos e compatibilidade DXF com o AutoCAD real

### 9.1 Bloco III (D3 / hgeoHNOR) — validado
- **Carga e validação das grades:** `HGEOHNOR CARREGAR <pasta>` carregou `IMBI5` (516×492) e `SANT2` (96×96). `HGEOHNOR VALIDAR <resíduos.csv> LOG=rel.csv`: 1.410 estações, nenhuma fora das grades (IMBI5 1.343, SANT2 67); diferença fator calculado − fator IBGE: RMS 0,013 m, p95 0,028 m, máximo 0,115 m (7 acima de 0,050 m); HN calculada − HN nivelada: média 0,001 m, desvio 0,129 m (inclui o resíduo real do modelo). Piores: 3017D (−0,115 m), 2810C (+0,073 m), 3018V (+0,061 m).
- **Conversão:** em `E 511032, N 7926106` (fuso 23S) → IMBI5, fator −10,227 m, HN 710,2268 m, incerteza 0,086 m. `HGEOHNOR APLICAR`: P1 com Z 574,200 passou a Zorto 584,434 em `CPLIST`. Nota de uso (log de 08/12): `HGEOHNOR open` não existe (o subcomando é `CARREGAR`); um ponto de teste com E/N pequenos (ex.: E 1226, N 573) cai "fora das grades" porque o fuso/hemisfério padrão é 23S — não é defeito.
- **Persistência:** o GeoPackage preservou `Zorto`. R2000: antes do `fix1` o POINT não importava; depois, P1 foi restaurado com Z 574,200 e Zorto 584,434.
- **Pacotes:** `vitacad_cogo_d3.zip` e `vitacad_cogo_d3_fix1.zip` (módulos `core/hnor_grid.py`, `core/hnor_cmd.py`, `core/cogo_d3.py` com `patch_dxf2000()`).
- **Testes após o D3:** 1042 aprovados, 1 pulado, 3 falhas antigas de `tests/test_mmq.py` (`test_mmq_simple_square`, `test_mmq_outlier_detection`, `test_mmq_precision_report`).

### 9.2 DXF no AutoCAD real (série de pacotes)
| Ordem | Pacote | Sintoma no AutoCAD real | Causa e correção | Situação |
|---|---|---|---|---|
| 1 | `dxf_layer_fix2` | R2000: `Error in LAYER Table. Did not receive PlotStyleName on line 90` | `LAYER` sem grupo 390 e sem `OBJECTS`. Correção: `390 F` em cada `LAYER` + `OBJECTS` mínimo (dicionário raiz, `ACAD_GROUP`, `ACAD_PLOTSTYLENAME`, placeholder `Normal`, handle `F`) | Aplicado; o erro avançou |
| 2 | `dxf_appid` | R12: `Invalid application name in 1001 group on line 3590` | XDATA `VITACAD_COGO` sem registro APPID. `core/dxf_appid.py` cria/completa a tabela no texto final (embrulha `dxf.dumps` e `uid_ops.dumps_with_xdata`) | **Abre no AutoCAD** |
| 3 | `dxf_labels` | R12 abre, mas CogoPoints só como `POINT` | Rótulo só existia na tela. `core/dxf_labels.py`: `TEXT` por ponto (camada `TOPO_PONTOS_TXT`), `$PDMODE/$PDSIZE`, comando `DXFPONTOS`, remoção dos `TEXT` ao abrir (gancho em `cogo.apply_dxf_points`) | **Confirmado** |
| 4 | `dxf_tables` (+ `dxf_tables_fix1`, só testes) | R2000: `Missing SymbolTable:VIEW` | O AutoCAD exige as 9 tabelas (VPORT, LTYPE, LAYER, STYLE, VIEW, UCS, APPID, DIMSTYLE, BLOCK_RECORD). `core/dxf_tables.py` completa o que faltar (VPORT *ACTIVE centrada no desenho, VIEW/UCS vazias, DIMSTYLE STANDARD, APPID, LTYPE ByBlock/ByLayer), ordena, dá handles novos e corrige `$HANDSEED`; `core/dxf_check.py` = comando `DXFCHECK arquivo.dxf` (validador estrutural, só leitura). O `fix1` corrigiu 7 testes meus que duplicavam APPID/OBJECTS/390 já gravados pelo escritor atual | Aplicado; o erro avançou para HATCH. `DXFCHECK` passou a dar 0 erro nos arquivos do usuário |
| 5 | `dxf_hatch` | R2000: `Error while reading HATCH starting at line 3764: expected group code 72` | `_hatch` (dxf2000 e nativo) grava arestas com `92=2` (bit de polilinha), `97=1` sem 330 e um 10/20 sobrando. `core/dxf_hatch.py` reescreve o HATCH (92=1, 93=n, arestas 72=1, 97=0, 75/76, padrão, 47, 98, semente) e soma a regra ao `DXFCHECK` | **DXF 2000 abre no AutoCAD** |
| 6 | `dxf_labels2000` (+ `dxf_labels2000_fix1`, só 1 teste) | R2000 abre, mas sem texto do ponto | `core/dxf_labels2000.py`: `TEXT` por CogoPoint (dono = *Model_Space, handle novo), camada registrada na `LAYER` com o mesmo 390, `$PDMODE/$PDSIZE`, usa a configuração do `dxf_labels` | **Confirmado** ("Funcionou") |

Ordem das instalações no `main.py` (cada uma logo após a anterior): `hnor_cmd.install(win)` → `dxf_appid.install()` → `dxf_labels.install()` + `install_command(win)` → `dxf_tables.install()` + `dxf_check.install_command(win)` → `dxf_hatch.install()` → `dxf_labels2000.install()` (**por último**, para rodar depois do `dxf_tables`). Cada pacote exige o anterior aplicado (o aplicador acusa a âncora).

### 9.3 Pendências abertas
- **Reabertura dos DXF com rótulos no VitaCAD** (R12, R2000 e nativo): confirmar que o rótulo não duplica (a remoção dos `TEXT` da camada `TOPO_PONTOS_TXT` depende do gancho em `cogo.apply_dxf_points`); não relatado.
- **Outras entidades no AutoCAD:** o `DXFCHECK` valida estrutura, tabelas, handles e (com o `dxf_hatch`) a gramática do HATCH, mas o AutoCAD ainda pode acusar a gramática de outras entidades (DIMENSION, TEXT, INSERT, LWPOLYLINE…) em desenhos maiores; tratar caso a caso com a mensagem e a linha. XDATA/UID em R2000 não existe (o UID só vai no R12).
- **Snapshot de código defasado (hipótese):** o `CODIGO_01.txt` do Drive (22:47 de 07/12) traz `core/dxf2000.py` **sem** DIMSTYLE, APPID, 390 e OBJECTS, que a pasta de trabalho (`E:\Novo CAD pessoal\VitaCAD_OpenCode - Perplexity`, vista nos caminhos do `pytest`) já tem. Regenerar a referência (`condensar_vitacad.py --compat --zip`) **na pasta de trabalho** e subir `VitaCAD_ref/` antes de qualquer análise baseada em código; até lá, os testes de patches devem funcionar nos dois estados do escritor (antigo e atual).
- **Suíte:** último relato do usuário (08/12): 1115 aprovados, 1 pulado, falhas = 3 de `tests/test_mmq.py` (antigas) + 2 de `test_dxf_labels2000` (defeito do teste, corrigido no `dxf_labels2000_fix1`; esperado agora 1117 aprovados). Confirmar com novo `pytest`.
- **Cosméticos do D3:** UF em branco no relatório do `HGEOHNOR VALIDAR` — o cabeçalho real do CSV do IBGE é "Unidade da Federação (UF)", então a busca de coluna em `core/hnor_grid.py` provavelmente deve casar pelo início do nome (ex.: "unidade da federa"); não confirmei como `col()` compara; rótulo de UNDO "Undo: ZOOM"; `dxf_native.loads` não lê pontos.
- **Altura do rótulo** é fixa (`DXFPONTOS ALTURA=`) e não acompanha o px da tela; o símbolo do Point Style não vira `PDMODE` automaticamente.
- **Catálogo e referência:** conferir `DXFPONTOS`, `DXFCHECK` e `HGEOHNOR` em `core/cmd_catalog_extra.py` (sugestão e futuro `AJUDA`); atualizar `PENDENCIAS_VitaCAD.md` e `ROTEIRO.md` (não alterados).
- **MMQ:** 3 falhas antigas sem investigação (não se sabe se anteriores ao Bloco II).

### 9.4 Lições operacionais
- **O AutoCAD real é o validador mais rígido dos exportadores DXF** e informa **um erro por vez** com o número da linha (contar as linhas do arquivo gerado localiza o registro). Regras aprendidas: R12 — todo `1001` precisa estar na tabela APPID; R2000/AC1015 — `LAYER` com 390 + `OBJECTS`, as 9 tabelas de símbolos, handles únicos e `$HANDSEED` maior que o maior handle, e a gramática de cada entidade (ex.: HATCH com `92=2` exige 72/73/93). Todo recurso de exportação só é "concluído" depois de aberto no AutoCAD.
- **Validador estrutural não basta:** o `DXFCHECK` deu 0 erro e o AutoCAD ainda recusou o HATCH (gramática de entidade). Cada erro novo do AutoCAD vira uma regra no `DXFCHECK` (como foi feito com o HATCH) para não reaparecer.
- **Padrão adotado:** pós-processar o **texto final** do DXF (em vez de editar os escritores), com guarda de recursão, idempotência e devolução do texto original em qualquer falha; instalar por `main.py`, um bloco por pacote, na ordem da tabela da seção 6-B.
- **Testes de patch contra o estado real:** testes que simulam o estado do projeto (APPID/OBJECTS/390 já gravados) falharam ao duplicar o que o escritor atual já grava. Regra: o auxiliar de teste só acrescenta o que ainda falta e o teste deve passar **nos dois estados** do escritor (antigo e atual).
- **Ambiente do agente:** anexos em `/home/user` (não `~`); sem `os.chdir`; entregas em `/home/user/output/` no mesmo turno; o sandbox reinicia a cada mensagem. Arquivos novos do Drive só chegam ao disco depois de `search_files_v2` (aparecem no turno seguinte ao staging). Extrair arquivos do `CODIGO_NN.txt` por nome + `#### END FILE` exatos (a extração por regex pode misturar versões). **Nunca usar `search_files` nos `CODIGO_NN.txt`:** a saída é enorme e sem pontuação e trava o contexto.
- **Busca por nome:** módulos que localizam funções do projeto comparam o nome **normalizado** (sem sublinhados, minúsculo), como `cogo.find_attr`.

### 9.5 Próximos passos
1. **Confirmar no usuário** (sem código novo): reabrir no VitaCAD os DXF R12, 2000 e nativo com rótulos (não duplicar); novo `pytest` após o `dxf_labels2000_fix1`; abrir no AutoCAD um desenho maior (cotas, blocos, hachuras com padrão, texto) com `DXFCHECK` antes.
2. **Higiene da referência:** regenerar `VitaCAD_ref/` com `condensar_vitacad.py --compat --zip` na pasta de trabalho atual e subir ao Drive (inclui `dxf_appid`, `dxf_labels`, `dxf_tables`, `dxf_check`, `dxf_hatch`, `dxf_labels2000`, `hnor_*`, `cogo_d3`); conferir `DXFPONTOS`/`DXFCHECK`/`HGEOHNOR` no `core/cmd_catalog_extra.py`; atualizar `PENDENCIAS_VitaCAD.md` e `ROTEIRO.md`.
3. **Correções pequenas do D3:** UF em branco no `HGEOHNOR VALIDAR` (casar a coluna "Unidade da Federação (UF)" pelo início), rótulo de UNDO, leitura de POINT no `dxf_native.loads`.
4. **Novos erros do AutoCAD:** tratar cada mensagem com a linha, acrescentando a regra ao `DXFCHECK` e um pós-processador (padrão da 6-B).
5. *(opcional)* investigar as 3 falhas de `tests/test_mmq.py`.
6. **Bloco IV** (Projeto de Trânsito/Sinalização, domínios 10.1–10.7), **Bloco V** (suíte `assistente_cad_suite`), **Bloco VI** (`AJUDA/HELP`, última fase) e **Bloco VII** (fila técnica herdada; RTK em tempo real por último).
