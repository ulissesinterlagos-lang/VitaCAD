"""Assistente - confirmacao por texto.

'continue', 'aplicar', 'sim', 'ok' aplicam a acao PENDENTE; 'descartar', 'cancelar', 'nao' a descartam.
'continue desenhe na tela' / 'desenhe isso' (sem objeto): com acao pendente aplica; sem pendencia
repete o ULTIMO pedido real do usuario. Se a frase trouxer 'na origem X,Y', a acao pendente e
reposicionada antes de aplicar (ou o ultimo pedido e repetido naquela origem). Sem pendencia e sem
pedido anterior, avisa em vez de rotear a frase para uma ferramenta qualquer.
"""
from __future__ import annotations

import re
import unicodedata

_APPLY = re.compile(r"^(pode |por favor |entao )?(continu\w*|segu\w*|prossig\w*|aplic\w*|confirm\w*|execut\w*|"
                    r"sim|ok|okay|isso|certo|beleza|pode|pode ser|faca|faz|vai|manda|desenhe isso)"
                    r"( isso| ai| a acao| a alteracao| mesmo)?$")
_DISCARD = re.compile(r"^(descart\w*|cancel\w*|nao|desconsider\w*|esquec\w*|deixa( pra la)?|aborta\w*)"
                      r"( isso| a acao| tudo)?$")
_REDRAW = re.compile(r"^(continu\w*|entao|agora|pode|por favor)?\s*(desenh\w*|crie|criar|gere|gerar|monte|montar|"
                     r"insira|inserir)(\s+(isso|ela|ele|aquilo|a tabela|o resultado|na tela|no desenho|"
                     r"isso na tela|isso no desenho|na tela do desenho))?$")
_REDRAW_ORG = re.compile(r"^(continu\w*\s+|entao\s+|agora\s+|pode\s+)?(desenh\w*|crie|criar|gere|gerar|monte|montar|"
                         r"insira|inserir)\b")
_SHAPES = re.compile(r"quadrado|circulo|linha|retangulo|tabela|lista|arco|texto|hachura|cota|bloco")
_ORG = re.compile(r"(?:origem|\bem\b|no ponto|\bponto\b|coordenadas?)\D{0,25}?(-?\d+(?:\.\d+)?)\s*[,;]\s*(-?\d+(?:\.\d+)?)")


def _raw(text):
    t = "".join(c for c in unicodedata.normalize("NFD", str(text or "")) if unicodedata.category(c) != "Mn")
    return t.lower().strip()


def _norm(text):
    return " ".join(re.sub(r"[^a-z0-9 ]+", " ", _raw(text)).split())


def extract_origin(text):
    m = _ORG.search(_raw(text))
    return (float(m.group(1)), float(m.group(2))) if m else None


def classify(text):
    t = _norm(text)
    if not t:
        return None
    n = len(t.split())
    if n <= 14 and extract_origin(text) and _REDRAW_ORG.match(_raw(text)) and not _SHAPES.search(_raw(text)):
        return "redraw"
    if n > 6:
        return None
    if _DISCARD.match(t):
        return "discard"
    if _APPLY.match(t):
        return "apply"
    if _REDRAW.match(t):
        return "redraw"
    return None


def _move_pending(p, org):
    from assistant import tools
    spec = tools.BY_NAME.get(p.tool)
    if spec is None or org is None:
        return False
    x, y = org
    if "origin_x" in spec.args and "origin_y" in spec.args:
        p.args["origin_x"], p.args["origin_y"] = x, y
    elif "x" in spec.args and "y" in spec.args:
        p.args["x"], p.args["y"] = x, y
    else:
        return False
    if isinstance(getattr(p, "preview", None), dict) and "origem" in p.preview:
        p.preview["origem"] = [x, y]
    return True


def register():
    from assistant import runtime
    cls = runtime.Assistant
    if getattr(cls, "_confirm_wrapped", False):
        return
    orig_ask = cls.ask

    def ask(self, user_text):
        intent = classify(user_text)
        if intent is None:
            self._last_req = user_text
            return orig_ask(self, user_text)
        org = extract_origin(user_text)
        if intent == "redraw" and self.pending is None and getattr(self, "_last_req", None):
            req = str(self._last_req)
            if org:
                req += " na origem %s,%s" % (org[0], org[1])
            self.say("usuario", user_text)
            self.say("assistente", "Repetindo o ultimo pedido: " + req)
            return orig_ask(self, req)
        self.say("usuario", user_text)
        p = self.pending
        if p is None:
            msg = ("Nao ha acao pendente para confirmar. Descreva o que deseja fazer "
                   "(ex.: desenhe um quadrado de 10 na origem).")
            self.audit.add("rule", "-", {}, "NO_PENDING", msg)
            self.say("assistente", msg)
            return runtime.Decision("-", {}, "rule", False, msg)
        if intent in ("apply", "redraw"):
            if org and _move_pending(p, org):
                self.say("assistente", "Origem ajustada para (%s, %s)." % org)
            txt = self.apply_pending()
            return runtime.Decision(p.tool, p.args, "rule", True, str(txt))
        self.discard_pending()
        return runtime.Decision(p.tool, p.args, "rule", True, "descartado")

    cls.ask, cls._confirm_wrapped = ask, True
