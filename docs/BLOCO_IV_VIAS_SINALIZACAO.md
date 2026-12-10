# Bloco IV - Vias parametrizadas e sinalizacao (registro de 08/12/2026)

## 1. Decisao de escopo (usuario)
A sinalizacao horizontal, a vertical e os quantitativos passam a ser alimentados por um **sistema de desenho parametrizado de vias** (estilo corridor do Civil 3D):
o usuario traca o eixo como polilinha; a secao-tipo (faixas, acostamento, estacionamento, sarjeta, meio-fio, passeio, inclinacoes, canteiro) gera as linhas e as
**alcas de posicao** onde a sinalizacao se prende, ja com a distancia da norma. Todo valor e livre (ex.: meio-fio 0,12 x 0,20 m; `unid=cm`); a SUDECAP/PBH e so valor de partida.

## 2. Ordem do bloco (revisada)
| Etapa | Conteudo | Estado |
|---|---|---|
| IV-0 | Auditoria dos arquivos existentes de transito | feita (secao 4) |
| IV-A | Via parametrizada a partir de polilinha selecionada: `model/via_param.py`, `core/via_cmd.py`, comando `VIA` | **entregue, aguardando teste no app** |
| IV-B | Desenho ponto a ponto com a via aparecendo (fantasma) e edicao por alcas (grips) do eixo | proxima |
| IV-C | Sinalizacao horizontal: desenhar as marcas (LFO/LMS/LBO/LPP, seccionadas, FTP, LRE, setas) sobre as alcas | pendente |
| IV-D | Sinalizacao vertical: biblioteca de placas dos MBST Vol. I-III e VIII com codigo, dimensoes e regras de posicao | pendente (Vol. I lido em parte) |
| IV-E | Quantitativos: metros de linha, m2 de pintura, un. de placas/suportes, m de meio-fio/sarjeta/passeio a partir das entidades VIA_* | pendente |
| IV-F | Interseccoes sobre as vias (LRE, FTP, LDP, MCF), swept path, semaforos, DVP/DVU, LOS | pendente |
| IV-G | Persistencia da via no DXF/GPKG (UID, sidecar) e menu/painel | pendente |

## 3. Arquitetura da etapa IV-A
- `model/via_param.py` (puro, sem Qt): `Lado`, `Secao`, `perfil_lado`, `validar`, `arredondar` (concordancia circular do eixo), `deslocar` (paralelas com mitra limitada),
  `estacionar`, `gerar` -> `ViaGerada` (linhas, poligonos, alcas, avisos, meta) e tabelas normativas (`MARCAS`, `PLACA`, presets SUDECAP).
- `core/via_cmd.py`: comando `VIA` no padrao do DXFCHECK (embrulha `cm.start`; so intercepta o token `VIA`). Eixo = polilinha em `cm._sel`. Desfazer: `cm.push_undo()`.
  Camadas: `VIA_PISTA`, `VIA_FAIXAS`, `VIA_SARJETA`, `VIA_MEIOFIO`, `VIA_PASSEIO`, `VIA_CANTEIRO`, `VIA_PAVIMENTO` (hatch), `VIA_ALCAS` (cruz por alca).
- Arquivos existentes tocados: **somente `main.py`** (um bloco `try/except` antes de `win.show()`). Reverter: `python aplicar_via.py --reverter`.
- Convencoes: offset positivo = direita do traçado; cotas relativas ao eixo; azimute topografico; modelo `CADModelFase3` real nos testes.

## 4. Auditoria dos arquivos existentes (CODIGO_01..05 de 08/12)
- `main.py` ja instala `dxf_appid`, `dxf_labels`, `dxf_tables`, `dxf_check`, `dxf_hatch`, `dxf_labels2000` e `cogod3.patchdxf2000`.
- `model/trafego.py` (1.087 linhas, origem externa): `cmd_trafego` aparece **3 vezes**; pela ordem, a ultima (so mensagem generica) substitui a completa; `install` importa
  `core.commandmanager` (inexistente; o real e `core/command_manager.py`) e engole o erro; lista de placas incompativel com o MBST (R-1 = Parada obrigatoria, R-2 = De a preferencia,
  R-19 = Velocidade maxima); tabela SICRO com precos inventados; LOS com limiares genericos. **Nao reaproveitar sem reescrever.** Util como lista de ideias.
