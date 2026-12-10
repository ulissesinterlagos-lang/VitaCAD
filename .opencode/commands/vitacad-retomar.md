# Protocolo de Retomada — VitaCAD (OpenCode)

## Primeira mensagem sugerida
"Leia o handoff #5 (`docs/continuidade/VitaCAD_handoff_conversa_5.md`) e o prompt mestre rev. 4 (`docs/continuidade/PROMPT-MESTRE-ABSORCAO-FUNCIONAL-ESTRUTURADA-rev4.md`). Confirme o estado (seção 5 do handoff #5) e proponha a próxima fase (seção 8 do handoff #5). Não gere arquivos antes da minha autorização."

## Fontes de continuidade (ler nesta ordem)
1. `docs/continuidade/VitaCAD_handoff_conversa_5.md` — estado, protocolo, arquitetura, descobertas, próximos passos (substitui o handoff #4)
2. `docs/continuidade/PROMPT-MESTRE-ABSORCAO-FUNCIONAL-ESTRUTURADA-rev4.md` — escopo funcional, mapa de aderência (2-B), fila vigente
3. `docs/continuidade/INTEGRACAO_VITACAD.md` — fases, protocolo de entrega, atualização de 08/12 (seção 10)
4. `docs/continuidade/BLOCO_IV_VIAS_SINALIZACAO.md` — Bloco IV: etapas, arquitetura, valores do MBST Vol. IV, backlog
5. `PENDENCIAS_VitaCAD.md` e `ROTEIRO.md` — pendências e fila
6. `docs/referencia/VitaCAD_ref/00_INDICE.md` e `MANIFEST.json` — árvore e hashes (08/12/2026 22:00)
7. `docs/referencia/VitaCAD_ref/03_NOMES.json` — identificadores reais
8. Código-fonte e testes existentes — fonte de verdade

## Regras de autorização
- Trabalhar em fases/blocos; não gerar arquivos antes de "siga com o bloco X"
- Identificadores de leitura direta ou `03_NOMES.json` (nunca busca por trechos nem memória)
- Entrega padrão: ZIP + `aplicar_<tag>.py` + testes + `PATCH_<tag>.md`
- `cad_viewport.py` núcleo protegido; `via_sinal_diag` por último entre vias em `main.py`
- Soberania normativa brasileira (CTB/CONTRAN/DNIT/ABNT; MBST Vol. I–IX)

## Fila vigente (atualizado em 09/12/2026)
Concluídos: Blocos I, II, III; DXF/AutoCAD (incluindo correção HATCH group code 98 em `dxf_hatch2`); IV-A (vias), IV-B (VIAEIXO/VIA EIXO - desenho ponto a ponto do eixo com fantasma), IV-C completa (todas as marcas horizontais MBST Vol. IV), IV-D (biblioteca de placas MBST Vol. I–III e VIII com comando VIA PLACA), IV-E (quantitativos/orçamento).

Pendentes (nesta ordem):
1. **Confirmações sem código** (ver `PENDENCIAS_VitaCAD.md`, seção 0): `pytest -rs`; abrir no AutoCAD uma via com marcas (`DXFCHECK` antes); reabrir DXF com rótulos no VitaCAD; relatar `VIA JANELA` e janela de quantitativos (`VIAQUANT`).
2. **IV-F** (interseções, swept path, semáforo, DVP/DVU, LOS — **reescrever `model/trafego.py`, não reaproveitar**): remover tabela SICRO com preços inventados e placas incompatíveis com MBST (já em `model/via_placas.py`).
3. **IV-G** (persistência da via no DXF/GPKG: UID, sidecar).
4. **Bloco V:** integrar `assistente_cad_suite` (pasta `Finalização Leia`) como ferramenta adicional do Assistente.
5. **Bloco VI:** dicionário de ajuda `AJUDA/HELP` com modo e exemplo para todos os comandos, teste de cobertura, `AJUDA LACUNAS`.
6. **Bloco VII:** fila técnica herdada (2G-2b, 2G-3, RTK em tempo real por último, MMQ, etc.).

## Estado dos testes (última execução)
`python -m pytest tests -q -rs`: **1300 aprovados, 1 pulado** (IBGE, exige `VITACAD_HNOR_DIR`), **1 falha** (`test_mmq_outlier_detection` — preexistente, do Bloco VII).

## Novos módulos entregues hoje (09/12/2026)
- `model/via_placas.py` — biblioteca de placas MBST (puro, sem Qt)
- `core/via_placas_cmd.py` — comando `VIA PLACA` (LIST, BUSCAR, INCLUIR, APAGAR, POSICIONAR, POSICAO, INVENTARIO, AJUDA)
- `core/via_eixo_cmd.py` — comando `VIAEIXO`/`VIA EIXO` (desenho ponto a ponto do eixo com fantasma)
- `tests/test_via_placas.py` (16 testes)
- `tests/test_via_placas_cmd.py` (17 testes)
- `tests/test_via_eixo_cmd.py` (10 testes)
- Arquivos alterados: `main.py` (registro de via_placas_cmd e via_eixo_cmd), `core/cmd_catalog_extra.py` (entradas VIAPLACA e VIAEIXO)

## Correções entregues hoje
- `core/dxf_hatch2.py`: não adiciona/mantem grupo 47 para HATCH solido edge-based (corrige erro "expected group code 98" no AutoCAD)
- `tests/test_dxf_hatch2.py`: atualizados 4 testes para refletir o comportamento correto (sem 47 para edge-based)

## Validações pendentes do usuário
- Abrir no AutoCAD uma via com marcas (`VIA GERAR NOME=AV1 SECAO=COLETORA4F HATCH=ON` + `VIA SINAL AV1`) após `DXFCHECK` e relatar
- Reabrir DXF com rótulos de CogoPoints no VitaCAD, confirmar não duplicam
- Relatar janela `VIA JANELA` e janela de quantitativos (`VIAQUANT`)
