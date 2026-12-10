# VitaCAD - FASE 2 TOPO

## Implementado
| Inventario Metrica TOPO | Comando | Modulo |
|---|---|---|
| Multilinha (offset automatico) | MLINE | cad_tools.multiline |
| Desenho de taludes (crista/pe) | TALUDE | cad_tools.slope_ticks |
| Concordancia / Fillet | FILLET / FI | cad_tools.fillet |
| Alinhar (Align) | ALIGN | cad_tools.align_transform |
| Esticar (Stretch) | STRETCH | cad_tools.stretch_points |
| Escalar (Scale) | SC | comandos + cad_tools.scale_points |
| Igualar propriedades | MA / MATCHPROP | CommandManagerTopo2 |
| Breaklines no MDT | BREAKLINE | terrain2.TIN2 + enforce_edges |
| Mapa de declividade | DECLIV | terrain2.slope_map |
| Mapa hipsometrico | HIPSO | terrain2.hypsometric_map |
| Mapa de inundacao (area/volume) | INUNDA | terrain2.flood_map |
| Volume entre MDTs | VOL2MDT | terrain2.volume_between |
| Plato plano e inclinado + taludes | PLATO | terrain2.plateau_volume |
| Gabarito de secao tipo | ARRU | roadwork.road_template |
| Terraplanagem de arruamento + nota de servico | ARRU | roadwork.road_earthwork |
| Loteamento (testada/area minima, numeracao) | LOTE | cad_tools.subdivide_lots |
| Folha padrao A0-A4 + carimbo | FOLHA | sheet.sheet_polys |
| Malha de coordenadas com cruzetas | FOLHA | sheet.coord_grid |
| Norte e legenda | FOLHA | sheet.north_arrow / legend |
| Planta de situacao / localizacao | SITUACAO | sheet.situation_plan |
| Raster georreferenciado (.TFW/.JGW/.PGW) | RASTER | core/raster.py |

## Avisos tecnicos
1. **Breaklines**: aplicadas por densificacao + troca de diagonal (flip). Arestas
   nao enforceaveis removem o triangulo conflitante. Confira o MDT em zonas
   de breaklines muito proximas.
2. **Mapas tematicos**: celulas quadradas agrupadas em faixas (runs). A area e
   a soma das celulas; reduza o passo para maior precisao.
3. **Taludes do plato**: estimados por faixa de distancia ao poligono, com
   razao 1V:nH. Para peca definitiva, valide por secoes transversais.
4. **Prancha INCRA**: carimbo, moldura e malha sao modelos editaveis. Adeque
   campos e layout a norma tecnica vigente antes de protocolar.
5. **Raster**: sem world file, o posicionamento usa pixel/origem informados.
   Mosaicos de satelite online nao sao baixados (sem acesso a rede).

## Ainda pendente (Fase 3)
- Descarregamento direto de estacao total / GNSS (serial/USB).
- Processamento de vetores GNSS e pos-processamento.
- Curva espiral/clothoid, superelevacao e superlargura.
- Intersecoes viarias e projeto de arruamento completo (greides multiplos).
- Suavizacao de curvas de nivel e rotulagem automatica avancada.
