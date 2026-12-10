# VitaCAD - Calculadora e Extensoes

## Calculadora cientifica (estilo Casio fx-82MS)
- Abrir: comando `CALC` (ou `CAL`), atalho `Ctrl+Shift+K` ou menu Utilitarios.
- Teclado: digite a expressao e pressione Enter (equivale a "=").
- Teclas SHIFT (amarelo) e ALPHA (vermelho); `hyp` + sin/cos/tan = hiperbolicas.
- Modos: Deg/Rad/Gra, Norm 1/2, Fix 0-9, Sci 0-9 (tecla MODE); SHIFT+MODE zera a memoria.
- Memoria: `M+`, SHIFT `M-`; SHIFT `RCL` (STO) + letra guarda o resultado (Ans) na variavel.
- Variaveis: A, B, C, D, E, F, X, Y, M (ALPHA + tecla ou digitando a letra).
- Funcoes: sin cos tan (e inversas), sinh cosh tanh, log, ln, 10^x, e^x, raiz, raiz cubica, x^y,
  raiz n (`root(n,x)`), x!, nPr, nCr, Pol(x,y), Rec(r,theta), Abs, Int, Frac, Rnd, Ran#, %.
- Graus/min/seg: `12°30'15"`; SHIFT `°'"` mostra o ultimo resultado em G°M'S".
- S<=>D: alterna o resultado entre decimal e fracao.
- Nao inclui os modos estatisticos (SD/REG) nem equacoes da fx-82MS.
- "Enviar ao comando" coloca o ultimo resultado na linha de comando.

## Extensoes (equivalente ao AutoLISP/acad.lsp, em Python)
As extensoes rodam por cima do programa, sem alterar nenhum arquivo dele, e so existem
depois de carregadas a cada inicializacao.

Locais carregados ao abrir o VitaCAD:
1. `<pasta do programa>/extensions/startup.py` e `autoload.txt`
2. Pasta do usuario (`%APPDATA%\VitaCAD\extensions` no Windows): `startup.py` e `autoload.txt`
3. Pastas da variavel de ambiente `VITACAD_EXT_PATH`

Comandos: `APPLOAD` (carrega um .py e pergunta se carrega sempre), `EXTLIST`, `EXTRELOAD`.

Exemplo minimo:

    def register(ext):
        @ext.command("LINHA2", alias="L2")
        def linha2(api):
            p1 = yield api.getpoint("Primeiro ponto: ")
            if p1 is None:
                return
            p2 = yield api.getpoint("Segundo ponto: ", base=p1)
            if p2 is None:
                return
            api.add_line(p1, p2)
        ext.menu_item("Linha 2", "LINHA2")

Comando interativo = funcao geradora: cada `yield api.get...()` espera o usuario (clique,
digitacao, Enter = valor padrao/None, Esc cancela). Funcao comum = comando sem entrada.

API (api.*)
- Entrada: getpoint, getstring, getreal, getint, getkword, entsel, ssget.
- Saida: princ, prompt, alert.
- Desenho: add_line, add_circle, add_polyline, add_rect, add_arc, add_text (layer opcional),
  erase, move, copy, rotate, set_layer.
- Consulta: entget, entities, entlast, layers, current_layer, getvar/setvar (grid, snap, ortho,
  osnap, polar, ...).
- Matematica: distance, angle, polar, midpoint, inters, rtos, angtos, deg2rad, rad2deg.
- Comandos nativos: `api.command("ZOOM")` (executa ao terminar a extensao).

Regras: nomes de comando em A-Z/0-9/_; nao podem repetir comandos nativos; um erro na extensao
e mostrado na linha de comando e nao derruba o programa; cada comando e agrupado em um unico
passo de desfazer. Exemplos: `extensions/exemplos/`.
