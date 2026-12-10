# VitaCAD - Fase 5b: Dimension Style Manager (janela) + barra de espaco inteligente

Exige a fase 5a (aplicar_dimstyle.py) para o gerenciador de estilos; a barra de espaco funciona sozinha.

## Barra de espaco (correcao)
Antes o espaco SEMPRE enviava o texto, entao nao dava para digitar `MULTIPLE DIST`, `DSTYLE NEW Meu Estilo`, `T 0,5`
(Join do PEDIT) nem o conteudo de um TEXT com espacos. Agora (modo SMART, padrao) o espaco envia como Enter, exceto:
- o texto ja tem espaco (entrada com varias palavras);
- o comando digitado recebe argumento: MULTIPLE/MULT, DSTYLE, BASEMAP, MAP, OSNAP, OSMODE, SUGESTOES, FANTASMA, ESPACO
  (para executar sem argumento use Enter);
- um TEXT/MTEXT/TABLE esta ativo (conteudo livre);
- o Join do PEDIT espera "T <tolerancia>".
Campo vazio: espaco continua repetindo o ultimo comando / confirmando. **Ctrl+Espaco** e **Shift+Espaco** sempre inserem espaco comum.
`ESPACO` mostra o modo; `ESPACO TEXTO` = espaco sempre comum (envie com Enter); `ESPACO ENTER` = comportamento antigo; `ESPACO SMART`. Fica salvo.

## Dimension Style Manager
Abre com `DIMSTYLE` (tambem ESTILOCOTA / DDIM), menu Dimension > Dimension Style Manager... e CAD avancado > Cotas
(o DIMSTYLE antigo, que abria uma aba do painel, agora abre esta janela).
- Esquerda: estilos (● atual, * nao salvo, (n) cotas em uso) + Tornar atual, Novo, Copiar, Renomear, Excluir (pede substituto se em uso),
  Restaurar padrao (embutidos), Importar/Exportar (JSON).
- Direita: abas Linhas e setas | Texto (fonte, negrito/italico, cor, altura, posicao) | Unidades | Unidades angulares | Geral,
  previa ao vivo (cota linear + raio) e mensagens de validacao.
- Salvar: um UNDO, grava a biblioteca do usuario e (opcional) atualiza as cotas que usam o estilo.
  Aplicar a todas as cotas / a selecao. Fechar com alteracoes pergunta se salva.
- Cotas com estilo atribuido sao desenhadas por estilo (terminadores, afastamentos, fonte, cores); sem estilo, como antes.
- **Novas cotas usam o estilo atual** (altura/camada/formato do estilo). `DSTYLE NOVAS OFF` (ou a caixa na janela) volta ao tamanho
  automatico antigo (5% do comprimento).

## Aplicar
python aplicar_dimstyle_ui.py --check
python aplicar_dimstyle_ui.py
python -m pytest tests -q
Reverter: python aplicar_dimstyle_ui.py --reverter  (so o main.py muda; os arquivos novos ficam)

## Limites
- Exportar para DXF continua com o desenho de cota antigo (so altura/texto do estilo); o desenho por estilo vale na tela e na impressao.
- Cotas angulares/continuas/base/ordenadas (DAN, DCO, DBA, DOR) recebem texto/altura/camada do estilo, mas nao os terminadores novos.
- Janela e previa nao foram abertas em PySide6 real (testes com PySide6 simulado): se algum controle sair estranho, mande uma captura.
