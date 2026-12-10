"""Assistente - protecao do backend GGUF e execucao sem travar a janela.

1) validate_gbnf(): confere a gramatica ANTES de entregar ao llama.cpp (nome de regra com '_' ou regra
   indefinida derrubava a inferencia com "access violation"); se houver problema, segue SEM gramatica.
2) run_in_thread(): inferencia/carga do modelo em thread; a janela principal continua TOTALMENTE
   interativa (mover, zoom, desenhar...). Uma caixa 'Assistente pensando... N s' com botao Cancelar
   aparece sobre a janela; o cancelamento interrompe a geracao (stopping_criteria) e libera a
   interface na hora. A avaliacao do prompt (parte mais lenta em CPU) nao e interrompivel pelo
   llama.cpp: nesse caso o modelo fica 'finalizando' e novos pedidos ao modelo esperam.
3) Assistant.ask nao reentra enquanto um pedido ao modelo esta em andamento.
"""
from __future__ import annotations

import re
import threading
import time

NAME_RX = re.compile(r"^[a-zA-Z][a-zA-Z0-9-]*$")
_IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_-]*")


class Cancelled(Exception):
    pass


def _idents(body):
    """Identificadores fora de literais "..." e classes [...]."""
    out, i, n = [], 0, len(body)
    while i < n:
        c = body[i]
        if c == '"':
            i += 1
            while i < n and body[i] != '"':
                i += 2 if body[i] == "\\" else 1
            i += 1
        elif c == "[":
            i += 1
            while i < n and body[i] != "]":
                i += 2 if body[i] == "\\" else 1
            i += 1
        else:
            m = _IDENT.match(body, i)
            if m:
                out.append(m.group(0))
                i = m.end()
            else:
                i += 1
    return out


def validate_gbnf(text):
    """Lista de problemas (vazia = ok): nomes invalidos, regra duplicada/indefinida, sem root."""
    problems, defined, refs = [], set(), set()
    for ln in str(text).splitlines():
        if "::=" not in ln:
            continue
        name, body = ln.split("::=", 1)
        name = name.strip()
        if not NAME_RX.match(name):
            problems.append("nome de regra invalido: " + name)
        if name in defined:
            problems.append("regra duplicada: " + name)
        defined.add(name)
        refs.update(_idents(body))
    if "root" not in defined:
        problems.append("sem regra root")
    for r in sorted(refs - defined):
        problems.append("regra indefinida: " + r)
    return problems


def _busy_box(QtW, QtC, parent, title, cancel_event):
    QDialog, QLabel, QProgressBar, QPushButton, QVBoxLayout, QHBoxLayout = (
        QtW.QDialog, QtW.QLabel, QtW.QProgressBar, QtW.QPushButton, QtW.QVBoxLayout, QtW.QHBoxLayout)
    Qt = QtC.Qt
    dlg = QDialog(parent, Qt.WindowType.Tool | Qt.WindowType.WindowTitleHint | Qt.WindowType.CustomizeWindowHint)
    dlg.setWindowTitle("VitaCAD - Assistente")
    dlg.setModal(False)
    lab = QLabel(title)
    bar = QProgressBar()
    bar.setRange(0, 0)
    bar.setTextVisible(False)
    btn = QPushButton("Cancelar")
    btn.clicked.connect(cancel_event.set)
    lay = QVBoxLayout(dlg)
    lay.addWidget(lab)
    lay.addWidget(bar)
    row = QHBoxLayout()
    row.addStretch(1)
    row.addWidget(btn)
    lay.addLayout(row)
    dlg.setMinimumWidth(340)
    return dlg, lab


