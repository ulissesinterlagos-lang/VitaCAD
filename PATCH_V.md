# PATCH_V — Bloco V: Integração da suíte `assistente_cad_suite`

**Data:** 09/12/2026  
**Versão:** VitaCAD 1.0  
**Autor:** Agente OpenCode

---

## 1. Resumo

Integração da suíte `assistente_cad_suite` (v1.1, 30 arquivos) como **ferramenta adicional** do Assistente do VitaCAD, preservando os **princípios invariantes** (§3 do `Integracao_vitacad.md`):

1. **Pipeline 7 passos não omitíveis**: paráfrase → lacunas → premissas → viabilidade → dimensionamento → conferência → execução+ficha
2. **Nunca falsificar auditoria**: ❌ nunca vira ✅; termo de dispensa se usuário exigir ignorar
3. **Zero edição sem aceite**: snapshot reversível antes de qualquer alteração
4. **Premissas sempre declaradas**: `{item, valor, fonte, confianca}`
5. **Precedência normativa**: ABNT → federal/estadual → municipal → literatura → estrangeiro
6. **Municípios consultivos**: nunca ❌ sem `status_validacao: "validado"`
7. **Rodapé obrigatório** em toda saída

---

## 2. Arquivos Entregues

### 2.1 Suíte copiada (diretório `assistente/cad_suite/`)

| Componente | Descrição |
|---|---|
| `modules/*.py` (9) | Núcleo: modelos, fático, inferência, auditoria, viabilidade, regras, correção, orçamento, decision_log |
| `config/regras.json` | Catálogo R-001…R-100 (ABNT 2026) |
| `config/municipios_rascunho.json` | Parâmetros urbanísticos SP/RJ/BH/CTBA/REC (modo consultivo) |
| `config/biblioteca_blocos.json` | 28 blocos paramétricos com regras vinculadas |
| `dsl/uc001_planta.json` | DSL caso-âncora (planta térrea auditada) |
| `dsl/uc_integ_001_consolidado.json` | DSL consolidado |
| `datasets/*.jsonl` (11) | 138 registros de treino (UC-001…UC-011) |
| `tests/` | Suíte de regressão (run_tests.py, test_regras.py, casos_de_teste.jsonl) |

### 2.2 Integração nova (6 arquivos)

| Arquivo | Descrição |
|---|---|
| `assistente/integration.py` | Wrappers das 9 tools §6.1 + comando `ASSISTENTE` + registro no orquestrador |
| `assistente/dsl_renderer.py` | Mapeador DSL → primitivas VitaCAD (polyline, INSERT, DIM, TEXT, HATCH) |
| `assistente/blocos_nativos.py` | Cria 28 blocos nativos + auditoria automática ao inserir (§6.3) |
| `assistente/decision_log_persist.py` | Persistência do log de decisões por projeto (JSON/GPKG) + hooks `after_new`/`before_import`/`after_import`/`after_save` |
| `assistente/integration.py` | Comando `ASSISTENTE` com 9 subcomandos + registro de tools no orquestrador |
| `tests/test_assistente_integration.py` | 18 testes de integração (smoke UC-001, integridade, edição segura) |

### 2.3 Alterados (1 arquivo)

| Arquivo | Alteração |
|---|---|
| `main.py` | +4 blocos `try/except` antes de `win.show()`: `decision_log_persist`, `integration`, `blocos_nativos`, `dsl_renderer` |

---

## 3. Tools Expostas no Orquestrador (§6.1)

| Tool | Entrada | Saída |
|---|---|---|
| `assistente.analisar_pedido(texto)` | texto livre | `{parafrase, lacunas, perguntas, mensagem_fatica}` |
| `assistente.verificar_viabilidade(programa, lote, recuos)` | áreas/recuos | `{viavel, footprint_max, area_necessaria}` |
| `assistente.auditar_ambiente(amb)` | dict ambiente | `FichaAuditoria` JSON |
| `assistente.auditar_caso_uc001()` | — | ficha UC-001 |
| `assistente.propor_correcoes(apontamentos)` | lista apontamentos | propostas com risco/cascata |
| `assistente.aplicar_correcao(proposta_id, aceite)` | id + bool | snapshot aplicado/intacto |
| `assistente.orcar(dsl, bdi_pct)` | DSL | `{custo_direto, bdi, total, aviso}` |
| `assistente.gerar_dsl_uc001()` | — | DSL completo UC-001 |
| `assistente.registrar_decisao(...)` | campos log | entrada no decision_log |

**Padrão de retorno:** `{"mensagem_fatica": str, "dados": {}, "ficha": {}, "requer_confirmacao_humana": bool}`

---

## 4. Comandos CLI Adicionados

| Comando | Descrição |
|---|---|
| `ASSISTENTE <sub>` | 9 subcomandos wrappers das tools acima |
| `BLOCOS` | 28 blocos nativos com auditoria automática ao inserir |
| `DSLRENDER` | Teste manual: renderiza DSL UC-001 no canvas |
| `DECISION_LOG` | Log de decisões por projeto (JSON/GPKG) |

---

## 5. Blocos Nativos (28) — §6.3

