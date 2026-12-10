# Condensador do VitaCAD v2.0

1. Substitua `condensar_vitacad.py` na raiz do projeto (a pasta com `main.py`) e copie `tests/test_condensar_vitacad.py`.
2. Rode (PowerShell):
   ```
   python -m pytest tests/test_condensar_vitacad.py -q
   python condensar_vitacad.py --verificar
   python condensar_vitacad.py --compat --zip
   ```
3. Envie ao chat os arquivos de `VitaCAD_ref/` (inclui `06_COMANDOS_VITACAD.csv`).

O que mudou na v2.0: o proprio script, `mapear_vitacad.py`, `aplicar_*.py`, `diag_*.py`, `tests/`, `_backup*/`, `space_v2/` e
`extensions/exemplos/` nao contam como evidencia; evidencia FORTE/MEDIA/FRACA; status COLISAO_ALIAS e IMPLEMENTADO_MEDIA/POSSIVEL_FRACA;
atalhos com o rotulo da acao; `_backup*/` e `space_v2/` fora de simbolos/codigo (use `--incluir-backups`); arquivos duplicados no codigo viram
uma linha "DUPLICADO de ..."; `VitaCAD_mapa_*` e `VitaCAD_compactado*` ignorados; arquivos grandes nao-texto (ex.: .atx) sao so hasheados.
Reversao: restaure o `condensar_vitacad.py` anterior (o script nao altera nada do projeto).
