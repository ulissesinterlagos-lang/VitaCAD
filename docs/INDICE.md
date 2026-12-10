# Índice da Documentação Técnica VitaCAD

## 1. Arquitetura e Estrutura
- [Regras de Arquitetura](arquitetura/regras.md) - Regras `ui → core → adapters → model`, `cad_viewport.py` protegido
- [Padrão de Comandos](arquitetura/comandos.md) - Sessões, `install(win)`, `pick_only`, fantasma, undo
- [Módulos e Extensões](arquitetura/modulos.md) - Como criar módulos novos, wrappers, `main.py` try/except

## 2. Catálogo de Comandos
- [Comandos Básicos](comandos/basicos.md) - Desenho, edição, blocos, cotas, camadas
- [Comandos Avançados](comandos/avancados.md) - Topografia, Legal, CogoPoints, Point Style
- [Vias e Sinalização](comandos/vias.md) - VIA, VIAEIXO, VIA SINAL, VIA PLACA, VIA JANELA
- [Tráfego](comandos/trafego.md) - TRAFEGO DVP/DVU/LOS/SWEPT/SEMAFORO
- [RTK/GNSS](comandos/rtk.md) - RTK, RTK TEMPOREAL, POSIMP
- [GeoPackage](comandos/gpkg.md) - GPKG NEW/INFO/EXPORT/IMPORT/PREVIA
- [Edição 2D AutoCAD](comandos/edit2d.md) - BREAK, CHAMFER, ARRAY, LENGTHEN, DIVIDE/MEASURE, POLYGON, JOIN
- [Assistente IA](comandos/assistente.md) - ASSISTENTE, ferramentas, blocos nativos
- [Diagnóstico](comandos/diag.md) - DIAG SISTEMA, HELP/AJUDA, AJUDA LACUNAS

## 3. Módulos Funcionais
- [Topografia](modulos/topo.md) - Poligonais, nivelamento, MDT, curvas, volumes
- [Legal](modulos/legal.md) - Memorial, SIGEF/INCRA, desmembramento, laudos
- [CogoPoints](modulos/cogopoints.md) - D1 (nativo), D2 (tabela/grupos), D3 (GPKG/DXF/hgeoHNOR)
- [Point Style](modulos/pointstyle.md) - Biblioteca, janela, DXF/GPKG export
- [Vias](modulos/vias.md) - Seções-tipo, eixos, geração, hachuras, quantitativos
- [Sinalização](modulos/sinalizacao.md) - MBST Vol. IV, hachuras, placas, persistência
- [Tráfego](modulos/trafego.md) - DVP/DVU, swept path, semáforo, LOS, veículos DNIT
- [RTK/GNSS](modulos/rtk.md) - RTKLIB, PPK/PPP, NTRIP, hgeoHNOR
- [GeoPackage](modulos/gpkg.md) - Ponte DXF↔GPKG, camadas genéricas, blocos
- [Assistente](modulos/assistente.md) - IA local, catálogo fechado, validador, DSL

## 4. Persistência e Formatos
- [DXF](formatos/dxf.md) - R12, R2000, Nativo; HATCH, DIMSTYLE, terminadores, XDATA
- [GeoPackage](formatos/gpkg.md) - Estrutura, CRS, R-tree, UUID, proveniência
- [ODS/SHP/KML](formatos/outros.md) - Import/export SIGEF, INCRA, cartório

## 5. Testes e Qualidade
- [Suíte de Testes](testes/suite.md) - 1487 testes, stubs PySide6, `conftest.py`, `pytest.ini`
- [Healthcheck](testes/healthcheck.md) - `tools/healthcheck.py` (imports, pytest, ruff, git)
- [DIAG SISTEMA](testes/diag_sistema.md) - Diagnóstico de módulos carregados/falhos

## 6. Continuidade e Entregas
- [Handoff #5](continuidade/VitaCAD_handoff_conversa_5.md) - Estado atual, protocolo, arquitetura, fila
- [Handoff #4](continuidade/VitaCAD_handoff_conversa_4.md) - Histórico até 05/12/2026
- [Prompt Mestre rev.4](continuidade/PROMPT-MESTRE-ABSORCAO-FUNCIONAL-ESTRUTURADA-rev4.md) - Escopo, mapa aderência, fila
- [Integração](continuidade/INTEGRACAO_VITACAD.md) - Fases, protocolo de entrega
- [Bloco IV Vias](continuidade/BLOCO_IV_VIAS_SINALIZACAO.md) - Etapas, MBST Vol. IV, backlog

## 7. Referência (Fotografia 08/12/2026)
- [Índice de arquivos](referencia/VitaCAD_ref/00_INDICE.md)
- [Símbolos](referencia/VitaCAD_ref/01_SIMBOLOS.md)
- [Comandos](referencia/VitaCAD_ref/02_COMANDOS.md)
- [Nomes reais](referencia/VitaCAD_ref/03_NOMES.json)
- [Testes](referencia/VitaCAD_ref/04_TESTES.md)
- [Compatibilidade AutoCAD](referencia/VitaCAD_ref/05_COMPAT_AUTOCAD.md)
- [Comandos CSV](referencia/VitaCAD_ref/06_COMANDOS_VITACAD.csv)
- [Manifest](referencia/VitaCAD_ref/MANIFEST.json)

## 8. Pendências e Roteiro
- [PENDENCIAS_VitaCAD.md](../PENDENCIAS_VitaCAD.md)
- [ROTEIRO.md](../ROTEIRO.md)

---

> **Nota:** A documentação técnica detalhada está em `docs/continuidade/` e `docs/referencia/`.
> Este índice serve como ponto de entrada para navegação.