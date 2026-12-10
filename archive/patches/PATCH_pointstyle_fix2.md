# PATCH pointstyle_fix2 - pontos em camada desligada

## Diagnostico (saida do POINTSTYLE DIAG)
Zero chamadas de desenho e nenhum simbolo na cena: os 423 CogoPoints nao estao sendo desenhados, entao mudar tamanho nao tem como aparecer. O SceneAdapter pula entidades cuja camada esta desligada ou congelada (`is_visible`), e e o que o dado indica. (A mensagem "tamanho entre 2 e 200 px" era so o limite do tamanho em px; 200 ja e enorme.)

## O que muda
- Ao aplicar um estilo, avisa na linha de comando se ha pontos em camada desligada/congelada e quais camadas.
- `POINTSTYLE DIAG` passa a listar as camadas dos pontos (DESLIGADA/CONGELADA/travada) e "pontos com simbolo na cena: N de M".
- Novo `POINTSTYLE LAYER` (ou CAMADAS): liga e descongela as camadas dos pontos e redesenha.

## Aplicar
```
python aplicar_pointstyle_fix2.py --check
python aplicar_pointstyle_fix2.py
python -m pytest tests -q
```
Reverter: `python aplicar_pointstyle_fix2.py --reverter` (restaura main.py; os arquivos novos ficam inativos).
