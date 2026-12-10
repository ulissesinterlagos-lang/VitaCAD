# PATCH cogo_d2 - CogoPoints D2: tabela editavel, grupos, comandos CP*, conversao de pontos antigos

Requer os blocos 1 e 2 aplicados. Na raiz do projeto (onde esta main.py):
```
python aplicar_cogo_d2.py --check
python aplicar_cogo_d2.py
python -m pytest tests -q
```
Reverter: `python aplicar_cogo_d2.py --reverter` (restaura main.py e core/cmd_catalog_extra.py; os arquivos novos ficam inativos).

## Comandos
- `CPTABLE [filtro]` abre a tabela de pontos (editavel): filtro, ordenacao por clique no cabecalho, Zoom, Selecionar, grupos, exportar CSV, converter pontos antigos. Editar uma celula grava no ponto (1 UNDO por edicao).
- `CPLIST [filtro] [ORD=campo[-]] [CSV=arq [SEP=;] [DEC=,]] [MAX=n] [SEL] [ZOOM]`
- `CPEDIT <nome|#numero|SEL> campo=valor ...` (campos: nome, numero, e, n, cota, zorto, cod, desc, grupos); sem argumentos: clique no ponto.
- `CPGROUP LIST | ADD g [filtro|SEL] | REMOVE g [filtro|SEL] | DELETE g | SEL g [ZOOM] | SHOW g`
- `CPOINT [Z=] [COD=] [DESC=] [NOME=prefixo]`: clique ou digite `x,y[,z]`; ENTER termina; cada ponto e um UNDO.
- `CPCONV [CHECK]`: troca pontos antigos (cruz + texto) por CogoPoints; reconhece tambem os de DXF reabertos (cruz em TOPO_PONTOS, nome em TOPO_NOMES, cota em TOPO_COTAS).

Filtros: texto livre (nome, codigo, descricao, grupo, numero), `cod=POSTE`, `cod=po*`, `cod!=X`, `desc~marco`, `cota>=590`, `numero=1:50`, `grupo=A`, `e`/`n`/`norte`, `camada=`; varios filtros se combinam (E).

## Quadro de Propriedades
Com um unico CogoPoint selecionado aparecem os campos Numero, Nome, Cod., Descricao, Grupos, Cota Z e Cota orto., editaveis (valida duplicidade de nome e numero).

## Detalhes
- Grupos ficam no atributo `grupos` do ponto (virgula) e viajam no DXF (XDATA) e no GeoPackage junto dos demais atributos.
- Arquivos novos: core/cogo_table.py (logica pura), core/cogo_cmd.py (comandos), ui/cogo_table_ui.py (tabela e quadro), tests/test_cogo_d2.py.
- Editados: main.py (bloco try) e core/cmd_catalog_extra.py (sugestao de comandos). Os comandos novos sao registrados em core.space_rules.ARG_COMMANDS em tempo de execucao (espaco no meio do comando nao envia como Enter).

## Limites
- A tabela nao se atualiza sozinha (botao Atualizar / reabrir) para nao pesar com muitos pontos; mostra ate 5000 linhas (use o filtro).
- CSV so exporta (nao reimporta); codigo e descricao dos pontos antigos de DXF antigo nao sao recuperaveis (so nome e cota).
- Janela da tabela e linhas do quadro de Propriedades: testadas so por logica pura e analise de nomes; ver no app real.
