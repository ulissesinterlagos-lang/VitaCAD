"""Aplicador idempotente da correção de traceback do VitaCAD (tag: traceback_fix).

Corrige:
  - model/trafego.py: f-string com ')' faltando no join( + funcao install() ausente
  - model/certificacao.py: importacao errada de 'ensure' e 'geodesy'; return solto
  - ui/style_enhanced.py: referencia a icone inexistente ':/icons/check.svg'

Uso:
  python aplicar_traceback_fix.py          # aplica (idempotente, backup, atomico, log, compila)
  python aplicar_traceback_fix.py --check  # so verifica âncoras, nao altera nada
  python aplicar_traceback_fix.py --reverter  # restaura backups .bak.traceback_fix

Conforme protocolo de entrega: backup .bak.<tag>, --check, --reverter, gravacao
atomica, log, compilacao do resultado.
"""
from __future__ import annotations

import os
import sys
import shutil
import tempfile
from datetime import datetime
from pathlib import Path

TAG = "traceback_fix"
ROOT = Path(__file__).resolve().parent
LOG_PATH = ROOT / ("aplicar_%s.log" % TAG)

# Cada patch: (arquivo, ancora_antes, ancora_depois, acao, conteudo_inserir)
# acao: "substituir" troca ancora_antes por ancora_depois
#       "inserir_apos" coloca conteudo_inserir depois de ancora_antes
PATCHES = [
    # ---- model/trafego.py ----
    (
        "model/trafego.py",
        'return [f"Veículo inválido. Use: {\', \'.join([v.value for v in TipoVeiculo]}"]',
        'return [f"Veículo inválido. Use: {\', \'.join([v.value for v in TipoVeiculo])}"]',
        "substituir",
        None,
    ),
    (
        "model/trafego.py",
        "    # Implementação completa disponível",
        "",
        "inserir_apos",
        (
            "\n\n"
            "def install(win):\n"
            "    \"\"\"Instala o comando TRAFEGO no gerenciador de comandos.\"\"\"\n"
            "    try:\n"
            "        from core.command_manager import ALIASES\n"
            "        if \"TRAFEGO\" not in ALIASES:\n"
            "            ALIASES[\"TRAFEGO\"] = \"TRAFEGO\"\n"
            "    except Exception:\n"
            "        pass\n"
        ),
    ),
    # ---- model/certificacao.py ----
    (
        "model/certificacao.py",
        "from model.cad_model_topo import ensure as ensure_topo",
        "from core.cogo import ensure as ensure_topo",
        "substituir",
        None,
    ),
    (
        "model/certificacao.py",
        "from core import geodesy",
        "from model import geodesy",
        "substituir",
        None,
    ),
    (
        "model/certificacao.py",
        'CERTIFICACAO_HELP = {\n    "CERTIFICACAO": "CERTIFICACAO MTGIR RURAL|URBANO [CLASSE=A|B|C|D] | CHECKLIST | RELATORIO",\n\n\ndef install(win):',
        'CERTIFICACAO_HELP = {\n    "CERTIFICACAO": "CERTIFICACAO MTGIR RURAL|URBANO [CLASSE=A|B|C|D] | CHECKLIST | RELATORIO",\n}\n\n\ndef install(win):',
        "substituir",
        None,
    ),
    # ---- ui/style_enhanced.py ----
    (
        "ui/style_enhanced.py",
        "    image: url(:/icons/check.svg);\n",
        "",
        "substituir",
        None,
    ),
]


def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = "[%s] %s" % (ts, msg)
    print(line)
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def atomic_write(path, text):
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        os.replace(tmp, path)
    except Exception:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def backup(path):
    bak = path.with_suffix(path.suffix + ".bak." + TAG)
    if not bak.exists():
        shutil.copy2(path, bak)
        log("backup criado: %s" % bak)


def compila(arquivos):
    ok = True
    import py_compile
    for p in arquivos:
        try:
            py_compile.compile(str(p), doraise=True)
            log("compilacao OK: %s" % p)
        except Exception as exc:
            log("FALHA compilacao %s: %s" % (p, exc))
            ok = False
    return ok


def conteudo_arquivo(path):
    return path.read_text(encoding="utf-8")


def ja_aplicado(texto, ancora_depois):
    return ancora_depois in texto


