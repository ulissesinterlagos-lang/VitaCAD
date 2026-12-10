# PATCH pointstyle_fix1 - painel Propriedades e diagnostico do Point Style

## O que estava errado
- O painel Propriedades era procurado como `propsboard.find_panel` (nome que nao existe; o real e `_find_panel`, e o painel fica em `win._vc_props_panel`). Por isso as linhas do estilo de ponto - e as linhas de CogoPoint da D2 - nunca apareciam. Os ganchos de arquivo tambem usavam o nome errado (`hooks` em vez de `_hooks`).
- Os testes passavam porque usavam objetos de mentira com os mesmos nomes errados. Agora ha um teste que confere os nomes reais direto no codigo do projeto.

## O que muda
- Painel e ganchos corrigidos; as linhas da D2 sao religadas automaticamente se o painel nao foi achado na D2.
- Depois de aplicar um estilo, o programa MEDE o simbolo que esta na cena. Se continuar com o tamanho antigo, reconstroi a cena e avisa. Erros de redesenho agora aparecem na linha de comando (antes eram engolidos).
- Se o desenho novo falhar em algum ponto, usa o desenho original do CogoPoints (o ponto nao some).
- `POINTSTYLE DIAG` mostra o estado: desenho novo ligado, chamadas e falhas, gancho do CogoPoints, estilo atual, entidades por tipo, pontos antigos (cruz+texto) que ignoram o estilo, simbolo medido, zoom, painel e ganchos.

## Aplicar
Extraia o ZIP na raiz (sobrescreve core/point_style.py, ui/point_style_ui.py, tests/test_point_style.py) e rode:
```
python aplicar_pointstyle_fix1.py --check
python aplicar_pointstyle_fix1.py
python -m pytest tests -q
```
Reverter a edicao da D2: `python aplicar_pointstyle_fix1.py --reverter`.
