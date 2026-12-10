# VitaCAD - Quadro de propriedades (Fase A)

## O que muda
- Aba Propriedades ganha um quadro Propriedade/Valor (arvore com secoes): Geral, Ponto topografico (se houver), Geometria, ou Resumo da selecao.
- Linha: pontos inicial/final, dX/dY, comprimento, angulo e azimute. Polilinha: n de vertices, primeiro/ultimo vertice, comprimento
  (aberta) ou perimetro + area + centroide (fechada), menor/maior segmento. Circulo, arco, texto, bloco, hachura e cota com campos proprios.
- Varias entidades: contagem por tipo, camada comum ou *VARIAS*, comprimento e area totais, extensao.
- Sem selecao: resumo do desenho. Duplo clique copia o valor; botao direito copia tudo.
- Pontos topograficos: nome, X, Y, altitude, codigo e atributos livres (p.attrs: sigmas, ratio, Q, hora...). Se attrs['height_ref'] for
  elipsoidal, o quadro marca a altitude como elipsoidal e mostra a pendencia de conversao (hgeoHNOR).
- Nomes dos campos que sumiam: os rotulos do formulario antigo recebem largura minima e sao reafirmados 2,5 s depois.
- Comandos novos: PROPTXT (propriedades da selecao na linha de comando) e PROPDIAG (diagnostico dos rotulos).

## Aplicar
python aplicar_quadro_props.py --check
python aplicar_quadro_props.py
python -m pytest tests -q
Reverter: python aplicar_quadro_props.py --reverter

## Nao validado
A parte Qt (ui/propsboard.py) nao roda no sandbox (sem PySide6): so compilacao e checagem estatica de nomes. A logica (core/propsinfo.py) tem 8 testes.
