# Bloco IV — Vias parametrizadas e sinalização (registro atualizado em 09/12/2026) — **COMPLETO**

## 1. Decisão de escopo (usuário)
A sinalização horizontal, a vertical e os quantitativos são alimentados por um **sistema de desenho de vias parametrizado** (estilo *corridor* do Civil 3D): o usuário traça o **eixo** (polilinha), escolhe a **seção-tipo** (faixas, acostamento, estacionamento, sarjeta, meio-fio, passeio, inclinações, canteiro) e o sistema gera as linhas e as **alças de posição** onde a sinalização se prende, já com as distâncias da norma. Todo valor é livre (ex.: meio-fio 0,12 × 0,20 m com `UNID=CM`); SUDECAP/PBH são **valores de partida**.

## 2. Etapas
| Etapa | Conteúdo | Estado em 09/12 |
|---|---|---|
| IV-0 | Auditoria dos arquivos existentes de trânsito | feita |
| IV-A | Via paramétrica: `model/via_param.py`, `core/via_cmd.py`, `core/via_hatch_faixas.py`, `ui/via_dialog.py` | aplicada; `VIA GERAR NOME=AV1 SECAO=COLETORA4F` funciona (hachuras só com `HATCH=ON`) |
| IV-B | Desenho ponto a ponto com via fantasma; edição por alças (grips) do eixo | **aplicada** (`VIAEIXO`/`VIA EIXO`: ponto a ponto, fantasma, camada `VIA_EIXO`, `push_undo`) |
| IV-C | Sinalização horizontal | **concluída**: todas as marcas longitudinais (LFO-1/2/3/4, LCO, MFR, MFE, MFP, MCI, LBO), transversais (LRE, LDP, FTP-1/2, LRV, MCC, MAC, MAE, MCF), canalização (LCA, ZPA), estacionamento (LPP, MVE, MER), setas (PEM, MOF, IMC); campos na `VIA JANELA` (aba Sinalização); reaplicar marcas após `VIA REGERAR`/`CARREGAR` |
| IV-D | Sinalização vertical: biblioteca de placas (MBST Vol. I–III e VIII) com código, dimensões e regras de posição | **aplicada** (`model/via_placas.py`, `core/via_placas_cmd.py`; comando `VIA PLACA`) |
| IV-E | Quantitativos: m de linha, m² de pintura, un. de placas/suportes, m de meio-fio/sarjeta/passeio | aplicada (`model/via_quant.py`, `ui/via_quant_ui.py`, vínculo com `model/orcamento.py`); inclui `SH_*` |
| IV-F | Interseções, swept path, semáforos, DVP/DVU, LOS | **aplicada (09/12)** — `model/trafego.py` reescrito, `core/trafego_cmd.py`, `core/trafego_diag.py`, testes |
| IV-G | Persistência da via no DXF/GPKG (UID, sidecar, reaplicação automática `VIA SINAL`) | **aplicada (09/12)** — `model/via_persist.py`, `core/via_sinal_persist.py`, hook `after_import` |