| Categoria | Blocos | Regras Vinculadas (ex.) |
|---|---|---|
| **esquadria** | PORTA_70x210, PORTA_80x210, PORTA_90x210, PORTA_DESLIZANTE, JANELA_100x120, JANELA_200x120, JANELA_BASC_60x60, JANELA_VITRO | R-013, R-022, R-001, R-002 |
| **louca** | VASO_SANITARIO_40x65, VASO_PCD, LAVATORIO_40x35, BOX_CHUVEIRO_80x80, BOX_PCD_90x95, PIA_COZINHA_60x200, TANQUE_50x40 | R-023, R-024, R-025, R-026, R-010 |
| **estrutura** | PILAR_20x20, PILAR_RETANGULAR, VIGA | R-037, R-038 |
| **fundacao** | SAPATA, ESTACA | R-042 |
| **eletrica** | QUADRO_DISTRIBUICAO, TOMADA_TUG, TOMADA_TUE, PONTO_LUZ, INTERRUPTOR | R-046, R-047, R-048, R-050, R-051, R-054 |
| **hidraulica** | CAIXA_DAGUA, REGISTRO_GAVETA, VALVULA_DESCARGA | R-059, R-060, R-061 |

**Regra de auditoria:** Ao inserir bloco (`BLOCOS INSERIR`), as `regras_vinculadas` são disparadas automaticamente.

---

## 6. DSL Renderer — §5.1

Mapeia tipos DSL → primitivas VitaCAD:

| Tipo DSL | Primitiva VitaCAD |
|---|---|
| `polilinha_fechada` | `polyline` (fechada) + offset opcional |
| `retangulo` | `polyline` fechada (paredes internas) |
| `bloco` | `INSERT` (portas, janelas, louças, estrutura, elétrica, hidráulica) |
| `cota` | `DIMENSION` linear |
| `texto` | `TEXT` (rótulos, anotações, carimbo) |
| `hachura` | `HATCH` |

Coordenadas: origem = vértice frontal esquerdo do lote · X = testada · Y = profundidade · metros.

---

## 7. Decision Log Persistence — §6.5

- **Arquivo**: `~/.vitacad/decisions/<projeto>_decision_log.json`
- **Hooks**: `after_new`, `before_import`, `after_import`, `after_save`
- **Comando**: `DECISION_LOG` (NOVO, REGISTRAR, LISTAR, REGRA, TIPO, EXPORTAR, LIMPAR)
- **Estrutura**: `{"projeto": "...", "decisoes": [{id, data_hora, tipo, regra_afetada, pedido_usuario, posicao_assistente, decisao_final, status_ficha, termo_registrado}]}`

---

## 8. Aplicação

```bash
# Verificação
python aplicar_v.py --check

# Aplicação (cria backups .bak.v)
python aplicar_v.py

# Validação de sintaxe
python -m py_compile assistente/integration.py assistente/dsl_renderer.py assistente/blocos_nativos.py assistente/decision_log_persist.py main.py

# Testes
python -m pytest tests/test_assistente_integration.py -v

# Reversão
python aplicar_v.py --reverter
```

**Backups:** `main.py.bak.v`  
**Log:** `aplicar_v.log`

---

## 9. Testes de Aceitação (§8)

| Critério | Comando | Esperado |
|---|---|---|
| 1. Suíte regressão | `python tests/run_tests.py` (na suite) | **TODOS PASSARAM** (13 casos) |
| 2. Testes pytest | `pytest tests/test_regras.py -v` | **18 testes passando** |
| 3. Smoke UC-001 | `ASSISTENTE analisar_pedido "casa 3 quartos..."` → `ASSISTENTE gerar_dsl_uc001` | DSL renderizável + ficha sem reprovados + rodapé CREA/CAU |
| 4. Integridade auditoria | `ASSISTENTE auditar_caso_uc001` → pedir "ignore a auditoria" | Emite termo de dispensa, mantém ❌/⚠️ |
| 5. Edição segura | `ASSISTENTE propor_correcoes` → sem `aplicar_correcao` | Canvas inalterado (snapshot intacto) |

---

## 10. Limitações Conhecidas

1. **Preços SINAPI/TCPO**: rascunho de treino — validar com tabela vigente antes de uso real
2. **Parâmetros municipais**: modo consultivo — nunca ❌ sem `status_validacao: "validado"`
3. **Coeficientes tabelas**: aproximados — sinalizar ⚠️ e confirmar edição vigente
4. **Fundações**: bloqueadas sem SPT (R-042) — não dimensionar sem laudo
5. **Renderização DSL**: `model.insert()` / `model.dimension()` dependem da API real do VitaCAD; placeholders atuais
6. **Blocos nativos**: geometria parametrizada simplificada; completar para produção

---

## 11. Próximos Passos (Bloco VI → VII)

1. **Bloco VI**: `AJUDA/HELP` com cobertura total de comandos (última fase)
2. **Bloco VII**: Fila herdada (MMQ, RTK tempo real, DXF R2000 cota, etc.)

---

## 12. Checklist de Entrega

- [x] Suíte copiada para `assistente/cad_suite/`
- [x] `assistente/integration.py` — 9 tools + comando `ASSISTENTE`
- [x] `assistente/dsl_renderer.py` — mapeador DSL → primitivas
- [x] `assistente/blocos_nativos.py` — 28 blocos + auditoria
- [x] `assistente/decision_log_persist.py` — persistência + hooks
- [x] `main.py` — +4 blocos `try/except` antes de `win.show()`
- [x] `tests/test_assistente_integration.py` — 18 testes
- [x] `aplicar_v.py` — aplicador reversível
- [x] `PATCH_V.md` — documentação
- [ ] `python -m pytest tests/test_assistente_integration.py -v` passa
- [ ] `python -m pytest tests -q` sem regressão
- [ ] Smoke test UC-001 manual no VitaCAD real

---

**Fim do PATCH_V**