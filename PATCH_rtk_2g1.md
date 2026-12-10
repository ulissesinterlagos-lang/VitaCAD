# VitaCAD - Onda 2G-1: RTKLIB (configuracao, deteccao e conversao para RINEX)

O VitaCAD nao traz o RTKLIB. Voce aponta a pasta do release (RTKLIB-EX 2.5.1) e o programa chama o convbin dela.

## Comandos
RTK SETUP <pasta>               pasta que contem convbin e rnx2rtkp (ou a pasta-mae que tem \bin); guarda em %APPDATA%\VitaCAD\rtklib.json
RTK INFO                        executaveis, versao e formatos que o SEU convbin suporta (lidos do proprio convbin)
RTK FORMATOS                    extensao -> formato; formatos validos para fmt=
RTK DETECT <arquivo>            identifica o formato (extensao e assinatura binaria)
RTK CONVERT <arquivo> [opcoes]  converte para RINEX 3.04 (com doppler, SNR e cabecalhos de iono/tempo/salto de segundos)
Opcoes: fmt=ubx|unicore|rtcm3|sbf|nov|... ver=3.04 freq=2 ts=AAAA/MM/DD_hh:mm:ss te=... ti=segundos tr=... dir=pasta excluir=RC hm=marcador ro=opcoes

## Formatos
UBX (F9P e outros u-blox), Unicore binario (.unc; UM982), RTCM 2/3, NovAtel (.gps), Septentrio SBF, Trimble RT17, Hemisphere, SkyTraq, Javad,
NVS, BINEX, Swift SBP e RINEX - os mesmos que o convbin do release lista. .gz e .zip sao descompactados automaticamente.
Formatos proprietarios que o convbin nao le (Trimble .T0x, Leica .m00, Topcon .tps): converta para RINEX no software do fabricante.
Log ASCII do receptor nao converte: grave o log binario.

## Cuidados
- RTCM3 nao traz a semana GPS: sem tr= o convbin usa a data de modificacao do arquivo.
- Reconverter nao mistura: o resultado anterior vira .bak.
- A conversao roda em primeiro plano (arquivos grandes congelam a janela por alguns segundos).
- Testado so com executaveis simulados (usando o texto real do seu convbin -?); a validacao real e no seu Windows com amostras.

## Aplicar
python aplicar_rtk_2g1.py --check
python aplicar_rtk_2g1.py
python -m pytest tests -q
Reverter: python aplicar_rtk_2g1.py --reverter

## Teste sugerido
RTK SETUP C:\caminho\RTKLIB-EX\bin
RTK INFO                       (confira se 'unicore' aparece)
RTK DETECT meu_f9p.ubx
RTK CONVERT meu_f9p.ubx
RTK CONVERT meu_um982.unc      (ou o arquivo binario gravado pelo UM982)
