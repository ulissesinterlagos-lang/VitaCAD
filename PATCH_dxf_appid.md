# PATCH dxf_appid (07/12/2026) - AutoCAD: "Invalid application name in 1001 group on line 3590" (DXF normal, R12)

Causa provavel: o DXF R12 grava os CogoPoints como POINT com XDATA `1001 VITACAD_COGO` (core/cogo.py, `dxf_records`), no fim da secao
ENTITIES (por isso a linha 3590, perto do fim do arquivo), mas o aplicativo VITACAD_COGO nao esta na tabela APPID. O UID usa o aplicativo
VITACAD, que o salvamento com UID ja registra. O AutoCAD exige todo 1001 registrado na tabela APPID.
(Inferencia: nao li o arquivo de saida; confira abrindo o .dxf e procurando 1001 e APPID.)

Correcao: `core/dxf_appid.py` pos-processa o TEXTO final do DXF R12: cria a tabela APPID (ACAD + aplicativos usados) ou acrescenta as entradas
que faltam a uma tabela existente (e corrige a contagem). Embrulha `core.dxf.dumps` (salvamento simples) e `core.uid_ops.dumps_with_xdata`
(salvamento com UID; o nome e achado pelo mesmo criterio do cogo.find_attr, sem depender de sublinhados). Em qualquer falha devolve o texto
original. DXF R2000/nativo (AcDbSymbolTable) nao sao tocados: ja tem tabela APPID.

    python aplicar_dxf_appid.py --check
    python aplicar_dxf_appid.py
    python -m pytest tests -q

Reverter: `python aplicar_dxf_appid.py --reverter`. Edita so o main.py (uma linha apos `hnor_cmd.install(win)`).

Testes (6, em tests/test_dxf_appid.py): tabela criada, so o que falta e acrescentado, CRLF/sem quebra final, casos sem efeito,
integracao simulada de dumps + dumps_with_xdata sem tabela duplicada, falha no pos-processamento. Rodaram so com texto sintetico:
NAO rodei a suite completa nem o salvamento real (o codigo do projeto nao estava disponivel nesta etapa) e NAO abri no AutoCAD.
