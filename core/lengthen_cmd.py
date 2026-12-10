"""VitaCAD - LENGTHEN command (alongar/encurtar entidades)."""
from __future__ import annotations

import math
import sys
import traceback

from core import lengthen_ops as L
from model import geom

LENGTHEN_NAMES = {"LENGTHEN", "LEN", "ALONGAR"}
MODE_WORDS = {"DE", "DELTA", "D", "P", "PERCENT", "PERCENTUAL", "T", "TOTAL", "TL", "DY", "DYNAMIC", "DINAMICO"}


class _Pt:
    def __init__(self, x, y):
        self._x, self._y = float(x), float(y)

    def x(self):
        return self._x

    def y(self):
        return self._y


def mkpt(x, y):
    try:
        from PySide6.QtCore import QPointF
        return QPointF(float(x), float(y))
    except Exception:
        return _Pt(x, y)


def xy(p):
    if callable(getattr(p, "x", None)):
        return (float(p.x()), float(p.y()))
    return (float(p[0]), float(p[1]))


def num(text):
    try:
        return float(str(text).strip().replace(",", "."))
    except ValueError:
        return None


def fmt(v):
    return ("%.4f" % v).rstrip("0").rstrip(".") if abs(v) < 1e7 else "%.0f" % v


def set_pick(cm, on):
    try:
        cm.state.pick_only = bool(on)
    except Exception:
        pass
    try:
        cm.viewport.viewport().update()
    except Exception:
        pass


def _log(cm, msg):
    cm.cli.log(msg)


class LengthenSession:
    def __init__(self, cm):
        self.cm = cm
        self.phase, self.eid = "mode", None
        self.mode = "delta"
        self.value = 0.0

    def _sync(self):
        cm = self.cm
        if self.eid is not None:
            e = cm.model.entities.get(self.eid)
            if e:
                cm._pts = [mkpt(*p) for p in e.points]
            else:
                cm._pts = []
        else:
            cm._pts = []
        cm._step = 0
        set_pick(cm, True)

    def prompt(self):
        mode_str = {"delta": "Delta", "percent": "Percent", "total": "Total", "dynamic": "Dynamic"}[self.mode]
        if self.phase == "mode":
            self.cm.cli.prompt("Specify lengthen mode [Delta/Percent/Total/Dynamic] <%s>:" % mode_str)
        elif self.phase == "value":
            self.cm.cli.prompt("Specify %s value or [Mode] <%.4f>:" % (mode_str, self.value))
        elif self.phase == "select":
            self.cm.cli.prompt("Select object to lengthen or [Mode/Value]:")
        elif self.phase == "dynamic_pt":
            self.cm.cli.prompt("Specify new endpoint:")

    def begin(self):
        cm = self.cm
        cm._cmd, cm._sel = "LENGTHEN", set()
        cm.state.begin_command("LENGTHEN")
        _log(cm, "Command: LENGTHEN")
        self._sync()
        self.prompt()

    def on_point(self, p):
        cm = self.cm
        q = xy(p)
        
        if self.phase == "dynamic_pt":
            # Modo dynamic: ponto define novo comprimento
            self.value = q
            self.execute()
            return True
        
        elif self.phase == "select":
            tol = 6.0 * cm.viewport.units_per_pixel
            eid = cm.model.pick(q, tol)
            e = cm.model.entities.get(eid) if eid is not None else None
            if e is None:
                _log(cm, "Nenhuma entidade encontrada.")
                return True
            if e.kind not in ("line", "arc", "polyline"):
                _log(cm, "Entidade nao suportada (use LINE, ARC, POLYLINE).")
                return True
            self.eid = eid
            self.execute()
            return True
        
        return True

    def submit(self, text):
        cm = self.cm
        t = (text or "").strip()
        u = t.upper()
        
        if not t:
            if self.phase == "value":
                self.phase = "select"
                self._sync()
                self.prompt()
                return True
            if self.phase == "select":
                self._finish()
                return True
            return True
        
        if self.phase == "mode":
            if u in ("DE", "DELTA", "D"):
                self.mode = "delta"
            elif u in ("P", "PERCENT", "PERCENTUAL"):
                self.mode = "percent"
            elif u in ("T", "TOTAL", "TL"):
                self.mode = "total"
            elif u in ("DY", "DYNAMIC", "DINAMICO"):
                self.mode = "dynamic"
            else:
                _log(cm, "Modo invalido. Use: Delta, Percent, Total, Dynamic")
                return True
            
            if self.mode == "dynamic":
                self.phase = "select"
                _log(cm, "Mode = Dynamic")
                self.prompt()
                return True
            
            self.phase = "value"
            self.cm.cli.prompt("Specify %s value <%.4f>:" % (self.mode.capitalize(), self.value))
            return True
        
        if self.phase == "value":
            if u in MODE_WORDS:
                self.phase = "mode"
                self.prompt()
                return True
            
            v = num(t)
            if v is not None:
                self.value = v
                self.phase = "select"
                self._sync()
                self.prompt()
                return True
            
            if u in MODE_WORDS:
                self.phase = "mode"
                self.prompt()
                return True
            
            return False
        
        if self.phase == "select":
            if u in MODE_WORDS:
                self.phase = "mode"
                self.prompt()
                return True
            
            # Tenta interpretar como valor
            v = num(t)
            if v is not None:
                self.value = v
                self.phase = "select"
                self._sync()
                self.prompt()
                return True
            
            return False
        
        return False

    def execute(self):
        cm = self.cm
        if self.eid is None:
            self._finish()
            return
        
        e = cm.model.entities.get(self.eid)
        if e is None:
            self._finish()
            return
        
        try:
            if e.kind == "line":
                pick_pt = self.cm._pts[0] if self.cm._pts else e.points[0]
                new_pts = L.lengthen_line(e.points, self.mode, self.value, pick_pt)
            elif e.kind == "arc":
                pick_pt = self.cm._pts[0] if self.cm._pts else e.points[0]
                new_pts = L.lengthen_arc(e.points, self.mode, self.value, pick_pt)
            elif e.kind == "polyline":
                pick_pt = self.cm._pts[0] if self.cm._pts else e.points[-1]
                new_pts = L.lengthen_polyline(e.points, self.mode, self.value, pick_pt)
            else:
                _log(cm, "Entidade nao suportada.")
                self._finish()
                return
        except Exception as exc:
            sys.stderr.write(traceback.format_exc())
            _log(cm, "Erro ao alongar: %s" % exc)
            self._finish()
            return
        
        cm.push_undo()
        e.points = new_pts
        cm.adapter.add(e.id)
        
        mode_str = {"delta": "Delta", "percent": "Percent", "total": "Total", "dynamic": "Dynamic"}[self.mode]
        _log(cm, "LENGTHEN %s: %s atualizado (ID=%d)" % (mode_str, e.kind.upper(), e.id))
        
        if self.mode == "dynamic":
            # Permite múltiplos
            self.eid = None
            self.phase = "select"
            self._sync()
            self.prompt()
        else:
            self._finish()

    def _finish(self):
        self.cm._finish()


