# VitaCAD - Onda 1E: camadas genericas do GeoPackage (QGIS) e atributos de pontos

Exige a Onda 1C (core/gpkg.py, core/gpkg_cmd.py). Nao altera o codigo das ondas 1C/1D.

## Comandos novos (digite no VitaCAD)
GPKG LAYERS obra                      lista camadas, colunas e o mapeamento sugerido
GPKG GPREVIA obra [tabela] [opcoes]   mostra o que seria importado (nada e alterado)
GPKG GIMPORT obra [tabela] [opcoes]   importa; UNDO desfaz
GPKG GEXPORT obra [tabela]            grava os pontos topograficos (com atributos) na tabela pontos_topograficos
PTINFO [nome]                         E, N, Z, codigo, descricao e atributos extras de um ponto

Se o arquivo tiver uma unica camada fora do padrao vc_*, a tabela pode ser omitida.

## Opcoes (chave=valor)
nome=col z=col codigo=col desc=col     colunas de origem (use - para ignorar); se omitidas, sao adivinhadas pelo nome
attrs=sx,sy | auto | -                 colunas que viram atributos extras do ponto (auto = todas as demais)
layer=CAMADA                           camada CAD de linhas/poligonos (padrao GPKG_<TABELA>)
modo=atualizar | pular | novo          o que fazer com nomes ja existentes (padrao: atualizar)
prefixo=TXT                            prefixo nos nomes dos pontos
tipo=pontos | linhas | poligonos       filtra pelo tipo de geometria

## Regras
- Pontos: nome, cota, codigo e descricao vem das colunas mapeadas; sem coluna de cota usa o Z da geometria ou 0.
  As demais colunas (sigmas, PDOP, metodo...) ficam em SurveyPoint.attrs; valores vazios nao entram.
- Reimportar nao duplica: pontos casam por nome; linhas e poligonos pela chave arquivo/tabela:fid.
  Mudou so atributo: atualiza sem redesenhar o ponto.
- Linhas viram polilinhas; poligonos viram polilinhas fechadas (so o contorno externo; furos geram aviso);
  Multi* viram varias entidades.
- Sem reprojecao; camada sem CRS (EPSG -1/0) importa com nota.
- GEXPORT cria a tabela se nao existir; se existir, exige as colunas necessarias; atualiza por nome; nao remove pontos sumidos.
- Atributos extras vivem no desenho aberto e na ponte GeoPackage; nao vao para o DXF.
- Pontos ja em vc_vertices tambem entram: GPKG GIMPORT obra vc_vertices (ou obra__vc_vertices).

## Aplicar
python aplicar_gpkg_1e.py --check
python aplicar_gpkg_1e.py
python -m pytest tests -q
Reverter: python aplicar_gpkg_1e.py --reverter

## Teste sugerido (seu arquivo obra.gpkg)
GPKG LAYERS obra
GPKG GPREVIA obra obra__vc_vertices
GPKG GIMPORT obra obra__vc_vertices
PTINFO <nome de um ponto>
GPKG GEXPORT obra     (abra a tabela pontos_topograficos no QGIS, edite um sigma e salve)
GPKG GIMPORT obra pontos_topograficos
