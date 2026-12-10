"""VitaCAD - dxf_hatch_read: reabrir HATCH de DXF R2000/nativo.

Causas medidas no codigo do projeto:
  - core.dxfread (Abrir DXF, Ctrl+O) nao tem ramo para HATCH: o HATCH cai em "Ignoradas por tipo".
  - core.dxf2000.loads (Importar R2000) le HATCH, mas junta TODOS os grupos 10/20 da entidade (ponto de elevacao 0,0 e ponto-semente
    entram como vertices): o contorno volta deformado.
  - DXF R12 nao tem HATCH: o preenchimento solido nao e gravado (so o contorno). Nao ha o que reabrir.
Este modulo: (1) extrai os HATCH do texto e os cria no modelo depois de dxfread.apply; (2) limpa o HATCH antes de dxf2000.loads.
Importa o contorno externo (arestas retas, arcos, elipses e polilinha). Ilhas, splines e bulge nao sao importados (contados).
Tudo com fallback: em qualquer falha o comportamento original e mantido.
"""
import math
import sys
import traceback


def _norm(s):
    return str(s).replace("_", "").lower()


def _find(obj, name):
    for n in dir(obj):
        if _norm(n) == name:
            return n
    return None


def _pairs(text):
    L = text.replace("\r\n", "\n").split("\n")
    out = []
    for i in range(0, len(L) - 1, 2):
        out.append((L[i].strip(), L[i + 1].strip()))
    return out


def _f(x, d=0.0):
    try:
        return float(x.replace(",", "."))
    except (ValueError, AttributeError):
        return d


def _entities(ps):
    ents, sec, cur = [], None, None
    i = 0
    while i < len(ps):
        c, v = ps[i]
        if c == "0" and v == "SECTION" and i + 1 < len(ps):
            sec = ps[i + 1][1]
            i += 2
            cur = None
            continue
        if c == "0" and v == "ENDSEC":
            sec, cur = None, None
        elif sec in ("ENTITIES", "BLOCKS") and c == "0":
            cur = [(c, v)]
            ents.append((sec, cur))
        elif cur is not None:
            cur.append((c, v))
        i += 1
    return ents


def _arc_points(cx, cy, r, a0, a1, ccw, n=24):
    a0, a1 = math.radians(a0), math.radians(a1)
    if ccw:
        while a1 <= a0:
            a1 += 2 * math.pi
    else:
        while a1 >= a0:
            a1 -= 2 * math.pi
    return [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n)]


def _ellipse_points(cx, cy, mx, my, ratio, a0, a1, ccw, n=24):
    nx, ny = -my * ratio, mx * ratio
    t0, t1 = math.radians(a0), math.radians(a1)
    if ccw:
        while t1 <= t0:
            t1 += 2 * math.pi
    else:
        while t1 >= t0:
            t1 -= 2 * math.pi
    return [(cx + mx * math.cos(t0 + (t1 - t0) * k / n) + nx * math.sin(t0 + (t1 - t0) * k / n),
             cy + my * math.cos(t0 + (t1 - t0) * k / n) + ny * math.sin(t0 + (t1 - t0) * k / n)) for k in range(n)]


