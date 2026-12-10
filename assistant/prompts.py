"""VitaCAD Assistente - regras travadas, templates editaveis e gramatica GBNF."""
from __future__ import annotations

Q = chr(34)
B = chr(92)

CORE_RULES = [
    "R1 Voce e um roteador de ferramentas do VitaCAD. Nao escreva texto livre.",
    "R2 Escolha exatamente UMA ferramenta do catalogo, ou _clarify, ou _unsupported.",
    "R3 NUNCA invente numeros. Use somente numeros do PEDIDO, do CONTEXTO, de",
    "    resultados anteriores, ou calcule com python_calc.",
    "R4 Geometria entra por referencia: entity_id, point_name ou parcel_key do CONTEXTO.",
    "R5 Se faltar um dado, use _clarify com uma pergunta objetiva. Nunca assuma valor.",
    "R6 Se nenhuma ferramenta atende, use _unsupported. Nao improvise.",
    "R7 Saida: um unico objeto JSON, sem markdown, sem comentario, sem explicacao.",
    "R8 Parametros de apresentacao (altura, passo, escala) podem usar o default.",
]

DEFAULT_TASK = ("PEDIDO DO USUARIO: {user}" + chr(10)
                + "Devolva apenas o JSON da chamada.")
DEFAULT_REPAIR = ("A chamada anterior foi REJEITADA pelo validador." + chr(10)
                  + "Erros: {errors}" + chr(10)
                  + "Corrija usando somente dados do CONTEXTO ou do PEDIDO." + chr(10)
                  + "Se nao houver dado suficiente, use _clarify.")

CHAT_TEMPLATES = {
    "chatml": ("<|im_start|>system" + chr(10) + "{system}" + chr(10)
               + "<|im_end|>" + chr(10) + "<|im_start|>user" + chr(10)
               + "{user}" + chr(10) + "<|im_end|>" + chr(10)
               + "<|im_start|>assistant" + chr(10)),
    "llama3": ("<|begin_of_text|><|start_header_id|>system<|end_header_id|>" + chr(10)
               + "{system}<|eot_id|><|start_header_id|>user<|end_header_id|>" + chr(10)
               + "{user}<|eot_id|><|start_header_id|>assistant<|end_header_id|>" + chr(10)),
    "phi3": ("<|system|>" + chr(10) + "{system}<|end|>" + chr(10)
             + "<|user|>" + chr(10) + "{user}<|end|>" + chr(10) + "<|assistant|>" + chr(10)),
    "plain": ("SYSTEM: {system}" + chr(10) + "USER: {user}" + chr(10) + "JSON:" + chr(10)),
}


def system_prompt(tools, extra=""):
    head = chr(10).join(CORE_RULES)
    if extra.strip():
        head = head + chr(10) + "NOTAS DO OPERADOR (nao alteram R1-R8):" + chr(10) + extra.strip()
    return head


def _glit(s):
    out = []
    for ch in str(s):
        out.append(B + ch if ch in (Q, B) else ch)
    return Q + "".join(out) + Q


def _key(name):
    return _glit(Q + str(name) + Q)


_SCHAR = "[a-zA-Z0-9_ .,:;()/+<>=*#%]" + "*"


def _val_grammar(f):
    t = f.get("type")
    if t == "boolean":
        return "boolean"
    if t == "enum":
        return "(" + " | ".join(_glit(Q + str(c) + Q) for c in f.get("choices", [])) + ")"
    if t == "integer":
        return "integer"
    if t == "number":
        return "number"
    if t == "array":
        it = f.get("items", {"type": "number"})
        inner = _val_grammar(it)
        return "arr-" + it.get("type", "number")
    return "string"


def build_grammar(tools):
    """Gramatica que torna impossivel ferramenta inexistente ou JSON malformado."""
    L = []
    L.append("root ::= " + " | ".join(["call-" + t.name.replace("_", "-") for t in tools]
                                      + ["clarify", "unsupported"]))
    L.append("ws ::= [ ]*")
    L.append("number ::= " + _glit("-") + "? ( " + _glit("0")
             + " | [1-9] [0-9]* ) ( " + _glit(".") + " [0-9]+ )?")
    L.append("integer ::= " + _glit("-") + "? ( " + _glit("0") + " | [1-9] [0-9]* )")
    L.append("boolean ::= " + _glit("true") + " | " + _glit("false"))
    L.append("string ::= " + _glit(Q) + " " + _SCHAR + " " + _glit(Q))
    L.append("arr-number ::= " + _glit("[") + " ws ( number ( ws " + _glit(",")
             + " ws number )* )? ws " + _glit("]"))
    L.append("arr-string ::= " + _glit("[") + " ws ( string ( ws " + _glit(",")
             + " ws string )* )? ws " + _glit("]"))
    L.append("arr-integer ::= " + _glit("[") + " ws ( integer ( ws " + _glit(",")
             + " ws integer )* )? ws " + _glit("]"))
    L.append("clarify ::= " + _glit("{") + " ws " + _key("tool") + " ws " + _glit(":")
             + " ws " + _glit(Q + "_clarify" + Q) + " ws " + _glit(",") + " ws "
             + _key("args") + " ws " + _glit(":") + " ws " + _glit("{") + " ws "
             + _key("question") + " ws " + _glit(":") + " ws string ws "
             + _glit("}") + " ws " + _glit("}"))
    L.append("unsupported ::= " + _glit("{") + " ws " + _key("tool") + " ws " + _glit(":")
             + " ws " + _glit(Q + "_unsupported" + Q) + " ws " + _glit(",") + " ws "
             + _key("args") + " ws " + _glit(":") + " ws " + _glit("{") + " ws "
             + _key("reason") + " ws " + _glit(":") + " ws string ws "
             + _glit("}") + " ws " + _glit("}"))
    for t in tools:
        req = t.required()
        opt = [k for k in t.args if k not in req]
        parts = [_glit("{") + " ws " + _key("tool") + " ws " + _glit(":") + " ws "
                 + _glit(Q + t.name + Q) + " ws " + _glit(",") + " ws "
                 + _key("args") + " ws " + _glit(":") + " ws " + _glit("{") + " ws"]
        kv = []
        for k in req:
            kv.append(_key(k) + " ws " + _glit(":") + " ws " + _val_grammar(t.args[k]))
        body = (" ws " + _glit(",") + " ws ").join(kv) if kv else ""
        parts.append(body)
        for k in opt:
            seg = " ws " + _glit(",") + " ws " if (kv or opt.index(k) > 0) else ""
            parts.append("( " + seg + _key(k) + " ws " + _glit(":") + " ws "
                         + _val_grammar(t.args[k]) + " )?")
        parts.append("ws " + _glit("}") + " ws " + _glit("}"))
        L.append("call-" + t.name.replace("_", "-") + " ::= " + " ".join(parts))
    return chr(10).join(L) + chr(10)


def tool_doc(tools, full=False):
    L = ["CATALOGO DE FERRAMENTAS"]
    for t in tools:
        L.append(t.name + ("  [MUTA]" if t.mutating else "  [leitura]") + " - " + t.summary)
        for k, f in t.args.items():
            tag = "obrig" if f.get("required") else "opc"
            extra = ""
            if "default" in f:
                extra += " default=" + str(f["default"])
            if f.get("ref_kind"):
                extra += " ref=" + f["ref_kind"]
            if f.get("choices"):
                extra += " enum=" + str(f["choices"])
            L.append("    " + k + " : " + f["type"] + "/" + f.get("role", "setting")
                     + " (" + tag + ")" + extra)
        if full and t.example:
            L.append("    ex: " + t.example)
    return chr(10).join(L) + chr(10)
