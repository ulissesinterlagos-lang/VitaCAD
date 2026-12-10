# -*- coding: utf-8 -*-
"""VitaCAD - CogoPoints (D1): ponto como entidade nativa (kind 'point') ao estilo Civil 3D. Logica pura; o Qt entra por injecao (qt=).

Modelo de dados: a ENTIDADE e a fonte da verdade. e.points[0] = (X, Y); e.cp = {number, name, z, z_ortho, code, desc, attrs}.
model.survey_points (API antiga: TIN, curvas, QUADRO, exportacoes) passa a ser uma VISAO mantida por ensure(): cada ponto vira um
SurveyPoint(name, x, y, z, code, desc, ids=[id da entidade]) com os extras number, attrs, z_ortho e cogo=True. Pontos antigos (cruz + textos)
continuam como estao. Marcador e rotulos sao desenhados pelo adaptador em pixels de tela (estilo em model.point_style).
Os nomes de atributo sao resolvidos tolerando '_' (o mapa do projeto vem sem sublinhados).
"""
from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field

APPID = "VITACAD_COGO"
LAYER_DEFAULT = "TOPOPONTOS"
MARKERS = ("cruz", "x", "ponto", "circulo", "quadrado", "cruzcirculo")
FIELDS = ("numero", "nome", "cota", "desc", "cod")
DEFAULT_STYLE = {"marker": "cruz", "size": 10.0, "labels": "auto", "fields": ["nome", "cota"], "auto_limit": 100, "text": 11}


def norm(n):
    return str(n).replace("_", "").lower()


def find_attr(obj, *targets):
    names = dir(obj)
    for t in targets:
        for n in names:
            if norm(n) == t:
                return n
    return None


def call(obj, *targets):
    n = find_attr(obj, *targets)
    f = getattr(obj, n, None) if n else None
    return f if callable(f) else None


@dataclass
class _SP:
    name: str
    x: float
    y: float
    z: float = 0.0
    code: str = ""
    desc: str = ""
    ids: list = field(default_factory=list)


def _real_sp_class(model=None):
    """Acha a classe SurveyPoint real (os modulos tem '_' no nome: model/cad_model_topo.py)."""
    import importlib
    import sys
    if model is not None:
        for rec in sp_dict(model).values():
            if not getattr(rec, "cogo", False):
                return type(rec)
    for mod in ("model.cad_model_topo", "model.cadmodeltopo"):
        try:
            return importlib.import_module(mod).SurveyPoint
        except Exception:                                       # noqa: BLE001
            pass
    for key, m in list(sys.modules.items()):
        if norm(key).endswith("cadmodeltopo") and hasattr(m, "SurveyPoint"):
            return m.SurveyPoint
    raise ImportError("SurveyPoint")


def sp_class(model=None):
    try:
        return _real_sp_class(model)
    except Exception:                                           # noqa: BLE001
        return _SP


def sp_dict(model):
    n = find_attr(model, "surveypoints") or "survey_points"
    d = getattr(model, n, None)
    if d is None:
        d = {}
        setattr(model, n, d)
    return d


def is_point(e):
    return getattr(e, "kind", None) == "point"


def new_cp(**kw):
    cp = {"number": 0, "name": "", "z": 0.0, "z_ortho": None, "code": "", "desc": "", "attrs": {}}
    cp.update(kw)
    return cp


def point_entities(model):
    return sorted((e for e in model.entities.values() if is_point(e)), key=lambda e: e.id)


def next_number(model):
    return 1 + max([int((getattr(e, "cp", None) or {}).get("number") or 0) for e in point_entities(model)] or [0])


def _free_name(used, base):
    i = 1
    while "%s%d" % (base, i) in used:
        i += 1
    return "%s%d" % (base, i)


