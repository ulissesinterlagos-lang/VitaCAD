from __future__ import annotations
import math
import os
import re
import unicodedata
STD_COLS = {"fid", "geom", "uid", "kind", "layer_cad", "origin", "created", "props",
            "parcela_uid", "ordem", "texto", "altura", "rotacao"}
GUESS = {
    "name": ("nome", "name", "ponto", "pto", "pt", "id", "label", "identificador", "numero", "num", "estaca"),
    "z": ("z", "cota", "elev", "elevacao", "elevation", "altitude", "alt", "h", "cotam"),
    "code": ("codigo", "code", "cod"),
    "desc": ("desc", "descricao", "description", "obs", "observacao", "observacoes", "comentario"),
}
OPT_KEYS = {"nome": "name", "z": "z", "cota": "z", "codigo": "code", "desc": "desc", "descricao": "desc",
            "attrs": "attrs", "layer": "layer", "camada": "layer", "modo": "mode", "prefixo": "prefix", "tipo": "tipo"}
MODES = ("atualizar", "pular", "novo")
TIPOS = ("pontos", "linhas", "poligonos")
EPS = 1e-9
MAX_WARN = 30
EXPORT_TABLE = "pontos_topograficos"
BASE_COLS = ("nome", "cota", "codigo", "descricao")
class GenericError(Exception):
    pass
def _norm(s):
    s = unicodedata.normalize("NFD", str(s))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", s.lower())
def _num(v):
    if v is None or isinstance(v, bool):
        return None
    try:
        x = float(str(v).strip().replace(",", ".")) if isinstance(v, str) else float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None
def _name(v):
    if v is None:
        return ""
    if isinstance(v, float) and math.isfinite(v) and v == int(v):
        return str(int(v))
    return str(v).strip()
def _attr(v):
    if v is None or isinstance(v, (bytes, bytearray)):
        return None
    if isinstance(v, float) and not math.isfinite(v):
        return None
    if isinstance(v, (bool, int, float, str)):
        return v
    return str(v)
class Report:
    def __init__(self):
        self.head, self.counts, self.warnings, self.notes, self._more = [], {}, [], [], 0
    def warn(self, msg):
        if len(self.warnings) < MAX_WARN:
            self.warnings.append(msg)
        else:
            self._more += 1
    def note(self, msg):
        if msg not in self.notes:
            self.notes.append(msg)
    def lines(self):
        out = list(self.head)
        for k, v in self.counts.items():
            out.append("  %s: %s" % (k, ", ".join("%d %s" % (n, w) for w, n in v.items() if n) or "nada"))
        out += ["  aviso: " + w for w in self.warnings]
        if self._more:
            out.append("  ... mais %d aviso(s)" % self._more)
        out += ["  nota: " + n for n in self.notes]
        return out
    def bumpk(self, kind, what, n=1):
        d = self.counts.setdefault(kind, {})
        d[what] = d.get(what, 0) + n
def guess_mapping(columns):
    cols = [c[0] if isinstance(c, (tuple, list)) else c for c in columns]
    cand = [c for c in cols if c not in STD_COLS]
    byn = {}
    for c in cand:
        byn.setdefault(_norm(c), c)
    m = {}
    used = set()
    for key, names in GUESS.items():
        m[key] = None
        for n in names:
            c = byn.get(n)
            if c is not None and c not in used:
                m[key] = c
                used.add(c)
                break
    m["attrs"] = [c for c in cand if c not in used]
    return m
def list_layers(gp):
    out = []
    for ly in gp.layers():
        cols = gp.columns(ly["table"])
        std = ly["table"].startswith("vc_")
        out.append({"table": ly["table"], "geom_type": ly["geom_type"], "srs_id": ly["srs_id"], "count": ly["count"],
                    "columns": cols, "std": std, "guess": guess_mapping(cols)})
    return out
