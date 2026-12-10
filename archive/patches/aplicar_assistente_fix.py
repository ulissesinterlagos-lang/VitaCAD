# -*- coding: utf-8 -*-
"""VitaCAD - correcao do assistente de IA: gramatica GBNF valida (rotulos sem '_'), protecao do backend
(inferencia em thread, sem travar a janela), desenho por coordenadas (quadrado/retangulo/circulo/linha).
Na raiz do projeto:   python aplicar_assistente_fix.py --check   |   python aplicar_assistente_fix.py"""
import os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
NEW_FILES = ["assistant/boot.py", "assistant/llm_safety.py", "assistant/tools_draw.py"]
PROMPTS = [('["call_" + t.name for t in tools]', '["call-" + t.name.replace("_", "-") for t in tools]', 1), ('L.append("call_" + t.name + " ::= "', 'L.append("call-" + t.name.replace("_", "-") + " ::= "', 1), ('L.append("arr_number ::= "', 'L.append("arr-number ::= "', 1), ('L.append("arr_string ::= "', 'L.append("arr-string ::= "', 1), ('L.append("arr_integer ::= "', 'L.append("arr-integer ::= "', 1), ('return "arr_" + it.get("type", "number")', 'return "arr-" + it.get("type", "number")', 1), ('){0,31} )?', ')* )?', 3)]
TEST_EDIT = [('assert ("call_" + t.name + " ::=") in g', 'assert ("call-" + t.name.replace("_", "-") + " ::=") in g')]
HOOK = "\n\n# extensoes do assistente: desenho por coordenadas, procedencia e protecao do backend\ntry:\n    from assistant import boot  # noqa: F401\nexcept Exception as _exc:  # noqa: BLE001\n    print(\"VitaCAD: assistant.boot indisponivel:\", _exc)\n"


def _p(rel):
    return os.path.join(ROOT, rel.replace("/", os.sep))


def _read(rel):
    return open(_p(rel), encoding="utf-8").read() if os.path.isfile(_p(rel)) else None


def main():
    check = "--check" in sys.argv
    for rel in NEW_FILES:
        if not os.path.isfile(_p(rel)):
            print("ERRO: falta", rel, "(extraia o ZIP na raiz do projeto)")
            return 1
    out = {}
    t = _read("assistant/prompts.py")
    if t is None:
        print("ERRO: nao achei assistant/prompts.py")
        return 1
    if "call-" in t and "arr-number" in t:
        print("prompts.py: ja corrigido.")
    else:
        for old, new, n in PROMPTS:
            if t.count(old) != n:
                print("ERRO: ancora em prompts.py aparece %d vez(es) (esperado %d): %r" % (t.count(old), n, old))
                return 1
            t = t.replace(old, new)
        out["assistant/prompts.py"] = t
    ta = _read("tests/test_assistant.py")
    if ta is not None:
        for old, new in TEST_EDIT:
            if old in ta:
                out["tests/test_assistant.py"] = ta.replace(old, new)
    tl = _read("assistant/tools_list.py")
    if tl is not None and "assistant import boot" not in tl:
        out["assistant/tools_list.py"] = tl.rstrip("\n") + "\n" + HOOK
    elif tl is None:
        print("aviso: assistant/tools_list.py nao existe; ligue 'from assistant import boot' em ui/main_window_assistant.py.")
    for rel, tx in out.items():
        compile(tx, rel, "exec")
    if check:
        print("OK (--check):", ", ".join(out) or "nada a alterar")
        return 0
    for rel, tx in out.items():
        old = _read(rel)
        if not os.path.exists(_p(rel) + ".bak"):
            open(_p(rel) + ".bak", "w", encoding="utf-8").write(old)
        open(_p(rel), "w", encoding="utf-8", newline="\n").write(tx)
        print("editado:", rel)
    return 0


if __name__ == "__main__":
    sys.exit(main())
