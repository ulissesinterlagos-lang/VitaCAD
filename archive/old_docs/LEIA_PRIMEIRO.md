# VitaCAD + OpenCode — kit de continuidade

Este pacote prepara o **projeto VitaCAD existente** para continuar o desenvolvimento com OpenCode. Ele não contém a aplicação completa e não substitui nenhum arquivo de código do VitaCAD.

## O que está incluído

- `overlay/AGENTS.md`: regras persistentes do projeto para o agente.
- `overlay/opencode.jsonc`: configuração do OpenCode, com o agente inicial em modo de planejamento e pedidos de autorização para edição.
- `overlay/.opencode/agents/`: perfis de arquitetura, revisão e implementação.
- `overlay/.opencode/commands/`: comandos reutilizáveis `/vitacad-*`.
- `overlay/docs/continuidade/`: handoff #4 e prompt mestre rev. 3, preservados.
- `overlay/docs/referencia/VitaCAD_ref/`: arquivos efetivamente recebidos dentro de `VitaCAD_ref.zip`.
- `instalar_kit_opencode.ps1`: instalação sem sobrescrever arquivos existentes.

## Instalação recomendada no Windows

1. Faça backup ou commit do projeto VitaCAD antes de instalar qualquer configuração de agente.
2. Extraia o ZIP deste kit em uma pasta temporária.
3. Abra o PowerShell nessa pasta e execute:

   ```powershell
   .\instalar_kit_opencode.ps1 -ProjectRoot 'E:\Novo CAD pessoal\VitaCAD'
   ```

   Esse caminho é o que consta no handoff #4. Altere `-ProjectRoot` caso o projeto esteja em outro local.
4. O instalador verifica se a raiz parece ser o VitaCAD (`main.py`, `core`, `ui`, `model`) e faz uma verificação prévia de conflitos. **Se algum destino já existir com conteúdo diferente, ele interrompe sem copiar nada**. Nesse caso, faça a integração manual descrita abaixo; não apague nem sobrescreva sua configuração atual.
5. Depois de instalar, abra um terminal na raiz real do VitaCAD e execute `opencode` ou use `ABRIR_OPENCODE.bat`.

## Integração manual em caso de conflito

Copie o conteúdo de `overlay/` para a raiz do projeto, preservando os diretórios. Se já existir `AGENTS.md` ou `opencode.jsonc`, não substitua: mescle as regras do VitaCAD ao arquivo existente. Se já existir `.opencode/`, copie apenas os novos agentes/comandos com nomes que não conflitem. A configuração `opencode.jsonc` referencia os documentos em `docs/continuidade/`.

## Primeira sessão

Use o agente **Plan** (é o padrão configurado) e envie o texto de `overlay/docs/continuidade/INICIAR_SESSAO_OPENCODE.md`.

A primeira sessão é apenas de leitura e planejamento. O estado do handoff foi registrado em **05/12/2026**; os números de aproximadamente 375 arquivos, 83 arquivos de teste e 971 testes são históricos dessa data, não uma medição atual. O OpenCode deve conferir o repositório real antes de afirmar o estado atual.

## Fluxo de uso

- `/vitacad-retomar`: conferir estado e apresentar delta, sem alterar arquivos.
- `/vitacad-planejar-proxima-fase`: propor a etapa da fila vigente, sem implementar.
- `/vitacad-diagnosticar <log>`: analisar logs como evidência e propor diagnóstico.
- `/vitacad-revisar-diff`: revisão de alterações em modo somente leitura.
- `/vitacad-validar-bloco <bloco>`: apresentar plano de validação; só executar testes quando autorizado.
- `/vitacad-preparar-implementacao <bloco>`: entrar no perfil de implementação, ainda exigindo autorização específica e aprovação dos pedidos de edição/terminal.

## Modelo de segurança operacional

O agente inicial é `plan`. A edição global está configurada para pedir autorização; o perfil implementador também pede autorização para edição e terminal. O perfil revisor nega edição e shell. Essas proteções complementam — não substituem — o protocolo do projeto: só implemente o bloco expressamente autorizado pelo usuário.

## Limitações conhecidas do material de entrada

O `VitaCAD_ref.zip` recebido contém 12 arquivos: índice, mapa de símbolos, catálogo de comandos, nomes, testes, compatibilidade AutoCAD, comandos VitaCAD, manifesto e `CODIGO_01..03.txt`. Os três arquivos `CODIGO_*.txt` são versões condensadas, sem comentários/docstrings, e devem ser usados apenas como referência. Eles não são um substituto seguro para o código-fonte real.

O índice faz referência a `PENDENCIAS_VitaCAD.md`, `ROTEIRO.md`, `README.md` e outros artefatos que **não estavam dentro do ZIP recebido**. A ausência está documentada em `overlay/docs/continuidade/LACUNAS_DOS_ANEXOS.md`. O agente não deve inventar nem reconstruir silenciosamente esses documentos.
