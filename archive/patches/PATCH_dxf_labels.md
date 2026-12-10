# PATCH dxf_labels (07/12/2026) - DXF normal (R12): rotulos dos pontos e simbolo no AutoCAD

Sintoma: o DXF abre no AutoCAD, mas os CogoPoints aparecem so como POINT (pontinho), sem nome/cota.
Causa: o VitaCAD desenha o rotulo do CogoPoint so na tela (nao e entidade do desenho); o DXF R12 grava apenas o POINT + XDATA.
O simbolo do POINT no AutoCAD depende de $PDMODE/$PDSIZE (variaveis do cabecalho), que o VitaCAD nao gravava.

Correcao (`core/dxf_labels.py`, pos-processa o texto final do DXF R12, sempre com fallback ao texto original):
- um TEXT por CogoPoint na camada TOPO_PONTOS_TXT (registrada na tabela LAYER), no ponto + (0,5 x altura, 0,5 x altura);
  o conteudo segue os campos do COGOSTYLE (padrao: nome e cota, ex. "P1 574.200"); COGOSTYLE rotulos=nao desliga;
- opcionalmente $PDMODE/$PDSIZE no cabecalho;
- ao ABRIR um DXF (qualquer caminho que restaura os POINT) os TEXT da camada TOPO_PONTOS_TXT sao removidos, porque o proprio
  ponto ja desenha o rotulo (evita duplicar). Textos de outras camadas nao sao tocados;
- comando `DXFPONTOS [STATUS] | ROTULOS=ON|OFF | ALTURA=<unid> | PDMODE=<n|AUTO> | PDSIZE=<n|AUTO>` (config em ~/.vitacad/dxf_pontos.json;
  padrao: rotulos ON, altura 2.0 unidades do desenho). Exemplo para ver o ponto como X dentro de um circulo: `DXFPONTOS PDMODE=35 PDSIZE=1.5`.

Aplicar (exige o pacote dxf_appid ja aplicado, pois a edicao do main.py vem logo apos `dxf_appid.install()`):

    python aplicar_dxf_labels.py --check
    python aplicar_dxf_labels.py
    python -m pytest tests -q

Reverter: `python aplicar_dxf_labels.py --reverter`.

Testes (11, tests/test_dxf_labels.py): rodaram so com modelo/modulos simulados e texto sintetico no sandbox; a suite completa e o salvamento real NAO
foram rodados nesta etapa e nao abri no AutoCAD.

Limites: so DXF R12 (o "DXF normal"). R2000/nativo ainda gravam so o POINT (TEXT em R2000 pede handles/dono; fica para um proximo pacote se desejar).
A altura do texto nao acompanha o tamanho em px da tela: ajuste com ALTURA conforme a escala de plotagem (ex.: 2.0 m para 1:1000).
O simbolo do Point Style (POINTSTYLE) nao e traduzido para PDMODE automaticamente; use DXFPONTOS PDMODE=.
