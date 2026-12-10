"""VitaCAD - selection_tools: Ctrl/Shift+clique, DRAWORDER e filtro de selecao (estilo Revit).

1) Ctrl+clique ou Shift+clique no vazio de comando alterna o objeto na selecao (adiciona/remove).
   Janela com Ctrl adiciona os objetos da janela; janela com Shift remove. Sem tecla, o comportamento e o de antes.
2) DRAWORDER (DR): seleciona objetos e pede [Above/Under/Front/Back]. HATCHTOBACK (hachuras para tras) e TEXTTOFRONT
   (textos e cotas para frente). A ordem e a da lista de entidades do modelo: e ela que o DXF grava, entao vale no AutoCAD.
   Na tela, cada entidade reordenada recebe um Z proprio (atributo draw_z), que vale por cima do Z da camada.
3) SELFILTER (FILTRO): janela com categorias e camadas da selecao, contagem por item, Marcar tudo/Nenhum/Inverter. Tambem aparece
   como botao no painel Propriedades.
Nada edita cad_viewport.py nem o command_manager: tudo e embrulhado em tempo de execucao (padrao dos outros comandos).
"""
import sys
import traceback

ORDEM_FRENTE, ORDEM_FUNDO = 10000.0, -10000.0
CMDS = {"DRAWORDER": "DRAWORDER", "DR": "DRAWORDER", "HATCHTOBACK": "HATCHTOBACK", "TEXTTOFRONT": "TEXTTOFRONT",
        "SELFILTER": "SELFILTER", "FILTRO": "SELFILTER", "SELFILT": "SELFILTER"}
OPT_WORDS = {"F": "F", "FRONT": "F", "FRENTE": "F", "B": "B", "BACK": "B", "FUNDO": "B", "TRAS": "B",
             "A": "A", "ABOVE": "A", "ACIMA": "A", "U": "U", "UNDER": "U", "ABAIXO": "U"}
OPT_TEXT = {"F": "frente", "B": "fundo", "A": "acima do objeto de referencia", "U": "abaixo do objeto de referencia"}


def _log(cm, msg):
    try:
        cm.cli.log(msg)
    except Exception:
        print(msg)


def _xy(p):
    if callable(getattr(p, "x", None)):
        return (float(p.x()), float(p.y()))
    return (float(p[0]), float(p[1]))


def _modifiers():
    """(ctrl, shift) no instante da chamada."""
    try:
        from PySide6.QtCore import Qt
        from PySide6.QtGui import QGuiApplication
        m = QGuiApplication.keyboardModifiers()
        return bool(m & Qt.KeyboardModifier.ControlModifier), bool(m & Qt.KeyboardModifier.ShiftModifier)
    except Exception:
        return False, False


def _set_pick(cm, on):
    try:
        cm.state.pick_only = bool(on)
        cm.viewport.viewport().update()
    except Exception:
        pass


def _set_selection(cm, ids):
    cm._sel = set(ids)
    cm.adapter.set_selection(cm._sel)


# ---------------------------------------------------------------- ordem de desenho
def z_efetivo(model, e):
    dz = getattr(e, "draw_z", None)
    if dz is not None:
        return float(dz)
    try:
        return float(model.z_of(e.layer))
    except Exception:
        return 1.0


def reordenar(model, ids, op, ref=None):
    """Reordena model.entities no proprio dict (preserva identidade) e marca draw_z. Devolve o numero de entidades movidas."""
    ents = model.entities
    alvo = set(ids) - {ref}
    alvo &= set(ents)
    if not alvo:
        return 0
    itens = list(ents.items())
    mover = [(i, e) for i, e in itens if i in alvo]
    resto = [(i, e) for i, e in itens if i not in alvo]
    if op == "F":
        novo = resto + mover
        z = ORDEM_FRENTE
    elif op == "B":
        novo = mover + resto
        z = ORDEM_FUNDO
    elif op in ("A", "U") and ref in ents:
        k = [i for i, _ in resto].index(ref)
        novo = resto[:k + 1] + mover + resto[k + 1:] if op == "A" else resto[:k] + mover + resto[k:]
        z = z_efetivo(model, ents[ref])
    else:
        return 0
    ents.clear()
    ents.update(novo)
    for i, e in mover:
        e.draw_z = z
    return len(mover)