def layer_lines(gp):
    info = list_layers(gp)
    if not info:
        return ["O arquivo nao tem camadas de feicoes."]
    out = []
    for ly in info:
        g = ly["guess"]
        out.append("%s  %s  EPSG %s  %d feicao(oes)%s" % (ly["table"], ly["geom_type"], ly["srs_id"], ly["count"],
                                                         "  [padrao VitaCAD]" if ly["std"] else ""))
        cols = [c for c, _t in ly["columns"]]
        out.append("   colunas: " + (", ".join(cols) if cols else "(nenhuma)"))
        if ly["geom_type"] in ("POINT", "MULTIPOINT"):
            out.append("   pontos topograficos: nome=%s z=%s codigo=%s desc=%s atributos=%s" % (
                g["name"] or "(auto)", g["z"] or "(0)", g["code"] or "-", g["desc"] or "-", ",".join(g["attrs"]) or "-"))
    out.append("Importar: GPKG GPREVIA <arq> <tabela> [nome=col z=col codigo=col desc=col attrs=a,b layer=CAMADA modo=atualizar|pular|novo]")
    return out
def parse_options(tokens, columns=None):
    opts = {}
    names = {c[0] if isinstance(c, (tuple, list)) else c for c in (columns or [])}
    low = {n.lower(): n for n in names}
    for tok in tokens:
        if "=" not in tok:
            raise GenericError("opcao invalida (use chave=valor): %s" % tok)
        k, v = tok.split("=", 1)
        key = OPT_KEYS.get(k.strip().lower())
        if key is None:
            raise GenericError("opcao desconhecida: %s (validas: %s)" % (k, ", ".join(sorted(OPT_KEYS))))
        v = v.strip()
        if key in ("name", "z", "code", "desc"):
            if v in ("-", ""):
                opts[key] = ""
            else:
                col = v if v in names else low.get(v.lower())
                if names and col is None:
                    raise GenericError("coluna '%s' nao existe (colunas: %s)" % (v, ", ".join(sorted(names)) or "nenhuma"))
                opts[key] = col or v
        elif key == "attrs":
            if v.lower() in ("auto", "*"):
                opts["attrs"] = "auto"
            elif v in ("-", ""):
                opts["attrs"] = []
            else:
                lst = []
                for c in [x.strip() for x in v.split(",") if x.strip()]:
                    col = c if c in names else low.get(c.lower())
                    if names and col is None:
                        raise GenericError("coluna '%s' nao existe (colunas: %s)" % (c, ", ".join(sorted(names)) or "nenhuma"))
                    lst.append(col or c)
                opts["attrs"] = lst
        elif key == "mode":
            if v.lower() not in MODES:
                raise GenericError("modo invalido: %s (use %s)" % (v, ", ".join(MODES)))
            opts["mode"] = v.lower()
        elif key == "tipo":
            if v.lower() not in TIPOS:
                raise GenericError("tipo invalido: %s (use %s)" % (v, ", ".join(TIPOS)))
            opts["tipo"] = v.lower()
        else:
            opts[key] = v
    return opts
def explode_geometry(g, rep=None, where=""):
    if g is None:
        return []
    t, c = g.get("type"), g.get("coordinates")
    out = []
    def xy(p):
        return (float(p[0]), float(p[1]))
    def zof(p):
        return float(p[2]) if len(p) > 2 else None
    def ring(r):
        pts = [xy(p) for p in r]
        if len(pts) > 1 and abs(pts[0][0] - pts[-1][0]) <= EPS and abs(pts[0][1] - pts[-1][1]) <= EPS:
            pts.pop()
        return pts
    if t == "Point":
        out.append(("point", [xy(c)], zof(c)))
    elif t == "MultiPoint":
        out += [("point", [xy(p)], zof(p)) for p in c]
    elif t == "LineString":
        out.append(("line", [xy(p) for p in c], None))
    elif t == "MultiLineString":
        out += [("line", [xy(p) for p in ln], None) for ln in c]
    elif t in ("Polygon", "MultiPolygon"):
        polys = [c] if t == "Polygon" else c
        for poly in polys:
            if len(poly) > 1 and rep is not None:
                rep.warn("%s: poligono com %d furo(s); furos ignorados" % (where, len(poly) - 1))
            out.append(("polygon", ring(poly[0]), None))
    elif rep is not None:
        rep.warn("%s: geometria %s nao suportada; ignorada" % (where, t))
    return out
