# PATCH dxf_labels2000 (08/12/2026) - rotulos dos CogoPoints e $PDMODE/$PDSIZE no DXF 2000 e no nativo

Sintoma: o DXF 2000 abre no AutoCAD e o POINT sai certo, mas sem o texto (nome/cota). O `dxf_labels` (R12) nao cobre o R2000.

## O que faz (`core/dxf_labels2000.py`; pos-processa o TEXTO final; devolve o original em qualquer falha)
- um TEXT por CogoPoint na camada TOPO_PONTOS_TXT: handle novo, dono = *Model_Space (lido do BLOCK_RECORD), `AcDbEntity`/`AcDbText`, estilo STANDARD,
  inserido no fim da secao ENTITIES;
- a camada e registrada na tabela LAYER (handle, `AcDbLayerTableRecord`, mesmo 390 das demais, contagem atualizada);
- $PDMODE/$PDSIZE no cabecalho se configurados (`DXFPONTOS PDMODE=35 PDSIZE=1.5`), sem duplicar a variavel;
- eleva $HANDSEED se preciso; nao duplica se o arquivo ja tem texto nessa camada.
Usa a configuracao e a coleta do `dxf_labels` (campos do COGOSTYLE, `DXFPONTOS ROTULOS=ON|OFF`, `ALTURA=`). Ao abrir um DXF, os TEXT dessa camada sao
removidos pelo gancho de `cogo.apply_dxf_points` ja instalado pelo dxf_labels (o ponto desenha o proprio rotulo).

## Aplicar (exige dxf_hatch aplicado: a edicao do main.py vem logo apos `dxf_hatch.install()`; deve ser a ULTIMA, para rodar depois do dxf_tables)
    python aplicar_dxf_labels2000.py --check
    python aplicar_dxf_labels2000.py
    python -m pytest tests -q
Reverter: `python aplicar_dxf_labels2000.py --reverter`. Depois exporte em DXF 2000 e nativo, rode `DXFCHECK` e abra no AutoCAD.

## Validacao e limites
10 testes novos + 1 que confere os nomes `LAYER`, `get_cfg` e `collect` no `core/dxf_labels.py` real (foi pulado no sandbox; roda no seu projeto). Os demais usam um
`dxf_labels` simulado e os escritores reais do CODIGO_01.txt. NAO rodei a suite completa nem abri no AutoCAD. Reabrir no VitaCAD um DXF 2000 com rotulos e
conferir que nao duplica (a remocao depende do gancho do dxf_labels) ainda nao foi testado. A altura do texto e fixa (ALTURA=), nao acompanha o px da tela.
