"""VitaCAD - via_quant_ui (Bloco IV-E): janela "Quantitativos e orcamento das vias" e comando VIAQUANT.

Abre com VIAQUANT (aliases QUANTVIA, ORCVIA), VIA QUANT ou Topografia > Vias e trafego. Tres abas:
 - Quantitativos: totais por item e detalhe por via/lado, a partir das vias definidas (model/via_quant.py). Exporta CSV.
 - Precos: importa a SUA tabela (CSV com codigo, descricao, unidade e preco; data-base e UF informadas por voce).
 - Orcamento: vincule cada item a um codigo da tabela (celula Codigo; Fator converte unidades), defina o BDI e exporte o CSV.
Nenhum preco vem embutido. VIAQUANT TEXTO imprime os totais na linha de comando.
"""
import sys
import traceback

from model import orcamento as O
from model import via_quant as Q


def linhas_texto(model):
    rows, avisos = Q.quantificar_modelo(model)
    return Q.texto_totais(rows) + ["AVISO: " + a for a in avisos]


def _fmt(x, casas=3):
    return ("{:,.%df}" % casas).format(x).replace(",", "X").replace(".", ",").replace("X", ".")


def abrir(win):
    d = getattr(win, "_vc_quant_dialog", None)
    if d is not None:
        try:
            d.show()
            d.raise_()
            d.activateWindow()
            d.atualizar()
            return d
        except RuntimeError:
            pass
    d = _construir(win)
    win._vc_quant_dialog = d
    d.show()
    return d


