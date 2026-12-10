# -*- coding: utf-8 -*-
"""VitaCAD - CogoPoints (D1.2): leitura de POINT no importador do projeto (core/dxf_read.py), fundo da grade em cache, diagnostico de
desempenho (COGOPERF) e COGOCAMADA. Cada gancho e instalado em try/except e relatado (COGODIAG).
"""
from __future__ import annotations

import importlib
import sys
import time
import traceback

from core import cogo as C


def _qt():
    from PySide6.QtCore import QPointF
    from PySide6.QtWidgets import QGraphicsView

    class Q:
        PointF = QPointF
        CACHE_BACKGROUND = QGraphicsView.CacheModeFlag.CacheBackground
    return Q


def _find_dxf_read():
    for mod in ("core.dxf_read", "core.dxfread"):
        try:
            return importlib.import_module(mod)
        except Exception:                                       # noqa: BLE001
            pass
    for key, m in list(sys.modules.items()):
        if m is not None and C.norm(key).endswith("dxfread") and hasattr(m, "__dict__"):
            return m
    return None


def patch_dxf_read(report, module="auto"):
    """O abrir DXF do projeto usa dxf_read.parse + apply_drawing, que ignoram POINT: aqui eles passam a criar CogoPoints."""
    M = _find_dxf_read() if module == "auto" else module
    if M is None:
        report.append("FALTA core.dxf_read (POINT nao sera lido ao abrir)")
        return False
    n_parse, n_apply = C.find_attr(M, "parse"), C.find_attr(M, "apply", "applydrawing")
    if not n_parse or not n_apply:
        report.append("FALTA em dxf_read: %s" % ", ".join(n for n, v in (("parse", n_parse), ("apply_drawing", n_apply)) if not v))
        return False
    op, oa = getattr(M, n_parse), getattr(M, n_apply)
    if getattr(op, "_vc_cogo", False):
        report.append("ja instalado: dxf_read.%s" % n_parse)
        return True

    def parse(text, *a, _o=op, **k):
        d = _o(text, *a, **k)
        try:
            pts = C.parse_dxf_points(text) if isinstance(text, str) else []
            if pts:
                d.cogo_points = pts
                st = getattr(d, "stats", None)
                if isinstance(st, dict) and isinstance(st.get("kinds"), dict):
                    n = st["kinds"].pop("POINT", 0)
                    if n:
                        st["skipped"] = max(0, int(st.get("skipped", 0)) - int(n))
        except Exception:                                       # noqa: BLE001
            sys.stderr.write(traceback.format_exc())
        return d

    def apply_drawing(drawing, model, *a, _o=oa, **k):
        out = _o(drawing, model, *a, **k)
        pts = getattr(drawing, "cogo_points", None)
        if pts:
            try:
                n = C.apply_dxf_points(model, pts)
                if isinstance(out, dict):
                    out["imported"] = out.get("imported", 0) + n
                    out["cogo_points"] = n
            except Exception:                                   # noqa: BLE001
                sys.stderr.write(traceback.format_exc())
        return out
    parse._vc_cogo = apply_drawing._vc_cogo = True
    setattr(M, n_parse, parse)
    setattr(M, n_apply, apply_drawing)
    report.append("ok: dxf_read.%s/%s (POINT)" % (n_parse, n_apply))
    return True


def patch_viewport(win, report, qt=None):
    """Guarda a grade em cache: o fundo so e redesenhado em zoom/pan/resize ou quando o estado muda (antes, a cada movimento do mouse)."""
    vp = getattr(win, "viewport", None)
    if vp is None:
        report.append("aviso: sem win.viewport (grade sem cache)")
        return False
    if getattr(vp, "_vc_cogo_cache", False):
        report.append("ja instalado: fundo da grade em cache")
        return True
    try:
        vp.setCacheMode((qt or _qt()).CACHE_BACKGROUND)
    except Exception as exc:                                    # noqa: BLE001
        report.append("FALHA cache do fundo: %s" % exc)
        return False
    reset = getattr(vp, "resetCachedContent", None)
    ch = getattr(getattr(win, "state", None), "changed", None)
    if reset is not None and ch is not None:
        ch.connect(lambda *a: reset())
    name = C.find_attr(vp, "applytheme")
    if name and reset is not None:
        orig = getattr(vp, name)

        def apply_theme(*a, **k):
            r = orig(*a, **k)
            reset()
            return r
        setattr(vp, name, apply_theme)
    vp._vc_cogo_cache = True
    report.append("ok: fundo da grade em cache (CacheBackground)")
    return True


