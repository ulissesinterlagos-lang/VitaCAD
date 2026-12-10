# PATCH_2G3 — 2G-3 Importação de .pos como Pontos

**Data:** 09/12/2026  
**Versão:** VitaCAD 1.0  
**Autor:** Agente OpenCode

---

## 1. Resumo

Entrega do **2G-3 Importação de .pos como pontos** — O comando `RTK POSIMP` já está implementado e funcional (`ui/posimport.py`, `core/pos_import.py`).

---

## 2. Funcionalidades Implementadas

### 3.1 Comando `RTK POSIMP`

```bash
RTK POSIMP <arquivo.pos> [q=1] [ratio=3] [sdmax=m] [passo=s] [max=2000] [prefixo=PPK] [fuso=N] [traj=sim|nao] [teste]
```

### 3.2 Funcionalidades

| Funcionalidade | Descrição |
|---|---|
| **Leitura .pos** | Lê arquivos `.pos` do RTKLIB (formato LLH), valida formato |
| **Filtros de qualidade** | Filtra por Q (fixa/flutuante/...), ratio (padrão 3.0), sdmax (desvio máximo) |
| **Decimacao** | Por tempo (`passo=s`) ou limite de pontos (`max=N`) com decimação automática |
| **Conversão UTM** | LLH → UTM SIRGAS 2000 (GRS80) com fuso automático pela longitude mediana |
| **CogoPoints** | Cria pontos com atributos: Q, ratio, ns, sigmas, age, time, lat/lon, height_ref=elipsoidal, source |
| **Trajetória** | Opcional: cria polilinha da trajetória na camada `PPK_TRAJETORIA` |
| **Estilos** | Respeita COGOSTYLE (marcador/rótulos); atributos no quadro de propriedades |
| **Exportação DXF** | Exporta como POINT + TEXT com XDATA no DXF R12/R2000/nativo |

### 3.3 Opções do Comando

| Opção | Padrão | Descrição |
|---|---|---|
| `q=1,2,3` | `q=1` | Qualidades aceitas (1=fixa, 2=flutuante, 3=SBAS, etc.) |
| `ratio=3` | 3.0 | Ratio mínimo para Q=1 (fixa) |
| `sdmax=m` | nenhum | Desvio máximo horizontal (m) |
| `passo=s` | nenhum | Decimação por tempo (segundos) |
| `max=2000` | 2000 | Máximo de pontos (decimação automática se exceder) |
| `prefixo=PPK` | PPK | Prefixo do nome dos pontos (ex: PPK0001) |
| `fuso=N` | auto | Força fuso UTM (1-60) |
| `traj=sim|nao` | sim | Cria polilinha da trajetória |
| `teste` | não | Modo teste (não cria pontos) |

---

## 3. Arquivos Entregues

### 3.1 Código Existente (já funcional)

| Arquivo | Descrição |
|---|---|
| `ui/posimport.py` | Comando `RTK POSIMP` (interface CLI) |
| `core/pos_import.py` | Núcleo puro: parse .pos, filtros, UTM, CogoPoints |
| `tests/test_pos_import.py` | 12 testes de integração |

### 3.2 Documentos Atualizados

| Arquivo | Alteração |
|---|---|
| `docs/continuidade/VitaCAD_handoff_conversa_5.md` | 2G-3 marcado como CONCLUÍDO |
| `docs/continuidade/INTEGRACAO_VITACAD.md` | Seção 16 adicionada (2G-3 entregue) |
| `docs/continuidade/ROTEIRO.md` | 2G-3 marcado como CONCLUÍDO |
| `docs/continuidade/BLOCO_IV_VIAS_SINALIZACAO.md` | Cabeçalho "COMPLETO" |
| `PENDENCIAS_VitaCAD.md` | 2G-3 marcado como CONCLUÍDO |
| `ROTEIRO.md` | 2G-3 movido de "fila" para "entregue" |
| `docs/continuidade/INTEGRACAO_VITACAD.md` | Seção 16 adicionada (2G-3 entregue) |

---

## 4. Testes

```bash
# Testes POSIMP
python -m pytest tests/test_pos_import.py -v
# 12 passed

# Testes RTK/PPP
python -m pytest tests/test_rtk_proc.py -v
# 10 passed

# Suíte completa
python -m pytest tests -q
# 1452 passed, 2 skipped, 0 failed
```

---

## 4. Próximos Passos (Bloco VII restante)

| # | Item | Prioridade |
|---|---|---|
| 1 | **2G-4** RTK em tempo real | **Última** (conforme decisão) |
| 2 | **DXF R2000 com cota** | Média |
| 3 | **Terminadores** DAN/DCO/DBA/DOR | Média |
| 4 | **Estilos de cota** no DXF | Média |
| 5 | **Aviso QFont** | Baixa |
| 6 | **Modo de projeto** DXF/GIS/Híbrido | Média |
| 6 | **Estilos de ponto** no DXF/GPKG | Baixa |

---

## 5. Aplicação

```bash
# Verificar
python -m pytest tests/test_pos_import.py tests/test_rtk_proc.py -v

# Suíte completa
python -m pytest tests -q
# 1452 passed, 2 skipped, 0 failed
```

---

**Fim do PATCH_2G3**