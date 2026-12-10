"""python aplicar_tudo.py [--check] [--reverter]
Aplica, na raiz do projeto, as correcoes e a instalacao do pacote "command_sync":
 1. core/selection_tools.py : o botao de filtro nao chama mais o callback antigo sem argumentos (TypeError ... _on_selection() missing 'ids').
 2. tests/test_via_cmd.py   : test_command_manager_names_exist_in_real_source passa a ler o fonte (nao depende de PySide6 real).
 3. main.py                 : instala core/command_sync.py antes de win.show().
Backup .bak.sync de cada arquivo, idempotente, gravacao atomica, CRLF preservado."""
import os
import re
import sys

OLD_CB = "r = antigo(*a, **k) if callable(antigo) else None"
NEW_CB = "r = antigo(*a, **k) if (callable(antigo) and (a or k)) else None"
TEST_BODY = ('def test_command_manager_names_exist_in_real_source():\n'
             '    import pathlib\n'
             '    src = (pathlib.Path(__file__).resolve().parent.parent / "core" / "command_manager.py").read_text(encoding="utf-8")\n'
             '    for n in ("def push_undo", "def cancel", "def start"):\n'
             '        assert n in src, n\n')
TEST_RE = re.compile(r"^def test_command_manager_names_exist_in_real_source\(\):\r?\n(?:(?:[ \t]+[^\n]*)?\r?\n)*?(?=^\S|\Z)", re.M)
TAG = "# sync"
BLOCK = ("{i}try:  " + TAG + "\n{i}    from core import command_sync\n{i}    command_sync.install(win)\n{i}except Exception as exc:\n"
         "{i}    print(\"VitaCAD sugestoes/ajuda/menus (command_sync) indisponivel:\", exc)\n")


def fix_selection(text):
    if NEW_CB in text:
        return text, "ja corrigido"
    if OLD_CB not in text:
        return None, "ancora nao encontrada"
    return text.replace(OLD_CB, NEW_CB), "ok"


def fix_test(text):
    if "pathlib" in TEST_RE.search(text).group(0) if TEST_RE.search(text) else False:
        return text, "ja corrigido"
    m = TEST_RE.search(text)
    if m is None:
        return None, "teste nao encontrado"
    nl = "\r\n" if "\r\n" in text else "\n"
    return text[:m.start()] + TEST_BODY.replace("\n", nl) + text[m.end():], "ok"


def fix_main(text):
    if TAG in text:
        return text, "ja aplicado"
    ms = list(re.finditer(r"^([ \t]*)win\.show\(\)[ \t]*\r?$", text, re.M))
    if len(ms) != 1:
        return None, "ancora win.show() encontrada %d vez(es)" % len(ms)
    nl = "\r\n" if "\r\n" in text else "\n"
    return text[:ms[0].start()] + BLOCK.format(i=ms[0].group(1)).replace("\n", nl) + text[ms[0].start():], "ok"


STEPS = (("core/selection_tools.py", fix_selection, False), ("tests/test_via_cmd.py", fix_test, False), ("main.py", fix_main, True))


def wr(path, data):
    with open(path + ".tmp", "wb") as fh:
        fh.write(data)
    os.replace(path + ".tmp", path)


def main(argv):
    root = os.getcwd()
    if not os.path.isfile(os.path.join(root, "main.py")):
        print("main.py nao encontrado: rode na raiz do projeto.")
        return 2
    if "--reverter" in argv:
        n = 0
        for rel, _fn, _req in STEPS:
            p = os.path.join(root, rel)
            if os.path.isfile(p + ".bak.sync"):
                with open(p + ".bak.sync", "rb") as fh:
                    wr(p, fh.read())
                n += 1
        print("restaurados %d arquivo(s)." % n)
        return 0
    if not os.path.isfile(os.path.join(root, "core", "command_sync.py")):
        print("core/command_sync.py ausente.")
        return 2
    plan = []
    for rel, fn, required in STEPS:
        p = os.path.join(root, rel)
        if not os.path.isfile(p):
            print("%-26s ausente (%s)" % (rel, "erro" if required else "ignorado"))
            if required:
                return 1
            continue
        with open(p, "rb") as fh:
            raw = fh.read()
        new, msg = fn(raw.decode("utf-8"))
        print("%-26s %s" % (rel, msg))
        if new is None:
            if required:
                return 1
            continue
        if rel.endswith(".py"):
            try:
                compile(new, rel, "exec")
            except SyntaxError as exc:
                print("  resultado nao compila (%s). Nada alterado." % exc)
                return 1
        if new != raw.decode("utf-8"):
            plan.append((p, raw, new))
    if "--check" in argv:
        print("OK: %d arquivo(s) seriam alterados." % len(plan))
        return 0
    for p, raw, new in plan:
        if not os.path.exists(p + ".bak.sync"):
            wr(p + ".bak.sync", raw)
        wr(p, new.encode("utf-8"))
    print("aplicado em %d arquivo(s). Reverter: python aplicar_tudo.py --reverter" % len(plan))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