## 3. Arquitetura
- `model/via_param.py` (puro, sem Qt): `Lado`, `Secao`, `perfil_lado`, `validar`, `arredondar` (concordância circular do eixo), `deslocar` (paralelas com mitra limitada; `d>0` = direita), `estacionar`, `gerar` → `ViaGerada` (linhas, polígonos, alças, avisos, meta); tabelas normativas `MARCAS`, `PLACA`, presets SUDECAP.
- `core/via_cmd.py`: comando `VIA`; camadas `VIA_PISTA`, `VIA_FAIXAS`, `VIA_SARJETA`, `VIA_MEIOFIO`, `VIA_PASSEIO`, `VIA_CANTEIRO`, `VIA_PAVIMENTO` (hachura, opcional), `VIA_ALCAS` (cruz por alça); `core/via_hatch_faixas.py`: `VIA_MEIOFIO_HACH` e `VIA_SARJETA_HACH` (cores `6B7686`/`C9CED6`).
- `model/via_sinal.py` (puro) + `core/via_sinal_cmd.py`: marcas como **faixas pintadas** (hachuras `SOLID` com a largura real; seccionadas = um polígono por traço) em `VIA_SH_LFO` (amarelo), `VIA_SH_LMS` e `VIA_SH_LBO` (brancas). Configuração em `model.vias[nome]["sinal"]`. `VIA APAGAR` apaga também as marcas. `core/via_sinal_diag.py`: `VIA SINAL DIAG` (por camada `VIA_*`: hachuras no modelo × itens na cena × visíveis, z, `drawz`, estado da camada) e `VIA SINAL REFRESH` (`adapter.rebuild()`).
- Quantitativos: `SH_LFO_M/M2`, `SH_LMS_M/M2`, `SH_LBO_M/M2` (extensão **pintada** e área nominal = extensão × largura) somados às chaves de `model/via_quant`.
- Arquivos tocados fora dos novos: apenas `main.py` (um bloco por pacote antes de `win.show()`; reverter com `python aplicar_<tag>.py --reverter`).

## 4. Backlog da IV-C — **CONCLUÍDO em 09/12/2026**
Todas as marcas implementadas e testadas:
- **Longitudinais**: LFO-1, LFO-2, LFO-3, LFO-4, LCO, MFR (urbana/transito_rapido/rodovia), MFE (fluxo/contrafluxo), MFP, MCI, LBO
- **Transversais**: LRE, LDP, FTP-1, FTP-2, LRV, MCC, MAC, MAE, MCF
- **Canalização**: LCA, ZPA (zebrado via HATCH LINES)
- **Estacionamento**: LPP, MVE, MER
- **Setas**: PEM, MOF, IMC (distâncias d/d1/d2 por tipo de via urbana/rural e velocidade)
- **Interface**: Aba "Sinalização" na `VIA JANELA` com todos os campos; reaplicação automática após `VIA REGERAR`/`CARREGAR` via `model.vias[nome]["sinal"]`

**Backlog restante (pendente para próximas fases):**
- Símbolos (SIP, SIF, SIC…), legendas textuais
- LBO com acostamento pavimentado de cor semelhante (projeto específico)
- Análise de curvas apertadas (autointerseção no lado interno)

