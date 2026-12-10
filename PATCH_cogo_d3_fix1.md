# PATCH cogo_d3_fix1 (07/12/2026) - importacao DXF R2000 nao trazia os CogoPoints

Causa: `core.dxf2000.loads` (usado pelo painel Campo e Vias > DXF 2000 > Importar R2000) so le LINE, CIRCLE, ARC, TEXT,
LWPOLYLINE, HATCH e INSERT; POINT era contado como "ignorada" e o XDATA VITACAD_COGO nunca era lido. O gancho do
CogoPoints so existia para `core.dxf` (R12) e `core.dxf_read` (Abrir DXF).

Correcao: `cogo_d3.patch_dxf2000()` embrulha `dxf2000.loads` e, depois da leitura normal, aplica `parse_dxf_points`/`apply_dxf_points`
(numero, nome, Z, codigo, descricao, cota ortometrica, atributos). Idempotente; o resultado ganha `cogo_points` e o contador de
ignoradas diminui. Nao muda nada para arquivos sem POINT.

Aplicar na raiz (exige o cogo_d3 ja aplicado, pois edita o bloco do `hnor_cmd` no main.py):

    python aplicar_cogo_d3_fix1.py --check
    python aplicar_cogo_d3_fix1.py
    python -m pytest tests -q

Reverter: `python aplicar_cogo_d3_fix1.py --reverter` (restaura o main.py; `core/cogo_d3.py` novo continua e e compativel).
`core/cogo_d3.py` e SOBRESCRITO (mantem todas as funcoes do D3 e acrescenta `patch_dxf2000`).

Testes: 4 em `tests/test_cogo_d3_fix1.py` (sem o gancho o carregador R2000 ignora os pontos; com o gancho restaura 2 pontos com Z,
cota ortometrica e atributos; `dxf2000.load` de arquivo passa pelo gancho; arquivo sem pontos fica intacto).
No sandbox: suite completa com os 4 novos passa (3 falhas de MMQ ja existentes).

Fora do escopo: `dxf_native.loads` le so cotas (nao pontos); o "Abrir DXF" (Ctrl+O) ja lia POINT e continua igual.
Contorno imediato sem o patch: abrir o arquivo R2000 por Abrir DXF (Ctrl+O), nao pelo painel Importar R2000.