def ensure(model, sp_cls=None):
    """Mantem entidades de ponto e a visao survey_points coerentes. Devolve o numero de ajustes feitos."""
    sp, fixes, used, nums = sp_dict(model), 0, set(), set()
    cls = sp_cls or sp_class()
    pts = point_entities(model)
    for e in pts:
        cp = getattr(e, "cp", None)
        if not isinstance(cp, dict):
            cp = e.cp = new_cp()
            fixes += 1
        for k, v in new_cp().items():
            cp.setdefault(k, v)
        if not isinstance(cp["attrs"], dict):
            cp["attrs"] = {}
        name = str(cp["name"] or "").strip()
        if not name or name in used:
            name = _free_name(used, "P")
            fixes += 1
        cp["name"] = name
        used.add(name)
        n = int(cp["number"] or 0)
        if n <= 0 or n in nums:
            n = 1 + max(nums | {max([int((getattr(x, "cp", None) or {}).get("number") or 0) for x in pts] or [0])})
            fixes += 1
        cp["number"] = n
        nums.add(n)
    live = {e.id for e in pts}
    for name in list(sp):
        rec = sp[name]
        if getattr(rec, "cogo", False) and (name not in used or not set(getattr(rec, "ids", [])) <= live):
            del sp[name]
            fixes += 1
    for e in pts:
        cp = e.cp
        rec = sp.get(cp["name"])
        if rec is None or not getattr(rec, "cogo", False):
            rec = cls(cp["name"], float(e.points[0][0]), float(e.points[0][1]), float(cp["z"]), str(cp["code"]), str(cp["desc"]), [e.id])
            rec.cogo = True
            sp[cp["name"]] = rec
            fixes += 1
        rec.x, rec.y, rec.z = float(e.points[0][0]), float(e.points[0][1]), float(cp["z"])
        rec.code, rec.desc, rec.ids = str(cp["code"]), str(cp["desc"]), [e.id]
        rec.number, rec.attrs, rec.z_ortho = cp["number"], cp["attrs"], cp["z_ortho"]
    return fixes


def resolve_layer(model, name):
    """Acha a camada ignorando '_' e caixa (TOPOPONTOS -> TOPO_PONTOS); se nao existir, cria (ambar para a de pontos)."""
    layers = getattr(model, "layers", None)
    if layers is None:
        return None
    name = str(name or "")
    if name in layers:
        return name
    n = norm(name)
    for k in layers:
        if norm(k) == n:
            return k
    if not name:
        return None
    add = call(model, "addlayer")
    if add is None:
        return None
    topo = n == "topopontos"
    key = "TOPO_PONTOS" if topo else name.upper()
    try:
        add(key, "#FFB020" if topo else "#FFFFFF", "CONTINUOUS", 0.25)
    except Exception:                                           # noqa: BLE001
        return None
    return key if key in layers else None


def create(model, name, x, y, z=0.0, code="", desc="", layer=LAYER_DEFAULT, sp_cls=None):
    """Cria um CogoPoint nativo. Substitui o ponto de mesmo nome. Devolve o nome."""
    ensure(model, sp_cls)
    sp = sp_dict(model)
    name = str(name).strip()
    if not name:
        used = {str(getattr(e, "cp", {}).get("name")) for e in point_entities(model)} | set(sp)
        name = _free_name(used, "P")
    if name in sp:
        remove(model, name)
    cl = find_attr(model, "currentlayer") or "current_layer"
    prev = getattr(model, cl, None)
    layer = resolve_layer(model, layer)
    if layer:
        setattr(model, cl, layer)
    try:
        adder = call(model, "add")
        if adder is None:
            raise AttributeError("modelo sem metodo add/_add (candidatos: %s)" % ", ".join(n for n in dir(model) if "add" in n.lower())[:200])
        eid = adder("point", [(float(x), float(y))])
    finally:
        if prev is not None:
            setattr(model, cl, prev)
    e = model.entities[eid]
    e.cp = new_cp(number=next_number(model), name=name, z=float(z), code=str(code), desc=str(desc))
    ensure(model, sp_cls)
    return name


def remove(model, name):
    sp = sp_dict(model)
    rec = sp.get(name)
    if rec is None:
        return False
    for i in getattr(rec, "ids", []):
        model.entities.pop(i, None)
    sp.pop(name, None)
    return True


def set_attrs(model, name, attrs=None, z_ortho=None, **fields):
    rec = sp_dict(model).get(name)
    if rec is None or not getattr(rec, "ids", None):
        return False
    e = model.entities.get(rec.ids[0])
    if e is None or not is_point(e):
        return False
    if attrs:
        e.cp["attrs"].update(attrs)
    if z_ortho is not None:
        e.cp["z_ortho"] = z_ortho
    for k, v in fields.items():
        if k in ("z", "code", "desc"):
            e.cp[k] = v
    ensure(model)
    return True


def style(model):
    st = getattr(model, "point_style", None)
    if not isinstance(st, dict):
        st = model.point_style = {}
    for k, v in DEFAULT_STYLE.items():
        st.setdefault(k, list(v) if isinstance(v, list) else v)
    return st


