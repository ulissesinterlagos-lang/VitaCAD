# VitaCAD Topo / Quantitativos - inventario funcional

## Aviso de procedencia
Este inventario foi montado a partir do **conjunto funcional canonico** de softwares
brasileiros de topografia e de quantitativos. **Nao houve consulta online** ao material
do vendor nesta geracao. Itens marcados com (?) precisam de confirmacao contra o manual
oficial do MetricaTOPO / MetricaDIMENSOR.

## MetricaTOPO - confianca alta no dominio
| Funcao | Comando | Status |
|---|---|---|
| Importacao de caderneta (CSV/PNEZD/PENZD, Leica GSI8/16) | IMPORTPTS | ok |
| Exportacao de pontos | EXPORTPTS | ok |
| Pontos cotados com nome/codigo | PT | ok |
| Azimute, rumo, DMS | AZIM | ok |
| Reducao de distancia inclinada / 3D | DIST3D | ok |
| Poligonal por angulos+distancias ou coordenadas | POLIG | ok |
| Erro angular, erro linear, precisao 1:N | POLIG | ok |
| Compensacao Bowditch | POLIG | ok |
| Irradiacao | IRRAD (funcao em model/survey.py) | ok (lib) |
| Nivelamento RE/INT/VANTE + erro + compensacao | NIVEL | ok |
| Area Gauss, perimetro, centroide | AREA / PERIM | ok |
| Divisao paralela ao lado | DIVAREA | ok |
| Divisao por direcao | DIVAREA | ok |
| Divisao passando por ponto | DIVAREA | ok (convexos) |
| MDT / TIN Delaunay | MDT | ok |
| Curvas de nivel + mestras + rotulagem | CURVAS | ok |
| Perfil longitudinal com exagero vertical | PERFIL | ok |
| Secoes transversais | SECAO | ok |
| Volume por plataforma (grid) | VOLUME | ok |
| Volume por secoes (medias das areas) | VOLUME | ok |
| Curva horizontal circular + deflexoes | CURVAH | ok |
| Curva vertical parabolica + ponto alto/baixo | CURVAV | ok |
| Geodesicas <-> UTM (WGS84/SIRGAS2000/SAD69/Corrego Alegre) | UTM | ok |
| Helmert 2D 4 parametros + RMS | HELMERT | ok |
| Quadro de coordenadas | QUADRO | ok |
| Memorial descritivo | MEMORIAL | ok |
| Relatorios TXT/CSV/HTML | todos | ok |

## MetricaDIMENSOR - confianca baixa no escopo do produto
Implementado o superset "dimensionamento / quantitativos":
| Funcao | Comando | Status |
|---|---|---|
| Cotas lineares/alinhadas/raio/diametro (ja existiam) | DLI DAL DRA DDI | ok |
| Quantitativos por camada (comprimento, area, contagens) | QUANT | ok |
| Contagem de insercoes de bloco | QUANT | ok |
| Areas em m2 e hectares | QUANT / AREA | ok |
| Exportacao CSV/HTML de quantitativos | QUANT | ok |

## Nao implementado (declarado)
- Georreferenciamento INCRA com certificação
- Curva espiral / clothoid, superelevacao, superlargura
- Sokkia SDR33 completo, Topcon proprietario, Trimble JobXML
- Compensacao por minimos quadrados rigorosa
- Exportacao KML/Shapefile
- Divisao de area com multiplas solucoes em poligonos concavos

## Arquitetura (nao regressiva)
```
CADModelEx        -> CADModelTopo
CommandManagerEx  -> CommandManagerTopo
VitaCADMainWindow -> VitaCADTopoWindow
```
`cad_viewport.py`, `model/cad_model.py`, `model/cad_model_ext.py` e
`adapters/scene_adapter.py` **nao foram alterados**. Todas as entidades novas usam
kinds ja suportados (line / text / polyline).

`CADModelTopo.snapshot()` aceita o formato antigo (dict de entidades) e o novo
(dict com chave "entities"), preservando o undo pre-existente.