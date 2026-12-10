# PATCH bloco 2 - AREA e FILLET como no AutoCAD

Requer o bloco 1 aplicado. Aplicar (na raiz, onde esta main.py):
```
python aplicar_bloco2.py --check
python aplicar_bloco2.py
python -m pytest tests -q
```
Reverter: `python aplicar_bloco2.py --reverter`.

## AREA (AREA, AREACALC, AA)
- Clique em pontos (ou digite coordenadas, inclusive relativas) para definir o perimetro: o fantasma mostra o poligono, a linha de fechamento e "A = ... m2  P = ... m" no cursor.
- ENTER (ou C) calcula; U desfaz o ultimo vertice.
- `O` (Object): clique, janela ou ALL em polilinhas fechadas, circulos e hachuras; ENTER calcula. `AREA O` ja entra nesse modo.
- `A` (Add) e `S` (Subtract): acumulam a area total; ENTER no prompt inicial encerra e mostra o total.
## FILLET (FILLET, F, CONCORD)
- O cursor vira um quadrado (pickbox) durante a selecao das linhas; as linhas escolhidas ficam em fantasma tracejado e com destaque.
- `R` define o raio; o valor e lembrado entre execucoes. Raio 0 une as duas linhas no canto (estende ou apara, mantendo o lado clicado).
- Raio > 0 apara as linhas nos pontos de tangencia e cria um ARCO real na camada da primeira linha.
- Falhas (paralelas, raio grande demais) nao alteram nada.
