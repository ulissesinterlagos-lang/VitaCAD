# VitaCAD - Assistente local (Fase 5)

## Premissa
O assistente e um **roteador de ferramentas**, nao um gerador de texto. Ele nunca
escreve geometria, nunca calcula de cabeca e nunca assume valor. Toda tarefa e
executada por uma ferramenta do VitaCAD ou pela calculadora restrita do Python.

## Alvo de hardware
Referencia: **4 GB de RAM/VRAM e CPU 6 cores**.

| Classe de modelo | RAM aprox. | VRAM aprox. | n_ctx | Indicado para |
|---|---|---|---|---|
| 1.0-1.6B Q4_K_M | 1.1 GB | 1.4 GB | 2048 | **alvo (4 GB / 6 cores)** |
| 3B Q4_K_M | 2.0 GB | 2.4 GB | 3072 | 4.5 GB+ |
| 3-4B Q5_K_M | 2.9 GB | 3.4 GB | 4096 | 6 GB+ |
| 7B Q4_K_M | 4.4 GB | 5.2 GB | 4096 | 8 GB+ |

Tamanhos **aproximados**. O VitaCAD **nao baixa modelos**: o usuario aponta um
arquivo `.gguf` local. A sonda (`Sondar hardware`) sugere classe, `n_ctx`,
`n_threads = cores - 1` e `n_gpu_layers`.

Sem `llama-cpp-python` o assistente funciona pelo **motor de regras** deterministico.

## As quatro travas anti-alucinacao
1. **Gramatica GBNF** (`prompts.build_grammar`): a decodificacao so pode produzir
   uma ferramenta do catalogo, `_clarify` ou `_unsupported`, com tipos corretos.
2. **Schema estrito** (`contract.validate`): tipo, faixa, enum, obrigatoriedade,
   argumento desconhecido. Nada executa com erro.
3. **Ledger de procedencia** (`contract.Ledger`): argumento com papel `fact`
   precisa existir no texto do usuario, no contexto, em resultado anterior ou ter
   sido calculado por `python_calc`. Senao: `FABRICATED_VALUE` -> bloqueado.
4. **Referencia viva**: `entity_id`, `point_name`, `parcel_key`, `layer` sao
   verificados no modelo em tempo de validacao.

### fact versus setting
- `fact`: coordenada, distancia, azimute, cota, area. **Exige procedencia.**
- `setting`: altura de texto, passo, escala, offset, fuso, datum. Tem **default
   declarado** e faixa; e parametro de apresentacao, nao afirmacao sobre o mundo.

Essa separacao e o que permite operar sem travar e sem inventar.

## Fluxo
```
pedido -> contexto factual -> ledger -> decisao (regra ou modelo)
       -> schema + procedencia + refs -> [reparo ate 2x]
       -> leitura: executa | mutacao: PREVIEW -> Aplicar/Descartar -> undo
       -> auditoria + ledger atualizado
```

## Exemplos pedidos
| Pedido | Ferramenta | Observacao |
|---|---|---|
| "desenhar tabela com nomes, coordenadas, azimutes e distancias dos segmentos" | `draw_segment_table` | exige polilinha selecionada; sem selecao -> `_clarify` |
| "converter coordenadas de UTM para Geografica" | `utm_to_geographic` | exige E, N e fuso no pedido; sem eles -> `_clarify` |

## Catalogo (33 ferramentas)
Consulta: drawing_stats, list_layers, get_selection, entity_info, list_points,
list_parcels, measure_segment, azimuth_between, distance_between, polygon_metrics.
Conversao: utm_to_geographic, geographic_to_utm, python_calc.
Desenho: draw_segment_table, draw_point_table, draw_parcel_table,
draw_memorial_text, draw_north, create_point, create_polyline, create_line,
dimension_between, hatch_entity.
Topografia: traverse_from_points, contours_from_surface, volume_platform.
Legal: closure_diagnostic, overlap_check, subdivision_check.
Exportacao: export_dxf, export_points, export_ods.

A aba **Ferramentas** mostra o schema JSON de cada uma e a gramatica gerada.
A aba **Contexto** mostra exatamente o que sera enviado e o aviso de orcamento
de tokens. A aba **Auditoria** registra origem, args, status e procedencia.

## Ajuste de contexto para modelos pequenos
- Perfil `minimo`: selecao 4, sem pontos/matriculas, orcamento 900 tokens.
- Perfil `padrao`: selecao 8, pontos 12, matriculas 8, orcamento 1600.
- Perfil `detalhado`: orcamento 3000 - **nao recomendado** para 1-3B.
- `temperature = 0.0`, `max_tokens = 320`, gramatica ON, `max_repair = 2`.
- Regras R1-R8 sao **travadas**; notas do operador nao as alteram.

## Limites declarados
- Nenhum download de modelo, nenhuma chamada de rede.
- `python_calc` aceita apenas aritmetica e funcoes matematicas da lista branca;
  sem import, atributo, subscript, lambda ou compreensao.
- Conversao geodesica, SIG, MDT e ODS dependem dos modulos das fases anteriores;
  a ferramenta retorna erro explicito se o modulo nao estiver instalado.
- O motor de regras cobre intencoes comuns em PT-BR; fora delas, sem modelo,
  responde `_unsupported` em vez de improvisar.