def hatch_ids(model):
    return [i for i, e in model.entities.items() if getattr(e, "kind", "") == "hatch"]


def text_ids(model):
    return [i for i, e in model.entities.items() if getattr(e, "kind", "") in ("text", "dimension")]


class DrawOrderSession:
    def __init__(self, cm, pre=()):
        self.cm = cm
        self.sel = set(pre)
        self.phase = "option" if self.sel else "select"
        self.op = None

    def prompt(self):
        cli = self.cm.cli
        if self.phase == "select":
            cli.prompt("DRAWORDER - selecione objetos (clique, janela ou ALL) e Enter:")
        elif self.phase == "option":
            cli.prompt("DRAWORDER [Above/Under/Front/Back] <Back>:")
        else:
            cli.prompt("DRAWORDER - clique no objeto de referencia:")

    def begin(self):
        cm = self.cm
        cm._cmd, cm._step, cm._pts, cm._sel = "DRAWORDER", 0, [], set(self.sel)
        cm.state.begin_command("DRAWORDER")
        _log(cm, "Command: DRAWORDER")
        cm.adapter.set_selection(cm._sel)
        _set_pick(cm, True)
        self.prompt()

    def _pick(self, p):
        cm = self.cm
        return cm.model.pick(_xy(p), 6.0 * cm.viewport.units_per_pixel)

    def on_point(self, p):
        cm = self.cm
        eid = self._pick(p)
        if self.phase == "select":
            if eid is None:
                _log(cm, "0 found")
                return True
            self.sel.symmetric_difference_update({eid})
            _set_selection(cm, self.sel)
            _log(cm, "%d selecionado(s)" % len(self.sel))
        elif self.phase == "ref":
            if eid is None or eid in self.sel:
                _log(cm, "Clique num objeto que nao esteja na selecao.")
                return True
            self.apply(eid)
        else:
            _log(cm, "Escolha A, U, F ou B (ou Enter para Back).")
        return True

    def on_selection(self, rect, crossing):
        cm = self.cm
        if self.phase != "select":
            return True
        ids = cm.model.select((rect.left(), rect.top(), rect.right(), rect.bottom()), crossing)
        self.sel.update(ids)
        _set_selection(cm, self.sel)
        _log(cm, "%d encontrado(s), %d selecionado(s)" % (len(ids), len(self.sel)))
        return True

    def submit(self, text):
        cm = self.cm
        t = (text or "").strip().upper()
        if self.phase == "select":
            if t in ("ALL", "TODOS"):
                self.sel = set(i for i, e in cm.model.entities.items() if cm.model.is_editable(e))
                _set_selection(cm, self.sel)
                _log(cm, "%d selecionado(s)" % len(self.sel))
                return True
            return False
        if self.phase == "option":
            op = OPT_WORDS.get(t)
            if op is None:
                _log(cm, "Opcao invalida. Use Above, Under, Front ou Back.")
                return True
            self.choose(op)
            return True
        return False

    def choose(self, op):
        self.op = op
        if op in ("A", "U"):
            self.phase = "ref"
            self.prompt()
        else:
            self.apply(None)

    def confirm(self):
        if self.phase == "select":
            if not self.sel:
                self.cm._finish("*Cancel*")
                return
            self.phase = "option"
            self.prompt()
        elif self.phase == "option":
            self.choose("B")
        else:
            _log(self.cm, "Clique no objeto de referencia ou Esc para cancelar.")

    def apply(self, ref):
        cm = self.cm
        cm._push_undo()
        n = reordenar(cm.model, self.sel, self.op, ref)
        if n == 0:
            cm.pop_undo()
        else:
            cm.adapter.rebuild()
        cm._finish("DRAWORDER: %d objeto(s) enviado(s) para %s." % (n, OPT_TEXT[self.op]) if n else "DRAWORDER: nada alterado.")


