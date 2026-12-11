# VitaCAD — Handoff #5 (condensado de desenvolvimento) — 09/12/2026 (noite)

> **Para outra IA ou novo chat (OpenCode):** anexe este arquivo, o `PROMPT-MESTRE-ABSORCAO-FUNCIONAL-ESTRUTURADA-rev4.md`, `INTEGRACAO_VITACAD.md`, `BLOCO_IV_VIAS_SINALIZACAO.md`, `PENDENCIAS_VitaCAD.md`, `ROTEIRO.md` e a pasta `VitaCAD_ref/` (`00_INDICE.md` de 08/12 22:00, `01_SIMBOLOS.md`, `02_COMANDOS.md`, `03_NOMES.json`, `04_TESTES.md`, `05_COMPAT_AUTOCAD.md`/`.csv`, `06_COMANDOS_VITACAD.csv`, `MANIFEST.json`, `CODIGO_01..05.txt`).
> Primeira mensagem sugerida: **"Leia o handoff #5 e o prompt mestre rev. 4. Confirme o estado (seção 5) e proponha a próxima fase (seção 8). Não gere arquivos antes da minha autorização."**
> Este documento **substitui o handoff #4** (que fica como histórico das fases até 05/12: bloco 1, bloco 2, CogoPoints D2, Point Style) e, na prática, os #1–#3.
> Idioma: português do Brasil. Usuário: desenvolvedor do VitaCAD (CAD 2D, Python + PySide6, Windows, topografia/georreferenciamento e projeto viário).

---

## 1. Produto e decisões inegociáveis
- **VitaCAD 1.0**: CAD 2D no estilo AutoCAD 2008 Classic com módulos Topo, Topo2, Legal, SIG, Dimensor, Fase3 (campo/vias), Fase4 (CAD avançado), RTK/GNSS, CogoPoints (D1–D3), Point Style, **Vias e Sinalização (Bloco IV)** e assistente de IA local (llama.cpp).
- **DXF é o formato nativo** do desenho técnico e **não pode ser alterado**; **GeoPackage é complemento opcional** (ponte DXF↔GPKG, camadas genéricas, pontos com atributos).
- **UUID por entidade** (XDATA no DXF R12) + proveniência. Cálculos técnicos são **determinísticos**; a IA nunca calcula.
- **Não invasividade**: código que funciona não é reescrito. Capacidades novas entram como módulos novos com `install(win)`; edições em arquivos existentes só por **âncora exata**, mínimas e reversíveis (`aplicar_<tag>.py`).
- Regras de arquitetura (`prompt_opencode_vitacad.md`): `model/` não importa Qt; dependências `ui → core → adapters → model`; canetas cosméticas; nada de `sleep`/`processEvents` na UI; mutações do modelo via `commands.push_undo()`/`pop_undo()`; nunca `\n` literal em código gerado por script. **`cad_viewport.py` é núcleo protegido** (única edição: flag `pick_only`, 4 linhas).
- Normas de tráfego/sinalização: **só brasileiras** (CTB, CONTRAN, DNIT, ABNT; MBST Vol. I–IX). Fora de escopo: QGIS/AutoCAD como dependência, fotogrametria, nuvem obrigatória, certificação jurídica, IFC.

## 2. Ambientes
**Usuário (Windows):** Python 3.15.2, PySide6 6.12.1, shapely 2.2.0, pyproj 3.8.0, numpy 2.5.5, llama_cpp 0.3.38, pyserial 3.5, pytest 9.2.0; **`ezdxf 1.4.5` aparece no índice de 08/12** (usado só em `extensions/gerador_plantas_topograficas.py`; **não presumir** para o núcleo). **Ausentes:** `reportlab`, `python-docx`, `laspy`. Projeto em `E:\Novo CAD pessoal\VitaCAD_OpenCode - Perplexity`.

