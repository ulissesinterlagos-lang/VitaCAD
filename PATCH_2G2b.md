# PATCH_2G2b — 2G-2b PPP Produtos Precisos (IBGE)

**Data:** 09/12/2026  
**Versão:** VitaCAD 1.0  
**Autor:** Agente OpenCode

---

## 1. Resumo

Entrega do **2G-2b PPP produtos precisos (IBGE)** — Template de configuração `GNSS/f9p_ppp_ibge.conf` para PPP com produtos precisos do IBGE (SP3/CLK/DCB/ATX).

---

## 2. Arquivos Entregues

| Arquivo | Descrição |
|---|---|
| `GNSS/f9p_ppp_ibge.conf` | **NOVO** — Template PPP para produtos precisos IBGE (SP3/CLK/DCB/ATX) |

### 2.1 Documentos Atualizados

| Arquivo | Alteração |
|---|---|
| `docs/continuidade/VitaCAD_handoff_conversa_5.md` | Bloco VII: 2G-2b marcado como CONCLUÍDO |
| `docs/continuidade/INTEGRACAO_VITACAD.md` | Seção 16 adicionada (2G-2b entregue) |
| `docs/continuidade/ROTEIRO.md` | 2G-2b movido de "fila" para "entregue" |
| `docs/continuidade/BLOCO_IV_VIAS_SINALIZACAO.md` | Cabeçalho atualizado (COMPLETO) |
| `PENDENCIAS_VitaCAD.md` | 2G-2b marcado como CONCLUÍDO |
| `ROTEIRO.md` | 2G-2b movido de "fila" para "entregue" |

---

## 3. Funcionalidades Implementadas

### 3.1 Template `GNSS/f9p_ppp_ibge.conf`

Template pronto para PPP com produtos precisos do IBGE:

- **SP3/CLK**: Orbitas e relógios precisos (formato IGS/IBGE)
- **DCB**: Vieses diferenciais de código (arquivo `.DCB` do IBGE)
- **ATX**: Modelo de antena (usa IGS14 padrão se não informado)
- **Configurações otimizadas**: `pos1-sateph = precise`, `pos1-ionoopt = dual-freq`, `pos1-tropopt = est-ztd`

### 3.2 Uso

```bash
# Exemplo de uso
RTK PPP rover.obs modelo=f9p_ppp_ibge.conf prod=C:\GNSS\produtos_ibge\2026_340 sateph=precise
```

**Produtos IBGE necessários na pasta `prod`:**
- `*.sp3` / `*.SP3` — orbitas precisas (IGS/IBGE)
- `*.clk` / `*.clk_30s` — relógios precisos
- `*.DCB` — vieses diferenciais de código (opcional)
- `*.atx` — modelo de antena (opcional, usa IGS14 se não informado)

**Fontes IBGE:**
- SP3/CLK: `ftp://geoftp.ibge.gov.br/precisos/` (ou espelho SIRGAS)
- DCB: `ftp://geoftp.ibge.gov.br/dados/gnss/dcb/`
- ATX: IGS14 (padrão) ou modelo específico do receptor

---

## 3. Integração Existente

O motor PPP existente (`core/rtk_proc.py`) **já suporta** produtos precisos via:
- `sateph=precise` — usa orbitas/relogios precisos
- `prod=<pasta>` — pasta com arquivos SP3/CLK
- `bia=<arquivo>` — arquivo DCB (vieses de código)

O novo template `GNSS/f9p_ppp_ibge.conf` apenas facilita o uso com produtos IBGE pré-configurados.

---

## 4. Validações Realizadas

| Item | Status |
|---|---|
| Sintaxe Python (`py_compile`) | ✅ OK |
| Testes RTK/PPP existentes (`test_rtk_proc.py`) | ✅ 24/24 passed |
| Suíte completa (regressão) | ✅ 1452 passed, 2 skipped, 0 falhas |
| Template `f9p_ppp_ibge.conf` válido | ✅ Sintaxe OK |

---

## 5. Próximos Passos (Bloco VII)

| # | Item | Prioridade |
|---|---|---|
| 1 | **2G-3** Import `.pos` → pontos | Alta |
| 2 | **2G-4** RTK em tempo real | **Última** (conforme decisão) |
| 3 | **DXF R2000 com cota** | Média |
| 4 | **Terminadores** DAN/DCO/DBA/DOR | Média |
| 5 | **Estilos de cota no DXF** | Média |
| 6 | **Aviso QFont** | Baixa |
| 7 | **Modo de projeto** DXF/GIS/Híbrido | Média |
| 7 | **Estilos de ponto** no DXF/GPKG | Baixa |

---

## 6. Como Aplicar/Reverter

```bash
# Verificar
python -m py_compile GNSS/f9p_ppp_ibge.conf

# Testes
python -m pytest tests/test_rtk_proc.py -v

# Suíte completa
python -m pytest tests -q
```

---

**Fim do PATCH_2G2b**