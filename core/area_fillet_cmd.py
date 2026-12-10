from __future__ import annotations
import math
import sys
import traceback

from core import area_fillet_ops as O

AREA_NAMES = {"AREA", "AREACALC", "AA"}
FILLET_NAMES = {"FILLET", "F", "CONCORD"}
OBJ_WORDS = {"O", "OBJECT", "OBJETO"}
ADD_WORDS = {"A", "ADD", "ADICIONAR", "SOMAR"}
SUB_WORDS = {"S", "SUBTRACT", "SUBTRAIR"}
RAD_WORDS = {"R", "RADIUS", "RAIO"}
UNDO_WORDS = {"U", "UNDO", "DESFAZER"}
CLOSE_WORDS = {"C", "CLOSE", "FECHAR"}
ALL_WORDS = {"ALL", "TODOS"}
SIGN = {"new": 1.0, "add": 1.0, "sub": -1.0}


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


class AreaSession:
    def __init__(self, cm):
        self.cm = cm
        self.mode, self.phase, self.pts, self.total, self.n = "new", "start", [], 0.0, 0

    def _sync(self):
        cm = self.cm
        cm._pts = [mkpt(*p) for p in self.pts]
        cm._step = 0 if self.phase == "object" else 1
        try:
            cm.state.base_point = mkpt(*self.pts[-1]) if self.pts else None
        except Exception:
            pass
        set_pick(cm, self.phase == "object")

    def prompt(self):
        tag = {"add": "(ADD) ", "sub": "(SUBTRACT) "}.get(self.mode, "")
        if self.phase == "start":
            opts = {"new": "Object/Add area/Subtract area", "add": "Object/Subtract area", "sub": "Object/Add area"}[self.mode]
            msg = tag + "Specify first corner point or [%s]:" % opts
        elif self.phase == "points":
            msg = tag + "Specify next corner point or [Undo/Close] (ENTER = calcular):"
        else:
            msg = tag + "Select objects (clique, janela ou ALL; ENTER = calcular):"
        self.cm.cli.prompt(msg)

    def begin(self):
        cm = self.cm
        cm._cmd, cm._sel = "AREACALC", set()
        cm.state.begin_command("AREACALC")
        _log(cm, "Command: AREACALC")
        self._sync()
        self.prompt()

    def _to_object(self, select_all=False):
        cm = self.cm
        self.phase, self.pts = "object", []
        cm._sel = set()
        if select_all:
            cm._sel = {i for i, e in cm.model.entities.items() if e.kind in ("polyline", "circle", "hatch")}
            _log(cm, "%d found" % len(cm._sel))
        cm.adapter.set_selection(cm._sel)
        self._sync()
        self.prompt()

    def on_point(self, p):
        if self.phase == "object":
            return False
        q = xy(p)
        if self.pts and math.hypot(q[0] - self.pts[-1][0], q[1] - self.pts[-1][1]) < 1e-9:
            return True
        self.pts.append(q)
        self.phase = "points"
        self._sync()
        self.prompt()
        return True

    def submit(self, text):
        cm = self.cm
        t = (text or "").strip()
        u = t.upper()
        if not t:
            self.confirm()
            return True
        if self.phase == "object":
            if u in ALL_WORDS:
                self._to_object(True)
            else:
                _log(cm, "Selecione por clique, janela ou ALL; ENTER calcula.")
            return True
        if self.phase == "points":
            if u in UNDO_WORDS:
                if self.pts:
                    self.pts.pop()
                self.phase = "points" if self.pts else "start"
                self._sync()
                _log(cm, "Ultimo vertice removido (%d restante(s))." % len(self.pts))
                self.prompt()
                return True
            if u in CLOSE_WORDS:
                self.confirm()
                return True
            return False
        if u in OBJ_WORDS:
            self._to_object(False)
            return True
        if u in ALL_WORDS:
            self._to_object(True)
            return True
        if u in ADD_WORDS or u in SUB_WORDS:
            self.mode = "add" if u in ADD_WORDS else "sub"
            _log(cm, "Modo %s: as areas medidas serao %s ao total." % ("ADICIONAR" if self.mode == "add" else "SUBTRAIR",
                                                                   "somadas" if self.mode == "add" else "subtraidas"))
            self.prompt()
            return True
        return False

    def confirm(self):
        cm = self.cm
        if self.phase == "points":
            if len(self.pts) < 3:
                _log(cm, "Sao necessarios pelo menos 3 vertices (U desfaz o ultimo).")
                return
            self._report(O.poly_area(self.pts), O.poly_perimeter(self.pts, True), len(self.pts), "vertices")
            return
        if self.phase == "object":
            if not cm._sel:
                _log(cm, "Nothing selected.")
                return
            a, p, n = O.area_of_entities(cm.model, cm._sel)
            if n == 0:
                _log(cm, "Nenhum objeto fechado na selecao (use polilinha fechada, circulo ou hachura).")
                return
            self._report(a, p, n, "objetos fechados")
            return
        if self.n:
            cm._finish("Area total acumulada = %s m2 (%s ha)  |  %d medicao(oes)" % (fmt(self.total), fmt(self.total / 10000.0), self.n))
        else:
            cm._finish()

    def _report(self, a, p, n, unit):
        cm = self.cm
        msg = "Area = %s m2 (%s ha)  |  Perimetro = %s m  |  %s: %d" % (fmt(a), fmt(a / 10000.0), fmt(p), unit, n)
        if self.mode == "new":
            cm._finish(msg)
            return
        self.total += SIGN[self.mode] * a
        self.n += 1
        _log(cm, msg + ("  (somada)" if self.mode == "add" else "  (subtraida)"))
        _log(cm, "Area total acumulada = %s m2 (%s ha)" % (fmt(self.total), fmt(self.total / 10000.0)))
        self.pts, self.phase = [], "start"
        cm._sel = set()
        cm.adapter.set_selection(set())
        self._sync()
        self.prompt()


