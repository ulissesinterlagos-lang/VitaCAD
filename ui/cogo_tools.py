# -*- coding: utf-8 -*-
"""VitaCAD - CogoPoints (D1.3): COGOPERF seguro (mostra cada medida na hora, perfil Python de 1 quadro, nunca trava de vez), COGOCACHE (liga/desliga
o cache do fundo da grade) e o comando PAN no estilo AutoCAD (arrastar com o botao esquerdo; Enter/Espaco/Esc/botao direito saem).
Os metodos do viewport sao achados por nome normalizado (o mapa do projeto vem sem '_': _scene_at, _grid_step...). Nada aqui altera o desenho.
"""
from __future__ import annotations

import cProfile
import io
import pstats
import time
import traceback

from core import cogo as C
from ui import cogo_view as V


def _qt():
    from PySide6.QtCore import QPointF
    from PySide6.QtWidgets import QApplication, QGraphicsView

    class Q:
        PointF = QPointF
        pump = staticmethod(QApplication.processEvents)
        CACHE_BACKGROUND = QGraphicsView.CacheModeFlag.CacheBackground
        CACHE_NONE = QGraphicsView.CacheModeFlag.CacheNone
    return Q


def _need(obj, name):
    fn = C.call(obj, name)
    if fn is None:
        raise AttributeError("%s sem metodo '%s' (candidatos: %s)" % (type(obj).__name__, name, ", ".join(n for n in dir(obj) if name[:4] in n.replace("_", "").lower())[:160]))
    return fn


def cache_lines(win, args, qt=None):
    vp = win.viewport
    qt = qt or _qt()
    a = (args[0].upper() if args else "")
    if a not in ("ON", "OFF"):
        mode = vp.cacheMode() if hasattr(vp, "cacheMode") else "?"
        return ["Cache do fundo da grade: %s. Uso: COGOCACHE ON|OFF" % ("LIGADO" if mode == qt.CACHE_BACKGROUND else "desligado (%s)" % mode)]
    vp.setCacheMode(qt.CACHE_BACKGROUND if a == "ON" else qt.CACHE_NONE)
    if hasattr(vp, "resetCachedContent"):
        vp.resetCachedContent()
    return ["Cache do fundo da grade: %s." % ("LIGADO" if a == "ON" else "DESLIGADO")]


def _top(pr, n=8):
    s = io.StringIO()
    st = pstats.Stats(pr, stream=s)
    rows = sorted(st.stats.items(), key=lambda kv: kv[1][2], reverse=True)[:n]
    out = []
    for (fn, ln, name), (cc, nc, tt, ct, _c) in rows:
        base = fn.replace("\\", "/").rsplit("/", 1)[-1]
        out.append("   %7.1f ms  %6d chamada(s)  %s:%s %s" % (tt * 1000.0, nc, base, ln, name))
    return out


