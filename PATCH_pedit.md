# VitaCAD - PEDIT + MULTIPLE

Independente das fases anteriores. Instale **por ultimo** se aplicar varios patches (ele embrulha o gerenciador final).

## PEDIT  (atalho PE)
Clique numa linha, polilinha ou arco - ou selecione antes (janela) e execute PEDIT (varios objetos entram em modo multiplo).
`PEDIT M` = multiplo (clique alterna objetos, Enter confirma). `ALL` seleciona tudo que for editavel.
- Linha/arco -> pergunta "Convert to polyline? <Y>" (mesma entidade: id, layer e cor preservados).
  Arcos ficam aproximados por 48 segmentos (o comando avisa).
- Opcoes (letra ou nome em ingles/portugues): **Close/Open** (C, O) | **Join** (J, UNIR) | **Reverse** (R) |
  **Insert / Move / Delete vertex** (I, M, D) | **Undo** (U) | **Length** (L) | **eXit** (X ou Enter).
- Join: clique nos objetos e Enter; `ALL` une tudo que toque as pontas (em cadeia, mesmo com varios trechos);
  `T 0.01` muda a tolerancia (padrao 0.001). Se a cadeia volta ao inicio, a polilinha fica FECHADA.
- Vertices: clique perto do vertice (10 px). Insert coloca o ponto clicado no segmento mais proximo
  (use OSNAP "Mais proximo" para manter a forma). Nao deixa a polilinha com vertices de menos.
- Nao suportado (aviso): largura, curva ajustada/spline - o modelo de polilinha do VitaCAD e so de vertices retos.
- Cada alteracao entra no UNDO normal.

## MULTIPLE  (atalho MULT)
- **DIST em cadeia**: `MULTIPLE DIST`, `DI M`, ou dentro do DIST (apos o 1o ponto) digite **M**.
  Cada clique (ou coordenada digitada) soma o trecho e mostra "Trecho n | angulo | acumulado".
  Enter / espaco / T = mostra o total (+ dX, dY e reta do primeiro ao ultimo ponto); U desfaz o ultimo trecho;
  C fecha ate o primeiro ponto.  DIST sem M continua igual.
- `MULTIPLE <comando>` repete qualquer comando ate Esc (ex.: `MULTIPLE LINE`, `MULTIPLE CIRCLE`).
  Comandos instantaneos (UNDO, REGEN...) avisam que nao podem ser repetidos.

## Aplicar
python aplicar_pedit.py --check
python aplicar_pedit.py
python -m pytest tests -q
Reverter: python aplicar_pedit.py --reverter

## Nao validado
Uso real no PySide6 (so testado contra um gerenciador simulado com o mesmo contrato). O patch troca as ligacoes
dos sinais de clique/Esc/texto/espaco por versoes embrulhadas - se algum comando se comportar diferente, desligue
removendo o bloco pedit_cmd do main.py (ou --reverter).