def _patch_shapes():
    from core import preview_shapes as PS
    if getattr(PS, "_len_patched", False):
        return
    orig = PS.shapes

    def shapes(cmd, step, pts, cur, base=None):
        if cmd == "LENGTHEN":
            if len(pts) >= 1:
                return [("line", pts[-1], pts[-1], "rubber")]
        return orig(cmd, step, pts, cur, base)
    PS.shapes = shapes
    PS._len_patched = True


def install(win):
    try:
        cm = win.commands
        if getattr(cm, "_len_installed", False):
            return
        cm._len_installed, cm._ln = True, None
        o_start, o_submit, o_point = cm.start, cm.submit, cm.on_point
        o_confirm, o_finish = cm._confirm_command, cm._finish

        def active():
            return cm._ln if cm._cmd == "LENGTHEN" and cm._ln is not None else None

        def start(token):
            parts = (token or "").strip().split(None, 1)
            h = parts[0].upper() if parts else ""
            rest = parts[1].strip() if len(parts) > 1 else ""
            if h in LENGTHEN_NAMES:
                cm.cancel(silent=True)
                s = cm._ln = LengthenSession(cm)
                s.begin()
            else:
                o_start(token)
                return
            if rest:
                s.submit(rest)

        def submit(text):
            s = active()
            if s is not None and s.submit(text):
                return
            o_submit(text)

        def on_point(p):
            s = active()
            if s is not None and s.on_point(p):
                return
            o_point(p)

        def confirm_cmd():
            s = active()
            if s is not None:
                s._finish()
                return
            o_confirm()

        def finish(msg=None):
            cm._ln = None
            set_pick(cm, False)
            o_finish(msg)

        _patch_shapes()
        vp, cli = win.viewport, win.cli
        for sig, old, new in ((vp.point_clicked, o_point, on_point),
                               (cli.command_submitted, o_submit, submit)):
            try:
                sig.disconnect(old)
            except (TypeError, RuntimeError):
                pass
            sig.connect(new)
        cm.start, cm.submit, cm.on_point, cm._confirm_command, cm._finish = start, submit, on_point, confirm_cmd, finish
    except Exception as exc:
        try:
            sys.stderr.write(traceback.format_exc())
        except BaseException:
            pass
        print("VitaCAD: comando LENGTHEN indisponivel:", exc)