# PATCH dxf_tables (08/12/2026) - DXF R2000/nativo: "Missing SymbolTable:VIEW" + validador DXFCHECK

## Causa
O AutoCAD exige as 9 tabelas de simbolos no R2000 (AC1015): VPORT, LTYPE, LAYER, STYLE, VIEW, UCS, APPID, DIMSTYLE, BLOCK_RECORD. Os escritores
`core/dxf2000.py` e `core/dxf_native.py` nao gravavam VPORT, VIEW e UCS (e, conforme a versao, tambem DIMSTYLE/APPID). O AutoCAD acusa um erro por vez:
depois de LAYER/390 (dxf_layer_fix2) o primeiro faltante foi VIEW; UCS e VPORT estavam na mesma situacao.

## Correcao (`core/dxf_tables.py`; pos-processa o TEXTO final; devolve o original em qualquer falha)
- acrescenta o que faltar: VPORT (*ACTIVE centrada no desenho), VIEW e UCS vazias, DIMSTYLE com o estilo STANDARD, APPID (ACAD + todo 1001 usado)
  ou os 1001 que faltam nela, e LTYPE ByBlock/ByLayer;
- ordena as tabelas como o AutoCAD, atribui handles novos sem colisao (a partir do maior existente, ignorando o valor de $HANDSEED) e eleva $HANDSEED se preciso;
- idempotente; nao toca BLOCKS, ENTITIES, OBJECTS nem R12; embrulha `core.dxf2000.dumps` e `core.dxf_native.dumps`.

## DXFCHECK (`core/dxf_check.py`, somente leitura)
`DXFCHECK arquivo.dxf`: estrutura (SECTION/ENDSEC/EOF, pares), as 9 tabelas e a ordem, handle em cada tabela, contagens, handles duplicados, referencias
330/340/350/390 inexistentes, $HANDSEED, LAYER sem 390, secao OBJECTS, 1001 sem APPID, camada usada e nao definida; imprime o numero da linha.
Nao garante abrir no AutoCAD: serve para achar de uma vez os erros conhecidos.

## Aplicar (exige dxf_labels aplicado: a edicao do main.py vem logo apos `dxf_labels.install_command(win)`)
    python aplicar_dxf_tables.py --check
    python aplicar_dxf_tables.py
    python -m pytest tests -q
Reverter: `python aplicar_dxf_tables.py --reverter`. Depois: exporte em DXF 2000 e nativo, rode `DXFCHECK` nos dois e abra no AutoCAD.

## Validacao e limites
Testes novos (tests/test_dxf_tables.py e tests/test_dxf_check.py), no sandbox, com os geradores `dxf2000.dumps` e `dxf_native.dumps` do CODIGO_01.txt
(que NAO traz o estado do D3 nem do layer_fix2; esses foram simulados por texto). Nao rodei a suite completa do projeto atual nem abri no AutoCAD.
Fora do escopo: TEXT de rotulo/$PDMODE em R2000 e a limpeza desses TEXT ao importar R2000 (so R12 por enquanto).
