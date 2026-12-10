"""VitaCAD - via_eixo_cmd (Bloco IV-B): desenho ponto a ponto do eixo da via com fantasma.

Comando: VIAEIXO (aliases: VIA EIXO)
Fluxo:
  1. VIAEIXO entra em modo ponto a ponto (pick_only): cada clique adiciona um vértice ao eixo.
  2. Fantasma (linha elastica) mostra o traço do último ponto até o cursor.
  3. Enter finaliza o eixo e cria a polilinha no desenho (camada VIA_EIXO).
  4. Esc cancela.
  5. Depois, VIA GERAR NOME=... SECAO=... seleciona a polilinha do eixo e gera a via.
Modulo puro de orquestracao; a geometria e o desenho usam model/ e adapters existentes.
"""
from __future__ import annotations

import math
import sys
import traceback

from PySide6.QtCore import QPointF

from core import preview_shapes as PS


def _xy(p):
    if callable(getattr(p, "x", None)):
        return (float(p.x()), float(p.y()))
    return (float(p[0]), float(p[1]))


HELP = [
    "VIAEIXO | VIA EIXO - Desenha o eixo da via ponto a ponto.",
    "  Clique para adicionar vertices; Enter finaliza; Esc cancela.",
    "  Fantasma mostra a linha elastica do ultimo ponto ate o cursor.",
    "  O eixo fica na camada VIA_EIXO. Use VIA GERAR NOME=... SECAO=... selecionando o eixo.",
]


