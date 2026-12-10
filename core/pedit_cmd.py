# -*- coding: utf-8 -*-
"""VitaCAD - comandos PEDIT (editar/converter polilinhas) e MULTIPLE (encadear; DIST somando varios pontos).

Camada por cima do gerenciador de comandos (nada nativo e alterado em disco): install(win) embrulha os metodos do
CommandManager ja em uso e religa os sinais da vista/linha de comando (que estavam ligados aos metodos originais).

PEDIT  (PE) - clique numa linha, polilinha ou arco (ou selecione antes e execute PEDIT). Opcoes:
  Close/Open  Join  Reverse  Insert/Move/Delete vertex  Undo  Length  eXit        (PEDIT M: varios objetos)
  Linha/arco -> pergunta se converte em polilinha (arco fica aproximado por segmentos).
MULTIPLE (MULT) <comando> - repete o comando ate Esc.   MULTIPLE DIST ou, dentro de DIST, a opcao M:
  clique varios pontos; cada trecho e somado; Enter/T mostra o total; U desfaz o ultimo trecho; C fecha ao 1o ponto.
Sem Qt neste modulo: so usa o que o gerenciador expoe (cli, model, adapter, state, viewport).
"""
from __future__ import annotations

import math
import sys
import traceback

from core import pedit_ops as P

PEDIT_ALIASES = {"PEDIT": "PEDIT", "PE": "PEDIT", "PEDITAR": "PEDIT"}          # lido pela sugestao de comandos
MULTIPLE_ALIASES = {"MULTIPLE": "MULTIPLE", "MULT": "MULTIPLE", "MULTIPLO": "MULTIPLE"}
PEDIT_NAMES = set(PEDIT_ALIASES)
MULTIPLE_NAMES = set(MULTIPLE_ALIASES)
MULTI_WORDS = {"M", "MULTIPLE", "MULT", "MULTIPLO", "MULTIPLOS", "MULTIPLAS"}
YES = {"", "Y", "YES", "S", "SIM"}
NO = {"N", "NO", "NAO"}
OPT = {"C": "close", "CLOSE": "close", "FECHAR": "close", "O": "open", "OPEN": "open", "ABRIR": "open",
       "J": "join", "JOIN": "join", "UNIR": "join", "R": "reverse", "REVERSE": "reverse", "INVERTER": "reverse",
       "REVERTER": "reverse", "I": "insert", "INSERT": "insert", "INSERIR": "insert", "M": "move", "MOVE": "move",
       "MOVER": "move", "D": "delete", "DELETE": "delete", "DEL": "delete", "EXCLUIR": "delete", "APAGAR": "delete",
       "U": "undo", "UNDO": "undo", "DESFAZER": "undo", "X": "exit", "EXIT": "exit", "SAIR": "exit",
       "L": "length", "LENGTH": "length", "COMPRIMENTO": "length"}
UNSUPPORTED = {"W", "WIDTH", "LARGURA", "ESPESSURA", "S", "SPLINE", "F", "FIT", "DECURVE", "E", "EDIT", "LTYPE"}
VERTEX_TOL_PX = 10.0
PICK_TOL_PX = 6.0


def _xy(p):
    return (float(p.x()), float(p.y()))


