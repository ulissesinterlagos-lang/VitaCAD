"""VitaCAD - via_dialog: janela "Vias e sinalizacao" (gerador de vias com todos os parametros editaveis).

Abre com VIA (sem argumentos), VIA JANELA ou o menu Topografia > Vias e trafego. Janela nao modal: voce pode selecionar o eixo no desenho
com a janela aberta. Abas:
 - Secoes: lista das secoes cadastradas; editor completo por lado (faixas, acostamento, estacionamento, sarjeta, meio-fio, passeio, ...),
   modelos SUDECAP/PBH de meio-fio e sarjeta, validacao contra MBST/NBR 9050 e largura total.
 - Gerar via: secao, nome, raio, passo, LBO, tipo, placas, hachura, alcas; gera a partir da polilinha selecionada; tabela das vias
   (regerar com novos parametros, apagar, exportar alcas em CSV).
 - Normas e modelos: texto de VIA NORMAS, modelos e larguras de marcas; salvar/carregar secoes e vias (JSON).
Tudo passa pelos mesmos caminhos do comando VIA (core.via_cmd.executar, estado, V.validar), entao o que a janela faz o comando tambem faz.
"""
import sys
import traceback

# atributo, rotulo, tipo, min, max, passo, casas, dica
CAMPOS = (
    ("faixas", "Faixas de rolamento (m, separadas por virgula)", "lista", 0, 0, 0, 0, "Da faixa mais proxima do eixo para fora. Ex.: 3.5,3.5. A ultima e a adjacente ao meio-fio (se nao houver acostamento/estacionamento)."),
    ("acostamento", "Acostamento (m)", "num", 0.0, 10.0, 0.10, 2, "0 = sem acostamento."),
    ("estacionamento", "Faixa de estacionamento (m)", "num", 0.0, 10.0, 0.10, 2, "0 = sem estacionamento. Ex.: 2.20."),
    ("sarjeta", "Sarjeta - largura (m)", "num", 0.0, 3.0, 0.01, 3, "Entre a borda do pavimento e o pe do meio-fio."),
    ("sarjeta_incl", "Sarjeta - inclinacao (%)", "num", 0.0, 40.0, 0.5, 1, "Queda da sarjeta em direcao ao meio-fio."),
    ("sarjeta_esp", "Sarjeta - espessura (m)", "num", 0.0, 1.0, 0.01, 3, "Informativa (nao altera o desenho em planta)."),
    ("meio_fio_larg", "Meio-fio - largura do topo (m)", "num", 0.0, 1.0, 0.01, 3, "E a largura desenhada e hachurada em planta."),
    ("meio_fio_altura", "Meio-fio - altura exposta (m)", "num", 0.0, 1.0, 0.01, 3, "Valor de trabalho 0,15 m (a norma consultada nao traz a altura da face)."),
    ("meio_fio_base", "Meio-fio - largura da base (m)", "num", 0.0, 1.0, 0.01, 3, "Informativa (nao altera o desenho em planta)."),
    ("meio_fio_total", "Meio-fio - largura total com sarjeta/base (m)", "num", 0.0, 1.5, 0.01, 3, "Informativa (nao altera o desenho em planta)."),
    ("passeio", "Passeio - largura total (m)", "num", 0.0, 12.0, 0.05, 2, "Inclui faixa de servico, faixa livre e faixa de acesso."),
    ("faixa_servico", "Passeio - faixa de servico (m)", "num", 0.0, 5.0, 0.05, 2, "NBR 9050: recomendado >= 0,70 m em calcadas novas."),
    ("faixa_acesso", "Passeio - faixa de acesso (m)", "num", 0.0, 5.0, 0.05, 2, "Lado do lote."),
    ("passeio_incl", "Passeio - inclinacao transversal (%)", "num", 0.0, 10.0, 0.1, 1, "NBR 9050: maximo 3 %."),
)
GLOBAIS = (
    ("canteiro", "Canteiro central (m)", 0.0, 30.0, 0.10, 2, "0 = sem canteiro. Largura total, centrada no eixo."),
    ("abaulamento", "Abaulamento (%)", 0.0, 10.0, 0.1, 1, "Queda transversal da pista a partir do eixo."),
    ("velocidade", "Velocidade regulamentada (km/h)", 5.0, 140.0, 5.0, 0, "Define a largura das linhas de marcacao (LBO, LFO, LMS)."),
)


def parse_faixas(texto):
    nums = [float(x) for x in str(texto).replace(";", ",").replace(" ", "").split(",") if x != ""]
    if not nums or any(n <= 0 for n in nums):
        raise ValueError("informe ao menos uma faixa e todas maiores que zero (ex.: 3.5,3.5)")
    return nums


def valores_do_lado(lado):
    out = {}
    for c in CAMPOS:
        v = getattr(lado, c[0])
        out[c[0]] = ",".join(("%g" % x) for x in v) if c[2] == "lista" else float(v)
    return out


def lado_dos_valores(valores, base):
    """Cria um Lado a partir do dicionario do formulario (campos nao tratados vem de 'base')."""
    from model import via_param as V
    kw = {k: getattr(base, k) for k in ("meio_fio_tipo",)}
    for c in CAMPOS:
        raw = valores[c[0]]
        kw[c[0]] = parse_faixas(raw) if c[2] == "lista" else float(raw)
    return V.Lado(**kw)


