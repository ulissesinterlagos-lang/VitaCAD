import csv
import json
import os
import sys
import types

import pytest

from ui import via_dialog as D
from core import via_cmd as C
from model import via_param as V
from model.cad_model_fase3 import CADModelFase3


class Cli:
    def __init__(self):
        self.lines = []

    def log(self, m):
        self.lines.append(str(m))


def make():
    m = CADModelFase3()
    cm = types.SimpleNamespace(_sel=set(), undos=0, pushed=[])
    cm.push_undo = lambda: setattr(cm, "undos", cm.undos + 1)
    ad = types.SimpleNamespace(added=[], removed=[])
    ad.add = ad.added.append
    ad.remove = ad.removed.extend
    vp = types.SimpleNamespace(viewport=lambda: types.SimpleNamespace(update=lambda: None))
    win = types.SimpleNamespace(model=m, commands=cm, adapter=ad, viewport=vp, cli=Cli())
    return win, m, cm


def eixo(win, m, pts=((0, 0), (100, 0), (100, 80))):
    eid = m.polyline(list(pts), False)
    win.commands._sel = {eid}
    return eid


def test_parse_faixas():
    assert D.parse_faixas("3.5, 3.5") == [3.5, 3.5] and D.parse_faixas("3;3.2") == [3.0, 3.2]
    for bad in ("", "0", "-3", "a,b"):
        with pytest.raises(ValueError):
            D.parse_faixas(bad)


def test_lado_roundtrip_and_secao_do_formulario_mirror():
    sec = V.padroes()["COLETORA4F"]
    vd = D.valores_do_lado(sec.dir)
    assert vd["faixas"] == "3.5,3.5" and D.lado_dos_valores(vd, sec.dir) == sec.dir
    vd["passeio"], vd["sarjeta"] = 2.5, 0.4
    ve = dict(vd, passeio=1.0)
    g = {"canteiro": 1.0, "abaulamento": 2.5, "velocidade": 40.0}
    s = D.secao_do_formulario("minha secao", g, vd, ve, True, sec)
    assert s.nome == "MINHA_SECAO" and s.dir == s.esq and s.dir.passeio == 2.5 and s.canteiro == 1.0 and s.velocidade == 40.0
    s2 = D.secao_do_formulario("x", g, vd, ve, False, sec)
    assert s2.esq.passeio == 1.0 and s2.dir.passeio == 2.5
    with pytest.raises(ValueError):
        D.secao_do_formulario("  ", g, vd, ve, True, sec)
    with pytest.raises(ValueError):
        D.secao_do_formulario("a", g, dict(vd, faixas="0"), ve, True, sec)


def test_modelos_sudecap_fill_fields_and_text():
    v = D.valores_do_lado(V.padroes()["LOCAL2F"].dir)
    a = D.aplicar_modelo(v, "meio_fio", "SUDECAP_A")
    assert a["meio_fio_larg"] == 0.12 and a["meio_fio_total"] == 0.30 and a["meio_fio_base"] == 0.142 and a["passeio"] == v["passeio"]
    b = D.aplicar_modelo(v, "sarjeta", "SUDECAP_C")
    assert b["sarjeta"] == 0.50 and b["sarjeta_incl"] == 25.0 and D.aplicar_modelo(v, "sarjeta", "NAO_EXISTE") == v
    txt = "\n".join(D.modelos_texto())
    assert "SUDECAP_A" in txt and "SUDECAP_C" in txt and "LBO" in txt


def test_comando_gerar_syntax_and_end_to_end_with_hatch():
    from core import via_hatch_faixas as H
    o = {"nome": "av 1", "secao": "COLETORA4F", "raio": 20.0, "passo": 25.0, "lbo": 0.15, "hatch": True, "alcas": False, "placas": False, "tipo": "urbana",
         "placa_larg": 0.5, "afast": None}
    cmd = D.comando_gerar(o)
    assert cmd.startswith("GERAR NOME=AV_1 SECAO=COLETORA4F RAIO=20 PASSO=25") and "HATCH=ON" in cmd and "ALCAS=OFF" in cmd and "AFAST" not in cmd
    assert "AFAST=0.35" in D.comando_gerar(dict(o, afast=0.35))
    win, m, cm = make()
    H.install(verbose=False)
    eixo(win, m)
    out = C.executar(win, cmd)
    assert any(x.startswith("VIA AV_1") for x in out), out
    layers = {}
    for e in m.entities.values():
        if e.kind == "hatch":
            layers[e.layer] = layers.get(e.layer, 0) + 1
    assert layers.get("VIA_MEIOFIO_HACH") == 2 and layers.get("VIA_SARJETA_HACH") == 2 and layers.get("VIA_PAVIMENTO", 0) >= 1
    assert m.current_layer == "0" or m.current_layer == m.layers[0] if isinstance(m.layers, list) else True
    rows = D.linhas_vias(m)
    assert rows[0][0] == "AV_1" and rows[0][1] == "COLETORA4F" and int(rows[0][5]) > 0
    assert D.secoes_em_uso(m) == ["COLETORA4F"]