def run_in_thread(fn, title="Assistente pensando", cancel=None):
    """Executa fn em thread mantendo a GUI interativa. Levanta Cancelled se o usuario cancelar."""
    cancel = cancel or threading.Event()
    try:
        from PySide6 import QtCore, QtWidgets
        app = QtCore.QCoreApplication.instance()
    except Exception:
        return fn()
    if app is None or QtCore.QThread.currentThread() is not app.thread():
        return fn()
    box = {}

    def work():
        try:
            box["r"] = fn()
        except BaseException as exc:                      # noqa: BLE001
            box["e"] = exc

    parent = QtWidgets.QApplication.activeWindow()
    if parent is None:
        parent = next((w for w in QtWidgets.QApplication.topLevelWidgets() if isinstance(w, QtWidgets.QMainWindow)), None)
    dlg, lab = _busy_box(QtWidgets, QtCore, parent, title + "...", cancel)
    t0 = time.time()
    th = threading.Thread(target=work, daemon=True)
    th.start()
    loop = QtCore.QEventLoop()
    timer = QtCore.QTimer()
    timer.setTimerType(QtCore.Qt.TimerType.CoarseTimer)
    timer.setInterval(250)

    def tick():
        s = int(time.time() - t0)
        extra = "  (modelos em CPU podem levar 30-90 s; regras respondem na hora)" if s >= 15 else ""
        lab.setText("%s... %d s%s" % (title, s, extra))
        lab.setWordWrap(True)
        if cancel.is_set() or not th.is_alive():
            loop.quit()

    timer.timeout.connect(tick)
    timer.start()
    app.aboutToQuit.connect(cancel.set)
    if parent is not None:
        g = parent.geometry()
        dlg.adjustSize()
        dlg.move(g.center().x() - dlg.width() // 2, g.bottom() - dlg.height() - 140)
    dlg.show()
    QtWidgets.QApplication.setOverrideCursor(QtCore.Qt.CursorShape.BusyCursor)
    try:
        loop.exec()
    finally:
        timer.stop()
        QtWidgets.QApplication.restoreOverrideCursor()
        dlg.close()
        dlg.deleteLater()
    if th.is_alive():                                    # cancelado: o thread termina sozinho
        raise Cancelled()
    th.join()
    if "e" in box:
        raise box["e"]
    return box["r"]


def _inject_cancel(llm, cancel):
    """Faz o llama.cpp parar a geracao quando 'cancel' for acionado (stopping_criteria)."""
    try:
        from llama_cpp import StoppingCriteriaList
    except Exception:
        return None
    orig = llm.create_completion

    def create_completion(*a, **kw):
        kw["stopping_criteria"] = StoppingCriteriaList([lambda ids, logits: cancel.is_set()])
        return orig(*a, **kw)

    llm.create_completion = create_completion
    return orig


def register():
    from assistant import backend, prompts, runtime
    cls = backend.LlamaBackend
    if not getattr(cls, "_safe_wrapped", False):
        orig_decide, orig_load = cls.decide, cls.load

        def decide(self, system, user, tools):
            lock = self.__dict__.setdefault("_infer_lock", threading.Lock())
            if lock.locked():
                return None, "o modelo ainda esta finalizando a tentativa anterior; aguarde alguns segundos"
            saved = self.profile.get("use_grammar")
            note = ""
            if saved:
                problems = validate_gbnf(prompts.build_grammar(tools))
                if problems:
                    self.profile["use_grammar"] = False
                    note = "gramatica invalida (%s); inferencia sem gramatica" % problems[0]
            cancel = threading.Event()
            restore = _inject_cancel(self.llm, cancel) if self.llm is not None else None
            t0 = time.time()

            def job():
                with lock:
                    return orig_decide(self, system, user, tools)

            try:
                res = run_in_thread(job, "Assistente pensando", cancel)
            except Cancelled:
                res = (None, "cancelado pelo usuario")
            finally:
                self.profile["use_grammar"] = saved
                if restore is not None:
                    try:
                        self.llm.create_completion = restore
                    except Exception:
                        pass
            self.last_seconds = round(time.time() - t0, 1)
            if note:
                self.last_error = note
            return res

        def load(self, path, profile):
            return run_in_thread(lambda: orig_load(self, path, profile), "Carregando modelo")

        cls.decide, cls.load, cls._safe_wrapped = decide, load, True
    A = runtime.Assistant
    if not getattr(A, "_busy_wrapped", False):
        orig_ask = A.ask

        def ask(self, user_text):
            if getattr(self, "_busy", False):
                msg = "Aguarde: o pedido anterior ainda esta sendo processado."
                self.say("assistente", msg)
                return runtime.Decision("-", {}, "rule", False, msg)
            self._busy = True
            try:
                return orig_ask(self, user_text)
            finally:
                self._busy = False

        A.ask, A._busy_wrapped = ask, True
