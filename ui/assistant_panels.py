"""VitaCAD Assistente - painel: chat, catalogo, contexto, modelo, regras, auditoria."""
from __future__ import annotations

import json

from PySide6.QtCore import QSignalBlocker, Qt, Signal
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDoubleSpinBox, QFileDialog,
                               QFormLayout, QFrame, QHBoxLayout, QHeaderView, QLabel,
                               QLineEdit, QPushButton, QScrollArea, QSpinBox,
                               QTableWidget, QTableWidgetItem, QTabWidget, QTextEdit,
                               QVBoxLayout, QWidget)

from assistant import backend, context, prompts, tools
from assistant.runtime import Assistant


def _lb(t, obj="muted"):
    w = QLabel(t)
    w.setObjectName(obj)
    return w


def _btn(t, fn, obj=""):
    b = QPushButton(t)
    if obj:
        b.setObjectName(obj)
    b.clicked.connect(lambda _=False: fn())
    return b


def _scroll(w):
    a = QScrollArea()
    a.setWidgetResizable(True)
    a.setFrameShape(QFrame.Shape.NoFrame)
    a.setWidget(w)
    return a


def _table(headers):
    t = QTableWidget(0, len(headers))
    t.setHorizontalHeaderLabels(headers)
    t.verticalHeader().setVisible(False)
    t.setAlternatingRowColors(True)
    t.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    return t


def _fill(t, rows):
    with QSignalBlocker(t):
        t.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for c, v in enumerate(row):
                it = QTableWidgetItem(str(v))
                t.setItem(r, c, it)