- `model/apprl.py`, `model/certificacao.py`: esqueletos (funcoes que devolvem vazio/"pendente").
- Existentes e confiaveis: `model/clothoid.py`, `model/superelev.py` (tabela de trabalho, origem nao normativa), `model/intersection.py`, `model/roadwork.py` (secao tipo e terraplenagem), `model/roadway.py` (curva vertical).

## 5. Normas usadas e o que ainda e hipotese
| Item | Valor | Fonte |
|---|---|---|
| Faixa de rolamento | min 3,00 (adjacente a guia) / 2,70; desejavel 3,50; excecao 2,50-4,00 | MBST Vol. IV 4.2.2 p.25 |
| LFO-1/2, LMS-1/2, LBO | 0,10 m (v<80) / 0,15 m (v>=80) *(simbolos do quadro ilegiveis na extracao)* | MBST Vol. IV pp.11-26 |
| LFO-3 | linhas e distancia 0,10-0,15 m | p.15 |
| LBO | a 0,10-0,20 m do limite da pista; barreira >= 0,30 m (urbana) / 0,50 m (rural) | p.27 |
| LPP | 0,10-0,20 m, junto a sarjeta | 7.1 p.69 |
| MVE | fechamento a 2,20 m (auto) / 2,70 m (comercial) do meio-fio | 7.2 p.71 |
| LRE / LDP / FTP | 0,30-0,60 / 0,20-0,40 / FTP-1 0,30-0,40 e FTP-2 0,40-0,60 | 5.1, 5.3, 5.4 |
| Placas urbanas | afastamento >= 0,30 m (0,40 m em curva) da borda da pista; borda inferior 2,0-2,5 m; suspensa >= 4,6 m; angulo 93-95 graus | MBST Vol. I 3.13 pp.17-18 |
| Placas rurais | >= 1,20 m do bordo externo (0,80 m de defensa); altura 1,2 m; suspensa >= 5,5 m | MBST Vol. I 3.13 p.19 |
| Placas R-1/R-2 | urbana: ate 10,0 m do prolongamento do meio-fio transversal; rural: 1,5-15,0 m | MBST Vol. I 4.1 pp.44-47 |
| Diametro de placa circular | min 0,40 m (urbana), recomendado 0,50 m; transito rapido 0,75 m | MBST Vol. I 3.7 |
| Calcada | faixa livre >= 1,20 m; inclinacao transversal <= 3 %; servico >= 0,70 m | ABNT NBR 9050 6.12 |
| Meio-fio SUDECAP | A: 30 x 14,2/12 cm; B: 40 x 15/12 cm *(outros catalogos: 35 x 16,7/12)* | tabela PBH 18.71 |
| Sarjeta SUDECAP | 50 x 10 cm; A/B/C = 3/15/25 % | caderno SUDECAP cap. 19.17 |

**Hipoteses a confirmar:** (1) "borda da pista" para as placas = face do meio-fio em via urbana com guia; (2) altura exposta do meio-fio = 0,15 m (nao consta nas fontes);
(3) sarjeta 0,30 m / 5 % e abaulamento 2 % sao valores de trabalho; (4) limiar de "trecho em curva" = raio < 1000 m (parametro interno `curva_r_max`);
(5) tabelas de cadencia das linhas seccionadas (LFO-2/LMS-2) nao foram extraidas por causa do texto embaralhado - ler a pagina do PDF.

## 6. Pendencias e riscos
- Nada foi validado em PySide6 real nem no AutoCAD; a exportacao DXF R12/R2000 foi so verificada por texto (camadas, HATCH, EOF) no sandbox.
- A via nao e gravada no DXF como objeto: `VIA SALVAR arq.json` guarda definicao e secoes; ao reabrir, `VIA CARREGAR` + `VIA REGERAR`. UNDO nao remove `model.vias`.
- Offsets internos podem se cruzar se o raio do eixo for menor que a largura lateral (ha aviso).
- MBST Vol. I (partes 153 e 193), II, III e VIII foram anexados em partes, mas so a parte 1 de Vol. I e Vol. II (parte 1) chegaram a leitura nesta rodada.
- Catalogo de comandos (`cmd_catalog_extra.py`) e `AJUDA` ainda nao conhecem o `VIA`.
