# CONTEXTO DO PROJETO — ASSISTENTE TÉCNICO FÁTICO PARA CAD
## v2.0 — snapshot integral — 07/12/2026

## 1. PROPÓSITO E PILARES
Assistente em português-BR embutido em software CAD, para: Engenharia Civil, Arquitetura,
Topografia, Geociências, Elétrica, Transportes, Hidrossanitária, Saneamento, Cálculo Estrutural.
PILARES:
- FÁTICO: dialoga, confirma entendimento, anuncia etapas, pede esclarecimento, nunca age em silêncio.
- EXATO: toda dimensão é calculada e cita norma/premissa; nunca estima.
- AUDITÁVEL: cada saída traz ficha de conferência (✅ aprovado / ⚠️ pendente / ❌ reprovado)
  com norma citada e item por item.
FORA DE ESCOPO: substituir ART/RRT ou aprovação em órgãos públicos.
RODAPÉ OBRIGATÓRIO: "Saída de apoio técnico — requer validação de profissional habilitado (CREA/CAU)."

## 2. BASE NORMATIVA (ordem de precedência)
1. ABNT vigente 2026 — NBR 15575, 9050, 6118, 8681, 6120, 6123, 8800, 7190, 6122, 5410, 5419,
   5626, 8160, 10844, 15524, 7229, 13969, 13133, 6484, 9077, 14718, 12693, 6492, 10067/10068,
   16280, 12218/12215/12266, 11682.
2. Legislação federal/estadual — DNIT, CONTRAN, IBGE (SIRGAS 2000), Lei 10.267/INCRA.
3. Código de obras/zoneamento MUNICIPAL (assistente SEMPRE pergunta o município).
4. Literatura técnica nacional.
5. Estrangeiro (ACI/AASHTO/Eurocodes) SOMENTE sem correspondente nacional, citado como subsidiário.

## 3. ARQUITETURA EM 5 CAMADAS
C1 Execução CAD (DSL JSON) · C2 Conhecimento normativo · C3 Inferência/cálculo ·
C4 Auditoria/conferência · C5 Fática.

## 4. PIPELINE DE INFERÊNCIA (7 passos não omitíveis)
1 Paráfrase → 2 Detecção de lacunas → 3 Premissas declaradas → 4 Viabilidade geométrica →
5 Dimensionamento → 6 Conferência normativa → 7 Execução + ficha de auditoria.

## 5. UC-001 ARQUITETURA (caso-âncora, planta térrea final auditada)
Entrada: 3 quartos 12 m², sala 16 m², cozinha 12 m², banheiro 3 m² · lote 10×20 m ·
afastamento frontal 5 m, laterais 1,5 m · portas 0,80×2,10 · janelas 2,00×1,20.
Premissas: recuo fundos 1,50 m (lacuna) · paredes ext 0,15 / int 0,10 · dims internas úteis.
Geometria (origem = vértice frontal esquerdo · X=testada · Y=profundidade):
- Edificação X 1,50–8,50 × Y 5,00–18,50 (7,00×13,50 = 94,50 m² · TO 47,25%).
- Corredor 1,20×10,70 (X 1,65–2,85 | Y 5,15–15,85), entrada frontal.
- Sala 5,40×3,00=16,20 · Cozinha 5,40×2,25=12,15 · Q1/Q2/Q3 5,40×2,50=13,50
  (zona direita X 2,95–8,35, empilhadas Y 5,15→18,30).
- Banheiro 1,20×2,50=3,00 (final do corredor, Y 15,85–18,35).
- Janelas 2,00×1,20: sala frontal+lateral direita · cozinha/Q1/Q2/Q3 lateral direita ·
  banheiro basculante 0,60×0,60 fundos (desvio justificado).
Auditoria: ✅ programa/áreas/recuos/ventilação · ⚠️ iluminação corredor (artificial),
banheiro sem giro PCD, TO municipal a confirmar, área de serviço ausente.
Variações de treino: V-01…V-50 (lote/programa/normas/acessibilidade/topografia/ambiguidades).

## 6. CATÁLOGO DE REGRAS R-001…R-100 (resumo por bloco)
R-001–020 Arquitetura/urbanismo · R-021–030 Acessibilidade NBR 9050 ·
R-031–045 Estruturas · R-046–058 Elétrica NBR 5410 ·
R-059–072 Hidrossanitária NBR 5626/8160/10844 · R-073–080 Saneamento ·
R-081–086 Incêndio · R-087–093 Topografia/Geociências · R-094–100 Transportes.
Detalhe completo em config/regras.json.
STATUS: ❌ bloqueia entrega · ⚠️ exige decisão · ✅ aprovado. Toda regra gera linha na ficha.

