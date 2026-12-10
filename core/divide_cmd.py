"""VitaCAD - DIVIDE/MEASURE command (dividir/medir entidades)."""
from __future__ import annotations

import math
import sys
import traceback

from core import divide_ops as D
from model import geom

DIVIDE_NAMES = {"DIVIDE", "DIV", "DIVIDIR"}
MEASURE_NAMES = {"MEASURE", "MEA", "MED", "MEDIR"}
BLOCK_WORDS = {"B", "BLOCK", "BLOCO"}
YES_WORDS = {"S", "SIM", "Y", "YES"}
NO_WORDS = {"N", "NAO", "NÃO", "NO"}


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


class DivideMeasureSession:
    def __init__(self, cm, cmd_name):
        self.cm = cm
        self.cmd_name = cmd_name.upper()
        self.phase, self.eid = "select", None
        self.value = 0.0
        self.use_block = False
        self.block_name = ""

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
        if self.phase == "select":
            self.cm.cli.prompt("Select object to %s:" % ("divide" if "DIV" in self.cmd_name else "measure"))
        elif self.phase == "value":
            if "DIV" in self.cmd_name:
                self.cm.cli.prompt("Number of segments <4> or [Block]:")
            else:
                self.cm.cli.prompt("Length of segment <10> or [Block]:")

    def begin(self):
        cm = self.cm
        cm._cmd, cm._sel = self.cmd_name, set()
        cm.state.begin_command(self.cmd_name)
        _log(cm, "Command: %s" % self.cmd_name)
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
                _log(cm, "Entidade nao suportada (use LINE, ARC, CIRCLE, POLYLINE).")
                return True
            self.eid = eid
            self.phase = "value"
            self._sync()
            self.prompt()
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
            if self.phase == "block_name":
                self.use_block = False
                self.execute()
                return True
            return True
        
        if self.phase == "value":
            if u in BLOCK_WORDS:
                self.phase = "block_name"
                self.cm.cli.prompt("Block name to insert (ou ENTER para ponto):")
                return True
            
            v = num(t)
            if v is not None and v > 0:
                self.value = v
                self.execute()
                return True
            
            return False
        
        if self.phase == "block_name":
            if t:
                self.use_block = True
                self.block_name = t
            self.execute()
            return True
        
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
            if "DIV" in self.cmd_name:
                # DIVIDE: número de segmentos
                if self.value < 2:
                    _log(cm, "Numero de segmentos deve ser >= 2.")
                    self._finish()
                    return
                segments = int(self.value)
                points = D.divide_entity(e.points, e.kind, segments)
            else:
                # MEASURE: comprimento do segmento
                if self.value <= 0:
                    _log(cm, "Comprimento deve ser > 0.")
                    self._finish()
                    return
                points = D.measure_entity(e.points, e.kind, self.value)
        except Exception as exc:
            sys.stderr.write(traceback.format_exc())
            _log(cm, "Erro: %s" % exc)
            self._finish()
            return
        
        if not points:
            _log(cm, "Nenhum ponto criado.")
            self._finish()
            return
        
        cm.push_undo()
        
        for pt in points:
            if self.use_block:
                # Insere bloco
                blocks = getattr(cm.model, "blocks", {})
                if self.block_name in blocks:
                    aid = cm.model.insert(self.block_name, pt[0], pt[1], layer=e.layer)
                else:
                    _log(cm, "Bloco '%s' nao encontrado." % self.block_name)
                    self.use_block = False
            if not self.use_block:
                # Cria ponto (CogoPoint)
                from core import cogo as C
                name = C.create(cm.model, "", pt[0], pt[1], 0.0, "", "")
                aid = C.sp_dict(cm.model)[name].ids[0]
            
            cm.adapter.add(aid)
        
        _log(cm, "%s: %d ponto(s) criado(s)." % (self.cmd_name.upper(), len(points)))
        self._finish()

    def _finish(self):
        self.cm._finish()


def _patch_shapes():
    from core import preview_shapes as PS
    if getattr(PS, "_dvm_patched", False):
        return
    orig = PS.shapes

    def shapes(cmd, step, pts, cur, base=None):
        if cmd in ("DIVIDE", "MEASURE"):
            if len(pts) >= 1:
                return [("point", pts[-1], "rubber")]
        return orig(cmd, step, pts, cur, base)
    PS.shapes = shapes
    PS._dvm_patched = True


def install(win):
    try:
        cm = win.commands
        if getattr(cm, "_dvm_installed", False):
            return
        cm._dvm_installed, cm._dm = True, None
        o_start, o_submit, o_point = cm.start, cm.submit, cm.on_point
        o_confirm, o_finish = cm._confirm_command, cm._finish

        def active():
            if cm._cmd == "DIVIDE" and cm._dm is not None:
                return cm._dm
            if cm._cmd == "MEASURE" and cm._dm is not None:
                return cm._dm
            return None

        def start(token):
            parts = (token or "").strip().split(None, 1)
            h = parts[0].upper() if parts else ""
            rest = parts[1].strip() if len(parts) > 1 else ""
            if h in DIVIDE_NAMES:
                cm.cancel(silent=True)
                s = cm._dm = DivideMeasureSession(cm, "DIVIDE")
                s.begin()
            elif h in MEASURE_NAMES:
                cm.cancel(silent=True)
                s = cm._dm = DivideMeasureSession(cm, "MEASURE")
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
            cm._dm = None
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
        print("VitaCAD: comando DIVIDE/MEASURE indisponivel:", exc)