def parse_hatch(ent):
    """ent: lista de (codigo, valor). Devolve dict ou None quando nao der para ler o contorno."""
    g = ent
    layer = next((v for c, v in g if c == "8"), "0")
    name = next((v for c, v in g if c == "2"), "SOLID")
    solid = next((v for c, v in g if c == "70"), "1") == "1"
    i = 0
    while i < len(g) and g[i][0] != "91":
        i += 1
    if i >= len(g):
        return None
    npaths = int(_f(g[i][1]))
    i += 1
    rings, flags, warn = [], [], []
    for _ in range(npaths):
        if i >= len(g) or g[i][0] != "92":
            return None
        flag = int(_f(g[i][1]))
        i += 1
        pts = []
        if flag & 2:
            if not (i + 2 < len(g) and g[i][0] == "72"):
                return None
            hasb, nv = int(_f(g[i][1])), int(_f(g[i + 2][1]))
            i += 3
            for _k in range(nv):
                x = _f(g[i][1]) if g[i][0] == "10" else 0.0
                y = _f(g[i + 1][1]) if g[i + 1][0] == "20" else 0.0
                i += 2
                if hasb and i < len(g) and g[i][0] == "42":
                    if abs(_f(g[i][1])) > 1e-9:
                        warn.append("bulge")
                    i += 1
                pts.append((x, y))
        else:
            if i >= len(g) or g[i][0] != "93":
                return None
            ne = int(_f(g[i][1]))
            i += 1
            for _k in range(ne):
                if i >= len(g) or g[i][0] != "72":
                    return None
                t = int(_f(g[i][1]))
                i += 1
                vals = {}
                while i < len(g) and g[i][0] not in ("72", "97", "92", "75", "76", "98"):
                    vals.setdefault(g[i][0], g[i][1])
                    i += 1
                if t == 1:
                    pts.append((_f(vals.get("10")), _f(vals.get("20"))))
                elif t == 2:
                    pts += _arc_points(_f(vals.get("10")), _f(vals.get("20")), _f(vals.get("40")), _f(vals.get("50")), _f(vals.get("51")), vals.get("73", "1") != "0")
                elif t == 3:
                    pts += _ellipse_points(_f(vals.get("10")), _f(vals.get("20")), _f(vals.get("11")), _f(vals.get("21")), _f(vals.get("40"), 1.0),
                                           _f(vals.get("50")), _f(vals.get("51"), 360.0), vals.get("73", "1") != "0")
                else:
                    return None
        if i < len(g) and g[i][0] == "97":
            n97 = int(_f(g[i][1]))
            i += 1
            for _k in range(n97):
                if i < len(g) and g[i][0] == "330":
                    i += 1
        if len(pts) >= 3:
            rings.append(pts)
            flags.append(flag)
    if not rings:
        return None
    rest = g[i:]
    angle = next((_f(v) for c, v in rest if c == "52"), 0.0)
    scale = next((_f(v, 1.0) for c, v in rest if c == "41"), 1.0)
    return {"layer": layer, "name": name, "solid": solid, "rings": rings, "angle": angle, "scale": scale, "warn": warn}


def parse_hatches(text):
    out = []
    for sec, ent in _entities(_pairs(text)):
        if sec == "ENTITIES" and ent[0][1] == "HATCH":
            try:
                h = parse_hatch(ent)
            except Exception:
                h = None
            if h:
                out.append(h)
    return out


def sanitize_for_loads(text):
    """Deixa em cada HATCH so o que core.dxf2000.loads precisa: camada (8), padrao (2), solido (70) e os vertices do 1o contorno (10/20)."""
    try:
        nl = "\r\n" if "\r\n" in text else "\n"
        ps = _pairs(text)
        if not any(c == "0" and v == "HATCH" for c, v in ps):
            return text
        out, i, changed = [], 0, False
        while i < len(ps):
            if ps[i] == ("0", "HATCH"):
                j = i + 1
                while j < len(ps) and ps[j][0] != "0":
                    j += 1
                ent = ps[i:j]
                h = parse_hatch(ent)
                if h:
                    out += [("0", "HATCH"), ("8", h["layer"]), ("2", h["name"]), ("70", "1" if h["solid"] else "0")]
                    for x, y in h["rings"][0]:
                        out += [("10", repr(x)), ("20", repr(y))]
                    changed = True
                else:
                    out += ent
                i = j
            else:
                out.append(ps[i])
                i += 1
        if not changed:
            return text
        tail = text.endswith("\n")
        return nl.join(x for p in out for x in p) + (nl if tail else "")
    except Exception:
        return text


def _ensure_layer(model, drawing, dxfread, name):
    if name in getattr(model, "layers", ()):
        return
    addl = _find(model, "addlayer")
    if addl is None:
        return
    info = (getattr(drawing, "layers", {}) or {}).get(name, {}) or {}
    color, lt = "FFFFFF", "CONTINUOUS"
    try:
        a2h = getattr(dxfread, _find(dxfread, "acitohex") or "", None)
        if a2h:
            color = a2h(info.get("aci", 7) or 7)
        lt = info.get("linetype", "CONTINUOUS") or "CONTINUOUS"
    except Exception:
        pass
    try:
        getattr(model, addl)(name, color, lt, 0.25)
    except TypeError:
        getattr(model, addl)(name)


