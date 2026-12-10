"""VitaCAD - Paper Space: operacoes puras sobre layouts/viewports (sem Qt).

Convencoes (herdadas de model/paperspace.py): papel em mm, origem no canto INFERIOR esquerdo,
y para cima. Escala 1:N => 1 mm de papel = N / unit_mm unidades do desenho (unit_mm = mm por
unidade do desenho: m=1000, cm=10, mm=1). O layout guarda a unidade em lay.unit_mm.
"""
from __future__ import annotations

import copy
import json
import os

from model import paperspace as PSP

UNITS = {"m": 1000.0, "cm": 10.0, "mm": 1.0}
DEFAULT_UNIT_MM = 1000.0
SCALE_PRESETS = [1, 2, 5, 10, 20, 25, 50, 100, 125, 200, 250, 500, 750, 1000, 1250, 1500, 2000, 2500,
                 5000, 10000, 20000, 50000]
TB_HEIGHT = 55.0
SIDE_VERSION = 1


def unit_mm(lay) -> float:
    return float(getattr(lay, "unit_mm", DEFAULT_UNIT_MM) or DEFAULT_UNIT_MM)


def set_unit(lay, mm: float) -> None:
    lay.unit_mm = float(mm)


def unit_name(mm: float) -> str:
    for k, v in UNITS.items():
        if abs(v - mm) < 1e-9:
            return k
    return "m"


def guess_unit_mm(model) -> float:
    u = getattr(model, "dxf_units", None)
    if u in (4, 5, 6):
        return {4: 1.0, 5: 10.0, 6: 1000.0}[u]
    xs = []
    for e in model.entities.values():
        xs.extend(abs(p[0]) for p in e.points[:1])
        if len(xs) > 200:
            break
    if xs and max(xs) >= 1e5:
        return 1000.0
    try:
        b = model.bounds()
    except Exception:
        b = None
    if b and max(b[2] - b[0], b[3] - b[1]) > 2000:
        return 1000.0
    return 10.0 if b else 1000.0


def model_rect(vp, umm: float):
    """(x0, y0, w, h) do desenho visivel no viewport."""
    k = max(1e-12, vp.scale) / umm
    mw, mh = vp.w * k, vp.h * k
    return (vp.center_x - mw / 2.0, vp.center_y - mh / 2.0, mw, mh)


def mm_per_unit(vp, umm: float) -> float:
    return umm / max(1e-12, vp.scale)


def std_scale_at_least(n: float, presets=None) -> float:
    presets = presets or SCALE_PRESETS
    return float(min((s for s in presets if s >= n * (1 - 1e-9)), default=n))


def fit_viewport(vp, bounds, umm: float, margin: float = 1.08, standard: bool = True) -> bool:
    if not bounds:
        return False
    x0, y0, x1, y1 = bounds
    mw, mh = max(1e-9, x1 - x0) * margin, max(1e-9, y1 - y0) * margin
    vp.center_x, vp.center_y = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    need = max(mw / max(1e-9, vp.w), mh / max(1e-9, vp.h)) * umm
    vp.scale = std_scale_at_least(need) if standard else need
    return True


def capture_view(vp, view_rect, umm: float, standard: bool = True) -> None:
    """view_rect = (x0, y0, w, h) da vista atual do modelo."""
    x0, y0, w, h = view_rect
    vp.center_x, vp.center_y = x0 + w / 2.0, y0 + h / 2.0
    need = max(w / max(1e-9, vp.w), h / max(1e-9, vp.h)) * umm
    vp.scale = std_scale_at_least(need) if standard else need


def sheet(lay):
    """(W, H, (dx, dy, dw, dh)) em mm."""
    W, H = lay.paper_size()
    return W, H, lay.drawable()


def default_viewport(lay, name="VP1"):
    W, H, (dx, dy, dw, dh) = sheet(lay)
    x, y = dx + 2.0, dy + TB_HEIGHT + 2.0
    return PSP.Viewport(name=name, x=x, y=y, w=max(20.0, dw - 4.0), h=max(20.0, dh - TB_HEIGHT - 4.0))