def parse_style(tokens):
    out = {}
    for t in tokens:
        if "=" not in t:
            raise ValueError("opcao desconhecida: %s" % t)
        k, v = t.lower().split("=", 1)
        if k == "marcador":
            v = v.replace("+", "").replace("-", "")
            if v not in MARKERS:
                raise ValueError("marcador invalido (%s)" % ", ".join(MARKERS))
            out["marker"] = v
        elif k == "tamanho":
            out["size"] = float(v)
            if not 2 <= out["size"] <= 60:
                raise ValueError("tamanho entre 2 e 60 px")
        elif k == "texto":
            out["text"] = int(v)
            if not 6 <= out["text"] <= 40:
                raise ValueError("texto entre 6 e 40 px")
        elif k == "rotulos":
            if v not in ("auto", "sim", "nao"):
                raise ValueError("rotulos = auto|sim|nao")
            out["labels"] = v
        elif k == "campos":
            f = [x for x in v.split(",") if x]
            if not f or any(x not in FIELDS for x in f):
                raise ValueError("campos validos: %s" % ",".join(FIELDS))
            out["fields"] = f
        elif k == "limite":
            out["auto_limit"] = int(v)
        else:
            raise ValueError("opcao desconhecida: %s" % k)
    return out


def marker_spec(kind, size):
    s = float(size) / 2.0
    if kind == "x":
        return [("M", -s, -s), ("L", s, s), ("M", -s, s), ("L", s, -s)], False
    if kind == "ponto":
        return [("E", -s / 2, -s / 2, s, s)], True
    if kind == "circulo":
        return [("E", -s, -s, 2 * s, 2 * s)], False
    if kind == "quadrado":
        return [("R", -s, -s, 2 * s, 2 * s)], False
    if kind == "cruzcirculo":
        return [("M", -s, 0.0), ("L", s, 0.0), ("M", 0.0, -s), ("L", 0.0, s), ("E", -s, -s, 2 * s, 2 * s)], False
    return [("M", -s, 0.0), ("L", s, 0.0), ("M", 0.0, -s), ("L", 0.0, s)], False


def label_lines(model, e, st):
    mode = st["labels"]
    if mode == "nao" or (mode == "auto" and len(point_entities(model)) > int(st["auto_limit"])):
        return []
    cp = getattr(e, "cp", None) or {}
    out = []
    for f in st["fields"]:
        if f == "numero":
            out.append(str(cp.get("number", "")))
        elif f == "nome":
            out.append(str(cp.get("name", "")))
        elif f == "cota":
            out.append("%.3f" % float(cp.get("z", 0.0)))
        elif f == "desc" and cp.get("desc"):
            out.append(str(cp["desc"]))
        elif f == "cod" and cp.get("code"):
            out.append(str(cp["code"]))
    return [x for x in out if x != ""]


def render_point(adapter, e, pen, color, qt):
    """Cria os itens de cena do ponto: marcador e rotulo com tamanho fixo em pixels. qt = fabrica de classes do Qt."""
    st = style(adapter.model)
    x, y = float(e.points[0][0]), float(e.points[0][1])
    ops, fill = marker_spec(st["marker"], st["size"])
    path = qt.Path()
    for op in ops:
        if op[0] == "M":
            path.moveTo(op[1], op[2])
        elif op[0] == "L":
            path.lineTo(op[1], op[2])
        elif op[0] == "E":
            path.addEllipse(*op[1:])
        else:
            path.addRect(*op[1:])
    item = adapter.scene.addPath(path, pen, qt.Brush(qt.Color(color))) if fill else adapter.scene.addPath(path, pen)
    item.setFlag(qt.IGNORE_FLAG, True)
    item.setPos(x, y)
    out = [item]
    lines = label_lines(adapter.model, e, st)
    if lines:
        font = qt.Font(adapter.font)
        font.setPixelSize(int(st["text"]))
        txt = adapter.scene.addSimpleText("\n".join(lines), font)
        txt.setBrush(qt.Brush(qt.Color(color)))
        txt.setFlag(qt.IGNORE_FLAG, True)
        txt.setPos(x, y)
        txt.setTransform(qt.Transform.fromTranslate(st["size"] / 2.0 + 3.0, -(int(st["text"]) * len(lines)) - 2.0))
        out.append(txt)
    return out


# ------------------------------------------------------------------ DXF (R12)
def _san(v):
    return str(v).replace("\r", " ").replace("\n", " ")[:200]


def dxf_records(model):
    nl, out = "\n", []
    # Obtém o estilo global do modelo
    model_st = style(model)
    for e in point_entities(model):
        cp = getattr(e, "cp", None) or new_cp()
        z = float(cp.get("z") or 0.0)
        rec = ["0", "POINT", "8", str(e.layer), "10", "%.6f" % e.points[0][0], "20", "%.6f" % e.points[0][1], "30", "%.6f" % z, "1001", APPID,
               "1000", "num=%s" % cp.get("number", 0), "1000", "name=%s" % _san(cp.get("name", "")), "1000", "code=%s" % _san(cp.get("code", "")),
               "1000", "desc=%s" % _san(cp.get("desc", ""))]
        if cp.get("z_ortho") is not None:
            rec += ["1000", "zortho=%r" % float(cp["z_ortho"])]
        for k, v in (cp.get("attrs") or {}).items():
            rec += ["1000", "a.%s=%s" % (_san(k), _san(v))]
        # Adiciona informações de estilo do ponto (se diferente do padrão)
        ps = getattr(e, "point_style", None)
        if ps:
            # Serializa apenas as diferenças do estilo global
            diff = {k: v for k, v in ps.items() if model_st.get(k) != v}
            if diff:
                import json
                rec += ["1000", "ps=%s" % _san(json.dumps(diff, separators=(",", ":")))]
        out.append(nl.join(rec) + nl)
    return "".join(out)


