# Condensador do VitaCAD v2.1

1. Substitua `condensar_vitacad.py` na raiz do projeto (a pasta com `main.py`) e copie `tests/test_condensar_vitacad.py`.
2. Rode (PowerShell):
   ```
   python -m pytest tests/test_condensar_vitacad.py -q
   python condensar_vitacad.py --verificar
   python condensar_vitacad.py --compat --zip
   ```
3. Envie ao chat os arquivos de `VitaCAD_ref/`.

v2.1 corrige: listas que nao sao *ALIASES (ARGCOMMANDS, SELECTCMDS...) viram evidencia MEDIA sem alvo; tuplas *ALIASES apontam para o nome mais longo;
valores de dicionarios de alias contam so como ALVO; literais de 1 letra e secoes DXF ignorados; parts[0]/words[0]/tokens[0] == "X" e comando (MEDIA),
parts[1] e seguintes subcomando (FRACA); constantes *SUBS viram forca SUB no 06_COMANDOS_VITACAD.csv; QKeySequence.StandardKey.* reconhecido (Ctrl+S etc.).
Reversao: restaure o condensar_vitacad.py anterior (o script nao altera nada do projeto).