def unique_name(existing, base="Layout"):
    existing = set(existing)
    if base not in existing:
        return base
    i = 2
    while "%s%d" % (base.rstrip("0123456789") or base, i) in existing:
        i += 1
    return "%s%d" % (base.rstrip("0123456789") or base, i)


def next_layout_name(existing):
    i = 1
    while "Layout%d" % i in existing:
        i += 1
    return "Layout%d" % i


def new_layout(model, name=None, size="A3", landscape=True, umm=None, with_viewport=True):
    name = name or next_layout_name(model.layouts)
    lay = PSP.Layout(name=name, size=size, landscape=landscape)
    set_unit(lay, umm if umm else guess_unit_mm(model))
    if with_viewport:
        vp = default_viewport(lay)
        b = None
        try:
            b = model.bounds()
        except Exception:
            pass
        fit_viewport(vp, b, unit_mm(lay))
        lay.viewports.append(vp)
        lay.scale_note = "1:%d" % int(vp.scale)
    model.layouts[name] = lay
    return lay


def duplicate_layout(model, name, new_name=None):
    src = model.layouts[name]
    new_name = new_name or unique_name(model.layouts, name)
    lay = copy.deepcopy(src)
    lay.name = new_name
    model.layouts[new_name] = lay
    return lay


def rename_layout(model, old, new):
    new = (new or "").strip()
    if not new or new in model.layouts or old not in model.layouts:
        return False
    items = [((new, l) if k == old else (k, l)) for k, l in model.layouts.items()]
    model.layouts[old].name = new
    model.layouts.clear()
    model.layouts.update(items)
    if model.current_layout == old:
        model.current_layout = new
    return True


def delete_layout(model, name):
    if name not in model.layouts or len(model.layouts) <= 1:
        return False
    del model.layouts[name]
    if model.current_layout == name:
        model.current_layout = next(iter(model.layouts))
    return True


def add_viewport(lay, name=None):
    names = [v.name for v in lay.viewports]
    vp = default_viewport(lay)
    vp.name = name or unique_name(names, "VP1")
    if lay.viewports:
        vp.w, vp.h = max(30.0, vp.w / 2.0), max(30.0, vp.h / 2.0)
    lay.viewports.append(vp)
    return vp


# ---------------------------------------------------------------- persistencia
def vp_to_dict(v):
    return {"name": v.name, "x": v.x, "y": v.y, "w": v.w, "h": v.h, "center_x": v.center_x,
            "center_y": v.center_y, "scale": v.scale, "rotation": v.rotation,
            "frozen": list(v.frozen or ()), "locked": bool(v.locked)}


def layout_to_dict(lay):
    return {"name": lay.name, "size": lay.size, "landscape": bool(lay.landscape), "margin": lay.margin,
            "left_bind": lay.left_bind, "title": lay.title, "owner": lay.owner, "place": lay.place,
            "scale_note": lay.scale_note, "date": lay.date, "unit_mm": unit_mm(lay),
            "viewports": [vp_to_dict(v) for v in lay.viewports]}


def layout_from_dict(d):
    lay = PSP.Layout(name=str(d.get("name", "Layout1")), size=str(d.get("size", "A3")),
                     landscape=bool(d.get("landscape", True)), margin=float(d.get("margin", 10.0)),
                     left_bind=float(d.get("left_bind", 25.0)), title=str(d.get("title", "")),
                     owner=str(d.get("owner", "")), place=str(d.get("place", "")),
                     scale_note=str(d.get("scale_note", "")), date=str(d.get("date", "")))
    set_unit(lay, float(d.get("unit_mm", DEFAULT_UNIT_MM)))
    for v in d.get("viewports", []):
        lay.viewports.append(PSP.Viewport(
            name=str(v.get("name", "VP")), x=float(v.get("x", 0)), y=float(v.get("y", 0)),
            w=float(v.get("w", 100)), h=float(v.get("h", 100)), center_x=float(v.get("center_x", 0)),
            center_y=float(v.get("center_y", 0)), scale=float(v.get("scale", 1000)),
            rotation=float(v.get("rotation", 0)), frozen=tuple(v.get("frozen", ())),
            locked=bool(v.get("locked", False))))
    return lay


