# -*- coding: utf-8 -*-
"""VitaCAD - ponte desenho <-> GeoPackage (Onda 1D, opcao 1: exportar tudo que tem equivalente GIS + relatorio de perdas). Sem Qt.

Mapeamento (camadas padrao criadas pelo GPKG NEW):
  polilinha FECHADA (inclui retangulos)  -> vc_parcelas (POLYGON) + vc_vertices (POINT, ordem 1..n, parcela_uid)
  linha / polilinha aberta               -> vc_limites (LINESTRING)
  arco                                   -> vc_limites (LINESTRING discretizado em 64 segmentos; os 3 pontos originais em props)
  circulo                                -> vc_limites (anel de 72 segmentos; centro e raio em props)
  texto                                  -> vc_textos (POINT; texto, altura, rotacao)
  ponto topografico (PT)                 -> vc_pontos (POINT; nome, cota z, codigo, descricao em props) - os 3 simbolos
                                            desenhados do ponto (cruz + textos) nao sao exportados um a um
  hachura, cota, bloco (insert), outros  -> NAO exportados: aparecem no relatorio de perdas
Identidade: cada feicao leva uid/origin/created da entidade (uid_ops.ensure_uids garante o uid); reexportar atualiza por UID
(sem duplicar) e reimportar tambem. Coordenadas sao gravadas COMO ESTAO no CRS do arquivo: nenhuma reprojecao e feita.
"""
from __future__ import annotations

import json
import math
import time
import uuid

from core import gpkg

from core import cogo_d3 as _d3
PRIMARY = ("vc_parcelas", "vc_limites", "vc_pontos", "vc_textos")
ALL_TABLES = PRIMARY + ("vc_vertices",)
CIRCLE_SEGMENTS = 72
ARC_SEGMENTS = 64
MAX_CROSS_CHECK = 600
EPS = 1e-9
MAX_WARNINGS = 40


def _js(obj):
    return json.dumps(obj, separators=(",", ":"), ensure_ascii=False)


def _now():
    return time.strftime("%Y-%m-%dT%H:%M:%S")


class Report:
    def __init__(self):
        self.tables, self.skipped, self.warnings, self.notes = {}, {}, [], []
        self._extra_warn = 0

    def bump(self, table, key, n=1):
        d = self.tables.setdefault(table, {})
        d[key] = d.get(key, 0) + n

    def skip(self, kind, n=1):
        self.skipped[kind] = self.skipped.get(kind, 0) + n

    def warn(self, msg):
        if len(self.warnings) < MAX_WARNINGS:
            self.warnings.append(msg)
        else:
            self._extra_warn += 1

    def note(self, msg):
        if msg not in self.notes:
            self.notes.append(msg)

    def lines(self):
        out = []
        for t in ALL_TABLES:
            if t in self.tables:
                parts = ", ".join("%s %d" % (k, v) for k, v in self.tables[t].items() if v)
                out.append("  %-12s %s" % (t, parts or "(vazia)"))
        if self.skipped:
            out.append("  NAO exportados/importados (perdas): " + ", ".join("%s %d" % (k, v) for k, v in sorted(self.skipped.items())))
        out += ["  aviso: " + w for w in self.warnings]
        if self._extra_warn:
            out.append("  ... mais %d aviso(s)" % self._extra_warn)
        out += ["  nota: " + n for n in self.notes]
        return out

    def text(self):
        return "\n".join(self.lines())


# ------------------------------------------------------------------ geometria auxiliar
def _dedupe(pts, closed=False):
    out = []
    for p in pts:
        p = (float(p[0]), float(p[1]))
        if not out or abs(p[0] - out[-1][0]) > EPS or abs(p[1] - out[-1][1]) > EPS:
            out.append(p)
    if closed and len(out) > 1 and abs(out[0][0] - out[-1][0]) <= EPS and abs(out[0][1] - out[-1][1]) <= EPS:
        out.pop()
    return out


def _finite(pts):
    return all(math.isfinite(x) and math.isfinite(y) for x, y in pts)