**Assistente (sandbox):** reinicia a cada mensagem do usuário (arquivos, variáveis e ZIPs somem: **reconstruir e entregar ZIP no mesmo turno**). Python 3.12, **sem PySide6** (testar UI com stubs/AST ou `conftest` com módulos falsos). Anexos em `/home/user` (cwd), **nomes repetidos** podem trazer versões antigas: conferir tamanho e usar `search_files_v2` (conector `files`) para trazer a versão nova; os arquivos staged só chegam ao disco **no turno seguinte**. **Saídas de ferramenta enormes travam o contexto:** imprima pouco e **nunca use `search_files` nos `CODIGO_NN.txt`** (saída enorme e sem pontuação — travou de novo em 08/12); leia `.md` por `read_file` e extraia código por programa.

**Reconstruir o projeto no sandbox** (os `CODIGO_NN.txt` trazem os arquivos *sem comentários/docstrings*, em blocos `#### FILE <caminho> | ENXUTO ... | sha1 ...` até `#### END FILE <caminho>`):
```python
import re, os, glob
files = {}
for f in sorted(glob.glob('CODIGO_0*.txt')):
    t = open(f, encoding='utf-8').read().replace('\r\n', '\n')
    for m in re.finditer(r'#### FILE (\S+) \| [^\n]*\n(.*?)#### END FILE \1', t, re.S):
        files[m.group(1)] = m.group(2)
# gravar *.py em /home/user/proj/<caminho>; conferir tamanhos/sha1 contra 00_INDICE.md (versões repetidas!)
```
Âncoras de patch devem ser **trechos de uma linha**. Para validar um patch que depende de outro ainda ausente do CODIGO local, simular as edições anteriores no `main.py` do sandbox. A suíte roda no sandbox sem PySide6 (testes de janela Qt real são pulados).

## 3. Protocolo de trabalho com o usuário
1. Trabalho **em fases/blocos**; o usuário autoriza ("siga com o bloco X"). **Não gerar arquivos antes da autorização**, exceto correção/diagnóstico de algo recém-entregue (o usuário cola o log e espera a correção).
2. Entrega padrão: **ZIP** com arquivos novos + `aplicar_<tag>.py` (`--check`, âncoras exatas de uma linha, idempotente, backup `.bak.<tag>`, `--reverter`, gravação atômica, `.log`, compila o resultado, preserva CRLF) + `tests/test_*.py` + `PATCH_<tag>.md`. Correções que só sobrescrevem arquivos próprios podem sair sem aplicador, dizendo claramente.
3. Sempre dizer **o que foi validado e o que não foi** (especialmente PySide6 real e AutoCAD real). Validar sobre o código reconstruído, rodar a suíte inteira antes/depois, provar que os testes novos falham sem o patch, testar idempotência e reversão.
4. Respostas diretas, em PT-BR, sem resumo redundante. Quando o usuário colar `pytest`, dar causa provável e correção mínima. Quando colar o log da linha de comando, **ler cada linha como evidência**.
5. Quando ele atualiza o Drive ("atualizei os arquivos"), verificar por `search_files_v2` e ler os novos `00_INDICE.md`, `05_COMPAT_AUTOCAD`, `06_COMANDOS_VITACAD` e os `.md` de continuidade.
6. **Lições obrigatórias (acumuladas):** (a) identificadores vêm de leitura direta ou `03_NOMES.json`, nunca de busca por trechos nem de memória; (b) teste com objeto falso usa os nomes reais, e módulo novo ganha teste que confere os nomes no código-fonte; (c) não engolir exceções — erro vai para a linha de comando/stderr; (d) wrapper que troca desenho/cálculo cai no original se falhar; (e) todo módulo novo traz comando de diagnóstico; (f) **não afirmar causa de defeito visual sem dado** — hipótese + diagnóstico + correção defensiva; (g) **confirmar com o usuário os valores que a extração de PDF perde** (símbolos ≤ < ≥ dos quadros do MBST) antes de codificar; (h) **antes de chamar de bug, conferir o padrão do comando** (ex.: `VIA GERAR` só desenha hachura com `HATCH=ON`).

