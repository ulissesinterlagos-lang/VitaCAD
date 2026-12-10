# PATCH cogo_d3 - CogoPoints D3 (07/12/2026)

Aplicar na raiz do projeto (depois do CogoPoints D2 e, se ja aplicado, do edit2d):

    python aplicar_cogo_d3.py --check
    python aplicar_cogo_d3.py
    python -m pytest tests -q

Reverter: `python aplicar_cogo_d3.py --reverter` (restaura os 4 arquivos editados; os novos ficam inativos).

## O que muda
Arquivos novos: `core/hnor_grid.py`, `core/hnor_cmd.py`, `core/cogo_d3.py`, `tests/test_cogo_d3.py`.
Arquivos editados (ancoras exatas, backup `.bak.cogo_d3`): `core/dxf2000.py` (2 edicoes), `core/dxf_native.py` (1), `core/gpkg_bridge.py` (7), `main.py` (1).

1. **DXF R2000: POINT quebrava.** o ramo `point` de `core/dxf2000.py` chamava `_pt(w, 10, x); _pt(w, 20, y); _pt(w, 30, z)`, mas `_pt(w, code, x, y, z=0.0)` exige `y`: salvar em R2000 um desenho com CogoPoints dava `TypeError`. Agora `_pt(w, 10, x, y, z)`. O DXF nativo ja estava certo.
2. **Tabela APPID** (ACAD e VITACAD_COGO) em R2000 e nativo, antes da DIMSTYLE. O XDATA dos CogoPoints (`VITACAD_COGO`) e das cotas usa esse nome; o DXF exige o registro. **Nao testado no AutoCAD real.**
3. **GeoPackage (ponte `GPKG EXPORT/IMPORT`):** `vc_pontos.props` leva tambem `number`, `z_ortho` e `attrs` (grupos incluidos) dos CogoPoints; a importacao restaura os campos e o `merge` percebe mudanca so de atributos. Pontos antigos (nao CogoPoint) e arquivos antigos continuam identicos. `GPKG GEXPORT` (colunas por atributo) nao foi alterado.
4. **HGEOHNOR novo** (`core/hnor_cmd.py`, instalado no `main.py`; o ramo antigo do `command_manager` fica sem uso e `core/hgeohnor.py` nao e mais chamado):
   - `HGEOHNOR CARREGAR <pasta>`: acha `*_<REGIAO>_*fatores*.txt`, `*incertezas*.txt` e `polig*.txt` e grava o caminho em `~/.vitacad/hgeohnor.json`.
   - `HGEOHNOR STATUS|DIAG`, `CONVERTER <E> <N> <h> [FUSO=] [HEMI=] [DATUM=]` (ou `CONVERTER LL lat lon h`), `APLICAR [SEL|filtro] [SIMULAR]`, `VALIDAR <csv> [TOL=] [LOG=]`, `LIMPAR`.
   - Convencao: **HN = h - fator**, com o Z do CogoPoint tratado como altura elipsoidal h (SIRGAS2000). `APLICAR` grava `z_ortho` (UNDO desfaz) e nao altera Z. Fuso/hemisferio/datum vem de `BASEMAP` (padrao 23 S SIRGAS2000) ou das opcoes.
   - A grade e escolhida pelo poligono: dentro de `polig_hgeoHNOR_SANTANA.txt` vale `SANT2`; fora, `IMBI5`. Usar a grade errada no Amapa da ~1,6 m de erro.

## Validacao com os dados do IBGE (hgeoHNOR2025, 1410 estacoes SAT-RN)
- Convencao confirmada pela planilha: residuo IBGE = h - HN - fator.
- Fator interpolado (bilinear) x fator publicado: RMS 1,3 cm; p95 2,8 cm; maximo 11,5 cm; 7 estacoes acima de 5 cm. As 67 estacoes do AP caem em SANT2 e as 1343 restantes em IMBI5 (0 fora das grades).
- Ponto do seu desenho (E 511032, N 7926106, fuso 23 S): lat -18,7566 lon -44,8953, grade IMBI5, fator -10,227 m (incerteza 0,086 m). O fuso 23 S e suposicao: confirme com `BASEMAP`.
- Rode no app: `HGEOHNOR CARREGAR <pasta hgeoHNOR2025>` e `HGEOHNOR VALIDAR <hgeoHNOR2025__residuos.csv> LOG=rel.csv`.
- `tests/test_cogo_d3.py::test_real_ibge_residuals` roda com `VITACAD_HNOR_DIR=<pasta>` (grades + csv); sem a variavel ele e pulado.

## Testes (sandbox, sem PySide6, a partir do codigo exportado em CODIGO_*.txt)
- Antes: 1000 passed, 3 failed (`tests/test_mmq.py`: simple_square, outlier_detection, precision_report).
- Depois: 1019 passed, 3 failed (as mesmas 3 de MMQ). 19 testes novos, incluindo o real do IBGE.
- As 3 falhas de MMQ ja existem sem este patch e sem o edit2d (a copia testada nao tem o edit2d).

## Limites conhecidos
- Aceita so grades em texto (lon lat valor, malha regular). GTX/GeoTIFF nao.
- Z ortometrico depende de o Z do ponto ser altura elipsoidal; pontos com cota ortometrica ja nivelada nao devem receber `APLICAR`.
- Estilo de ponto dentro do DXF/GPKG nao foi feito.
- Janela (Qt) nao foi tocada; comandos so por linha de comando.
