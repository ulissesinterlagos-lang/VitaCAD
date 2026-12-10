from __future__ import annotations
import csv
import fnmatch
import io
import math
import re

from core import cogo as C

GROUP_KEY = "grupos"
COLUMNS = (("number", "No"), ("name", "Nome"), ("x", "E"), ("y", "N"), ("z", "Z"), ("z_ortho", "Z orto"),
           ("code", "Cod"), ("desc", "Descricao"), ("groups", "Grupos"), ("layer", "Camada"))
NUMERIC = {"number", "x", "y", "z", "z_ortho"}
EDITABLE = ("number", "name", "x", "y", "z", "z_ortho", "code", "desc", "groups")
FIELD_ALIAS = {"numero": "number", "num": "number", "no": "number", "nome": "name", "name": "name", "cota": "z", "z": "z",
               "zorto": "z_ortho", "zortho": "z_ortho", "cod": "code", "codigo": "code", "code": "code", "desc": "desc",
               "descricao": "desc", "grupo": "groups", "grupos": "groups", "e": "x", "x": "x", "leste": "x", "este": "x",
               "n": "y", "norte": "y", "y": "y", "camada": "layer", "layer": "layer"}
_NAME_RX = re.compile(r"^[\w.+\-]{1,40}$")
_GROUP_RX = re.compile(r"^[A-Z0-9_\-]{1,24}$")
_FILTER_RX = re.compile(r"^([A-Za-z]+)(<=|>=|!=|=|~|<|>)(.*)$")


_TOK_RX = re.compile(r"""(?:[^\s"']|"[^"]*"|'[^']*')+""")


def split_args(text):
    out = []
    for p in _TOK_RX.findall(str(text or "")):
        if len(p) >= 2 and p[0] == p[-1] and p[0] in "\"'" and p.count(p[0]) == 2:
            p = p[1:-1]
        out.append(p)
    return out


def groups_of(cp):
    raw = str(((cp or {}).get("attrs") or {}).get(GROUP_KEY) or "")
    out = []
    for g in raw.split(","):
        g = g.strip().upper()
        if g and g not in out:
            out.append(g)
    return out


def row_of(e):
    cp = getattr(e, "cp", None) or {}
    return {"id": e.id, "number": int(cp.get("number") or 0), "name": str(cp.get("name", "")), "x": float(e.points[0][0]),
            "y": float(e.points[0][1]), "z": float(cp.get("z") or 0.0), "z_ortho": cp.get("z_ortho"), "code": str(cp.get("code", "")),
            "desc": str(cp.get("desc", "")), "groups": groups_of(cp), "layer": str(getattr(e, "layer", "")),
            "attrs": dict(cp.get("attrs") or {})}


def rows(model):
    C.ensure(model)
    return [row_of(e) for e in C.point_entities(model)]


def _num(v):
    try:
        f = float(str(v).strip().replace(",", "."))
    except ValueError:
        return None
    return f if math.isfinite(f) else None


def parse_filter(text):
    preds = []
    for t in split_args(text):
        m = _FILTER_RX.match(t)
        if m:
            f = FIELD_ALIAS.get(m.group(1).lower())
            if f is None:
                raise ValueError("campo desconhecido: %s (use %s)" % (m.group(1), ", ".join(sorted({k for k in FIELD_ALIAS if len(k) > 2}))))
            preds.append((f, m.group(2), m.group(3).strip("\"'")))
        else:
            preds.append(("*", "~", t))
    return preds


def _match_num(cur, op, v):
    if cur is None:
        return False
    if op == "=" and ":" in v:
        a, _, b = v.partition(":")
        lo, hi = _num(a), _num(b)
        return lo is not None and hi is not None and min(lo, hi) <= cur <= max(lo, hi)
    n = _num(v)
    if n is None:
        return False
    return {"=": abs(cur - n) < 1e-9, "!=": abs(cur - n) >= 1e-9, "<": cur < n, "<=": cur <= n, ">": cur > n, ">=": cur >= n, "~": abs(cur - n) < 1e-9}[op]


