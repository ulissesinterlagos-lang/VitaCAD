# VitaCAD LEGAL - mapeamento do inventario Metrica TOPO / DIMENSOR

Base: documento "Inventario Completo_ Metrica TOPO e Metrica DIMENSOR.md" fornecido
pelo usuario. Este arquivo registra o que foi implementado, o que ficou para a
Fase 2 e o que depende de terceiros/hardware.

## Correcao de escopo
O Metrica DIMENSOR **nao** e software de quantitativos: e plataforma de engenharia
legal / SIG para cartorios de registro de imoveis. O modulo `VitaCAD LEGAL`
implementa esse escopo.

## DIMENSOR - implementado nesta fase
| Inventario | Comando VitaCAD | Modulo |
|---|---|---|
| Restituicao de descricoes tabulares/textuais | `LERMEMO` / `RESTITUI` | model/legal.py |
| Rumos NE/SE/SW/NW | idem | legal.rumo_to_az / az_to_rumo |
| Azimutes 0-360 | idem | legal.restitute |
| Deflexoes a direita/esquerda | idem | legal.restitute |
| Angulos internos/externos (CCW/CW) | idem | legal.restitute |
| Distancias horizontais | idem | legal.restitute |
| Curvas circulares (raio, desenvolvimento, corda, angulo central) | idem | legal.curve_geometry |
| Ponto de amarracao UTM | idem | Element(kind=coord) |
| LerMemo (memorial -> desenho, texto colado/TXT/RTF/DOC/DOCX) | `LERMEMO` | model/memoparse.py |
| Diagnostico de fechamento linear/angular/relativo | `FECHA` | legal.diagnose |
| Tolerancias por classe (presets editaveis) | `FECHA` | legal.TOL_PRESETS |
| Sobreposicao multipla | `SOBREPOE` | topology.overlap |
| Lacunas (gaps) | `GAPS` | topology.gaps |
| Coincidencia de vertices | `SOBREPOE` | topology.vertex_coincidence |
| Conferencia de confrontantes | `SIG` | registry.neighbors |
| Relatorio de sobreposicao | `SOBREPOE` | legal_reports.overlap_report |
| Desmembramento / remembramento | `DESMEM` / `REMEMB` | topology.check_subdivision |
| Laudo tecnico comparativo | `LAUDO` / `COMPARA` | legal_reports.comparative_report |
| Mosaico registral (SIG) por matricula/transcricao/proprietario/INCRA | `SIG` | model/registry.py |
| Busca alfanumerica e espacial | `SIG` | registry.search / at_point |
| Relatorios gerenciais do SIG | `SIG` | registry.stats |
| Planilha .ODS (SIGEF) | `ODSOUT` / `ODSIN` | legal_io.write_ods / read_ods |
| KML / KMZ | `KMLOUT` / `KMLIN` | legal_io.write_kml / read_kml |
| Memorial .DOCX / .RTF / texto corrido e tabular | `MEMORIALOUT` | legal_io + legal_reports |
| Tabela de roteiro perimetrico | `ROTEIRO` / `PERIMAZ` | legal_reports.roteiro |
| Vertices virtuais V / alinhamento P | `VERTVP` | cad_model_legal.insert_virtual_vertices |
| Croquis de sobreposicao (hachura) | `SOBREPOE` | cad_model_legal.draw_area_fill |
| Exportacao PDF | painel Relatorios | QPdfWriter |

## TOPO - gaps fechados nesta fase
| Inventario | Comando | Modulo |
|---|---|---|
| Transposicao de fuso UTM | `FUSO` | geodesy.transpose_zone |
| Conversao Local <-> Georreferenciado (SGL/ENU) | `SGL` | geodesy.utm_to_sgl / sgl_to_utm |
| Datums SIRGAS2000 / SAD69 / Corrego Alegre / WGS84 | painel | geodesy.DATUMS |
| Nivelamento trigonometrico | `NIVELTRIG` | survey_legal.trig_leveling |
| Poligonal enquadrada (apoio em coords + azimutes) | `POLIGENQ` | survey_legal.framed_traverse |
| Compensacao por Transito | idem | survey_legal.transito |
| Locacao: angulo HZ, distancia, azimute + ASCII | `LOCACAO` | survey_legal.stakeout / stakeout_ascii |
| Ajuste geometrico / encaixe (Helmert 4 params) | painel | geodesy.helmert2d |

## Fase 2 (nao implementado ainda)
- TOPO: Multilinha (offset automatico), Taludes (crista/pe), Fillet, Align,
>  Stretch, Scale, MatchProp, raster georreferenciado (.TFW/.JGW), mosaicos.
- TOPO: breaklines no MDT, mapa de declividade, hipsometrico, inundacao,
>  volume entre MDTs, plato inclinado com taludes, arruamentos, gabaritos de secao.
- TOPO: folha padrao INCRA A0-A4 com carimbo/malha/cruzetas, planta de situacao,
  loteamento (quadras/lotes, testada e area minimas, memoriais em lote).
- TOPO: descarregamento direto de estacao total/GNSS (serial/USB), processamento
  de vetores GNSS.
- DIMENSOR: shapefile (.SHP), consulta/extracao automatica do portal SIGEF,
  integracao ONR (RIB/SAEC), vistoria virtual (Google Earth/Street View),
  retificacao de matricula assistida.

## Dependencias de terceiros / hardware (nao fazivel offline)
| Item | Motivo |
|---|---|
| Descarregamento de estacao total / GNSS | requer porta serial/USB e protocolo do fabricante |
| Mosaicos Google / vistoria de rua | requer rede e licenca de API |
| Consulta SIGEF / ONR (RIB/SAEC) | requer rede, certificado digital e contrato |
| .DWG nativo | formato proprietario; use DXF |
| .DOC binario legado | leitura heuristica apenas; .DOCX e .RTF sao completos |

## Avisos tecnicos obrigatorios
1. Areas de **sobreposicao e lacuna** em poligonos concavos nao convexos sao
   obtidas por **integracao numerica** (passo configuravel). O relatorio informa
   o metodo e o erro estimado. Casos convexos e de contencao usam area **exata**.
   Para laudo definitivo, reduza o passo e confira o erro estimado.
2. Os **presets de tolerancia** sao valores de trabalho editaveis. Confirme os
   limites na norma tecnica vigente (INCRA / normas do CNJ / NBR) antes de
   emitir peca certificada.
3. A planilha **.ODS** gerada segue a estrutura de abas do SIGEF (Identificacao,
   Vertices, Perimetro). O layout aceito pelo portal muda por versao; valide
   antes de submeter.
4.Vertices **V/P** sao inseridos geometricamente; a classificacao normativa
   (virtual, par, tipo de limite) deve ser revisada pelo responsavel tecnico.
