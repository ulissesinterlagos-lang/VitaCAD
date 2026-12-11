"""VitaCAD - BREAK command (quebra entidade em 1 ou 2 pontos)."""
from __future__ import annotations

import math
import sys
import traceback

from core import break_ops as B
from model import geom

BREAK_NAMES = {"BREAK", "BR"}
ALL_WORDS = {"ALL", "TODOS"}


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


class BreakSession:
    def __init__(self, cm):
        self.cm = cm
        self.phase, self.eid, self.break_pts = "select", None, []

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
        cm._step = 0 if self.phase == "select" else (1 if len(self.break_pts) == 0 else 2)
        set_pick(cm, True)

    def prompt(self):
        if self.phase == "select":
            self.cm.cli.prompt("Select object to break:")
        elif len(self.break_pts) == 0:
            self.cm.cli.prompt("Specify first break point:")
        else:
            self.cm.cli.prompt("Specify second break point (ou ENTER para mesmo ponto):")

    def begin(self):
        cm = self.cm
        cm._cmd, cm._sel = "BREAK", set()
        cm.state.begin_command("BREAK")
        _log(cm, "Command: BREAK")
        self._sync()
        self.prompt()

    def on_point(self, p):
        cm = self.cm
        q = xy(p)
        
        if self.phase == "select":
            tol = 6.0 * cm.viewport.units_per_pixel
            eid = cm.model.pick(q, tol)
            e = cm.model.entities.get(eid) if eid is not None else None
            if e is None:
                _log(cm, "Nenhuma entidade encontrada.")
                return True
            if e.kind not in ("line", "arc", "circle", "polyline"):
                _log(cm, "Entidade nao suportada para BREAK (use LINE, ARC, CIRCLE, POLYLINE).")
                return True
            self.eid = eid
            self.phase = "break1"
            _log(cm, "Entidade selecionada: %s (ID=%d)" % (e.kind.upper(), eid))
            self._sync()
            self.prompt()
            return True
        
        elif self.phase == "break1":
            self.break_pts = [q]
            self.phase = "break2"
            _log(cm, "Primeiro ponto: E=%.3f N=%.3f" % q)
            self._sync()
            self.prompt()
            return True
        
        elif self.phase == "break2":
            self.break_pts.append(q)
            self.execute()
            return True
        
        return True

    def submit(self, text):
        cm = self.cm
        t = (text or "").strip()
        u = t.upper()
        
        if not t:
            if self.phase == "break2" and len(self.break_pts) == 1:
                # ENTER no segundo ponto = usa o mesmo ponto (break em 1 ponto)
                self.break_pts.append(self.break_pts[0])
                self.execute()
                return True
            self._finish()
            return True
        
        if u in ALL_WORDS:
            _log(cm, "ALL nao suportado em BREAK.")
            return True
        
        # Tenta interpretar como coordenada
        parts = [x for x in t.replace(",", " ").split() if x]
        vals = [num(x) for x in parts]
        if len(parts) >= 2 and all(v is not None for v in vals[:2]):
            q = (vals[0], vals[1])
            if self.phase == "break1":
                self.break_pts = [q]
                self.phase = "break2"
                _log(cm, "Primeiro ponto: E=%.3f N=%.3f" % q)
                self._sync()
                self.prompt()
                return True
            elif self.phase == "break2":
                self.break_pts.append(q)
                self.execute()
                return True
        
        return False

    def execute(self):
        cm = self.cm
        if self.eid is None or len(self.break_pts) < 1:
            self._finish()
            return
        
        e = cm.model.entities.get(self.eid)
        if e is None:
            self._finish()
            return
        
        try:
            new_entities = B.break_entity(e, self.break_pts)
        except Exception as exc:
            sys.stderr.write(traceback.format_exc())
            _log(cm, "Erro ao quebrar: %s" % exc)
            self._finish()
            return
        
        if not new_entities:
            _log(cm, "Nenhuma quebra realizada.")
            self._finish()
            return
        
        cm.push_undo()
        
        # Remove entidade original
        cm.model.erase([self.eid])
        cm.adapter.remove([self.eid])
        
        # Adiciona novas entidades
        new_ids = []
        old_layer = cm.model.current_layer
        for ent_data in new_entities:
            kind = ent_data["kind"]
            pts = ent_data["points"]
            layer = ent_data.get("layer", e.layer)
            cm.model.current_layer = layer
            
            if kind == "line":
                aid = cm.model.line(pts[0], pts[1])
            elif kind == "arc":
                aid = cm.model.arc(*pts)
            elif kind == "polyline":
                closed = ent_data.get("closed", False)
                aid = cm.model.polyline(pts, closed=closed)
            else:
                continue
            
            new_ids.append(aid)
            cm.adapter.add(aid)
        cm.model.current_layer = old_layer
        
        n = len(new_ids)
        if n == 2 and self.break_pts[0] == self.break_pts[1]:
            _log(cm, "BREAK em 1 ponto: %s dividida em 2 segmentos (ID=%d, %d)" % 
                 (e.kind.upper(), new_ids[0], new_ids[1]))
        elif n == 2:
            _log(cm, "BREAK: %s dividida em 2 segmentos (removido trecho entre pontos) (ID=%d, %d)" % 
                 (e.kind.upper(), new_ids[0], new_ids[1]))
        else:
            _log(cm, "BREAK: %s quebrada em %d segmento(s)" % (e.kind.upper(), n))
        
        self._finish()

    def _finish(self):
        self.cm._finish()


def _patch_shapes():
    from core import preview_shapes as PS
    if getattr(PS, "_brk_patched", False):
        return
    orig = PS.shapes

    def shapes(cmd, step, pts, cur, base=None):
        if cmd == "BREAK":
            if len(pts) == 1:
                # Preview: mostra entidade selecionada + primeiro ponto
                return [("line", pts[0], pts[0], "rubber")]
            elif len(pts) >= 2:
                return [("line", pts[-2], pts[-1], "rubber")]
        return orig(cmd, step, pts, cur, base)
    PS.shapes = shapes
    PS._brk_patched = True


def install(win):
    try:
        cm = win.commands
        if getattr(cm, "_brk_installed", False):
            return
        cm._brk_installed, cm._bk = True, None
        o_start, o_submit, o_point = cm.start, cm.submit, cm.on_point
        o_confirm, o_finish = cm._confirm_command, cm._finish

        def active():
            return cm._bk if cm._cmd == "BREAK" and cm._bk is not None else None

        def start(token):
            parts = (token or "").strip().split(None, 1)
            h = parts[0].upper() if parts else ""
            rest = parts[1].strip() if len(parts) > 1 else ""
            if h in BREAK_NAMES:
                cm.cancel(silent=True)
                s = cm._bk = BreakSession(cm)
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
            cm._bk = None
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
        print("VitaCAD: comando BREAK indisponivel:", exc)