# VitaCAD - Fase 1: atalho "Imagens de mapa" (BASEMAP)

Requer antes: `aplicar_prompt_basemaps_pdf.py` (o patch aborta com aviso se faltar).

## O que entra
- Em **Dimensor / Legal > SIG e intercambio** (menu e botao da barra): submenu **Imagens de mapa** com
  Permitir download (rede) | Provedor atual (radio; restritos pedem confirmacao de licenca) | Configurar... |
  Adicionar provedor... | Carregar imagem na area do desenho | Cancelar download | Abrir pasta de cache | Status.
- Janela **Configurar imagens de mapa**: abas Provedores (tornar atual, adicionar, remover, licenca, chave),
  Rede e coordenadas (rede, datum, fuso, hemisferio, deslocamento, pixel, carregar/cancelar) e Cache.
- Se o menu "SIG e intercambio" nao for achado, cria o menu "Imagens de mapa" antes de Ajuda.
- `BASEMAP STATUS` passa a explicar como ligar a rede.

## Por que `rede=OFF`
Padrao de seguranca: so baixa apos `BASEMAP REDE ON` ou o item de menu. A escolha fica em `~/.vitacad/basemaps.json`.

## Aplicar
python aplicar_basemap_menu.py --check
python aplicar_basemap_menu.py
python -m pip install pytest
python -m pytest tests -q
Reverter: python aplicar_basemap_menu.py --reverter

## Nao validado
Interface real (PySide6): menus/janelas foram testados com PySide6 simulado e logica pura.
O download continua em thread (core/basemaps.py); nada de rede e executado pelo menu sem seu opt-in.