class FilletSession:
    def __init__(self, cm):
        self.cm = cm
        self.ids, self.picks, self.lines, self.phase = [], [], [], "pick"

    def radius(self):
        return getattr(self.cm, "_fillet_radius", None)

    def _sync(self):
        cm = self.cm
        cm._pts = [mkpt(*p) for ln in self.lines for p in ln]
        cm._step = len(self.ids) if self.phase == "pick" else 2
        set_pick(cm, self.phase == "pick")
        cm.adapter.set_selection(set(self.ids))

    def prompt(self):
        r = self.radius()
        rt = "R=" + fmt(r if r is not None else 0.0)
        if self.phase == "pick":
            self.cm.cli.prompt(["Select first line or [Radius] <%s>:", "Select second line or [Radius] <%s>:"][min(len(self.ids), 1)] % rt)
        else:
            self.cm.cli.prompt("Specify fillet radius <%s>:" % fmt(r if r is not None else 0.0))

    def begin(self):
        cm = self.cm
        cm._cmd, cm._sel = "FILLET", set()
        cm.state.begin_command("FILLET")
        _log(cm, "Command: FILLET")
        self._sync()
        self.prompt()

    def on_point(self, p):
        cm = self.cm
        if self.phase == "radius":
            _log(cm, "Digite o raio (numero) ou ENTER para aceitar o valor entre <>.")
            return True
        q = xy(p)
        tol = 6.0 * cm.viewport.units_per_pixel
        eid = cm.model.pick(q, tol)
        e = cm.model.entities.get(eid) if eid is not None else None
        if e is None or e.kind != "line":
            _log(cm, "Selecione uma LINE.")
            return True
        if hasattr(cm.model, "is_editable") and not cm.model.is_editable(e):
            _log(cm, "Linha em camada bloqueada ou oculta.")
            return True
        if eid in self.ids:
            _log(cm, "Selecione uma segunda linha diferente da primeira.")
            return True
        self.ids.append(eid)
        self.picks.append(q)
        self.lines.append((tuple(e.points[0]), tuple(e.points[1])))
        if len(self.ids) == 2 and self.radius() is None:
            self.phase = "radius"
        self._sync()
        if len(self.ids) == 2 and self.phase == "pick":
            self.execute(self.radius())
        else:
            self.prompt()
        return True

    def submit(self, text):
        cm = self.cm
        t = (text or "").strip()
        u = t.upper()
        if not t:
            self.confirm()
            return True
        if u in RAD_WORDS:
            self.phase = "radius"
            self._sync()
            self.prompt()
            return True
        v = num(t)
        if v is None:
            _log(cm, "Selecione uma LINE ou digite R para definir o raio.")
            return True
        if v < 0:
            _log(cm, "O raio nao pode ser negativo.")
            return True
        cm._fillet_radius = v
        if self.phase == "radius" and len(self.ids) == 2:
            self.execute(v)
            return True
        self.phase = "pick"
        self._sync()
        _log(cm, "Raio = %s." % fmt(v))
        self.prompt()
        return True

    def confirm(self):
        cm = self.cm
        if self.phase == "radius":
            r = self.radius()
            r = 0.0 if r is None else r
            cm._fillet_radius = r
            if len(self.ids) == 2:
                self.execute(r)
            else:
                self.phase = "pick"
                self._sync()
                self.prompt()
            return
        cm._finish()

    def execute(self, r):
        cm = self.cm
        r = 0.0 if r is None else float(r)
        cm._fillet_radius = r
        e1, e2 = cm.model.entities.get(self.ids[0]), cm.model.entities.get(self.ids[1])
        if e1 is None or e2 is None:
            cm._finish()
            return
        res = O.fillet_lines((e1.points[0], e1.points[1]), self.picks[0], (e2.points[0], e2.points[1]), self.picks[1], r)
        err = res.get("error")
        if err:
            cm._finish({"paralelas": "Fillet impossivel: as linhas sao paralelas (sem interseccao).",
                        "degenerada": "Fillet impossivel: a linha ficaria com comprimento zero.",
                        "angulo": "Fillet impossivel: angulo degenerado entre as linhas.",
                        "grande": "Fillet impossivel: o raio e grande demais para os trechos selecionados."}.get(err, "Fillet impossivel."))
            return
        cm.push_undo()
        e1.points, e2.points = [tuple(p) for p in res["line1"]], [tuple(p) for p in res["line2"]]
        new_ids = []
        if res["arc"] is not None:
            aid = cm.model.arc(*res["arc"])
            ent = cm.model.entities[aid]
            ent.layer = e1.layer
            for attr in ("color", "linetype", "lineweight"):
                if hasattr(e1, attr) and hasattr(ent, attr):
                    setattr(ent, attr, getattr(e1, attr))
            new_ids.append(aid)
        for i in (self.ids[0], self.ids[1], *new_ids):
            cm.adapter.add(i)
        if res["arc"] is None:
            cm._finish("FILLET R=0: linhas unidas no canto E=%s N=%s" % (fmt(res["corner"][0]), fmt(res["corner"][1])))
        else:
            cm._finish("FILLET R=%s  tangente=%s  delta=%.2f graus" % (fmt(r), fmt(res["tangent"]), res["delta_deg"]))


