"""CogoPoints D3: campos extras (numero, cota ortometrica, atributos) na ponte GeoPackage (vc_pontos.props)
e leitura de POINT/XDATA no importador DXF R2000."""
from __future__ import annotations
import sys
import traceback

EPS = 1e-6


def _plain(v):
    return v if isinstance(v, (str, int, float, bool)) or v is None else str(v)


def sync(model):
    """Sincroniza a visao survey_points com as entidades 'point' antes de exportar (sem falhar a exportacao)."""
    try:
        from core import cogo as C
        C.ensure(model)
    except Exception:
        sys.stderr.write(traceback.format_exc())


def point_props(sp):
    """props JSON de um ponto topografico; so acrescenta campos quando o ponto e um CogoPoint."""
    out = {"name": sp.name, "z": float(sp.z), "code": sp.code, "desc": sp.desc}
    if not getattr(sp, "cogo", False):
        return out
    n = getattr(sp, "number", None)
    if n:
        out["number"] = int(n)
    zo = getattr(sp, "z_ortho", None)
    if zo is not None:
        out["z_ortho"] = float(zo)
    at = {str(k): _plain(v) for k, v in (getattr(sp, "attrs", None) or {}).items()}
    if at:
        out["attrs"] = at
    return out


def spec_extra(extra):
    """Campos CogoPoints lidos do props JSON importado (dicionario vazio se o arquivo nao os tem)."""
    out = {}
    try:
        if extra.get("number") is not None:
            out["number"] = int(extra["number"])
        if extra.get("z_ortho") is not None:
            out["z_ortho"] = float(extra["z_ortho"])
    except (TypeError, ValueError):
        pass
    at = extra.get("attrs")
    if isinstance(at, dict) and at:
        out["attrs"] = {str(k): v for k, v in at.items()}
    return out


def same_extra(sp, sv):
    ex = (sv or {}).get("cogo") or {}
    if not ex:
        return True
    zo = getattr(sp, "z_ortho", None)
    if ("z_ortho" in ex) != (zo is not None) or (zo is not None and abs(float(zo) - ex["z_ortho"]) > EPS):
        return False
    cur = {str(k): _plain(v) for k, v in (getattr(sp, "attrs", None) or {}).items()}
    return cur == (ex.get("attrs") or {})


def apply_extra(model, name, sv):
    """Depois de add_survey_point: restaura numero, cota ortometrica e atributos no CogoPoint criado."""
    ex = (sv or {}).get("cogo") or {}
    if not ex:
        return False
    from core import cogo as C
    rec = C.sp_dict(model).get(name)
    if rec is None or not getattr(rec, "ids", None):
        return False
    e = model.entities.get(rec.ids[0])
    if e is None or not C.is_point(e):
        return False
    C.ensure(model)
    cp = e.cp
    if "z_ortho" in ex:
        cp["z_ortho"] = ex["z_ortho"]
    if ex.get("attrs"):
        cp["attrs"].update(ex["attrs"])
    n = ex.get("number")
    if n and n > 0 and all(int((getattr(o, "cp", None) or {}).get("number") or 0) != n for o in C.point_entities(model) if o is not e):
        cp["number"] = n
    C.ensure(model)
    return True


def patch_dxf2000(module=None):
    """O importador R2000 (core.dxf2000.loads) ignorava POINT; reaproveita o leitor de POINT/XDATA do CogoPoints."""
    M = module
    if M is None:
        try:
            from core import dxf2000 as M
        except Exception:
            sys.stderr.write(traceback.format_exc())
            return False
    ol = getattr(M, "loads", None)
    if ol is None:
        return False
    if getattr(ol, "_vc_cogo", False):
        return True

    def loads(text, model, *a, _o=ol, **k):
        stats = _o(text, model, *a, **k)
        try:
            from core import cogo as C
            pts = C.parse_dxf_points(text) if isinstance(text, str) else []
            if pts:
                n = C.apply_dxf_points(model, pts)
                if isinstance(stats, dict):
                    stats["imported"] = stats.get("imported", 0) + n
                    stats["skipped"] = max(0, int(stats.get("skipped", 0)) - n)
                    stats["cogo_points"] = n
        except Exception:
            sys.stderr.write(traceback.format_exc())
        return stats
    loads._vc_cogo = True
    M.loads = loads
    return True
