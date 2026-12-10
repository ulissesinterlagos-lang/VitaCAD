# PATCH dxf_tables_fix1 (08/12/2026) - correcao dos TESTES do dxf_tables (sem aplicador)

Extraia na raiz do projeto sobrescrevendo tests/test_dxf_tables.py e tests/test_dxf_check.py. Nao altera nenhum arquivo do programa.

Causa das 7 falhas relatadas: o escritor real do projeto (D3 + dxf_layer_fix2) JA grava a tabela APPID, os grupos 390 e a secao OBJECTS. Os testes
acrescentavam tudo isso de novo (tabela APPID duplicada, handles C/D/E/F duplicados) e, com tabela duplicada, o dxf_tables recusa mexer (devolve o texto
original, comportamento intencional). Nao era defeito do modulo. Os testes agora so acrescentam o que o escritor ainda nao grava, e o teste de "LAYER sem 390"
remove o 390 antes de checar. As 3 falhas de tests/test_mmq.py sao as antigas.

Validado no sandbox em dois estados do escritor (antigo, e simulando APPID+OBJECTS+390 ja gravados): 24 passam nos dois. Nao rodei a suite do seu projeto.
