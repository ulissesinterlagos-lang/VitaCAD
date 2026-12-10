"""VitaCAD Assistente - contrato de ferramentas, validacao e procedencia.

Papeis de argumento:
  fact    -> numero que descreve o mundo. EXIGE procedencia rastreavel.
  setting -> parametro de apresentacao/calculo. Tem default declarado e faixa.
  ref     -> identificador de objeto vivo no desenho (entity/point/parcel/layer).
  path    -> caminho de saida.
  text    -> texto livre curto (nome, codigo, expressao).
"""
from __future__ import annotations

import math
import re
import time
from dataclasses import dataclass, field

NUM_RE = re.compile(r"[-+]?[0-9]+(?:[.,][0-9]+)?(?:[eE][-+]?[0-9]+)?")
ROLES = ("fact", "setting", "ref", "path", "text")
TYPES = ("number", "integer", "string", "boolean", "array", "enum")


@dataclass
class ToolSpec:
    name: str
    category: str
    summary: str
    args: dict = field(default_factory=dict)
    mutating: bool = False
    example: str = ""
    needs: str = ""

    def required(self):
        return [k for k, v in self.args.items() if v.get("required")]

    def schema_json(self):
        return {"tool": self.name, "mutating": self.mutating,
                "summary": self.summary, "args": self.args,
                "example": self.example, "needs": self.needs}


def fld(type_, role, desc, required=False, default=None, lo=None, hi=None,
        choices=None, items=None, ref_kind=None):
    d = {"type": type_, "role": role, "desc": desc, "required": bool(required)}
    if default is not None:
        d["default"] = default
    if lo is not None:
        d["min"] = lo
    if hi is not None:
        d["max"] = hi
    if choices:
        d["choices"] = list(choices)
    if items:
        d["items"] = items
    if ref_kind:
        d["ref_kind"] = ref_kind
    return d


class Ledger:
    """Registro de procedencia: todo numero-fato precisa estar aqui."""

    def __init__(self):
        self.entries: list = []

    def add(self, value, source, note=""):
        try:
            v = float(value)
        except (TypeError, ValueError):
            return
        if not math.isfinite(v):
            return
        self.entries.append((v, str(source), str(note)))

    def add_text(self, text, source="user_text"):
        n = 0
        for m in NUM_RE.finditer(str(text or "")):
            tok = m.group(0).replace(",", ".")
            try:
                self.add(float(tok), source, m.group(0))
                n += 1
            except ValueError:
                pass
        return n

    def add_obj(self, obj, source="context", note=""):
        n = 0
        if isinstance(obj, dict):
            for k, v in obj.items():
                n += self.add_obj(v, source, note + "/" + str(k))
        elif isinstance(obj, (list, tuple)):
            for i, v in enumerate(obj):
                n += self.add_obj(v, source, note + "[" + str(i) + "]")
        elif isinstance(obj, bool):
            pass
        elif isinstance(obj, (int, float)):
            self.add(obj, source, note)
            n += 1
        return n

    def allows(self, value):
        try:
            v = float(value)
        except (TypeError, ValueError):
            return False
        return any(math.isclose(v, e[0], rel_tol=1e-9, abs_tol=1e-6)
                   for e in self.entries)

    def origin_of(self, value):
        try:
            v = float(value)
        except (TypeError, ValueError):
            return None
        for e in self.entries:
            if math.isclose(v, e[0], rel_tol=1e-9, abs_tol=1e-6):
                return e[1] + " " + e[2]
        return None

    def report(self):
        L = ["PROCEDENCIA NUMERICA", "valor,origem,nota"]
        for v, s, n in self.entries[-400:]:
            L.append(f"{v:.6f}" + "," + s + "," + n)
        return chr(10).join(L) + chr(10)


def resolve_ref(kind, value, model):
    if kind == "entity":
        try:
            eid = int(value)
        except (TypeError, ValueError):
            return None, "entity_id nao inteiro"
        if eid not in getattr(model, "entities", {}):
            return None, "entity_id " + str(eid) + " nao existe no desenho"
        return eid, None
    if kind == "point":
        pts = getattr(model, "survey_points", {})
        if str(value) not in pts:
            return None, "ponto " + str(value) + " nao cadastrado"
        return str(value), None
    if kind == "parcel":
        reg = getattr(model, "registry", None)
        if reg is None:
            return None, "SIG nao instalado (modulo Legal)"
        if str(value) not in reg.parcels:
            return None, "matricula " + str(value) + " nao registrada"
        return str(value), None
    if kind == "layer":
        if str(value) not in getattr(model, "layers", {}):
            return None, "camada " + str(value) + " inexistente"
        return str(value), None
    return value, None


