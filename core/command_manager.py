"""VitaCAD - maquina de estados base dos comandos."""
from __future__ import annotations

import math

from PySide6.QtCore import QObject, QPointF, QRectF, Qt, Signal

from cad_viewport import cad_pen
from core import dxf
from core.coordinates import CoordinateError, parse
from model import dimension as dim_mod
from model import geom
from model.cad_model import Entity

ALIASES = {
    "L": "LINE", "LINE": "LINE", "PL": "PLINE", "PLINE": "PLINE",
    "C": "CIRCLE", "CIRCLE": "CIRCLE", "REC": "RECTANG", "RECTANG": "RECTANG",
    "A": "ARC", "ARC": "ARC", "H": "HATCH", "HATCH": "HATCH", "BH": "HATCH",
    "E": "ERASE", "ERASE": "ERASE", "DEL": "ERASE",
    "M": "MOVE", "MOVE": "MOVE", "CO": "COPY", "CP": "COPY", "COPY": "COPY",
    "RO": "ROTATE", "ROTATE": "ROTATE", "DI": "DIST", "DIST": "DIST",
    "MI": "MIRROR", "MIRROR": "MIRROR", "O": "OFFSET", "OFFSET": "OFFSET",
    "TR": "TRIM", "TRIM": "TRIM", "EX": "EXTEND", "EXTEND": "EXTEND",
    "Z": "ZOOM", "ZOOM": "ZOOM", "U": "UNDO", "UNDO": "UNDO", "REDO": "REDO",
    "RE": "REGEN", "REGEN": "REGEN",
    "DIM": "DIMLINEAR", "DLI": "DIMLINEAR", "DIMLINEAR": "DIMLINEAR",
    "DAL": "DIMALIGNED", "DIMALIGNED": "DIMALIGNED",
    "DRA": "DIMRADIUS", "DIMRADIUS": "DIMRADIUS",
    "DDI": "DIMDIAMETER", "DIMDIAMETER": "DIMDIAMETER",
    "DXFIN": "DXFIN", "OPEN": "DXFIN", "DXFOUT": "DXFOUT",
    "SAVEAS": "DXFOUT", "SAVE": "DXFOUT",
    "HGEOHNOR": "HGEOHNOR",
    # Aliases AutoCAD ausentes - registrados por decisao do usuario
    "D": "DIMSTYLE", "DIMSTYLE": "DIMSTYLE",
    "P": "PAN", "PAN": "PAN",
    "Q": "QSAVE", "QSAVE": "QSAVE",
    "AP": "APPLOAD", "APPLOAD": "APPLOAD",
    # Help
    "HELP": "HELP", "AJUDA": "HELP", "?": "HELP",
    "PROJECTMODE": "PROJECTMODE", "MODOPROJETO": "PROJECTMODE",
    "CERTIFICACAO": "CERTIFICACAO",
    "ANUENCIA": "ANUENCIA",
    "TRAFEGO": "TRAFEGO",
}
UNSUPPORTED: set[str] = set()
SELECT_CMDS = {"ERASE", "MOVE", "COPY", "ROTATE", "MIRROR", "TRIM", "EXTEND"}
LINEAR_DIMS = {"DIMLINEAR", "DIMALIGNED"}
RADIAL_DIMS = {"DIMRADIUS", "DIMDIAMETER"}

PROMPTS = {
    ("LINE", 0): "Specify first point:", ("LINE", 1): "Specify next point or [Undo]:",
    ("PLINE", 0): "Specify start point:", ("PLINE", 1): "Specify next point or [Undo/Close]:",
    ("CIRCLE", 0): "Specify center point:", ("CIRCLE", 1): "Specify radius of circle:",
    ("RECTANG", 0): "Specify first corner point:", ("RECTANG", 1): "Specify other corner point:",
    ("DIST", 0): "Specify first point:", ("DIST", 1): "Specify second point:",
    ("MOVE", 1): "Specify base point:", ("MOVE", 2): "Specify second point:",
    ("COPY", 1): "Specify base point:", ("COPY", 2): "Specify second point:",
    ("ROTATE", 1): "Specify base point:", ("ROTATE", 2): "Specify rotation angle:",
    ("ZOOM", 0): "Specify corner or [All/Extents/Previous]:", ("ZOOM", 1): "Specify opposite corner:",
    ("ARC", 0): "Specify start point of arc:", ("ARC", 1): "Specify second point of arc:",
    ("ARC", 2): "Specify end point of arc:",
    ("MIRROR", 1): "Specify first point of mirror line:",
    ("MIRROR", 2): "Specify second point of mirror line:",
    ("MIRROR", 3): "Erase source objects? [Yes/No] <N>:",
    ("OFFSET", 0): "Specify offset distance or [2 points]:", ("OFFSET", 1): "Specify second point:",
    ("OFFSET", 2): "Select object to offset:", ("OFFSET", 3): "Specify point on side to offset:",
    ("TRIM", 1): "Select object to trim:", ("EXTEND", 1): "Select object to extend:",
    ("HATCH", 0): "Pick internal point or [Solid/Lines/Angle/Spacing/Select]:",
    ("HATCH", 1): "Specify hatch angle:", ("HATCH", 2): "Specify hatch spacing:",
    ("HATCH", 3): "Select boundary objects (Enter aplica):",
    ("DIMLINEAR", 0): "Specify first extension line origin:",
    ("DIMLINEAR", 1): "Specify second extension line origin:",
    ("DIMLINEAR", 2): "Specify dimension line location:",
    ("DIMALIGNED", 0): "Specify first extension line origin:",
    ("DIMALIGNED", 1): "Specify second extension line origin:",
    ("DIMALIGNED", 2): "Specify dimension line location:",
    ("DIMRADIUS", 0): "Select arc or circle:", ("DIMRADIUS", 1): "Specify dimension line location:",
    ("DIMDIAMETER", 0): "Select arc or circle:", ("DIMDIAMETER", 1): "Specify dimension line location:",
}