def layer_lines(win, args):
    model = win.model
    pts = C.point_entities(model)
    if not pts:
        return ["COGOCAMADA: nao ha CogoPoints."]
    lay = C.resolve_layer(model, args[0] if args else C.LAYER_DEFAULT)
    if not lay:
        return ["COGOCAMADA: nao consegui resolver/criar a camada."]
    for e in pts:
        e.layer = lay
    try:
        win.adapter.refresh([e.id for e in pts])
    except Exception as exc:                                    # noqa: BLE001
        return ["%d ponto(s) movido(s) para %s, mas a tela nao atualizou (%s); use REGEN." % (len(pts), lay, exc)]
    return ["%d ponto(s) movido(s) para a camada %s." % (len(pts), lay)]


def perf_lines(win, qt=None, clock=time.perf_counter, n=5):
    """Mede, na vista ATUAL, o que pesa: OSNAP, repintura com/sem grade e com/sem pontos. Nada permanece alterado."""
    qt = qt or _qt()
    vp, st, model, ad = win.viewport, win.state, win.model, win.adapter
    out = []

    def ms(fn, k=n):
        t0 = clock()
        for _ in range(k):
            fn()
        return (clock() - t0) * 1000.0 / k

    def attr(obj, name, default=None):
        a = C.find_attr(obj, name)
        return getattr(obj, a) if a else default
    view = vp.viewport()
    w, h = view.width(), view.height()
    scale, upp = attr(vp, "zoomlevel", 0.0), attr(vp, "unitsperpixel", 0.0)
    pts = C.point_entities(model)
    items_total = sum(len(v) for v in ad.items.values())
    point_items = [it for e in pts for it in ad.items.get(e.id, [])]
    other_items = [it for eid, lst in ad.items.items() if not C.is_point(model.entities.get(eid)) for it in lst]
    out.append("COGOPERF: vista %dx%d px | escala %.4g px/unidade (%.4g un/px) | %d entidade(s), %d item(ns) de cena, %d ponto(s)" % (
        w, h, scale, upp, len(model.entities), items_total, len(pts)))
    try:
        step = vp.grid_step(scale)
        rect = vp.mapToScene(view.rect()).boundingRect()
        nx = int(rect.right() // step) - int(rect.left() // step) + 1
        ny = int(rect.bottom() // step) - int(rect.top() // step) + 1
        out.append("grade: passo %.4g, ~%d pontos por quadro (limite do desenho em pontos: 40000) | estilo %s" % (step, nx * ny, getattr(st, "grid_style", "?")))
    except Exception as exc:                                    # noqa: BLE001
        out.append("grade: nao medida (%s)" % exc)
    prov = attr(vp, "osnapprovider")
    center = vp.scene_at(qt.PointF(w / 2.0, h / 2.0))
    if callable(prov):
        out.append("OSNAP: provider %.2f ms/chamada | constrain (2x por movimento do mouse) %.2f ms" % (
            ms(lambda: prov(center, 8.0 * (upp or 1.0)), 20), ms(lambda: vp.constrain(center), 20)))
    grid_prev = getattr(st, "grid", None)
    sets = []

    def frame_ms(label):
        mouse = ms(lambda: view.grab(), 3)
        pan = ms(lambda: (vp.resetCachedContent(), view.grab()), 3)
        out.append("repintura %-26s quadro de mouse %7.1f ms | quadro de zoom/pan %7.1f ms" % (label, mouse, pan))
    try:
        if grid_prev is not None:
            st.grid = True
            frame_ms("grade LIGADA")
            st.grid = False
            frame_ms("grade desligada")
            sets.append(("grid", grid_prev))
        for it in point_items:
            it.setVisible(False)
        frame_ms("sem os pontos")
        for it in point_items:
            it.setVisible(True)
        for it in other_items:
            it.setVisible(False)
        frame_ms("so os pontos")
    finally:
        for it in point_items + other_items:
            it.setVisible(True)
        for name, val in sets:
            setattr(st, name, val)
        try:
            vp.resetCachedContent()
            view.update()
        except Exception:                                       # noqa: BLE001
            pass
    out.append("Leitura: se 'grade LIGADA' >> 'grade desligada', a grade pesa; se 'so os pontos' >> 'sem os pontos', os marcadores pesam; "
               "se OSNAP passar de ~10 ms, o provider pesa. Cole estas linhas aqui.")
    return out
