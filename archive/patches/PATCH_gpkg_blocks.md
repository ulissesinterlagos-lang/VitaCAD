# VitaCAD - GeoPackage: blocos (insert) como pontos (opcao A da 1D)

Exige a 1D (aplicar_gpkg_bridge.py). Edita so core/gpkg_bridge.py (9 ancoras exatas; --check confere antes de gravar).

## O que muda
- Exportar: cada INSERT vira um ponto em vc_pontos (kind "insert"; props: block, scale, rotation; uid/origin/created da entidade).
  As DEFINICOES dos blocos usados (e dos aninhados) vao em vitacad_meta["blocks"] (JSON). O relatorio deixa de contar insert como perda.
- Importar: o ponto volta a ser INSERT. Se o bloco nao existe no desenho, a definicao do arquivo e recriada (com aninhados e camadas).
  Se existe e e diferente, mantem a do desenho e avisa. Insert cujo bloco nao esta no desenho nem no arquivo e ignorado (perdas).
- Mesclar por UID: mudar posicao/escala/rotacao do ponto no QGIS atualiza o insert; igual = nada a fazer; uid que era outro tipo = substituido.
- No QGIS aparece so o ponto de insercao (props mostram bloco, escala e rotacao); a geometria do bloco nao vira feicao.

## Aplicar
python aplicar_gpkg_blocks.py --check
python aplicar_gpkg_blocks.py
python -m pytest tests -q
Reverter: python aplicar_gpkg_blocks.py --reverter (so o gpkg_bridge.py volta; arquivos novos ficam)

## Teste sugerido
GPKG EXPORT obra          (relatorio: sem "bloco (insert)" nas perdas; nota sobre pontos de insercao)
GPKG PREVIA obra          (tudo igual)
No QGIS: vc_pontos, kind = insert; mova um ponto e salve; GPKG PREVIA obra mostra 1 atualizacao; GPKG IMPORT obra aplica (UNDO desfaz).
Em um desenho vazio: GPKG IMPORT obra recria os blocos e os inserts.
