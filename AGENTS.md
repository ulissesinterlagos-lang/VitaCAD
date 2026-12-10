# VitaCAD — instruções persistentes para OpenCode

## Regra de entrada e autorização

1. Responda em português do Brasil.
2. Comece em modo de leitura/planejamento. Não crie, edite, mova ou apague arquivos e não aplique patches sem autorização explícita para uma fase/bloco identificado.
3. Uma autorização vale somente para o escopo informado. “Continue” ou “siga” sem referência inequívoca ao bloco proposto não autoriza implementação. Exceção: correção ou diagnóstico de algo recém-entregue, quando o usuário cola o log/erro e pede o conserto.
4. A primeira resposta de continuidade deve: (a) confirmar entendimento; (b) conferir o estado real do repositório; (c) comparar o estado observado com o handoff e o `MANIFEST.json`; (d) apontar o delta; (e) propor a próxima fase da fila vigente; (f) aguardar autorização.
5. O handoff #5, o prompt mestre rev. 4 e a integração foram registrados em 08/12/2026 (noite). Trate números e estados descritos neles como evidência histórica, não como confirmação automática do estado atual.

## Fontes de continuidade

Leia, nesta ordem, quando retomar o desenvolvimento:

- `docs/continuidade/VitaCAD_handoff_conversa_5.md` — estado, protocolo, arquitetura, descobertas e próximos passos (substitui o handoff #4, que é só histórico até 05/12).
- `docs/continuidade/PROMPT-MESTRE-ABSORCAO-FUNCIONAL-ESTRUTURADA-rev4.md` — escopo funcional, mapa de aderência (seção 2-B) e fila vigente.
- `docs/continuidade/INTEGRACAO_VITACAD.md` — fases, protocolo de entrega e atualização de 08/12 (seção 10).
- `docs/continuidade/BLOCO_IV_VIAS_SINALIZACAO.md` — Bloco IV (vias e sinalização): etapas, arquitetura, valores do MBST Vol. IV e backlog.
- `PENDENCIAS_VitaCAD.md` e `ROTEIRO.md` — pendências e fila.
- `docs/referencia/VitaCAD_ref/00_INDICE.md` e `MANIFEST.json` — árvore e hashes da fotografia de referência de 08/12/2026 (22:00).
- `docs/referencia/VitaCAD_ref/03_NOMES.json` — consultar identificadores reais quando necessário.
- Código-fonte e testes existentes no repositório atual — fonte de verdade para alterações.

Não considere o ZIP de referência como código-fonte completo. `CODIGO_01..05.txt` são cópias condensadas, sem comentários/docstrings; nunca os copie por cima do projeto real. Se existirem cópias antigas dos documentos acima em `overlay/` ou em outras pastas, ignore-as: valem as de `docs/continuidade/`.

## Identidade do produto e decisões inegociáveis

- VitaCAD 1.0 é um CAD 2D em Python + PySide6 para topografia/georreferenciamento e infraestrutura (inclui vias e sinalização viária).
- DXF permanece formato nativo e fluxo de desenho técnico; GeoPackage é complementar e opcional. Não introduza dependência do GeoPackage para o modo DXF.
- UUID por entidade e proveniência; cálculos técnicos determinísticos e auditáveis. IA não calcula valores técnicos.
- Não adicionar dependência operacional de QGIS ou AutoCAD. Bibliotecas de terceiros só entram quando não houver equivalente funcional existente, preferencialmente como opção. Softwares de referência (ex.: CapCad) são só inspiração, nunca dependência.
- Tráfego/sinalização: soberania normativa brasileira (CTB, CONTRAN, DNIT, ABNT; MBST Vol. I–IX); não importar padrões estrangeiros como solução normativa. Quando um quadro do MBST citar fonte estrangeira (ex.: MUTCD na tabela de visibilidade de ultrapassagem), sinalize e peça decisão.
- Não ampliar o escopo para itens explicitamente fora do escopo no prompt mestre sem pedido do usuário.

## Arquitetura protegida

- Dependências: `ui → core → adapters → model`; `model/` não importa Qt.
- Mutações do modelo passam pelo mecanismo de undo (`push_undo`/`pop_undo`) e atualizam o adapter conforme os padrões existentes.
- UI PySide6 não bloqueante; não usar `sleep` ou `processEvents` como solução de responsividade. Canetas de desenho são cosméticas quando aplicável.
- `cad_viewport.py` é núcleo protegido. A única alteração já autorizada e registrada foi a flag `pick_only` no bloco indicado pelo handoff. Não editar esse arquivo sem pedido explícito.
- Preferir módulos novos e wrappers instalados por `install(win)`; mudanças em arquivos existentes somente quando indispensáveis, por âncoras exatas de uma linha, mínimas e reversíveis.
- Wrappers que substituem desenho/cálculo devem cair no comportamento original se falharem. Não engolir exceções: emitir diagnóstico na linha de comando/stderr com traceback.
- Todo módulo novo deve ter comando de diagnóstico com trace útil de um caso real.
- No `main.py`, cada pacote tem um bloco `try/except` marcado com `# <tag>` antes de `win.show()`. A ordem importa: `dxf_labels2000` por último entre os pacotes de DXF e `via_sinal_diag` por último entre os de vias (embrulho mais externo de `cm.start`). Não reordene sem pedido.

## Convenções de implementação

- Não inventar identificadores. Confirme nomes, sublinhados, maiúsculas e pontuação por leitura direta do arquivo real ou em `03_NOMES.json`. A busca por trechos pode remover pontuação e sublinhados.
- **Nunca use busca por trechos nos `CODIGO_NN.txt`** (saída enorme e sem pontuação). Extraia os arquivos por programa (blocos `#### FILE ... #### END FILE`) ou leia o arquivo real do repositório.
- Testes com doubles/mocks precisam usar os nomes reais. Para módulos que dependem de APIs do projeto, inclua teste de fonte que confirme os identificadores utilizados.
- Testes que instalam módulos `PySide6` falsos contaminam os demais: use o PySide6 real quando instalado; o guarda `tests/test_no_pyside_stubs.py` deve continuar passando. Nunca use `None` em `sys.modules` para simular ausência (quebra o traceback no Python 3.15).
- Comandos seguem o padrão de sessão de `core/pedit_cmd.py`, `core/area_fillet_cmd.py`, `core/cogo_cmd.py` e `core/via_cmd.py`: `install(win)`, ciclo de comando, reconexão de sinais e flag idempotente.
- Comandos com argumentos devem respeitar `core.space_rules.ARG_COMMANDS` e entrar no catálogo/aliases apropriado (`*ALIASES` ou `core/cmd_catalog_extra.EXTRA_COMMANDS`).
- Seleção de objetos: padrão `state.pick_only`, prévia/fantasma via `core.preview_shapes.shapes`, limpeza do estado em `_finish`.
- Não modificar comportamento já funcional por padronização ou preferência estética. Não substituir leitores/escritores DXF existentes por `ezdxf` sem demonstrar lacuna funcional concreta.
- Valores extraídos de PDFs do MBST: a extração perde símbolos de comparação (≤, <, ≥) e embaralha tabelas. Confirme com o usuário, olhando a página do PDF, os cortes de velocidade e as faixas antes de codificar.
- Antes de chamar algo de bug, confira o comportamento padrão do comando (ex.: `VIA GERAR` só desenha hachuras com `HATCH=ON`; `VIA REGERAR` não redesenha as marcas de `VIA SINAL`).
- Exportação DXF: o AutoCAD real é o validador mais rígido (um erro por vez, com a linha). Todo recurso de exportação só está concluído depois de aberto no AutoCAD; cada erro novo vira regra do `DXFCHECK`.
- Não afirme a causa de um defeito visual sem dado: registre como hipótese e entregue diagnóstico (`VIA SINAL DIAG`, `POINTSTYLE DIAG`, `DXFCHECK`) mais correção defensiva.

## Protocolo de mudança e entrega

Quando um bloco estiver autorizado:

1. Verifique `git status`, branch e diff antes de tocar no código. Preserve mudanças locais não relacionadas.
2. Leia diretamente cada arquivo-alvo e confirme âncoras exatas; não use trechos de busca sem pontuação para montar patches.
3. Apresente a lista fechada de arquivos novos/alterados e riscos. Se o escopo da autorização não abranger algum arquivo necessário, pare e peça autorização para ampliar.
4. Entrega padrão: ZIP com arquivos novos, `aplicar_<tag>.py`, testes e `PATCH_<tag>.md`. O aplicador deve suportar `--check`, ser idempotente, validar âncoras exatas, gerar backup `.bak.<tag>`, suportar `--reverter`, gravar atomicamente, preservar CRLF, gerar log e compilar o resultado. Correções que apenas sobrescrevam arquivos próprios podem dispensar aplicador, mas isso deve ser declarado.
5. Rode testes focados e a suíte de regressão antes/depois quando autorizado e viável (`python -m pytest tests -q -rs`; `-rs` mostra o motivo dos testes pulados). Demonstre que os testes novos falham sem o patch quando possível. Nunca afirme que a suíte passou sem executar e registrar o comando/resultado.
6. Declare explicitamente o que foi validado e o que não foi. Testes com stubs/AST não equivalem à validação em PySide6 real no Windows, nem ao AutoCAD real.
7. Entregue instruções de aplicação e reversão, arquivos alterados e limitações visuais/operacionais ainda não testadas.
8. Depois de cada bloco, atualize os documentos de continuidade (handoff, prompt mestre 2-B/fila, integração seção 10, `BLOCO_IV`, `PENDENCIAS_VitaCAD.md`, `ROTEIRO.md`) e regenere `VitaCAD_ref/` com `python condensar_vitacad.py --compat --zip` na pasta de trabalho atual.

## Ambiente e evidência

O ambiente Windows registrado foi Python 3.15.2, PySide6 6.12.1, Shapely 2.2.0, pyproj 3.8.0, NumPy 2.5.5, llama_cpp 0.3.38, pyserial 3.5, pytest 9.2.0 e `ezdxf` 1.4.5 (usado só na extensão de plantas; não presumir no núcleo). `reportlab`, `python-docx` e `laspy` estavam ausentes. Confirme o ambiente real antes de recomendar instalação; não acrescente dependências automaticamente.

O último relato de testes do usuário (08/12/2026, 21:30) foi **1241 aprovados, 2 pulados e 3 falhas, todas de `tests/test_mmq.py`** (`test_mmq_simple_square`, `test_mmq_outlier_detection`, `test_mmq_precision_report`, sem investigação). Um dos pulados exige `VITACAD_HNOR_DIR`. Isso não prova a contagem atual: rode a suíte e leia os logs linha a linha; não descarte evidências como “chamadas de desenho: 0”.

## Fila vigente (handoff #5 / prompt mestre rev. 4)

Concluídos: Blocos I, II, III; compatibilidade DXF com o AutoCAD real (R12, R2000, nativo — HATCH group code 98 corrigido em `dxf_hatch2`; grupo 47 removido de edge-based em `dxf_native`/`dxf2000`; DIMSTYLE 170-176 removidos da tabela DXF Nativo (valores "_CLOSED" rejeitados pelo AutoCAD); nomes de terminadores mantidos apenas em XDATA); limpeza da suíte; Bloco IV completo (IV-A a IV-G); Bloco V completo (assistente_cad_suite); Bloco VI completo (AJUDA/HELP); MMQ (4/4); 2G-2b, 2G-3, 2G-4 (RTK tempo real); DXF R2000 cota + terminadores; exportação DIMSTYLE customizados; QFont; Modo Projeto; Point Style no DXF/GPKG; importação múltiplos DIMSTYLE.

Correções aplicadas em 09/12/2026 (esta sessão):
- `core/dxf_native.py`: removido grupos 170-176 com strings "_CLOSED" da tabela DIMSTYLE (causavam "Error in DIMSTYLE Table" no AutoCAD). Terminadores mantidos apenas em XDATA (1000/1001).
- `core/dxf2000.py`, `core/dxf_native.py`: HATCH edge-based agora emite `92=1, 93=n, 72=1` antes de cada aresta (formato esperado pelo AutoCAD); removido grupo 47 antes do 98.
- `core/dxf_hatch.py`: `_is_broken()` detecta estrutura antiga inválida; `check_hatches()` aceita `92=1, 93=n` como edge-based válido.
- `core/via_eixo_cmd.py`: `point_clicked` handler agora armazena `cm.on_point` (slot) em vez do SignalInstance; chama `_o(QPointF(x, y))` quando não há sessão ativa. Importado `QPointF`.
- `ui/preview_ui.py`: `_xy()` aceita tanto `QPointF` (com `.x()`/`.y()`) quanto `tuple` (índice [0]/[1]).
- `assistente/decision_log_persist.py`: hooks `after_new`/`before_import`/`after_import`/`after_save` registrados via lambda que captura `win`, evitando `TypeError` de argumentos faltando.
- `tests/test_via_eixo_cmd.py`: adicionado `_finish()` ao `_FakeCommands`.
- `tests/test_dxf_hatch.py`: asserções atualizadas para formato HATCH correto.

Pendentes de validação pelo usuário (sem código novo):
1. `python -m pytest tests -q -rs` — esperado: 0 falhas (atual: 1463 passed, 2 skipped, 0 failed)
2. Abrir no AutoCAD uma via com `VIA GERAR ... HATCH=ON` + `VIA SINAL` + swept path (`DXFCHECK` antes) — DXF Nativo e DXF2000 precisam de re-teste após correções acima
3. Reabrir DXF R12/2000/nativo com rótulos CogoPoints — confirmar que não duplicam
4. Relatar `VIA JANELA` e `VIAQUANT`
5. `VIAEIXO` — confirmar que ENTER finaliza o comando e Esc cancela sem traceback de `point_clicked`

Itens prioridade média/baixa (Bloco VII — fila herdada):
- DXF R2000 — validação completa no AutoCAD real (alta)
- Importador DXF — leitura terminadores DIMSTYLE (grupos 170-178) (média)
- Importador DXF — leitura múltiplos DIMSTYLE no R2000 (`dxf2000.py`) (média)
- Cosméticos D3: UF em branco no `HGEOHNOR VALIDAR` (baixa)
- Estilos de ponto — exportação completa para GPKG (baixa)
- Estilos de ponto — importação no DXF/GPKG (baixa)
- Exportação memorial PDF (`QTextDocument.print`) (baixa)
- `polish_1d`, `gpkg_blocks`, `rtk_2g1` (baixa)