## 5. Valores do MBST Vol. IV levantados (PDF, 2022) — usados ou prontos para uso
- **Largura (LFO-1/2, LMS-1/2, LBO):** 0,10 m (v < 80 km/h) e 0,15 m (v ≥ 80). Pode ser maior se estudo de engenharia.
- **Cadência LFO-2 / LMS-2** (tabela do manual; cortes de velocidade **confirmados pelo usuário**): até 60 km/h, l = 0,10 m — traço/espaço **1/2 m** (situação restrita a ciclovias; nunca padrão), **2/4 m** (1:2) ou **2/6 m** (1:3); acima de 60 e abaixo de 80 km/h, l = 0,10 m — **3/6, 4/8** (1:2), **2/6, 3/9** (1:3); 80 km/h ou mais, l = 0,15 m — **3/9, 4/12** (1:3). **Padrões acordados:** 2/4, 3/9, 3/9.
- **LFO-3:** largura de cada linha e distância entre elas de 0,10 a 0,15 m (adotado: distância = largura). **LFO-4:** mesmas dimensões; trecho seccionado como LFO-2. **LCO:** mantém a largura da linha que continua; traço = espaço = 1,00 m até 60 km/h e 2,00 m acima disso. **MFR:** duas linhas seccionadas; vias urbanas 0,10 m com 2/4 m; vias de trânsito rápido e rodovias 0,15 m com 4/8 m.
- **LBO:** a 0,10–0,20 m do limite lateral da pista; com barreira física, ≥ 0,30 m (urbana) ou ≥ 0,50 m (rural). **MFE/MFP/MCI:** linha de 0,20–0,30 m (faixa exclusiva no contrafluxo: duas linhas amarelas de 0,10–0,15 m).
- **LRE:** 0,30–0,60 m; ≥ 1,60 m antes da faixa de pedestres ou ≥ 1,00 m do prolongamento do meio-fio. **LDP:** l = 0,20–0,40 m, traço = espaço = 0,50 m; ≥ 1,60 m do meio-fio transversal. **FTP-1:** linhas de 0,30–0,40 m, espaçamento 0,30–0,80 m, extensão ≥ 3,00 m (recomendada 4,00 m); **FTP-2:** linhas de 0,40–0,60 m, distância ≥ 3,00 m (recomendada 4,00 m); FTP-2 só em interseção semaforizada. **LRV:** l = 0,20 (até 60), 0,30 (60–80), 0,40 m (> 80) — cortes a confirmar; método de espaçamento por desaceleração de 1,47 m/s² (exemplo 60→15 km/h, 9 linhas). **LCA:** 0,10–0,30 m. **LPP:** 0,10–0,20 m junto à sarjeta. **MCF:** linha de retenção ≥ 3,00 m do trilho; retângulo de advertência a 15–150 m.
- **Distância mínima de visibilidade de ultrapassagem** (Tabela 1, fonte citada pelo manual: MUTCD 2003 — **o prompt mestre manda precedência brasileira; conferir antes de usar**): 40→140 m, 50→160, 60→180, 70→210, 80→245, 90→280, 100→320, 110→355 m. Método: régua sobre perfil/planta (olho a 1,20 m); trechos de proibição unidos se a distância entre eles for menor que a da tabela.
- **Setas PEM/MOF/IMC:** distâncias d, d1, d2 por faixa de velocidade e comprimento de seta de 5,00/7,50 m (ver PDF, pp. 87–94).
- **Faixas de trânsito:** mínimo 3,00 m (2,70 m adjacente à guia), desejável 3,50 m; excepcional 2,50–4,00 m.

## 6. Backlog inspirado no CapCad (referência; não é dependência)
Fonte: capcad.io/pt/br/manual. (1) **Ajuste de espaçamento** de linhas cadenciadas (feito: `AJUSTAR=ON`); (2) **análise de visibilidade** que funde trechos de proibição de ultrapassagem e converte o eixo em LFO-2/3/4; (3) **inventário de placas com ação** (implantar/manter/retirar/remanejar), layer próprio e quantitativo separado; (4) **contraste** (tarja preta sob marcas em pavimento claro; atenção: o MBST proíbe tinta preta de baixa aderência — tratar como representação gráfica, não como serviço); (5) **quantitativos por escopo** (por km/trecho); (6) zebrados, travessias e vagas por comando.

## 7. Normas usadas e o que ainda é hipótese
- Faixa mínima/desejável (MBST IV 4.2.2); largura/cadência (MBST IV 4.1–4.3); placas urbanas: afastamento 0,30 m (0,40 m em curva), borda inferior 2,0–2,5 m, suspensa 4,6 m, ângulo 93–95° (MBST I 3.13); rurais: 1,20 m do bordo externo, altura 1,2 m, suspensa 5,5 m; R-1/R-2: urbana até 10,0 m do prolongamento do meio-fio, rural 1,5–15,0 m (MBST I 4.1); calçada: faixa livre ≥ 1,20 m, inclinação transversal ≤ 3 % (NBR 9050); meio-fio/sarjeta SUDECAP (partida).
- **Hipóteses a confirmar:** borda da pista = face do meio-fio em via urbana com guia; altura exposta do meio-fio 0,15 m; sarjeta 0,30 m a 5 % e abaulamento 2 % (valores de trabalho); limiar de trecho em curva (raio 1000 m, `curva_rmax`).
- **Limites conhecidos:** nada foi validado no AutoCAD real para as marcas; a via não é gravada no DXF como objeto (só as entidades); `VIA SALVAR/CARREGAR` guardam definição e seções; `UNDO` não remove `model.vias`.