def match(row, preds):
    for f, op, v in preds:
        if f == "*":
            hay = " ".join([str(row["number"]), row["name"], row["code"], row["desc"], ",".join(row["groups"])]).lower()
            if v.lower() not in hay:
                return False
        elif f in NUMERIC:
            if not _match_num(row[f], op, v):
                return False
        elif f == "groups":
            hit = any(fnmatch.fnmatchcase(g, v.upper()) if op != "~" else v.upper() in g for g in row["groups"])
            if hit == (op == "!="):
                return False
        else:
            cur = str(row[f]).lower()
            hit = v.lower() in cur if op == "~" else fnmatch.fnmatchcase(cur, v.lower())
            if hit == (op == "!="):
                return False
    return True


def filter_rows(rs, text):
    preds = parse_filter(text)
    return [r for r in rs if match(r, preds)] if preds else list(rs)


def _natural(s):
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", str(s))]


def sort_rows(rs, field="number", desc=False):
    f = FIELD_ALIAS.get(str(field).lower(), str(field))
    if f not in {c[0] for c in COLUMNS}:
        raise ValueError("campo de ordenacao desconhecido: %s" % field)

    def key(r):
        v = r[f]
        if f in NUMERIC:
            return (v is None, v if v is not None else 0.0)
        if f == "groups":
            v = ",".join(v)
        return _natural(v)
    return sorted(rs, key=key, reverse=bool(desc))


def to_csv(rs, sep=";", decimal="."):
    keys = sorted({k for r in rs for k in r["attrs"] if k != GROUP_KEY})
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=sep, lineterminator="\n")
    w.writerow(["numero", "nome", "este", "norte", "cota", "cota_ortometrica", "codigo", "descricao", "grupos", "camada"] + ["a." + k for k in keys])

    def f(v):
        if v is None:
            return ""
        return ("%.4f" % v).replace(".", decimal) if isinstance(v, float) else str(v)
    for r in rs:
        w.writerow([r["number"], r["name"], f(r["x"]), f(r["y"]), f(r["z"]), f(r["z_ortho"]), r["code"], r["desc"], ",".join(r["groups"]),
                    r["layer"]] + [f(r["attrs"].get(k)) if k in r["attrs"] else "" for k in keys])
    return buf.getvalue()


def write_csv(path, rs, sep=";", decimal="."):
    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        fh.write(to_csv(rs, sep, decimal))
    return len(rs)


def parse_groups(value):
    if isinstance(value, str):
        value = [x for x in re.split(r"[,;]", value) if x.strip()]
    out = []
    for g in value:
        g = str(g).strip().upper()
        if not _GROUP_RX.match(g):
            raise ValueError("grupo invalido '%s' (letras, numeros, _ e -, ate 24)" % g)
        if g not in out:
            out.append(g)
    return out