def run_simple(cm, ids, op, nome, qual):
    ids = list(ids)
    if not ids:
        _log(cm, "%s: nenhum objeto %s no desenho." % (nome, qual))
        return 0
    cm._push_undo()
    n = reordenar(cm.model, ids, op)
    if n:
        cm.adapter.rebuild()
    else:
        cm.pop_undo()
    _log(cm, "%s: %d objeto(s) %s." % (nome, n, "enviados para tras" if op == "B" else "trazidos para frente"))
    return n


# ---------------------------------------------------------------- filtro de selecao
def rotulo_tipo(e):
    k = getattr(e, "kind", "?")
    if k == "polyline":
        return "Polilinha fechada" if getattr(e, "closed", False) else "Polilinha aberta"
    if k == "hatch":
        return "Hachura solida" if getattr(e, "pattern", "") == "SOLID" else "Hachura de padrao"
    if k == "insert":
        return "Bloco: %s" % (getattr(e, "block_name", "") or "?")
    nomes = {"line": "Linha", "circle": "Circulo", "arc": "Arco", "text": "Texto", "dimension": "Cota", "point": "Ponto (CogoPoint)"}
    return nomes.get(k, str(k).capitalize())


def categorias(model, ids):
    """({tipo: [ids]}, {camada: [ids]}) da selecao."""
    por_tipo, por_camada = {}, {}
    for i in ids:
        e = model.entities.get(i)
        if e is None:
            continue
        por_tipo.setdefault(rotulo_tipo(e), []).append(i)
        por_camada.setdefault(str(getattr(e, "layer", "0")), []).append(i)
    return por_tipo, por_camada


def filtrar(model, ids, tipos_ok, camadas_ok):
    out = set()
    for i in ids:
        e = model.entities.get(i)
        if e is not None and rotulo_tipo(e) in tipos_ok and str(getattr(e, "layer", "0")) in camadas_ok:
            out.add(i)
    return out


