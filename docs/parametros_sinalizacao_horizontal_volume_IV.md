# Parâmetros Técnicos de Sinalização Horizontal
## Manual Brasileiro de Sinalização de Trânsito — Volume IV

**Documento de referência:** Manual Brasileiro de Sinalização de Trânsito — Volume IV (Sinalização Horizontal)  
**Órgão:** CONTRAN / SENATRAN  
**Edição consultada:** 2022  
**Finalidade:** consolidação estruturada de parâmetros dimensionais para consulta técnica e parametrização de sistemas CAD/GIS.

> **Nota de uso:** este arquivo organiza os valores apresentados na resposta de conferência do manual. Antes de utilizar os parâmetros em projetos executivos, memoriais, especificações ou rotinas automatizadas, confira a edição vigente do manual e a tabela/figura aplicável no documento oficial.

---

## 1. LRV — Linhas de estímulo à redução de velocidade

### 1.1 Larguras por velocidade regulamentada

| Velocidade regulamentada | Largura da linha |
|---|---:|
| `v < 60 km/h` | `0,20 m` |
| `60 km/h ≤ v ≤ 80 km/h` | `0,30 m` |
| `v > 80 km/h` | `0,40 m` |

**Regra de interpretação:** exatamente `60 km/h` pertence à segunda categoria. Não aplicar a largura de `0,20 m` quando a velocidade regulamentada for igual a 60 km/h.

**Referência indicada:** item 5.2, página 41.

---

## 2. Setas PEM, MOF e IMC

Os valores de espaçamento devem ser selecionados considerando o tipo de via e a faixa de velocidade. As referências geométricas de implantação também variam conforme o tipo de seta.

### 2.1 Vias urbanas

| Velocidade regulamentada | `d` (m) | `d1` (m) | `d2` (m) | Comprimento da seta |
|---|---:|---:|---:|---:|
| `v < 60 km/h` | `10` | `30` | `45` | `5,00 m` |
| `60 km/h ≤ v ≤ 80 km/h` | `15` | `40` | `60` | `5,00 m` |
| `v > 80 km/h` | `15` | `50` | `75` | `7,50 m` |

### 2.2 Vias rurais

Nas vias rurais, a tabela apresentada indica `d = d1`.

| Velocidade regulamentada | `d` (m) | `d1` (m) | `d2` (m) | Comprimento da seta |
|---|---:|---:|---:|---:|
| `v < 60 km/h` | `30` | `30` | `45` | `5,00 m` |
| `60 km/h ≤ v ≤ 80 km/h` | `40` | `40` | `60` | `7,50 m` |
| `v > 80 km/h` | `50` | `50` | `75` | `7,50 m` |

### 2.3 Referência geométrica de `d` por tipo de seta

| Código | Referência para medição de `d` |
|---|---|
| **PEM** | Ponto a partir do qual não pode mais haver transposição de faixa, no início da linha contínua de aproximação. |
| **MOF** | Ponto de saída da faixa de trânsito. |
| **IMC** | Início da curva. |

### 2.4 Orientações para parametrização

- Não utilizar uma única tabela indiferenciada para vias urbanas e rurais.
- Manter a referência geométrica de `d` associada ao código da sinalização.
- Selecionar o comprimento da seta de acordo com a tabela correspondente à classe de via e à velocidade.
- Não presumir que `d`, `d1` e `d2` tenham a mesma origem de medição para PEM, MOF e IMC.

**Referências indicadas:**
- PEM: páginas 87–88.
- MOF: páginas 90–91.
- IMC: páginas 93–94.

---

## 3. MFR — Marcação de faixa reversível no contrafluxo

A MFR é formada por duas linhas amarelas seccionadas e paralelas.

### 3.1 Dimensões por tipo de via

| Tipo de via | Largura de cada linha | Cadência | Comprimento do traço | Espaçamento |
|---|---:|---:|---:|---:|
| Vias urbanas | `0,10 m` | `1:2` | `2,00 m` | `4,00 m` |
| Vias de trânsito rápido | `0,15 m` | `1:2` | `4,00 m` | `8,00 m` |
| Rodovias | `0,15 m` | `1:2` | `4,00 m` | `8,00 m` |

**Observações:**

- Considerar duas linhas amarelas paralelas.
- Manter igual espaçamento entre as duas linhas paralelas.
- A categoria **vias de trânsito rápido** deve ser contemplada separadamente na classificação do sistema, ainda que apresente dimensões iguais às indicadas para rodovias.

