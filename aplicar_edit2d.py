import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "edit2d"
NEW_FILES = ["ui/panel_names.py", "ui/edit2d_menu.py", "tests/test_edit2d_names.py"]
REQUIRES = ["main.py", "core/cmd_catalog_extra.py", "ui/ui_groups.py", "core/break_cmd.py", "core/join_cmd.py"]
CAT_ANCHOR = '    "AP": "APPLOAD (carregar extensao .py)",'
CAT_NEW = CAT_ANCHOR + "\n" + """    "BREAK": "Quebrar objeto em 1 ou 2 pontos (edicao 2D)",
    "BR": "BREAK (quebrar objeto)",
    "CHAMFER": "Chanfro entre duas linhas: Distancia, Trim, Multiple",
    "CHA": "CHAMFER (chanfro)",
    "CHANFRO": "CHAMFER (chanfro)",
    "ARRAY": "Matriz retangular, polar ou por caminho",
    "AR": "ARRAY (matriz)",
    "LENGTHEN": "Alongar ou encurtar: Delta, Percent, Total, Dynamic",
    "LEN": "LENGTHEN (alongar/encurtar)",
    "ALONGAR": "LENGTHEN (alongar/encurtar)",
    "DIVIDE": "Dividir objeto em N partes iguais com marcas ou blocos",
    "DIV": "DIVIDE (dividir em N partes)",
    "DIVIDIR": "DIVIDE (dividir em N partes)",
    "MEASURE": "Medir objeto com marcas a cada distancia L",
    "MEA": "MEASURE (medir em intervalos)",
    "MED": "MEASURE (medir em intervalos)",
    "MEDIR": "MEASURE (medir em intervalos)",
    "POLYGON": "Poligono regular: inscrito, circunscrito ou por aresta",
    "POL": "POLYGON (poligono regular)",
    "POLIGONO": "POLYGON (poligono regular)",
    "JOIN": "Unir linhas, arcos e polilinhas contiguas",
    "J": "JOIN (unir objetos)",
    "JUNTAR": "JOIN (unir objetos)",
    "EDIT2DDIAG": "Diagnostico dos comandos de edicao 2D (modulos, sugestao, menu)",
    "NOMESDIAG": "Diagnostico dos nomes de paineis e menus",
    "CAMPOVIAS": "Painel Campo e Vias (igual ao FASE3)",
    "CADAVANCADO": "Painel CAD Avancado (igual ao FASE4)","""
MAIN_ANCHOR = '        print("VitaCAD: JOIN indisponivel:", exc)'
MAIN_NEW = MAIN_ANCHOR + """
    try:
        from ui import edit2d_menu
        edit2d_menu.install(win)
    except Exception as exc:
        print("VitaCAD: menu Edicao 2D indisponivel:", exc)
    try:
        from ui import panel_names
        panel_names.install(win)
    except Exception as exc:
        print("VitaCAD: nomes dos paineis indisponiveis:", exc)"""
EDITS = [
    ("core/cmd_catalog_extra.py", '"EDIT2DDIAG"', CAT_ANCHOR, CAT_NEW),
    ("main.py", "edit2d_menu.install(win)", MAIN_ANCHOR, MAIN_NEW),
]


def prel(rel):
    return os.path.join(ROOT, rel.replace("/", os.sep))


def logmsg(msg):
    print(msg)
    try:
        with open(os.path.join(ROOT, "aplicar_%s.log" % TAG), "a", encoding="utf-8") as fh:
            fh.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")
    except OSError:
        pass


def read(rel):
    p = prel(rel)
    if not os.path.isfile(p):
        return None
    with open(p, "rb") as fh:
        raw = fh.read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    text = (raw[3:] if bom else raw).decode("utf-8")
    return bom, ("\r\n" if "\r\n" in text else "\n"), text.replace("\r\n", "\n")


def encode(bom, eol, tx):
    data = (tx.replace("\n", eol) if eol != "\n" else tx).encode("utf-8")
    return (b"\xef\xbb\xbf" + data) if bom else data


def plan():
    for rel in NEW_FILES:
        if not os.path.isfile(prel(rel)):
            logmsg("ERRO: falta %s - extraia o ZIP na raiz do projeto." % rel)
            return None, None, True
    for rel in REQUIRES:
        if not os.path.isfile(prel(rel)):
            logmsg("ERRO: nao achei %s (raiz errada?)." % rel)
            return None, None, True
    texts, status, bad = {}, [], False
    for rel, mark, old, new in EDITS:
        if rel not in texts:
            texts[rel] = read(rel)
        bom, eol, work = texts[rel]
        if mark in work:
            status.append("%s: ja aplicado" % rel)
            continue
        n = work.count(old)
        if n != 1:
            logmsg("ERRO: ancora aparece %d vezes em %s (esperava 1): %r" % (n, rel, old[:70]))
            bad = True
            continue
        texts[rel] = (bom, eol, work.replace(old, new))
        status.append("%s: editado" % rel)
    for rel, (bom, eol, tx) in texts.items():
        try:
            compile(tx, rel, "exec")
        except SyntaxError as exc:
            logmsg("ERRO: sintaxe invalida em %s apos edicao: %s" % (rel, exc))
            bad = True
    return texts, status, bad


def reverter():
    n = 0
    for rel in sorted({e[0] for e in EDITS}):
        b = prel(rel) + ".bak." + TAG
        if os.path.isfile(b):
            with open(b, "rb") as fh:
                data = fh.read()
            with open(prel(rel), "wb") as fh:
                fh.write(data)
            logmsg("restaurado " + rel)
            n += 1
    logmsg("Reversao concluida: %d arquivo(s). Os arquivos novos continuam no projeto, inativos sem as edicoes." % n)
    return 0


def main():
    if "--reverter" in sys.argv:
        return reverter()
    texts, status, bad = plan()
    if bad:
        logmsg("Abortado: nenhuma alteracao foi gravada.")
        return 1
    for s in status:
        logmsg(s)
    changed = {}
    for rel, (bom, eol, tx) in texts.items():
        with open(prel(rel), "rb") as fh:
            cur = fh.read()
        if encode(bom, eol, tx) != cur:
            changed[rel] = (bom, eol, tx)
    if "--check" in sys.argv:
        logmsg("OK --check: %s" % (", ".join(sorted(changed)) or "nada a alterar"))
        return 0
    done = []
    try:
        for rel, (bom, eol, tx) in changed.items():
            p = prel(rel)
            with open(p, "rb") as fh:
                old = fh.read()
            bak = p + ".bak." + TAG
            if not os.path.exists(bak):
                with open(bak, "wb") as fh:
                    fh.write(old)
            tmp = p + ".tmp"
            with open(tmp, "wb") as fh:
                fh.write(encode(bom, eol, tx))
            os.replace(tmp, p)
            done.append((p, old))
            logmsg("gravado " + rel)
    except Exception as exc:
        logmsg("FALHA ao gravar (%s): restaurando arquivos ja alterados..." % exc)
        for p, old in done:
            with open(p, "wb") as fh:
                fh.write(old)
        return 1
    logmsg("Concluido. Rode: python -m pytest tests -q")
    return 0


if __name__ == "__main__":
    sys.exit(main())