## 4. Arquitetura e padrões de extensão
- **Pastas:** `model/` (geometria e dados), `core/` (comandos e operações; `command_manager` e a cadeia `commands_ext → fase3 → fase4 → ext_commands`; survey/topo2/legal/dimensor2; osnap*; pedit*; gpkg*; rtk*; cogo*; point_style; basemaps*; cmd_suggest; preview_shapes; qsave_ops; area_fillet_*; dxf_*; hnor_*; **via_cmd, via_hatch_faixas, via_sinal_cmd, via_sinal_diag**), `ui/` (janelas e `install(win)`; `main_window*.py`; **via_dialog, via_quant_ui**), `adapters/scene_adapter.py`, `assistant/`, `extensions/`, `GNSS/`, `tests/`.
- **`main.py`** instala módulos opcionais em blocos `try/except` antes de `win.show()`; cada pacote entra num bloco com a marca `# <tag>`. Ordem relevante: `hnor_cmd` → `dxf_appid` → `dxf_labels` (+comando) → `dxf_tables` + `dxf_check` → `dxf_hatch` → `dxf_labels2000` (**por último entre os DXF**); depois `via_cmd` → `via_dialog` → `via_hatch_faixas` → `via_quant`/`via_quant_ui` → `via_sinal_cmd` → **`via_sinal_diag` (por último: embrulho mais externo de `cm.start`)**.
- **Padrão de comando** (modelos: `core/pedit_cmd.py`, `core/area_fillet_cmd.py`, `core/cogo_cmd.py`, `core/via_cmd.py`): `install(win)` guarda `o_start` e embrulha `cm.start` (e, se há sessão interativa, `submit/on_point/_confirm_command/_finish/on_selection`, **reconectando os sinais**); idempotente (flag `_xxx_installed`); comandos com argumentos entram em `core.space_rules.ARG_COMMANDS`; todo comando entra num `*ALIASES` ou em `core/cmd_catalog_extra.EXTRA_COMMANDS`. Subcomandos de texto (como `VIA ...`) são tratados direto no `start` do wrapper.
- **Entidade:** `model.entities[eid]` (`kind`: line, circle, arc, polyline, text, hatch, dimension, insert, point; `.points`, `.radius`, `.closed`, `.layer`, `.uid`, `.drawz`…). Hachura: `model.hatch(pts, "SOLID", 45.0, 5.0)`. Camada: `model.add_layer(nome, cor)`/`model.current_layer`. Mutação: `cm.push_undo()` → alterar → `adapter.add(eid)` → `cm._finish(msg)`.
- **`SceneAdapter`**: `items: dict[eid → itens Qt]`, `selected`, `add(eid)`, `refresh(ids)`, `rebuild()`, `sync()`; `_build` pula entidades de camada oculta/congelada; `_build_one` não conhece `point` (o Point Style roteia).
- **Nomes reais confirmados:** painel Propriedades em `win._vc_props_panel`/`ui/propsboard._find_panel`; `ui/file_ops.install` cria `win._hooks` e `_hook(win, nome, ...)` (`after_new`, `before_import`, `after_import`, `after_save`); `core/doc_ops.blank_model` preserva atributos que não existem no `__init__` (exceto `dxf_units`); `core/via_cmd` expõe `estado(model)` → `(vias, secoes)` (ler os nomes dos atributos do modelo em `core/via_cmd.estado`), `kv`, `_camada(model, nome, cor)` (cria `VIA_<nome>`), `_sincronizar(win, ids)`, `executar(win, rest)`, `HELP`; `model/via_param.py`: `Lado`, `Secao`, `padroes()`, `gerar(...)`, `deslocar(pts, d)` (**d positivo = direita do traçado**), `largura_linha(tipo, v)`, `MARCAS`, `validar`; `model/via_quant.py`: `CHAVES`, `ORDEM`, `gerar_res`, `quantificar_modelo`, `totais`, `texto_totais`.
- **Dados da via em `model.vias[nome]`** (persistem em `VIA SALVAR`): `eixo`, `secao`, `raio`, `passo`, `lbo`, `hatch`, `alcas`, `placas`, `tipo`, `placa_larg`, `afast`, `ids` (não persistir), `sinal` (config de `VIA SINAL`; os **desenhos das marcas não são persistidos** — ficam em `model.via_sinal_ids`).

## 5. Estado vigente (09/12/2026, noite)