def edit_point(model, eid, **f):
    # Valida tudo antes de gravar (tudo ou nada). Retorna (ok, mensagem).
    e = model.entities.get(eid)
    if e is None or not C.is_point(e):
        return False, "ponto nao encontrado"
    if hasattr(model, "is_editable") and not model.is_editable(e):
        return False, "ponto em camada bloqueada ou oculta"
    C.ensure(model)
    cp = e.cp
    others = [p for p in C.point_entities(model) if p is not e]
    new = {}
    try:
        for k, v in f.items():
            if k == "name":
                v = str(v).strip()
                if not _NAME_RX.match(v):
                    raise ValueError("nome invalido (sem espacos, ; , \" ' =; ate 40 caracteres)")
                if any(p.cp["name"] == v for p in others):
                    raise ValueError("ja existe um ponto chamado %s" % v)
            elif k == "number":
                n = _num(v)
                if n is None or n != int(n) or int(n) <= 0:
                    raise ValueError("numero deve ser inteiro positivo")
                v = int(n)
                if any(int(p.cp["number"]) == v for p in others):
                    raise ValueError("o numero %d ja esta em uso" % v)
            elif k in ("x", "y", "z"):
                n = _num(v)
                if n is None:
                    raise ValueError("%s invalido" % {"x": "E", "y": "N", "z": "cota"}[k])
                v = n
            elif k == "z_ortho":
                v = None if str(v).strip() in ("", "-", "none", "None") else _num(v)
                if v is None and str(f[k]).strip() not in ("", "-", "none", "None"):
                    raise ValueError("cota ortometrica invalida")
            elif k in ("code", "desc"):
                v = str(v).replace("\r", " ").replace("\n", " ").strip()[:200]
            elif k == "groups":
                v = parse_groups(v)
            else:
                raise ValueError("campo nao editavel: %s" % k)
            new[k] = v
    except ValueError as exc:
        return False, str(exc)
    if not new:
        return False, "nada a alterar"
    changed = []
    for k, v in new.items():
        if k in ("x", "y"):
            x0, y0 = e.points[0][0], e.points[0][1]
            e.points = [(v, y0) if k == "x" else (x0, v)] + list(e.points[1:])
        elif k == "groups":
            cp["attrs"][GROUP_KEY] = ",".join(v)
        else:
            cp[k] = v
        changed.append(k)
    C.ensure(model)
    return True, "alterado: " + ", ".join(changed)


def group_counts(model):
    out = {}
    for r in rows(model):
        for g in r["groups"]:
            out[g] = out.get(g, 0) + 1
    return dict(sorted(out.items()))


def add_to_group(model, ids, gname):
    g = parse_groups([gname])[0]
    n = 0
    for i in ids:
        e = model.entities.get(i)
        if e is not None and C.is_point(e):
            cur = groups_of(e.cp)
            if g not in cur:
                e.cp["attrs"][GROUP_KEY] = ",".join(cur + [g])
                n += 1
    C.ensure(model)
    return n


def remove_from_group(model, ids, gname):
    g = parse_groups([gname])[0]
    n = 0
    for i in ids:
        e = model.entities.get(i)
        if e is not None and C.is_point(e):
            cur = groups_of(e.cp)
            if g in cur:
                cur.remove(g)
                e.cp["attrs"][GROUP_KEY] = ",".join(cur)
                n += 1
    C.ensure(model)
    return n


def group_ids(model, gname):
    g = str(gname).strip().upper()
    return [r["id"] for r in rows(model) if g in r["groups"]]


def delete_group(model, gname):
    return remove_from_group(model, group_ids(model, gname), gname)


# ---------- pontos antigos (cruz + texto) ----------
LEG_PTS, LEG_NAMES, LEG_Z = "TOPO_PONTOS", "TOPO_NOMES", "TOPO_COTAS"


def _natural_name(n):
    return _natural(n)