def abrir_filtro(win):
    """Janela Qt do filtro. Devolve True se aplicou."""
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import (QDialog, QHBoxLayout, QLabel, QPushButton, QTabWidget, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget)
    cm = win.commands
    ids = set(cm._sel) or set(getattr(win.adapter, "selected", ()))
    if not ids:
        _log(cm, "SELFILTER: selecione objetos antes de filtrar.")
        return False
    tipos, camadas = categorias(cm.model, ids)
    dlg = QDialog(win)
    dlg.setWindowTitle("Filtro de selecao")
    dlg.resize(420, 480)
    lay = QVBoxLayout(dlg)
    lay.addWidget(QLabel("Marque o que deve permanecer selecionado."))
    abas = QTabWidget()
    lay.addWidget(abas, 1)
    arvores = []
    for titulo, dados in (("Por tipo", tipos), ("Por camada", camadas)):
        tr = QTreeWidget()
        tr.setHeaderLabels(["Categoria", "Qtd"])
        tr.setRootIsDecorated(False)
        for nome in sorted(dados):
            it = QTreeWidgetItem([nome, str(len(dados[nome]))])
            it.setFlags(it.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            it.setCheckState(0, Qt.CheckState.Checked)
            tr.addTopLevelItem(it)
        tr.setColumnWidth(0, 270)
        abas.addTab(tr, titulo)
        arvores.append(tr)
    total = QLabel()
    lay.addWidget(total)

    def marcados(tr):
        return {tr.topLevelItem(k).text(0) for k in range(tr.topLevelItemCount())
                if tr.topLevelItem(k).checkState(0) == Qt.CheckState.Checked}

    def atualizar(*_):
        total.setText("Total selecionado: %d de %d objeto(s)" % (len(filtrar(cm.model, ids, marcados(arvores[0]), marcados(arvores[1]))), len(ids)))

    def todos(estado):
        for tr in arvores:
            for k in range(tr.topLevelItemCount()):
                tr.topLevelItem(k).setCheckState(0, estado)

    def inverter():
        tr = arvores[abas.currentIndex()]
        for k in range(tr.topLevelItemCount()):
            it = tr.topLevelItem(k)
            it.setCheckState(0, Qt.CheckState.Unchecked if it.checkState(0) == Qt.CheckState.Checked else Qt.CheckState.Checked)

    for tr in arvores:
        tr.itemChanged.connect(atualizar)
    barra = QHBoxLayout()
    for txt, fn in (("Marcar tudo", lambda: todos(Qt.CheckState.Checked)), ("Desmarcar tudo", lambda: todos(Qt.CheckState.Unchecked)), ("Inverter aba", inverter)):
        b = QPushButton(txt)
        b.clicked.connect(lambda _=False, f=fn: f())
        barra.addWidget(b)
    lay.addLayout(barra)
    fim = QHBoxLayout()
    ok, cancel = QPushButton("Aplicar"), QPushButton("Cancelar")
    ok.clicked.connect(dlg.accept)
    cancel.clicked.connect(dlg.reject)
    fim.addStretch(1)
    fim.addWidget(cancel)
    fim.addWidget(ok)
    lay.addLayout(fim)
    atualizar()
    if dlg.exec() != QDialog.DialogCode.Accepted:
        return False
    novo = filtrar(cm.model, ids, marcados(arvores[0]), marcados(arvores[1]))
    _set_selection(cm, novo)
    _log(cm, "SELFILTER: %d de %d objeto(s) mantido(s)." % (len(novo), len(ids)))
    return True


def instalar_botao(win):
    """Botao 'Filtrar selecao' no painel Propriedades (acima do quadro). Devolve True se achou o painel."""
    from PySide6.QtWidgets import QPushButton
    panel = getattr(win, "_vc_props_panel", None)
    if panel is None:
        try:
            from ui import propsboard as PB
            panel = PB._find_panel(win)
        except Exception:
            panel = None
    if panel is None or getattr(panel, "_vc_filter_btn", None) is not None:
        return panel is not None
    btn = QPushButton("Filtrar selecao...")
    btn.setToolTip("Mantem so as categorias/camadas marcadas (como o Filtro do Revit). Comando: SELFILTER")
    btn.setEnabled(False)
    btn.clicked.connect(lambda _=False: abrir_filtro(win))
    lay = panel.layout()
    board = getattr(panel, "_vc_board", None)
    k = lay.indexOf(board) if board is not None else -1
    lay.insertWidget(k if k >= 0 else min(2, lay.count()), btn)
    panel._vc_filter_btn = btn
    ad = win.adapter
    antigo = ad.on_selection_changed

    def mudou(*a, **k):
        r = antigo(*a, **k) if (callable(antigo) and (a or k)) else None
        n = len(ad.selected)
        btn.setEnabled(n > 0)
        btn.setText("Filtrar selecao... (%d)" % n if n else "Filtrar selecao...")
        return r
    ad.on_selection_changed = mudou
    mudou()
    return True


# ---------------------------------------------------------------- instalacao
def _ativar_z(adapter):
    if getattr(adapter, "_vc_drawz", False):
        return
    orig = adapter._build

    def build(e):
        items = orig(e)
        dz = getattr(e, "draw_z", None)
        if dz is not None:
            for it in items:
                it.setZValue(float(dz))
        return items
    adapter._build = build
    adapter._vc_drawz = True


def install(win):
    try:
        cm = win.commands
        if getattr(cm, "_vc_seltools", False):
            return
        cm._vc_seltools, cm._vc_dro = True, None
        _ativar_z(win.adapter)
        o_start, o_submit, o_point = cm.start, cm.submit, cm.on_point
        o_sel, o_confirm, o_finish = cm.on_selection, cm._confirm_command, cm._finish
        try:
            from core.command_manager import SELECT_CMDS as BASE_SEL
        except Exception:
            BASE_SEL = {"ERASE", "MOVE", "COPY", "ROTATE", "MIRROR", "TRIM", "EXTEND"}

        def ativo():
            return cm._vc_dro if cm._cmd == "DRAWORDER" and cm._vc_dro is not None else None

        def start(token):
            parts = (token or "").strip().split(None, 1)
            h = CMDS.get(parts[0].upper()) if parts else None
            rest = parts[1].strip() if len(parts) > 1 else ""
            if h is None:
                o_start(token)
                return
            pre = set(cm._sel) if cm._cmd is None else set()
            if h == "DRAWORDER":
                cm.cancel(silent=True)
                cm._vc_dro = DrawOrderSession(cm, pre)
                cm._vc_dro.begin()
                if rest:
                    cm._vc_dro.submit(rest)
            elif h == "HATCHTOBACK":
                cm.cancel(silent=True)
                run_simple(cm, hatch_ids(cm.model), "B", "HATCHTOBACK", "de hachura")
            elif h == "TEXTTOFRONT":
                cm.cancel(silent=True)
                run_simple(cm, text_ids(cm.model), "F", "TEXTTOFRONT", "de texto ou cota")
            elif h == "SELFILTER":
                cm.cancel(silent=True)
                cm._sel = pre
                try:
                    win.adapter.set_selection(pre)
                    abrir_filtro(win)
                except Exception:
                    traceback.print_exc(file=sys.stderr)
                    _log(cm, "SELFILTER: erro (veja o console).")

        def submit(text):
            s = ativo()
            if s is not None and s.submit(text):
                return
            o_submit(text)

        def on_point(p):
            s = ativo()
            if s is not None and s.on_point(p):
                return
            if cm._cmd is None:
                ctrl, shift = _modifiers()
                if ctrl or shift:
                    eid = cm.model.pick(_xy(p), 6.0 * cm.viewport.units_per_pixel)
                    if eid is None:
                        _log(cm, "0 found")
                        return
                    nova = set(cm._sel)
                    nova.symmetric_difference_update({eid})
                    _set_selection(cm, nova)
                    _log(cm, "%d selecionado(s)" % len(nova))
                    return
            o_point(p)

        def on_selection(rect, crossing):
            s = ativo()
            if s is not None and s.on_selection(rect, crossing):
                return
            if cm._cmd is None:
                ctrl, shift = _modifiers()
                if ctrl or shift:
                    ids = set(cm.model.select((rect.left(), rect.top(), rect.right(), rect.bottom()), crossing))
                    nova = (set(cm._sel) - ids) if shift else (set(cm._sel) | ids)
                    _set_selection(cm, nova)
                    _log(cm, "%d encontrado(s): %s, %d selecionado(s)" % (len(ids), "removidos" if shift else "adicionados", len(nova)))
                    return
            o_sel(rect, crossing)

        def confirm_cmd():
            s = ativo()
            if s is not None:
                s.confirm()
                return
            o_confirm()

        def finish(msg=None):
            cm._vc_dro = None
            _set_pick(cm, False)
            o_finish(msg)

        vp, cli = win.viewport, win.cli
        for sig, old, new in ((vp.point_clicked, o_point, on_point), (vp.selection_requested, o_sel, on_selection),
                              (cli.command_submitted, o_submit, submit)):
            try:
                sig.disconnect(old)
            except (TypeError, RuntimeError):
                pass
            sig.connect(new)
        cm.start, cm.submit, cm.on_point, cm.on_selection, cm._confirm_command, cm._finish = start, submit, on_point, on_selection, confirm_cmd, finish
        try:
            from core import command_manager as CMOD
            for k, v in CMDS.items():
                CMOD.ALIASES.setdefault(k, v)
            from core import space_rules as R
            R.ARG_COMMANDS.update({"DRAWORDER", "DR"})
        except Exception:
            pass
        achou = False
        try:
            achou = instalar_botao(win)
        except ImportError:
            pass
        except Exception:
            traceback.print_exc(file=sys.stderr)
        win.cli.log("Selecao: Ctrl/Shift+clique alterna objetos (janela: Ctrl adiciona, Shift remove). DRAWORDER (DR), HATCHTOBACK, TEXTTOFRONT, "
                    "SELFILTER%s." % (" e botao no painel Propriedades" if achou else " (painel Propriedades nao encontrado: so o comando)"))
    except Exception as exc:
        try:
            sys.stderr.write(traceback.format_exc())
        except BaseException:
            pass
        print("VitaCAD: selection_tools indisponivel:", exc)
