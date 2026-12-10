# VitaCAD - patch aplicar_memorial_coords

## Bug
Memorial com "coordenadas N 7.930.078,62 m e E 510.000,00 m" (N antes de E, milhar BR) nao tinha a coordenada
inicial reconhecida; a restituicao partia de E=0, N=0 (vertice 1 = 0,0; vertice 2 = 6,0477 / 4,0884...).

## O que muda
- `model/coordparse.py` (novo): leitor de coordenadas. UTM: N/E em qualquer ordem, E=/N=, X/Y, Norte/Este/Leste,
  sufixo ("7.930.078,62 m N"), pares sem rotulo apos "coordenadas" (ordem pela magnitude). Numeros: 7.930.078,62,
  7,930,078.62, 7 930 078,62, 7930078.62. Geograficas: GMS com N/S/E/W/O/L, Sul/Oeste, sinal -, decimais com
  virgula/ponto, Lat/Lon/latitude/longitude, 23 32 51,3 S, 23:32:51.3S. Convertidas para UTM (datum SIRGAS2000 por
  padrao; fuso do texto, "MC", ou da 1a coordenada).
- `model/memoparse.py`: usa o leitor novo; a coordenada "ate o marco M-02, de coordenadas N.. E.." de cada trecho
  vira conferencia (nao um elemento); calcula desvio maximo, area por az/dist e area pelas coordenadas; avisa se a
  coordenada inicial nao for encontrada.
- `ui/legal_panels.py` (opcional): mostra os avisos e a conferencia no log do LerMemo.

## Seguranca / premissas
- Nada e inventado: geografica sem hemisferio dentro do Brasil e assumida SUL/OESTE **com aviso**; fora disso nao assume.
- Azimutes/rumos (ex.: 55\u00b056'24", N 45\u00b030' E) nao sao confundidos com coordenadas (testes).
- O desenho continua usando azimute/distancia; as coordenadas declaradas servem de conferencia (aviso se > 0,05 m).
- Conversao geografica->UTM usa a elipsoide do datum (sem transformacao entre datums).

## Aplicar
```
python aplicar_memorial_coords.py --check
python aplicar_memorial_coords.py
python -m pip install pytest
python -m pytest tests -q
```
Reverter: `python aplicar_memorial_coords.py --reverter`.
Depois: LERMEMO > cole o memorial > "Ler" > confira o log (E/N inicial devem ser 510000,00 / 7930078,62).
Nao validado aqui: interface real (PySide6). Validado: logica pura e aplicacao do patch.
