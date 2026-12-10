# PATCH hatch2 (08/12/2026) - AutoCAD "HATCH ... Error: expected group code 98" (DXF 2000)

Causa (lida no codigo de dxf_hatch e na referencia DXF do HATCH): o dxf_hatch gravava, para HATCH SOLIDO (70=1), os grupos 52/41/77/78 depois de 75/76.
Esses grupos so valem para preenchimento por padrao; no solido o AutoCAD espera direto 47 e 98.

Novo: `core/dxf_hatch2.py` (pos-processa o texto final, idempotente, falha = devolve o original; tambem faz o DXFCHECK acusar o problema) e `tests/test_dxf_hatch2.py`.
Edita so o `main.py` (um bloco antes de `win.show()`, depois do bloco VIA, para ser o embrulho mais externo).

    python aplicar_hatch2.py --check
    python aplicar_hatch2.py
    python -m pytest tests -q
    (reverter: python aplicar_hatch2.py --reverter)

Depois: DXF2000 de novo, `DXFCHECK Via.dxf` e abrir no AutoCAD. NAO validado no AutoCAD: a correcao segue a referencia do formato, mas o AutoCAD informa um erro por vez.
Nao resolve ainda: o DXF NATIVO abrir sem hachuras (precisa do trecho do arquivo, ver mensagem).