def secao_do_formulario(nome, globais, vals_d, vals_e, espelhar, base):
    from model import via_param as V
    nome = str(nome).strip().upper().replace(" ", "_")
    if not nome:
        raise ValueError("informe o nome da secao")
    d = lado_dos_valores(vals_d, base.dir)
    e = lado_dos_valores(vals_d if espelhar else vals_e, base.esq)
    return V.Secao(nome=nome, esq=e, dir=d, canteiro=float(globais["canteiro"]), abaulamento=float(globais["abaulamento"]), velocidade=float(globais["velocidade"]))


def aplicar_modelo(valores, tipo, nome):
    """Preenche 'valores' (dict) com um modelo SUDECAP. tipo: 'meio_fio' ou 'sarjeta'. Devolve a copia alterada."""
    from model import via_param as V
    tab = V.PRESETS_MEIO_FIO if tipo == "meio_fio" else V.PRESETS_SARJETA
    p = tab.get(str(nome).upper())
    if p is None:
        return dict(valores)
    out = dict(valores)
    out.update({k: float(v) for k, v in p.items()})
    return out


def modelos_texto():
    from model import via_param as V
    L = ["MODELOS DE MEIO-FIO (SUDECAP/PBH)"]
    for n, p in sorted(V.PRESETS_MEIO_FIO.items()):
        L.append("  %-10s topo %.3f m | base %.3f m | total %.2f m | altura exposta %.2f m" % (n, p["meio_fio_larg"], p["meio_fio_base"], p["meio_fio_total"], p["meio_fio_altura"]))
    L.append("")
    L.append("MODELOS DE SARJETA (SUDECAP/PBH)")
    for n, p in sorted(V.PRESETS_SARJETA.items()):
        L.append("  %-10s largura %.2f m | espessura %.2f m | inclinacao %.0f %%" % (n, p["sarjeta"], p["sarjeta_esp"], p["sarjeta_incl"]))
    L.append("")
    L.append("Os modelos so carregam valores de partida: depois de escolher, todos os campos podem ser alterados.")
    L.append("Largura das linhas de marcacao (m, minimo-maximo | fonte):")
    for k, (lo, hi, f) in sorted(V.MARCAS.items()):
        L.append("  %-6s %.2f-%.2f | %s" % (k, lo, hi, f))
    return L


def comando_gerar(o):
    """Monta o texto apos 'VIA ' para o subcomando GERAR (mesma sintaxe que o usuario digitaria)."""
    p = ["GERAR", "NOME=%s" % str(o["nome"]).strip().upper().replace(" ", "_"), "SECAO=%s" % o["secao"],
         "RAIO=%g" % o["raio"], "PASSO=%g" % o["passo"], "LBO=%g" % o["lbo"],
         "HATCH=%s" % ("ON" if o["hatch"] else "OFF"), "ALCAS=%s" % ("ON" if o["alcas"] else "OFF"),
         "PLACAS=%s" % ("ON" if o["placas"] else "OFF"), "TIPO=%s" % str(o["tipo"]).upper(), "PLACA_LARG=%g" % o["placa_larg"]]
    if o.get("afast") not in (None, ""):
        p.append("AFAST=%g" % float(o["afast"]))
    return " ".join(p)


def linhas_vias(model):
    from core import via_cmd as C
    vias, _ = C.estado(model)
    rows = []
    for n, d in sorted(vias.items()):
        vivos = len([i for i in d.get("ids", []) if i in model.entities])
        rows.append((n, d.get("secao", ""), "%g" % d.get("raio", 0.0), "%g" % d.get("passo", 10.0), str(len(d.get("eixo", []))), str(vivos)))
    return rows


def secoes_em_uso(model):
    from core import via_cmd as C
    vias, _ = C.estado(model)
    return sorted({d.get("secao") for d in vias.values()})


def resumo_secao(sec):
    from model import via_param as V
    return "%s - largura total %.2f m | D=%s E=%s | canteiro %.2f | abaulamento %.1f%% | %g km/h" % (
        sec.nome, V.largura_total(sec), sec.dir.faixas, sec.esq.faixas, sec.canteiro, sec.abaulamento, sec.velocidade)


def exportar_alcas_csv(model, path, nome=None):
    import csv
    from core import via_cmd as C
    vias, _ = C.estado(model)
    nomes = [nome.upper()] if nome else sorted(vias)
    linhas = [dict(a, via=n) for n in nomes for a in vias.get(n, {}).get("alcas_lista", [])]
    cols = ["via", "estaca", "x", "y", "az", "lado", "ref", "offset", "z", "uso", "descricao", "fonte"]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter=";", extrasaction="ignore")
        w.writeheader()
        w.writerows(linhas)
    return len(linhas)


def salvar_json(model, path):
    import json
    from core import via_cmd as C
    from model import via_param as V
    vias, secs = C.estado(model)
    dados = {"versao": 1, "secoes": {n: V.secao_para_dict(s) for n, s in secs.items()},
             "vias": {n: {k: v for k, v in d.items() if k not in ("ids", "alcas_lista")} for n, d in vias.items()}}
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(dados, fh, ensure_ascii=False, indent=1)
    return len(secs), len(vias)


def carregar_json(model, path):
    import json
    from core import via_cmd as C
    from model import via_param as V
    vias, secs = C.estado(model)
    with open(path, encoding="utf-8") as fh:
        d = json.load(fh)
    novas = {n: V.secao_de_dict(s) for n, s in d.get("secoes", {}).items()}
    novas_vias = {}
    for n, v in d.get("vias", {}).items():
        v = dict(v)
        v["eixo"] = [tuple(p) for p in v["eixo"]]
        v["ids"], v["alcas_lista"] = [], []
        novas_vias[n] = v
    secs.update(novas)
    vias.update(novas_vias)
    return len(novas), len(novas_vias)


