"""VitaCAD - CHAMFER command (chanfro entre duas linhas/polilinhas)."""
from __future__ import annotations

import math
import sys
import traceback

from core import chamfer_ops as C
from model import geom

CHAMFER_NAMES = {"CHAMFER", "CHA", "CHANFRO"}
DIST_WORDS = {"D", "DISTANCE", "DISTANCIA", "D1", "D2"}
MULTIPLE_WORDS = {"M", "MULTIPLE", "MULTIPLO"}
POLYLINE_WORDS = {"P", "POLYLINE", "POLI", "POLILINHA"}
TRIM_WORDS = {"T", "TRIM", "APARAR"}
UNDO_WORDS = {"U", "UNDO", "DESFAZER"}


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
    if v is None:
        return ""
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


class ChamferSession:
    def __init__(self, cm):
        self.cm = cm
        self.ids, self.picks, self.lines, self.phase = [], [], [], "pick"
        self.dist1, self.dist2 = 0.0, 0.0
        self.trim_mode = True
        self.multiple = False

    def _sync(self):
        cm = self.cm
        cm._pts = [mkpt(*p) for ln in self.lines for p in ln]
        cm._step = len(self.ids) if self.phase == "pick" else 2
        set_pick(cm, self.phase == "pick")
        cm.adapter.set_selection(set(self.ids))

    def prompt(self):
        r1 = fmt(self.dist1) if self.dist1 is not None else ""
        r2 = fmt(self.dist2) if self.dist2 is not None else ""
        if self.phase == "pick":
            self.cm.cli.prompt(["Select first line or [Distance/Trim/Multiple] <D1=%s D2=%s>:" % (r1, r2),
                                "Select second line or [Distance/Trim/Multiple] <D1=%s D2=%s>:" % (r1, r2)][min(len(self.ids), 1)])
        else:
            d1_str = "%.4f" % self.dist1 if self.dist1 is not None else ""
            self.cm.cli.prompt("Specify chamfer distance 1 <%s>:" % d1_str)

    def begin(self):
        cm = self.cm
        cm._cmd, cm._sel = "CHAMFER", set()
        cm.state.begin_command("CHAMFER")
        _log(cm, "Command: CHAMFER")
        self._sync()
        self.prompt()

    def on_point(self, p):
        cm = self.cm
        if self.phase == "dist":
            _log(cm, "Digite a distancia (numero) ou ENTER para aceitar o valor entre <>.")
            return True
        q = xy(p)
        tol = 6.0 * cm.viewport.units_per_pixel
        eid = cm.model.pick(q, tol)
        e = cm.model.entities.get(eid) if eid is not None else None
        if e is None or e.kind not in ("line", "polyline"):
            _log(cm, "Selecione uma LINE ou POLYLINE.")
            return True
        if len(self.ids) == 0:
            self.ids.append(eid)
            self.picks.append(q)
            self.lines.append(e.points)
        else:
            # Verifica se é mesma entidade
            if eid == self.ids[0]:
                _log(cm, "Nao pode chanfrar a mesma entidade.")
                return True
            # Verifica compatibilidade
            e1 = cm.model.entities.get(self.ids[0])
            if e1.kind != e.kind and not (e1.kind in ("line", "polyline") and e.kind in ("line", "polyline")):
                _log(cm, "Entidades incompativeis para CHAMFER.")
                return True
            self.ids.append(eid)
            self.picks.append(q)
            self.lines.append(e.points)
            self.execute()
        return True

    def submit(self, text):
        cm = self.cm
        t = (text or "").strip()
        u = t.upper()
        if not t:
            if self.phase == "dist":
                # Aceita valor padrão
                if self.dist1 is None:
                    self.dist1 = 0.0
                if self.dist2 is None:
                    self.dist2 = self.dist1
                self.phase = "pick"
                self._sync()
                self.prompt()
                return True
            if self.phase == "pick":
                self.confirm()
                return True
            return True
        if self.phase == "dist":
            v = num(t)
            if v is None:
                _log(cm, "Valor numerico invalido.")
                return True
            if self.dist1 is None:
                self.dist1 = v
            elif self.dist2 is None:
                self.dist2 = v
                # Auto-transition to pick after both distances entered
                self.phase = "pick"
                self._sync()
            self.prompt()
            return True
        
        if u in DIST_WORDS:
            self.phase = "dist"
            self.dist1 = self.dist2 = None
            self.prompt()
            return True
        if u in TRIM_WORDS:
            self.trim_mode = not self.trim_mode
            _log(cm, "Trim mode: %s" % ("ON" if self.trim_mode else "OFF"))
            self.prompt()
            return True
        if u in MULTIPLE_WORDS:
            self.multiple = not self.multiple
            _log(cm, "Multiple mode: %s" % ("ON" if self.multiple else "OFF"))
            self.prompt()
            return True
        if u in UNDO_WORDS:
            if self.ids:
                self.ids.pop()
                self.picks.pop()
                self.lines.pop()
            self._sync()
            self.prompt()
            return True
        
        # Tenta interpretar como distância
        v = num(t)
        if v is not None:
            if self.dist1 is None:
                self.dist1 = v
            elif self.dist2 is None:
                self.dist2 = v
            else:
                self.dist1 = v
            self.prompt()
            return True
        
        return False

    def execute(self):
        cm = self.cm
        if len(self.ids) != 2:
            self.confirm()
            return
        
        e1 = cm.model.entities.get(self.ids[0])
        e2 = cm.model.entities.get(self.ids[1])
        if e1 is None or e2 is None:
            self.confirm()
            return
        
        d1 = self.dist1 if self.dist1 is not None else 0.0
        d2 = self.dist2 if self.dist2 is not None else d1
        
        try:
            if e1.kind == "line" and e2.kind == "line":
                res = C.chamfer_lines(e1.points, self.picks[0], e2.points, self.picks[1], d1, d2)
            elif e1.kind == "polyline" and e2.kind == "polyline":
                res = C.chamfer_polyline_polyline(e1.points, self.picks[0], e2.points, self.picks[1], d1, d2)
            else:
                # line + polyline
                if e1.kind == "line":
                    res = C.chamfer_line_polyline(e1.points, self.picks[0], e2.points, self.picks[1], d1, d2)
                else:
                    res = C.chamfer_line_polyline(e2.points, self.picks[1], e1.points, self.picks[0], d2, d1)
        except Exception as exc:
            sys.stderr.write(traceback.format_exc())
            _log(cm, "Erro ao calcular chanfro: %s" % exc)
            self.confirm()
            return
        
        err = res.get("error")
        if err:
            msgs = {
                "paralelas": "Chanfro impossivel: as linhas sao paralelas.",
                "degenerada": "Chanfro impossivel: geometria degenerada.",
                "grande": "Chanfro impossivel: distancia grande demais para os trechos selecionados."
            }
            cm._finish(msgs.get(err, "Chanfro impossivel."))
            return
        
        cm.push_undo()
        
        # Atualiza primeira entidade
        if e1.kind == "line":
            e1.points = res["line1"]
        else:
            # Polilinha: substitui segmento
            self.replace_polyline_segment(e1, res["line1"])
        cm.adapter.add(e1.id)
        
        # Atualiza segunda entidade
        if e2.kind == "line":
            e2.points = res["line2"]
        else:
            self.replace_polyline_segment(e2, res["line2"])
        cm.adapter.add(e2.id)
        
        # Adiciona linha de chanfro (se houver)
        if res.get("chamfer"):
            old_layer = cm.model.current_layer
            cm.model.current_layer = e1.layer
            aid = cm.model.line(res["chamfer"][0], res["chamfer"][1])
            cm.model.current_layer = old_layer
            cm.adapter.add(aid)
            _log(cm, "CHAMFER: D1=%s D2=%s  chanfro criado (ID=%d)" % (fmt(d1), fmt(d2), aid))
        else:
            _log(cm, "CHAMFER: D1=%s D2=%s  linhas unidas no canto" % (fmt(d1), fmt(d2)))
        
        if self.multiple:
            # Reseta para próximo par
            self.ids, self.picks, self.lines = [], [], []
            self._sync()
            self.prompt()
        else:
            self.confirm()

    def replace_polyline_segment(self, poly_entity, new_seg):
        """Substitui o segmento da polilinha mais próximo do pick pelo novo segmento."""
        # Simplificado: substitui todo o segmento mais próximo
        best_i = -1
        best_dist = float('inf')
        pick = self.picks[0] if self.ids.index(poly_entity.id) == 0 else self.picks[1]
        for i in range(len(poly_entity.points) - 1):
            d = geom.seg_distance(pick, poly_entity.points[i], poly_entity.points[i + 1])
            if d < best_dist:
                best_dist = d
                best_i = i
        if best_i >= 0:
            # Substitui os dois pontos do segmento pelos dois pontos do chanfro
            poly_entity.points[best_i:best_i + 2] = list(new_seg)

    def confirm(self):
        self.cm._finish()

    def _finish(self):
        self.cm._finish()


def _patch_shapes():
    from core import preview_shapes as PS
    if getattr(PS, "_chf_patched", False):
        return
    orig = PS.shapes

    def shapes(cmd, step, pts, cur, base=None):
        if cmd == "CHAMFER":
            if len(pts) >= 2:
                return [("line", pts[-2], pts[-1], "rubber")]
        return orig(cmd, step, pts, cur, base)
    PS.shapes = shapes
    PS._chf_patched = True


def install(win):
    try:
        cm = win.commands
        if getattr(cm, "_chf_installed", False):
            return
        cm._chf_installed, cm._ch = True, None
        o_start, o_submit, o_point = cm.start, cm.submit, cm.on_point
        o_confirm, o_finish = cm._confirm_command, cm._finish

        def active():
            return cm._ch if cm._cmd == "CHAMFER" and cm._ch is not None else None

        def start(token):
            parts = (token or "").strip().split(None, 1)
            h = parts[0].upper() if parts else ""
            rest = parts[1].strip() if len(parts) > 1 else ""
            if h in CHAMFER_NAMES:
                cm.cancel(silent=True)
                s = cm._ch = ChamferSession(cm)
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
            cm._ch = None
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
        print("VitaCAD: comando CHAMFER indisponivel:", exc)