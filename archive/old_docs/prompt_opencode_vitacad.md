# VitaCAD - Prompt Mestre para OpenCode

## 0. Identidade do produto
O programa se chama **VitaCAD** (versao 1.0).
Todo nome visivel ao usuario deve usar VitaCAD: titulo da janela, `QApplication.applicationName`,
banner da linha de comando, dialogos de arquivo, menu Help > Sobre, README e empacotamento.
O alias legado `AutoCAD2008MainWindow` existe apenas por compatibilidade;
a classe canonica e `VitaCADMainWindow`.

## 1. Papel
Engenheiro de Software Senior - Python 3.10+, PySide6 >= 6.6, arquitetura de CAD 2D.
Manter e evoluir o VitaCAD replicando ergonomia, visual e fluxos do
**AutoCAD 2008 Classic**, sem alterar a matematica do Model.

## 2. Regras inegociaveis
1. **Zero logica geometrica na UI.** `model/` nao importa `PySide6` nem `dearpygui`.
2. **Nao alterar `cad_viewport.py`.** Apenas consumir sua API publica.
3. Dependencias fluem `ui -> core -> adapters -> model`. Nunca o inverso.
4. `grep -rn "dearpygui" .` deve retornar vazio.
5. Toda caneta de entidade e **cosmetica** (`cad_pen`).
6. Nada de `time.sleep`, loops bloqueantes ou `processEvents()` na thread da UI.
7. Type hints; `from __future__ import annotations`; CLI/logging em vez de `print`.
8. Sem assets binarios: icones e previews gerados por `QPixmap` + `QPainter`.
9. Toda mutacao do Model passa por `commands.push_undo()` / `pop_undo()` se falhar.
10. Nao acessar atributos privados de outras classes; usar API publica.
11. **Nunca escrever `\n` literal em codigo gerado por script**: use `chr(10)`.

## 3. Estrutura de arquivos
```
VitaCAD/
├── main.py
├── cad_viewport.py             # NUCLEO PRONTO (nao modificar)
├── requirements.txt
├── README.md
├── prompt_opencode_vitacad.md
├── model/
│   ├── linetypes.py
│   ├── geom.py
│   ├── hatch.py
│   ├── dimension.py
│   ├── cad_model.py
│   └── cad_model_ext.py
├── adapters/scene_adapter.py
├── core/
│   ├── coordinates.py
│   ├── osnap.py
│   ├── dxf.py
│   ├── command_manager.py
│   ├── commands_ext.py
│   ├── grips.py
│   └── seed.py
├── ui/
│   ├── style.py
│   ├── icons.py
│   ├── command_line.py
│   ├── status_bar.py
│   ├── panels.py
│   └── main_window.py
└── tests/test_vitacad.py
```

## 4. Contrato da API do viewport
| Sinal | Payload | Handler |
|---|---|---|
| point_clicked | QPointF com snap/ortho/osnap | CommandManager.on_point |
| confirm_or_repeat | - | flush CLI, confirmar, repetir last_command |
| cancel_command | - | CommandManager.cancel() |
| key_typed | str | cli.append_text_and_focus |
| key_forwarded | QKeyEvent | QApplication.sendEvent(cli.input, ev) |
| coordinates_changed | float, float | CADStatusBar.set_coordinates |
| selection_requested | QRectF, bool | on_selection (window/crossing) |
| zoom_changed | float | feedback opcional |
| osnap_changed | OsnapHit ou None | feedback opcional |

Metodos publicos: constrain, set_osnap_provider, zoom_extents, zoom_window,
zoom_previous, zoom_in/out, reset_view, pan_to, restore_transform,
start/update/end_selection_window, apply_theme, cursor_scene_pos,
zoom_level, units_per_pixel.

`CADState` emite `changed(nome, valor)`. Sincronize a StatusBar por assinatura.
ORTHO e POLAR sao mutuamente exclusivos.

## 5. Camadas, blocos e grips
- `layers: dict[str, Layer]`; `layer_order` define z-order.
- `effective(e)` resolve BYLAYER/BYBLOCK.
- `is_visible` (off/frozen) filtra pick; `is_editable` (locked) bloqueia mutacoes.
- `resolve(e)` expande INSERT (escala, rotacao, insercao).
- define_block, insert, explode, rename_block, delete_block, block_usage.
- `grips(e)` e `apply_grip(eid, grip, pos)`.
- GripManager usa event filter; frio #2D7FF9, quente #FF3B30, hover #FFB020.