### 5.1 Concluídos e validados (suíte: 1487 passed, 2 skipped, 0 failed)
- Blocos I, II, III (CogoPoints D3/hgeoHNOR)
- Série compatibilidade DXF com AutoCAD real (R12, R2000, nativo — HATCH group code 98 corrigido em `dxf_hatch2`)
- Limpeza da suíte (`aplicar_limpeza_testes.py`: PySide6 falso não contamina mais)
- **Bloco IV completo** (IV-A a IV-G): vias paramétricas, eixo ponto a ponto (`VIAEIXO`), todas as marcas horizontais MBST Vol. IV, biblioteca de placas MBST Vol. I–III e VIII (`VIA PLACA`), quantitativos/orçamento (`VIAQUANT`), interseções/swept path/semáforo/DVP/DVU/LOS (`model/trafego.py` reescrito), persistência DXF/GPKG com UID e reaplicação automática `VIA SINAL`
- **Bloco V completo** (09/12): integração `assistente_cad_suite` (9 tools, 28 blocos nativos, DSL renderer, decision_log, 35 testes)
- **Bloco VI completo** (09/12): dicionário de ajuda `AJUDA/HELP` com modo/exemplo para todos os comandos, `AJUDA LACUNAS`, 23 testes de cobertura
- **MMQ** (09/12): 3 falhas corrigidas — unidade σ do azimute em segundos, peso azimute corrigido, Baarda com σ a priori — 4/4 testes passando
- **Fase 0 (P0-P2) — Estabilização repositório**: `.gitignore` completo, `archive/` com 161 artefatos históricos, `requirements-*.txt` por domínio, `DIAG SISTEMA` (75 módulos), `tools/healthcheck.py`, `README` + `docs/INDICE.md` navegável
- **Bloco 4 (10/12) — Comandos 2D edição estilo AutoCAD**: `BREAK`, `CHAMFER`, `ARRAY`, `LENGTHEN`, `DIVIDE/MEASURE`, `POLYGON`, `JOIN` — todos com `_ops.py` + `_cmd.py`, sessão + fantasma + `pick_only`, `current_layer` fix, `chamfer_ops` dist=0 junta no canto, `point_on_segment` fix
- **CPOINT bug fix (10/12)**: `_next_name()` — `NOME=exato` usa nome exato (auto-numera se conflitar), `PREFIXO=prefixo` usa prefixo com auto-numeração (comportamento anterior), help/prompt atualizados
- **Importador DXF R2000 — Terminadores DIMSTYLE (10/12)**: parsing tabela DIMSTYLE na seção TABLES, leitura grupos 170-176 + XDATA VitaCAD (`VITACAD_COGO`), mapeia nomes bloco AutoCAD → terminadores VitaCAD, cria estilo se não existir

### 5.2 Bloco VII — Fila técnica herdada (tudo CONCLUÍDO em 09/12)
| Item | Status | Detalhes |
|---|---|---|
| 2G-2b PPP produtos precisos (IBGE) | ✅ CONCLUÍDO | Template `GNSS/f9p_ppp_ibge.conf` |
| 2G-3 Importação .pos → pontos | ✅ CONCLUÍDO | Comando `RTK POSIMP`, 12 testes |
| 2G-4 RTK tempo real (NTRIP) | ✅ CONCLUÍDO | `core/rtk_ntrip.py`, cliente NTRIP + streaming, `RTK TEMPOREAL` |
| DXF R2000 cota pelo estilo | ✅ CONCLUÍDO | Exporta todos os DIMSTYLE da biblioteca |
| Terminadores DAN/DCO/DBA/DOR | ✅ CONCLUÍDO | Campos 170-178 na tabela DIMSTYLE + XDATA |
| Estilos de cota no DXF | ✅ CONCLUÍDO | Exportação completa + importação múltiplos DIMSTYLE |
| Aviso QFont | ✅ CONCLUÍDO | Correção defensiva em `ui/calculator.py` |
| Modo de projeto DXF/GIS/Híbrido | ✅ CONCLUÍDO | `core/project_mode.py` + hook `after_new` |
| Estilos de ponto no DXF/GPKG | ✅ CONCLUÍDO | `$PDMODE`/`$PDSIZE` via biblioteca Point Style |
| MMQ (3 falhas) | ✅ CONCLUÍDO | Corrigido: σ azimute em segundos, peso, Baarda σ a priori |

