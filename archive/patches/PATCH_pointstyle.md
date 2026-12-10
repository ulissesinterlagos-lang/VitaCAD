# PATCH pointstyle - Point Style: gerenciador de estilos dos pontos

Requer os blocos 1 e 2 e a D2 do CogoPoints aplicados. Na raiz do projeto (onde esta main.py):
```
python aplicar_pointstyle.py --check
python aplicar_pointstyle.py
python -m pytest tests -q
```
Reverter: `python aplicar_pointstyle.py --reverter` (restaura main.py e core/cmd_catalog_extra.py; os arquivos novos ficam inativos).

## Onde aparece
- **Menu Format > Point Style...** (janela do gerenciador) e comando `POINTSTYLE` (aliases `DDPTYPE`, `PTSTYLE`, `ESTILOPONTO`).
- **Quadro de Propriedades**: bloco "ESTILO DE PONTO" (estilo, simbolo, tamanho, texto, botao Gerenciar...) sempre que o desenho tem pontos.

## O que o estilo controla
Simbolo (14: cruz, X, ponto, circulo, quadrado, cruz+circulo, cruz+quadrado, X+circulo, X+quadrado, ponto+circulo, ponto+quadrado, triangulo, losango, asterisco), tamanho em **pixels (tela)** ou em **unidades do desenho** (acompanha o zoom), rotulos (auto/sim/nao), campos do rotulo (numero, nome, cota, desc, cod), fonte, tamanho do texto, negrito, cor do simbolo e do texto (ou "por camada").

## Estilos embutidos
PADRAO (cruz+circulo 16 px, texto 12 - maior que o antigo 10 px), PEQUENO (o tamanho antigo), TOPOGRAFIA, GRANDE, MARCO (triangulo) e MAPA (1,5 un, acompanha o zoom). Todos podem ser editados e restaurados (RESET); os seus ficam na biblioteca do usuario `~/.vitacad/pointstyles.json` (gravacao atomica, copia .bak, arquivo corrompido vai para .corrupt-DATA). O estilo atual e reaplicado ao abrir/criar desenhos.

## Comandos
`POINTSTYLE` (abre a janela) | `LIST` | `SHOW` | `SET <estilo>` | `NEW <nome> [base]` | `COPY a b` | `RENAME a b` | `DELETE nome` | `RESET nome` | `MOD marcador=.. tamanho=.. unidade=px|un rotulos=.. campos=.. texto=.. fonte=.. negrito=sim|nao cor=#RRGGBB|camada cortexto=..`.
O `COGOSTYLE` continua funcionando (agora tambem aceita fonte, negrito, cor, cortexto e unidade) e o resultado e gravado no estilo atual.

## Como funciona (sem editar core/cogo.py)
`core.point_style.install_core_patches()` troca em tempo de execucao `core.cogo.render_point`, `parse_style` e `MARKERS`. Pontos selecionados mantem a cor/linha tracejada de selecao.

## Limites
- Estilos valem para todos os desenhos (biblioteca do usuario); ainda nao sao gravados dentro do DXF.
- Janela e linhas do quadro de Propriedades: testadas so por logica pura e analise de nomes; conferir no app real (previa, icones, cores).
- Pontos com rotulos automaticos desligam o texto acima do limite de pontos (campo "auto ate").
