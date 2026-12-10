"""Extensoes carregadas automaticamente na inicializacao (equivalente ao acad.lsp).

Este arquivo e carregado a cada abertura do VitaCAD. Para carregar seus proprios
aplicativos, use uma destas opcoes (nada do programa original e alterado):
  - APPLOAD no VitaCAD (pergunta se deve carregar sempre);
  - listar o caminho em autoload.txt (pasta do usuario: veja o comando EXTLIST);
  - colocar arquivos .py em uma pasta listada na variavel VITACAD_EXT_PATH.
Exemplos prontos estao em extensions/exemplos/.
"""


def register(ext):
    ext.log("startup.py carregado (api v%d)" % ext.api_version)