def detect_legacy(model):
    # Retorna lista de dicts {name, x, y, z, ids}. Usa os registros survey_points antigos e,
    # para desenhos reabertos do DXF (sem registro), reconhece cruz+texto pela geometria.
    C.ensure(model)
    found, claimed = [], set()
    for n, r in C.sp_dict(model).items():
        if not getattr(r, "cogo", False):
            found.append({"name": n, "x": float(r.x), "y": float(r.y), "z": float(r.z), "code": str(r.code), "desc": str(r.desc), "ids": list(r.ids)})
            claimed.update(r.ids)
    ents = [e for e in model.entities.values() if e.id not in claimed]
    lines = [e for e in ents if e.kind == "line" and e.layer == LEG_PTS and len(e.points) >= 2]
    texts_n = [e for e in ents if e.kind == "text" and e.layer == LEG_NAMES]
    texts_z = [e for e in ents if e.kind == "text" and e.layer == LEG_Z]
    hor = [e for e in lines if abs(e.points[0][1] - e.points[1][1]) < 1e-9 and abs(e.points[0][0] - e.points[1][0]) > 1e-9]
    ver = [e for e in lines if abs(e.points[0][0] - e.points[1][0]) < 1e-9 and abs(e.points[0][1] - e.points[1][1]) > 1e-9]
    used = set()
    for h in sorted(hor, key=lambda e: e.id):
        cx, cy = (h.points[0][0] + h.points[1][0]) / 2.0, h.points[0][1]
        size = abs(h.points[1][0] - h.points[0][0]) / 2.0
        tol = max(1e-9, size * 1e-3)
        v = next((q for q in sorted(ver, key=lambda e: e.id) if q.id not in used and abs(q.points[0][0] - cx) <= tol
                  and abs((q.points[0][1] + q.points[1][1]) / 2.0 - cy) <= tol and abs(abs(q.points[1][1] - q.points[0][1]) / 2.0 - size) <= tol), None)
        if v is None:
            continue
        used.add(v.id)
        ids = [h.id, v.id]
        tx, ty = cx + size * 1.2, cy + size * 0.4
        ttol = max(1e-6, size * 0.05)
        tn = next((t for t in texts_n if t.id not in used and abs(t.points[0][0] - tx) <= ttol and abs(t.points[0][1] - ty) <= ttol), None)
        name = ""
        if tn is not None:
            used.add(tn.id)
            ids.append(tn.id)
            name = str(tn.text).strip()
        zx, zy = cx + size * 1.2, cy - size * 1.6
        tz = next((t for t in texts_z if t.id not in used and abs(t.points[0][0] - zx) <= ttol and abs(t.points[0][1] - zy) <= ttol), None)
        z = 0.0
        if tz is not None:
            zz = _num(tz.text)
            if zz is not None:
                z = zz
                used.add(tz.id)
                ids.append(tz.id)
        found.append({"name": name, "x": cx, "y": cy, "z": z, "code": "", "desc": "", "ids": ids})
    return found


def convert_legacy(model, only=None):
    # Troca cada ponto antigo por um CogoPoint. Retorna {"converted": n, "removed": [ids], "created": [ids], "renamed": n}.
    items = sorted(detect_legacy(model), key=lambda d: (_natural_name(d["name"]) if d["name"] else [chr(0x10FFFF)], d["x"], d["y"]))
    if only is not None:
        keep = {str(x) for x in only}
        items = [d for d in items if d["name"] in keep]
    removed, created, renamed = [], [], 0
    for d in items:
        for i in d["ids"]:
            if i in model.entities:
                removed.append(i)
        sp = C.sp_dict(model)
        if d["name"] in sp and not getattr(sp[d["name"]], "cogo", False):
            del sp[d["name"]]
        for i in d["ids"]:
            model.entities.pop(i, None)
        name = d["name"]
        if not name or any(p.cp["name"] == name for p in C.point_entities(model)):
            used = {p.cp["name"] for p in C.point_entities(model)} | set(sp)
            name = C._free_name(used, "P")
            renamed += 1
        C.create(model, name, d["x"], d["y"], d["z"], d["code"], d["desc"])
        created.append(C.sp_dict(model)[name].ids[0])
    return {"converted": len(items), "removed": removed, "created": created, "renamed": renamed}


def bbox(rs):
    if not rs:
        return None
    xs, ys = [r["x"] for r in rs], [r["y"] for r in rs]
    return min(xs), min(ys), max(xs), max(ys)


def zoom_rect(rs, margin=0.15, min_size=20.0):
    b = bbox(rs)
    if b is None:
        return None
    w, h = max(b[2] - b[0], min_size), max(b[3] - b[1], min_size)
    cx, cy = (b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0
    w, h = w * (1 + 2 * margin), h * (1 + 2 * margin)
    return cx - w / 2.0, cy - h / 2.0, w, h
