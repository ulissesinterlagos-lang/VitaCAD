# VitaCAD - Fase 3: controle de OSNAP (snap de objeto)

## Interface
- Barra de status: ao lado do botao **OSNAP** ha uma seta (v); clique nela OU clique direito em OSNAP para marcar/
  desmarcar os modos, escolher presets (Todos, Nenhum, Padrao, Topografia) ou abrir a janela de configuracao.
- **F3** liga/desliga (ja existia). Menu **View > Configuracoes de snap de objeto...**
- Comandos: `OSNAP` (janela) | `OSNAP ON|OFF` | `OSNAP END MID INT NEA ...` (ALL, NONE, PADRAO, TOPOGRAFIA)
  | `OSMODE` (mostra) | `OSMODE n` (bits do AutoCAD: 1 end, 2 mid, 4 cen, 8 nod, 16 qua, 32 int, 64 ins,
  128 per, 256 tan, 512 nea; +16384 = desligado).
- A escolha (modos e ligado/desligado) fica salva entre sessoes.

## Modos
Ponto final, medio, centro, no (pontos topograficos), quadrante, **intersecao**, insercao (blocos), **perpendicular**,
**tangente** (estes dois usam o ultimo ponto clicado) e **mais proximo**.
Antes, so final/medio/centro/quadrante eram gerados: "intersecao" ja aparecia como padrao mas nunca capturava nada.

## Desempenho
Intersecao/proximo/perpendicular/tangente so examinam objetos que passam dentro da abertura do cursor e respeitam
um orcamento de ~10 ms por movimento do mouse (em desenho enorme podem falhar em capturar, sem travar).
Arcos sao tratados por segmentos amostrados (aproximado). Hachuras e textos nao entram nos modos geometricos.

## Aplicar
python aplicar_osnap.py --check
python aplicar_osnap.py
python -m pytest tests -q
Reverter: python aplicar_osnap.py --reverter

## Nao validado
Menu/seta/janela em PySide6 real (testado com PySide6 simulado) e a sensacao do mouse em desenhos grandes.
