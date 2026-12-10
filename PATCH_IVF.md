# PATCH_IVF — Bloco IV-F: Tráfego (Interseções, Swept Path, Semáforo, DVP/DVU, LOS)

**Data:** 09/12/2026  
**Versão:** VitaCAD 1.0  
**Autor:** Agente OpenCode

---

## 1. Resumo

Implementação do **Bloco IV-F** do VitaCAD: módulo de engenharia de tráfego com cálculos determinísticos e auditáveis conforme normas brasileiras (CTB, CONTRAN, DNIT, ABNT, MBST Vol. IV, HCM).

**Escopo:**
- **DVU** — Distância de Visibilidade de Ultrapassagem (tabela MBST Vol. IV)
- **DVP** — Distância de Visibilidade de Parada (DNIT/ABNT, atrito por velocidade, greide)
- **LRV** — Linhas de Redução de Velocidade (MBST Vol. IV, cortes corretos)
- **Capacidade/LOS** — Nível de Serviço A–F por tipo de infraestrutura (HCM + DNIT IPR 723)
- **Swept Path** — Simulação de veículos de projeto DNIT (IPR 718) com modelo Ackermann
- **Semáforo** — Dimensionamento Webster + validação CONTRAN Vol. IV
- **Interseções** — Validação geométrica básica (DNIT IPR 718)

---

## 2. Arquivos Entregues

### 2.1 Novos (6 arquivos)

| Arquivo | Descrição |
|---|---|
| `model/trafego.py` | Núcleo puro (sem Qt): todas as funções, dataclasses, enums, tabelas normativas |
| `core/trafego_cmd.py` | Comando `TRAFEGO` com subcomandos CLI, wrapper `install(win)`, `push_undo` |
| `core/trafego_diag.py` | Diagnóstico `TRAFEGO DIAG` / `TRAFEGO REFRESH` (embrulho externo) |
| `tests/test_trafego.py` | 12 classes de teste, 40+ testes unitários do modelo |
| `tests/test_trafego_cmd.py` | Testes de integração dos subcomandos CLI |
| `tests/test_trafego_diag.py` | Testes do diagnóstico |

### 2.2 Alterados (1 arquivo)

| Arquivo | Alteração |
|---|---|
| `main.py` | +2 blocos `try/except` antes de `win.show()`: `trafego_cmd` (após `via_placas_cmd`) e `trafego_diag` (por último, embrulho externo) |

---

## 3. Decisões Normativas (validadas pelo usuário)

| Item | Decisão | Fonte |
|---|---|---|
| **DVU** | Tabela MBST Vol. IV (40–110 km/h), sem interpolação | MBST Vol. IV |
| **LRV** | Cortes: `v < 60` (0,20m), `60 ≤ v ≤ 80` (0,30m), `v > 80` (0,40m) | MBST Vol. IV item 5.2 |
| **DVP** | `t_r = 2,5s` (DNIT IPR 718); atrito por tabela DNIT; greide `f+G` (aclive +) | DNIT IPR 718 |
| **Capacidade** | HCM 2010/2016 por tipo: pista simples (PTSF), múltiplas faixas (densidade), autoestrada (densidade), semafórico (atraso), não semafórico (atraso) | DNIT IPR 723 + HCM |
| **Veículos** | 5 categorias DNIT (VP, CO, O, SR, RE) + especiais (O-14, O-18, C-30, BITREM, RODOTREM, ONIBUS_URBANO) com status `pendente` | DNIT IPR 718 2ª ed. |
| **Swept Path** | Modelo Ackermann simplificado; envelope por convex hull; requer geometria cinemática completa | IPR 718 |

---

## 4. Subcomandos TRAFEGO

```bash
# DVU — Verifica proibição de ultrapassagem
TRAFEGO DVU <velocidade_kmh> <visibilidade_disponivel_m>

# DVP — Calcula distância de parada
TRAFEGO DVP <velocidade_kmh> [t_reacao=2.5] [atrito=auto|valor] [gradiente=0]

# LRV — Largura e cadência
TRAFEGO LRV <velocidade_kmh>

# LOS — Nível de Serviço
TRAFEGO LOS PISTA_SIMPLES <fluxo_total> <fluxo_dir_principal> [opções]
TRAFEGO LOS MULTIPLAS_FAIXAS <fluxo_sentido> <n_faixas> [opções]
TRAFEGO LOS AUTOESTRADA <fluxo> <n_faixas> [opções]
TRAFEGO LOS SEMAFORO <fluxos_json> <saturacoes_json> [opções]
TRAFEGO LOS NAO_SEMAFORO <fluxo> <capacidade>

# Swept Path — Trajetória de veículo
TRAFEGO SWEPT <veiculo_codigo> <caminho_json> [velocidade=20]

# Semáforo — Ciclo Webster
TRAFEGO SEMAFORO <fluxos_json> <saturacoes_json> [opções]

# Interseção — Validação geométrica
TRAFEGO INTERSECAO_VALIDAR <intersecao_json>

# Utilitários
TRAFEGO VEICULOS_LISTA
TRAFEGO CAPACIDADE <n_faixas> [opções]
TRAFEGO DIAG
TRAFEGO REFRESH
```