def dxf_inject(text, records):
    """Insere os registros POINT antes do ENDSEC da secao ENTITIES (o ultimo ENDSEC do arquivo)."""
    if not records:
        return text
    i = text.rfind("0\nENDSEC")
    if i < 0:
        i = text.rfind("0\r\nENDSEC")
    if i < 0:
        return text
    return text[:i] + records + text[i:]


def parse_dxf_points(text):
    lines = text.replace("\r\n", "\n").split("\n")
    pairs = []
    for i in range(0, len(lines) - 1, 2):
        try:
            pairs.append((int(lines[i].strip()), lines[i + 1].strip()))
        except ValueError:
            continue
    out, cur, in_ent = [], None, False
    sect, last0 = "", ""
    for code, val in pairs:
        if code == 2 and last0 == "SECTION":
            sect = val.upper()
        if code == 0:
            last0 = val
        if code == 0:
            if cur is not None:
                out.append(cur)
                cur = None
            if val == "POINT" and sect == "ENTITIES":
                cur = {"layer": "0", "x": 0.0, "y": 0.0, "z": 0.0, "xdata": []}
            continue
        if cur is None:
            continue
        try:
            if code == 8:
                cur["layer"] = val
            elif code == 10:
                cur["x"] = float(val)
            elif code == 20:
                cur["y"] = float(val)
            elif code == 30:
                cur["z"] = float(val)
            elif code == 1001:
                in_ent = val == APPID
            elif code == 1000 and in_ent:
                cur["xdata"].append(val)
        except ValueError:
            continue
    if cur is not None:
        out.append(cur)
    res = []
    for p in out:
        d = {"num": None, "name": "", "code": "", "desc": "", "zortho": None, "attrs": {}}
        for s in p["xdata"]:
            k, _, v = s.partition("=")
            if k == "num":
                d["num"] = int(v) if v.isdigit() else None
            elif k in ("name", "code", "desc"):
                d[k] = v
            elif k == "zortho":
                try:
                    d["zortho"] = float(v)
                except ValueError:
                    pass
            elif k.startswith("a."):
                d["attrs"][k[2:]] = _autotype(v)
        res.append({"layer": p["layer"], "x": p["x"], "y": p["y"], "z": p["z"], **d})
    return res


def _autotype(v):
    for f in (int, float):
        try:
            return f(v)
        except ValueError:
            pass
    return v


def apply_dxf_points(model, pts):
    """Cria os CogoPoints lidos de um DXF. Devolve quantos."""
    n = 0
    for p in pts:
        name = create(model, p["name"] or "", p["x"], p["y"], p["z"], p["code"], p["desc"])
        e = model.entities[sp_dict(model)[name].ids[0]]
        lay = resolve_layer(model, p["layer"] or LAYER_DEFAULT)
        if lay:
            e.layer = lay
        if p["num"] and p["num"] not in {int(getattr(x, "cp", {}).get("number") or 0) for x in point_entities(model) if x is not e}:
            e.cp["number"] = p["num"]
        e.cp["attrs"].update(p["attrs"])
        if p["zortho"] is not None:
            e.cp["z_ortho"] = p["zortho"]
        n += 1
    ensure(model)
    return n


def diag_lines(model):
    pts = point_entities(model)
    sp = sp_dict(model)
    legacy = [n for n, r in sp.items() if not getattr(r, "cogo", False)]
    miss = [e.id for e in pts if not isinstance(getattr(e, "cp", None), dict)]
    names = [str((getattr(e, "cp", None) or {}).get("name")) for e in pts]
    st = style(model)
    return ["CogoPoints: %d entidade(s) 'point', %d na visao survey_points (%d antigo(s) com cruz+texto)." % (len(pts), len(sp), len(legacy)),
            "sem dados cp: %d | nomes repetidos: %d" % (len(miss), len(names) - len(set(names))),
            "estilo: marcador=%s tamanho=%gpx rotulos=%s campos=%s texto=%dpx limite_auto=%d" % (st["marker"], st["size"], st["labels"], ",".join(st["fields"]), st["text"], st["auto_limit"])]