# ------------------------------------------------------------------ Qt
def abrir(win):
    d = getattr(win, "_vc_via_dialog", None)
    if d is not None:
        try:
            d.show()
            d.raise_()
            d.activateWindow()
            d.refresh_all()
            return d
        except RuntimeError:
            pass
    d = _construir(win)
    win._vc_via_dialog = d
    d.show()
    return d


def _construir(win):
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QDoubleSpinBox, QFileDialog, QFormLayout, QHBoxLayout, QInputDialog, QLabel, QLineEdit,
                                   QFrame, QListWidget, QMessageBox, QPushButton, QScrollArea, QSplitter, QTabWidget, QTableWidget, QTableWidgetItem, QTextEdit, QVBoxLayout, QWidget)
    from core import via_cmd as C
    from model import via_param as V

    class ViaDialog(QDialog):
        def __init__(self):
            super().__init__(win)
            self.setWindowTitle("VitaCAD - Vias e sinalizacao")
            self.setMinimumSize(560, 360)
            self._ajustar_tamanho()
            self.setModal(False)
            self.loading = False
            root = QVBoxLayout(self)
            self.tabs = QTabWidget()
            root.addWidget(self.tabs, 4)
            self.tabs.addTab(self._aba_secoes(), "Secoes")
            self.tabs.addTab(self._aba_gerar(), "Gerar via")
            self.tabs.addTab(self._aba_sinalizacao(), "Sinalizacao")
            self.tabs.addTab(self._aba_normas(), "Normas e modelos")
            self.out = QTextEdit()
            self.out.setReadOnly(True)
            self.out.setMaximumHeight(110)
            root.addWidget(QLabel("Mensagens"))
            root.addWidget(self.out, 1)
            self.refresh_all()
            self.tabs.currentChanged.connect(lambda _i: self.refresh_all())

        # ---------------------------------------------------------- utilitarios
        def say(self, lines):
            for ln in lines:
                self.out.append(str(ln))
                try:
                    win.cli.log(str(ln))
                except Exception:
                    pass

        def secs(self):
            return C.estado(win.model)[1]

        def vias(self):
            return C.estado(win.model)[0]

        def run(self, rest):
            try:
                lines = C.executar(win, rest)
            except Exception:
                traceback.print_exc(file=sys.stderr)
                lines = ["VIA %s: erro inesperado (veja o console)." % rest.split()[0] if rest.split() else "VIA: erro inesperado."]
            self.say(lines)
            return lines

        def refresh_all(self):
            self.refresh_secoes()
            self.refresh_gerar()

        def _spin(self, lo, hi, step, dec, tip):
            s = QDoubleSpinBox()
            s.setRange(lo, hi)
            s.setSingleStep(step)
            s.setDecimals(dec)
            s.setToolTip(tip)
            s.setKeyboardTracking(False)
            return s

        def _scroll(self, widget):
            sa = QScrollArea()
            sa.setWidgetResizable(True)
            sa.setFrameShape(QFrame.Shape.NoFrame)
            sa.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
            sa.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
            sa.setWidget(widget)
            return sa

        def _ajustar_tamanho(self):
            try:
                from PySide6.QtGui import QGuiApplication
                scr = None
                try:
                    scr = win.screen()
                except Exception:
                    scr = None
                scr = scr or QGuiApplication.primaryScreen()
                av = scr.availableGeometry()
                w = max(560, min(980, av.width() - 40))
                h = max(360, min(720, av.height() - 90))
                self.resize(w, h)
                self.move(av.left() + max(0, (av.width() - w) // 2), av.top() + max(0, (av.height() - h) // 2 - 20))
            except Exception:
                self.resize(900, 600)

        # ---------------------------------------------------------- aba secoes
        def _aba_secoes(self):
            w = QWidget()
            lay = QHBoxLayout(w)
            esq = QVBoxLayout()
            esq.addWidget(QLabel("Secoes cadastradas"))
            self.lista = QListWidget()
            self.lista.currentRowChanged.connect(self._carregar_selecionada)
            esq.addWidget(self.lista, 1)
            for txt, fn in (("Duplicar com novo nome...", self.duplicar), ("Excluir secao", self.excluir), ("Validar secao", self.validar)):
                b = QPushButton(txt)
                b.clicked.connect(lambda _=False, f=fn: f())
                esq.addWidget(b)
            lay.addLayout(esq, 1)
            corpo = QWidget()
            dir_ = QVBoxLayout(corpo)
            dir_.setContentsMargins(0, 0, 6, 0)
            form = QFormLayout()
            self.nome = QLineEdit()
            self.nome.setToolTip("Nome da secao. Se ja existir, Aplicar substitui; se for novo, cria.")
            form.addRow("Nome", self.nome)
            self.glob = {}
            for attr, rot, lo, hi, st, dec, tip in GLOBAIS:
                sp = self._spin(lo, hi, st, dec, tip)
                self.glob[attr] = sp
                form.addRow(rot, sp)
            self.espelhar = QCheckBox("Lado esquerdo igual ao direito (espelhar)")
            self.espelhar.setChecked(True)
            form.addRow(self.espelhar)
            dir_.addLayout(form)
            self.lados = {}
            lt = QTabWidget()
            for chave, titulo in (("dir", "Lado direito"), ("esq", "Lado esquerdo")):
                self.lados[chave] = self._form_lado()
                lt.addTab(self.lados[chave]["widget"], titulo)
            dir_.addWidget(lt, 1)
            self.info = QLabel("")
            self.info.setWordWrap(True)
            dir_.addWidget(self.info)
            coluna = QVBoxLayout()
            coluna.addWidget(self._scroll(corpo), 1)
            bt = QHBoxLayout()
            ba = QPushButton("Aplicar / salvar secao")
            ba.setObjectName("accent")
            ba.clicked.connect(lambda _=False: self.aplicar())
            bt.addWidget(ba)
            bt.addStretch(1)
            coluna.addLayout(bt)
            lay.addLayout(coluna, 3)
            return w

        def _form_lado(self):
            w = QWidget()
            f = QFormLayout(w)
            campos = {}
            mod = QComboBox()
            mod.addItem("(personalizado)")
            mod.addItems(sorted(V.PRESETS_MEIO_FIO))
            mod.setToolTip("Modelo SUDECAP/PBH de meio-fio: carrega valores de partida; todos podem ser editados depois.")
            sar = QComboBox()
            sar.addItem("(personalizado)")
            sar.addItems(sorted(V.PRESETS_SARJETA))
            sar.setToolTip("Modelo SUDECAP/PBH de sarjeta: carrega valores de partida; todos podem ser editados depois.")
            f.addRow("Modelo de meio-fio", mod)
            f.addRow("Modelo de sarjeta", sar)
            for attr, rot, tipo, lo, hi, st, dec, tip in CAMPOS:
                if tipo == "lista":
                    e = QLineEdit()
                    e.setToolTip(tip)
                    campos[attr] = e
                else:
                    campos[attr] = self._spin(lo, hi, st, dec, tip)
                f.addRow(rot, campos[attr])
            d = {"widget": w, "campos": campos, "mf": mod, "sj": sar}
            mod.currentTextChanged.connect(lambda t, dd=d: self._modelo(dd, "meio_fio", t))
            sar.currentTextChanged.connect(lambda t, dd=d: self._modelo(dd, "sarjeta", t))
            return d

        def _modelo(self, d, tipo, nome):
            if self.loading or nome.startswith("("):
                return
            novo = aplicar_modelo(self._ler_lado(d, so_numeros=True), tipo, nome)
            self._por_lado(d, novo)

        def _ler_lado(self, d, so_numeros=False):
            v = {}
            for c in CAMPOS:
                w = d["campos"][c[0]]
                if c[2] == "lista":
                    v[c[0]] = w.text() if not so_numeros else w.text()
                else:
                    v[c[0]] = w.value()
            return v

        def _por_lado(self, d, vals):
            self.loading = True
            try:
                for c in CAMPOS:
                    w = d["campos"][c[0]]
                    if c[2] == "lista":
                        w.setText(str(vals[c[0]]))
                    else:
                        w.setValue(float(vals[c[0]]))
            finally:
                self.loading = False

        def refresh_secoes(self):
            atual = self.nome.text().strip().upper() if hasattr(self, "nome") else ""
            self.loading = True
            try:
                self.lista.clear()
                nomes = sorted(self.secs())
                for n in nomes:
                    self.lista.addItem("%s  (%.2f m)" % (n, V.largura_total(self.secs()[n])))
                self._nomes = nomes
            finally:
                self.loading = False
            if atual in self._nomes:
                self.lista.setCurrentRow(self._nomes.index(atual))
            elif self._nomes and not atual:
                self.lista.setCurrentRow(0)

        def _carregar_selecionada(self, row):
            if self.loading or row < 0 or row >= len(self._nomes):
                return
            sec = self.secs()[self._nomes[row]]
            self.loading = True
            try:
                self.nome.setText(sec.nome)
                for attr, *_r in GLOBAIS:
                    self.glob[attr].setValue(float(getattr(sec, attr)))
                self._por_lado(self.lados["dir"], valores_do_lado(sec.dir))
                self._por_lado(self.lados["esq"], valores_do_lado(sec.esq))
                self.espelhar.setChecked(valores_do_lado(sec.dir) == valores_do_lado(sec.esq))
                for k in ("dir", "esq"):
                    self.lados[k]["mf"].setCurrentIndex(0)
                    self.lados[k]["sj"].setCurrentIndex(0)
            finally:
                self.loading = False
            self.info.setText(resumo_secao(sec))

        def _secao_atual(self):
            nome = self.nome.text()
            base = self.secs().get(nome.strip().upper().replace(" ", "_")) or next(iter(self.secs().values()))
            return secao_do_formulario(nome, {k: w.value() for k, w in self.glob.items()}, self._ler_lado(self.lados["dir"]), self._ler_lado(self.lados["esq"]),
                                       self.espelhar.isChecked(), base)

        def aplicar(self):
            try:
                sec = self._secao_atual()
            except ValueError as exc:
                QMessageBox.warning(self, "Secao invalida", str(exc))
                return None
            existe = sec.nome in self.secs()
            self.secs()[sec.nome] = sec
            self.say(["Secao %s %s: largura total %.2f m." % (sec.nome, "atualizada" if existe else "criada", V.largura_total(sec))])
            self.say(["%s: %s" % x for x in V.validar(sec)] or ["Secao %s: nenhum achado contra as faixas conhecidas (MBST Vol. I/IV, NBR 9050)." % sec.nome])
            if existe and sec.nome in secoes_em_uso(win.model):
                self.say(["AVISO: ha vias desenhadas com a secao %s; elas so mudam depois de VIA APAGAR e VIA REGERAR (botao Regerar na aba Gerar via)." % sec.nome])
            self.nome.setText(sec.nome)
            self.refresh_secoes()
            self.refresh_gerar()
            return sec

        def duplicar(self):
            nome, ok = QInputDialog.getText(self, "Duplicar secao", "Nome da nova secao:", text=self.nome.text().strip() + "_COPIA")
            if ok and nome.strip():
                self.nome.setText(nome.strip())
                self.aplicar()

        def excluir(self):
            n = self.nome.text().strip().upper()
            if n not in self.secs():
                return
            if n in secoes_em_uso(win.model):
                QMessageBox.warning(self, "Secao em uso", "Ha vias definidas com a secao %s. Apague as vias (VIA APAGAR) antes." % n)
                return
            if len(self.secs()) <= 1:
                QMessageBox.warning(self, "Excluir", "Mantenha ao menos uma secao.")
                return
            if QMessageBox.question(self, "Excluir secao", "Excluir a secao %s?" % n) == QMessageBox.StandardButton.Yes:
                del self.secs()[n]
                self.say(["Secao %s excluida." % n])
                self.nome.setText("")
                self.refresh_all()

        def validar(self):
            try:
                sec = self._secao_atual()
            except ValueError as exc:
                QMessageBox.warning(self, "Secao invalida", str(exc))
                return
            ach = V.validar(sec)
            self.info.setText(resumo_secao(sec) + "\n" + ("\n".join("%s: %s" % x for x in ach) if ach else "Nenhum achado contra as faixas conhecidas (MBST Vol. I/IV, NBR 9050)."))

        # ---------------------------------------------------------- aba gerar
        def _aba_gerar(self):
            w = QWidget()
            lay = QVBoxLayout(w)
            form = QFormLayout()
            self.g_secao = QComboBox()
            self.g_nome = QLineEdit()
            self.g_nome.setToolTip("Nome da via (vazio = VIA<n>).")
            self.g_raio = self._spin(0.0, 5000.0, 5.0, 1, "Raio de concordancia nas curvas do eixo (0 = sem arredondar).")
            self.g_passo = self._spin(1.0, 500.0, 5.0, 1, "Distancia entre as estacas das alcas de sinalizacao (cada alca vira uma polilinha: passo maior = menos entidades).")
            self.g_passo.setValue(10.0)
            self.g_lbo = self._spin(0.0, 1.0, 0.01, 2, "Recuo da linha de bordo (LBO) em relacao ao limite da pista (0,10 a 0,20 m).")
            self.g_lbo.setValue(0.15)
            self.g_tipo = QComboBox()
            self.g_tipo.addItems(["URBANA", "RURAL"])
            self.g_placa = self._spin(0.0, 5.0, 0.05, 2, "Largura da placa, para conferir a faixa livre do passeio.")
            self.g_placa.setValue(0.50)
            self.g_afast_auto = QCheckBox("Afastamento da placa automatico (norma)")
            self.g_afast_auto.setChecked(True)
            self.g_afast = self._spin(0.0, 10.0, 0.05, 2, "Afastamento lateral minimo da placa (m).")
            self.g_afast.setValue(0.30)
            self.g_afast.setEnabled(False)
            self.g_afast_auto.toggled.connect(lambda on: self.g_afast.setEnabled(not on))
            self.g_hatch = QCheckBox("Hachura (pavimento, passeio, sarjeta e meio-fio)")
            self.g_hatch.setChecked(True)
            self.g_alcas = QCheckBox("Alcas de sinalizacao horizontal")
            self.g_alcas.setChecked(True)
            self.g_placas = QCheckBox("Alcas de placas")
            self.g_placas.setChecked(True)
            for rot, wd in (("Secao", self.g_secao), ("Nome da via", self.g_nome), ("Raio das curvas (m)", self.g_raio), ("Passo das alcas (m)", self.g_passo),
                            ("LBO - recuo (m)", self.g_lbo), ("Tipo de via", self.g_tipo), ("Largura da placa (m)", self.g_placa)):
                form.addRow(rot, wd)
            form.addRow(self.g_afast_auto)
            form.addRow("Afastamento da placa (m)", self.g_afast)
            form.addRow(self.g_hatch)
            form.addRow(self.g_alcas)
            form.addRow(self.g_placas)
            lay.addLayout(form)
            self.g_eixo = QLabel("")
            lay.addWidget(self.g_eixo)
            bt = QHBoxLayout()
            b1 = QPushButton("Gerar via no eixo selecionado")
            b1.setObjectName("accent")
            b1.clicked.connect(lambda _=False: self.gerar())
            b2 = QPushButton("Atualizar")
            b2.clicked.connect(lambda _=False: self.refresh_gerar())
            bt.addWidget(b1)
            bt.addWidget(b2)
            bt.addStretch(1)
            lay.addLayout(bt)
            lay.addWidget(QLabel("Vias definidas"))
            self.tab = QTableWidget(0, 6)
            self.tab.setHorizontalHeaderLabels(["Via", "Secao", "Raio", "Passo", "Pontos do eixo", "Entidades"])
            self.tab.setMinimumHeight(110)
            lay.addWidget(self.tab, 1)
            bt2 = QHBoxLayout()
            for txt, fn in (("Regerar com os parametros acima", self.regerar), ("Apagar desenho da via", self.apagar), ("Exportar alcas (CSV)...", self.exportar_alcas)):
                b = QPushButton(txt)
                b.clicked.connect(lambda _=False, f=fn: f())
                bt2.addWidget(b)
            bt2.addStretch(1)
            lay.addLayout(bt2)
            return self._scroll(w)

        def refresh_gerar(self):
            atual = self.g_secao.currentText()
            self.g_secao.clear()
            self.g_secao.addItems(sorted(self.secs()))
            if atual:
                i = self.g_secao.findText(atual)
                if i >= 0:
                    self.g_secao.setCurrentIndex(i)
            eid, pts = C._eixo_selecionado(win)
            self.g_eixo.setText("Eixo selecionado: %s" % ("sim (%d pontos)" % len(pts) if pts else "nao - selecione uma polilinha ou linha no desenho (a janela pode ficar aberta)."))
            rows = linhas_vias(win.model)
            self.tab.setRowCount(len(rows))
            for r, row in enumerate(rows):
                for c, txt in enumerate(row):
                    self.tab.setItem(r, c, QTableWidgetItem(txt))

        def _opcoes(self):
            o = {"nome": self.g_nome.text() or "", "secao": self.g_secao.currentText(), "raio": self.g_raio.value(), "passo": self.g_passo.value(),
                 "lbo": self.g_lbo.value(), "hatch": self.g_hatch.isChecked(), "alcas": self.g_alcas.isChecked(), "placas": self.g_placas.isChecked(),
                 "tipo": self.g_tipo.currentText(), "placa_larg": self.g_placa.value(), "afast": None if self.g_afast_auto.isChecked() else self.g_afast.value()}
            # Opcoes de sinalizacao (aba Sinalizacao)
            if hasattr(self, "s_eixo"):
                o["eixo"] = self.s_eixo.currentText()
                o["lms"] = self.s_lms.currentText()
                o["lbo"] = self.s_lbo.isChecked()
                o["lfo4"] = self.s_lfo4.isChecked()
                o["lco"] = self.s_lco.isChecked()
                o["mfr"] = self.s_mfr.isChecked()
                o["mfr_tipo"] = self.s_mfr_tipo.currentText()
                o["mfe"] = self.s_mfe.isChecked()
                o["mfe_tipo"] = self.s_mfe_tipo.currentText()
                o["mfp"] = self.s_mfp.isChecked()
                o["mci"] = self.s_mci.isChecked()
                o["lre"] = self.s_lre.isChecked()
                o["ldp"] = self.s_ldp.isChecked()
                o["ftp"] = self.s_ftp.currentText()
                o["lrv"] = self.s_lrv.isChecked()
                o["mcc"] = self.s_mcc.isChecked()
                o["mac"] = self.s_mac.isChecked()
                o["mae"] = self.s_mae.isChecked()
                o["mcf"] = self.s_mcf.isChecked()
                o["lca"] = self.s_lca.isChecked()
                o["zpa"] = self.s_zpa.isChecked()
                o["lpp"] = self.s_lpp.isChecked()
                o["mve"] = self.s_mve.isChecked()
                o["mer"] = self.s_mer.isChecked()
                o["setas"] = self.s_setas.currentText()
                o["setas_tipo"] = self.s_setas_tipo.currentText()
                cad = self.s_cad.text().strip()
                if cad:
                    o["cad"] = cad
                o["cadlivre"] = self.s_cadlivre.isChecked()
                o["ajustar"] = self.s_ajustar.isChecked()
            return o

        def gerar(self):
            o = self._opcoes()
            if not o["secao"]:
                QMessageBox.warning(self, "Gerar via", "Cadastre ou escolha uma secao.")
                return
            if not o["nome"].strip():
                o["nome"] = "VIA%d" % (len(self.vias()) + 1)
            self.run(comando_gerar(o))
            self.refresh_gerar()

        def _via_selecionada(self):
            r = self.tab.currentRow()
            it = self.tab.item(r, 0) if r >= 0 else None
            return it.text() if it else None

        def regerar(self):
            n = self._via_selecionada()
            if not n:
                QMessageBox.information(self, "Regerar", "Selecione uma via na tabela.")
                return
            o = self._opcoes()
            self.run("APAGAR %s" % n)
            extra = " ".join(["SECAO=%s" % o["secao"], "RAIO=%g" % o["raio"], "PASSO=%g" % o["passo"], "LBO=%g" % o["lbo"], "PLACA_LARG=%g" % o["placa_larg"]]
                             + (["AFAST=%g" % o["afast"]] if o["afast"] is not None else []))
            d = self.vias().get(n)
            if d is not None:
                d["hatch"], d["alcas"], d["placas"], d["tipo"] = o["hatch"], o["alcas"], o["placas"], o["tipo"].lower()
            self.run("REGERAR %s %s" % (n, extra))
            # Reaplicar sinalizacao se houver configuracao salva
            d = self.vias().get(n)
            if d and d.get("sinal"):
                self.run("VIA SINAL %s %s" % (n, " ".join("%s=%s" % (k.upper(), v) for k, v in d["sinal"].items() if v not in (False, "OFF", None))))
            self.refresh_gerar()

        def apagar(self):
            n = self._via_selecionada()
            if n:
                self.run("APAGAR %s" % n)
                self.refresh_gerar()

        def exportar_alcas(self):
            n = self._via_selecionada()
            path, _f = QFileDialog.getSaveFileName(self, "Exportar alcas", "alcas.csv", "CSV (*.csv)")
            if path:
                try:
                    k = exportar_alcas_csv(win.model, path, n)
                    self.say(["VIA ALCAS: %d alcas gravadas em %s" % (k, path)])
                except OSError as exc:
                    self.say(["VIA ALCAS: falha ao gravar (%s)" % exc])

        def aplicar_sinalizacao(self):
            """Aplica a configuracao da aba Sinalizacao na via selecionada."""
            n = self._via_selecionada()
            if not n:
                QMessageBox.information(self, "Sinalizacao", "Selecione uma via na tabela.")
                return
            o = self._opcoes()
            # Monta o comando VIA SINAL com as opcoes da aba
            partes = []
            for k, v in o.items():
                if k in ("nome", "secao", "raio", "passo", "lbo", "hatch", "alcas", "placas", "tipo", "placa_larg", "afast"):
                    continue
                if v is True:
                    partes.append("%s=ON" % k.upper())
                elif v is False:
                    partes.append("%s=OFF" % k.upper())
                elif v and v != "OFF":
                    partes.append("%s=%s" % (k.upper(), v))
            if partes:
                self.run("VIA SINAL %s %s" % (n, " ".join(partes)))
            else:
                QMessageBox.information(self, "Sinalizacao", "Nenhuma opcao de sinalizacao selecionada.")

        # ---------------------------------------------------------- aba sinalizacao
        def _aba_sinalizacao(self):
            w = QWidget()
            lay = QVBoxLayout(w)
            scroll = self._scroll(w)
            form = QFormLayout()
            
            # Longitudinais - Eixo
            self.s_eixo = QComboBox()
            self.s_eixo.addItems(["LFO-1", "LFO-2", "LFO-3", "LFO-4", "LCO", "MFR", "NENHUMA"])
            self.s_eixo.setCurrentText("LFO-1")
            form.addRow("Eixo (LFO/LCO/MFR)", self.s_eixo)
            
            self.s_mfr_tipo = QComboBox()
            self.s_mfr_tipo.addItems(["URBANA", "TRANSITO_RAPIDO", "RODOVIA"])
            self.s_mfr_tipo.setEnabled(False)
            self.s_eixo.currentTextChanged.connect(lambda t: self.s_mfr_tipo.setEnabled(t == "MFR"))
            form.addRow("  MFR tipo", self.s_mfr_tipo)
            
            # Longitudinais - LMS
            self.s_lms = QComboBox()
            self.s_lms.addItems(["LMS-1", "LMS-2", "NENHUMA"])
            self.s_lms.setCurrentText("LMS-2")
            form.addRow("Divisoria de faixa (LMS)", self.s_lms)
            
            # LBO
            self.s_lbo = QCheckBox("Linha de bordo (LBO)")
            self.s_lbo.setChecked(True)
            form.addRow(self.s_lbo)
            
            # Longitudinais adicionais
            self.s_lfo4 = QCheckBox("LFO-4 (continua/seccionada)")
            form.addRow(self.s_lfo4)
            self.s_lco = QCheckBox("LCO (linha de continuidade)")
            form.addRow(self.s_lco)
            self.s_mfr = QCheckBox("MFR (faixa reversivel)")
            self.s_mfr.toggled.connect(self.s_mfr_tipo.setEnabled)
            form.addRow(self.s_mfr)
            self.s_mfe = QCheckBox("MFE (faixa exclusiva)")
            form.addRow(self.s_mfe)
            self.s_mfe_tipo = QComboBox()
            self.s_mfe_tipo.addItems(["FLUXO", "CONTRAFLUXO"])
            self.s_mfe_tipo.setEnabled(False)
            self.s_mfe.toggled.connect(self.s_mfe_tipo.setEnabled)
            form.addRow("  MFE tipo", self.s_mfe_tipo)
            self.s_mfp = QCheckBox("MFP (faixa preferencial)")
            form.addRow(self.s_mfp)
            self.s_mci = QCheckBox("MCI (ciclofaixa)")
            form.addRow(self.s_mci)
            
            # Transversais
            lay.addWidget(QLabel("--- Marcas Transversais ---"))
            self.s_lre = QCheckBox("LRE (linha de retencao)")
            form.addRow(self.s_lre)
            self.s_ldp = QCheckBox("LDP (linha de parada)")
            form.addRow(self.s_ldp)
            self.s_ftp = QComboBox()
            self.s_ftp.addItems(["OFF", "FTP-1", "FTP-2"])
            form.addRow("FTP (faixa travessia)", self.s_ftp)
            self.s_lrv = QCheckBox("LRV (linhas reducao velocidade)")
            form.addRow(self.s_lrv)
            self.s_mcc = QCheckBox("MCC (passagem nivel)")
            form.addRow(self.s_mcc)
            self.s_mac = QCheckBox("MAC (parada obrigatoria)")
            form.addRow(self.s_mac)
            self.s_mae = QCheckBox("MAE (escola)")
            form.addRow(self.s_mae)
            self.s_mcf = QCheckBox("MCF (ferrovia)")
            form.addRow(self.s_mcf)
            
            # Canalizacao
            lay.addWidget(QLabel("--- Canalizacao ---"))
            self.s_lca = QCheckBox("LCA (linha de canalizacao)")
            form.addRow(self.s_lca)
            self.s_zpa = QCheckBox("ZPA (zebrado)")
            form.addRow(self.s_zpa)
            
            # Estacionamento
            lay.addWidget(QLabel("--- Estacionamento ---"))
            self.s_lpp = QCheckBox("LPP (limite estacionamento)")
            form.addRow(self.s_lpp)
            self.s_mve = QCheckBox("MVE (marcas de vaga)")
            form.addRow(self.s_mve)
            self.s_mer = QCheckBox("MER (marcas de recuo)")
            form.addRow(self.s_mer)
            
            # Setas
            lay.addWidget(QLabel("--- Setas ---"))
            self.s_setas = QComboBox()
            self.s_setas.addItems(["OFF", "PEM", "MOF", "IMC"])
            form.addRow("Setas (PEM/MOF/IMC)", self.s_setas)
            self.s_setas_tipo = QComboBox()
            self.s_setas_tipo.addItems(["URBANA", "RURAL"])
            self.s_setas_tipo.setEnabled(False)
            self.s_setas.currentTextChanged.connect(lambda t: self.s_setas_tipo.setEnabled(t != "OFF"))
            form.addRow("  Tipo via", self.s_setas_tipo)
            
            # Cadencia
            lay.addWidget(QLabel("--- Cadencia ---"))
            self.s_cad = QLineEdit()
            self.s_cad.setPlaceholderText("ex.: 3/9 (traco/espaco em metros)")
            self.s_cad.setToolTip("Valores do MBST Vol. IV. Deixe vazio para padrao da velocidade.")
            form.addRow("CAD (traco/espaco)", self.s_cad)
            self.s_cadlivre = QCheckBox("CADLIVRE=ON (estudo de engenharia)")
            form.addRow(self.s_cadlivre)
            self.s_ajustar = QCheckBox("AJUSTAR=ON (reparte espaco)")
            form.addRow(self.s_ajustar)
            
            lay.addLayout(form)
            bt = QHBoxLayout()
            b = QPushButton("Aplicar sinalizacao na via selecionada")
            b.setObjectName("accent")
            b.clicked.connect(lambda _=False: self.aplicar_sinalizacao())
            bt.addWidget(b)
            bt.addStretch(1)
            lay.addLayout(bt)
            return scroll
        
        # ---------------------------------------------------------- aba normas
        def _aba_normas(self):
            w = QWidget()
            lay = QVBoxLayout(w)
            self.txt = QTextEdit()
            self.txt.setReadOnly(True)
            lay.addWidget(self.txt, 1)
            bt = QHBoxLayout()
            for txt, fn in (("Atualizar", self.fill_normas), ("Salvar secoes e vias...", self.salvar), ("Carregar secoes e vias...", self.carregar)):
                b = QPushButton(txt)
                b.clicked.connect(lambda _=False, f=fn: f())
                bt.addWidget(b)
            bt.addStretch(1)
            lay.addLayout(bt)
            self.fill_normas()
            return w

        def fill_normas(self):
            linhas = list(modelos_texto()) + ["", "NORMAS E PREMISSAS"] + list(C.executar(win, "NORMAS")) + ["", "COMANDOS (equivalentes a esta janela)"] + list(C.HELP)
            self.txt.setPlainText("\n".join(linhas))

        def salvar(self):
            path, _f = QFileDialog.getSaveFileName(self, "Salvar secoes e vias", "vias.json", "JSON (*.json)")
            if path:
                try:
                    ns, nv = salvar_json(win.model, path)
                    self.say(["VIA: %d secao(oes) e %d via(s) salvas em %s" % (ns, nv, path)])
                except OSError as exc:
                    self.say(["VIA SALVAR: falha (%s)" % exc])

        def carregar(self):
            path, _f = QFileDialog.getOpenFileName(self, "Carregar secoes e vias", "", "JSON (*.json)")
            if path:
                try:
                    ns, nv = carregar_json(win.model, path)
                    self.say(["VIA: %d secao(oes) e %d via(s) carregadas; use REGERAR (aba Gerar via) para desenhar." % (ns, nv)])
                except (OSError, ValueError, KeyError, TypeError) as exc:
                    self.say(["VIA CARREGAR: arquivo invalido (%s)" % exc])
                self.refresh_all()

    return ViaDialog()


# ------------------------------------------------------------------ instalacao
def _menu_acao(win):
    try:
        mb = win.menuBar()
        from core.command_sync import norm
    except Exception:
        return False
    for a in mb.actions():
        m = a.menu()
        if m is not None and norm(a.text()) == "topografia":
            sub = next((x.menu() for x in m.actions() if x.menu() is not None and norm(x.text()) == "vias e trafego"), None)
            if sub is None:
                sub = m.addMenu("Vias e trafego")
            if not any(x.text() == "Gerador de vias (janela)..." for x in sub.actions()):
                act = sub.addAction("Gerador de vias (janela)...")
                act.triggered.connect(lambda checked=False: abrir(win))
            return True
    return False


def install(win):
    try:
        cm = win.commands
        if getattr(cm, "_vc_via_dialog_installed", False):
            return
        cm._vc_via_dialog_installed = True
        prev = cm.start

        def start(token, _p=prev):
            t = " ".join((token or "").strip().upper().split())
            if t in ("VIA", "VIA JANELA", "VIAJANELA", "VIA UI"):
                cm.cancel(silent=True)
                try:
                    abrir(win)
                except Exception:
                    traceback.print_exc(file=sys.stderr)
                    win.cli.log("VIA: erro ao abrir a janela (veja o console). Use VIA AJUDA para a lista de subcomandos.")
                return
            if t in ("VIA AJUDA", "VIA HELP", "VIA ?"):
                cm.cancel(silent=True)
                from core import via_cmd as C
                for ln in C.HELP:
                    win.cli.log(ln)
                return
            _p(token)
        cm.start = start
        try:
            from core import help as H
            H.ALL_HELP["VIA"] = ("VIA - Gerador de vias. Sem argumentos ou VIA JANELA abre a janela Vias e sinalizacao (secoes, modelos de meio-fio e sarjeta, geracao, vias). "
                                 "VIA AJUDA lista os subcomandos: SECOES, SECAO, NORMAS, VALIDAR, GERAR, REGERAR, APAGAR, LISTA, ALCAS, SALVAR, CARREGAR, DIAG.")
        except Exception:
            pass
        _menu_acao(win)
        win.cli.log("VIA: digite VIA (ou use Topografia > Vias e trafego) para abrir a janela Vias e sinalizacao. VIA AJUDA lista os subcomandos.")
    except Exception as exc:
        try:
            sys.stderr.write(traceback.format_exc())
        except BaseException:
            pass
        print("VitaCAD: janela de vias indisponivel:", exc)
