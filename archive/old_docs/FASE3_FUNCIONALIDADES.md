# VitaCAD - FASE 3

## Implementado
| Inventario | Comando | Modulo |
|---|---|---|
| Curva de transicao / clothoid (A, theta_s, p, k, Ts, Es, Lc) | ESPIRAL | model/clothoid.py |
| Alinhamento espiral-curva-espiral + TS/SC/CS/ST + deflexoes | ESPIRAL | clothoid.scs_report |
| Superelevacao por raio/velocidade + transicao | SUPERELEV | model/superelev.py |
| Superlargura por arraste + allowance | SUPERELEV | superelev.widening |
| Intersecao viaria: cruzamento e 4 concordancias de guia | INTERSEC | model/intersection.py |
| Caminho de giro (dianteiro/traseiro, arraste) | GIRO | intersection.turn_path |
| Caderneta Sokkia SDR33 / SDR2x | CADERNETA | core/fieldbook.py |
| Caderneta Topcon GTS-7 / FC-5 | CADERNETA | fieldbook.parse_gts7 |
| Caderneta Nikon RAW | CADERNETA | fieldbook.parse_nikon |
| Trimble JobXML | CADERNETA | fieldbook.parse_jobxml |
| LandXML (CgPoints) import/export | LANDXML | fieldbook.parse_landxml / export_landxml |
| Reducao de observacoes polares a coordenadas | CADERNETA | fieldbook.observations_to_points |
| Descarregamento serial (perfis Leica/Sokkia/Topcon/Nikon) | DESCARREGAR | core/serial_link.py |
| Simulador de equipamento (teste offline do pipeline) | DESCARREGAR | serial_link.LoopbackLink |
| Suavizacao de curvas (Chaikin / Catmull-Rom) | SUAVIZAR | model/contour_smooth.py |
| Rotulagem de curvas sem colisao | ROTULARCURVAS | contour_smooth.label_contours |
| Estilos de cota nomeados (DIMSTYLE) | DIMSTYLE | model/dimstyle.py |
| Mosaico XYZ/TMS: matematica, cache, plano afim UTM | MOSAICO | core/tiles.py |
| Download de tiles com opt-in explicito | MOSAICO | tiles.fetch_tile |
| Fila offline SIGEF/ONR + pacote JSON | SIGEF / FILA | core/sigef_client.py |
| Importador de resposta (.ods/.json/.kml/.xml/memorial) | SIGEF | sigef_client.parse_response |
| Cliente HTTP com certificado (opt-in) | SIGEF | sigef_client.OnlineClient |
| DXF R2000 nativo: BLOCK/INSERT/HATCH/LWPOLYLINE | DXF2000 | core/dxf2000.py |

## Bloqueios declarados (nao contornaveis por software)
| Item | Exige |
|---|---|
| Porta serial/USB fisica | `pip install -r requirements-optional.txt` + equipamento conectado |
| Download de tiles de satelite | rede + direito de uso/licenca do provedor (opt-in na UI) |
| Consulta/envio SIGEF e ONR (RIB/SAEC) | endpoint oficial + certificado digital + credenciamento |
| .DWG nativo | formato proprietario; use DXF R12/R2000 |

## Avisos tecnicos obrigatorios
1. **Superelevacao/superlargura**: tabelas sao valores de trabalho editaveis.
   Conferir norma vigente (DNIT/DER/AASHTO) antes de projeto executivo.
2. **Clothoid**: integracao numerica por Simpson; malha refinada automaticamente
   com o angulo da espiral. Erro tipico < 1e-6 m em raios usuais.
3. **Mosaico**: tiles Web Mercator sao reprojetados por transformacao afim local
   ajustada em 3 cantos. O relatorio informa o **residuo no 4o canto** em metros;
   use zoom >= 15 para precisao metrica.
4. **DXF R2000**: cotas gravadas explodidas (linha+texto) para compatibilidade
   universal; DIMSTYLE nativo do DXF fica para a Fase 4.
5. **SDR33**: leitura por campos de 16 caracteres; variantes de firmware com
   largura diferente podem exigir ajuste do perfil.

## Fase 4 (pendente)
- Paper Space / Layouts com viewports e plotagem em escala.
- DIMSTYLE nativo no DXF e cotas angulares/continuas/ordenadas.
- Hachura associativa com ilhas e padroes ANSI/ISO completos.
- QUndoStack com nomes de comando e macro-agrupamento.
- Nuvem de pontos e superficies com breaklines avancadas.
- TEXT/MTEXT editavel no local e TABLE.