### 5.3 Pendências de validação pelo usuário (sem código novo)
1. `python -m pytest tests -q -rs` — confirmar 0 falhas (atual: 1487 passed, 2 skipped)
2. Abrir no AutoCAD uma via com `VIA GERAR HATCH=ON` + `VIA SINAL` + swept path (`DXFCHECK` antes)
3. Reabrir DXF R12/2000/nativo com rótulos CogoPoints — confirmar que **não duplicam**
4. Relatar `VIA JANELA` e `VIAQUANT` (janela de quantitativos)
5. Atualizar `AGENTS.md`, `INICIAR_SESSAO_OPENCODE.md`, `.opencode/commands/vitacad-retomar.md` para handoff #5 / prompt rev. 4; limpar cópias velhas em `docs/continuidade/` e `overlay/`

### 5.4 Pendências restantes (prioridade média/baixa)
| Item | Prioridade |
|---|---|
| DXF R2000 — validação completa no AutoCAD real | Alta |
| Importador DXF — leitura múltiplos DIMSTYLE (R2000 `dxf2000.py`) | Média |
| Estilo de ponto gravado dentro do DXF/GPKG (além de PDMODE/PDSIZE) | Baixa |
| Cosméticos D3: UF em branco no `HGEOHNOR VALIDAR` | Baixa |
| Exportação memorial PDF (`QTextDocument.print`) | Baixa |
| `polish_1d`, `gpkg_blocks`, `rtk_2g1` | Baixa |

## 6. Compatibilidade DXF com o AutoCAD real (série 07–09/12) — concluída
| Ordem | Pacote | Sintoma | Correção | Situação |
|---|---|---|---|---|
| 1 | `dxf_layer_fix2` | R2000: `Did not receive PlotStyleName` | `LAYER` 390 + `OBJECTS` | aplicado |
| 2 | `dxf_appid` | R12: `Invalid application name` | XDATA `VITACAD_COGO` com APPID | aplicado |
| 3 | `dxf_labels` | R12 só `POINT` | `TEXT` + `$PDMODE/$PDSIZE` + `DXFPONTOS` | confirmado |
| 4 | `dxf_tables` + `dxf_check` | R2000: `Missing SymbolTable:VIEW` | 9 tabelas, handles, `$HANDSEED` | aplicado |
| 5 | `dxf_hatch` | R2000: `expected group code 72` | Gramática HATCH (92=1, 93=n, 72=1, 97=0, 47, 98) | aplicado |
| 6 | `dxf_labels2000` | R2000 sem texto ponto | `TEXT` por CogoPoint | confirmado |
| 7 | `dxf_hatch2` | R2000: `expected group code 98` | Remove grupo 47 edge-based | aplicado |

Regras: R12 todo `1001` precisa APPID; R2000 exige `LAYER`+390, `OBJECTS`, 9 tabelas, handles únicos, `$HANDSEED`. AutoCAD informa **um erro por vez** com linha; cada erro vira regra do `DXFCHECK`.

## 7. Comandos (referência; ver `06_COMANDOS_VITACAD.csv`)
Desenho/edição: `L PL C REC A H BH E M CO RO MI O TR EX Z U REDO RE DI DIM DLI DAL DRA DDI`, `PE/PEDIT`, `MULTIPLE`, `S`, `F`, `SC`, `MA`, `AL`, `ML`, `B`, `I`, `X`, `LA`, `PR`, `LI/LIST`, `AREA/AA`, `PERIM`, `BREAK`, `CHAMFER`, `ARRAY`, `LENGTHEN`, `DIVIDE/MEASURE`, `POLYGON`, `JOIN`. Seleção/ordem: `DRAWORDER/DR`, `HATCHTOBACK`, `TEXTTOFRONT`, `SELFILTER`. Arquivo: `NEW`, `OPEN`, `SAVE/SAVEAS/DXFOUT`, `QSAVE`, `PRINT`. Topo/Legal/GNSS/GPKG/CogoPoints/Point Style como no handoff #4 (seção 7). **D3/DXF:** `HGEOHNOR CARREGAR|VALIDAR|APLICAR|CONVERTER|STATUS|LIMPAR`, `DXFPONTOS`, `DXFCHECK`.
**Vias (Bloco IV):** `VIA SECOES | SECAO nome BASE=… | VALIDAR | NORMAS | GERAR NOME= SECAO= [RAIO= PASSO= LBO= HATCH=ON ALCAS= PLACAS= TIPO=URBANA|RURAL PLACALARG= AFAST=] | REGERAR | APAGAR | LISTA | ALCAS [CSV=] | SALVAR arq.json | CARREGAR arq.json | DIAG | JANELA`; **`VIA SINAL <via> [EIXO=LFO-1|LFO-2|LFO-3|NENHUMA] [LMS=LMS-1|LMS-2|NENHUMA] [LBO=ON|OFF] [CAD=t/e] [CADLIVRE=ON] [AJUSTAR=ON]`, `VIA SINAL <via> APAGAR`, `VIA SINAL LISTA|AJUDA`, `VIA SINAL DIAG`, `VIA SINAL REFRESH`**. Pré-requisito: polilinha do eixo selecionada no `GERAR`. `VIA APAGAR` apaga também as marcas; `VIA REGERAR` **não** redesenha as marcas nem aceita `HATCH`.