def _finite_pts(pts):
    return all(math.isfinite(x) and math.isfinite(y) for x, y in pts)
def _has_survey(model):
    return hasattr(model, "survey_points") and hasattr(model, "add_survey_point")
def _unique(name, taken):
    if name not in taken:
        return name
    i = 2
    while "%s_%d" % (name, i) in taken:
        i += 1
    return "%s_%d" % (name, i)
def _layer_name(table, opts):
    raw = opts.get("layer") or ("GPKG_" + table)
    return re.sub(r"[^A-Z0-9_]", "_", raw.upper())[:60] or "0"
def plan_layer(model, gp, table, opts=None, path=""):
    opts = dict(opts or {})
    rep = Report()
    layers = {ly["table"].lower(): ly for ly in gp.layers()}
    ly = layers.get(str(table).lower())
    if ly is None:
        raise GenericError("camada '%s' nao existe no arquivo (use GPKG LAYERS)" % table)
    table = ly["table"]
    cols = gp.columns(table)
    names = [c for c, _t in cols]
    guess = guess_mapping(cols)
    mp = {k: (opts[k] if k in opts else guess[k]) or None for k in ("name", "z", "code", "desc")}
    if opts.get("attrs", "auto") == "auto":
        used = {v for v in mp.values() if v}
        attr_cols = [c for c in names if c not in STD_COLS and c not in used]
    else:
        attr_cols = [c for c in opts["attrs"] if c in names]
    mode = opts.get("mode", "atualizar")
    tipo = opts.get("tipo")
    src = "%s/%s" % (os.path.basename(path) if path else "gpkg", table)
    rep.head.append("%s  %s  EPSG %s  %d feicao(oes)" % (table, ly["geom_type"], ly["srs_id"], ly["count"]))
    if ly["geom_type"] in ("POINT", "MULTIPOINT") or tipo == "pontos" or ly["geom_type"] == "GEOMETRY":
        rep.head.append("  mapeamento: nome=%s z=%s codigo=%s desc=%s atributos=%s" % (
            mp["name"] or "(auto)", mp["z"] or "(0 ou Z da geometria)", mp["code"] or "-", mp["desc"] or "-",
            ",".join(attr_cols) or "-"))
    if ly["srs_id"] in (-1, 0):
        rep.note("a camada nao tem CRS definido (EPSG %s); coordenadas usadas como estao" % ly["srs_id"])
    else:
        rep.note("sem reprojecao: as coordenadas do arquivo (EPSG %s) entram como estao" % ly["srs_id"])
    items = []
    name_taken = set(getattr(model, "survey_points", {}) or {}) if mode == "novo" else set()
    file_names = set()
    layer_cad = _layer_name(table, opts)
    existing_keys = {}
    for e in model.entities.values():
        k = getattr(e, "src_key", None)
        if k:
            existing_keys[k] = e
    for f in gp.iter_features(table):
        where = "%s fid %s" % (table, f["fid"])
        parts = explode_geometry(f["geom"], rep, where)
        if f["geom"] is None:
            rep.warn("%s: sem geometria; ignorada" % where)
            rep.bumpk("ignoradas", "sem geometria")
            continue
        for idx, (kind, pts, gz) in enumerate(parts):
            if tipo and {"pontos": "point", "linhas": "line", "poligonos": "polygon"}[tipo] != kind:
                rep.bumpk("ignoradas", "tipo diferente de %s" % tipo)
                continue
            if not pts or not _finite_pts(pts):
                rep.warn("%s: coordenadas invalidas; ignorada" % where)
                rep.bumpk("ignoradas", "coordenadas invalidas")
                continue
            p = f["props"]
            if kind == "point":
                if not _has_survey(model):
                    raise GenericError("este modelo nao tem pontos topograficos (modulo Topo)")
                nm = _name(p.get(mp["name"])) if mp["name"] else ""
                if nm:
                    nm = (opts.get("prefix") or "") + nm
                    if nm in file_names:
                        new = _unique(nm, file_names)
                        rep.warn("%s: nome repetido '%s' no arquivo; usado '%s'" % (where, nm, new))
                        nm = new
                    file_names.add(nm)
                z = _num(p.get(mp["z"])) if mp["z"] else None
                if mp["z"] and z is None and p.get(mp["z"]) not in (None, ""):
                    rep.warn("%s: cota '%s' nao e numero; usado %s" % (where, p.get(mp["z"]), "Z da geometria" if gz is not None else "0"))
                if z is None:
                    z = gz if gz is not None else 0.0
                at = {}
                for c in attr_cols:
                    v = _attr(p.get(c))
                    if v is not None:
                        at[c] = v
                it = {"kind": "point", "name": nm, "x": pts[0][0], "y": pts[0][1], "z": z,
                      "code": _name(p.get(mp["code"])) if mp["code"] else "",
                      "desc": _name(p.get(mp["desc"])) if mp["desc"] else "", "attrs": at, "where": where}
                sp = model.survey_points.get(nm) if nm else None
                if mode == "novo" and nm and nm in name_taken:
                    new = _unique(nm, name_taken | file_names)
                    rep.warn("%s: ponto '%s' ja existe no desenho; criado como '%s'" % (where, nm, new))
                    it["name"], sp = new, None
                    file_names.add(new)
                if sp is None:
                    it["action"] = "new"
                elif mode == "pular":
                    it["action"] = "skip"
                else:
                    same_geo = (abs(sp.x - it["x"]) <= EPS and abs(sp.y - it["y"]) <= EPS and abs(sp.z - it["z"]) <= EPS
                                and sp.code == it["code"] and sp.desc == it["desc"])
                    same_at = dict(getattr(sp, "attrs", {}) or {}) == it["attrs"]
                    it["action"] = "unchanged" if (same_geo and same_at) else "update"
                    it["redraw"] = not same_geo
                rep.bumpk("pontos", {"new": "novos", "update": "atualizados", "unchanged": "iguais", "skip": "pulados"}[it["action"]])
                items.append(it)
            else:
                if len(pts) < (3 if kind == "polygon" else 2):
                    rep.warn("%s: poucos vertices; ignorada" % where)
                    rep.bumpk("ignoradas", "poucos vertices")
                    continue
                key = "%s:%s%s" % (src, f["fid"], "" if len(parts) == 1 else ".%d" % idx)
                closed = kind == "polygon"
                e = existing_keys.get(key)
                it = {"kind": kind, "pts": pts, "closed": closed, "key": key, "layer": layer_cad, "where": where, "eid": None}
                if e is None:
                    it["action"] = "new"
                else:
                    it["eid"] = e.id
                    same = (len(e.points) == len(pts) and bool(e.closed) == closed and e.layer == layer_cad and
                            all(abs(a[0] - b[0]) <= EPS and abs(a[1] - b[1]) <= EPS for a, b in zip(e.points, pts)))
                    it["action"] = "unchanged" if same else "update"
                rep.bumpk("poligonos" if closed else "linhas", {"new": "novos", "update": "atualizados", "unchanged": "iguais"}[it["action"]])
                items.append(it)
    return {"table": table, "items": items, "layer": layer_cad, "mode": mode}, rep