# ---------- fantasma (preview) ----------
def area_prims(pts, cur):
    pts = [tuple(p) for p in (pts or [])]
    if not pts:
        return []
    out = [("poly", pts, "fixed")] if len(pts) > 1 else []
    if cur is None:
        return out
    out.append(("line", pts[-1], tuple(cur), "rubber"))
    if len(pts) >= 2:
        out.append(("line", tuple(cur), pts[0], "aux"))
    allp = pts + [tuple(cur)]
    if len(allp) >= 3:
        out.append(("label", tuple(cur), "A = %s m2   P = %s m" % (fmt(O.poly_area(allp)), fmt(O.poly_perimeter(allp, True)))))
    return out


def fillet_prims(pts):
    pts = [tuple(p) for p in (pts or [])]
    return [("line", pts[i], pts[i + 1], "rubber") for i in range(0, len(pts) - 1, 2)]


def _patch_shapes():
    from core import preview_shapes as PS
    if getattr(PS, "_afc_patched", False):
        return
    orig = PS.shapes

    def shapes(cmd, step, pts, cur, base=None):
        if cmd == "FILLET":
            return fillet_prims(pts)
        if cmd == "AREACALC":
            return area_prims(pts, cur)
        return orig(cmd, step, pts, cur, base)
    PS.shapes = shapes
    PS._afc_patched = True


def install(win):
    try:
        cm = win.commands
        if getattr(cm, "_afc_installed", False):
            return
        cm._afc_installed, cm._ar, cm._fi = True, None, None
        o_start, o_submit, o_point = cm.start, cm.submit, cm.on_point
        o_confirm, o_finish, o_sel = cm._confirm_command, cm._finish, cm.on_selection

        def active():
            if cm._cmd == "AREACALC" and cm._ar is not None:
                return cm._ar
            if cm._cmd == "FILLET" and cm._fi is not None:
                return cm._fi
            return None

        def start(token):
            parts = (token or "").strip().split(None, 1)
            h = parts[0].upper() if parts else ""
            rest = parts[1].strip() if len(parts) > 1 else ""
            if h in AREA_NAMES:
                cm.cancel(silent=True)
                s = cm._ar = AreaSession(cm)
                s.begin()
            elif h in FILLET_NAMES:
                cm.cancel(silent=True)
                s = cm._fi = FilletSession(cm)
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
                s.confirm()
                return
            o_confirm()

        def finish(msg=None):
            cm._ar = cm._fi = None
            set_pick(cm, False)
            o_finish(msg)

        def on_selection(rect, crossing):
            if cm._cmd == "AREACALC" and cm._ar is not None and cm._ar.phase != "object":
                _log(cm, "Selecao por janela so no modo Object (digite O).")
                return
            if cm._cmd == "FILLET" and cm._fi is not None:
                _log(cm, "FILLET: selecione as linhas por clique.")
                return
            o_sel(rect, crossing)
        vp, cli = win.viewport, win.cli
        for sig, old, new in ((vp.point_clicked, o_point, on_point), (cli.command_submitted, o_submit, submit),
                              (vp.selection_requested, o_sel, on_selection)):
            try:
                sig.disconnect(old)
            except (TypeError, RuntimeError):
                pass
            sig.connect(new)
        cm.start, cm.submit, cm.on_point, cm._confirm_command, cm._finish, cm.on_selection = (
            start, submit, on_point, confirm_cmd, finish, on_selection)
        _patch_shapes()
    except Exception as exc:
        try:
            sys.stderr.write(traceback.format_exc())
        except BaseException:
            pass
        print("VitaCAD: AREA/FILLET indisponivel:", exc)