def validate(spec: ToolSpec, args: dict, ledger: Ledger, model, strict=True):
    """Retorna (args_normalizados, erros, avisos). Nada e executado se erros."""
    errors, warns = [], []
    if not isinstance(args, dict):
        return {}, ["args nao e objeto"], warns
    out = {}
    for k in args:
        if k not in spec.args:
            errors.append("argumento desconhecido: " + str(k))
    for name, f in spec.args.items():
        if name not in args:
            if f.get("required"):
                errors.append("obrigatorio ausente: " + name)
            elif "default" in f:
                out[name] = f["default"]
            continue
        v = args[name]
        t = f["type"]
        role = f.get("role", "setting")
        if t == "boolean":
            if not isinstance(v, bool):
                errors.append(name + ": esperado boolean")
                continue
            out[name] = v
            continue
        if t == "enum":
            if str(v) not in [str(c) for c in f.get("choices", [])]:
                errors.append(name + ": valor fora do enum " + str(f.get("choices")))
                continue
            out[name] = str(v)
            continue
        if t in ("number", "integer"):
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                errors.append(name + ": esperado numero")
                continue
            if not math.isfinite(float(v)):
                errors.append(name + ": numero nao finito")
                continue
            if t == "integer":
                if abs(float(v) - round(float(v))) > 1e-9:
                    errors.append(name + ": esperado inteiro")
                    continue
                v = int(round(float(v)))
            if "min" in f and float(v) < float(f["min"]) - 1e-12:
                errors.append(name + ": abaixo do minimo " + str(f["min"]))
            if "max" in f and float(v) > float(f["max"]) + 1e-12:
                errors.append(name + ": acima do maximo " + str(f["max"]))
            if role == "fact" and strict and not ledger.allows(v):
                errors.append("FABRICATED_VALUE " + name + "=" + str(v)
                              + " sem procedencia (usuario/contexto/resultado/python_calc)")
            out[name] = v
            continue
        if t == "array":
            if not isinstance(v, list):
                errors.append(name + ": esperado lista")
                continue
            it = f.get("items", {"type": "number", "role": "fact"})
            vals = []
            for i, el in enumerate(v):
                sub = fld(it.get("type", "number"), it.get("role", "fact"),
                          name, True, lo=it.get("min"), hi=it.get("max"),
                          ref_kind=it.get("ref_kind"))
                one, err, _w = validate(ToolSpec("_item", "_", "_", {name: sub}),
                                        {name: el}, ledger, model, strict)
                if err:
                    errors.extend(name + "[" + str(i) + "]: " + e for e in err)
                else:
                    vals.append(one[name])
            out[name] = vals
            continue
        s = str(v)
        if t == "string":
            if len(s) > 400:
                errors.append(name + ": texto longo demais (max 400)")
                continue
            if role == "ref":
                rv, err = resolve_ref(f.get("ref_kind"), s, model)
                if err:
                    errors.append(name + ": " + err)
                    continue
                out[name] = rv
                continue
            out[name] = s
            continue
    for name, f in spec.args.items():
        if f.get("role") == "ref" and f.get("type") in ("integer", "number") and name in out:
            rv, err = resolve_ref(f.get("ref_kind"), out[name], model)
            if err:
                errors.append(name + ": " + err)
            else:
                out[name] = rv
    return out, errors, warns


@dataclass
class AuditRow:
    stamp: float
    source: str
    tool: str
    args: dict
    status: str
    detail: str = ""
    provenance: dict = field(default_factory=dict)


class Audit:
    def __init__(self, limit=500):
        self.rows: list[AuditRow] = []
        self.limit = int(limit)

    def add(self, source, tool, args, status, detail="", provenance=None):
        self.rows.append(AuditRow(time.time(), source, tool, dict(args or {}),
                                  status, detail, dict(provenance or {})))
        while len(self.rows) > self.limit:
            del self.rows[0]
        return self.rows[-1]

    def report(self):
        L = ["AUDITORIA DO ASSISTENTE", "hora,origem,ferramenta,status,detalhe"]
        for r in self.rows:
            L.append(time.strftime("%H:%M:%S", time.localtime(r.stamp)) + ","
                     + r.source + "," + r.tool + "," + r.status + ","
                     + str(r.detail).replace(",", ";"))
        return chr(10).join(L) + chr(10)

    def as_json(self):
        return [{"stamp": r.stamp, "source": r.source, "tool": r.tool,
                 "args": r.args, "status": r.status, "detail": r.detail,
                 "provenance": r.provenance} for r in self.rows]
