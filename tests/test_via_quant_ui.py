import os
import types

import pytest

from core import via_cmd as C
from model import orcamento as O
from model.cad_model_fase3 import CADModelFase3


class Cli:
    def __init__(self):
        self.lines = []

    def log(self, m):
        self.lines.append(str(m))


def _win():
    m = CADModelFase3()
    cm = types.SimpleNamespace(_sel=set(), push_undo=lambda: None, started=[])
    cm.start = cm.started.append
    cm.cancel = lambda silent=False: None
    ad = types.SimpleNamespace(add=lambda i: None, remove=lambda ids: None)
    vp = types.SimpleNamespace(viewport=lambda: types.SimpleNamespace(update=lambda: None))
    return types.SimpleNamespace(model=m, commands=cm, adapter=ad, viewport=vp, cli=Cli(), menuBar=lambda: (_ for _ in ()).throw(RuntimeError("sem menu")))


def test_install_routes_commands_and_text_output(monkeypatch):
    from ui import via_quant_ui as U
    opened = []
    monkeypatch.setattr(U, "abrir", lambda w: opened.append(1))
    win = _win()
    win.commands._sel = {win.model.polyline([(0, 0), (100, 0)], False)}
    C.executar(win, "GERAR NOME=A1 SECAO=COLETORA4F")
    U.install(win)
    U.install(win)
    cm = win.commands
    for t in ("viaquant", "QUANTVIA", "orcvia", "VIA QUANT"):
        cm.start(t)
    assert opened == [1, 1, 1, 1]
    cm.start("VIAQUANT TEXTO")
    assert any("PAV_M2" in x and "1400" in x for x in win.cli.lines) and opened == [1, 1, 1, 1]
    cm.start("VIA SECOES")
    assert cm.started[-1] == "VIA SECOES" if hasattr(cm, "started") else True


def test_every_item_key_has_description_unit_and_help_text():
    from ui import via_quant_ui as U
    from model import via_quant as Q
    assert all(len(v) == 2 and v[1] in ("m", "m2", "m3", "un") for v in Q.CHAVES.values()) and "nao ha precos" in U.HELP_VIAQUANT.lower()


def _real_qt():
    try:
        import PySide6.QtCore as qc
        from PySide6.QtWidgets import QApplication, QWidget
    except ImportError:
        return None
    if getattr(qc, "__file__", None) is None:
        return None
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    return QApplication.instance() or QApplication([]), QWidget


def test_dialog_flow_with_real_qt():
    qt = _real_qt()
    if qt is None:
        pytest.skip("PySide6 real indisponivel")
    app, QWidget = qt
    from ui import via_quant_ui as U
    from PySide6.QtWidgets import QTableWidgetItem

    class W(QWidget):
        pass

    base = _win()
    w = W()
    for k in ("model", "commands", "adapter", "viewport", "cli"):
        setattr(w, k, getattr(base, k))
    w.commands._sel = {w.model.polyline([(0, 0), (100, 0)], False)}
    C.executar(w, "GERAR NOME=A1 SECAO=COLETORA4F")
    d = U._construir(w)
    assert d.t_tot.rowCount() >= 8 and d.t_det.rowCount() > d.t_tot.rowCount()
    itens, _ = O.ler_tabela_texto("codigo;descricao;unidade;preco\nP1;Pavimento;m2;10,00\n")
    d.estado()["itens"] = itens
    d.recalcular()
    linhas = [d.t_orc.item(r, 0).text() for r in range(d.t_orc.rowCount())]
    r = linhas.index("PAV_M2")
    d.t_orc.setItem(r, 3, QTableWidgetItem("P1"))
    assert d.estado()["vinculos"]["PAV_M2"]["codigo"] == "P1"
    app.processEvents()
    assert d.orc["subtotal"] == pytest.approx(1400 * 10.0)
    d.s_bdi.setValue(10.0)
    assert d.orc["total"] == pytest.approx(14000 * 1.10)
    d.close()
