# PATCH pointstyle_fix3 - desenho direto dos pontos + trace

Dado do seu DIAG: camada visivel, gancho do CogoPoints instalado, COGO ligado, 423 pontos... e 0 chamadas ao desenho de ponto. Ou seja, o SceneAdapter nunca chega ao desenho dos CogoPoints neste desenho (a causa exata nao e visivel so pelo codigo).

## O que muda (so ui/point_style_layers.py; o main.py ja chama esse modulo desde o fix2)
- Roteamento direto: o adaptador passa a desenhar pontos chamando `core.point_style.render_point` por uma funcao propria (atributo da instancia `_build_one`); os outros tipos seguem o caminho normal. Ao iniciar, os pontos sao redesenhados e a linha de comando informa "desenho direto dos pontos ligado (N de M ponto(s) com simbolo na cena)".
- `POINTSTYLE DIAG` ganha um TRACE do primeiro ponto: se o adapter e o modelo sao os mesmos, is_visible, classe/modulo de `_build_one`, `C.is_point`, `State.enabled`, quantos itens `_build` devolveu e quantas chamadas ao desenho de ponto aconteceram.

## Aplicar
Extraia o ZIP na raiz do projeto (sobrescreve ui/point_style_layers.py e tests/test_point_style_layers.py) e rode `python -m pytest tests -q`. Nao ha aplicador: nenhum outro arquivo muda.
