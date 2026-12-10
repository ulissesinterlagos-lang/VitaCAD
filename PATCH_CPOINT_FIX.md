# Patch CPOINT Fix

## Problema
O comando `CPOINT` não aceitava múltiplas opções (`Z=`, `COD=`, `DESC=`, `NOME=`) e coordenadas na mesma linha. O regex `OPT_RX` era guloso e consumia o resto da linha como valor da primeira opção. O método `submit()` não dividia a linha em tokens.

## Correção
1. `OPT_RX`: adicionado `?` para tornar não-guloso (`.*?`)
2. `PointSession.submit()`: usa `T.split_args()` para dividir a linha em tokens e processa cada token sequencialmente (opção OU coordenada)
3. `finish()`: limpa `cm._cmd` e `cm._step` além de `cm._cg`
4. `start()` para `CPOINT`: limpa estado anterior antes de nova sessão

## Arquivos alterados
- `core/cogo_cmd.py` (4 âncoras exatas)

## Como aplicar
```bash
python aplicar_cogo_cpoint_fix.py --check   # dry-run
python aplicar_cogo_cpoint_fix.py           # aplica
python aplicar_cogo_cpoint_fix.py --reverter # reverte
```

## Testes
```bash
python tests/test_cogo_cpoint_fix.py
# Depois do patch, rodar suite completa:
python -m pytest tests/test_cogo_d2.py -v
```