# Assistente Técnico Fático para CAD (ABNT 2026 — Brasil)
Base de dados + motor de regras + suíte de testes para um assistente de engenharia
embutido em software CAD. Pilares: FÁTICO · EXATO · AUDITÁVEL.
Domínios: Arquitetura, Estruturas, Hidrossanitária, Saneamento, Elétrica,
Topografia/Geociências, Transportes.

## Como usar
1. (opcional) `pip install pytest`
2. `python tests/run_tests.py`   → suíte de regressão (rodar da raiz da suite)
3. `pytest tests/`                → testes unitários das regras
4. `python scripts/build_zip.py`  → recompacta a pasta em zip

## Estrutura
- `config/`   → regras R-001…R-100, municípios (rascunho consultivo), biblioteca de blocos
- `datasets/` → registros de treino por UC (JSONL, 1 registro/linha)
- `dsl/`      → saídas de desenho (JSON) consumidas pelo CAD
- `modules/`  → motor: modelos, regras, fático, auditoria, inferência, correção, orçamento
- `tests/`    → regressão automatizada
- `contexto/` → snapshot integral do projeto

## Avisos
⚠️ Preços (SINAPI/TCPO) e parâmetros municipais são RASCUNHO de treino:
validar com edições vigentes antes de qualquer uso real.
Saída de apoio técnico — requer validação de profissional habilitado (CREA/CAU).