def apply_plan(model, plan):
    created = updated = 0
    for it in plan["items"]:
        act = it["action"]
        if act in ("unchanged", "skip"):
            continue
        if it["kind"] == "point":
            nm = it["name"] or model.next_point_name()
            if act == "update" and not it.get("redraw", True):
                sp = model.survey_points[nm]
            else:
                model.add_survey_point(nm, it["x"], it["y"], it["z"], it["code"], it["desc"])
                sp = model.survey_points[nm]
            sp.attrs = dict(it["attrs"])
            created += act == "new"
            updated += act == "update"
        else:
            lay = it["layer"]
            if hasattr(model, "add_layer") and lay not in getattr(model, "layers", {}):
                model.add_layer(lay)
            if act == "update":
                e = model.entities[it["eid"]]
                e.points = [(float(x), float(y)) for x, y in it["pts"]]
                e.closed = bool(it["closed"])
                e.layer = lay
                updated += 1
            else:
                prev = model.current_layer
                try:
                    model.current_layer = lay
                    eid = model.polyline(it["pts"], closed=it["closed"])
                finally:
                    model.current_layer = prev
                e = model.entities[eid]
                e.layer = lay
                e.src_key = it["key"]
                created += 1
    return {"created": created, "updated": updated}
def _safe_col(name, taken):
    s = re.sub(r"[^A-Za-z0-9_]", "_", str(name)) or "attr"
    if not re.match(r"^[A-Za-z_]", s):
        s = "a_" + s
    s = s[:60]
    base, i = s, 2
    while s.lower() in taken:
        s = "%s_%d" % (base, i)
        i += 1
    taken.add(s.lower())
    return s
