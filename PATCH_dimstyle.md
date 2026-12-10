# VitaCAD - Fase 5a: estilos de cota (modelo, unidades, desenho, persistencia)

Sem janela ainda (parte 5b). Tudo pode ser testado pelo console com o comando DSTYLE.

## O que muda
- `model/dimstyle.py`: DimStyle ganha campos novos (no fim, valores padrao): fonte/negrito/italico/cor do texto,
  posicao do texto, cor das linhas, terminadores 1/2/raio-diametro, ocultar linhas de extensao, separador decimal e de
  milhar, arredondamento, supressao de zeros, unidade angular (graus/DMS/grados), descricao. Construcao posicional antiga continua valendo.
  Estilos embutidos novos: TOPO_BR (virgula decimal, milhar com ponto) e ARQ_TICK (tracos obliquos, texto centralizado).
- `model/dimstyle_ext.py`: StyleBookEx (usado pelo modelo) - novo, copiar, modificar (tudo ou nada), renomear (atualiza as cotas),
  excluir (bloqueia PADRAO, o atual e estilos em uso, ou migra com substituto), restaurar embutido, comparar, importar/mesclar;
  validacao de cada campo; formatacao de numero e de angulo; FIELDS descreve os campos (a janela 5b monta o formulario a partir dele).
- `model/dim_render.py`: desenha a cota a partir do estilo (terminadores fechada/aberta/obliqua/ponto/nenhum, afastamento e
  extensao das linhas, posicao do texto, fonte/cor, setas para fora quando a cota e curta). Ainda nao ligado ao desenho (5b).
- `core/dimstyle_store.py`: biblioteca do usuario em ~/.vitacad/dimstyles.json (gravacao atomica, copia .bak, arquivo
  corrompido vai para .corrupt-DATA e o programa abre normalmente), exportar/importar arquivo (RENAME|SKIP|OVERWRITE).
- `core/dimstyle_cmd.py`: comando DSTYLE.
- Cada cota guarda o nome do estilo em `dim_style` quando um estilo e aplicado.

## DSTYLE
LIST | SHOW [nome] | FIELDS | SET nome | NEW nome [base] | COPY orig novo | RENAME velho novo
MOD nome campo=valor ... (ex.: MOD Meu text_height=3 arrow_first=tick font="Segoe UI" decimal_sep=,)
DELETE nome [REPLACE outro] | RESET nome | DIFF a b | APPLY [nome] [SEL] | SAVE | LOAD | EXPORT arq [nomes] | IMPORT arq [modo]
Alteracoes entram no UNDO e sao salvas na biblioteca na hora.

## Aplicar
python aplicar_dimstyle.py --check
python aplicar_dimstyle.py
python -m pytest tests -q
Reverter: python aplicar_dimstyle.py --reverter   (edita model/dimstyle.py, model/cad_model_fase3.py e main.py)

## Limites conhecidos
- Estilos ficam na biblioteca do usuario (valem para todos os desenhos); ainda nao sao gravados dentro do DXF.
- Desfazer (UNDO) restaura os estilos do ponto anterior, mas nao remove um estilo criado depois dele.
- As cotas ja existentes so mudam de aparencia apos DSTYLE APPLY e depois que a 5b ligar o desenho por estilo.
