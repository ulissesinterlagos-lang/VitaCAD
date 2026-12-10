# VitaCAD 1.0

CAD 2D em **Python + PySide6**, com ergonomia e visual do **AutoCAD 2008 Classic**.

## Início rápido
```bash
# Instalação mínima (apenas PySide6)
pip install -r requirements.txt

# Ambiente de desenvolvimento completo
pip install -r requirements-dev.txt

# Executa
python main.py
```

## Testes
```bash
# Rápido
pytest tests/ -q

# Com cobertura
pytest tests/ --cov=core --cov=model --cov=ui --cov=adapters

# Healthcheck completo (imports + testes + lint + git)
python tools/healthcheck.py
```

## Arquitetura
```
ui/          → Janela, painéis, linha de comando
core/        → Comandos, coordenadas, OSNAP, DXF, geoprocessamento
adapters/    → Ponte Model ↔ QGraphicsScene (scene_adapter.py)
model/       → Geometria pura, **sem dependência de Qt**
cad_viewport.py → Núcleo da área de desenho (protegido)
```

## Documentação técnica
- **Continuidade/entregas:** `docs/continuidade/` (handoffs, prompt mestre, integração, blocos IV-VII)
- **Referência (fotografia 08/12):** `docs/referencia/VitaCAD_ref/` (índice, símbolos, comandos, nomes, testes, compat AutoCAD)
- **Pendências/roteiro:** `PENDENCIAS_VitaCAD.md`, `ROTEIRO.md`
- **Agentes/Instruções:** `AGENTS.md`

## Comandos principais
| Grupo | Comandos |
|---|---|
| Desenho | L/LINE, PL/PLINE, C/CIRCLE, A/ARC, REC/RECTANG, H/HATCH |
| Edição | E/ERASE, M/MOVE, CO/COPY, RO/ROTATE, MI/MIRROR, O/OFFSET, TR/TRIM, EX/EXTEND |
| Blocos | I/INSERT, BLOCK, X/EXPLODE |
| Cotas | DLI, DAL, DRA, DDI |
| Camadas/Props | LA, PR/CH, U/UNDO, REDO, RE/REGEN |
| Visual | Z/ZOOM, PAN (botão meio), duplo clique = extents |
| Arquivo | OPEN, SAVEAS, QSAVE (Ctrl+S) |

## Módulos avançados (via linha de comando)
- **Topografia:** `TOPO`, `TOPO2`, `POLIG`, `IRRAD`, `NIVEL`, `MDT`, `CURVAS`, `PERFIL`, `SECAO`, `VOLUME`
- **Legal:** `LEGAL`, `LERMEMO`, `MEMORIALOUT`, `ODSIN`, `SIG`, `COMPARA`, `DESMEM`
- **CogoPoints:** `COGO`, `CPOINT`, `CPEDIT`, `CPLIST`, `CPGROUP`, `CPCONV`, `CPTABLE`
- **Point Style:** `POINTSTYLE`/`DDPTYPE` (menu Format > Point Style)
- **GeoPackage:** `GPKG` (NEW/INFO/CHECK/CRS/EXPORT/IMPORT/PREVIA/LAYERS)
- **RTK/GNSS:** `RTK` (SETUP/CONVERT/PPK/PPP/POSIMP...), `RTK TEMPOREAL`
- **Vias/Sinalização:** `VIA`, `VIAEIXO`, `VIA SINAL`, `VIA PLACA`, `VIA JANELA`, `VIAQUANT`
- **Tráfego:** `TRAFEGO` (DVP/DVU/LOS/SWEPT/SEMAFORO/INTERSECAO_VALIDAR)
- **Edição 2D AutoCAD:** `BREAK`, `CHAMFER`, `ARRAY`, `LENGTHEN`, `DIVIDE/MEASURE`, `POLYGON`, `JOIN`
- **Assistente IA:** `ASSISTENTE` (ferramentas locais)
- **Diagnóstico:** `DIAG SISTEMA [VERBOSE]`, `HELP`/`AJUDA`/`?`, `AJUDA LACUNAS`

## Teclas essenciais
F1 ajuda | F2 histórico | F3 OSNAP | F5/Ctrl+E isoplano | F7 GRID | F8 ORTHO | F9 SNAP | F10 POLAR | F12 DYN
Ctrl+1/2/3 painéis | Ctrl+0 clean screen | Ctrl+S QSAVE | Ctrl+Z/Y undo/redo | ESC cancela | Enter/Espaço/botão direito confirma

## Coordenadas
`100,50` absoluta | `@50,0` relativa | `@100<45` polar | `100<45` polar absoluta | `#100,50` forçada | `100` distância na direção do cursor

## Dependências
- **Obrigatória:** `PySide6>=6.6`
- **Opcionais (por domínio):**
  - `requirements-gis.txt`: `shapely`, `pyproj`, `numpy`
  - `requirements-optional.txt`: `pyserial`, `Pillow`, `numpy`
  - `requirements-assistant.txt`: `llama-cpp-python`
  - `requirements-dev.txt`: `pytest`, `pytest-cov`, `pytest-timeout`, `ruff`
  - `requirements-all.txt`: tudo acima

## Licença
Uso interno / desenvolvimento contínuo.