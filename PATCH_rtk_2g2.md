# VitaCAD - Onda 2G-2: RTKLIB PPK/PPP e diagnosticos

Exige a 2G-1 (aplicar_rtk_2g1.py). Usa os seus .conf da pasta GNSS como modelo; eles nao sao alterados.

## Comandos
RTK PPK <rover.obs> <base.obs> [opcoes]   PPK (modelo padrao: *f9p*ppk*.conf)
RTK PPP <rover.obs> [opcoes]              PPP (modelo padrao: *f9p*ppp*.conf; precisa de prod=<pasta com .sp3 e .clk>)
RTK RESUMO <rinex.obs>                    receptor, antena, altura de antena, epocas, sinais (para colar em conversa)
RTK POSSTATS <arquivo.pos>                qualidade, ratio, satelites, sigmas, dispersao
RTK MODELOS                               .conf da pasta GNSS com modo/frequencia/sistemas/orbitas
RTK CONF <modelo.conf>                    parametros principais e caminhos que NAO existem no seu computador

## Opcoes
modelo=arquivo.conf      outro .conf da pasta GNSS (ou caminho completo)
modo=cinematico|estatico|estatico-inicial   (PPK)      modo=ppp-cin|ppp-est   (PPP)
base=lat,lon,h           coordenadas da BASE em graus decimais SIRGAS 2000 e altura ELIPSOIDAL (ex.: -23.55,-46.63,760.12)
basexyz=x,y,z            idem em ECEF       hbase=altura da antena da base (m)     hrover=altura da antena do rover (m)
el=15  sys=GREC  freq=l1+l2      mascara de elevacao, sistemas (G R E C J S I), frequencias
atx=arquivo.atx          padrao: o .atx da pasta GNSS (igs20_2353.atx)       bia=arquivo   vieses (file-dcbfile)
nav=a;b                  navegacao (padrao: .nav ao lado do rover e da base)  prod=pasta    produtos precisos (.sp3/.clk, .gz ok)
sateph=brdc|precise  iono=...  trop=...  ts= te= (AAAA/MM/DD_hh:mm:ss)  ti=segundos  dir=pasta  nome=prefixo  stat=on

## O que cada execucao grava (na pasta do rover, ou em dir=)
<rover>_<modo>.pos        solucoes em lat/lon/altura ELIPSOIDAL, hora GPST
<rover>_<modo>.conf       copia do modelo com so o pedido alterado
<rover>_<modo>.log.txt    comando, codigo de saida, mensagens do rnx2rtkp e estatisticas
A execucao anterior vira .bak. O .stat (residuos) so e gerado com stat=on.

## Avisos importantes
- PPK sem base= usa a posicao do cabecalho do RINEX da base (aproximada): o resultado e preciso so em relacao a base.
- O modelo de PPP traz caminhos de outro computador (igs14.atx, *.DCB). O VitaCAD troca o .atx pelo da sua pasta e limpa o DCB, com aviso.
- Modos com coordenada fixa do rover (fixo/ppp-fixo) ainda nao estao disponiveis.
- O processamento roda em primeiro plano: a janela pode ficar sem resposta ate terminar.

## Aplicar
python aplicar_rtk_2g2.py --check
python aplicar_rtk_2g2.py
python -m pytest tests -q
Reverter: python aplicar_rtk_2g2.py --reverter
