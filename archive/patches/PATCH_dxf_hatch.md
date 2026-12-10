# PATCH dxf_hatch (08/12/2026) - AutoCAD: "HATCH starting at line N: Error: expected group code 72" (DXF 2000)

## Causa (lida no codigo, `_hatch` de core/dxf2000.py e core/dxf_native.py)
O contorno do HATCH e gravado como lista de ARESTAS (72=1 + 10/20/11/21), mas o caminho e marcado com 92=2 (bit de POLILINHA). Para polilinha o AutoCAD
espera 72 (tem bulge), 73 (fechada) e 93 (vertices): ao ler 93 logo apos 92 ele acusa "expected group code 72". Ha tambem 97=1 sem o grupo 330 do objeto de
origem e um par 10/20 sobrando depois das arestas. (No arquivo nativo o erro nao apareceu porque o desenho exportado por la nao trazia hachura com esse caminho
ou o AutoCAD parou antes; a rotina e a mesma e o DXFCHECK/`check_hatches` acusa os dois escritores.)

## Correcao (`core/dxf_hatch.py`, pos-processa o TEXTO final; idempotente; em falha devolve o original)
Reescreve cada HATCH com essa assinatura no formato do AutoCAD: 92=1 (contorno externo por arestas), 93=n, n x (72=1, 10/20/11/21), 97=0, 75=0, 76=1,
dados do padrao (solido: 52/41/77/78 zerados; padrao: angulo, escala, 1 linha da familia com deslocamento rotacionado (-s*sen a, s*cos a), 79=0), 47, 98=1 e
a semente no centroide. Mantem handle, dono (330), camada e o restante do arquivo. Tambem acrescenta a regra de HATCH ao `DXFCHECK` (mensagem
"apos 92=2 esperava o grupo 72").

## Aplicar (exige dxf_tables aplicado: a edicao do main.py vem logo apos `dxf_check.install_command(win)`)
    python aplicar_dxf_hatch.py --check
    python aplicar_dxf_hatch.py
    python -m pytest tests -q
Reverter: `python aplicar_dxf_hatch.py --reverter`. Depois exporte em DXF 2000 e nativo, rode `DXFCHECK` e abra no AutoCAD.

## Validacao e limites
12 testes novos (tests/test_dxf_hatch.py) sobre os escritores reais do CODIGO_01.txt (gramatica antes/depois, estrutura, familia de linhas, restante do
arquivo intacto, leitura de volta pelo `dxf2000.loads`, wrappers e fallback). NAO rodei a suite completa do projeto atual nem abri no AutoCAD; como o AutoCAD
informa um erro por vez, outro problema pode aparecer depois do HATCH (cole a mensagem com a linha). A semente no centroide pode cair fora de poligonos concavos
(o AutoCAD recalcula ao editar; nao impede abrir). O HATCH ainda e gravado junto com o LWPOLYLINE do contorno, como antes.