class AssistantPanel(QWidget):
    changed = Signal()

    def __init__(self, model, adapter, commands, viewport, state, window=None, parent=None):
        super().__init__(parent)
        self.ai = Assistant(model, adapter, commands, viewport, state, window)
        self.ex = self.ai.ex
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(6)
        root.addWidget(_lb("VITACAD ASSISTENTE LOCAL", "h1"))
        self.tabs = QTabWidget()
        root.addWidget(self.tabs, 1)
        self.tabs.addTab(self._t_chat(), "Assistente")
        self.tabs.addTab(self._t_catalog(), "Ferramentas")
        self.tabs.addTab(self._t_context(), "Contexto")
        self.tabs.addTab(self._t_model(), "Modelo")
        self.tabs.addTab(self._t_rules(), "Regras")
        self.tabs.addTab(self._t_audit(), "Auditoria")
        self._refresh_status()

    def show_tab(self, i):
        if 0 <= i < self.tabs.count():
            self.tabs.setCurrentIndex(i)

    # -------------------------------------------------------------- 1 CHAT
    def _t_chat(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        self.status = _lb("")
        lay.addWidget(self.status)
        self.chat = QTextEdit()
        self.chat.setReadOnly(True)
        lay.addWidget(self.chat, 1)
        self.pending_lb = _lb("Nenhuma acao pendente.")
        lay.addWidget(self.pending_lb)
        r = QHBoxLayout()
        r.addWidget(_btn("Aplicar acao", self._apply, "accent"))
        r.addWidget(_btn("Descartar", self._discard, "danger"))
        lay.addLayout(r)
        self.entry = QLineEdit()
        self.entry.setPlaceholderText("Ex: desenhar tabela com nomes, coordenadas, "
                                      + "azimutes e distancias do segmento selecionado")
        self.entry.returnPressed.connect(self._ask)
        lay.addWidget(self.entry)
        r2 = QHBoxLayout()
        r2.addWidget(_btn("Enviar", self._ask, "accent"))
        r2.addWidget(_btn("Tabela do selecionado", self._ex_table))
        r2.addWidget(_btn("UTM -> Geografica", self._ex_utm))
        lay.addLayout(r2)
        return w

    def _refresh_status(self):
        b = self.ai.backend
        mode = "modelo local" if b.loaded else "motor de regras (sem modelo)"
        self.status.setText("Modo: " + mode + " | perfil de contexto: "
                            + self.ai.context_profile
                            + " | procedencia estrita: "
                            + ("ON" if self.ai.strict_provenance else "OFF"))

    def _sync_chat(self):
        self.chat.setPlainText(chr(10).join(who.upper() + ": " + txt
                                           for who, txt in self.ai.transcript))
        sb = self.chat.verticalScrollBar()
        sb.setValue(sb.maximum())
        p = self.ai.pending
        self.pending_lb.setText(("PENDENTE: " + p.tool + " -> " + p.message)
                                if p else "Nenhuma acao pendente.")
        self._refresh_status()

    def _ask(self):
        t = self.entry.text().strip()
        if not t:
            return
        self.entry.clear()
        self.ai.ask(t)
        self._sync_chat()
        self._refresh_audit()
        self.changed.emit()

    def _apply(self):
        msg = self.ai.apply_pending()
        self._sync_chat()
        self._refresh_audit()
        self.changed.emit()
        self.ex.viewport.viewport().update()
        return msg

    def _discard(self):
        self.ai.discard_pending()
        self._sync_chat()
        self._refresh_audit()

    def _ex_table(self):
        self.entry.setText("desenhar tabela com nomes, coordenadas, azimutes "
                           + "e distancias dos segmentos")
        self._ask()

    def _ex_utm(self):
        self.entry.setText("converter UTM para geografica E=334000 N=7395000 fuso 23")
        self._ask()

    # ---------------------------------------------------------- 2 CATALOGO
    def _t_catalog(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(_lb("CATALOGO FECHADO - o modelo so pode chamar estas ferramentas"))
        bar = QHBoxLayout()
        self.cat_filter = QLineEdit()
        self.cat_filter.setPlaceholderText("Filtrar por nome ou categoria...")
        self.cat_filter.textChanged.connect(self._refresh_catalog)
        bar.addWidget(self.cat_filter, 1)
        self.cat_mut = QComboBox()
        self.cat_mut.addItems(["todas", "leitura", "mutacao"])
        self.cat_mut.currentIndexChanged.connect(self._refresh_catalog)
        bar.addWidget(self.cat_mut)
        lay.addLayout(bar)
        self.cat_table = _table(["FERRAMENTA", "CATEGORIA", "TIPO", "ARGS OBRIGATORIOS"])
        self.cat_table.itemSelectionChanged.connect(self._show_schema)
        lay.addWidget(self.cat_table, 1)
        self.schema = QTextEdit()
        self.schema.setReadOnly(True)
        lay.addWidget(self.schema, 1)
        r = QHBoxLayout()
        r.addWidget(_btn("Ver gramatica GBNF", self._show_grammar))
        r.addWidget(_btn("Exportar catalogo JSON", self._export_catalog))
        lay.addLayout(r)
        self._refresh_catalog()
        return w

    def _refresh_catalog(self):
        q = self.cat_filter.text().strip().lower()
        mode = self.cat_mut.currentText()
        rows = []
        for t in tools.TOOLS:
            if q and q not in t.name.lower() and q not in t.category.lower():
                continue
            if mode == "leitura" and t.mutating:
                continue
            if mode == "mutacao" and not t.mutating:
                continue
            rows.append((t.name, t.category, "MUTA" if t.mutating else "leitura",
                         ", ".join(t.required()) or "-"))
        _fill(self.cat_table, rows)

    def _show_schema(self):
        r = self.cat_table.currentRow()
        if r < 0:
            return
        it = self.cat_table.item(r, 0)
        spec = tools.BY_NAME.get(it.text()) if it else None
        if spec is None:
            return
        self.schema.setPlainText(json.dumps(spec.schema_json(), ensure_ascii=False, indent=1))

    def _show_grammar(self):
        self.schema.setPlainText(self.ai.grammar_text())

    def _export_catalog(self):
        p, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Catalogo",
                                           "vitacad_tools.json", "JSON (*.json)")
        if p:
            data = [t.schema_json() for t in tools.TOOLS]
            with open(p, "wb") as fh:
                fh.write(json.dumps(data, ensure_ascii=False, indent=1).encode("utf-8"))
            self.ai.say("assistente", "Catalogo exportado: " + p)
            self._sync_chat()

    # ---------------------------------------------------------- 3 CONTEXTO
    def _t_context(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        f = QFormLayout()
        self.ctx_profile = QComboBox()
        self.ctx_profile.addItems(list(context.PROFILES))
        self.ctx_profile.setCurrentText("padrao")
        self.ctx_profile.currentTextChanged.connect(self._set_profile)
        f.addRow(_lb("Perfil de contexto"), self.ctx_profile)
        lay.addLayout(f)
        self.ctx_budget = _lb("")
        lay.addWidget(self.ctx_budget)
        lay.addWidget(_btn("Atualizar contexto enviado ao modelo", self._refresh_ctx, "accent"))
        self.ctx_view = QTextEdit()
        self.ctx_view.setReadOnly(True)
        lay.addWidget(self.ctx_view, 2)
        lay.addWidget(_lb("PROCEDENCIA NUMERICA (fonte de todo valor-fato)"))
        self.ledger_view = QTextEdit()
        self.ledger_view.setReadOnly(True)
        lay.addWidget(self.ledger_view, 1)
        self._refresh_ctx()
        return _scroll(w)

    def _set_profile(self, name):
        self.ai.context_profile = name
        self._refresh_ctx()
        self._refresh_status()

    def _refresh_ctx(self):
        _ctx, txt = self.ai.context_text()
        self.ctx_view.setPlainText(txt)
        self.ctx_budget.setText(context.budget_warning(txt, self.ai.context_profile))
        self.ledger_view.setPlainText(self.ai.ledger.report())

    # ------------------------------------------------------------ 4 MODELO
    def _t_model(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(_btn("Sondar hardware", self._probe, "accent"))
        self.hw_view = QTextEdit()
        self.hw_view.setReadOnly(True)
        self.hw_view.setMaximumHeight(150)
        lay.addWidget(self.hw_view)
        f = QFormLayout()
        self.gguf = QLineEdit()
        self.tpl = QComboBox()
        self.tpl.addItems(list(prompts.CHAT_TEMPLATES))
        self.n_ctx = QSpinBox()
        self.n_ctx.setRange(512, 32768)
        self.n_ctx.setValue(2048)
        self.n_thr = QSpinBox()
        self.n_thr.setRange(1, 64)
        self.n_thr.setValue(5)
        self.n_gpu = QSpinBox()
        self.n_gpu.setRange(0, 200)
        self.n_gpu.setValue(0)
        self.max_tok = QSpinBox()
        self.max_tok.setRange(64, 2048)
        self.max_tok.setValue(320)
        self.temp = QDoubleSpinBox()
        self.temp.setRange(0.0, 1.0)
        self.temp.setSingleStep(0.05)
        self.temp.setValue(0.0)
        f.addRow(_lb("Arquivo GGUF"), self.gguf)
        f.addRow(_lb("Template de chat"), self.tpl)
        f.addRow(_lb("n_ctx"), self.n_ctx)
        f.addRow(_lb("n_threads"), self.n_thr)
        f.addRow(_lb("n_gpu_layers"), self.n_gpu)
        f.addRow(_lb("max_tokens"), self.max_tok)
        f.addRow(_lb("temperature"), self.temp)
        lay.addLayout(f)
        self.use_grammar = QCheckBox("Usar gramatica GBNF (recomendado)")
        self.use_grammar.setChecked(True)
        lay.addWidget(self.use_grammar)
        self.prefer_rules = QCheckBox("Preferir motor de regras quando houver regra")
        self.prefer_rules.setChecked(True)
        self.prefer_rules.toggled.connect(self._set_prefer)
        lay.addWidget(self.prefer_rules)
        r = QHBoxLayout()
        r.addWidget(_btn("Escolher GGUF...", self._pick_gguf))
        r.addWidget(_btn("Carregar modelo", self._load, "accent"))
        r.addWidget(_btn("Descarregar", self._unload))
        lay.addLayout(r)
        self.model_status = _lb("")
        lay.addWidget(self.model_status)
        lay.addStretch(1)
        self._probe()
        return _scroll(w)

    def _probe(self):
        info = backend.probe()
        prof = info["perfil_sugerido"]
        self.n_ctx.setValue(int(prof["n_ctx"]))
        self.n_thr.setValue(int(prof["n_threads"]))
        self.n_gpu.setValue(int(prof["n_gpu_layers"]))
        L = ["SONDA DE HARDWARE",
             "RAM_total_GB," + str(info["ram_gb"]),
             "CPU_cores," + str(info["cores"]),
             "VRAM_GB," + str(info["vram_gb"]),
             "orcamento_GB," + str(info["orcamento_gb"]),
             "classe_recomendada," + info["recomendado"]["classe"],
             "ctx_sugerido," + str(info["recomendado"]["ctx"]),
             "nota," + info["recomendado"]["nota"],
             "llama_cpp_disponivel," + ("SIM" if backend.llama_available() else "NAO"),
             "aviso," + info["aviso"]]
        self.hw_view.setPlainText(chr(10).join(L))
        self.model_status.setText("Backend: "
                                  + ("pronto" if backend.llama_available()
                                     else "instale requirements-assistant.txt"))

    def _pick_gguf(self):
        p, _ = QFileDialog.getOpenFileName(self, "VitaCAD - Modelo local", "",
                                           "GGUF (*.gguf)")
        if p:
            self.gguf.setText(p)

    def _profile(self):
        return {"model_path": self.gguf.text().strip(),
                "chat_template": self.tpl.currentText(),
                "n_ctx": self.n_ctx.value(), "n_threads": self.n_thr.value(),
                "n_gpu_layers": self.n_gpu.value(), "max_tokens": self.max_tok.value(),
                "temperature": self.temp.value(),
                "use_grammar": self.use_grammar.isChecked(), "max_repair": 2}

    def _load(self):
        ok = self.ai.backend.load(self.gguf.text().strip(), self._profile())
        self.model_status.setText(("Modelo carregado: " + self.ai.backend.path)
                                  if ok else ("Falha: " + self.ai.backend.last_error))
        self._refresh_status()

    def _unload(self):
        self.ai.backend.unload()
        self.model_status.setText("Modelo descarregado; motor de regras ativo.")
        self._refresh_status()

    def _set_prefer(self, on):
        self.ai.prefer_rules = bool(on)
        self._refresh_status()

    # ------------------------------------------------------------ 5 REGRAS
    def _t_rules(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(_lb("REGRAS TRAVADAS (nao editaveis)"))
        core = QTextEdit()
        core.setReadOnly(True)
        core.setPlainText(chr(10).join(prompts.CORE_RULES))
        core.setMaximumHeight(160)
        lay.addWidget(core)
        self.strict = QCheckBox("Procedencia estrita: bloquear numero-fato sem origem")
        self.strict.setChecked(True)
        self.strict.toggled.connect(self._set_strict)
        lay.addWidget(self.strict)
        lay.addWidget(_lb("NOTAS DO OPERADOR (nao alteram R1-R8)"))
        self.notes = QTextEdit()
        self.notes.setMaximumHeight(90)
        self.notes.setPlaceholderText("Ex: preferir datum SIRGAS2000 e fuso 23 nesta comarca")
        lay.addWidget(self.notes)
        lay.addWidget(_lb("TEMPLATE DE TAREFA ({user})"))
        self.task = QTextEdit()
        self.task.setPlainText(prompts.DEFAULT_TASK)
        self.task.setMaximumHeight(70)
        lay.addWidget(self.task)
        lay.addWidget(_lb("TEMPLATE DE REPARO ({errors})"))
        self.repair = QTextEdit()
        self.repair.setPlainText(prompts.DEFAULT_REPAIR)
        self.repair.setMaximumHeight(80)
        lay.addWidget(self.repair)
        lay.addWidget(_btn("Aplicar templates", self._apply_rules, "accent"))
        lay.addStretch(1)
        return _scroll(w)

    def _set_strict(self, on):
        self.ai.strict_provenance = bool(on)
        self._refresh_status()

    def _apply_rules(self):
        self.ai.operator_notes = self.notes.toPlainText()
        self.ai.task_template = self.task.toPlainText() or prompts.DEFAULT_TASK
        self.ai.repair_template = self.repair.toPlainText() or prompts.DEFAULT_REPAIR
        self.ai.say("assistente", "Templates atualizados. R1-R8 permanecem travadas.")
        self._sync_chat()

    # ---------------------------------------------------------- 6 AUDITORIA
    def _t_audit(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        r = QHBoxLayout()
        r.addWidget(_btn("Atualizar", self._refresh_audit, "accent"))
        r.addWidget(_btn("Exportar JSON", self._export_audit))
        r.addWidget(_btn("Exportar TXT", self._export_audit_txt))
        lay.addLayout(r)
        self.audit_table = _table(["HORA", "ORIGEM", "FERRAMENTA", "STATUS", "DETALHE"])
        lay.addWidget(self.audit_table, 1)
        self.audit_detail = QTextEdit()
        self.audit_detail.setReadOnly(True)
        lay.addWidget(self.audit_detail, 1)
        self.audit_table.itemSelectionChanged.connect(self._audit_detail)
        self._refresh_audit()
        return w

    def _refresh_audit(self):
        import time as _t
        rows = [(_t.strftime("%H:%M:%S", _t.localtime(r.stamp)), r.source, r.tool,
                 r.status, str(r.detail)[:90]) for r in reversed(self.ai.audit.rows)]
        _fill(self.audit_table, rows)

    def _audit_detail(self):
        i = self.audit_table.currentRow()
        if i < 0:
            return
        r = list(reversed(self.ai.audit.rows))[i]
        self.audit_detail.setPlainText(json.dumps(
            {"tool": r.tool, "args": r.args, "status": r.status,
             "detail": r.detail, "provenance": r.provenance},
            ensure_ascii=False, indent=1))

    def _export_audit(self):
        p, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Auditoria",
                                           "assistente_audit.json", "JSON (*.json)")
        if p:
            with open(p, "wb") as fh:
                fh.write(json.dumps(self.ai.audit.as_json(), ensure_ascii=False,
                                    indent=1).encode("utf-8"))

    def _export_audit_txt(self):
        p, _ = QFileDialog.getSaveFileName(self, "VitaCAD - Auditoria TXT",
                                           "assistente_audit.txt", "TXT (*.txt)")
        if p:
            with open(p, "wb") as fh:
                fh.write(self.ai.audit.report().encode("utf-8"))