def aplicar_um(arquivo_rel, ancora_antes, ancora_depois, acao, conteudo_inserir, check):
    path = ROOT / arquivo_rel
    if not path.exists():
        log("ERRO: arquivo nao encontrado: %s" % path)
        return False

    texto = conteudo_arquivo(path)
    alterado = False

    if acao == "substituir":
        if ancora_antes not in texto:
            if ja_aplicado(texto, ancora_depois):
                log("ja aplicado (idempotente): %s :: substituir :: %s" % (arquivo_rel, ancora_antes[:40]))
                return True
            log("ERRO: âncora 'antes' nao encontrada em %s: %s" % (arquivo_rel, ancora_antes[:60]))
            return False
        if texto.count(ancora_antes) != 1:
            log("ERRO: âncora nao unica em %s: %s (ocorrencias=%d)" % (arquivo_rel, ancora_antes[:60], texto.count(ancora_antes)))
            return False
        if check:
            log("[check] substituiria em %s: %s" % (arquivo_rel, ancora_antes[:60]))
            return True
        texto = texto.replace(ancora_antes, ancora_depois, 1)
        alterado = True
        log("aplicou substituicao: %s :: %s" % (arquivo_rel, ancora_antes[:50]))

    elif acao == "inserir_apos":
        if ancora_antes not in texto:
            log("ERRO: âncora 'antes' nao encontrada em %s: %s" % (arquivo_rel, ancora_antes[:60]))
            return False
        if texto.count(ancora_antes) != 1:
            log("ERRO: âncora nao unica em %s: %s (ocorrencias=%d)" % (arquivo_rel, ancora_antes[:60], texto.count(ancora_antes)))
            return False
        if conteudo_inserir.strip() in texto:
            log("ja aplicado (idempotente): %s :: inserir_apos :: %s" % (arquivo_rel, ancora_antes[:40]))
            return True
        if check:
            log("[check] inseriria apos em %s: %s" % (arquivo_rel, ancora_antes[:60]))
            return True
        idx = texto.index(ancora_antes) + len(ancora_antes)
        texto = texto[:idx] + conteudo_inserir + texto[idx:]
        alterado = True
        log("aplicou insercao apos: %s :: %s" % (arquivo_rel, ancora_antes[:50]))

    if alterado and not check:
        backup(path)
        atomic_write(path, texto)
        log("gravacao atomica: %s" % path)

    return True


def reverter():
    revertidos = 0
    for arquivo_rel in _arquivos_patch():
        path = ROOT / arquivo_rel
        bak = path.with_suffix(path.suffix + ".bak." + TAG)
        if bak.exists():
            shutil.copy2(bak, path)
            log("revertido: %s (de %s)" % (path, bak))
            revertidos += 1
        else:
            log("backup nao encontrado para reverter: %s" % arquivo_rel)
    if revertidos:
        compila([ROOT / a for a in _arquivos_patch()])
    return revertidos


def _arquivos_patch():
    arquivos = []
    for p in PATCHES:
        if p[0] not in arquivos:
            arquivos.append(p[0])
    return arquivos


def main(argv):
    check = "--check" in argv
    reverter_flag = "--reverter" in argv

    if reverter_flag:
        n = reverter()
        log("reversao concluida: %d arquivo(s)" % n)
        return 0

    log("=== iniciar aplicar_%s.py (check=%s) ===" % (TAG, check))
    todos_ok = True
    arquivos_tocados = []
    for arquivo_rel, ancora_antes, ancora_depois, acao, conteudo_inserir in PATCHES:
        path = ROOT / arquivo_rel
        if arquivo_rel not in arquivos_tocados:
            arquivos_tocados.append(path)
        if not aplicar_um(arquivo_rel, ancora_antes, ancora_depois, acao, conteudo_inserir, check):
            todos_ok = False

    if check:
        log("=== check concluido (nenhum arquivo alterado) ===")
        return 0 if todos_ok else 1

    if todos_ok:
        ok_comp = compila(arquivos_tocados)
        log("=== aplicacao concluida (compilacao=%s) ===" % ("OK" if ok_comp else "FALHA"))
        return 0 if ok_comp else 1
    else:
        log("=== aplicacao falhou (alguns arquivos nao puderam ser corrigidos) ===")
        return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
