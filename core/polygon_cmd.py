"""VitaCAD - POLYGON command (polígono regular)."""
from __future__ import annotations

import math
import sys
import traceback

from core import polygon_ops as P
from model import geom

POLYGON_NAMES = {"POLYGON", "POL", "POLIGONO"}
INSCRIBED_WORDS = {"I", "INSCRIBED", "INSCRITO"}
CIRCUMSCRIBED_WORDS = {"C", "CIRCUMSCRIBED", "CIRCUNSCRITO"}
EDGE_WORDS = {"E", "EDGE", "ARESTA", "LADO"}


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


class PolygonSession:
    def __init__(self, cm):
        self.cm = cm
        self.phase, self.num_sides = "sides", 0
        self.mode = "center"  # "center" ou "edge"
        self.inscribed = True  # True = inscrito (raio do círculo inscrito/apótema)
        self.radius = 0.0

    def _sync(self):
        cm = self.cm
        cm._step = 0
        set_pick(cm, self.phase in ("center", "edge_p1", "edge_p2"))

    def prompt(self):
        mode_str = "Centro" if self.mode == "center" else "Aresta"
        inscribed_str = "Inscrito" if self.inscribed else "Circunscrito"
        if self.phase == "sides":
            self.cm.cli.prompt("Number of sides <4>:")
        elif self.phase == "mode":
            self.cm.cli.prompt("Polygon mode [Center/Edge] <Center>:")
        elif self.phase == "inscribed":
            self.cm.cli.prompt("Inscribed (I) or Circumscribed (C) <Inscribed>:")
        elif self.phase == "radius":
            rtype = "apothem" if self.inscribed else "radius"
            self.cm.cli.prompt("Radius/apothem of %s <%s>: " % (rtype, fmt(self.radius)))
        elif self.phase == "center":
            self.cm.cli.prompt("Center of polygon:")
        elif self.phase == "edge_p1":
            self.cm.cli.prompt("First endpoint of edge:")
        elif self.phase == "edge_p2":
            self.cm.cli.prompt("Second endpoint of edge:")

    def begin(self):
        cm = self.cm
        cm._cmd, cm._sel = "POLYGON", set()
        cm.state.begin_command("POLYGON")
        _log(cm, "Command: POLYGON")
        self._sync()
        self.prompt()

    def on_point(self, p):
        cm = self.cm
        q = xy(p)
        
        if self.phase == "center":
            self.center = q
            self.execute()
            return True
        
        elif self.phase == "edge_p1":
            self.edge_p1 = q
            self.phase = "edge_p2"
            _log(cm, "First point: E=%.3f N=%.3f" % q)
            self._sync()
            self.prompt()
            return True
        
        elif self.phase == "edge_p2":
            self.edge_p2 = q
            self.execute()
            return True
        
        return True

    def submit(self, text):
        cm = self.cm
        t = (text or "").strip()
        u = t.upper()
        
        if not t:
            if self.phase == "radius":
                if self.radius <= 0:
                    _log(cm, "Raio deve ser > 0.")
                    return True
                if self.mode == "center":
                    self.phase = "center"
                else:
                    self.phase = "edge_p1"
                self._sync()
                self.prompt()
                return True
            if self.phase in ("center", "edge_p1", "edge_p2"):
                self._finish()
                return True
            return True
        
        if self.phase == "sides":
            v = num(t)
            if v is not None and v >= 3:
                self.num_sides = int(v)
                _log(cm, "Sides = %d" % self.num_sides)
                self.phase = "mode"
                self.prompt()
                return True
            return False
        
        if self.phase == "mode":
            if u in ("C", "CENTER", "CENTRO"):
                self.mode = "center"
            elif u in ("E", "EDGE", "ARESTA", "LADO"):
                self.mode = "edge"
            else:
                _log(cm, "Modo invalido. Use: Center ou Edge")
                return True
            _log(cm, "Mode = %s" % ("Center" if self.mode == "center" else "Edge"))
            self.phase = "inscribed"
            self.prompt()
            return True
        
        if self.phase == "inscribed":
            if u in INSCRIBED_WORDS:
                self.inscribed = True
            elif u in CIRCUMSCRIBED_WORDS:
                self.inscribed = False
            elif u in EDGE_WORDS and self.mode == "edge":
                # Para modo edge, a aresta define o lado, não há inscrito/circunscrito
                self.inscribed = True  # não usado
            else:
                _log(cm, "Opcao invalida. Use: Inscribed (I) ou Circumscribed (C)")
                return True
            _log(cm, "Type = %s" % ("Inscribed" if self.inscribed else "Circumscribed"))
            self.phase = "radius"
            self.cm.cli.prompt(("Apothem <%.4f>:" if self.inscribed else "Radius <%.4f>:") % self.radius)
            return True
        
        if self.phase == "radius":
            v = num(t)
            if v is not None and v > 0:
                self.radius = v
                if self.mode == "center":
                    self.phase = "center"
                else:
                    self.phase = "edge_p1"
                self._sync()
                self.prompt()
                return True
            return False
        
        # Tenta interpretar como coordenada
        if self.phase in ("center", "edge_p1", "edge_p2"):
            parts = [x for x in t.replace(",", " ").split() if x]
            vals = [num(x) for x in parts]
            if len(vals) >= 2 and all(v is not None for v in vals[:2]):
                q = (vals[0], vals[1])
                if self.phase == "center":
                    self.center = q
                    self.execute()
                    return True
                elif self.phase == "edge_p1":
                    self.edge_p1 = q
                    self.phase = "edge_p2"
                    _log(cm, "First point: E=%.3f N=%.3f" % q)
                    self._sync()
                    self.prompt()
                    return True
                elif self.phase == "edge_p2":
                    self.edge_p2 = q
                    self.execute()
                    return True
            return False
        
        return False

    def execute(self):
        cm = self.cm
        if self.num_sides < 3:
            _log(cm, "Numero de lados deve ser >= 3.")
            self._finish()
            return
        
        if self.radius <= 0:
            _log(cm, "Raio/apotema deve ser > 0.")
            self._finish()
            return
        
        try:
            if self.mode == "center":
                if not hasattr(self, "center"):
                    _log(cm, "Centro nao definido.")
                    self._finish()
                    return
                points = P.polygon_regular(self.center, self.num_sides, self.radius, self.inscribed, 0)
            else:
                if not hasattr(self, "edge_p1") or not hasattr(self, "edge_p2"):
                    _log(cm, "Aresta nao definida.")
                    self._finish()
                    return
                points = P.polygon_edge(self.edge_p1, self.edge_p2, self.num_sides)
        except Exception as exc:
            sys.stderr.write(traceback.format_exc())
            _log(cm, "Erro ao criar poligono: %s" % exc)
            self._finish()
            return
        
        if not points or len(points) < 3:
            _log(cm, "Falha ao gerar vertices.")
            self._finish()
            return
        
        cm.push_undo()
        
        # Cria polilinha fechada
        aid = cm.model.polyline(points, closed=True)
        e = cm.model.entities.get(aid)
        if e:
            e.layer = "0"
        cm.adapter.add(aid)
        
        area = P.polygon_area(points)
        perim = P.polygon_perimeter(points)
        _log(cm, "POLYGON: %d lados, Area=%s m2, Perim=%s m" % (self.num_sides, fmt(area), fmt(perim)))
        
        self._finish()

    def _finish(self):
        self.cm._finish()


def _patch_shapes():
    from core import preview_shapes as PS
    if getattr(PS, "_pol_patched", False):
        return
    orig = PS.shapes

    def shapes(cmd, step, pts, cur, base=None):
        if cmd == "POLYGON":
            if len(pts) >= 1:
                return [("point", pts[-1], "rubber")]
        return orig(cmd, step, pts, cur, base)
    PS.shapes = shapes
    PS._pol_patched = True


def install(win):
    try:
        cm = win.commands
        if getattr(cm, "_pol_installed", False):
            return
        cm._pol_installed, cm._pg = True, None
        o_start, o_submit, o_point = cm.start, cm.submit, cm.on_point
        o_confirm, o_finish = cm._confirm_command, cm._finish

        def active():
            return cm._pg if cm._cmd == "POLYGON" and cm._pg is not None else None

        def start(token):
            parts = (token or "").strip().split(None, 1)
            h = parts[0].upper() if parts else ""
            rest = parts[1].strip() if len(parts) > 1 else ""
            if h in POLYGON_NAMES:
                cm.cancel(silent=True)
                s = cm._pg = PolygonSession(cm)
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
            cm._pg = None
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
        print("VitaCAD: comando POLYGON indisponivel:", exc)