def layouts_to_json(model) -> str:
    return json.dumps({"version": SIDE_VERSION, "current": model.current_layout,
                       "layouts": [layout_to_dict(l) for l in model.layouts.values()]},
                      ensure_ascii=False, indent=1)


def apply_json(model, text: str) -> int:
    data = json.loads(text)
    lays = [layout_from_dict(d) for d in data.get("layouts", [])]
    if not lays:
        return 0
    model.layouts.clear()
    for l in lays:
        model.layouts[l.name] = l
    cur = data.get("current")
    model.current_layout = cur if cur in model.layouts else lays[0].name
    return len(lays)


def sidecar_path(dxf_path: str) -> str:
    return os.path.splitext(dxf_path)[0] + ".vitalayouts.json"


def save_sidecar(model, dxf_path: str) -> str:
    p = sidecar_path(dxf_path)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(layouts_to_json(model))
    return p


def load_sidecar(model, dxf_path: str) -> int:
    p = sidecar_path(dxf_path)
    if not os.path.isfile(p):
        return 0
    with open(p, "r", encoding="utf-8") as fh:
        return apply_json(model, fh.read())


def frame_prims_no_vp(lay):
    """Moldura + carimbo (sem os retangulos/rotulos de viewport)."""
    tmp = copy.copy(lay)
    tmp.viewports = []
    return PSP.frame_prims(tmp)


def report(lay):
    W, H = lay.paper_size()
    u = unit_mm(lay)
    lines = ["LAYOUT %s | %s %s | %.0f x %.0f mm | unidade do desenho: %s" %
             (lay.name, lay.size, "paisagem" if lay.landscape else "retrato", W, H, unit_name(u))]
    for v in lay.viewports:
        r = model_rect(v, u)
        lines.append("  %s  papel(%.1f,%.1f %.1fx%.1f)  1:%g  centro(%.3f, %.3f)  area %.3f x %.3f" %
                     (v.name, v.x, v.y, v.w, v.h, v.scale, v.center_x, v.center_y, r[2], r[3]))
    return "\n".join(lines)


# ---- escala por lista (v3.2) ----
SCALE_LIST = [0.01, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 25, 50, 75, 100, 125, 150, 200, 250, 300, 400, 500,
              750, 1000, 1250, 1500, 2000, 2500, 5000, 10000, 20000, 50000]


def format_scale(n):
    """N (1:N) -> texto. N < 1 vira ampliacao: 0.5 -> '2:1'."""
    n = float(n)
    if n >= 1.0 - 1e-12:
        return "1:%g" % n
    return "%g:1" % (1.0 / n)


def parse_scale(text, default):
    """'1:50', '1/50', '50', '2:1', '2/1' (virgula decimal ok) -> N. Invalido -> default."""
    t = str(text).strip().replace(",", ".").replace(" ", "")
    if not t:
        return default
    try:
        for sep in (":", "/"):
            if sep in t:
                a, b = t.split(sep, 1)
                a, b = float(a), float(b)
                n = b / a
                return n if n > 0 else default
        n = float(t)
        return n if n > 0 else default
    except (ValueError, ZeroDivisionError):
        return default


def nearest_standard(n):
    import math
    return float(min(SCALE_LIST, key=lambda s: abs(math.log(s / max(n, 1e-12)))))


def capture_view_mode(vp, view_rect, umm, mode="exact"):
    """mode: 'exact' = escala exata que mostra toda a vista; 'nearest' = escala da lista mais proxima."""
    capture_view(vp, view_rect, umm, False)
    if mode == "nearest":
        vp.scale = nearest_standard(vp.scale)