def create_hatch(model, h, drawing=None, dxfread=None):
    _ensure_layer(model, drawing, dxfread, h["layer"])
    prev = getattr(model, "currentlayer", 0)
    try:
        model.currentlayer = h["layer"] if h["layer"] in getattr(model, "layers", ()) else prev
        ring = [tuple(p) for p in h["rings"][0]]
        eid = None
        pat = h["name"].upper()
        addph = _find(model, "addpatternhatch")
        if not h["solid"] and addph:
            try:
                from model import hatchpatterns as HP
                if pat in HP.PATTERNS:
                    eid = getattr(model, addph)([ring], pat, h["scale"] if h["scale"] > 0 else 1.0, h["angle"])
            except Exception:
                eid = None
        if eid is None:
            if h["solid"]:
                eid = model.hatch(ring, "SOLID", 45.0, 5.0)
            else:
                eid = model.hatch(ring, "LINES", h["angle"], max(0.1, h["scale"]) if h["scale"] > 0 else 5.0)
        e = getattr(model, "entities", {}).get(eid)
        if e is not None and h["layer"] in getattr(model, "layers", ()):
            e.layer = h["layer"]
        return eid
    finally:
        model.currentlayer = prev


def _wrap_parse(orig):
    def parse(text, *a, **k):
        d = orig(text, *a, **k)
        try:
            d.vc_hatches = parse_hatches(text)
        except Exception:
            d.vc_hatches = []
        return d
    parse._hatchread = True
    parse.__wrapped__ = orig
    return parse


def _wrap_apply(orig, dxfread):
    def apply(drawing, model, *a, **k):
        res = orig(drawing, model, *a, **k)
        try:
            hs = getattr(drawing, "vc_hatches", None) or []
            made, isl, warn = 0, 0, 0
            for h in hs:
                try:
                    if create_hatch(model, h, drawing, dxfread) is not None:
                        made += 1
                        isl += len(h["rings"]) - 1
                        warn += 1 if h["warn"] else 0
                except Exception:
                    traceback.print_exc(file=sys.stderr)
            if made and isinstance(res, dict):
                kinds = dict(res.get("kinds") or {})
                if "HATCH" in kinds:
                    kinds["HATCH"] -= made
                    if kinds["HATCH"] <= 0:
                        del kinds["HATCH"]
                res["kinds"] = kinds
                res["imported"] = res.get("imported", 0) + made
                res["skipped"] = max(0, res.get("skipped", 0) - made)
                res["hatches"] = made
                if isl:
                    res["hatch_islands_ignored"] = isl
        except Exception:
            traceback.print_exc(file=sys.stderr)
        return res
    apply._hatchread = True
    apply.__wrapped__ = orig
    return apply


def _wrap_loads(orig):
    def loads(text, *a, **k):
        return orig(sanitize_for_loads(text) if isinstance(text, str) else text, *a, **k)
    loads._hatchread = True
    loads.__wrapped__ = orig
    return loads


def install(verbose=True):
    import importlib
    done = []
    for mn in ("core.dxfread", "core.dxf_read"):
        mod = sys.modules.get(mn)
        if mod is None:
            try:
                mod = importlib.import_module(mn)
            except Exception:
                continue
        pn, an = _find(mod, "parse"), _find(mod, "apply")
        if pn and not getattr(getattr(mod, pn), "_hatchread", False):
            setattr(mod, pn, _wrap_parse(getattr(mod, pn)))
            done.append(mn + "." + pn)
        if an and not getattr(getattr(mod, an), "_hatchread", False):
            setattr(mod, an, _wrap_apply(getattr(mod, an), mod))
            done.append(mn + "." + an)
    for mn in ("core.dxf2000", "core.dxf_2000"):
        mod = sys.modules.get(mn)
        if mod is None:
            try:
                mod = importlib.import_module(mn)
            except Exception:
                continue
        ln = _find(mod, "loads")
        if ln and not getattr(getattr(mod, ln), "_hatchread", False):
            setattr(mod, ln, _wrap_loads(getattr(mod, ln)))
            done.append(mn + "." + ln)
    if verbose:
        print("VitaCAD HATCH (leitura) ativo em:", ", ".join(done) if done else "NENHUM leitor encontrado")
    return done
