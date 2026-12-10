# PATCH edit2d - Bloco II reescopado + nomes dos paineis

Tag: `edit2d`. Aplicador: `aplicar_edit2d.py` (`--check`, `--reverter`, idempotente, backup `.bak.edit2d`, gravacao atomica, log `aplicar_edit2d.log`, compila o resultado).

## Contexto
Os 7 modulos de edicao 2D (BREAK, CHAMFER, ARRAY, LENGTHEN, DIVIDE/MEASURE, POLYGON, JOIN) ja existem e ja respondem no VitaCAD.
Faltava expô-los: nao estavam em `EXTRA_COMMANDS` (sugestao) nem em `GROUPS` de `ui/ui_groups.py` (menus).
Alem disso, abas e titulos ainda usavam "Topo2", "Legal2", "Fase3", "Fase4".

## Arquivos novos
- `ui/edit2d_menu.py` - submenu "Edicao 2D" em "CAD Avancado" (menu + botao na barra `grp_cad`) e comando `EDIT2DDIAG`.
- `ui/panel_names.py` - renomeia abas, titulos internos, itens "Painel ...", menu/barra do grupo CAD; aliases `CAMPOVIAS` e `CADAVANCADO`; comando `NOMESDIAG`.
- `tests/test_edit2d_names.py` - 13 testes (nomes conferidos no codigo-fonte real + comportamento com objetos falsos de Qt).

## Edicoes por ancora (cada ancora aparece exatamente 1 vez)
1. `core/cmd_catalog_extra.py`, depois da linha `    "AP": "APPLOAD (carregar extensao .py)",`: 27 entradas (8 comandos, aliases dos `*_NAMES`, EDIT2DDIAG, NOMESDIAG, CAMPOVIAS, CADAVANCADO).
2. `main.py`, depois da linha `        print("VitaCAD: JOIN indisponivel:", exc)`: dois blocos try/except (`edit2d_menu.install(win)` e `panel_names.install(win)`), antes de `win.show()`.

## Nomes
| Antes | Depois |
|---|---|
| Topo | Topografia |
| Legal | Legal e Memorial |
| Topo2 | Terreno e Lotes |
| Legal2 | Dimensor Legal |
| Fase3 | Campo e Vias |
| Fase4 | CAD Avançado |
| IA | Assistente |

Tambem: titulos `VITACAD ... FASE n`, itens `Painel ...`, menu `CAD A&vancado` e barra `CAD avancado`.
Nao alterados: modulos originais, `ui_groups.py`, `core/help.py`, comandos `FASE3`/`FASE4`/`TOPO2`/`DIMENSOR2` (continuam validos), mensagens de inicializacao ("VitaCAD FASE 3: ...").

## Validacao
Feita no sandbox sobre o codigo reconstruido dos CODIGO_01..04 (sem PySide6):
- testes novos falham sem o patch (2 falhas: catalogo e main.py) e passam com ele (13 passed);
- subconjunto de regressao puro (`test_cmd_suggest`, `test_bloco1_alias`, `test_space_rules`): 62 passed antes, 75 passed depois (62 + 13 novos);
- `--check`, aplicacao, reaplicacao (idempotente), `--reverter` (main.py volta byte a byte) e arquivos com CRLF.

NAO validado: a suite inteira (precisa de PySide6) e o resultado visual no PySide6 real (insertMenu, botao na barra, setTabText). Rode `python -m pytest tests -q` e confira no VitaCAD: `EDIT2DDIAG`, `NOMESDIAG`, digitar `BR`/`DIV` (sugestao) e abrir CAD Avancado > Edicao 2D.