class PeditSession:
    def __init__(self, cm, tol=P.TOL_DEFAULT):
        self.cm = cm
        self.ids = []
        self.multiple = False
        self.stage = "select"
        self.tol = tol
        self.join_ids = []
        self.vidx = None

    # ---- utilidades
    def log(self, msg):
        self.cm.cli.log(msg)

    def prompt(self, msg):
        self.cm.cli.prompt(msg)

    def _upp(self):
        try:
            return float(self.cm.viewport.units_per_pixel)
        except Exception:                                   # noqa: BLE001
            return 1.0

    def ok_entity(self, eid):
        e = self.cm.model.entities.get(eid)
        if e is None or e.kind not in P.KINDS:
            return False
        ed = getattr(self.cm.model, "is_editable", None)
        return bool(ed(e)) if ed is not None else True

    def entity(self, eid=None):
        return self.cm.model.entities.get(self.ids[0] if eid is None else eid)

    def highlight(self, extra=()):
        self.cm.adapter.set_selection(set(self.ids) | set(extra))

    def push(self):
        self.cm._push_undo()

    def refresh(self, ids):
        self.cm.adapter.refresh(list(ids))

    def finish(self, msg=None):
        self.cm._finish(msg)

    # ---- inicio
    def start(self, pre=(), multiple=False):
        cm = self.cm
        cm._cmd, cm._step, cm._pts, cm._sel = "PEDIT", 0, [], set()
        cm.state.begin_command("PEDIT")
        self.log("Command: PEDIT")
        self.multiple = bool(multiple)
        ids = sorted(i for i in pre if self.ok_entity(i))
        if ids:
            self.ids = ids
            self.multiple = self.multiple or len(ids) > 1
            self.highlight()
            self.after_select()
        else:
            self.select_prompt()

    def select_prompt(self):
        self.stage = "select"
        self.prompt("Select polyline or [Multiple/All]:" if not self.multiple
                    else "Select objects [All] (Enter confirma):")

    def after_select(self):
        self.ids = [i for i in self.ids if self.ok_entity(i)]
        if not self.ids:
            self.select_prompt()
            return
        if len(self.ids) == 1 and not self.multiple:
            e = self.entity()
            if e.kind != "polyline":
                self.stage = "convert"
                self.prompt("Object is not a polyline. Convert to polyline? [Yes/No] <Y>:")
                return
        else:
            todo = [i for i in self.ids if self.entity(i).kind != "polyline"]
            if todo:
                self.push()
                notes = set()
                for i in todo:
                    n = P.convert_in_place(self.cm.model, self.entity(i))
                    if n:
                        notes.add(n)
                self.refresh(todo)
                self.log("%d objeto(s) convertido(s) em polilinha%s." % (len(todo), (" (" + "; ".join(notes) + ")") if notes else ""))
        self.options()

    def options(self):
        self.stage = "options"
        self.vidx = None
        self.highlight()
        if self.multiple or len(self.ids) > 1:
            self.prompt("Enter an option [Close/Open/Join/Reverse/eXit] <eXit>:")
            return
        e = self.entity()
        self.log(P.summary(e.points, e.closed))
        oc = "Open" if e.closed else "Close"
        self.prompt("Enter an option [%s/Join/Reverse/Insert vertex/Move vertex/Delete vertex/Undo/Length/eXit] <eXit>:" % oc)

    # ---- entradas
    def on_point(self, p):
        cm, st = self.cm, self.stage
        xy = _xy(p)
        upp = self._upp()
        if st == "select":
            eid = cm.model.pick(xy, PICK_TOL_PX * upp)
            if eid is None:
                self.log("0 found")
                return
            if not self.ok_entity(eid):
                self.log("Objeto nao suportado pelo PEDIT (use linha, polilinha ou arco; camada bloqueada/oculta nao).")
                return
            if self.multiple:
                self.ids = [i for i in self.ids if i != eid] if eid in self.ids else self.ids + [eid]
                self.highlight()
                self.log("%d selecionado(s) (Enter confirma)" % len(self.ids))
            else:
                self.ids = [eid]
                self.highlight()
                self.after_select()
        elif st == "join":
            eid = cm.model.pick(xy, PICK_TOL_PX * upp)
            if eid is None or eid == self.ids[0] or not self.ok_entity(eid) or P.is_closed_entity(self.entity(eid)):
                self.log("Nada a unir ali (use linha, arco ou polilinha aberta, diferente da principal).")
                return
            if eid not in self.join_ids:
                self.join_ids.append(eid)
            self.highlight(self.join_ids)
            self.log("%d objeto(s) para unir (Enter aplica)" % len(self.join_ids))
        elif st in ("vdel", "vmove", "vins"):
            self.vertex_click(p, xy, upp)
        else:
            self.log("Digite uma opcao (ou Enter para sair).")

    def vertex_click(self, p, xy, upp):
        e = self.entity()
        if e is None:
            self.finish()
            return
        st = self.stage
        if st == "vins":
            self.push()
            new, idx = P.insert_vertex(e.points, e.closed, xy)
            e.points = new
            self.refresh([e.id])
            self.log("Vertice %d inserido. %s" % (idx + 1, P.summary(e.points, e.closed)))
            return
        if st == "vmove" and self.vidx is not None:
            self.push()
            e.points = P.move_vertex(e.points, self.vidx, xy)
            self.refresh([e.id])
            self.log("Vertice %d movido. %s" % (self.vidx + 1, P.summary(e.points, e.closed)))
            self.vidx = None
            self.prompt("Click vertex to move [Enter termina]:")
            return
        idx = P.nearest_vertex(e.points, xy, VERTEX_TOL_PX * upp)
        if idx is None:
            self.log("Nenhum vertice perto do clique.")
            return
        if st == "vdel":
            new = P.delete_vertex(e.points, e.closed, idx)
            if new is None:
                self.log("Nao da para remover: a polilinha ficaria com vertices demais de menos.")
                return
            self.push()
            e.points = new
            self.refresh([e.id])
            self.log("Vertice %d removido. %s" % (idx + 1, P.summary(e.points, e.closed)))
        else:
            self.vidx = idx
            self.cm.state.base_point = p
            self.prompt("Specify new location for vertex %d:" % (idx + 1))

    def submit(self, text):
        """True se tratou o texto; False para o gerenciador interpretar como coordenada."""
        up = (text or "").strip().upper()
        st = self.stage
        if up == "":
            self.confirm()
            return True
        if st == "select":
            if up in ("M", "MULTIPLE", "MULTIPLO", "MULTIPLOS"):
                self.multiple = True
                self.select_prompt()
            elif up in ("ALL", "TODOS", "TUDO"):
                self.ids = sorted(i for i in self.cm.model.entities if self.ok_entity(i))
                if not self.ids:
                    self.log("Nenhuma linha, polilinha ou arco editavel.")
                    return True
                self.multiple = len(self.ids) > 1
                self.highlight()
                self.after_select()
            else:
                self.log("Clique num objeto (ou digite M / ALL).")
            return True
        if st == "convert":
            if up in YES:
                self.do_convert()
            elif up in NO:
                self.finish()
            else:
                self.log("Responda Y ou N.")
            return True
        if st == "options":
            return self.do_option(up)
        if st == "join":
            return self.join_text(up)
        if st in ("vdel", "vmove", "vins"):
            if up == "" or up in ("X", "EXIT", "SAIR"):
                self.options()
                return True
            return False
        return True

    def confirm(self):
        st = self.stage
        if st == "select":
            if self.multiple and self.ids:
                self.after_select()
            else:
                self.finish()
        elif st == "convert":
            self.do_convert()
        elif st == "join":
            self.apply_join()
        elif st in ("vdel", "vmove", "vins"):
            self.options()
        else:
            self.finish()

    # ---- acoes
    def do_convert(self):
        e = self.entity()
        self.push()
        note = P.convert_in_place(self.cm.model, e)
        self.refresh([e.id])
        self.log("Convertido em polilinha%s." % (" (" + note + ")" if note else ""))
        self.options()

    def polylines(self):
        return [self.entity(i) for i in self.ids if self.entity(i) is not None and self.entity(i).kind == "polyline"]

    def do_option(self, up):
        if up == "":
            self.finish()
            return True
        if up in UNSUPPORTED:
            self.log("Opcao nao suportada: polilinhas do VitaCAD nao tem largura, ajuste de curva nem spline.")
            return True
        act = OPT.get(up)
        multi = self.multiple or len(self.ids) > 1
        if act is None or (multi and act in ("insert", "move", "delete", "length")):
            self.log("Opcao invalida: %s" % up)
            return True
        if act == "exit":
            self.finish()
        elif act in ("close", "open"):
            self.do_close(act == "close")
        elif act == "reverse":
            pls = self.polylines()
            self.push()
            for e in pls:
                e.points = P.reverse(e.points)
            self.refresh([e.id for e in pls])
            self.log("%d polilinha(s) invertida(s)." % len(pls))
            self.options()
        elif act == "undo":
            self.do_undo()
        elif act == "length":
            e = self.entity()
            self.log(P.summary(e.points, e.closed))
            self.options()
        elif act == "join":
            self.start_join() if not multi else self.join_multi()
        else:
            e = self.entity()
            self.stage = {"insert": "vins", "move": "vmove", "delete": "vdel"}[act]
            self.vidx = None
            self.prompt({"vins": "Click point to insert vertex (on the nearest segment) [Enter termina]:",
                         "vmove": "Click vertex to move [Enter termina]:",
                         "vdel": "Click vertex to delete [Enter termina]:"}[self.stage])
        return True

    def do_close(self, close):
        pls = [e for e in self.polylines() if bool(e.closed) != close]
        if not pls:
            self.log("Ja esta %s." % ("fechada" if close else "aberta"))
            self.options()
            return
        if close and any(len(e.points) < 3 for e in pls):
            pls = [e for e in pls if len(e.points) >= 3]
            self.log("Polilinhas com menos de 3 vertices nao podem ser fechadas.")
        self.push()
        for e in pls:
            e.points, e.closed = P.set_closed(e.points, close)
        self.refresh([e.id for e in pls])
        self.log("%d polilinha(s) %s." % (len(pls), "fechada(s)" if close else "aberta(s)"))
        self.options()

    def do_undo(self):
        self.cm.undo()
        self.ids = [i for i in self.ids if i in self.cm.model.entities]
        if not self.ids:
            self.finish()
            return
        self.options()

    # ---- unir
    def start_join(self):
        e = self.entity()
        if e.closed:
            self.log("Polilinha fechada nao recebe uniao: abra-a antes (Open).")
            self.options()
            return
        self.stage = "join"
        self.join_ids = []
        self.prompt("Select objects to join [ALL/Tolerance <%g>] (Enter aplica):" % self.tol)

    def candidates(self, ids):
        out = []
        for i in ids:
            e = self.entity(i)
            if e is not None and i != self.ids[0] and self.ok_entity(i) and not P.is_closed_entity(e):
                pts = P.entity_points(self.cm.model, e)
                if pts:
                    out.append((i, pts))
        return out

    def join_text(self, up):
        parts = up.split()
        if up == "":
            self.apply_join()
        elif up in ("ALL", "TODOS", "TUDO"):
            self.join_ids = [i for i in self.cm.model.entities]
            self.apply_join()
        elif parts and parts[0] in ("T", "TOL", "TOLERANCE", "TOLERANCIA") and len(parts) == 2:
            try:
                v = float(parts[1].replace(",", "."))
                if not (0.0 <= v <= 1e6):
                    raise ValueError
                self.tol = v
                self.log("Tolerancia de uniao = %g" % v)
            except ValueError:
                self.log("Tolerancia invalida.")
        elif up in ("X", "EXIT", "SAIR"):
            self.options()
        else:
            self.log("Clique nos objetos, ALL, T <tolerancia> ou Enter.")
        return True

    def apply_join(self):
        e = self.entity()
        cands = self.candidates(self.join_ids)
        pts, closed, used = P.join_chain(e.points, cands, self.tol)
        if not used:
            self.log("Nenhum objeto toca as extremidades (tolerancia %g)." % self.tol)
            self.options()
            return
        self.push()
        arcs = any(self.entity(i).kind == "arc" for i in used)
        e.points, e.closed = pts, closed
        self.cm.model.erase(used)
        self.cm.adapter.remove(used)
        self.refresh([e.id])
        ign = len(cands) - len(used)
        self.log("%d objeto(s) unido(s)%s%s. %s" % (len(used), " - polilinha FECHADA" if closed else "",
                                                   " (arcos aproximados por segmentos)" if arcs else "", P.summary(e.points, e.closed)))
        if ign > 0:
            self.log("%d objeto(s) nao tocavam as extremidades e foram ignorados." % ign)
        self.ids = [e.id]
        self.options()

    def join_multi(self):
        items = [(i, P.entity_points(self.cm.model, self.entity(i))) for i in self.ids if not P.is_closed_entity(self.entity(i))]
        if len(items) < 2:
            self.log("Selecione ao menos 2 objetos abertos para unir.")
            self.options()
            return
        self.push()
        keep, gone = [], []
        rest = list(items)
        while rest:
            bid, bpts = rest.pop(0)
            pts, closed, used = P.join_chain(bpts, rest, self.tol)
            e = self.entity(bid)
            e.points, e.closed = pts, closed
            if used:
                gone += used
                rest = [r for r in rest if r[0] not in used]
            keep.append(bid)
        if gone:
            self.cm.model.erase(gone)
            self.cm.adapter.remove(gone)
        self.refresh(keep)
        self.ids = keep + [i for i in self.ids if i not in keep and i not in gone and self.entity(i) is not None and self.entity(i).kind == "polyline" and P.is_closed_entity(self.entity(i))]
        self.log("%d objeto(s) unido(s); resultam %d polilinha(s) (tolerancia %g)." % (len(gone), len(keep), self.tol))
        self.options()


