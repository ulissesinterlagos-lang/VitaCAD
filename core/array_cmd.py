"""VitaCAD - ARRAY command (array retangular, polar, caminho)."""
from __future__ import annotations

import math
import sys
import traceback

from core import array_ops as A
from model import geom

ARRAY_NAMES = {"ARRAY", "AR"}
RECT_WORDS = {"R", "RECTANGULAR", "RETANGULAR"}
POLAR_WORDS = {"P", "POLAR"}
PATH_WORDS = {"PA", "PATH", "CAMINHO"}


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


class ArraySession:
    def __init__(self, cm):
        self.cm = cm
        self.ids, self.phase = [], "select"
        self.array_type = "rectangular"
        self.rows, self.cols = 3, 4
        self.row_dist, self.col_dist = 10.0, 10.0
        self.polar_count, self.polar_angle = 6, 360.0
        self.path_count = 5
        self.align_path = True

    def _sync(self):
        cm = self.cm
        cm._sel = set(self.ids)
        cm.adapter.set_selection(self.cm._sel)
        set_pick(cm, self.phase == "select")

    def prompt(self):
        if self.phase == "select":
            self.cm.cli.prompt("Select objects to array (ENTER para prosseguir):")
        elif self.array_type == "rectangular":
            self.cm.cli.prompt("Specify base point or [Rows/Cols/Spacing]:")
        elif self.array_type == "polar":
            self.cm.cli.prompt("Specify center point or [Count/Angle]:")
        elif self.array_type == "path":
            self.cm.cli.prompt("Select path (polilinha) or [Count/Align]:")

    def begin(self):
        cm = self.cm
        cm._cmd, cm._sel = "ARRAY", set()
        cm.state.begin_command("ARRAY")
        _log(cm, "Command: ARRAY")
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
                self.ids.append(eid)
                _log(cm, "%d objeto(s) selecionado(s)." % len(self.ids))
            return True
        
        elif self.array_type == "rectangular" and self.phase == "base":
            self.base_pt = q
            self.execute()
            return True
        
        elif self.array_type == "polar" and self.phase == "center":
            self.center_pt = q
            self.execute()
            return True
        
        elif self.array_type == "path" and self.phase == "path":
            tol = 6.0 * cm.viewport.units_per_pixel
            eid = cm.model.pick(q, tol)
            e = cm.model.entities.get(eid) if eid is not None else None
            if e is None or e.kind != "polyline":
                _log(cm, "Selecione uma POLYLINE como caminho.")
                return True
            self.path_pts = e.points
            self.execute()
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
                # Muda para configuração do tipo de array
                if self.array_type == "rectangular":
                    self.phase = "rect_config"
                elif self.array_type == "polar":
                    self.phase = "polar_config"
                elif self.array_type == "path":
                    self.phase = "path_config"
                self.prompt()
                return True
            return True
        
        if self.phase == "select":
            if u in RECT_WORDS:
                self.array_type = "rectangular"
                _log(cm, "Array RETANGULAR")
                self.prompt()
                return True
            if u in POLAR_WORDS:
                self.array_type = "polar"
                _log(cm, "Array POLAR")
                self.prompt()
                return True
            if u in PATH_WORDS:
                self.array_type = "path"
                _log(cm, "Array CAMINHO (ao longo de polilinha)")
                self.prompt()
                return True
            return False
        
        # Configuração retangular
        if self.phase == "rect_config":
            if u in ("ROWS", "LINHAS", "R"):
                # Próximo input será rows
                self.phase = "rect_rows"
                self.cm.cli.prompt("Number of rows <3>:")
                return True
            if u in ("COLS", "COLUNAS", "C"):
                self.phase = "rect_cols"
                self.cm.cli.prompt("Number of columns <4>:")
                return True
            if u in ("SPACING", "ESPAÇAMENTO", "S"):
                self.phase = "rect_spacing"
                self.cm.cli.prompt("Row spacing <10> <Col spacing <10>>:")
                return True
            if u in ("BASE", "B"):
                self.phase = "base"
                self.cm.cli.prompt("Specify base point:")
                return True
            if u in ("EXECUTE", "EXECUTAR", "OK", ""):
                self.phase = "base"
                self.cm.cli.prompt("Specify base point:")
                return True
            return False
        
        if self.phase == "rect_rows":
            v = num(t)
            if v is not None and v > 0:
                self.rows = int(v)
                self.phase = "rect_config"
                _log(cm, "Rows = %d" % self.rows)
                self.prompt()
                return True
            return False
        
        if self.phase == "rect_cols":
            v = num(t)
            if v is not None and v > 0:
                self.cols = int(v)
                self.phase = "rect_config"
                _log(cm, "Columns = %d" % self.cols)
                self.prompt()
                return True
            return False
        
        if self.phase == "rect_spacing":
            parts = [x for x in t.replace(",", " ").split() if x]
            vals = [num(x) for x in parts]
            if len(vals) >= 1 and vals[0] is not None:
                self.row_dist = vals[0]
            if len(vals) >= 2 and vals[1] is not None:
                self.col_dist = vals[1]
            self.phase = "rect_config"
            _log(cm, "Row spacing = %s, Col spacing = %s" % (fmt(self.row_dist), fmt(self.col_dist)))
            self.prompt()
            return True
        
        # Configuração polar
        if self.phase == "polar_config":
            if u in ("COUNT", "QUANTIDADE", "N", "ITEMS"):
                self.phase = "polar_count"
                self.cm.cli.prompt("Number of items <6>:")
                return True
            if u in ("ANGLE", "ÂNGULO", "A", "FILL"):
                self.phase = "polar_angle"
                self.cm.cli.prompt("Angle to fill <360>:")
                return True
            if u in ("CENTER", "CENTRO", "C"):
                self.phase = "center"
                self.cm.cli.prompt("Specify center point:")
                return True
            if u in ("EXECUTE", "EXECUTAR", "OK", ""):
                self.phase = "center"
                self.cm.cli.prompt("Specify center point:")
                return True
            return False
        
        if self.phase == "polar_count":
            v = num(t)
            if v is not None and v >= 2:
                self.polar_count = int(v)
                self.phase = "polar_config"
                _log(cm, "Items = %d" % self.polar_count)
                self.prompt()
                return True
            return False
        
        if self.phase == "polar_angle":
            v = num(t)
            if v is not None:
                self.polar_angle = v
                self.phase = "polar_config"
                _log(cm, "Angle fill = %s" % fmt(self.polar_angle))
                self.prompt()
                return True
            return False
        
        # Configuração path
        if self.phase == "path_config":
            if u in ("COUNT", "QUANTIDADE", "N", "ITEMS"):
                self.phase = "path_count"
                self.cm.cli.prompt("Number of items <5>:")
                return True
            if u in ("ALIGN", "ALINHAR"):
                self.align_path = not self.align_path
                _log(cm, "Align = %s" % ("ON" if self.align_path else "OFF"))
                self.prompt()
                return True
            if u in ("PATH", "CAMINHO", "P"):
                self.phase = "path"
                self.cm.cli.prompt("Select path (polilinha):")
                return True
            if u in ("EXECUTE", "EXECUTAR", "OK", ""):
                self.phase = "path"
                self.cm.cli.prompt("Select path (polilinha):")
                return True
            return False
        
        if self.phase == "path_count":
            v = num(t)
            if v is not None and v >= 2:
                self.path_count = int(v)
                self.phase = "path_config"
                _log(cm, "Items = %d" % self.path_count)
                self.prompt()
                return True
            return False
        
        # Execução
        if self.phase == "base":
            # Tenta interpretar como coordenada
            parts = [x for x in t.replace(",", " ").split() if x]
            vals = [num(x) for x in parts]
            if len(vals) >= 2 and all(v is not None for v in vals[:2]):
                self.base_pt = (vals[0], vals[1])
                self.execute()
                return True
            return False
        
        if self.phase == "center":
            parts = [x for x in t.replace(",", " ").split() if x]
            vals = [num(x) for x in parts]
            if len(vals) >= 2 and all(v is not None for v in vals[:2]):
                self.center_pt = (vals[0], vals[1])
                self.execute()
                return True
            return False
        
        if self.phase == "path":
            # Já tratado em on_point
            return False
        
        return False

    def execute(self):
        cm = self.cm
        if not self.ids:
            _log(cm, "Nenhum objeto selecionado.")
            self._finish()
            return
        
        entities = [cm.model.entities[eid] for eid in self.ids if eid in cm.model.entities]
        if not entities:
            _log(cm, "Objetos invalidos.")
            self._finish()
            return
        
        cm.push_undo()
        
        try:
            if self.array_type == "rectangular":
                new_entities = A.array_rectangular(entities, self.base_pt, self.rows, self.cols, self.row_dist, self.col_dist)
            elif self.array_type == "polar":
                new_entities = A.array_polar(entities, self.center_pt, self.polar_count, self.polar_angle)
            elif self.array_type == "path":
                new_entities = A.array_path(entities, self.path_pts, self.path_count, self.align_path)
            else:
                new_entities = []
        except Exception as exc:
            sys.stderr.write(traceback.format_exc())
            _log(cm, "Erro ao criar array: %s" % exc)
            self._finish()
            return
        
        if not new_entities:
            _log(cm, "Nenhuma copia criada.")
            self._finish()
            return
        
        old_layer = cm.model.current_layer
        for e in new_entities:
            cm.model.current_layer = e.layer
            if e.kind == "line":
                aid = cm.model.line(e.points[0], e.points[1])
            elif e.kind == "circle":
                aid = cm.model.circle(e.points[0], e.radius)
            elif e.kind == "arc":
                aid = cm.model.arc(*e.points)
            elif e.kind == "polyline":
                aid = cm.model.polyline(e.points, closed=e.closed)
            elif e.kind == "text":
                aid = cm.model.text(e.points[0], e.text, e.height, e.rotation)
            else:
                continue
            cm.adapter.add(aid)
        cm.model.current_layer = old_layer
        
        _log(cm, "ARRAY %s: %d copia(s) criada(s)." % (self.array_type.upper(), len(new_entities)))
        self._finish()

    def _finish(self):
        self.cm._finish()


def _patch_shapes():
    from core import preview_shapes as PS
    if getattr(PS, "_ary_patched", False):
        return
    orig = PS.shapes

    def shapes(cmd, step, pts, cur, base=None):
        if cmd == "ARRAY":
            if len(pts) >= 1:
                return [("point", pts[-1], "rubber")]
        return orig(cmd, step, pts, cur, base)
    PS.shapes = shapes
    PS._ary_patched = True


def install(win):
    try:
        cm = win.commands
        if getattr(cm, "_ary_installed", False):
            return
        cm._ary_installed, cm._ay = True, None
        o_start, o_submit, o_point = cm.start, cm.submit, cm.on_point
        o_confirm, o_finish = cm._confirm_command, cm._finish

        def active():
            return cm._ay if cm._cmd == "ARRAY" and cm._ay is not None else None

        def start(token):
            parts = (token or "").strip().split(None, 1)
            h = parts[0].upper() if parts else ""
            rest = parts[1].strip() if len(parts) > 1 else ""
            if h in ARRAY_NAMES:
                cm.cancel(silent=True)
                s = cm._ay = ArraySession(cm)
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
            cm._ay = None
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
        print("VitaCAD: comando ARRAY indisponivel:", exc)