# VitaCAD - RTK 2G-2b: processamento em segundo plano

Exige a 2G-1 e a 2G-2.

## O que muda
- RTK PPK, RTK PPP e RTK CONVERT rodam numa thread: a interface nao trava. O progresso aparece na barra de status
  ("passada direta/reversa: hora (Q=n)") e, a cada ~15 s, uma linha na linha de comando. O resultado e escrito ao terminar.
- RTK CANCELAR interrompe o processamento em andamento. Um processamento por vez.
- O .log.txt deixa de guardar as milhares de linhas "processing :" (so mensagens do programa + estatisticas): fica pequeno.
- RTK LACUNAS <rinex.obs>: intervalo nominal, epocas esperadas x recebidas, lacunas, histograma dos intervalos e maiores lacunas.

## Aplicar
python aplicar_rtk_2g2b.py --check
python aplicar_rtk_2g2b.py
python -m pytest tests -q
Reverter: python aplicar_rtk_2g2b.py --reverter

## Observacoes
- Caminhos relativos (rover.obs) valem a partir da pasta de trabalho do VitaCAD; prefira o caminho completo.
- Testado com processos simulados e janela simulada; o agendador real do Qt (QTimer) so se confirma no seu Windows.