**Referência indicada:** item 4.5.3, página 35.

---

## 4. MFE, MFP e MCI — Larguras

### 4.1 Quadro de dimensões

| Código | Sinalização | Característica | Largura |
|---|---|---|---:|
| **MFE** | Faixa exclusiva no fluxo | Uma linha branca contínua | `0,20 a 0,30 m` |
| **MFE** | Faixa exclusiva no contrafluxo | Duas linhas amarelas contínuas | `0,10 a 0,15 m` por linha |
| **MFP** | Faixa preferencial | Uma linha branca contínua | `0,20 a 0,30 m` |
| **MCI** | Ciclofaixa | Linha branca contínua | `0,20 a 0,30 m` |

### 4.2 Observações específicas

**MFE — Faixa exclusiva**
- No contrafluxo, utilizar duas linhas amarelas contínuas.
- A largura de cada linha e o espaçamento entre elas são indicados na faixa de `0,10 a 0,15 m`.

**MCI — Ciclofaixa**
- As linhas delimitadoras são brancas.
- A superfície vermelha pode ser utilizada para contraste.
- Quando a superfície não for inteiramente vermelha, a resposta de referência registra previsão de linha vermelha contínua interna, com largura mínima de `0,10 m`.

**Referências indicadas:**
- MFE: página 31.
- MFP: página 33.
- MCI: páginas 35–36.

---

## 5. LCO — Linha de continuidade

### 5.1 Cadência por velocidade

| Velocidade regulamentada | Cadência | Comprimento do traço | Espaçamento |
|---|---:|---:|---:|
| `v ≤ 60 km/h` | `1:1` | `1,00 m` | `1,00 m` |
| `v > 60 km/h` | `1:1` | `2,00 m` | `2,00 m` |

**Regra complementar:** a largura da LCO deve manter a mesma largura da linha que lhe dá continuidade.

**Referência indicada:** item 4.4, página 29.

---

## 6. LFO-4 — Linha contínua/seccionada

### 6.1 Parâmetros indicados

| Parâmetro | Dimensão ou critério |
|---|---:|
| Largura das linhas | `0,10 a 0,15 m` |
| Distância entre as duas linhas | `0,10 a 0,15 m` |
| Trecho seccionado | Critérios de espaçamento da Tabela 1 da LFO-2 |

### 6.2 Ressalva de interpretação

A LFO-4 **não deve ser tratada como uma cópia integral da LFO-2**.

- A LFO-4 possui parâmetros próprios para a largura das linhas e para a distância entre elas.
- O critério compartilhado com a LFO-2, conforme a resposta de conferência, é o espaçamento do trecho seccionado, conforme a Tabela 1 da LFO-2.
- A rotina de desenho deve manter a LFO-4 como configuração própria e consultar a regra de cadência aplicável da LFO-2.

**Referências indicadas:**
- LFO-4: item 4.1.4, página 17.
- LFO-2: item 4.1.2, página 14; Tabela 1.

---

## 7. Quadro consolidado para parametrização CAD/GIS

| Código | Parâmetro | Valor / regra |
|---|---|---|
| LRV | Largura para `v < 60 km/h` | `0,20 m` |
| LRV | Largura para `60 ≤ v ≤ 80 km/h` | `0,30 m` |
| LRV | Largura para `v > 80 km/h` | `0,40 m` |
| PEM / MOF / IMC | Comprimento das setas | `5,00 m` ou `7,50 m`, conforme via e velocidade |
| PEM / MOF / IMC | Distâncias `d`, `d1`, `d2` | Selecionar nas tabelas urbanas ou rurais e aplicar a referência geométrica específica do código |
| MFR | Vias urbanas | Linha `0,10 m`; traço `2,00 m`; espaço `4,00 m` |
| MFR | Trânsito rápido / rodovias | Linha `0,15 m`; traço `4,00 m`; espaço `8,00 m` |
| MFE | Faixa exclusiva no fluxo | Linha branca `0,20–0,30 m` |
| MFE | Faixa exclusiva no contrafluxo | Duas linhas amarelas de `0,10–0,15 m` |
| MFP | Faixa preferencial | Linha branca `0,20–0,30 m` |
| MCI | Ciclofaixa | Linha branca `0,20–0,30 m` |
| LCO | `v ≤ 60 km/h` | Traço `1,00 m`; espaço `1,00 m` |
| LCO | `v > 60 km/h` | Traço `2,00 m`; espaço `2,00 m` |
| LFO-4 | Linhas e distância entre elas | `0,10–0,15 m` |
| LFO-4 | Trecho seccionado | Critério da Tabela 1 da LFO-2 |

