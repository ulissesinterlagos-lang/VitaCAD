# VitaCAD - Onda 1C: GeoPackage minimo (so sqlite3) + comando GPKG

Backend independente: nao mexe no desenho, no DXF nem em nenhum comando existente (so acrescenta o comando GPKG e, se existir,
inclui GPKG/GEOPACKAGE na lista de comandos com argumento da barra de espaco). A ponte DXF<->GeoPackage e a importacao com previa
(1D/1E) vem depois, usando este backend.

## Arquivos
- core/gpkg_crs.py: definicoes WKT1 sem pyproj - 4326, 4674 (SIRGAS 2000), 4618 (SAD69), UTM sul 18S-25S em SIRGAS 2000 (31978-31985),
  SAD69 (29188-29195) e WGS 84 (32718-32725), qualquer zona UTM WGS 84; outros EPSG por register_custom(epsg, nome, wkt).
- core/gpkg.py: GeoPackage 1.3 (application_id GPKG, user_version 10300). Geometrias GeoJSON-like (Point, LineString, Polygon, Multi*, com Z)
  em WKB ISO + cabecalho com envelope; camadas com colunas tipadas; CRS por camada; CRUD de feicoes; extensao/data atualizadas;
  transacoes tudo-ou-nada (inclusive criacao de camadas); criacao atomica do arquivo; check() de integridade e geometrias;
  leitura somente para consulta. Funciona tambem em arquivos criados pelo GDAL/QGIS (funcoes ST_* registradas para os gatilhos do R-tree).
- core/gpkg_cmd.py: GPKG NEW <arq> [epsg] | INFO <arq> | CHECK <arq> | CRS [epsg]; GPKG NEW cria as camadas padrao do VitaCAD:
  vc_parcelas (POLYGON), vc_limites (LINESTRING), vc_vertices (POINT), vc_pontos (POINT), vc_textos (POINT) com colunas
  uid, kind, layer_cad, origin, created, props (e extras em vertices/textos).

## Aplicar
python aplicar_gpkg.py --check
python aplicar_gpkg.py
python -m pytest tests -q
Reverter: python aplicar_gpkg.py --reverter  (edita main.py e, se existir, core/space_rules.py; os arquivos novos ficam)

## Teste sugerido (no VitaCAD)
GPKG NEW teste 31983      -> cria teste.gpkg com as 5 camadas
GPKG INFO teste.gpkg      -> lista camadas, tipos, EPSG, contagem
GPKG CHECK teste.gpkg     -> "GeoPackage OK"
Abra teste.gpkg no QGIS: as camadas aparecem vazias, com CRS SIRGAS 2000 / UTM 23S.

## Limites (por desenho, 1C e minimo)
- Nao cria indice espacial (R-tree) nas camadas novas (arquivos do GDAL/QGIS com indice sao mantidos corretamente ao gravar).
- Sem M, sem curvas (CircularString): arcos e circulos serao discretizados na ponte 1D, com a geometria original em `props`.
- Ainda nao le/grava o desenho: isso e a 1D (com relatorio de perdas e UID preservado).