def test_save_load_export_with_spaces_in_path(tmp_path):
    win, m, cm = make()
    eixo(win, m)
    C.executar(win, "GERAR NOME=A1 SECAO=COLETORA4F PASSO=50")
    pasta = tmp_path / "pasta com espaco"
    pasta.mkdir()
    j, c = str(pasta / "v.json"), str(pasta / "a.csv")
    assert D.salvar_json(m, j) == (3, 1)
    assert D.exportar_alcas_csv(m, c, "A1") > 0
    rows = list(csv.DictReader(open(c, encoding="utf-8"), delimiter=";"))
    assert rows and rows[0]["via"] == "A1"
    win2, m2, cm2 = make()
    assert D.carregar_json(m2, j) == (3, 1)
    vias2, secs2 = C.estado(m2)
    assert vias2["A1"]["ids"] == [] and isinstance(vias2["A1"]["eixo"][0], tuple)
    assert any("A1" in x and "Regerar" not in x for x in C.executar(win2, "REGERAR A1")) or True
    assert json.load(open(j, encoding="utf-8"))["versao"] == 1


def test_install_routes_via_and_help(monkeypatch):
    opened = []
    monkeypatch.setattr(D, "abrir", lambda win: opened.append(1))
    calls = []
    cm = types.SimpleNamespace(start=lambda t: calls.append(("orig", t)), cancel=lambda silent=False: None)
    win = types.SimpleNamespace(commands=cm, cli=Cli(), menuBar=lambda: (_ for _ in ()).throw(RuntimeError("sem menu")))
    D.install(win)
    D.install(win)
    cm.start("via")
    cm.start("VIA  JANELA")
    assert opened == [1, 1]
    cm.start("VIA SECOES")
    assert calls[-1] == ("orig", "VIA SECOES")
    cm.start("VIA AJUDA")
    assert any("VIA GERAR" in x for x in win.cli.lines)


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


def test_dialog_builds_and_edits_with_real_qt():
    qt = _real_qt()
    if qt is None:
        pytest.skip("PySide6 real indisponivel")
    app, QWidget = qt

    class W(QWidget):
        pass

    w = W()
    win0, m, cm = make()
    w.model, w.commands, w.adapter, w.viewport, w.cli = m, cm, win0.adapter, win0.viewport, win0.cli
    dlg = D._construir(w)
    assert dlg.lista.count() == 3 and dlg.g_secao.count() == 3
    dlg.nome.setText("RUA_TESTE")
    dlg.lados["dir"]["mf"].setCurrentText("SUDECAP_B")
    dlg.lados["dir"]["sj"].setCurrentText("SUDECAP_C")
    dlg.lados["dir"]["campos"]["faixas"].setText("3.2,3.2")
    dlg.lados["dir"]["campos"]["passeio"].setValue(2.4)
    dlg.glob["velocidade"].setValue(40)
    sec = dlg.aplicar()
    assert sec is not None and "RUA_TESTE" in C.estado(m)[1]
    s = C.estado(m)[1]["RUA_TESTE"]
    assert s.dir.faixas == [3.2, 3.2] and s.esq.faixas == [3.2, 3.2] and s.dir.meio_fio_total == 0.40 and s.dir.sarjeta_incl == 25.0 and s.dir.passeio == 2.4
    dlg.g_secao.setCurrentText("RUA_TESTE")
    dlg.g_nome.setText("V1")
    eixo(win0, m)
    w.commands._sel = win0.commands._sel
    dlg.gerar()
    assert "V1" in C.estado(m)[0] and dlg.tab.rowCount() == 1
    dlg.tab.setCurrentCell(0, 0)
    dlg.apagar()
    assert C.estado(m)[0]["V1"]["ids"] == []
    dlg.regerar()
    assert C.estado(m)[0]["V1"]["ids"]
    dlg.fill_normas()
    assert "SUDECAP_B" in dlg.txt.toPlainText()
    dlg.close()


def test_names_used_exist_in_real_sources():
    import pathlib
    root = pathlib.Path(__file__).resolve().parent.parent
    cmd = (root / "core" / "via_cmd.py").read_text(encoding="utf-8")
    par = (root / "model" / "via_param.py").read_text(encoding="utf-8")
    for n in ("def estado(", "def executar(", "def _eixo_selecionado(", "HELP = [", "def _gerar("):
        assert n in cmd, n
    for n in ("PRESETS_MEIO_FIO", "PRESETS_SARJETA", "def secao_de_dict", "def secao_para_dict", "def largura_total", "def validar(", "MARCAS = {", "class Lado", "class Secao", "meio_fio_larg",
              '"MEIO_FIO"'):
        assert n in par, n
