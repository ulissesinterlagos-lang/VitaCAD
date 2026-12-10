"""VitaCAD Assistente - orquestrador: contexto -> decisao -> validacao -> execucao."""
from __future__ import annotations

import json
from dataclasses import dataclass, field

from assistant import context, prompts, tools
from assistant.backend import LlamaBackend, rule_decide
from assistant.contract import Audit, Ledger, validate


@dataclass
class Decision:
    tool: str
    args: dict
    source: str
    ok: bool = False
    message: str = ""
    errors: list = field(default_factory=list)
    preview: dict = field(default_factory=dict)
    result: dict = field(default_factory=dict)


class Assistant:
    def __init__(self, model, adapter, commands, viewport, state, window=None):
        self.ex = tools.ExecContext(model, adapter, commands, viewport, window)
        self.state = state
        self.backend = LlamaBackend()
        self.audit = Audit()
        self.ledger = Ledger()
        self.context_profile = "padrao"
        self.strict_provenance = True
        self.prefer_rules = True
        self.auto_apply_readonly = True
        self.operator_notes = ""
        self.task_template = prompts.DEFAULT_TASK
        self.repair_template = prompts.DEFAULT_REPAIR
        self.pending: Decision | None = None
        self.transcript: list = []
        self.last_context = ""

    # ------------------------------------------------------------------ utils
    def say(self, who, text):
        self.transcript.append((who, str(text)))
        while len(self.transcript) > 300:
            del self.transcript[0]

    def context_text(self):
        ctx = context.build(self.ex.model, self.ex.adapter, self.state,
                            self.context_profile)
        txt = context.render(ctx, tools.TOOLS,
                             context.PROFILES[self.context_profile]["tools"])
        self.last_context = txt
        return ctx, txt

    def _seed_ledger(self, user_text, ctx):
        self.ledger = Ledger()
        self.ledger.add_text(user_text, "user_text")
        self.ledger.add_obj(ctx, "context")
        for d in self.transcript[-12:]:
            if d[0] == "resultado":
                self.ledger.add_text(d[1], "tool_result")

    def _validate(self, name, args):
        spec = tools.BY_NAME.get(name)
        if spec is None:
            return {}, ["ferramenta fora do registro: " + str(name)], []
        return validate(spec, args, self.ledger, self.ex.model, self.strict_provenance)

    # ------------------------------------------------------------------ fluxo
    def ask(self, user_text):
        self.say("usuario", user_text)
        ctx, ctx_txt = self.context_text()
        self._seed_ledger(user_text, ctx)
        call, source = None, "rule"
        if self.prefer_rules or not self.backend.loaded:
            call = rule_decide(user_text, self.ex)
            source = "rule"
            if call and call["tool"] == "_unsupported" and self.backend.loaded:
                call = None
        if call is None and self.backend.loaded:
            system = prompts.system_prompt(tools.TOOLS, self.operator_notes)
            user = ctx_txt + chr(10) + self.task_template.replace("{user}", str(user_text))
            call, err = self.backend.decide(system, user, tools.TOOLS)
            source = "model"
            if err:
                self.audit.add(source, "-", {}, "BACKEND_ERROR", err)
                self.say("assistente", "Falha no modelo: " + err)
                return Decision("-", {}, source, False, err)
        if call is None:
            msg = ("Sem modelo carregado e sem regra aplicavel. Abra a aba Ferramentas "
                   + "para ver o catalogo, ou carregue um GGUF na aba Modelo.")
            self.audit.add(source, "-", {}, "NO_ROUTE", msg)
            self.say("assistente", msg)
            return Decision("-", {}, source, False, msg)
        return self._resolve(call, source, user_text, ctx_txt)

    def _resolve(self, call, source, user_text, ctx_txt):
        name = str(call.get("tool", ""))
        args = call.get("args", {}) or {}
        if name == "_clarify":
            q = str(args.get("question", "Faltam dados para executar."))
            self.audit.add(source, name, args, "CLARIFY", q)
            self.say("assistente", "Preciso de um dado: " + q)
            return Decision(name, args, source, False, q)
        if name == "_unsupported":
            r = str(args.get("reason", "Pedido fora do catalogo de ferramentas."))
            self.audit.add(source, name, args, "UNSUPPORTED", r)
            self.say("assistente", "Nao executo isso: " + r)
            return Decision(name, args, source, False, r)
        tries = 0
        while True:
            norm, errors, _w = self._validate(name, args)
            if not errors:
                break
            tries += 1
            detail = "; ".join(errors)
            self.audit.add(source, name, args, "BLOCKED", detail)
            if source != "model" or tries > int(self.backend.profile.get("max_repair", 2)):
                msg = "BLOQUEADO pelo validador: " + detail
                self.say("assistente", msg)
                return Decision(name, args, source, False, msg, errors)
            system = prompts.system_prompt(tools.TOOLS, self.operator_notes)
            user = (ctx_txt + chr(10)
                    + self.repair_template.replace("{errors}", detail)
                    + chr(10) + "PEDIDO: " + str(user_text))
            again, err = self.backend.decide(system, user, tools.TOOLS)
            if err or not again:
                msg = "BLOQUEADO: " + detail + " (reparo falhou)"
                self.say("assistente", msg)
                return Decision(name, args, source, False, msg, errors)
            name = str(again.get("tool", ""))
            args = again.get("args", {}) or {}
            if name in ("_clarify", "_unsupported"):
                return self._resolve(again, source, user_text, ctx_txt)
        spec = tools.BY_NAME[name]
        prov = {}
        for k, f in spec.args.items():
            if f.get("role") == "fact" and k in norm:
                prov[k] = self.ledger.origin_of(norm[k]) or "nao rastreado"
        if spec.mutating:
            try:
                prev = tools.dispatch(name, norm, self.ex, dry=True)
            except Exception as exc:
                prev = {"error": str(exc)}
            if "error" in prev:
                self.audit.add(source, name, norm, "PREVIEW_ERROR", prev["error"], prov)
                self.say("assistente", "Nao posso executar: " + prev["error"])
                return Decision(name, norm, source, False, prev["error"])
            d = Decision(name, norm, source, True,
                         "Pronto para aplicar: " + json.dumps(prev, ensure_ascii=False),
                         preview=prev)
            self.pending = d
            self.audit.add(source, name, norm, "PENDING", json.dumps(prev)[:200], prov)
            self.say("assistente", d.message + "  (Aplicar / Descartar)")
            return d
        try:
            res = tools.dispatch(name, norm, self.ex, dry=False)
        except Exception as exc:
            res = {"error": str(exc)}
        if "error" in res:
            self.audit.add(source, name, norm, "ERROR", res["error"], prov)
            self.say("assistente", "Erro: " + res["error"])
            return Decision(name, norm, source, False, res["error"])
        self.ledger.add_obj(res, "tool_result", name)
        txt = json.dumps(res, ensure_ascii=False, sort_keys=True)
        self.audit.add(source, name, norm, "OK", txt[:300], prov)
        self.say("resultado", txt)
        self.say("assistente", name + " concluido.")
        return Decision(name, norm, source, True, txt, result=res)

    def apply_pending(self):
        d = self.pending
        if d is None:
            return "Nada pendente."
        self.pending = None
        self.ex.commands.push_undo()
        try:
            res = tools.dispatch(d.tool, d.args, self.ex, dry=False)
        except Exception as exc:
            self.ex.commands.pop_undo()
            self.audit.add(d.source, d.tool, d.args, "APPLY_ERROR", str(exc))
            self.say("assistente", "Falha ao aplicar: " + str(exc))
            return str(exc)
        if "error" in res:
            self.ex.commands.pop_undo()
            self.audit.add(d.source, d.tool, d.args, "APPLY_ERROR", res["error"])
            self.say("assistente", "Falha: " + res["error"])
            return res["error"]
        for eid in res.get("entity_ids", []) or []:
            self.ex.adapter.add(eid)
        if res.get("entity_id") is not None:
            self.ex.adapter.add(res["entity_id"])
        self.ledger.add_obj(res, "tool_result", d.tool)
        txt = json.dumps(res, ensure_ascii=False, sort_keys=True)
        self.audit.add(d.source, d.tool, d.args, "APPLIED", txt[:300])
        self.say("resultado", txt)
        self.say("assistente", d.tool + " aplicado (Ctrl+Z desfaz).")
        self.ex.viewport.viewport().update()
        return txt

    def discard_pending(self):
        if self.pending is None:
            return "Nada pendente."
        self.audit.add(self.pending.source, self.pending.tool, self.pending.args,
                       "DISCARDED")
        self.pending = None
        self.say("assistente", "Acao descartada.")
        return "descartado"

    def catalog_text(self):
        return prompts.tool_doc(tools.TOOLS, full=True)

    def grammar_text(self):
        return prompts.build_grammar(tools.TOOLS)
