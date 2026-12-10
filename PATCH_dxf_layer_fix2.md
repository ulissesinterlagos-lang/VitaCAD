# PATCH dxf_layer_fix2 (07/12/2026) - AutoCAD: "Error in LAYER Table. Did not receive PlotStyleName on line 90"

Causa (defeito anterior ao cogo_d3): em DXF R2000 (AC1015) o AutoCAD exige o grupo 390 (PlotStyleName) em cada registro LAYER
e um objeto de estilo de plotagem em OBJECTS. `core/dxf2000.py` e `core/dxf_native.py` gravavam LAYER sem 390 e sem secao OBJECTS.
A linha 90 do arquivo e o inicio do SEGUNDO registro LAYER (o primeiro termina na linha 89).

Correcao: `390 F` em cada LAYER e secao OBJECTS minima (dicionario raiz, ACAD_GROUP vazio, ACAD_PLOTSTYLENAME com o placeholder
"Normal", handle F) antes do EOF. Os handles gerados (0x101 no R2000, 0x301 no nativo) nao colidem com C-F.

    python aplicar_dxf_layer_fix2.py --check
    python aplicar_dxf_layer_fix2.py
    python -m pytest tests -q

Reverter: `python aplicar_dxf_layer_fix2.py --reverter`.

NAO validado no AutoCAD real: o AutoCAD informa um erro por vez; se ainda rejeitar o arquivo, cole a nova mensagem com a linha.