def _t(p):
    return p.x(), p.y()


class CommandManager(QObject):
    request_import = Signal()
    request_export = Signal()

    def __init__(self, state, model, adapter, scene, viewport, cli):
        super().__init__()
        self.state, self.model, self.adapter = state, model, adapter
        self.scene, self.viewport, self.cli = scene, viewport, cli
        self._cmd = None
        self._step = 0
        self._pts = []
        self._sel = set()
        self._preview = []
        self._undo = []
        self._redo = []
        self._off_dist = None
        self._off_a = None
        self._off_target = None
        self._mirror_p1 = None
        self._hatch_pattern = "LINES"
        self._hatch_angle = 45.0
        self._hatch_spacing = 5.0
        self._dim_target = None
        viewport.coordinates_changed.connect(lambda x, y: self._update_preview())

    def push_undo(self):
        self._push_undo()

    def pop_undo(self):
        if self._undo:
            self._undo.pop()

    def start(self, token):
        name = ALIASES.get((token or "").strip().upper())
        if not name:
            self.cli.log(f'Unknown command "{token}". Press F1 for help.')
            return
        if name in UNSUPPORTED:
            self.cli.log(f"{name}: nao implementado.")
            return
        if name == "DXFIN":
            self.request_import.emit()
            return
        if name == "DXFOUT":
            self.request_export.emit()
            return
        if name == "UNDO":
            self.undo()
            return
        if name == "REDO":
            self.redo()
            return
        if name == "REGEN":
            self.adapter.rebuild()
            self.cli.log("Regenerating model.")
            return
        if name == "HELP":
            from core.help import get_help
            out = get_help()
            for line in out:
                self.cli.log(line)
            return
        if name == "PROJECTMODE":
            self._handle_projectmode(token)
            return
        if name == "CERTIFICACAO":
            self._handle_certificacao(token)
            return
        if name == "TRAFEGO":
            self._handle_trafego(token)
            return
        self.cancel(silent=True)
        self._cmd, self._step, self._pts, self._sel = name, 0, [], set()
        self.state.begin_command(name)
        self.cli.log(f"Command: {name}")
        self._prompt()

    def _prompt(self):
        if self._cmd in SELECT_CMDS and self._step == 0:
            self.cli.prompt("Select objects:")
        else:
            self.cli.prompt(PROMPTS.get((self._cmd, self._step), "Specify point:"))

    def _finish(self, msg=None):
        self._clear_preview()
        self._cmd, self._step, self._pts, self._sel = None, 0, [], set()
        self._off_dist = self._off_a = self._off_target = None
        self._mirror_p1 = self._dim_target = None
        self.adapter.set_selection([])
        self.state.end_command()
        if msg:
            self.cli.log(msg)
        self.cli.prompt("Command:")

    def cancel(self, silent=False):
        self._finish(None if silent else "*Cancel*")

    def repeat_last(self):
        if self.state.last_command:
            self.start(self.state.last_command)
        else:
            self.cli.log("Nenhum comando anterior.")

    def confirm(self):
        pending = self.cli.take_text()
        if pending:
            self.submit(pending)
        elif self._cmd is None:
            self.repeat_last()
        else:
            self._confirm_command()

    def submit(self, text):
        t = (text or "").strip()
        if self._cmd is None:
            # <comando> help|ajuda|?  -> mostra apenas a ajuda desse comando na barra de comandos
            parts = t.split()
            if len(parts) >= 2 and parts[-1].upper() in ("HELP", "AJUDA", "?"):
                from core.help import get_help
                cmd = parts[0].upper()
                out = get_help(cmd)
                for line in out:
                    self.cli.log(line)
                return
            self.repeat_last() if not t else self.start(t)
            return
        if not t:
            self._confirm_command()
            return
        up = t.upper()
        if self._cmd == "HATCH":
            if self._step == 0:
                if up in ("S", "SOLID"):
                    self._hatch_pattern = "SOLID"
                    self.cli.log("Pattern = SOLID")
                    return
                if up in ("L", "LINES"):
                    self._hatch_pattern = "LINES"
                    self.cli.log("Pattern = LINES")
                    return
                if up in ("A", "ANGLE"):
                    self._step = 1
                    self._prompt()
                    return
                if up in ("SP", "SPACING"):
                    self._step = 2
                    self._prompt()
                    return
                if up in ("SEL", "SELECT"):
                    self._step = 3
                    self._sel = set()
                    self._prompt()
                    return
            if self._step in (1, 2):
                try:
                    v = float(t)
                except ValueError:
                    self.cli.log("Valor numerico invalido.")
                    return
                if self._step == 1:
                    self._hatch_angle = v % 360.0
                else:
                    if v <= 0:
                        self.cli.log("Espacamento deve ser positivo.")
                        return
                    self._hatch_spacing = v
                self._step = 0
                self._prompt()
                return
        # HGEOHNOR - subcomandos: CARREGAR, CONVERTER, APLICAR, DIAG, VALIDAR
        if self._cmd == "HGEOHNOR":
            if self._step == 0:
                parts = t.split()
                if not parts:
                    self.cli.log("HGEOHNOR: subcomandos: CARREGAR <arquivo> | CONVERTER x y z | APLICAR | DIAG | VALIDAR")
                    return
                sub = parts[0].upper()
                args = parts[1:]
                if sub == "CARREGAR":
                    if not args:
                        self.cli.log("HGEOHNOR CARREGAR: informe o arquivo de grade (.gtx)")
                        return
                    try:
                        from core import hgeohnor as H
                        hgeo = H.get_hgeohnor(args[0])
                        hgeo.carregar(args[0])
                        self.cli.log(f"hgeoHNOR: grade carregada de {args[0]}")
                    except Exception as e:
                        self.cli.log(f"HGEOHNOR CARREGAR: erro - {e}")
                    self._finish()
                    return
                elif sub == "CONVERTER":
                    if len(args) < 3:
                        self.cli.log("HGEOHNOR CONVERTER: informe x y z_elip")
                        return
                    try:
                        x, y, z = float(args[0]), float(args[1]), float(args[2])
                        from core import hgeohnor as H
                        hgeo = H.get_hgeohnor()
                        z_orto = hgeo.converter(x, y, z)
                        self.cli.log(f"Z_orto = {z_orto:.4f} m")
                    except Exception as e:
                        self.cli.log(f"HGEOHNOR CONVERTER: erro - {e}")
                    self._finish()
                    return
                elif sub == "APLICAR":
                    try:
                        from core import hgeohnor as H
                        n = H.aplicar_hgeohnor_em_cogopoints(self.model)
                        self.cli.log(f"hgeoHNOR: {n} ponto(s) atualizado(s) com z_ortho")
                    except Exception as e:
                        self.cli.log(f"HGEOHNOR APLICAR: erro - {e}")
                    self._finish()
                    return
                elif sub == "DIAG":
                    try:
                        from core import hgeohnor as H
                        out = H.diag_hgeohnor(self.model)
                        for ln in out:
                            self.cli.log(ln)
                    except Exception as e:
                        self.cli.log(f"HGEOHNOR DIAG: erro - {e}")
                    self._finish()
                    return
                elif sub == "VALIDAR":
                    self.cli.log("HGEOHNOR VALIDAR: nao implementado (precisa parser CSV com pontos IBGE)")
                    self._finish()
                    return
                else:
                    self.cli.log("HGEOHNOR: subcomando invalido. Use: CARREGAR, CONVERTER, APLICAR, DIAG, VALIDAR")
                    self._finish()
                    return
            # Não deve chegar aqui
            self._finish()
            return
        if self._cmd == "MIRROR" and self._step == 3:
            if up in ("Y", "YES", "S", "SIM"):
                self.model.erase(self._sel)
                self.adapter.remove(self._sel)
                self._finish("Source erased")
            else:
                self._finish()
            return
        if self._cmd == "OFFSET" and self._step == 0:
            try:
                d = float(t)
                if d <= 0:
                    self.cli.log("Distancia deve ser positiva.")
                    return
                self._off_dist = d
                self._step = 2
                self._prompt()
                return
            except ValueError:
                pass
        if self._cmd == "ZOOM" and self._step == 0 and up in ("A", "ALL", "E", "EXTENTS", "P", "PREVIOUS"):
            if up in ("E", "EXTENTS"):
                self.viewport.zoom_extents()
            elif up in ("P", "PREVIOUS"):
                self.viewport.zoom_previous()
            else:
                self.viewport.reset_view()
            self._finish()
            return
        if self._cmd in SELECT_CMDS and self._step == 0:
            if up in ("ALL", "TODOS"):
                self._sel = set(self.model.entities)
                self.adapter.set_selection(self._sel)
                self.cli.log(f"{len(self._sel)} found")
            else:
                self.cli.log("Select objects: (clique, janela ou ALL)")
            return
        if self._cmd == "PLINE" and up in ("C", "CLOSE") and len(self._pts) >= 3:
            self._push_undo()
            self.adapter.add(self.model.polyline([_t(p) for p in self._pts], closed=True))
            self._finish()
            return
        if self._cmd == "LINE" and up == "U" and len(self._pts) > 1:
            self._pts.pop()
            self.state.base_point = self._pts[-1]
            self.undo()
            self._prompt()
            return
        if (self._cmd == "CIRCLE" and self._step == 1) or (self._cmd == "ROTATE" and self._step == 2):
            try:
                self._accept_value(float(t))
            except ValueError:
                self.cli.log("Valor numerico invalido.")
            return
        base = _t(self.state.base_point) if self.state.base_point is not None else None
        try:
            x, y = parse(t, base=base, cursor_dir=self._cursor_dir())
        except CoordinateError as exc:
            self.cli.log(str(exc))
            return
        self.on_point(QPointF(x, y))

    def _confirm_command(self):
        cmd = self._cmd
        if cmd in SELECT_CMDS and self._step == 0:
            if not self._sel:
                self.cli.log("Nothing selected.")
                return
            if cmd == "ERASE":
                self._push_undo()
                n = len(self._sel)
                self.model.erase(self._sel)
                self.adapter.remove(self._sel)
                self._finish(f"{n} erased")
                return
            if cmd in ("TRIM", "EXTEND"):
                self._step = 1
                verb = "trim" if cmd == "TRIM" else "extend"
                self.cli.prompt(f"Select object to {verb} (Enter encerra):")
                return
            self._step = 1
            self._prompt()
            return
        if cmd == "HATCH" and self._step == 3:
            self._push_undo()
            n = 0
            for eid in list(self._sel):
                new = self.model.hatch_from(eid, self._hatch_pattern,
                                            self._hatch_angle, self._hatch_spacing)
                if new is not None:
                    self.adapter.add(new)
                    n += 1
            if n == 0:
                self.pop_undo()
                self.cli.log("Nenhuma fronteira fechada selecionada.")
            self._finish(f"{n} hatch(es) criado(s)" if n else None)
            return
        if cmd == "PLINE" and len(self._pts) >= 2:
            self._push_undo()
            self.adapter.add(self.model.polyline([_t(p) for p in self._pts]))
            self._finish()
            return
        if cmd in ("LINE", "ARC", "OFFSET", "TRIM", "EXTEND", "HATCH"):
            self._finish()
            return
        if cmd in LINEAR_DIMS or cmd in RADIAL_DIMS:
            self._finish()
            return
        if cmd == "MIRROR" and self._step == 3:
            self._finish()
            return
        self.cli.log("Ponto ou valor necessario.")

    def on_point(self, p):
        p = QPointF(p)
        if self._cmd is None:
            eid = self.model.pick(_t(p), 6.0 * self.viewport.units_per_pixel)
            self._sel = {eid} if eid is not None and eid not in self._sel else set()
            self.adapter.set_selection(self._sel)
            return
        cmd, step = self._cmd, self._step
        tol = 6.0 * self.viewport.units_per_pixel
        if cmd in SELECT_CMDS and step == 0:
            eid = self.model.pick(_t(p), tol)
            if eid is None:
                self.cli.log("0 found")
                return
            self._sel.symmetric_difference_update({eid})
            self.adapter.set_selection(self._sel)
            self.cli.log(f"{len(self._sel)} selected")
            return
        if cmd == "HATCH":
            if step == 0:
                bid = self.model.boundary_at(_t(p))
                if bid is None:
                    self.cli.log("Nenhuma fronteira fechada contem o ponto.")
                    return
                self._push_undo()
                self.adapter.add(self.model.hatch_from(bid, self._hatch_pattern,
                                                       self._hatch_angle, self._hatch_spacing))
                self.cli.log("Hatch criado (Enter encerra).")
                return
            if step == 3:
                eid = self.model.pick(_t(p), tol)
                if eid is None:
                    self.cli.log("0 found")
                    return
                self._sel.symmetric_difference_update({eid})
                self.adapter.set_selection(self._sel)
                self.cli.log(f"{len(self._sel)} selected")
            return
        if cmd in LINEAR_DIMS:
            if step < 2:
                self._pts.append(p)
                self._step = step + 1
                self.state.base_point = p
                self._prompt()
                return
            p1, p2, q = _t(self._pts[0]), _t(self._pts[1]), _t(p)
            kind = "aligned" if cmd == "DIMALIGNED" else self._linear_kind(p1, p2, q)
            val = self._linear_value(kind, p1, p2)
            self._push_undo()
            self.adapter.add(self.model.dimension(kind, p1, p2, q, val))
            self._finish(f"Dimension = {val:.4f}")
            return
        if cmd in RADIAL_DIMS:
            if step == 0:
                eid = self.model.pick(_t(p), tol)
                e = self.model.entities.get(eid) if eid is not None else None
                if e is None or e.kind not in ("circle", "arc"):
                    self.cli.log("Selecione um circulo ou arco.")
                    return
                self._dim_target = eid
                self.adapter.set_selection({eid})
                self._step = 1
                self._prompt()
                return
            e = self.model.entities.get(self._dim_target)
            if e is None:
                self._finish()
                return
            if e.kind == "circle":
                center, r = e.points[0], e.radius
            else:
                data = geom.arc_data(*e.points)
                if data is None:
                    self._finish("Arco invalido.")
                    return
                center, r = data[0], data[1]
            self._push_undo()
            self.adapter.add(self.model.dimension_radial(center, _t(p), r,
                                                         diameter=(cmd == "DIMDIAMETER")))
            self._finish()
            return
        if cmd == "ZOOM":
            if step == 0:
                self._pts, self._step = [p], 1
                self._prompt()
            else:
                self.viewport.zoom_window(QRectF(self._pts[0], p).normalized())
                self._finish()
            return
        if cmd == "LINE":
            if step == 0:
                self._pts, self._step = [p], 1
            else:
                self._push_undo()
                self.adapter.add(self.model.line(_t(self._pts[-1]), _t(p)))
                self._pts.append(p)
            self.state.base_point = self._pts[-1]
            self._prompt()
            return
        if cmd == "PLINE":
            self._pts.append(p)
            self._step = 1
            self.state.base_point = p
            self._prompt()
            return
        if cmd in ("CIRCLE", "RECTANG", "DIST"):
            if step == 0:
                self._pts, self._step = [p], 1
                self.state.base_point = p
                self._prompt()
                return
            a = self._pts[0]
            if cmd == "CIRCLE":
                self._accept_value(math.hypot(p.x() - a.x(), p.y() - a.y()))
            elif cmd == "RECTANG":
                self._push_undo()
                self.adapter.add(self.model.rect(_t(a), _t(p)))
                self._finish()
            else:
                dx, dy = p.x() - a.x(), p.y() - a.y()
                ang = math.degrees(math.atan2(dy, dx)) % 360.0
                self._finish(f"Distance = {math.hypot(dx, dy):.4f}, Angle = {ang:.4f}")
            return
        if cmd in ("MOVE", "COPY", "ROTATE"):
            if step == 1:
                self.state.base_point = p
                self._step = 2
                self._prompt()
                return
            b = self.state.base_point
            if cmd == "ROTATE":
                self._accept_value(math.degrees(math.atan2(p.y() - b.y(), p.x() - b.x())))
                return
            dx, dy = p.x() - b.x(), p.y() - b.y()
            self._push_undo()
            if cmd == "MOVE":
                self.model.translate(self._sel, dx, dy)
                self.adapter.refresh(self._sel)
                self._finish()
            else:
                for eid in self.model.copy(self._sel, dx, dy):
                    self.adapter.add(eid)
                self.cli.log("Specify second point (Enter encerra):")
            return
        if cmd == "ARC":
            self._pts.append(p)
            self.state.base_point = p
            if len(self._pts) < 3:
                self._step = len(self._pts)
                self._prompt()
            else:
                a, b, c = _t(self._pts[0]), _t(self._pts[1]), _t(self._pts[2])
                if geom.circle_from_3pts(a, b, c) is None:
                    self.cli.log("Pontos colineares - arco invalido.")
                else:
                    self._push_undo()
                    self.adapter.add(self.model.arc(a, b, c))
                self._finish()
            return
        if cmd == "MIRROR":
            if step == 1:
                self.state.base_point = p
                self._mirror_p1 = _t(p)
                self._step = 2
                self._prompt()
            elif step == 2:
                self._push_undo()
                for i in self.model.mirror(self._sel, self._mirror_p1, _t(p)):
                    self.adapter.add(i)
                self._step = 3
                self._prompt()
            return
        if cmd == "OFFSET":
            if step == 0:
                self._off_a = _t(p)
                self._step = 1
                self._prompt()
            elif step == 1:
                self._off_dist = math.hypot(p.x() - self._off_a[0], p.y() - self._off_a[1])
                self._step = 2
                self._prompt()
            elif step == 2:
                eid = self.model.pick(_t(p), tol)
                if eid is None:
                    self.cli.log("Nenhum objeto.")
                    return
                self._off_target = eid
                self.adapter.set_selection({eid})
                self._step = 3
                self._prompt()
            elif step == 3:
                self._push_undo()
                for i in self.model.offset([self._off_target], self._off_dist, _t(p)):
                    self.adapter.add(i)
                self.adapter.set_selection(set())
                self._off_target = None
                self._step = 2
                self.cli.prompt("Select object to offset (Enter encerra):")
            return
        if cmd in ("TRIM", "EXTEND") and step == 1:
            eid = self.model.pick(_t(p), tol)
            if eid is None:
                self.cli.log("Nenhum objeto.")
                return
            self._push_undo()
            op = self.model.trim if cmd == "TRIM" else self.model.extend
            if op(eid, _t(p), self._sel):
                self.adapter.sync()
            else:
                self.pop_undo()
                self.cli.log("Sem intersecao alcancavel - nada alterado.")
            return

    def _accept_value(self, val):
        if self._cmd == "CIRCLE":
            if val <= 0:
                self.cli.log("Raio deve ser positivo.")
                return
            self._push_undo()
            self.adapter.add(self.model.circle(_t(self._pts[0]), val))
            self._finish()
        elif self._cmd == "ROTATE":
            self._push_undo()
            self.model.rotate(self._sel, _t(self.state.base_point), val)
            self.adapter.refresh(self._sel)
            self._finish()

    def on_selection(self, rect, crossing):
        ids = self.model.select((rect.left(), rect.top(), rect.right(), rect.bottom()), crossing)
        if (self._cmd in SELECT_CMDS and self._step == 0) or (self._cmd == "HATCH" and self._step == 3):
            self._sel.update(ids)
        else:
            self._sel = set(ids)
        self.adapter.set_selection(self._sel)
        self.cli.log(f"{len(ids)} found ({'crossing' if crossing else 'window'})")

    def import_dxf(self, path):
        self.cancel(silent=True)
        self._push_undo()
        try:
            stats = dxf.load(path, self.model)
        except Exception as exc:
            self.pop_undo()
            self.cli.log(f"Erro ao importar DXF: {exc}")
            return
        self.adapter.sync()
        self.viewport.zoom_extents()
        self.cli.log(f"DXF importado: {stats['imported']} entidade(s), {stats['skipped']} ignorada(s).")

    def export_dxf(self, path):
        try:
            n = dxf.save(path, self.model)
        except Exception as exc:
            self.cli.log(f"Erro ao exportar DXF: {exc}")
            return
        self.cli.log(f"DXF exportado: {n} entidade(s) -> {path}")

    def _push_undo(self):
        self._undo.append(self.model.snapshot())
        self._redo.clear()
        if len(self._undo) > 50:
            del self._undo[0]

    def undo(self):
        if not self._undo:
            self.cli.log("Nothing to undo.")
            return
        self._redo.append(self.model.snapshot())
        self.model.restore(self._undo.pop())
        self.adapter.sync()
        self.cli.log("Undo.")

    def redo(self):
        if not self._redo:
            self.cli.log("Nothing to redo.")
            return
        self._undo.append(self.model.snapshot())
        self.model.restore(self._redo.pop())
        self.adapter.sync()
        self.cli.log("Redo.")

    def _cursor_dir(self):
        b = self.state.base_point
        if b is None:
            return None
        c = self.viewport.cursor_scene_pos
        return math.degrees(math.atan2(c.y() - b.y(), c.x() - b.x()))

    def _linear_kind(self, p1, p2, q):
        mid = ((p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0)
        return "horizontal" if abs(q[1] - mid[1]) >= abs(q[0] - mid[0]) else "vertical"

    def _linear_value(self, kind, p1, p2):
        if kind == "aligned":
            return math.hypot(p2[0] - p1[0], p2[1] - p1[1])
        if kind == "horizontal":
            return abs(p2[0] - p1[0])
        return abs(p2[1] - p1[1])

    def _clear_preview(self):
        for it in self._preview:
            self.scene.removeItem(it)
        self._preview.clear()

    def _update_preview(self):
        self._clear_preview()
        if self._cmd is None:
            return
        cur = self.viewport.cursor_scene_pos
        pen = cad_pen("#9A9A9A", 1, Qt.PenStyle.DashLine)

        def seg(a, b):
            it = self.scene.addLine(a.x(), a.y(), b.x(), b.y(), pen)
            it.setZValue(2.0)
            self._preview.append(it)

        def box(rect):
            it = self.scene.addRect(rect, pen)
            it.setZValue(2.0)
            self._preview.append(it)

        cmd = self._cmd
        if cmd == "LINE" and self._pts:
            seg(self._pts[-1], cur)
        elif cmd == "PLINE" and self._pts:
            for a, b in zip(self._pts, self._pts[1:]):
                seg(a, b)
            seg(self._pts[-1], cur)
        elif cmd == "ARC":
            pts3 = [_t(p) for p in self._pts] + [_t(cur)]
            if len(pts3) >= 3:
                s = geom.arc_samples(pts3[-3], pts3[-2], pts3[-1], 48)
                for a, b in zip(s, s[1:]):
                    seg(QPointF(*a), QPointF(*b))
        elif cmd == "CIRCLE" and self._step == 1 and self._pts:
            c = self._pts[0]
            r = math.hypot(cur.x() - c.x(), cur.y() - c.y())
            box(QRectF(c.x() - r, c.y() - r, 2 * r, 2 * r))
        elif cmd in ("RECTANG", "ZOOM") and self._step == 1 and self._pts:
            box(QRectF(self._pts[0], cur).normalized())
        elif cmd in ("MOVE", "COPY", "ROTATE") and self._step == 2 and self.state.base_point:
            seg(self.state.base_point, cur)
        elif cmd == "MIRROR" and self._step >= 1 and self.state.base_point:
            seg(self.state.base_point, cur)
        elif cmd in LINEAR_DIMS and self._step == 2 and len(self._pts) >= 2:
            p1, p2, q = _t(self._pts[0]), _t(self._pts[1]), _t(cur)
            kind = "aligned" if cmd == "DIMALIGNED" else self._linear_kind(p1, p2, q)
            val = self._linear_value(kind, p1, p2)
            tmp = Entity(-1, "dimension", [p1, p2, q], dim_kind=kind,
                         height=max(1.0, val * 0.05), text=f"{val:.2f}")
            for pr in dim_mod.primitives(tmp):
                if pr.kind == "line":
                    seg(QPointF(*pr.points[0]), QPointF(*pr.points[1]))
        elif cmd in RADIAL_DIMS and self._dim_target is not None:
            e = self.model.entities.get(self._dim_target)
            if e is not None:
                seg(QPointF(*e.points[0]), cur)


    def _handle_projectmode(self, token):
        """Trata comando PROJECTMODE / MODOPROJETO."""
        from core.project_mode import (
            ProjectMode, ProjectConfig, load_config, save_config,
            apply_mode, get_mode, set_mode, toggle_mode
        )
        parts = (token or "").strip().split(None, 1)
        if len(parts) == 1:
            # Sem subcomando - mostra modo atual e opções
            cfg = load_config()
            current = get_mode(self.model)
            self.cli.log(f"Modo atual: {current.value}")
            self.cli.log("Opções: DXF (desenho técnico) | HYBRID (híbrido DXF+GPKG) | GIS (GeoPackage)")
            self.cli.log("Uso: PROJECTMODE DXF|HYBRID|GIS [caminho_gpkg] | TOGGLE | STATUS")
            return
        sub = parts[1].strip().upper()
        args = parts[1].split()[1:] if len(parts) > 1 else []
        if sub in ("DXF", "GIS", "HYBRID"):
            mode = ProjectMode(sub.lower())
            gpkg_path = args[0] if args else None
            set_mode(self.model, mode, gpkg_path)
            self.cli.log(f"Modo alterado para: {mode.value}")
        elif sub == "TOGGLE":
            new = toggle_mode(self.model)
            self.cli.log(f"Modo alternado para: {new.value}")
        elif sub == "STATUS":
            cfg = load_config()
            current = get_mode(self.model)
            self.cli.log(f"Modo: {current.value}")
            self.cli.log(f"GPKG: {cfg.gpkg_path or 'não definido'}")
            self.cli.log(f"Sync ao salvar: {cfg.sync_on_save}")
        else:
            self.cli.log("Subcomando inválido. Use: DXF|HYBRID|GIS [caminho] | TOGGLE | STATUS")
        self._finish()

    def _handle_certificacao(self, token):
        """Trata comando CERTIFICACAO / CERTIFICACAO MTGIR."""
        from model.certificacao import (
            executar_checklist_mtgir, gerar_relatorio_checklist,
            TipoImovel, ClassePrecisao
        )
        parts = (token or "").strip().split(None, 1)
        if len(parts) == 1:
            # Sem subcomando - mostra ajuda
            self.cli.log("Uso: CERTIFICACAO MTGIR RURAL|URBANO [CLASSE=A|B|C|D] | RELATORIO")
            return
        rest = parts[1].strip()
        parts_rest = rest.split()
        if not parts_rest:
            self.cli.log("Subcomando inválido. Use: MTGIR RURAL|URBANO [CLASSE] | RELATORIO")
            return
        sub = parts_rest[0].upper()
        if sub == "MTGIR":
            if len(parts_rest) < 2:
                self.cli.log("CERTIFICACAO MTGIR: informe RURAL|URBANO [CLASSE=A|B|C|D]")
                return
            tipo_str = parts_rest[1].upper()
            tipo = TipoImovel.RURAL if tipo_str == "RURAL" else TipoImovel.URBANO
            classe = None
            if len(parts_rest) > 2:
                classe_map = {"A": "A", "B": "B", "C": "C", "D": "D", "E": "ESPECIAL"}
                classe_str = parts_rest[2].upper()
                if classe_str in classe_map:
                    from model.certificacao import ClassePrecisao
                    classe = ClassePrecisao(classe_map[classe_str])
            try:
                from model.certificacao import executar_checklist_mtgir, gerar_relatorio_checklist
                resultado = executar_checklist_mtgir(self.model, tipo_imovel=tipo, classe_forcada=classe)
                relatorio = gerar_relatorio_checklist(resultado)
                for linha in relatorio.split('\n'):
                    self.cli.log(linha)
            except Exception as e:
                self.cli.log(f"CERTIFICACAO MTGIR: erro - {e}")
        elif sub == "RELATORIO":
            try:
                from model.certificacao import executar_checklist_mtgir, gerar_relatorio_checklist
                resultado = executar_checklist_mtgir(self.model)
                relatorio = gerar_relatorio_checklist(resultado)
                for linha in relatorio.split('\n'):
                    self.cli.log(linha)
            except Exception as e:
                self.cli.log(f"CERTIFICACAO RELATORIO: erro - {e}")
        else:
            self.cli.log("Subcomando inválido. Use: MTGIR RURAL|URBANO [CLASSE] | RELATORIO")
        self._finish()

    def _handle_trafego(self, token):
        """Trata comando TRAFEGO com subcomandos SWEPT|SEMAFORO|DVP|DVU|LOS|CAPACIDADE|PLACAS|SICRO|ORCAMENTO|SICRO_LISTA."""
        from model.trafego import (
            TipoVeiculo, calcular_trajetoria_ackermann, calcular_dvp, calcular_dvu,
            calcular_los_basico, capacidade_via, sugerir_placas_trecho,
            calcular_orcamento_sicro, TABELA_SICRO
        )
        parts = (token or "").strip().split(None, 1)
        if len(parts) == 1:
            # Sem subcomando - mostra ajuda
            self.cli.log("Subcomandos: SWEPT <veiculo> <raio> [velocidade] | SEMAFORO <fluxos_json> [saturacao_json] | DVP <vel> [tr] [fa] [grad] | DVU <vel> [vel_lenta] | LOS <fluxo> <capacidade> [tipo] | CAPACIDADE <faixas> [largura] [vel] [terreno] [pesados] [exclusiva] | PLACAS <vel> [raio] [cruz] [ped] [esc] [obra] | SICRO <codigo> <qtd> ... | ORCAMENTO <arquivo_json> [bdi] [imp] | SICRO_LISTA [categoria]")
            return
        parts = parts[1].strip().split()
        sub = parts[0].upper()
        args = parts[1:] if len(parts) > 1 else []

        if sub == "SWEPT":
            if len(args) < 2:
                self.cli.log("TRAFEGO SWEPT: informe veiculo (VP|CO|O_14|O_18|C_30|CARRETA|BITREM|RODOTREM) raio [velocidade]")
                return
            try:
                veic = TipoVeiculo(args[0].upper())
                raio = float(args[1])
                vel = float(args[2]) if len(args) > 2 else 5.0
            except Exception as e:
                self.cli.log(f"TRAFEGO SWEPT: erro - {e}")
                return
            import math
            # Gera caminho circular
            angulos = [2 * math.pi * i / 36 for i in range(36)]
            caminho = [(raio * math.cos(a), raio * math.sin(a)) for a in angulos]
            traj = calcular_trajetoria_ackermann(veic, caminho, vel)
            self.cli.log(f"SWEPT {veic.value}: {len(traj.pontos)} pts, envelope {len(traj.envelope)} pts, tempo {traj.tempo_total:.1f}s")
            return

        if sub == "SEMAFORO":
            if len(args) < 1:
                self.cli.log("TRAFEGO SEMAFORO: informe JSON com fluxos {'mov': fluxo}")
                return
            try:
                import json
                fluxos = json.loads(args[0])
                saturacao = {}
                if len(args) > 1:
                    saturacao = json.loads(args[1])
                else:
                    saturacao = {k: 1800 for k in fluxos}
                from model.trafego import calcular_tempos_semaforo
                ciclo = calcular_tempos_semaforo(fluxos, saturacao)
                self.cli.log(f"Ciclo: {ciclo.tempo_ciclo:.0f}s ({len(ciclo.fases)} fases)")
                for f in ciclo.fases:
                    self.cli.log(f"  {f.nome}: Verde={f.duracao_min:.0f}s Amarelo={f.amarelo}s AllRed={f.vermelho_todos}s")
            except Exception as e:
                self.cli.log(f"TRAFEGO SEMAFORO: erro - {e}")
            return

        if sub == "DVP":
            if len(args) < 1:
                self.cli.log("TRAFEGO DVP: informe velocidade_kmh [tempo_reacao] [fator_atrito] [gradiente]")
                return
            try:
                v = float(args[0])
                tr = float(args[1]) if len(args) > 1 else 2.0
                fa = float(args[2]) if len(args) > 2 else 0.35
                grad = float(args[3]) if len(args) > 3 else 0.0
                from model.trafego import calcular_dvp
                dvp = calcular_dvp(v, tr, fa, grad)
                self.cli.log(f"DVP: {dvp:.1f} m (reação: {v*tr/3.6:.1f}m, frenagem: {dvp - v*tr/3.6:.1f}m)")
            except Exception as e:
                self.cli.log(f"TRAFEGO DVP: erro - {e}")
            return

        if sub == "DVU":
            if len(args) < 1:
                self.cli.log("TRAFEGO DVU: informe velocidade_kmh [vel_lenta_kmh]")
                return
            try:
                v = float(args[0])
                vl = float(args[1]) if len(args) > 1 else 30.0
                from model.trafego import calcular_dvu
                dvu = calcular_dvu(v, vl)
                self.cli.log(f"DVU: {dvu:.1f} m")
            except Exception as e:
                self.cli.log(f"TRAFEGO DVU: erro - {e}")
            return

        if sub == "LOS":
            if len(args) < 2:
                self.cli.log("TRAFEGO LOS: informe fluxo_veic/h capacidade_veic/h [tipo_via=basica|multilane|expresso]")
                return
            try:
                fluxo = float(args[0])
                cap = float(args[1])
                tipo = args[2] if len(args) > 2 else "basica"
                from model.trafego import calcular_los_basico
                res = calcular_los_basico(fluxo, cap, tipo)
                self.cli.log(f"LOS: {res.los.value} | V/C: {res.v_c_ratio:.2f} | Vel: {res.velocidade_media:.1f} km/h | Atraso: {res.atraso_medio:.0f}s | Cap: {res.capacidade:.0f} veic/h")
            except Exception as e:
                self.cli.log(f"TRAFEGO LOS: erro - {e}")
            return

        if sub == "CAPACIDADE":
            if len(args) < 1:
                self.cli.log("TRAFEGO CAPACIDADE: informe n_faixas [largura] [vel] [terreno] [pesados] [exclusiva]")
                return
            try:
                nf = int(args[0])
                lf = float(args[1]) if len(args) > 1 else 3.5
                vl = float(args[2]) if len(args) > 2 else 80.0
                terr = args[3] if len(args) > 3 else "plano"
                ph = float(args[4]) if len(args) > 4 else 0.1
                excl = args[5].lower() == "true" if len(args) > 5 else False
                from model.trafego import capacidade_via
                cap = capacidade_via(nf, lf, vl, terr, ph, excl)
                self.cli.log(f"Capacidade: {cap:.0f} veic/h")
            except Exception as e:
                self.cli.log(f"TRAFEGO CAPACIDADE: erro - {e}")
            return

        if sub == "PLACAS":
            if len(args) < 1:
                self.cli.log("TRAFEGO PLACAS: informe velocidade [raio] [cruzamento] [pedestres] [escola] [obra]")
                return
            try:
                v = float(args[0])
                raio = float(args[1]) if len(args) > 1 else 0
                cruz = args[2].lower() == "true" if len(args) > 2 else False
                ped = args[3].lower() == "true" if len(args) > 3 else False
                esc = args[4].lower() == "true" if len(args) > 4 else False
                obra = args[5].lower() == "true" if len(args) > 5 else False
                from model.trafego import sugerir_placas_trecho
                placas = sugerir_placas_trecho(v, raio, cruz, ped, esc, obra)
                for c, d, dim in placas:
                    self.cli.log(f"{c}: {d} ({dim[0]}x{dim[1]}cm)")
            except Exception as e:
                self.cli.log(f"TRAFEGO PLACAS: erro - {e}")
            return

        if sub == "SICRO":
            if len(args) < 2:
                self.cli.log("TRAFEGO SICRO: informe codigo quantidade [mais codigos...]")
                return
            itens = {}
            for i in range(0, len(args), 2):
                if i + 1 < len(args):
                    itens[args[i]] = float(args[i+1])
            from model.trafego import calcular_orcamento_sicro, TABELA_SICRO
            total, det = calcular_orcamento_sicro({})
            for c, q in itens.items():
                if c in TABELA_SICRO:
                    item = TABELA_SICRO[c]
                    self.cli.log(f"  {c}: {item.descricao} - {q:.2f} {item.unidade} x R$ {item.preco_unitario:.2f} = R$ {item.preco_unitario * q:.2f}")
            total, det = calcular_orcamento_sicro(itens)
            self.cli.log(f"Total: R$ {total:,.2f}")
            for d in det:
                self.cli.log(f"  {d[0]}: {d[3]:.2f} {d[2]} x R$ {d[4]:.2f} = R$ {d[5]:.2f}")
            return

        if sub == "ORCAMENTO":
            self.cli.log("TRAFEGO ORCAMENTO: implementacao pendente (use arquivo JSON)")
            return

        if sub == "SICRO_LISTA":
            cat = args[0] if args else None
            if cat:
                itens_cat = [(k, v) for k, v in TABELA_SICRO.items() if v.categoria.upper() == cat.upper()]
            else:
                itens_cat = [(k, v) for k, v in TABELA_SICRO.items()]
            out = []
            for k, v in sorted(itens_cat):
                out.append(f"{k}: {v.descricao} - {v.unidade} - R$ {v.preco_unitario:.2f} ({v.categoria})")
            for linha in out[:50]:
                self.cli.log(linha)
            return

        self.cli.log(f"Subcomando TRAFEGO desconhecido: {sub}")