class DistChain:
    """DIST com varios pontos: soma os trechos."""

    def __init__(self, cm, first):
        self.cm = cm
        self.first = first
        self.last = first
        self.segs = []
        self.total = 0.0

    def prompt(self):
        self.cm.cli.prompt("Specify next point or [Undo/Close/Total] <Total>:")

    def activate(self):
        self.cm.cli.log("DIST multiplo: clique os pontos; os trechos sao somados. Enter = total | U desfaz | C fecha.")
        self.prompt()

    def add(self, p):
        a, b = _xy(self.last), _xy(p)
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        if d < 1e-12:
            self.cm.cli.log("Ponto igual ao anterior: ignorado.")
            return
        ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 360.0
        self.segs.append((self.last, p, d))
        self.total += d
        self.last = p
        self.cm._pts = [p]
        self.cm.state.base_point = p
        self.cm.cli.log("  Trecho %d: %.4f | angulo %.4f | acumulado %.4f" % (len(self.segs), d, ang, self.total))
        self.prompt()

    def on_point(self, p):
        self.add(p)

    def undo(self):
        if not self.segs:
            self.cm.cli.log("Nada a desfazer.")
            return
        a, _b, d = self.segs.pop()
        self.total -= d
        self.last = a
        self.cm._pts = [a]
        self.cm.state.base_point = a
        self.cm.cli.log("Trecho %d desfeito. Acumulado %.4f" % (len(self.segs) + 1, self.total))
        self.prompt()

    def close(self):
        if self.segs and _xy(self.last) != _xy(self.first):
            self.add(self.first)
        self.finish()

    def finish(self):
        f, l = _xy(self.first), _xy(self.last)
        dx, dy = l[0] - f[0], l[1] - f[1]
        self.cm._finish("Distancia total = %.4f em %d trecho(s) | primeiro -> ultimo: dX = %.4f, dY = %.4f, reta = %.4f" % (
            self.total, len(self.segs), dx, dy, math.hypot(dx, dy)))

    def submit(self, text):
        up = (text or "").strip().upper()
        if up in ("", "T", "TOTAL"):
            self.finish()
        elif up in ("U", "UNDO", "DESFAZER"):
            self.undo()
        elif up in ("C", "CLOSE", "FECHAR"):
            self.close()
        else:
            return False
        return True


