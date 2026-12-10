# PATCH_bloco1_fixes — Bloco I (Correcoes Imediatas)

## Escopo
1. **Bug `CPOINT` (`core/cogo_cmd.py`, `_next_name()`)**: usa exatamente o nome informado em `NOME=` quando nao ha conflito em `used`; acrescenta sufixo numerico sequencial apenas em caso de colisao (corrige `NOME=PT001` -> `PT0011`).
2. **Paineis com campos sem rotulo (`ui/form_labels.py`)**: modulo nao invasivo que percorre todos os `QFormLayout` da janela (`TopoPanel`, `Topo2Panel`, `LegalPanel`, `Dimensor2Panel`, `Fase3Panel`, `Fase4Panel`, `PropertiesPanel`, etc.), aplica largura minima (`MIN_LABEL_W = 96`), `QSizePolicy.Preferred`, `DontWrapRows` e `show()` nos rotulos nao vazios, reconecta troca de abas e adiciona os comandos de diagnostico `FORMDIAG` e `FORMFIX`.

## Arquivos novos
- `ui/form_labels.py`
- `tests/test_bloco1_fixes.py`
- `aplicar_bloco1_fixes.py`
- `PATCH_bloco1_fixes.md`

## Edicoes por ancora exata (uma linha)
- `core/cogo_cmd.py`: insere `if pre not in used: return pre` antes de `while "%s%d" % (pre, i) in used:`.
- `main.py`: instala `ui.form_labels.install(win)` em bloco `try/except` antes de `win.show()`.
- `tests/test_cogo_d2.py` (opcional): ajusta a expectativa de `nome=PT` com 3 cliques de `{"PT1", "PT2", "PT3"}` para `{"PT", "PT1", "PT2"}`.

## Como aplicar
```powershell
python aplicar_bloco1_fixes.py --check
python aplicar_bloco1_fixes.py
python -m pytest tests -q
```

## Como reverter
```powershell
python aplicar_bloco1_fixes.py --reverter
```