---

## 5. Aplicação

```bash
# Verificação prévia
python aplicar_ivf.py --check

# Aplicação (cria backups .bak.ivf)
python aplicar_ivf.py

# Validação de sintaxe
python -m py_compile model/trafego.py core/trafego_cmd.py core/trafego_diag.py main.py

# Testes
python -m pytest tests/test_trafego.py tests/test_trafego_cmd.py tests/test_trafego_diag.py -v

# Reversão (se necessário)
python aplicar_ivf.py --reverter
```

**Backups criados:** `main.py.bak.ivf`  
**Log:** `aplicar_ivf.log`

---

## 6. Validação no AutoCAD Real

Após aplicar, testar exportação DXF de uma via com marcas de tráfego:

```bash
# No VitaCAD
VIA GERAR NOME=AV1 SECAO=COLETORA4F HATCH=ON
VIA SINAL AV1 EIXO=LFO-2 LMS=LMS-2 LBO=ON
TRAFEGO SWEPT SR "[[0,0],[20,0],[20,10]]"
DXFCHECK
```

Abrir no AutoCAD real e confirmar:
- [ ] HATCH das faixas abre sem erro "group code 98"
- [ ] Marcas LFO/LMS/LBO visíveis nas camadas `VIA_SH_*`
- [ ] Envelope do swept path (camada `TRAFEGO_SWEEP`) abre como polilinha fechada

---

## 7. Rastreabilidade

Cada cálculo retorna objeto com metadados:
- `metodo`: fórmula utilizada
- `fonte`: norma, edição, parâmetros
- `observacoes`: limitações, hipóteses
- `status_validacao`: `CONFIRMADO_NORMATIVAMENTE`, `REFERENCIA_TECNICA`, `VALIDACAO_PENDENTE`

Exemplo `ResultadoLOS`:
```python
ResultadoLOS(
    los=NivelServico.C,
    indicador_principal="densidade (veic/km/faixa)",
    valor_indicador=25.3,
    procedimento="HCM Capítulo 12 (Multilane Highways) - HCM 2010/2016",
    parametros={...}
)
```

---

## 8. Limitações Conhecidas

1. **Veículos especiais (nível 2)**: geometria cinemática incompleta (`entre_eixos`, `balanços`, `articulação`, `ângulo_esterço` = `None`). Swept path usa aproximação baseada em raios mínimos tabelados. **Não usar em projeto executivo sem validação.**

2. **DVP tabela de referência**: `dvp_tabela_referencia()` retorna `None` — implementar quando tabela oficial DNIT for selecionada.

3. **Swept Path**: modelo Ackermann simplificado (não considera dinâmica de suspensão, deriva de pneus, múltiplos eixos articulados). Para projeto executivo, validar com software dedicado (AutoTURN, etc.).

4. **HCM edição**: código referencia "HCM 2010/2016" — confirmar edição exata adotada pelo DNIT (Resolução DNIT nº 10/2023).

5. **Interseções**: validação geométrica básica apenas. Falta: perfil longitudinal, supressão de visibilidade, ilhas de canalização detalhadas.

---

## 9. Próximos Passos (Bloco IV-G)

- Persistência da via no DXF/GPKG (UID, sidecar)
- Serialização de `model.vias` no DXF (XDATA/R12, tabelas/R2000)
- Reaplicação automática de `VIA SINAL` ao reabrir DXF

---

## 10. Checklist de Entrega

- [x] `model/trafego.py` reescrito do zero (sem reaproveitar `model/trafego.py` antigo)
- [x] `core/trafego_cmd.py` com padrão `install(win)`, `push_undo`, `ARG_COMMANDS`
- [x] `core/trafego_diag.py` instalado por último (embrulho externo)
- [x] `main.py` com 2 blocos `try/except` nas posições corretas
- [x] Testes unitários (`test_trafego.py`: 40+ testes)
- [x] Testes de integração (`test_trafego_cmd.py`, `test_trafego_diag.py`)
- [x] `aplicar_ivf.py` com `--check`, `--reverter`, `--dry-run`, backup, log, compilação
- [x] `PATCH_IVF.md` documentado
- [ ] `python -m pytest tests/test_trafego.py tests/test_trafego_cmd.py tests/test_trafego_diag.py -v` passa
- [ ] `python -m pytest tests -q -rs` (suíte completa) não regressão
- [ ] Validação no AutoCAD real (DXFCHECK + abertura)

---

**Fim do PATCH_IVF**