def _pt_dist(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


class _EixoSession:
    """Sessao ponto a ponto do eixo."""
    def __init__(self, win):
        self.win = win
        self.model = win.model
        self.adapter = getattr(win, "adapter", None)
        self.scene = getattr(win, "scene", None)
        self.viewport = getattr(win, "viewport", None)
        self.state = getattr(win, "state", None)
        self.cli = getattr(win, "cli", None)
        self.cm = getattr(win, "commands", None)
        self.pts = []
        self.preview_items = []  # (item, eid_ou_None)
        self._old_point_clicked = None
        self.active = False

    def _log(self, msg):
        if self.cli is not None:
            try:
                self.cli.log(msg)
            except Exception:
                pass

    def start(self):
        """Entra no modo ponto a ponto."""
        if self.active:
            return
        self.active = True
        self.pts = []
        self.cm._cmd = "VIAEIXO"
        self.cm._step = 0
        self.cm._pts = []
        self.state.begin_command("VIAEIXO")
        try:
            self.state.pick_only = True
        except Exception:
            pass
        self._log("VIA EIXO: modo ponto a ponto ativo. Clique para adicionar vertices; Enter finaliza; Esc cancela.")

    def _desenhar_preview(self):
        """Redesenha o fantasma (linha dos pontos + linha elastica ao cursor)."""
        self._limpar_preview()
        if not self.pts:
            return
        model = self.model
        # Linha fixa entre pontos ja clicados
        if len(self.pts) > 1:
            eid = model.polyline(self.pts, False)
            if eid:
                self.adapter.add(eid)
                self.preview_items.append((eid, None))
        # Linha elastica do ultimo ponto ao cursor
        if self.viewport is not None and getattr(self.viewport, "cursor_scene_pos", None) is not None:
            cur = _xy(self.viewport.cursor_scene_pos)
            eid = model.line(self.pts[-1], cur)
            if eid:
                self.adapter.add(eid)
                self.preview_items.append((eid, None))

    def _limpar_preview(self):
        for eid, _ in self.preview_items:
            if eid is not None and eid in self.model.entities:
                self.model.erase([eid])
        if self.adapter is not None:
            for eid, _ in self.preview_items:
                if eid is not None:
                    self.adapter.remove([eid])
        self.preview_items = []

    def adicionar_ponto(self, x, y):
        """Adiciona um vertice ao eixo (chamado ao clicar no viewport)."""
        if not self.active:
            return False
        p = (float(x), float(y))
        self.pts.append(p)
        self.cm._pts = list(self.pts)
        self.cm._step = len(self.pts)
        self._desenhar_preview()
        self._log("VIA EIXO: vertice %d em (%.3f, %.3f)." % (len(self.pts), p[0], p[1]))
        return True

    def finalizar(self):
        """Finaliza o eixo e cria a polilinha no desenho."""
        if not self.active:
            return False
        if len(self.pts) < 2:
            self._log("VIA EIXO: eixo precisa de pelo menos 2 pontos.")
            self.cancelar()
            return False
        self._limpar_preview()
        self.cm.push_undo()
        eid = self.model.polyline(self.pts, closed=False)
        # camada VIA_EIXO
        try:
            cam = "VIA_EIXO"
            if hasattr(self.model, "add_layer"):
                self.model.add_layer(cam, "#2D7FF9")
            elif cam not in self.model.layers:
                self.model.layers.append(cam)
            e = self.model.entities[eid]
            e.layer = cam
        except Exception:
            sys.stderr.write(traceback.format_exc())
        if self.adapter is not None:
            self.adapter.add(eid)
        self.cm._sel = {eid}
        self.adapter.set_selection({eid})
        self._log("VIA EIXO: eixo criado com %d vertices (id %d, camada VIA_EIXO)." % (len(self.pts), eid))
        self.cancelar()
        return True

    def cancelar(self):
        """Cancela a sessao e limpa o estado."""
        if not self.active:
            return
        self._limpar_preview()
        self.pts = []
        try:
            self.state.pick_only = False
        except Exception:
            pass
        self.cm._finish()
        self.active = False
        self._log("VIA EIXO: sessao cancelada.")


def executar(win, rest, log):
    """Entry point chamado pelo wrapper de cm.start. rest = argumentos apos VIAEIXO."""
    out = []
    log = out.append
    cm = win.commands
    sess = getattr(cm, "_via_eixo_sess", None)
    if sess is None:
        sess = _EixoSession(win)
        cm._via_eixo_sess = sess

    sub = (rest or "").strip().upper()
    if sub == "" or sub == "INICIAR":
        sess.start()
        return out
    if sub in ("SAIR", "CANCELAR", "ENCERRAR", "FIM"):
        sess.cancelar()
        return out
    if sub == "AJUDA":
        return list(HELP)
    return ["VIAEIXO: opcao desconhecida '%s'. VIAEIXO AJUDA para ajuda." % sub]


def _install_start(win):
    cm = win.commands
    if getattr(cm, "_via_eixo_installed", False):
        return
    cm._via_eixo_installed = True
    ostart = cm.start

    # Guarda o handler original de point_clicked do viewport para reconectar
    vp = getattr(win, "viewport", None)
    _orig_handler = None
    if vp is not None and hasattr(vp, "point_clicked"):
        # cm.on_point é o slot conectado ao sinal point_clicked
        _orig_handler = cm.on_point
        try:
            vp.point_clicked.disconnect(cm.on_point)
        except Exception:
            pass

    sess = _EixoSession(win)
    cm._via_eixo_sess = sess

    def start(token, _p=ostart):
        t = " ".join((token or "").strip().upper().split())
        if not (t == "VIAEIXO" or t.startswith("VIA EIXO")):
            return _p(token)
        cm.cancel(silent=True)
        resto = t[len("VIAEIXO"):].strip() if t == "VIAEIXO" else t[len("VIA EIXO"):].strip()
        try:
            out = executar(win, resto, win.cli.log)
            for ln in out:
                win.cli.log(ln)
        except Exception:
            traceback.print_exc(file=sys.stderr)
            win.cli.log("VIAEIXO: erro (veja o console).")
        return
    cm.start = start

    # Wrapper de point_clicked: intercepta cliques durante a sessao ativa
    if vp is not None and hasattr(vp, "point_clicked"):
        def _on_point(pt, _o=_orig_handler, _s=sess):
            x, y = pt.x(), pt.y()
            if _s.active:
                _s.adicionar_ponto(x, y)
                return
            if _o is not None:
                try:
                    _o(QPointF(x, y))
                except Exception:
                    sys.stderr.write(traceback.format_exc())
        try:
            vp.point_clicked.connect(_on_point)
        except Exception:
            sys.stderr.write(traceback.format_exc())

    # Wrapper de coordinates_changed: atualiza o fantasma a cada movimento do mouse
    if vp is not None and hasattr(vp, "coordinates_changed"):
        def _on_move(x, y, _s=sess):
            if _s.active:
                _s._desenhar_preview()
        try:
            vp.coordinates_changed.connect(_on_move)
        except Exception:
            sys.stderr.write(traceback.format_exc())

    # Wrapper de cancel_command: encerra a sessao no Esc
    if vp is not None and hasattr(vp, "cancel_command"):
        def _on_cancel(_s=sess):
            if _s.active:
                _s.cancelar()
        try:
            vp.cancel_command.connect(_on_cancel)
        except Exception:
            sys.stderr.write(traceback.format_exc())

    try:
        from core import help as H
        H.ALL_HELP["VIAEIXO"] = "\n".join(HELP)
        H.ALL_HELP["VIA EIXO"] = "\n".join(HELP)
    except Exception:
        pass
    try:
        from core import command_sync as K
        if not any(r["canon"] == "VIAEIXO" for r in K.ROWS):
            K.ROWS.append({"canon": "VIAEIXO", "aliases": ["VIA EIXO"], "cat": "Vias e trafego",
                           "help": "VIAEIXO / VIA EIXO - Desenho ponto a ponto do eixo da via com fantasma e grips (Bloco IV-B)."})
    except Exception:
        pass
    try:
        from core import space_rules as R
        R.ARG_COMMANDS.update({"VIAEIXO", "VIA EIXO"})
    except Exception:
        pass
    win.cli.log("VIAEIXO: desenho ponto a ponto do eixo da via (VIAEIXO AJUDA para ajuda).")


def install(win):
    try:
        _install_start(win)
    except Exception as exc:
        try:
            sys.stderr.write(traceback.format_exc())
        except BaseException:
            pass
        print("VitaCAD: VIAEIXO indisponivel:", exc)
