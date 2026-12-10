"""VitaCAD - JOIN command (juntar entidades colineares/contíguas)."""
from __future__ import annotations

import math
import sys
import traceback

from core import join_ops as J
from model import geom

JOIN_NAMES = {"JOIN", "J", "JUNTAR"}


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


class JoinSession:
    def __init__(self, cm):
        self.cm = cm
        self.ids, self.phase = [], "select"

    def _sync(self):
        cm = self.cm
        cm._sel = set(self.ids)
        cm.adapter.set_selection(cm._sel)
        set_pick(cm, True)

    def prompt(self):
        if self.phase == "select":
            self.cm.cli.prompt("Select objects to join (ENTER para executar):")

    def begin(self):
        cm = self.cm
        cm._cmd, cm._sel = "JOIN", set()
        cm.state.begin_command("JOIN")
        _log(cm, "Command: JOIN")
        self._sync()
        self.prompt()

    def on_point(self, p):
        cm = self.cm
        q = xy(p)
        
        if self.phase == "select":
            tol = 6.0 * cm.viewport.units_per_pixel
            eid = cm.model.pick(q, tol)
            if eid is None:
                _log(cm, "Nenhuma entidade encontrada.")
                return True
            if eid not in self.ids:
                e = cm.model.entities.get(eid)
                if e and e.kind in ("line", "arc", "polyline"):
                    self.ids.append(eid)
                    _log(cm, "%d objeto(s) selecionado(s)." % len(self.ids))
                else:
                    _log(cm, "Entidade nao suportada (use LINE, ARC, POLYLINE).")
            return True
        
        return True

    def submit(self, text):
        cm = self.cm
        t = (text or "").strip()
        u = t.upper()
        
        if not t:
            if self.phase == "select":
                if not self.ids:
                    _log(cm, "Nenhum objeto selecionado.")
                    return True
                self.execute()
                return True
            return True
        
        if self.phase == "select":
            if u in ("ALL", "TODOS"):
                # Seleciona todas as line, arc, polyline
                self.ids = [eid for eid, e in cm.model.entities.items() 
                           if e.kind in ("line", "arc", "polyline")]
                _log(cm, "%d objetos selecionados." % len(self.ids))
                self.execute()
                return True
            return False
        
        return False

    def execute(self):
        cm = self.cm
        if len(self.ids) < 2:
            _log(cm, "Selecione pelo menos 2 objetos.")
            self._finish()
            return
        
        entities = [cm.model.entities[eid] for eid in self.ids if eid in cm.model.entities]
        if len(entities) < 2:
            _log(cm, "Objetos invalidos.")
            self._finish()
            return
        
        cm.push_undo()
        
        try:
            # Separa por tipo
            lines = [e for e in entities if e.kind == "line"]
            arcs = [e for e in entities if e.kind == "arc"]
            polylines = [e for e in entities if e.kind == "polyline"]
            
            total_joined = 0
            
            # Junta linhas
            if len(lines) >= 2:
                line_pts = [e.points for e in lines]
                joined = J.join_collinear_lines(line_pts)
                if len(joined) < len(line_pts):
                    # Remove originais
                    for e in lines:
                        cm.model.erase([e.id])
                        cm.adapter.remove([e.id])
                    # Adiciona unidas
                    for pts in joined:
                        aid = cm.model.line(pts[0], pts[1], layer=lines[0].layer)
                        cm.adapter.add(aid)
                    total_joined += len(line_pts) - len(joined)
            
            # Junta arcos
            if len(arcs) >= 2:
                arc_pts = [e.points for e in arcs]
                joined = J.join_arcs(arc_pts)
                if len(joined) < len(arc_pts):
                    for e in arcs:
                        cm.model.erase([e.id])
                        cm.adapter.remove([e.id])
                    for pts in joined:
                        aid = cm.model.arc(*pts, layer=arcs[0].layer)
                        cm.adapter.add(aid)
                    total_joined += len(arc_pts) - len(joined)
            
            # Junta polilinhas
            if len(polylines) >= 2:
                poly_pts = [e.points for e in polylines]
                joined = J.join_polylines(poly_pts)
                if len(joined) < len(poly_pts):
                    for e in polylines:
                        cm.model.erase([e.id])
                        cm.adapter.remove([e.id])
                    for pts in joined:
                        aid = cm.model.polyline(pts, closed=False, layer=polylines[0].layer)
                        cm.adapter.add(aid)
                    total_joined += len(poly_pts) - len(joined)
            
            if total_joined > 0:
                _log(cm, "JOIN: %d entidade(s) unida(s)." % total_joined)
            else:
                _log(cm, "Nenhuma entidade pode ser unida (nao sao colineares/contiguas).")
        
        except Exception as exc:
            sys.stderr.write(traceback.format_exc())
            _log(cm, "Erro ao juntar: %s" % exc)
        
        self._finish()

    def _finish(self):
        self.cm._finish()


def _patch_shapes():
    from core import preview_shapes as PS
    if getattr(PS, "_jn_patched", False):
        return
    orig = PS.shapes

    def shapes(cmd, step, pts, cur, base=None):
        if cmd == "JOIN":
            if len(pts) >= 1:
                return [("point", pts[-1], "rubber")]
        return orig(cmd, step, pts, cur, base)
    PS.shapes = shapes
    PS._jn_patched = True


def install(win):
    try:
        cm = win.commands
        if getattr(cm, "_jn_installed", False):
            return
        cm._jn_installed, cm._jn = True, None
        o_start, o_submit, o_point = cm.start, cm.submit, cm.on_point
        o_confirm, o_finish = cm._confirm_command, cm._finish

        def active():
            return cm._jn if cm._cmd == "JOIN" and cm._jn is not None else None

        def start(token):
            parts = (token or "").strip().split(None, 1)
            h = parts[0].upper() if parts else ""
            rest = parts[1].strip() if len(parts) > 1 else ""
            if h in JOIN_NAMES:
                cm.cancel(silent=True)
                s = cm._jn = JoinSession(cm)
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
            cm._jn = None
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
        print("VitaCAD: comando JOIN indisponivel:", exc)