def _qt_defer(fn):
    try:
        from PySide6.QtCore import QTimer
        QTimer.singleShot(0, fn)
    except Exception:                                                    # noqa: BLE001
        fn()


def install(win, canon=None, defer=None):
    """Embrulha o CommandManager de `win` e religa os sinais. Idempotente; nunca levanta."""
    try:
        cm = win.commands
        if getattr(cm, "_pedit_installed", False):
            return
        if canon is None:
            try:
                from core.command_manager import ALIASES as _AL
                canon = lambda tok: _AL.get(str(tok).upper())            # noqa: E731
            except Exception:                                            # noqa: BLE001
                canon = lambda tok: None                                 # noqa: E731
        try:
            from core import command_manager as _CMM
            _CMM.PROMPTS[("DIST", 1)] = "Specify second point or [Multiple points]:"
        except Exception:                                                # noqa: BLE001
            pass
        defer = defer or _qt_defer
        cm._pedit_installed = True
        cm._pe = None
        cm._chain = None
        cm._multi = None
        cm._restarting = False
        cm._dist_pending = False
        o_start, o_submit, o_point = cm.start, cm.submit, cm.on_point
        o_confirm, o_cancel, o_finish = cm._confirm_command, cm.cancel, cm._finish
        o_repeat = getattr(cm, "repeat_last", None)

        def log(msg):
            cm.cli.log(msg)

        def dispatch(token):
            head = (token or "").strip().split(None, 1)
            h = head[0].upper() if head else ""
            if h in PEDIT_NAMES:
                rest = head[1].strip().upper() if len(head) > 1 else ""
                pre = set(cm._sel) if cm._cmd is None else set()
                cm.cancel(silent=True)
                s = cm._pe = PeditSession(cm)
                s.start(pre, multiple=rest in MULTI_WORDS)
                return
            o_start(token)

        def multiple(rest):
            parts = rest.strip().split(None, 1)
            if not parts:
                log("Uso: MULTIPLE <comando> repete o comando ate Esc | MULTIPLE DIST soma varios pontos.")
                return
            h = parts[0].upper()
            cm._restarting = True
            try:
                cm.cancel(silent=True)
                if canon(h) == "DIST":
                    dispatch(h)
                    cm._dist_pending = cm._cmd == "DIST"
                    return
                dispatch(h)
            finally:
                cm._restarting = False
            if cm._cmd is not None:
                cm._multi = {"token": h}
                log("MULTIPLE: %s se repete ate Esc." % h)
            else:
                log("MULTIPLE: %s nao pode ser repetido." % h)

        def start(token):
            parts = (token or "").strip().split(None, 1)
            h = parts[0].upper() if parts else ""
            rest = parts[1].strip() if len(parts) > 1 else ""
            if h in MULTIPLE_NAMES:
                multiple(rest)
                return
            if canon(h) == "DIST" and rest.upper() in MULTI_WORDS:
                dispatch(h)
                cm._dist_pending = cm._cmd == "DIST"
                return
            if cm._multi and not cm._restarting and h != cm._multi["token"].upper():
                cm._multi = None
            dispatch(token)

        def submit(text):
            if cm._pe is not None:
                if cm._pe.submit(text):
                    return
            elif cm._chain is not None and cm._cmd == "DIST":
                if cm._chain.submit(text):
                    return
            elif cm._cmd == "DIST" and cm._step == 1 and (text or "").strip().upper() in MULTI_WORDS:
                activate_chain()
                return
            o_submit(text)

        def activate_chain():
            if not cm._pts:
                return
            cm._dist_pending = False
            cm._chain = DistChain(cm, cm._pts[0])
            cm._chain.activate()

        def on_point(p):
            if cm._pe is not None:
                cm._pe.on_point(p)
                return
            if cm._chain is not None and cm._cmd == "DIST":
                cm._chain.on_point(p)
                return
            o_point(p)
            if cm._dist_pending:
                if cm._cmd == "DIST" and cm._step == 1:
                    activate_chain()
                elif cm._cmd != "DIST":
                    cm._dist_pending = False

        def confirm_cmd():
            if cm._pe is not None:
                cm._pe.confirm()
                return
            if cm._chain is not None and cm._cmd == "DIST":
                cm._chain.finish()
                return
            o_confirm()

        def cancel(silent=False):
            if not cm._restarting:
                cm._multi = None
            o_cancel(silent)

        def repeat_last():
            # Espaco com a linha vazia = Enter enquanto PEDIT / DIST multiplo estao ativos (nao reinicia o comando)
            if cm._pe is not None or (cm._chain is not None and cm._cmd == "DIST"):
                cm.confirm()
                return
            if o_repeat is not None:
                o_repeat()

        def finish(msg=None):
            cm._pe = None
            cm._chain = None
            cm._dist_pending = False
            o_finish(msg)
            if cm._multi and not cm._restarting:
                defer(restart)

        def restart():
            if not cm._multi or cm._restarting or cm._cmd is not None:
                return
            cm._restarting = True
            try:
                dispatch(cm._multi["token"])
            except Exception:                                            # noqa: BLE001
                cm._multi = None
                sys.stderr.write(traceback.format_exc())
            finally:
                cm._restarting = False
            if cm._cmd is None:
                cm._multi = None

        # religa os sinais que estavam ligados aos metodos originais
        vp, cli = win.viewport, win.cli
        for sig, old, new in ((vp.point_clicked, o_point, on_point), (vp.cancel_command, o_cancel, cancel),
                              (cli.cancel_requested, o_cancel, cancel), (cli.command_submitted, o_submit, submit)) + (
                ((cli.repeat_last_requested, o_repeat, repeat_last),)
                if o_repeat is not None and hasattr(cli, "repeat_last_requested") else ()):
            try:
                sig.disconnect(old)
            except (TypeError, RuntimeError):
                pass
            sig.connect(new)
        cm.start, cm.submit, cm.on_point, cm._confirm_command, cm.cancel, cm._finish = (
            start, submit, on_point, confirm_cmd, cancel, finish)
        if o_repeat is not None:
            cm.repeat_last = repeat_last
    except Exception as exc:                                             # noqa: BLE001
        sys.stderr.write(traceback.format_exc())
        print("VitaCAD: PEDIT/MULTIPLE indisponivel:", exc)