## 8. Próximos passos (pedir autorização antes de gerar)
1. **Confirmar no usuário** (seção 5.3)
2. **Higiene docs** (seção 5.3 item 5) + `python condensar_vitacad.py --compat --zip` → subir `VitaCAD_ref/`
3. **Itens prioridade média/baixa** (seção 5.4) — validação AutoCAD real, importador DXF terminadores/DIMSTYLE, cosméticos D3

## 9. Descobertas técnicas (não redescobrir)
- **Mocks:** `from pacote import modulo` lê atributo do pacote; substituir: `monkeypatch.setitem(sys.modules, ...)` **e** `monkeypatch.setattr(pacote, ...)`. **Python 3.15:** nunca `None` em `sys.modules["PySide6"]`; proteger falha com `try/except BaseException`. **Módulos PySide6 falsos contaminam:** usar real quando instalado (`tests/test_no_pyside_stubs.py`).
- Sinais viewport/CLI ligados a métodos de `cm`: reconectar ao embrulhar. `file_ops.pick_window` desconecta/recoloca `cm.on_point`.
- `SceneAdapter._build` pula camada oculta/congelada; `adapter._build_one = fn` tem prioridade (técnica `route_points`); patches por nome normalizado.
- `SurveyPoint`/`add_survey_point` (legado) coexistem com CogoPoint (`kind="point"` com `cp`). Estilo px usa `ItemIgnoresTransformations`; rótulos `auto` somem acima de `auto_limit` (100).
- GeoPackage: `application_id=0x47504B47`, `user_version=10300`; registrar `ST_*` para R-tree. Qt: QSS em px; aviso `registerTimer 20 ms` é do Qt/Windows. Rede (basemaps/SIGEF) desligada por padrão. RTK: `sys=GE`; 1 Hz; não promover FLOAT/SINGLE a FIX. Assistente: GBNF só letras/dígitos/hífen.
- **DXF:** R12 sem handles; R2000/nativo: handles `C`–`F` plotagem; gerados de `0x101` (R2000) e `0x301` (nativo); `HATCH` junto com `LWPOLYLINE` do contorno.
- **Vias:** `deslocar(pts, d)` com `d>0` = direita do traçado; lados `D`/`E`; linhas em `res.linhas` (`EIXO`, `D:DIV_FAIXA_n`, `D:BORDA_PAV`…); marcas = hachuras `SOLID` em `VIA_SH_LFO/LMS/LBO` (LFO amarelo `#FFC800`, LMS/LBO branco); LBO centrada a `lbo + largura/2`; traço final ≥ 50% ou `AJUSTAR=ON`. Curva fechada pode autointersectar lado interno (aviso em `VIA GERAR`).
- **PDFs MBST:** `search_files` perde pontuação e símbolos ≤ < ≥; tabelas cadência legíveis; **cortes de velocidade confirmados pelo usuário no PDF**.
- **Referências úteis:** CapCad (ajuste espaçamento, visibilidade LFO-2/3/4, inventário placas com ação, contraste tarja preta, quantitativos por km) — backlog em `BLOCO_IV_VIAS_SINALIZACAO.md`.