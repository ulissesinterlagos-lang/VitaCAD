# VitaCAD - Fase 4: fantasma dos comandos + seta junto ao OSNAP

Requer a Fase 3 (aplicar_osnap.py). **Extraia o ZIP sobrescrevendo** ui/osnap_ui.py e tests/test_osnap_ui.py.

## Seta junto ao OSNAP
O botao passa a ser "OSNAP v". Clicar no texto liga/desliga; clicar na seta (extremo direito) ou com o botao direito
abre a lista de modos. O botao separado da seta foi removido.

## Fantasma preso ao cursor
Linha elastica (ciano tracejada) do ultimo ponto ao cursor em LINE, PLINE (segmentos ja fixados em cinza), ARC (arco
provisorio), CIRCLE (circulo + raio e rotulo R), RECTANG e ZOOM (retangulo; RECTANG mostra largura x altura),
DIST (regua com d, angulo, dx, dy ao lado do cursor), MOVE/COPY (delta), ROTATE (angulo), MIRROR.
Cotas (DIM*) e INSERT continuam com o fantasma antigo.
Desempenho: pintado no primeiro plano da vista por primitivas leves - nao cria/apaga itens na cena a cada movimento
(o fantasma antigo fazia) e so repinta quando a forma muda. Pausa durante o pan.
`FANTASMA OFF` / `FANTASMA ON` volta ao fantasma antigo / usa o novo (fica salvo).

## Aplicar
python aplicar_fantasma.py --check
python aplicar_fantasma.py
python -m pytest tests -q
Reverter: python aplicar_fantasma.py --reverter  (ui/osnap_ui.py volta com a Fase 3 se reextrair aquele ZIP)

## Nao validado
Pintura/cores/rotulos em PySide6 real e fluidez com muitas entidades.
