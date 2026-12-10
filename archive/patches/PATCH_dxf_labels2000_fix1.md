# PATCH dxf_labels2000_fix1 (08/12/2026) - correcao de UM TESTE (sem aplicador)

Extraia na raiz do projeto sobrescrevendo tests/test_dxf_labels2000.py. Nao altera nenhum arquivo do programa.

Falha relatada: test_rest_of_file_unchanged_and_idempotent (dxf2000 e nativo). Era defeito do teste: ele supunha que o ultimo ENDSEC do arquivo fecha a secao ENTITIES
(verdade no escritor antigo) e comparava janelas de mesmo indice, mas o escritor atual tem a secao OBJECTS depois das entidades e a tabela LAYER ganha um registro,
o que desloca os indices. O modulo dxf_labels2000 estava correto. O teste foi reescrito (test_entities_and_later_sections_unchanged_and_idempotent): compara a secao ENTITIES
original com o prefixo da nova, confere que o acrescimo sao exatamente 2 TEXT (28 grupos) e que tudo depois (OBJECTS, EOF) fica igual.

Validado no sandbox nos dois estados do escritor (antigo e simulando OBJECTS + 390): 10 passam, 1 pulado (o que confere os nomes do dxf_labels real e roda no seu pytest).
As 3 falhas de tests/test_mmq.py sao as antigas.
