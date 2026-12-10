# PATCH bloco 1 - alias do AutoCAD, remocao de ST/FI, Ctrl+S e catalogo de comandos

## Aplicar (na raiz do projeto, onde esta main.py)
```
python aplicar_bloco1.py --check
python aplicar_bloco1.py
python -m pytest tests -q
```
Reverter: `python aplicar_bloco1.py --reverter` (restaura os `.bak.bloco1`; os arquivos novos ficam inativos).

## O que muda
- Removidos: `ST` e `FI` (core/topo2_commands.py).
- Novos alias: `S`->STRETCH, `F`->FILLET, `ML`->MLINE (topo2); `B`->BLOCK (commands_ext); `AA`->AREACALC (survey);
  `MT` e `DT`->TEXT, `PC`->CLOUD, `LO`->LAYOUT (fase4); `OS`->OSNAP (osnap_ui); `PS`->espaco papel e `MS`->espaco modelo (paper_space);
  `D`->DIMSTYLE (dimstyle_ui); `AP`->APPLOAD (ext_commands, e registrado como nome interno em main_window_ext).
- Ctrl+S e comando QSAVE: salvam no arquivo atual (`_doc_path`) via export DXF; sem arquivo atual abre o dialogo de Exportar DXF.
  Na primeira gravacao sobre um arquivo existente cria `<arquivo>.qsave.bak` (o export do VitaCAD pode perder entidades nao suportadas).
- Sugestao de comandos agora tambem lista COGO*, RTK, UID*, APPLOAD, EXTLIST, EXTRELOAD, CALC, PAN e QSAVE (core/cmd_catalog_extra.py).

## Nao alterado
`LAS` (nuvem de pontos) e `GEO` (UTM) continuam; `P`->PAN ja existia em ui/cogo_install.py; `Q` nao foi registrado.