---

## 8. Regras recomendadas para implementação em software

Para evitar erros de classificação e desenho automático:

1. **Classificar a via:** urbana, rural, via de trânsito rápido ou rodovia, conforme aplicável ao elemento.
2. **Ler a velocidade regulamentada:** utilizar comparações inclusivas/exclusivas exatamente como indicadas nas tabelas.
3. **Separar os limites:** tratar `v < 60`, `60 ≤ v ≤ 80` e `v > 80` como intervalos distintos quando a tabela assim determinar.
4. **Manter parâmetros por código:** não reutilizar dimensões de uma sinalização em outra sem previsão expressa.
5. **Separar geometria e estilo:** armazenar largura, cor, tipo de linha, traço, espaçamento, comprimento e referência de implantação em campos distintos.
6. **Preservar a referência de medição:** para PEM, MOF e IMC, associar a definição de `d` ao respectivo código.
7. **Tratar a LFO-4 como elemento próprio:** reutilizar apenas o critério de trecho seccionado expressamente relacionado à LFO-2.
8. **Registrar a origem normativa:** armazenar volume, edição, item, tabela e página de cada parâmetro.

### 8.1 Estrutura de dados sugerida

Uma implementação pode organizar cada regra com os seguintes campos:

| Campo | Descrição |
|---|---|
| `codigo` | Código da marca, por exemplo `LRV`, `MFR` ou `LCO` |
| `descricao` | Nome da sinalização |
| `tipo_via` | Urbana, rural, trânsito rápido, rodovia ou não aplicável |
| `velocidade_min` | Limite inferior da faixa, quando houver |
| `velocidade_min_inclusiva` | Indica se o limite inferior está incluído |
| `velocidade_max` | Limite superior da faixa, quando houver |
| `velocidade_max_inclusiva` | Indica se o limite superior está incluído |
| `largura` | Largura da linha ou elemento, em metros |
| `comprimento_traco` | Comprimento do traço, em metros |
| `espacamento` | Espaço entre traços ou linhas, em metros |
| `comprimento_elemento` | Comprimento da seta ou símbolo, em metros |
| `distancia_d` | Distância inicial, em metros |
| `distancia_d1` | Distância entre referências, em metros |
| `distancia_d2` | Distância entre referências, em metros |
| `cor` | Cor normativa do elemento |
| `tipo_linha` | Contínua, seccionada ou combinação |
| `referencia_implantacao` | Descrição do ponto de referência geométrica |
| `fonte_volume` | Volume do manual |
| `fonte_edicao` | Edição consultada |
| `fonte_item_tabela` | Item, tabela ou figura |
| `fonte_pagina` | Página da referência |

> Os campos sugeridos são uma estrutura de software; não representam, por si só, exigências normativas adicionais.

---

## 9. Fonte oficial

**Manual Brasileiro de Sinalização de Trânsito — Volume IV: Sinalização Horizontal.**  
CONTRAN / SENATRAN, edição 2022.

- [Página oficial de Manuais Brasileiros de Sinalização de Trânsito — SENATRAN](https://www.gov.br/transportes/pt-br/assuntos/transito/senatran/manuais-brasileiros-de-sinalizacao-de-transito)

### 9.1 Referências de páginas consolidadas nesta resposta

| Sinalização | Item / páginas indicadas |
|---|---|
| LRV | Item 5.2, página 41 |
| PEM | Páginas 87–88 |
| MOF | Páginas 90–91 |
| IMC | Páginas 93–94 |
| MFR | Item 4.5.3, página 35 |
| MFE | Página 31 |
| MFP | Página 33 |
| MCI | Páginas 35–36 |
| LCO | Item 4.4, página 29 |
| LFO-4 | Item 4.1.4, página 17 |
| LFO-2 | Item 4.1.2, página 14; Tabela 1 |

---

## 10. Limitação e controle de revisão

Este arquivo consolida a resposta de conferência e as referências de páginas nela registradas. Ele **não substitui a consulta direta às figuras, tabelas, notas e eventuais atualizações normativas** do manual.

Antes de incorporar os dados a uma biblioteca definitiva de parâmetros:

- conferir os valores diretamente nas tabelas e figuras do PDF oficial;
- verificar se houve edição, retificação ou atualização posterior;
- registrar a versão do manual utilizada;
- manter histórico de alterações dos parâmetros normativos.