def export_points(model, gp, table=EXPORT_TABLE):
    if not _has_survey(model):
        raise GenericError("este modelo nao tem pontos topograficos (modulo Topo)")
    pts = model.survey_points
    if not pts:
        raise GenericError("nao ha pontos topograficos no desenho")
    rep = Report()
    attr_keys = []
    for p in pts.values():
        for k in (getattr(p, "attrs", None) or {}):
            if k not in attr_keys:
                attr_keys.append(k)
    taken = {c.lower() for c in BASE_COLS}
    colmap = {k: _safe_col(k, taken) for k in attr_keys}
    types = {}
    for k in attr_keys:
        vals = [getattr(p, "attrs", {}).get(k) for p in pts.values() if getattr(p, "attrs", {}).get(k) is not None]
        if vals and all(isinstance(v, int) and not isinstance(v, bool) for v in vals):
            types[k] = "INTEGER"
        elif vals and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in vals):
            types[k] = "REAL"
        else:
            types[k] = "TEXT"
    have = {ly["table"]: ly for ly in gp.layers()}
    srs = int(gp.get_meta("default_srs_id", "-1"))
    with gp.transaction():
        if table in have:
            exist = {c for c, _t in gp.columns(table)}
            need = list(BASE_COLS) + [colmap[k] for k in attr_keys]
            miss = [c for c in need if c not in exist]
            if miss:
                raise GenericError("a tabela %s ja existe sem as colunas %s; use outro nome (GPKG GEXPORT <arq> <tabela>)" % (table, ", ".join(miss)))
            rows = {r[1]: r[0] for r in gp.conn.execute('SELECT fid, nome FROM "%s"' % table).fetchall()}
        else:
            cols = {"nome": "TEXT", "cota": "REAL", "codigo": "TEXT", "descricao": "TEXT"}
            cols.update({colmap[k]: types[k] for k in attr_keys})
            gp.create_layer(table, "POINT", srs, cols)
            rows = {}
            rep.note("tabela %s criada (EPSG %s)" % (table, srs))
        new = []
        for nm in sorted(pts):
            p = pts[nm]
            props = {"nome": nm, "cota": float(p.z), "codigo": p.code or "", "descricao": p.desc or ""}
            at = getattr(p, "attrs", None) or {}
            for k in attr_keys:
                v = at.get(k)
                props[colmap[k]] = (str(v) if types[k] == "TEXT" and v is not None else v)
            geom = {"type": "Point", "coordinates": (float(p.x), float(p.y))}
            if nm in rows:
                gp.update_feature(table, rows[nm], geom=geom, props=props)
                rep.bumpk("pontos", "atualizados")
            else:
                new.append((geom, props))
                rep.bumpk("pontos", "novos")
        if new:
            gp.add_features(table, new)
    rep.note("pontos que sumiram do desenho nao sao removidos da tabela")
    rep.note("sem reprojecao: coordenadas gravadas como estao no desenho")
    return rep, colmap
