# -*- coding: utf-8 -*-
"""VitaCAD - CogoPoints (D1.4): limite de zoom por coordenada, finish robusto do PAN e diagnosticos COGOVIEW / COGOMOUSE.

Causa do 'pan so no eixo X com zoom grande': o QGraphicsView guarda o deslocamento da vista em barras de rolagem de INTEIROS de 32 bits
(+-2.147.483.647 px). Em UTM, Y ~ 7,9e6 m; com 1434 px/m o deslocamento vale ~1,1e10 px e estoura; X (~5,1e5 m) so estoura acima de ~4000 px/m.
Solucao: o zoom maximo passa a depender da coordenada visivel (|coord| * escala <= 1,8e9). Em UTM isso da ~227 px/m (4,4 mm por pixel).
Zoom maior que isso exigiria rebasear a origem de desenho (pendencia registrada).
"""
from __future__ import annotations

from core import cogo as C

LIMIT = 1.8e9


def max_scale_for(mag, base, limit=LIMIT):
    return min(float(base), limit / max(1.0, float(mag)))


def finish_cm(cm):
    """Encerra o comando atual; o nome do metodo muda (finish/_finish), entao resolve por nome normalizado."""
    fn = C.call(cm, "finish")
    if fn is not None:
        try:
            fn()
            return True
        except Exception:                                       # noqa: BLE001
            pass
    cm.cmd, cm.step, cm.pts = None, 0, []
    try:
        cm.state.end_command()
    except Exception:                                           # noqa: BLE001
        pass
    return False


def _visible_mag(vp):
    view = vp.viewport()
    rect = vp.mapToScene(view.rect()).boundingRect()
    return max(abs(rect.left()), abs(rect.right()), abs(rect.top()), abs(rect.bottom()))


def clamp_now(vp, name, qt=None):
    """Se a escala atual passa do limite da regiao visivel, reduz mantendo o centro da vista. Devolve True se mudou."""
    s = abs(vp.transform().m11())
    lim = getattr(vp, name)
    if s <= lim * 1.0001 or s <= 0:
        return False
    view = vp.viewport()
    pf = (qt.PointF if qt else _pointf())
    c = pf(view.width() / 2.0, view.height() / 2.0)
    sceneat, toview, tpx = C.call(vp, "sceneat"), C.call(vp, "toview"), C.call(vp, "translatepixels")
    if not (sceneat and toview and tpx):
        return False
    anchor = sceneat(c)
    f = lim / s
    vp.scale(f, f)
    tpx(c - toview(anchor))
    return True


def _pointf():
    from PySide6.QtCore import QPointF
    return QPointF


def patch_view_limits(win, report, qt=None):
    vp = getattr(win, "viewport", None)
    if vp is None:
        report.append("aviso: sem win.viewport (zoom maximo por coordenada nao aplicado)")
        return False
    cls = type(vp)
    name = C.find_attr(cls, "maxscale")
    if not name:
        report.append("aviso: constante MAX_SCALE nao achada (zoom maximo por coordenada nao aplicado)")
        return False
    orig = getattr(cls, name, None)
    if isinstance(orig, property):
        report.append("ja instalado: zoom maximo por coordenada")
        return True
    base = float(orig)

    def fget(self):
        try:
            mag = _visible_mag(self)
        except Exception:                                       # noqa: BLE001
            mag = 0.0
        return max_scale_for(mag, base)
    setattr(cls, name, property(fget))
    cv = C.find_attr(vp, "commitview")
    if cv:
        o = getattr(vp, cv)

        def commit(*a, _o=o, **k):
            try:
                clamp_now(vp, name, qt)
            except Exception:                                   # noqa: BLE001
                pass
            return _o(*a, **k)
        setattr(vp, cv, commit)
    report.append("ok: zoom maximo por coordenada (|coord| x escala <= %.1e)" % LIMIT)
    return True


def view_lines(win):
    vp = win.viewport
    t, vt = vp.transform(), vp.viewportTransform()
    sr = vp.sceneRect()
    name = C.find_attr(type(vp), "maxscale")
    lim = getattr(vp, name) if name else None
    hb, vb = vp.horizontalScrollBar(), vp.verticalScrollBar()
    try:
        mag = _visible_mag(vp)
    except Exception:                                           # noqa: BLE001
        mag = float("nan")
    big = max(abs(hb.value()), abs(vb.value()), abs(hb.minimum()), abs(hb.maximum()), abs(vb.minimum()), abs(vb.maximum()))
    return ["COGOVIEW: escala m11=%.6g m22=%.6g | matriz dx=%.6g dy=%.6g | vista dx=%.6g dy=%.6g" % (t.m11(), t.m22(), t.dx(), t.dy(), vt.dx(), vt.dy()),
            "sceneRect: x=%.6g y=%.6g w=%.6g h=%.6g | maior |coord| visivel=%.6g" % (sr.x(), sr.y(), sr.width(), sr.height(), mag),
            "barras: H valor=%d faixa=[%d,%d] | V valor=%d faixa=[%d,%d]%s" % (hb.value(), hb.minimum(), hb.maximum(), vb.value(), vb.minimum(), vb.maximum(),
                                                                               "  <-- perto do limite de 32 bits (2147483647)" if big > 1.5e9 else ""),
            "zoom maximo atual: %s (|coord| x escala deve ficar <= %.1e) | escala atual %.6g" % (("%.6g" % lim) if lim is not None else "n/d", LIMIT, abs(t.m11()))]


def describe_mouse(kind, button, obj):
    return "mouse: %s %s em %s%s" % (kind, button, type(obj).__name__, ("/" + obj.objectName()) if hasattr(obj, "objectName") and obj.objectName() else "")


def mouse_toggle(win, qt=None):
    """Liga/desliga um registro de TODOS os cliques do mouse no programa (para achar quem engole o clique da rodinha)."""
    cur = getattr(win, "_vc_mouse_filter", None)
    if qt is None:
        from PySide6.QtCore import QEvent, QObject, Qt
        from PySide6.QtWidgets import QApplication

        class Q:
            pass
        Q.QObject, Q.app = QObject, QApplication.instance()
        Q.types = {QEvent.Type.MouseButtonPress: "press", QEvent.Type.MouseButtonRelease: "release", QEvent.Type.MouseButtonDblClick: "duplo"}
        Q.buttons = {Qt.MouseButton.LeftButton: "esquerdo", Qt.MouseButton.RightButton: "direito", Qt.MouseButton.MiddleButton: "MEIO"}
        qt = Q
    if cur is not None:
        qt.app.removeEventFilter(cur)
        win._vc_mouse_filter = None
        return ["COGOMOUSE: registro DESLIGADO."]
    log = win.cli.log
    vp = win.viewport
    pan_name = C.find_attr(vp, "ispanning")

    class Flt(qt.QObject):
        def eventFilter(self, obj, ev):                         # noqa: N802
            try:
                k = qt.types.get(ev.type())
                if k:
                    b = qt.buttons.get(ev.button(), str(ev.button()))
                    log(describe_mouse(k, b, obj))
                    if b == "MEIO" and pan_name:
                        log("   is_panning=%s" % getattr(vp, pan_name, "?"))
            except Exception:                                   # noqa: BLE001
                pass
            return False
    f = Flt()
    win._vc_mouse_filter = f
    qt.app.installEventFilter(f)
    return ["COGOMOUSE: registro LIGADO. Clique com a rodinha na area de desenho e arraste; depois cole aqui. COGOMOUSE de novo desliga."]
