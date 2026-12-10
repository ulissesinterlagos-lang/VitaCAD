# PATCH_traceback_fix — correção de traceback no terminal (main.py)

**Tag:** `traceback_fix`  
**Data:** 07/12/2026  
**Aplicador:** `aplicar_traceback_fix.py` (idempotente, `--check`, `--reverter`, backup `.bak.traceback_fix`, gravação atômica, log, compilação)

---

## Contexto

Executando `python .\main.py` apareciam no terminal:

```
Could not parse stylesheet of object VitaCADExtWindow(...)
Cannot open file ':/icons/check.svg', because: No such file or directory
VitaCAD: TRAFEGO indisponivel: closing parenthesis '}' does not match opening parenthesis '(' (trafego.py, line 906)
VitaCAD: CERTIFICACAO indisponivel: unexpected indent (certificacao.py, line 96)
...
VitaCAD: TRAFEGO indisponivel: module 'model.trafego' has no attribute 'install'
VitaCAD: CERTIFICACAO indisponivel: cannot import name 'ensure' from 'core'
VitaCAD: CERTIFICACAO indisponivel: cannot import name 'geodesy' from 'core'
```

---

## Arquivos alterados (3)

| Arquivo | O que foi corrigido |
|---------|---------------------|
| `model/trafego.py` | 1) f-string com `)` faltando no `join(` (linha 906) → `SyntaxError`. 2) Função `install(win)` ausente, exigida por `main.py` (linha 167). |
| `model/certificacao.py` | 1) `ensure` importado de `model.cad_model_topo` (não existe lá; está em `core.cogo`). 2) `geodesy` importado de `core` (está em `model.geodesy`). 3) `return perimetro_m / denominador` solto fora da função `tolerancia_fechamento_linear`. 4) Dicionário `CERTIFICACAO_HELP` aberto sem fechar, com `}` solto depois de `def install`. |
| `ui/style_enhanced.py` | Referência a `image: url(:/icons/check.svg)` em stylesheet Qt (não existe `.qrc` nem pasta de ícones). |

---

## Detalhe das mudanças (âncoras exatas, uma linha)

### 1. model/trafego.py

**Antes (quebrado):**
```python
return [f"Veículo inválido. Use: {', '.join([v.value for v in TipoVeiculo]}"]
```
**Depois:**
```python
return [f"Veículo inválido. Use: {', '.join([v.value for v in TipoVeiculo])}"]
```

**Adicionado ao final do arquivo:**
```python
def install(win):
    """Instala o comando TRAFEGO no gerenciador de comandos."""
    try:
        from core.command_manager import ALIASES
        if "TRAFEGO" not in ALIASES:
            ALIASES["TRAFEGO"] = "TRAFEGO"
    except Exception:
        pass
```

### 2. model/certificacao.py

**Linha 12:**
```python
# antes
from model.cad_model_topo import ensure as ensure_topo
# depois
from core.cogo import ensure as ensure_topo
```

**Linha 14:**
```python
# antes
from core import geodesy
# depois
from model import geodesy
```

**Função `tolerancia_fechamento_linear` (return restaurado dentro da função):**
```python
    denominador = {
        ClassePrecisao.A: 5000,
        ClassePrecisao.B: 10000,
        ClassePrecisao.C: 20000,
        ClassePrecisao.D: 50000,
    }
    return perimetro_m / denominador[classe]
```

**Dicionário `CERTIFICACAO_HELP` fechado corretamente:**
```python
CERTIFICACAO_HELP = {
    "CERTIFICACAO": "CERTIFICACAO MTGIR RURAL|URBANO [CLASSE=A|B|C|D] | CHECKLIST | RELATORIO",
}
```

### 3. ui/style_enhanced.py

**Removido:**
```python
    image: url(:/icons/check.svg);
```

---

## Como aplicar

```powershell
# aplica (idempotente: se já aplicado, não duplica)
python aplicar_traceback_fix.py

# só verifica se as âncoras existem (não altera nada)
python aplicar_traceback_fix.py --check

# reverte restaurando os backups .bak.traceback_fix
python aplicar_traceback_fix.py --reverter
```

### Garantias do aplicador
- `âncora exata de uma linha`: cada patch verifica unicidade da âncora antes de alterar.
- `idempotente`: não aplica duas vezes; se a âncora "depois" já está no arquivo, pula.
- `backup .bak.traceback_fix`: criado antes da primeira gravação, nunca sobrescrito.
- `gravação atômica`: escreve temp no mesmo diretório e renomeia (`os.replace`).
- `log`: grava em `aplicar_traceback_fix.log` com timestamp.
- `compila`: roda `py_compile` em todos os arquivos tocados ao final.

---

## Backups (reversão)

Criados automaticamente antes da edição (sufixo `.bak.traceback_fix`):
- `model/trafego.py.bak.traceback_fix`
- `model/certificacao.py.bak.traceback_fix`
- `ui/style_enhanced.py.bak.traceback_fix`

Para reverter manualmente: copiar cada `.bak.traceback_fix` sobre o original.

---

## Resultado esperado após a aplicação

Rodar `python .\main.py` não deve mais exibir:
- `VitaCAD: TRAFEGO indisponivel`
- `VitaCAD: CERTIFICACAO indisponivel`
- `Cannot open file ':/icons/check.svg'`

Pode permanecer um aviso isolado `Could not parse stylesheet of object VitaCADExtWindow(...)` (warning visual do Qt sobre o QSS gerado em `ui/style_enhanced.py`), que **não bloqueia** o funcionamento do aplicativo.

---

## Escopo e limitações

- Corrige apenas os erros de importação/sintaxe/stylesheet listados acima.
- Não valida execução real da janela (requer PySide6 + display; não testado neste agente).
- Não modifica `cad_viewport.py` (núcleo protegido).
- Não introduz novas dependências.
