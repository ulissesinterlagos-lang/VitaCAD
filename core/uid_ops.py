"""VitaCAD - Identidade universal (Onda 1A): UUID estavel por entidade, aditivo, sem Qt.

- Cada entidade ganha e.uid (UUID4), e.origin (id de proveniencia ou 'cmd:X') e e.created (ISO).
- Os ids inteiros atuais continuam existindo (sessao); o uid e o identificador estavel.
- No DXF (R12 do VitaCAD) o uid vai em XDATA do aplicativo VITACAD (ignorado por outros programas)
  e em <arquivo>.vitameta.json (origem/data/log de proveniencia).
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import types
import uuid

from core import provenance as prov

APPID = "VITACAD"
META_VERSION = 1
SUPPORTED = {"LINE": {"line"}, "CIRCLE": {"circle"}, "ARC": {"arc"}, "TEXT": {"text"},
             "POLYLINE": {"polyline", "hatch"}, "LWPOLYLINE": {"polyline", "hatch"}}


# ---------------------------------------------------------------- uid basico
def new_uid() -> str:
    return str(uuid.uuid4())


def stamp(e, origin: str) -> None:
    e.uid = new_uid()
    e.origin = origin
    e.created = prov.now()


def install_stamping(model, origin_fn) -> None:
    """Embrulha model._add (por instancia): toda entidade criada recebe uid/origem."""
    if getattr(model, "_uid_wrapped", False):
        return
    orig = model._add

    def _add(*a, **k):
        eid = orig(*a, **k)
        e = model.entities.get(eid)
        if e is not None and not getattr(e, "uid", None):
            stamp(e, origin_fn())
        return eid

    model._add = _add
    model._uid_wrapped = True


def ensure_uids(model, origin_fn):
    """Garante uid em todas; copias (deepcopy) herdam o uid do original e recebem um novo.
    Retorna (novos, duplicados_resolvidos)."""
    seen, n_new, n_dup = set(), 0, 0
    for eid in sorted(model.entities):
        e = model.entities[eid]
        u = getattr(e, "uid", None)
        if not u:
            stamp(e, origin_fn())
            n_new += 1
        elif u in seen:
            stamp(e, origin_fn())
            n_dup += 1
        seen.add(e.uid)
    return n_new, n_dup


def uid_of(model, eid):
    e = model.entities.get(eid)
    return getattr(e, "uid", None) if e is not None else None


def uids_of(model, ids):
    return [u for u in (uid_of(model, i) for i in ids) if u]


def index(model) -> dict:
    return {getattr(e, "uid", None): eid for eid, e in model.entities.items() if getattr(e, "uid", None)}


def find(model, text: str):
    """ids cujo uid comeca com o texto (>= 4 caracteres, sem hifens/chaves, sem caixa)."""
    t = (text or "").strip().strip("{}").lower().replace("-", "")
    if len(t) < 4:
        return []
    out = []
    for eid, e in model.entities.items():
        u = getattr(e, "uid", "") or ""
        if u.lower().replace("-", "").startswith(t):
            out.append(eid)
    return sorted(out)


# ---------------------------------------------------------------- consultas e relatorio
def geom_length(e) -> float:
    pts = e.points
    if e.kind == "line" and len(pts) >= 2:
        return math.dist(pts[0], pts[1])
    if e.kind in ("polyline", "hatch") and len(pts) >= 2:
        n = len(pts)
        s = sum(math.dist(pts[i], pts[i + 1]) for i in range(n - 1))
        if e.closed or e.kind == "hatch":
            s += math.dist(pts[-1], pts[0])
        return s
    if e.kind == "circle":
        return 2 * math.pi * e.radius
    return 0.0


def geom_area(e) -> float:
    if e.kind in ("polyline", "hatch") and (e.closed or e.kind == "hatch") and len(e.points) >= 3:
        pts, s = e.points, 0.0
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            s += x1 * y2 - x2 * y1
        return abs(s) / 2.0
    if e.kind == "circle":
        return math.pi * e.radius ** 2
    return 0.0


def describe(model, eid):
    e = model.entities.get(eid)
    if e is None:
        return ["id %s inexistente" % eid]
    rec = prov.find(model, getattr(e, "origin", ""))
    org = getattr(e, "origin", "") or "-"
    lines = ["id %d | %s | camada %s" % (eid, e.kind, e.layer),
             "  UID:    %s" % getattr(e, "uid", "-"),
             "  origem: %s%s" % (org, ("  (" + prov.describe(rec) + ")") if rec else ""),
             "  criado: %s" % (getattr(e, "created", "") or "-")]
    return lines


def origins_summary(model):
    """[(origem, quantidade, descricao)] ordenado por quantidade."""
    cnt = {}
    for e in model.entities.values():
        o = getattr(e, "origin", "") or "-"
        cnt[o] = cnt.get(o, 0) + 1
    out = []
    for o, n in cnt.items():
        rec = prov.find(model, o)
        out.append((o, n, prov.describe(rec) if rec else ("comando " + o[4:] if o.startswith("cmd:") else o)))
    return sorted(out, key=lambda r: (-r[1], r[0]))


def ids_by_origin(model, origin: str):
    return sorted(i for i, e in model.entities.items() if (getattr(e, "origin", "") or "-") == origin)


REPORT_COLS = ["uid", "id", "tipo", "camada", "origem", "origem_descricao", "criado", "x", "y",
               "comprimento", "area", "texto"]


def report_rows(model):
    rows = []
    for eid in sorted(model.entities):
        e = model.entities[eid]
        rec = prov.find(model, getattr(e, "origin", ""))
        p0 = e.points[0] if e.points else ("", "")
        rows.append({"uid": getattr(e, "uid", ""), "id": eid, "tipo": e.kind, "camada": e.layer,
                     "origem": getattr(e, "origin", ""), "origem_descricao": prov.describe(rec) if rec else "",
                     "criado": getattr(e, "created", ""), "x": p0[0], "y": p0[1],
                     "comprimento": round(geom_length(e), 6), "area": round(geom_area(e), 6),
                     "texto": e.text if e.kind == "text" else ""})
    return rows


def write_csv(path: str, rows) -> int:
    with open(path, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=REPORT_COLS, delimiter=";")
        w.writeheader()
        w.writerows(rows)
    return len(rows)


# ---------------------------------------------------------------- XDATA no DXF
def entity_key(e) -> str:
    pts = ",".join("%.2f,%.2f" % (x, y) for x, y in e.points)
    s = "%s|%s|%s|%.2f|%s" % (e.kind, e.layer, pts, e.radius, e.text if e.kind == "text" else "")
    return hashlib.md5(s.encode("utf-8", "replace")).hexdigest()[:12]


def _pairs(text: str):
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return [(lines[i].strip(), lines[i + 1]) for i in range(0, len(lines) - 1, 2)]


def _xdata_pairs(e):
    return [("1001", APPID), ("1000", "uid:" + e.uid), ("1000", "key:" + entity_key(e))]


def _inject(pairs, extra):
    """Insere XDATA no fim de cada registro de topo (antes do proximo '0', exceto VERTEX/SEQEND)."""
    out, in_rec, done = [], False, False
    for code, val in pairs:
        if code == "0":
            if in_rec and not done:
                out.extend(extra)
                done = True
            if val not in ("VERTEX", "SEQEND"):
                in_rec, done = True, False
        out.append((code, val))
    if in_rec and not done:
        out.extend(extra)
    return out


def _shim(model, ents):
    return types.SimpleNamespace(layers=model.layers, current_layer=getattr(model, "current_layer", "0"),
                                 entities={e.id: e for e in ents}, expanded_for_export=lambda: list(ents))


def dumps_with_xdata(model, dxf_module) -> str:
    NL = getattr(dxf_module, "NL", "\n")
    head_pairs = _pairs(dxf_module.dumps(_shim(model, [])))
    i = next(k for k, p in enumerate(head_pairs) if p == ("2", "ENTITIES"))
    head = head_pairs[:i + 1]
    t = next(k for k, p in enumerate(head) if p == ("2", "TABLES"))
    e_end = next(k for k in range(t, len(head)) if head[k] == ("0", "ENDSEC"))
    head[e_end:e_end] = [("0", "TABLE"), ("2", "APPID"), ("70", "1"), ("0", "APPID"), ("2", APPID),
                         ("70", "0"), ("0", "ENDTAB")]
    body = []
    source = model.expanded_for_export() if hasattr(model, "expanded_for_export") else list(model.entities.values())
    for e in source:
        pairs = _pairs(dxf_module.dumps(_shim(model, [e])))
        a = next(k for k, p in enumerate(pairs) if p == ("2", "ENTITIES")) + 1
        b = max(k for k, p in enumerate(pairs) if p == ("0", "ENDSEC"))
        ent = pairs[a:b]
        real = model.entities.get(getattr(e, "id", None)) is e and getattr(e, "uid", None)
        n_top = sum(1 for c, v in ent if c == "0" and v not in ("VERTEX", "SEQEND"))
        # so entidades exportadas como UM registro levam uid; cotas/hachuras/blocos saem explodidos
        body.extend(_inject(ent, _xdata_pairs(e)) if (real and n_top == 1) else ent)
    allp = head + body + [("0", "ENDSEC"), ("0", "EOF")]
    return NL.join("%s%s%s" % (c, NL, v) for c, v in allp) + NL


def save_with_xdata(path: str, model, dxf_module) -> dict:
    """Regrava o DXF com XDATA. Valida: o texto precisa carregar igual ao DXF original.
    Em qualquer divergencia o arquivo original e mantido."""
    from model.cad_model import CADModel
    plain = dxf_module.dumps(model)
    xtext = dumps_with_xdata(model, dxf_module)
    s1 = dxf_module.loads(plain, CADModel())
    s2 = dxf_module.loads(xtext, CADModel())
    if s1 != s2:
        raise ValueError("verificacao falhou (%s != %s); DXF mantido sem XDATA" % (s1, s2))
    with open(path, "wb") as fh:
        fh.write(xtext.encode("utf-8"))
    return s2


def parse_xdata_records(text: str):
    recs, cur, mode = [], None, False
    started = False
    for code, val in _pairs(text):
        if not started:
            started = code == "2" and val == "ENTITIES"
            continue
        if code == "0":
            if val in ("ENDSEC", "EOF"):
                break
            if val in ("VERTEX", "SEQEND"):
                continue
            cur = {"type": val, "uid": None, "key": None}
            recs.append(cur)
            mode = False
        elif cur is not None:
            if code == "1001":
                mode = val.strip() == APPID
            elif code == "1000" and mode:
                if val.startswith("uid:"):
                    cur["uid"] = val[4:].strip()
                elif val.startswith("key:"):
                    cur["key"] = val[4:].strip()
    return recs


def apply_xdata(model, text: str, new_ids):
    """Atribui uids do XDATA as entidades recem-importadas (new_ids). Fase 1: chave geometrica;
    fase 2: ordem (se contagem e tipos conferem). Retorna (casadas, total_novas, registros_com_uid)."""
    recs = parse_xdata_records(text)
    with_uid = [r for r in recs if r["uid"]]
    if not with_uid:
        return 0, len(new_ids), 0
    keymap = {}
    for r in with_uid:
        if r["key"]:
            keymap.setdefault(r["key"], []).append(r["uid"])
    taken = {getattr(e, "uid", None) for i, e in model.entities.items() if i not in set(new_ids)}
    done, matched = set(), 0
    for eid in new_ids:
        e = model.entities[eid]
        lst = keymap.get(entity_key(e))
        while lst and lst[0] in taken:
            lst.pop(0)
        if lst:
            e.uid = lst.pop(0)
            taken.add(e.uid)
            done.add(eid)
            matched += 1
    rest = [i for i in new_ids if i not in done]
    cand = [r for r in recs if r["type"] in SUPPORTED]
    if rest and len(cand) == len(new_ids) and all(
            model.entities[eid].kind in SUPPORTED[r["type"]] for r, eid in zip(cand, new_ids)):
        for r, eid in zip(cand, new_ids):
            if eid in done or not r["uid"] or r["uid"] in taken:
                continue
            model.entities[eid].uid = r["uid"]
            taken.add(r["uid"])
            done.add(eid)
            matched += 1
    return matched, len(new_ids), len(with_uid)


# ---------------------------------------------------------------- sidecar de metadados
def meta_path(dxf_path: str) -> str:
    return os.path.splitext(dxf_path)[0] + ".vitameta.json"


def save_meta(model, dxf_path: str) -> str:
    data = {"version": META_VERSION, "app": prov.APP, "saved": prov.now(),
            "dxf_sha256": prov.sha256_file(dxf_path),
            "provenance": prov.log(model),
            "entities": {e.uid: [getattr(e, "origin", ""), getattr(e, "created", "")]
                         for e in model.entities.values() if getattr(e, "uid", None)}}
    p = meta_path(dxf_path)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
    return p


def load_meta(dxf_path: str):
    """(historico, {uid: [origem, criado]}, dxf_confere) ou ([], {}, None) se nao existir."""
    p = meta_path(dxf_path)
    if not os.path.isfile(p):
        return [], {}, None
    with open(p, "r", encoding="utf-8") as fh:
        d = json.load(fh)
    ok = d.get("dxf_sha256") == prov.sha256_file(dxf_path) if d.get("dxf_sha256") else None
    return list(d.get("provenance", [])), dict(d.get("entities", {})), ok


def apply_meta(model, ents: dict) -> int:
    n = 0
    for e in model.entities.values():
        m = ents.get(getattr(e, "uid", None))
        if m:
            e.origin, e.created = m[0], m[1]
            n += 1
    return n
