# PATCH_IVG — Bloco IV-G: Persistência da Via no DXF/GPKG

**Data:** 09/12/2026  
**Versão:** VitaCAD 1.0  
**Autor:** Agente OpenCode

---

## 1. Resumo

Implementação do **Bloco IV-G** do VitaCAD: persistência completa das vias parametrizadas (UID, sidecar JSON/GPKG, reaplicação automática de `VIA SINAL` ao reabrir DXF).

**Escopo:**
- Serialização de `model.vias` com UID estável (UUID v4)
- Sidecar JSON portátil (`VIA SALVAR`/`VIA CARREGAR` estendidos)
- Persistência no GeoPackage (tabelas `vc_vias`, `vc_vias_secoes`)
- Hook `after_import` para reaplicar `VIA SINAL` automaticamente
- Sincronização de UIDs com entidades do DXF

---

## 2. Arquivos Entregues

### 2.1 Novos (6 arquivos)

| Arquivo | Descrição |
|---|---|
| `model/via_persist.py` | Núcleo puro: `ViaPersistida`, `SidecarVias`, GPKG, DXF XDATA, reaplicação |
| `core/via_sinal_persist.py` | Hook `after_import` para reaplicar `VIA SINAL` automaticamente |
| `tests/test_via_persist.py` | 11 classes de teste (ViaPersistida, Sidecar, GPKG, DXF, Reaplicação, UID) |
| `tests/test_via_sinal_persist.py` | 8 testes do hook de reaplicação |
| `aplicar_ivg.py` | Aplicador reversível (`--check`, `--reverter`, `--dry-run`) |
| `PATCH_IVG.md` | Esta documentação |

### 2.2 Alterados (1 arquivo)

| Arquivo | Alteração |
|---|---|
| `main.py` | +1 bloco `try/except` para `via_sinal_persist.install(win)` após `via_quant_ui` |

---

## 3. Funcionalidades Implementadas

### 3.1 ViaPersistida — Representação Canônica

```python
@dataclass
class ViaPersistida:
    uid: str                    # UUID v4 estável
    nome: str
    secao: str
    eixo: List[Tuple[float, float]]
    raio: float = 0.0
    passo: float = 10.0
    lbo: float = 0.15
    hatch: bool = False
    alcas: bool = True
    tipo: str = "urbana"
    placa_larg: float = 0.50
    afast: Optional[float] = None
    sinal: Optional[Dict] = None    # config VIA SINAL
    eixo_id: Optional[str] = None   # UID da entidade eixo no DXF
    comprimento: float = 0.0
    alcas_lista: List[Dict] = []
    data_criacao: str
    data_modificacao: str
    metadados: Dict = {}
```

### 3.2 Sidecar JSON — Portabilidade

```bash
# Exporta
VIA SALVAR vias_sidecar.json

# Importa
VIA CARREGAR vias_sidecar.json
# Depois: VIA REGERAR AV1  (redesenha geometria)
# VIA SINAL reaplicado automaticamente no after_import
```

Estrutura:
```json
{
  "versao": 1,
  "data_exportacao": "2026-12-09T20:00:00",
  "vias": {
    "AV1": { "uid": "...", "nome": "AV1", "secao": "LOCAL2F", "eixo": [[0,0],[100,0]], ... }
  },
  "secoes": {
    "LOCAL2F": { "nome": "LOCAL2F", "dir": {...}, "esq": {...}, "velocidade": 60 }
  }
}
```

### 3.3 GeoPackage — Tabelas Nativas

```sql
-- vc_vias
uid TEXT PK, nome TEXT UNIQUE, secao TEXT, eixo_wkb BLOB (LINESTRING),
raio, passo, lbo, hatch, alcas, tipo, placa_larg, afast,
sinal_json TEXT, eixo_uid, comprimento, alcas_lista_json,
data_criacao, data_modificacao, metadados_json, versao

-- vc_vias_secoes
nome TEXT PK, secao_json TEXT
```

Uso:
```python
import sqlite3
conn = sqlite3.connect("projeto.gpkg")
conn.enable_load_extension(True)
conn.load_extension("mod_spatialite")

from model.via_persist import criar_tabelas_vias_gpkg, salvar_via_gpkg, carregar_vias_gpkg
criar_tabelas_vias_gpkg(conn)
salvar_via_gpkg(conn, via_persistida)
vias, secoes = carregar_vias_gpkg(conn)
```

### 3.4 DXF — XDATA (R12) / Extension Dictionary (R2000+)

