# VitaCAD 1.0

CAD 2D em **Python + PySide6**, com ergonomia e visual do **AutoCAD 2008 Classic**.

## Executar
```bash
pip install -r requirements.txt
python main.py
```

## Testes
```bash
pip install pytest
pytest tests/ -q
```

## Arquitetura
`ui -> core -> adapters -> model`

- `model/` geometria pura, **sem Qt**
- `adapters/scene_adapter.py` unica ponte Model <-> QGraphicsScene
- `cad_viewport.py` nucleo da area de desenho (nao modificar)
- `core/` comandos, coordenadas, OSNAP, DXF, grips, seed
- `ui/` janela, paineis, linha de comando, estilo, icones

## Comandos
| Grupo | Comandos |
|---|---|
| Desenho | L LINE, PL PLINE, C CIRCLE, A ARC, REC RECTANG, H HATCH |
| Edicao | E ERASE, M MOVE, CO COPY, RO ROTATE, MI MIRROR, O OFFSET, TR TRIM, EX EXTEND |
| Blocos | I INSERT, BLOCK, X EXPLODE, BLOCKS |
| Cotas | DLI linear, DAL alinhada, DRA raio, DDI diametro |
| Gerencia | LA camadas, PR propriedades, U undo, REDO, RE regen |
| Camera | Z zoom (E/P/A/W), pan botao do meio, duplo clique do meio = extents |
| Arquivo | OPEN importa DXF, SAVEAS exporta DXF |

## Teclas
F1 ajuda | F2 historico | F3 OSNAP | F5/Ctrl+E isoplane | F7 GRID |
F8 ORTHO | F9 SNAP | F10 POLAR | F12 dynamic input |
Ctrl+1/2/3 paineis | Ctrl+0 clean screen | Ctrl+Z/Y undo/redo |
ESC cancela | Enter/Espaco/botao direito confirma ou repete

## Coordenadas
`100,50` absoluta | `@50,0` relativa | `@100<45` polar | `100<45` polar absoluta |
`#100,50` absoluta forcada | `100` distancia direta na direcao do cursor

## Grips
Selecione um objeto (ocioso) e arraste os quadrados azuis:
vertice = estica | centro/meio = move | quadrante = raio | alca de escala = escala do bloco.
ESC durante o arrasto cancela.

## Limitacoes conhecidas
- DXF R12: HATCH e DIMENSION exportados explodidos; blocos nao gravados como BLOCK/INSERT.
- HACHURA sem ilhas; sem associatividade.
- Selecao por janela usa bounding box.
- TRIM/EXTEND nao operam sobre circulos.
