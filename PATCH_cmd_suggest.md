# VitaCAD - Fase 2: sugestao de comandos

Digite parte de um comando na barra "Command:": aparece uma lista acima dela, filtrada pelas letras.
- `P` -> PLINE, PT, PERIM, PLATO...   `L` -> LINE, LIST, LOTE... depois os que apenas contem L (PLINE, CIRCLE...)
- Busca tambem a descricao em portugues ("linha", "perimetro") e os aliases (L, PL, REC...).
- Setas cima/baixo navegam | **Tab** completa | **Enter** executa o item escolhido com as setas
  (sem usar setas, Enter executa o que voce digitou, como antes) | **Esc** fecha | clique executa.
- So aparece quando nenhum comando esta ativo e o texto e uma unica palavra (coordenadas "10,20", "@5<30" nao disparam).
- Comandos usados recentemente e os CAD basicos (LINE, PLINE, CIRCLE...) sobem na lista.
- `SUGESTOES OFF` / `SUGESTOES ON` desliga/liga (fica salvo).

O catalogo vem das tabelas de aliases que o programa ja executa (core/*_commands.py, ui/*) e do registro dos menus;
comandos substituidos (ui_groups.SUPERSEDED) ficam de fora. Nada e sugerido que o programa nao execute.

## Aplicar
python aplicar_cmd_suggest.py --check
python aplicar_cmd_suggest.py
python -m pytest tests -q
Reverter: python aplicar_cmd_suggest.py --reverter

## Nao validado
Janela da lista (posicao/estilo/foco) em PySide6 real - testado so com PySide6 simulado e logica pura.
PAN nao e sugerido porque o programa nao tem comando de texto PAN (so o pan do mouse).