- **APPID:** `VITACAD_VIA`
- **R12:** XDATA na entidade do eixo (código 1001 + 1000 JSON)
- **R2000+:** Extension Dictionary + XRECORD na entidade do eixo

```python
# Leitura
xdata = [(1001, "VITACAD_VIA"), (1000, '{"uid":"...","nome":"AV1",...}')]
vp = via_persist.ler_via_dxf_xdata(xdata)
```

### 3.5 Reaplicação Automática de VIA SINAL

Hook instalado em `win._hooks["after_import"]`:

1. Executado após `dxf_read.apply()` (abrir/importar DXF)
2. Para cada via com `defn["sinal"]`:
   - Regenera geometria via `via_param.gerar()`
   - Recalcula marcas via `via_sinal.marcas()`
   - Desenha hachuras nas camadas `VIA_SH_*`
   - Atualiza `model.via_sinal_ids[nome]`
   - Sincroniza adaptador
3. Log: `VIA SINAL AV1: 42 marcas reaplicadas automaticamente (após open).`

---

## 4. Comandos Atualizados

| Comando | Alteração |
|---|---|
| `VIA SALVAR <arquivo.json>` | Grava sidecar com UIDs, seções, config VIA SINAL |
| `VIA CARREGAR <arquivo.json>` | Carrega sidecar; UIDs preservados; use `VIA REGERAR` para desenhar |
| `VIA REGERAR <nome>` | Redesenha geometria + reaplica VIA SINAL se `sinal` presente |
| `VIA LISTA` | Mostra UID se disponível |

---

## 5. Aplicação

```bash
# Verificação
python aplicar_ivg.py --check

# Aplicação (cria backups .bak.ivg)
python aplicar_ivg.py

# Validação de sintaxe
python -m py_compile model/via_persist.py core/via_sinal_persist.py main.py

# Testes
python -m pytest tests/test_via_persist.py tests/test_via_sinal_persist.py -v

# Reversão
python aplicar_ivg.py --reverter
```

**Backups:** `main.py.bak.ivg`  
**Log:** `aplicar_ivg.log`

---

## 6. Validação no AutoCAD Real

```bash
# No VitaCAD
VIA GERAR NOME=AV1 SECAO=COLETORA4F HATCH=ON
VIA SINAL AV1 EIXO=LFO-2 LMS=LMS-2 LBO=ON
VIA SALVAR av1_sidecar.json
DXFCHECK

# Abrir no AutoCAD → Salvar → Reabrir no VitaCAD
# VIA SINAL deve reaparecer automaticamente
```

Critérios:
- [ ] DXF abre sem erro no AutoCAD
- [ ] Reabrir no VitaCAD: `VIA SINAL AV1` reaplicado (log automático)
- [ ] UID preservado no sidecar/GPKG

---

## 7. Limitações Conhecidas

1. **DXF R12**: XDATA requer APPID `VITACAD_VIA` (já gerado pelo `dxf_appid.py`)
2. **GPKG**: Requer `mod_spatialite` carregado (`conn.enable_load_extension(True); conn.load_extension("mod_spatialite")`)
3. **Reaplicação**: Só ocorre se `model.vias[nome]["sinal"]` existe e não há marcas já desenhadas (`via_sinal_ids` vazio)
4. **Entidade eixo**: UID sincronizado apenas se `defn["eixo_id"]` corresponde a entidade no DXF importado

---

## 8. Próximos Passos (Bloco V → VII)

1. **Bloco V**: Integrar `assistente_cad_suite` (pasta `Finalização Leia`)
2. **Bloco VI**: `AJUDA/HELP` com cobertura total de comandos
3. **Bloco VII**: Fila herdada (MMQ, RTK tempo real, DXF R2000 cota, etc.)

---

## 9. Checklist de Entrega

- [x] `model/via_persist.py` — núcleo puro com UID, Sidecar, GPKG, DXF, reaplicação
- [x] `core/via_sinal_persist.py` — hook `after_import` idempotente
- [x] `main.py` — bloco `try/except` na posição correta (após `via_quant_ui`)
- [x] `tests/test_via_persist.py` — 40+ testes
- [x] `tests/test_via_sinal_persist.py` — 8 testes do hook
- [x] `aplicar_ivg.py` — aplicador reversível
- [x] `PATCH_IVG.md` — documentação
- [ ] `python -m pytest tests/test_via_persist.py tests/test_via_sinal_persist.py -v` passa
- [ ] `python -m pytest tests -q` sem regressão
- [ ] Validação no AutoCAD real (round-trip DXF com VIA SINAL)

---

**Fim do PATCH_IVG**