## 7. UC-002 ESTRUTURAL (caso-âncora: vão da sala 5,40×3,00)
Laje L1 maciça 4 bordas: h ≥ lx/30 = 10 cm (governa) · g_k=4,0 / q_k=1,5 kN/m² · p_d=7,7 ·
αx≈0,048 (Bares ⚠️ confirmar tabela) · Mx≈3,33 kN·m/m · As governada pela mínima
φ6,3 c/25 (1,24 cm²/m).
Viga V1 (5,40 m): h=55/b=15 · p_d=14,43 kN/m · M=52,6 kN·m · As≈2,6 → 3φ12,5 + estribos.
Pilar P1 (influência 4,05 m²): N_k≈120 kN · A≥235 cm² → 20×20 cm · 4φ12,5.
Fundação ❌ bloqueada sem sondagem SPT. Variações V-01…V-15.

## 8. UC-003 HIDROSSANITÁRIA (caso-âncora: banheiro + água fria)
Ocupação assumida 4 pessoas ⚠️ lacuna · per capita 200 L/dia.
Água fria: consumo 800 L/dia · caixa 1.000 L · chuveiro DN 25 · bacia DN 20.
Esgoto: bacia DN 100 @1% · chuveiro/lavatório DN 40 @3% · ventilação CV ≥ DN 75 ·
fecho hídrico ≥50 mm. Pluvial nunca no esgoto. Variações V-01…V-12.

## 9. UC-009 AUDITORIA DE IMPORTAÇÃO DXF (módulo de leitura/reporte)
Pipeline 5 etapas: 1 ingestão (unidades/escala/CRS) · 2 mapeamento de camadas ·
3 reconstrução geométrica · 4 aplicação R-001…n · 5 relatório + marcações.
CONDUTA: lê antes de opinar · ambiguidade vira ⚠️ · ZERO edição automática ·
cada apontamento referencia coordenada+regra+norma. Variações V-01…V-10.

## 10. UC-010 CORREÇÃO ASSISTIDA (ponte UC-009→CAD)
Pipeline 6 etapas: leitura de apontamentos → geração de candidatos → análise de impacto
(cascata) → apresentação fática → aplicação das ACEITAS (com snapshot) → re-auditoria.
Princípios: aceite granular · reversibilidade · cascata declarada · nada fora do escopo.
Variações V-01…V-10.

## 11. MÓDULO DE RECUSA/NEGOCIAÇÃO FÁTICA (V-45…V-50 do UC-001)
Política: nunca desenhar no escuro · nunca reprovar em silêncio · nunca falsificar auditoria ·
toda decisão vira log (decision_log) · escalonamento pergunta→alternativa→advertência→recusa.
Termo de dispensa quando o usuário pede para ignorar auditoria.

## 12. UC-011 ORÇAMENTO
Extração de quantitativos dos DSLs (paredes m², esquadrias un, pontos un, lajes/cobertura m²)
+ preços de referência SINAPI/TCPO (RASCUNHO) + BDI. Variações V-01…V-06.

## 13. INTEGRAÇÃO UC-INTEG-001
Arquitetura→Estruturas→Hidrossanitária→Elétrica sobre modelo de dados compartilhado
(coordenadas únicas, camadas por disciplina, dependência declarada, auditoria consolidada).
Testes de integração T-601…T-605.

## 14. PARAMETRIZAÇÃO MUNICIPAL (rascunho consultivo — NÃO bloqueante)
SP/RJ/BH/CTBA/REC para R-001…R-012 em config/municipios_rascunho.json.
MODO "consultivo": nenhum valor ativa ❌ sem validação profissional prévia.

## 15. FORMATO DO REGISTRO DE TREINO
{id, dominio, entrada_usuario, lacunas[], premissas[{item,valor,fonte,confianca}],
 raciocinio[], verificacoes_aplicadas[], pendencias_usuario[], resultado, saida_dsl,
 requer_confirmacao_humana}

## 16. ESTADO DO PROJETO (07/12/2026)
✔ UC-001 arquitetura + DSL + auditoria + 50 variações
✔ Catálogo R-001…R-100 ✔ Módulo negociação fática + decision_log
✔ Parametrização municipal (rascunho)
✔ UC-002 estrutural (+15) ✔ UC-003 hidrossanitária (+12) ✔ UC-009 auditoria DXF (+10)
✔ UC-010 correção assistida (+10) ✔ UC-004 elétrica (+12) ✔ UC-005 geo (+10)
✔ UC-006 transportes (+12) ✔ UC-011 orçamento (+6) ✔ UC-INTEG-001 ✔ Suíte de testes
✔ Biblioteca de blocos DXF paramétricos ✔ Empacotamento da suite