def _orient(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _self_intersects(pts):
    """Contorno (aberto, sem repetir o 1o ponto) cruza a si mesmo? O(n^2); so ate MAX_CROSS_CHECK vertices."""
    n = len(pts)
    segs = [(pts[i], pts[(i + 1) % n]) for i in range(n)]
    for i in range(n):
        a, b = segs[i]
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            c, d = segs[j]
            o1, o2, o3, o4 = _orient(a, b, c), _orient(a, b, d), _orient(c, d, a), _orient(c, d, b)
            if o1 * o2 < 0 and o3 * o4 < 0:
                return True
    return False


def _cols(e, kind, uid):
    return {"uid": uid, "kind": kind, "layer_cad": str(getattr(e, "layer", "0") or "0"),
            "origin": str(getattr(e, "origin", "") or ""), "created": str(getattr(e, "created", "") or "")}


def ensure_uids(model):
    """Garante uid em todas as entidades (uid_ops quando existe). Retorna quantas receberam uid novo."""
    try:
        from core import uid_ops
        new, dup = uid_ops.ensure_uids(model, lambda: "cmd:GPKG")
        return new + dup
    except Exception:                                       # noqa: BLE001
        n, seen = 0, set()
        for eid in sorted(model.entities):
            e = model.entities[eid]
            u = getattr(e, "uid", None)
            if not u or u in seen:
                e.uid = str(uuid.uuid4())
                e.origin = getattr(e, "origin", "") or "cmd:GPKG"
                e.created = getattr(e, "created", "") or _now()
                n += 1
            seen.add(e.uid)
        return n


def _survey(model):
    return getattr(model, "survey_points", None) or {}


# ------------------------------------------------------------------ exportar
def entity_features(e, rep):
    """Entidade -> lista de (tabela, uid, geom, colunas, vertices|None). Vazia se nao exportavel (rep recebe o motivo)."""
    uid = e.uid
    k = e.kind
    pts = list(e.points or [])
    short = uid[:8]
    if k == "polyline":
        if not _finite(pts):
            rep.warn("polilinha %s: coordenada invalida; ignorada" % short)
            rep.skip("polilinha invalida")
            return []
        if e.closed:
            ring = _dedupe(pts, closed=True)
            if len(ring) < 3:
                rep.warn("polilinha fechada %s: menos de 3 vertices distintos; ignorada" % short)
                rep.skip("polilinha degenerada")
                return []
            if len(ring) <= MAX_CROSS_CHECK:
                if _self_intersects(ring):
                    rep.warn("parcela %s: o contorno se cruza (poligono invalido para analise GIS)" % short)
            else:
                rep.note("contornos com mais de %d vertices nao tiveram o cruzamento verificado" % MAX_CROSS_CHECK)
            cols = _cols(e, "polyline", uid)
            cols["props"] = _js({"closed": True})
            verts = []
            for i, p in enumerate(ring, 1):
                vc = _cols(e, "vertex", "%s#%d" % (uid, i))
                vc.update({"props": "{}", "parcela_uid": uid, "ordem": i})
                verts.append(({"type": "Point", "coordinates": p}, vc))
            return [("vc_parcelas", uid, {"type": "Polygon", "coordinates": [ring + [ring[0]]]}, cols, verts)]
        line = _dedupe(pts)
        if len(line) < 2:
            rep.warn("polilinha %s: menos de 2 pontos distintos; ignorada" % short)
            rep.skip("polilinha degenerada")
            return []
        cols = _cols(e, "polyline", uid)
        cols["props"] = _js({"closed": False})
        return [("vc_limites", uid, {"type": "LineString", "coordinates": line}, cols, None)]
    if k == "line":
        line = _dedupe(pts)
        if len(pts) != 2 or len(line) < 2 or not _finite(pts):
            rep.warn("linha %s: comprimento zero ou invalida; ignorada" % short)
            rep.skip("linha degenerada")
            return []
        cols = _cols(e, "line", uid)
        cols["props"] = "{}"
        return [("vc_limites", uid, {"type": "LineString", "coordinates": line}, cols, None)]
    if k == "arc":
        if len(pts) != 3 or not _finite(pts):
            rep.skip("arco invalido")
            return []
        from model import geom
        samples = _dedupe(geom.arc_samples(pts[0], pts[1], pts[2], ARC_SEGMENTS))
        if len(samples) < 2:
            rep.skip("arco degenerado")
            return []
        rep.note("arcos exportados como %d segmentos (pontos originais guardados em props; reimportar restaura o arco)" % ARC_SEGMENTS)
        cols = _cols(e, "arc", uid)
        cols["props"] = _js({"src": "arc", "p": [list(map(float, p)) for p in pts], "n": ARC_SEGMENTS})
        return [("vc_limites", uid, {"type": "LineString", "coordinates": samples}, cols, None)]
    if k == "circle":
        if len(pts) < 1 or not _finite(pts[:1]) or not math.isfinite(e.radius) or e.radius <= 0:
            rep.skip("circulo invalido")
            return []
        cx, cy = float(pts[0][0]), float(pts[0][1])
        r = float(e.radius)
        ring = [(cx + r * math.cos(2 * math.pi * i / CIRCLE_SEGMENTS), cy + r * math.sin(2 * math.pi * i / CIRCLE_SEGMENTS))
                for i in range(CIRCLE_SEGMENTS)]
        ring.append(ring[0])
        rep.note("circulos exportados como aneis de %d segmentos em vc_limites (centro e raio em props; reimportar restaura o circulo)" % CIRCLE_SEGMENTS)
        cols = _cols(e, "circle", uid)
        cols["props"] = _js({"src": "circle", "c": [cx, cy], "r": r, "n": CIRCLE_SEGMENTS})
        return [("vc_limites", uid, {"type": "LineString", "coordinates": ring}, cols, None)]
    if k == "text":
        if len(pts) < 1 or not _finite(pts[:1]):
            rep.skip("texto invalido")
            return []
        cols = _cols(e, "text", uid)
        cols.update({"props": "{}", "texto": str(e.text), "altura": float(e.height), "rotacao": float(e.rotation)})
        return [("vc_textos", uid, {"type": "Point", "coordinates": (float(pts[0][0]), float(pts[0][1]))}, cols, None)]
    if k == "insert":
        from core import gpkg_blocks
        return gpkg_blocks.insert_features(e, uid, rep)
    rep.skip({"hatch": "hachura", "dimension": "cota", "insert": "bloco (insert)"}.get(k, k))
    return []


def layers_meta(model):
    out = []
    lays = getattr(model, "layers", None)
    if isinstance(lays, dict):
        for name, la in lays.items():
            out.append({"name": name, "color": getattr(la, "color", "#FFFFFF"), "linetype": getattr(la, "linetype", "CONTINUOUS"),
                        "lineweight": getattr(la, "lineweight", 0.25), "visible": bool(getattr(la, "visible", True))})
    elif isinstance(lays, list):
        out = [{"name": str(n)} for n in lays]
    return out


def ensure_std_layers(gp):
    """Cria as camadas vc_* que faltarem (arquivo de outra origem). Retorna os nomes criados."""
    from core import gpkg_cmd
    have = {ly["table"] for ly in gp.layers()}
    made = []
    srs = int(gp.get_meta("default_srs_id", "-1"))
    with gp.transaction():
        for name, gt in gpkg_cmd.STD_LAYERS.items():
            if name in have:
                continue
            cols = dict(gpkg_cmd.STD_COLUMNS)
            if name == "vc_vertices":
                cols.update({"parcela_uid": "TEXT", "ordem": "INTEGER"})
            if name == "vc_textos":
                cols.update({"texto": "TEXT", "altura": "REAL", "rotacao": "REAL"})
            gp.create_layer(name, gt, srs, cols)
            made.append(name)
    return made


def _update_rows(gp, table, items):
    meta = gp._layer_meta(table)
    for fid, geom, cols in items:
        names = list(cols)
        sets = ",".join(['"geom"=?'] + ['"%s"=?' % n for n in names])
        gp.conn.execute('UPDATE "%s" SET %s WHERE fid=?' % (table, sets),
                        [gp._prepare(table, geom, meta)] + [gp._val(cols[n]) for n in names] + [int(fid)])


def _delete_rows(gp, table, fids):
    fids = list(fids)
    for i in range(0, len(fids), 500):
        chunk = fids[i:i + 500]
        gp.conn.execute('DELETE FROM "%s" WHERE fid IN (%s)' % (table, ",".join("?" * len(chunk))), chunk)


def export_model(model, gp, sync=False):
    """Grava o desenho no GeoPackage (tudo ou nada). Retorna Report. sync=True remove do arquivo o que nao esta mais no desenho."""
    rep = Report()
    n_uid = ensure_uids(model)
    if n_uid:
        rep.note("%d entidade(s) receberam uid novo antes de exportar" % n_uid)
    marker_ids = set()
    for sp in _survey(model).values():
        marker_ids.update(getattr(sp, "ids", []))
    desired = {t: {} for t in PRIMARY}
    verts = {}
    for eid in sorted(model.entities):
        if eid in marker_ids:
            continue
        e = model.entities[eid]
        for table, uid, geom, cols, vlist in entity_features(e, rep):
            desired[table][uid] = (geom, cols)
            if vlist is not None:
                verts[uid] = vlist
    _d3.sync(model)
    for name in sorted(_survey(model)):
        sp = _survey(model)[name]
        first = model.entities.get(sp.ids[0]) if getattr(sp, "ids", None) else None
        uid = getattr(first, "uid", None) or str(uuid.uuid4())
        cols = {"uid": uid, "kind": "survey_point", "layer_cad": "TOPO_PONTOS",
                "origin": str(getattr(first, "origin", "") or ""), "created": str(getattr(first, "created", "") or ""),
                "props": _js(_d3.point_props(sp))}
        desired["vc_pontos"][uid] = ({"type": "Point", "coordinates": (float(sp.x), float(sp.y))}, cols)
    if marker_ids:
        rep.note("pontos topograficos: vc_pontos leva nome, cota, codigo, descricao e, nos CogoPoints, numero, cota ortometrica e atributos; cruz e rotulos desenhados nao")
    all_uids = {u for t in PRIMARY for u in desired[t]}
    with gp.transaction():
        made = ensure_std_layers(gp)
        if made:
            rep.note("camadas criadas no arquivo: " + ", ".join(made))
        existing, dup_rows = {}, []
        for t in PRIMARY:
            for fid, uid in gp.conn.execute('SELECT fid, uid FROM "%s"' % t).fetchall():
                if uid in existing:
                    dup_rows.append((t, fid))
                else:
                    existing[uid] = (t, fid)
        if dup_rows:
            rep.warn("%d feicao(oes) com uid repetido no arquivo foram removidas (mantida a primeira)" % len(dup_rows))
        todel = {t: [] for t in PRIMARY}
        for t, fid in dup_rows:
            todel[t].append(fid)
        ins = {t: [] for t in PRIMARY}
        upd = {t: [] for t in PRIMARY}
        for t in PRIMARY:
            for uid, (geom, cols) in desired[t].items():
                loc = existing.get(uid)
                if loc is None:
                    ins[t].append((geom, cols))
                    rep.bump(t, "novas")
                elif loc[0] == t:
                    upd[t].append((loc[1], geom, cols))
                    rep.bump(t, "atualizadas")
                else:
                    todel[loc[0]].append(loc[1])
                    ins[t].append((geom, cols))
                    rep.bump(t, "movidas de " + loc[0])
        if sync:
            for uid, (t, fid) in existing.items():
                if uid not in all_uids:
                    todel[t].append(fid)
                    rep.bump(t, "removidas")
        for t in PRIMARY:
            if upd[t]:
                _update_rows(gp, t, upd[t])
            if todel[t]:
                _delete_rows(gp, t, todel[t])
            if ins[t]:
                gp.add_features(t, ins[t])
            gp._touch(t)
        # vertices: refeitos para todas as parcelas do desenho (e, em sync, descarta os de parcelas que sairam)
        parcel_uids = set(desired["vc_parcelas"])
        vdel = [fid for fid, pu in gp.conn.execute('SELECT fid, parcela_uid FROM "vc_vertices"').fetchall()
                if pu in all_uids or (sync and pu not in parcel_uids)]
        if vdel:
            _delete_rows(gp, "vc_vertices", vdel)
        newv = [v for u in sorted(verts) for v in verts[u]]
        if newv:
            gp.add_features("vc_vertices", newv)
            rep.bump("vc_vertices", "gravados", len(newv))
        gp._touch("vc_vertices")
        n_total = {t: gp.count(t) for t in ALL_TABLES}
        for t in ALL_TABLES:
            rep.bump(t, "total no arquivo", 0)
            rep.tables[t]["total no arquivo"] = n_total[t]
        srs = gp.get_meta("default_srs_id", "-1")
        rep.note("CRS do arquivo: EPSG %s; coordenadas gravadas como estao no desenho (nenhuma reprojecao foi feita)" % srs
                 if srs != "-1" else "CRS indefinido no arquivo; coordenadas gravadas como estao (defina o EPSG ao criar: GPKG NEW arq EPSG)")
        gp.set_meta("cad_layers", _js(layers_meta(model)))
        from core import gpkg_blocks
        gp.set_meta("blocks", gpkg_blocks.dumps_blocks(model))
        gp.set_meta("last_export", _now())
        gp.set_meta("bridge_version", "1")
        gp.set_meta("last_export_report", rep.text()[:4000])
    return rep


# ------------------------------------------------------------------ importar
def _num(x, default=0.0):
    try:
        v = float(x)
        return v if math.isfinite(v) else default
    except (TypeError, ValueError):
        return default


def _props(raw, rep, where):
    if not raw:
        return {}
    try:
        d = json.loads(raw)
        return d if isinstance(d, dict) else {}
    except (ValueError, TypeError):
        rep.warn("%s: props ilegivel (JSON invalido); usando so a geometria" % where)
        return {}


def _spec(table, f, rep):
    p, g = f["props"], f["geom"]
    uid = str(p.get("uid") or "")
    where = "%s fid %s" % (table, f["fid"])
    if g is None:
        rep.warn("%s: sem geometria; ignorada" % where)
        rep.skip("sem geometria")
        return None
    extra = _props(p.get("props"), rep, where)
    base = {"table": table, "fid": f["fid"], "uid": uid,
            "layer": str(p.get("layer_cad") or "0").strip().upper().replace(" ", "_") or "0",     # mesma normalizacao do add_layer
            "origin": str(p.get("origin") or ""), "created": str(p.get("created") or ""), "radius": 0.0, "closed": False,
            "text": "", "height": 0.0, "rotation": 0.0, "survey": None}
    coords = g["coordinates"]
    if table == "vc_parcelas":
        ring = [(c[0], c[1]) for c in coords[0]]
        pts = ring[:-1] if len(ring) > 1 and ring[0] == ring[-1] else ring
        if len(pts) < 3:
            rep.warn("%s: contorno com menos de 3 vertices; ignorada" % where)
            rep.skip("parcela invalida")
            return None
        if len(coords) > 1:
            rep.warn("%s: furos (aneis internos) ignorados; VitaCAD nao tem poligono com furo" % where)
        base.update(kind="polyline", points=pts, closed=True)
        return base
    if table == "vc_limites":
        pts = [(c[0], c[1]) for c in coords]
        kind = str(p.get("kind") or "polyline")
        if kind == "arc":
            q = extra.get("p")
            if extra.get("src") == "arc" and isinstance(q, list) and len(q) == 3 and all(isinstance(a, list) and len(a) == 2 for a in q):
                base.update(kind="arc", points=[(float(a[0]), float(a[1])) for a in q])
                return base
            rep.warn("%s: arco sem pontos originais em props; importado como polilinha" % where)
        if kind == "circle":
            c, r = extra.get("c"), _num(extra.get("r"))
            if extra.get("src") == "circle" and isinstance(c, list) and len(c) == 2 and r > 0:
                base.update(kind="circle", points=[(float(c[0]), float(c[1]))], radius=r)
                return base
            rep.warn("%s: circulo sem centro/raio em props; importado como polilinha fechada" % where)
            base.update(kind="polyline", points=pts[:-1] if len(pts) > 2 and pts[0] == pts[-1] else pts, closed=True)
            return base
        if kind == "line" and len(pts) == 2:
            base.update(kind="line", points=pts)
            return base
        closed = bool(extra.get("closed", False)) and len(pts) > 3
        base.update(kind="polyline", points=pts[:-1] if closed and pts[0] == pts[-1] else pts, closed=closed)
        return base
    if table == "vc_textos":
        base.update(kind="text", points=[(coords[0], coords[1])], text=str(p.get("texto") or ""),
                    height=_num(p.get("altura"), 5.0) or 5.0, rotation=_num(p.get("rotacao")))
        return base
    # vc_pontos
    if str(p.get("kind") or "") == "insert":
        from core import gpkg_blocks
        return gpkg_blocks.insert_spec(base, coords, extra, rep, where)
    z = _num(extra.get("z"))
    base.update(kind="survey_point", points=[(coords[0], coords[1])],
                survey={"name": str(extra.get("name") or "").strip(), "z": z, "code": str(extra.get("code") or ""),
                        "desc": str(extra.get("desc") or ""), "cogo": _d3.spec_extra(extra)})
    return base


def read_specs(gp, rep):
    specs = []
    from core import gpkg_blocks
    defs = gpkg_blocks.loads_blocks(gp.get_meta("blocks"), rep)
    have = {ly["table"] for ly in gp.layers()}
    for t in ("vc_parcelas", "vc_limites", "vc_textos", "vc_pontos"):
        if t not in have:
            rep.warn("camada %s ausente no arquivo" % t)
            continue
        for f in gp.iter_features(t):
            s = _spec(t, f, rep)
            if s is not None:
                if s["kind"] == "insert":
                    s["block_defs"] = defs
                specs.append(s)
    if "vc_vertices" in have:
        n = gp.count("vc_vertices")
        if n:
            rep.note("%d vertice(s) de vc_vertices ignorados (derivam dos contornos de vc_parcelas)" % n)
    for ly in gp.layers():
        if ly["table"] not in ALL_TABLES:
            rep.skip("camada %s (%d feicoes) fora do padrao VitaCAD" % (ly["table"], ly["count"]))
            rep.note("importacao de camadas genericas (QGIS/outros) fica para a etapa 1E")
    return specs


def _same(e, s):
    if e.kind != s["kind"] or bool(e.closed) != bool(s["closed"]) or len(e.points) != len(s["points"]):
        return False
    for a, b in zip(e.points, s["points"]):
        if abs(a[0] - b[0]) > EPS or abs(a[1] - b[1]) > EPS:
            return False
    if s["kind"] == "circle" and abs(e.radius - s["radius"]) > EPS:
        return False
    if s["kind"] == "text" and (e.text != s["text"] or abs(e.height - s["height"]) > EPS or abs(e.rotation - s["rotation"]) > EPS):
        return False
    if s["kind"] == "insert":
        from core import gpkg_blocks
        if not gpkg_blocks.same_insert(e, s):
            return False
    return e.layer == s["layer"]


def plan_import(model, gp, mode="merge"):
    """Plano sem alterar nada: (itens, Report). acao: new | update | replace | unchanged."""
    rep = Report()
    specs = read_specs(gp, rep)
    from core import gpkg_blocks
    specs = gpkg_blocks.filter_resolvable(model, specs, rep)
    uid_index = {getattr(e, "uid", None): eid for eid, e in model.entities.items() if getattr(e, "uid", None)}
    sp_by_uid = {}
    for name, sp in _survey(model).items():
        first = model.entities.get(sp.ids[0]) if getattr(sp, "ids", None) else None
        if first is not None and getattr(first, "uid", None):
            sp_by_uid[first.uid] = name
    items, seen = [], set()
    for s in specs:
        uid = s["uid"]
        if mode == "merge":
            if not uid:
                rep.warn("%s fid %s: sem uid; importada como nova" % (s["table"], s["fid"]))
            elif uid in seen:
                rep.warn("%s fid %s: uid repetido no arquivo; importada como nova (uid novo)" % (s["table"], s["fid"]))
                s["uid"] = uid = ""
            seen.add(uid)
        item = {"spec": s, "action": "new", "eid": None, "name": None}
        if mode == "merge" and uid:
            if s["kind"] == "survey_point":
                name = sp_by_uid.get(uid)
                if name is not None:
                    sp = _survey(model)[name]
                    sv = s["survey"]
                    same = (abs(sp.x - s["points"][0][0]) < EPS and abs(sp.y - s["points"][0][1]) < EPS and abs(sp.z - sv["z"]) < EPS
                            and sp.code == sv["code"] and sp.desc == sv["desc"] and (not sv["name"] or sv["name"] == name) and _d3.same_extra(sp, sv))
                    item.update(action="unchanged" if same else "replace", name=name)
            elif uid in uid_index:
                e = model.entities[uid_index[uid]]
                item["eid"] = e.id
                item["action"] = "replace" if e.kind != s["kind"] else ("unchanged" if _same(e, s) else "update")
        rep.bump(s["table"], {"new": "novas", "update": "atualizadas", "replace": "substituidas", "unchanged": "iguais"}[item["action"]])
        items.append(item)
    return items, rep


def _ensure_layer(model, name, meta_layers):
    lays = getattr(model, "layers", None)
    if not hasattr(model, "add_layer") or not isinstance(lays, dict):
        return
    key = str(name).strip().upper().replace(" ", "_") or "0"
    if key in lays:
        return
    m = next((x for x in meta_layers if x.get("name") == name or str(x.get("name", "")).upper() == key), None) or {}
    model.add_layer(name, m.get("color", "#FFFFFF"), m.get("linetype", "CONTINUOUS"), m.get("lineweight", 0.25))


def _create(model, s):
    k = s["kind"]
    if k == "line":
        return model.line(s["points"][0], s["points"][1])
    if k == "polyline":
        return model.polyline(s["points"], closed=s["closed"])
    if k == "arc":
        return model.arc(*s["points"])
    if k == "circle":
        return model.circle(s["points"][0], s["radius"])
    if k == "insert":
        from core import gpkg_blocks
        return gpkg_blocks.create_insert(model, s)
    return model.text(s["points"][0], s["text"], s["height"], s["rotation"])


def _stamp(e, uid, origin, created, used):
    import uuid as _u
    if uid and uid not in used:
        e.uid = uid
        e.origin = origin or "gpkg"
        e.created = created or _now()
    elif not getattr(e, "uid", None):
        e.uid = str(_u.uuid4())
        e.origin = origin or "gpkg"
        e.created = created or _now()
    used.add(e.uid)


def apply_import(model, items, mode="merge", cad_layers=None):
    """Aplica o plano. Retorna dict(created, updated, removed) com ids de entidade (para redesenhar) e o Report."""
    rep = Report()
    cad_layers = cad_layers or []
    created, updated, removed = [], [], []
    used = {getattr(e, "uid", None) for e in model.entities.values()}
    used.discard(None)
    for it in items:
        s, act = it["spec"], it["action"]
        if act == "unchanged":
            rep.bump(s["table"], "iguais")
            continue
        _ensure_layer(model, s["layer"], cad_layers)
        if s["kind"] == "survey_point":
            if not hasattr(model, "add_survey_point"):
                rep.skip("ponto topografico (modelo sem pontos)")
                continue
            sv = s["survey"]
            name = it["name"] or sv["name"]
            old_ids = []
            if act == "replace" and it["name"]:
                old_ids = list(model.survey_points[it["name"]].ids)
                model.remove_survey_point(it["name"])
                removed += old_ids
            elif not name or name in model.survey_points:
                if name:
                    rep.warn("ponto %s ja existe no desenho com outro uid; recebeu novo nome" % name)
                name = model.next_point_name()
            before = set(model.entities)
            model.add_survey_point(name, s["points"][0][0], s["points"][0][1], sv["z"], sv["code"], sv["desc"])
            _d3.apply_extra(model, name, sv)
            sp = model.survey_points[name]
            created += sorted(set(model.entities) - before)
            first = model.entities.get(sp.ids[0]) if sp.ids else None
            if first is not None:
                if mode == "merge" and s["uid"] and (s["uid"] not in used or act == "replace"):
                    first.uid, first.origin, first.created = s["uid"], s["origin"] or "gpkg", s["created"] or _now()
                used.add(first.uid)
            rep.bump(s["table"], "novas" if act == "new" else "substituidas")
            continue
        if act == "update":
            e = model.entities[it["eid"]]
            e.points = [(float(x), float(y)) for x, y in s["points"]]
            e.closed = bool(s["closed"])
            e.layer = s["layer"]
            if s["kind"] == "circle":
                e.radius = s["radius"]
            if s["kind"] == "text":
                e.text, e.height, e.rotation = s["text"], s["height"], s["rotation"]
            if s["kind"] == "insert":
                from core import gpkg_blocks
                gpkg_blocks.ensure_block(model, s)
                e.block_name, e.scale, e.rotation = s["block"], s["scale"], s["rotation"]
            updated.append(e.id)
            rep.bump(s["table"], "atualizadas")
            continue
        if act == "replace":
            old = model.entities[it["eid"]]
            old_uid = getattr(old, "uid", None)
            model.erase([it["eid"]])
            removed.append(it["eid"])
            used.discard(old_uid)
        eid = _create(model, s)
        e = model.entities[eid]
        e.layer = s["layer"]
        _stamp(e, s["uid"] if mode == "merge" else "", s["origin"], s["created"], used)
        created.append(eid)
        rep.bump(s["table"], "novas" if act == "new" else "substituidas")
    return {"created": created, "updated": updated, "removed": removed, "report": rep}