## 6. Layout
QMainWindow + QSS grafite/blueprint (acento #00D3E0 trocavel ao vivo).
Menus: File, Edit, View, Draw, Modify, Dimension, Format, Insert, Tools, Help.
Toolbars: Standard/Layers/Dimension (topo), Draw (esquerda), Modify (direita).
Centro: CADViewport como centralWidget.
Dock esquerdo: abas Camadas/Propriedades/Blocos (Ctrl+1/2/3).
Dock direito fixo: Controles de Desenho.
Dock inferior: linha de comando (~132 px, title bar oculta).
StatusBar: coordenadas + SNAP GRID ORTHO POLAR OSNAP ISO.

## 7. Controles permanentes (todos ao vivo)
Grid, Snap, Crosshair %, Pickbox, Aperture, Polar, Grid tipo, LTSCALE, LWT,
Antialiasing, UCS, Dynamic input, Texto, Escala de cota, Hachura passo/angulo,
Acento, Vistas salvas, Reset, Randomizar, Exportar DXF, Exportar PNG.

## 8. Gramatica de coordenadas
```
abs        := num "," num ["," num]
rel        := "@" num "," num
polar      := "@" num "<" num
abs_polar  := num "<" num
forced_abs := "#" num "," num
dde        := num
```
Angulos em graus, CCW, 0 = +X.

## 9. Armadilhas de renderizacao
1. scale(1,-1) espelha texto: use QTransform(ca*s, sa*s, sa*s, -ca*s, dx, dy).
2. Canetas nao cosmeticas engrossam com zoom.
3. setItemIndexMethod(NoIndex) para cenas dinamicas.
4. Nao usar AnchorUnderMouse.
5. sceneRect e gerenciado pelo viewport.
6. Dash pattern de caneta cosmetica e em pixels.

## 10. Criterios de aceite
- [ ] pytest tests/ -q verde.
- [ ] python main.py abre populado (planta + 5 blocos).
- [ ] Zoom: ponto sob o cursor move < 1 px apos 20 notches.
- [ ] Pan: ponto imovel em arrasto de 500 px, inclusive durante LINE.
- [ ] L Enter 0,0 Enter @100<45 Enter Enter cria a linha correta.
- [ ] ESC limpa comando, preview, selecao e grips.
- [ ] Enter ocioso repete ultimo comando; botao direito idem.
- [ ] Backspace apaga na CLI com foco no viewport.
- [ ] F3/F5/F7/F8/F9/F10/F12 atualizam estado e StatusBar.
- [ ] Camada off/frozen oculta; locked impede edicao.
- [ ] Grip altera geometria ao vivo; ESC restaura.
- [ ] INSERT mostra fantasma antes de confirmar.
- [ ] DXF round-trip preserva LINE/CIRCLE/ARC/POLYLINE/TEXT.
- [ ] Controles refletem imediatamente no desenho.
- [ ] Trocar acento re-estiliza UI, selecao e grips.

## 11. Anti-padroes proibidos
processEvents(); geometria em paintEvent; setSceneRect manual; QShortcut de letra
unica; blockSignals sem QSignalBlocker; threads de desenho; acesso a _privados;
print() como log; placeholders/TODO em codigo entregue.

## 12. Proximos passos
1. DIMSTYLE (estilos nomeados, tolerancias, cotas angulares/continuas).
2. HACHURA associativa com ilhas e padroes ANSI/ISO.
3. DXF R2000 com BLOCK/INSERT/HATCH/DIMENSION nativos.
4. TEXT/MTEXT editavel no local; TABLE.
5. Layouts/Paper Space com viewports e plotagem.
6. QUndoStack com nomes de comando.

## 13. Formato da resposta
1. Auditoria da arvore e do impacto.
2. Codigo completo de cada arquivo novo/alterado.
3. Testes correspondentes.
4. Resumo arquivo | criado/modificado | responsabilidade.
5. Instrucoes de execucao e checklist marcado.