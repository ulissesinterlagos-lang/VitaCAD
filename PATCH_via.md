# PATCH via (08/12/2026) - Bloco IV-A: vias parametrizadas e alcas de sinalizacao

Novos: `model/via_param.py`, `core/via_cmd.py`, `tests/test_via_param.py`, `tests/test_via_cmd.py`. Edita so o `main.py` (um bloco antes de `win.show()`).

```
python aplicar_via.py --check
python aplicar_via.py
python -m pytest tests -q
```
Reverter: `python aplicar_via.py --reverter` (restaura o `main.py` do backup `.bak.via`; os arquivos novos ficam inativos).

Uso no VitaCAD: desenhe uma polilinha (PL), selecione-a e digite
`VIA SECAO RUA1 BASE=COLETORA4F mf_larg=12 mf_alt=20 sarjeta=50 unid=cm` e `VIA GERAR NOME=AV1 SECAO=RUA1 RAIO=30 PASSO=10 HATCH=ON`.
`VIA` lista os subcomandos; `VIA NORMAS` mostra as fontes; `VIA ALCAS AV1 CSV=alcas.csv` exporta as alcas.

Validado no sandbox (sem PySide6): 25 testes passam, 1 e pulado (confere `push_undo`, `cancel`, `start` no `command_manager` real; roda no seu pytest).
Nao validado: janela real, selecao com o mouse, desempenho com vias longas (cada alca vira uma polilinha; use `ALCAS=OFF` ou `PASSO` maior), abertura no AutoCAD.
