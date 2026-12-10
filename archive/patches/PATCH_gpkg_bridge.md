# VitaCAD - Onda 1D (opcao 1): ponte desenho <-> GeoPackage

Exige a 1C (aplicar_gpkg.py). So acrescenta comandos: nada do desenho, do DXF ou de outros comandos e alterado.

## Comandos
GPKG EXPORT <arq.gpkg> [epsg] [SYNC]   grava o desenho (cria o arquivo se nao existir; sem epsg = CRS indefinido)
GPKG PREVIA <arq.gpkg>                 mostra o que o IMPORT faria, sem alterar nada
GPKG IMPORT <arq.gpkg> [APPEND]        traz as camadas vc_* para o desenho (UNDO desfaz)

## Mapeamento
| Desenho | GeoPackage |
|---|---|
| polilinha fechada / retangulo | vc_parcelas (POLYGON) + vc_vertices (POINT, ordem 1..n, parcela_uid) |
| linha, polilinha aberta | vc_limites (LINESTRING) |
| arco | vc_limites, 64 segmentos; os 3 pontos originais em `props` (reimportar restaura o arco) |
| circulo | vc_limites, anel de 72 segmentos; centro e raio em `props` (reimportar restaura o circulo) |
| texto | vc_textos (POINT; texto, altura, rotacao) |
| ponto topografico (PT) | vc_pontos (POINT; nome, cota z, codigo, descricao em `props`); a cruz e os rotulos desenhados nao sao exportados |
| hachura, cota, bloco | NAO exportados: aparecem no relatorio de perdas |

## Identidade (UID)
Cada feicao leva uid, origin e created da entidade (entidades sem uid recebem um antes de exportar). Reexportar atualiza por UID, sem duplicar;
uma entidade que mudou de tipo (ex.: polilinha aberta que foi fechada) muda de camada do arquivo e perde/ganha os vertices. Sem SYNC, o que
saiu do desenho continua no arquivo; com SYNC e removido. IMPORT mescla por UID (atualiza o que mudou, cria o que e novo, ignora o que e igual);
APPEND importa tudo como entidades novas com uid novo. Pontos topograficos preservam o uid do 1o simbolo.

## Relatorio e garantias
- Relatorio na linha de comando (e guardado em vitacad_meta): contagem por camada (novas/atualizadas/movidas/removidas), perdas por tipo, avisos
  (contorno que se cruza, polilinha degenerada, furos ignorados, uid repetido, props ilegivel...) e notas (discretizacao, CRS).
- Exportar e tudo-ou-nada (transacao): se algo falhar, o arquivo fica como estava. Importar faz um UNDO antes de aplicar.
- Coordenadas sao gravadas/lidas COMO ESTAO: nenhuma reprojecao nem suposicao de datum/epoca; o CRS e o do arquivo (EPSG do GPKG NEW).
- Camadas que nao sao do VitaCAD (criadas no QGIS) sao ignoradas e listadas: a importacao generica, com janela de previa, e a etapa 1E.

## Aplicar
python aplicar_gpkg_bridge.py --check
python aplicar_gpkg_bridge.py
python -m pytest tests -q
Reverter: python aplicar_gpkg_bridge.py --reverter  (so o main.py muda; os arquivos novos ficam)

## Teste sugerido
1. Com o desenho aberto (ex.: o importado do memorial): GPKG EXPORT obra 31983  -> relatorio com camadas e perdas.
2. Abra obra.gpkg no QGIS: vc_parcelas (poligonos), vc_limites, vc_vertices, vc_pontos, vc_textos; edite um atributo ou mova um vertice e salve.
3. No VitaCAD: GPKG PREVIA obra  -> mostra as atualizacoes; GPKG IMPORT obra -> aplica; UNDO desfaz.
4. GPKG EXPORT obra de novo: "atualizadas", sem duplicar.