def _perf(win, qt, clock, budget_ms, say):
    vp, st, model, ad = win.viewport, win.state, win.model, win.adapter
    view = vp.viewport()

    def attr(obj, name, default=None):
        a = C.find_attr(obj, name)
        return getattr(obj, a) if a else default
    w, h = view.width(), view.height()
    scale, upp = attr(vp, "zoomlevel", 0.0), attr(vp, "unitsperpixel", 0.0)
    pts = C.point_entities(model)
    items_total = sum(len(v) for v in ad.items.values())
    point_items = [it for e in pts for it in ad.items.get(e.id, [])]
    other_items = [it for eid, lst in ad.items.items() if not C.is_point(model.entities.get(eid)) for it in lst]
    say("COGOPERF: vista %dx%d px | escala %.4g px/unidade | %d entidade(s), %d item(ns) de cena, %d ponto(s) | cache do fundo: %s" % (
        w, h, scale, len(model.entities), items_total, len(pts), getattr(vp, "cacheMode", lambda: "?")()))
    try:
        step = _need(vp, "gridstep")(scale)
        rect = vp.mapToScene(view.rect()).boundingRect()
        nx = int(rect.right() // step) - int(rect.left() // step) + 1
        ny = int(rect.bottom() // step) - int(rect.top() // step) + 1
        say("grade: passo %.4g | ~%d pontos por quadro (desenha em Python ate 40000) | estilo %s" % (step, nx * ny, getattr(st, "grid_style", "?")))
    except Exception as exc:                                    # noqa: BLE001
        say("grade: nao medida (%s)" % exc)
    try:
        prov = attr(vp, "osnapprovider")
        center = _need(vp, "sceneat")(qt.PointF(w / 2.0, h / 2.0))
        if callable(prov):
            cons = _need(vp, "constrain")
            t0 = clock()
            for _ in range(5):
                prov(center, 8.0 * (upp or 1.0))
            t1 = clock()
            for _ in range(5):
                cons(center)
            t2 = clock()
            say("OSNAP: provider %.2f ms | constrain (2x por movimento do mouse) %.2f ms" % ((t1 - t0) * 200.0, (t2 - t1) * 200.0))
    except Exception as exc:                                    # noqa: BLE001
        say("OSNAP: nao medido (%s)" % exc)
    say("medindo 1 repintura completa (se demorar, aguarde)...")
    pr = cProfile.Profile()
    t0 = clock()
    pr.enable()
    try:
        view.grab()
    finally:
        pr.disable()
    full = (clock() - t0) * 1000.0
    say("repintura completa: %.0f ms. Onde o tempo foi (so o que e Python; 'grab'/'paint' = Qt por baixo):" % full)
    for ln in _top(pr):
        say(ln)
    if full > 4 * budget_ms:
        say("quadro lento demais; variantes puladas. Cole estas linhas aqui.")
        return
    grid_prev = getattr(st, "grid", None)
    try:
        def one(label):
            t = clock()
            view.grab()
            say("repintura %-18s %.0f ms" % (label, (clock() - t) * 1000.0))
        if grid_prev is not None:
            st.grid = False
            vp.resetCachedContent()
            one("sem a grade")
        for it in point_items:
            it.setVisible(False)
        vp.resetCachedContent()
        one("sem os pontos")
        for it in point_items:
            it.setVisible(True)
        for it in other_items:
            it.setVisible(False)
        one("so os pontos")
    finally:
        for it in point_items + other_items:
            it.setVisible(True)
        if grid_prev is not None:
            st.grid = grid_prev
        try:
            vp.resetCachedContent()
            view.update()
        except Exception:                                       # noqa: BLE001
            pass
    say("Leitura: 'sem a grade' << completa = a grade pesa; 'sem os pontos' << completa = os marcadores pesam; "
        "nenhuma diferenca = o peso esta nas outras entidades ou no proprio Qt.")


def perf_safe(win, qt=None, clock=time.perf_counter, budget_ms=1500.0):
    qt = qt or _qt()

    def say(s):
        win.cli.log(s)
        try:
            qt.pump()
        except Exception:                                       # noqa: BLE001
            pass
    try:
        _perf(win, qt, clock, budget_ms, say)
    except Exception as exc:                                    # noqa: BLE001
        say("COGOPERF: erro %s: %s" % (type(exc).__name__, exc))
        for ln in traceback.format_exc().strip().splitlines()[-4:]:
            say("   " + ln)
    return []


# ---------------------------------------------------------------- PAN (AutoCAD)
PAN_EXIT_KEYS = ("enter", "return", "space", "escape")


class PanLogic:
    """Decide o que fazer com cada evento enquanto o PAN esta ativo (logica pura, testavel)."""

    def __init__(self, active):
        self.active = active

    def decide(self, kind, button=None, key=None):
        if not self.active():
            return "detach"
        if kind == "press":
            return {"left": "pan_press", "right": "exit"}.get(button)          # botao do meio segue o caminho normal do viewport
        if kind == "release":
            return "pan_release" if button == "left" else None
        if kind == "key":
            return "exit" if key in PAN_EXIT_KEYS else None
        return None


def _qt_pan():
    from PySide6.QtCore import QEvent, QObject, Qt
    from PySide6.QtGui import QMouseEvent

    keys = {Qt.Key.Key_Return: "return", Qt.Key.Key_Enter: "enter", Qt.Key.Key_Space: "space", Qt.Key.Key_Escape: "escape"}
    btn = {Qt.MouseButton.LeftButton: "left", Qt.MouseButton.RightButton: "right", Qt.MouseButton.MiddleButton: "middle"}

    class Q:
        pass
    Q.QObject, Q.QMouseEvent = QObject, QMouseEvent
    Q.EV_PRESS, Q.EV_RELEASE, Q.EV_KEY = QEvent.Type.MouseButtonPress, QEvent.Type.MouseButtonRelease, QEvent.Type.KeyPress
    Q.MIDDLE, Q.NO_BUTTON, Q.NO_MOD = Qt.MouseButton.MiddleButton, Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier
    Q.key_name = staticmethod(lambda k: keys.get(k))
    Q.button_name = staticmethod(lambda b: btn.get(b))
    return Q


def _make_filter(win, logic, qt, leave):
    vp = win.viewport

    class PanFilter(qt.QObject):
        def eventFilter(self, obj, ev):                         # noqa: N802
            try:
                t = ev.type()
                if t == qt.EV_KEY:
                    act = logic.decide("key", key=qt.key_name(ev.key()))
                elif t in (qt.EV_PRESS, qt.EV_RELEASE) and obj is vp.viewport():
                    act = logic.decide("press" if t == qt.EV_PRESS else "release", button=qt.button_name(ev.button()))
                else:
                    return False
                if act is None:
                    return False
                if act == "detach":
                    leave(False)
                    return False
                if act == "exit":
                    leave(True)
                    return True
                press = act == "pan_press"
                me = qt.QMouseEvent(qt.EV_PRESS if press else qt.EV_RELEASE, ev.position(), ev.globalPosition(), qt.MIDDLE,
                                    qt.MIDDLE if press else qt.NO_BUTTON, ev.modifiers())
                (vp.mousePressEvent if press else vp.mouseReleaseEvent)(me)
                return True
            except Exception as exc:                            # noqa: BLE001
                win.cli.log("PAN: erro (%s: %s); saindo do PAN." % (type(exc).__name__, exc))
                leave(True)
                return False
    return PanFilter()


def pan_start(win, qt=None):
    """PAN em tempo real como no AutoCAD: arraste com o botao esquerdo; Enter, Espaco, Esc ou botao direito saem. O botao do meio continua valendo."""
    qt = qt or _qt_pan()
    cm, vp = win.commands, win.viewport
    cm.cancel(silent=True)
    cm.cmd, cm.step, cm.pts = "PAN", 0, []
    try:
        cm.state.begin_command("PAN")
    except Exception:                                           # noqa: BLE001
        pass
    holder = {}

    def leave(finish):
        flt = holder.pop("f", None)
        if flt is not None:
            for w in (vp, vp.viewport()):
                try:
                    w.removeEventFilter(flt)
                except Exception:                               # noqa: BLE001
                    pass
        if finish and getattr(cm, "cmd", None) == "PAN":
            V.finish_cm(cm)
    flt = _make_filter(win, PanLogic(lambda: getattr(cm, "cmd", None) == "PAN"), qt, leave)
    holder["f"] = flt
    win._vc_pan_filter = flt                                    # o PySide coleta o filtro se ninguem o referenciar
    vp.installEventFilter(flt)
    vp.viewport().installEventFilter(flt)
    win.cli.log("Command: PAN")
    cm.cli.prompt("Press Esc or Enter to exit, or right-click to display shortcut menu. (arraste com o botao esquerdo)")