def _construir(win):
    from PySide6.QtCore import Qt, QTimer
    from PySide6.QtWidgets import (QDialog, QDoubleSpinBox, QFileDialog, QHBoxLayout, QLabel, QLineEdit, QMessageBox, QPushButton, QTableWidget,
                                   QTableWidgetItem, QTabWidget, QTextEdit, QVBoxLayout, QWidget)

    class Dlg(QDialog):
        def __init__(self):
            super().__init__(win)
            self.setWindowTitle("VitaCAD - Quantitativos e orcamento das vias")
            self.setModal(False)
            self.setMinimumSize(640, 400)
            self._ajustar()
            self.rows, self.avisos, self.orc, self.loading = [], [], None, False
            lay = QVBoxLayout(self)
            self.tabs = QTabWidget()
            lay.addWidget(self.tabs, 1)
            self.tabs.addTab(self._aba_quant(), "Quantitativos")
            self.tabs.addTab(self._aba_precos(), "Precos")
            self.tabs.addTab(self._aba_orc(), "Orcamento")
            self.msg = QTextEdit()
            self.msg.setReadOnly(True)
            self.msg.setMaximumHeight(100)
            lay.addWidget(self.msg)
            self.atualizar()
            self.tabs.currentChanged.connect(lambda _i: self.atualizar())

        def _ajustar(self):
            try:
                from PySide6.QtGui import QGuiApplication
                try:
                    scr = win.screen()
                except Exception:
                    scr = None
                av = (scr or QGuiApplication.primaryScreen()).availableGeometry()
                w, h = max(640, min(1040, av.width() - 40)), max(400, min(740, av.height() - 90))
                self.resize(w, h)
                self.move(av.left() + max(0, (av.width() - w) // 2), av.top() + max(0, (av.height() - h) // 2 - 20))
            except Exception:
                self.resize(900, 600)

        def say(self, linhas):
            for ln in linhas:
                self.msg.append(str(ln))
                try:
                    win.cli.log(str(ln))
                except Exception:
                    pass

        def estado(self):
            return O.obter_estado(win.model)

        def _tabela(self, cols):
            t = QTableWidget(0, len(cols))
            t.setHorizontalHeaderLabels(cols)
            t.setMinimumHeight(90)
            return t

        def _ro(self, txt, direita=False):
            it = QTableWidgetItem(txt)
            it.setFlags(it.flags() & ~Qt.ItemFlag.ItemIsEditable)
            if direita:
                it.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            return it

        def _botoes(self, lay, itens):
            h = QHBoxLayout()
            for txt, fn in itens:
                b = QPushButton(txt)
                b.clicked.connect(lambda _=False, f=fn: f())
                h.addWidget(b)
            h.addStretch(1)
            lay.addLayout(h)

        # ---- quantitativos
        def _aba_quant(self):
            w = QWidget()
            lay = QVBoxLayout(w)
            lay.addWidget(QLabel("Totais por item (todas as vias e lados)"))
            self.t_tot = self._tabela(["Item", "Descricao", "Unid.", "Quantidade"])
            lay.addWidget(self.t_tot, 1)
            lay.addWidget(QLabel("Detalhe por via e lado"))
            self.t_det = self._tabela(["Via", "Lado", "Item", "Unid.", "Quantidade", "Observacao"])
            lay.addWidget(self.t_det, 2)
            self._botoes(lay, (("Atualizar", self.atualizar), ("Exportar quantitativos (CSV)...", self.exportar_quant)))
            return w

        def atualizar(self):
            if self.loading:
                return
            self.rows, self.avisos = Q.quantificar_modelo(win.model)
            tot = Q.totais(self.rows)
            self.t_tot.setRowCount(len(tot))
            for r, (k, q) in enumerate(tot.items()):
                for c, v in enumerate((k, Q.CHAVES[k][0], Q.CHAVES[k][1], _fmt(q))):
                    self.t_tot.setItem(r, c, self._ro(v, c == 3))
            self.t_det.setRowCount(len(self.rows))
            for r, x in enumerate(self.rows):
                for c, v in enumerate((x["via"], x["lado"] or "-", x["chave"], x["unidade"], _fmt(x["quantidade"]), x["nota"])):
                    self.t_det.setItem(r, c, self._ro(v, c == 4))
            self.atualizar_precos()
            self.recalcular()

        def exportar_quant(self):
            path, _f = QFileDialog.getSaveFileName(self, "Exportar quantitativos", "quantitativos_vias.csv", "CSV (*.csv)")
            if path:
                try:
                    self.say(["Quantitativos: %d linhas gravadas em %s" % (Q.escrever_csv(path, self.rows), path)])
                except OSError as exc:
                    self.say(["Quantitativos: falha ao gravar (%s)" % exc])

        # ---- precos
        def _aba_precos(self):
            w = QWidget()
            lay = QVBoxLayout(w)
            f = QHBoxLayout()
            self.e_base, self.e_uf, self.e_fonte = QLineEdit(), QLineEdit(), QLineEdit()
            self.e_base.setPlaceholderText("data-base (ex.: 10/2026)")
            self.e_uf.setPlaceholderText("UF")
            self.e_fonte.setPlaceholderText("fonte (ex.: SICRO, SINAPI, tabela propria)")
            self.e_uf.setMaximumWidth(60)
            for x in (self.e_base, self.e_uf, self.e_fonte):
                f.addWidget(x)
            lay.addLayout(f)
            self.l_precos = QLabel("")
            lay.addWidget(self.l_precos)
            self.e_busca = QLineEdit()
            self.e_busca.setPlaceholderText("filtrar por codigo ou descricao")
            self.e_busca.textChanged.connect(lambda _t: self.atualizar_precos())
            lay.addWidget(self.e_busca)
            self.t_pre = self._tabela(["Codigo", "Descricao", "Unid.", "Preco", "Data-base", "UF", "Fonte"])
            lay.addWidget(self.t_pre, 1)
            self._botoes(lay, (("Importar tabela de precos (CSV)...", self.importar), ("Limpar tabela", self.limpar_precos)))
            return w

        def importar(self):
            path, _f = QFileDialog.getOpenFileName(self, "Importar tabela de precos", "", "CSV (*.csv *.txt)")
            if not path:
                return
            try:
                itens, avisos = O.ler_tabela_csv(path, self.e_base.text().strip(), self.e_uf.text().strip().upper(), self.e_fonte.text().strip())
            except OSError as exc:
                self.say(["Precos: falha ao ler (%s)" % exc])
                return
            self.say(["Precos: %d itens lidos de %s" % (len(itens), path)] + ["AVISO: " + a for a in avisos[:15]] + (["... e mais %d avisos" % (len(avisos) - 15)] if len(avisos) > 15 else []))
            if itens:
                self.estado()["itens"] = itens
            self.atualizar_precos()
            self.recalcular()

        def limpar_precos(self):
            if QMessageBox.question(self, "Limpar", "Remover a tabela de precos carregada?") == QMessageBox.StandardButton.Yes:
                self.estado()["itens"] = {}
                self.atualizar_precos()
                self.recalcular()

        def atualizar_precos(self):
            itens = self.estado()["itens"]
            bases = sorted({(i["fonte"], i["data_base"], i["uf"]) for i in itens.values()})
            self.l_precos.setText("%d itens na tabela. Bases: %s" % (len(itens), "; ".join(" / ".join(x for x in b if x) or "(sem identificacao)" for b in bases) or "-"))
            filtro = self.e_busca.text().strip().lower()
            sel = [i for i in itens.values() if not filtro or filtro in i["codigo"].lower() or filtro in i["descricao"].lower()][:1500]
            self.t_pre.setRowCount(len(sel))
            for r, i in enumerate(sel):
                for c, v in enumerate((i["codigo"], i["descricao"], i["unidade"], _fmt(i["preco"], 2), i["data_base"], i["uf"], i["fonte"])):
                    self.t_pre.setItem(r, c, self._ro(v, c == 3))

        # ---- orcamento
        def _aba_orc(self):
            w = QWidget()
            lay = QVBoxLayout(w)
            lay.addWidget(QLabel("Digite o Codigo (e o Fator, se a unidade da tabela for outra) nas celulas editaveis."))
            self.t_orc = self._tabela(["Item", "Unid.", "Quantidade", "Codigo", "Fator", "Descricao na tabela", "Un. tabela", "Preco", "Total", "Aviso"])
            self.t_orc.itemChanged.connect(self._editou)
            lay.addWidget(self.t_orc, 1)
            h = QHBoxLayout()
            h.addWidget(QLabel("BDI (%)"))
            self.s_bdi = QDoubleSpinBox()
            self.s_bdi.setRange(0.0, 200.0)
            self.s_bdi.setDecimals(2)
            self.s_bdi.valueChanged.connect(self._bdi)
            h.addWidget(self.s_bdi)
            self.l_tot = QLabel("")
            h.addWidget(self.l_tot, 1)
            lay.addLayout(h)
            self._botoes(lay, (("Exportar orcamento (CSV)...", self.exportar_orc), ("Salvar orcamento (JSON)...", self.salvar), ("Carregar orcamento (JSON)...", self.carregar)))
            return w

        def _editou(self, it):
            if self.loading or it.column() not in (3, 4):
                return
            chave = self.t_orc.item(it.row(), 0).text()
            v = self.estado()["vinculos"].setdefault(chave, {"codigo": "", "fator": 1.0})
            if it.column() == 3:
                v["codigo"] = it.text().strip()
            else:
                try:
                    v["fator"] = O.parse_numero(it.text())
                except ValueError:
                    self.say(["Fator invalido em %s: use numero (ex.: 1 ou 0,001)." % chave])
            QTimer.singleShot(0, self.recalcular)

        def _bdi(self, val):
            if not self.loading:
                self.estado()["bdi"] = float(val)
                self.recalcular()

        def recalcular(self):
            est = self.estado()
            tot = Q.totais(self.rows)
            self.orc = O.calcular(tot, Q.CHAVES, est["itens"], est["vinculos"], est["bdi"])
            self.loading = True
            try:
                self.s_bdi.setValue(est["bdi"])
                self.t_orc.setRowCount(len(self.orc["linhas"]))
                for r, ln in enumerate(self.orc["linhas"]):
                    vals = (ln["chave"], ln["un_item"], _fmt(ln["qtd_item"]), ln["codigo"], _fmt(ln["fator"], 4), ln["desc_tab"], ln["un_tab"],
                            _fmt(ln["preco"], 2) if ln["preco"] else "", _fmt(ln["total"], 2) if ln["total"] else "", ln["aviso"])
                    for c, v in enumerate(vals):
                        self.t_orc.setItem(r, c, QTableWidgetItem(v) if c in (3, 4) else self._ro(v, c in (2, 7, 8)))
                o = self.orc
                self.l_tot.setText("Subtotal R$ %s | com BDI R$ %s | pendentes: %d" % (_fmt(o["subtotal"], 2), _fmt(o["total"], 2), len(o["pendentes"])))
            finally:
                self.loading = False

        def exportar_orc(self):
            if self.orc is None:
                return
            path, _f = QFileDialog.getSaveFileName(self, "Exportar orcamento", "orcamento_vias.csv", "CSV (*.csv)")
            if path:
                try:
                    n = O.escrever_csv(path, self.orc)
                    self.say(["Orcamento: %d itens gravados em %s (pendentes: %d)" % (n, path, len(self.orc["pendentes"]))])
                except OSError as exc:
                    self.say(["Orcamento: falha ao gravar (%s)" % exc])

        def salvar(self):
            path, _f = QFileDialog.getSaveFileName(self, "Salvar orcamento", "orcamento_vias.json", "JSON (*.json)")
            if path:
                try:
                    O.salvar_json(path, self.estado())
                    self.say(["Orcamento salvo em %s (tabela de precos, vinculos e BDI)." % path])
                except OSError as exc:
                    self.say(["Orcamento: falha ao gravar (%s)" % exc])

        def carregar(self):
            path, _f = QFileDialog.getOpenFileName(self, "Carregar orcamento", "", "JSON (*.json)")
            if path:
                try:
                    win.model.orcamento_vias = O.carregar_json(path)
                    self.say(["Orcamento carregado de %s." % path])
                except (OSError, ValueError, KeyError, TypeError) as exc:
                    self.say(["Orcamento: arquivo invalido (%s)" % exc])
                self.atualizar()

    return Dlg()


HELP_VIAQUANT = ("VIAQUANT - Quantitativos e orcamento das vias. Abre a janela (aliases QUANTVIA, ORCVIA, VIA QUANT): totais por item e por via, importacao da sua "
                 "tabela de precos (CSV), vinculo item -> codigo, BDI e exportacao em CSV. VIAQUANT TEXTO imprime os totais na linha de comando. Nao ha precos embutidos.")


def _norm(s):
    import unicodedata
    return unicodedata.normalize("NFKD", str(s).replace("&", "")).encode("ascii", "ignore").decode("ascii").strip().lower()


def _menu_acao(win):
    try:
        mb = win.menuBar()
        for a in mb.actions():
            m = a.menu()
            if m is not None and _norm(a.text()) == "topografia":
                sub = next((x.menu() for x in m.actions() if x.menu() is not None and _norm(x.text()) == "vias e trafego"), None)
                if sub is None:
                    sub = m.addMenu("Vias e trafego")
                if not any(x.text() == "Quantitativos e orcamento das vias..." for x in sub.actions()):
                    act = sub.addAction("Quantitativos e orcamento das vias...")
                    act.triggered.connect(lambda checked=False: abrir(win))
                return True
    except Exception:
        traceback.print_exc(file=sys.stderr)
    return False


def install(win):
    try:
        cm = win.commands
        if getattr(cm, "_vc_quant_installed", False):
            return
        cm._vc_quant_installed = True
        prev = cm.start

        def start(token, _p=prev):
            t = " ".join((token or "").strip().upper().split())
            partes = t.split(" ", 1)
            if partes[0] in ("VIAQUANT", "QUANTVIA", "ORCVIA") or t.startswith("VIA QUANT"):
                resto = partes[1] if len(partes) > 1 else ""
                if t.startswith("VIA QUANT"):
                    resto = t[len("VIA QUANT"):].strip()
                cm.cancel(silent=True)
                try:
                    if resto.startswith("TEXTO"):
                        for ln in linhas_texto(win.model):
                            win.cli.log(ln)
                    else:
                        abrir(win)
                except Exception:
                    traceback.print_exc(file=sys.stderr)
                    win.cli.log("VIAQUANT: erro (veja o console).")
                return
            _p(token)
        cm.start = start
        try:
            from core import help as H
            for n in ("VIAQUANT", "QUANTVIA", "ORCVIA"):
                H.ALL_HELP[n] = HELP_VIAQUANT
        except Exception:
            pass
        try:
            from core import command_sync as K
            if not any(r["canon"] == "VIAQUANT" for r in K.ROWS):
                K.ROWS.append({"canon": "VIAQUANT", "aliases": ["QUANTVIA", "ORCVIA"], "cat": "Vias e trafego", "help": HELP_VIAQUANT})
        except Exception:
            pass
        _menu_acao(win)
        win.cli.log("VIAQUANT: quantitativos e orcamento das vias (menu Topografia > Vias e trafego).")
    except Exception as exc:
        try:
            sys.stderr.write(traceback.format_exc())
        except BaseException:
            pass
        print("VitaCAD: quantitativos de vias indisponiveis:", exc)
