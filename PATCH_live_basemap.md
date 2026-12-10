# VitaCAD - Fase 1b: Mapa automatico (MAP ON/OFF)

Requer: aplicar_prompt_basemaps_pdf.py e aplicar_basemap_menu.py (Fase 1).

## Uso
- Botao **MAP** na barra de status (entre OSNAP e ISO), comando `MAP` / `MAP ON` / `MAP OFF` / `MAP STATUS`,
  e item "Mapa ON/OFF" no menu SIG e intercambio > Imagens de mapa.
- Ao ligar pela primeira vez pergunta UMA vez (rede + termos/licenca do provedor). Depois e automatico.
- Os tiles da area visivel sao baixados em segundo plano conforme pan/zoom e ficam no cache em disco
  (~/.vitacad/tile_cache): voltam a aparecer sem rede e persistem entre sessoes.
- Enquanto o tile definitivo nao chega, mostra o tile de zoom menor ja em cache (como o AutoCAD).
- `MAP OPACIDADE 10-100`, `MAP QUALIDADE -2..2` (positivo = mais nitido, mais tiles).

## Como funciona (e por que nao trava)
- Tiles sao PINTADOS no fundo (CADViewport.drawBackground via background_hook), nao viram entidades:
  nao afetam Zoom Extents, selecao, DXF nem o modelo.
- Download em UMA thread (fila substituida a cada vista, backoff de 60 s para falhas, pausa em 403/429).
- Maximo de 80 tiles por vista; geometria pixel->UTM por celulas afins (datum, fuso e deslocamento de BASEMAP).
- Atribuicao do provedor desenhada no canto inferior esquerdo.

## Aplicar
python aplicar_live_basemap.py --check
python aplicar_live_basemap.py
python -m pytest tests -q
Reverter: python aplicar_live_basemap.py --reverter

## Nao validado (sem PySide6 no sandbox)
Pintura real, desempenho em pan/zoom e botao na barra de status. Se a imagem aparecer deslocada, confira
`BASEMAP FUSO`/`DATUM` (o mapa usa o fuso configurado, nao detecta sozinho).
