# VitaCAD - patch prompt + BASEMAP + PDF (aplicar_prompt_basemaps_pdf)

## O que muda
1. **Roteador LIST x desenho** (`core/list_ops.py`): "desenhe um circulo de raio 5..." deixa de ser tratado como listagem
   (corrige `test_ask_circle_and_line_and_layer_error` e `test_discard_and_no_pending` na suite completa).
2. **Prompt do assistente** (`assistant/prompt_examples.py`, registrado em `assistant/boot.py`): ate 14 exemplos
   (draw_rectangle, draw_circle, draw_line_xy, list_entities, drawing_stats, polygon_metrics, draw_entity_table e
   `_clarify` quando falta dado). Numeros dos exemplos vem sempre do pedido. Desligar: `VITACAD_NO_EXAMPLES=1`.
3. **BASEMAP** (`core/basemaps.py`, `ui/basemap_ui.py`, hook em `main.py`): fontes configuraveis (OSM, Esri; Google/Bing
   como *restritas*), cache, download assincrono opt-in, datum/fuso/CRS Brasil, deslocamento manual, N geoidal informado
   pelo usuario, PNG UTM + `.pgw` inserido por `add_raster`.
4. **PDF do memorial** (`ui/legal_panels.py`, `_rp_pdf`): `doc.print(writer)` -> `getattr(doc, "print_", None) or getattr(doc, "print")`.

## Como aplicar (raiz do projeto)
```
python aplicar_prompt_basemaps_pdf.py --check
python aplicar_prompt_basemaps_pdf.py
python -m pytest tests -q
```
Reverter: `python aplicar_prompt_basemaps_pdf.py --reverter` (usa os `*.bak.prompt_basemaps_pdf`).
Dependencia opcional do BASEMAP: `pip install Pillow numpy`.

## Redundancias de seguranca
- `--check` simula tudo e nao grava; ancora exata (1 ocorrencia) ou marca "ja aplicado"; aborta sem gravar nada se faltar ancora.
- Compila cada `.py` editado antes de gravar; preserva CRLF/LF; backup `.bak.prompt_basemaps_pdf` (nunca sobrescrito);
  gravacao atomica com retorno ao estado anterior em caso de falha; log em `aplicar_prompt_basemaps_pdf.log`.
- Idempotente (rodar duas vezes nao altera). Rede do BASEMAP **desligada por padrao**.

## Comandos BASEMAP
`BASEMAP AJUDA | STATUS | LISTA | USAR <id> | ADD <id> <url> [xyz|tms|quadkey] | REMOVER <id> | REDE ON|OFF |
LICENCA <id> | CHAVE <id> <k> | DATUM <nome> | FUSO <n> [N|S] | OFFSET <dE> <dN> | CRS | ALT <H> <N> | CARREGAR [pixel_m] | CANCELAR`
Fluxo: `BASEMAP FUSO 23` -> `BASEMAP DATUM SIRGAS2000` -> `BASEMAP REDE ON` -> `BASEMAP CARREGAR 1`.
Google/Bing/fontes proprias exigem `BASEMAP LICENCA <id>` (voce confirma ter direito de uso). Confira termos e atribuicao.

## Testes sugeridos (assistente)
```
desenhe um circulo de raio 5 em 10,20      (deve gerar draw_circle, nao listagem)
desenhe um circulo em 10,20                (deve perguntar o raio)
conte quantos circulos tem na tela e a coordenada do centro de cada um
```
PDF: Legal > MEMORIALOUT > exportar PDF.

## NAO validado (sem PySide6 no sandbox)
Interface real do BASEMAP (QTimer/add_raster), dialogo e escrita do PDF, download de rede real, desempenho com modelo GGUF.
Validado: logica pura, analise estatica de `ui/basemap_ui.py`, aplicacao do patch (check/idempotencia/CRLF/reversao).
Limites: Web Mercator->UTM por malha de controle (erro << 1 pixel em poucos km); imagens de satelite tem erro proprio
(use OFFSET para alinhar visualmente); SAD69 usa translacao de 3 parametros (nao e a transformacao oficial IBGE).
