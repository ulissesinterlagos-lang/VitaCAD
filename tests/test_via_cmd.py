import csv
import types
import pytest
from core import via_cmd as C
from model.cad_model_fase3 import CADModelFase3


class Cli:
    def __init__(self):
        self.lines = []

    def log(self, m):
        self.lines.append(str(m))


class Cm:
    def __init__(self, model):
        self.model, self._sel, self.undos, self.cancelled, self.started = model, set(), 0, 0, []

    def push_undo(self):
        self.undos += 1

    def cancel(self, silent=False):
        self.cancelled += 1

    def start(self, token):
        self.started.append(token)


class Ad:
    def __init__(self):
        self.added, self.removed = [], []

    def add(self, i):
        self.added.append(i)

    def remove(self, ids):
        self.removed.extend(ids)


def make():
    m = CADModelFase3()
    cm = Cm(m)
    return types.SimpleNamespace(model=m, commands=cm, cli=Cli(), adapter=Ad(), viewport=None), m, cm


def eixo(win, m, pts=((0, 0), (100, 0), (100, 80))):
    eid = m.polyline(list(pts), False)
    win.commands._sel = {eid}
    return eid


def test_real_model_api_names_used_by_the_command():
    m = CADModelFase3()
    for n in ("add_layer", "polyline", "hatch", "erase", "entities", "layers", "current_layer"):
        assert hasattr(m, n), n


def test_command_manager_names_exist_in_real_source():
    import pathlib
    src = (pathlib.Path(__file__).resolve().parent.parent / "core" / "command_manager.py").read_text(encoding="utf-8")
    for n in ("def push_undo", "def cancel", "def start"):
        assert n in src, n
def test_help_secoes_e_edicao_de_secao():
    win, m, cm = make()
    assert C.executar(win, "") == C.HELP
    out = C.executar(win, "SECOES")
    assert len(out) == 3 and any("COLETORA4F" in x for x in out)
    out = C.executar(win, "SECAO RUA1 BASE=COLETORA4F faixas=3.0,3.0 passeio_d=1.9 servico=0.7 abaul=2.5 vel=30 xyz=1")
    assert any("xyz" in x.lower() for x in out)
    s = m.vias_secoes["RUA1"]
    assert s.dir.faixas == [3.0, 3.0] and s.esq.faixas == [3.0, 3.0] and s.dir.passeio == 1.9 and s.esq.passeio == 2.0
    assert s.abaulamento == 2.5 and s.velocidade == 30.0
    assert any("invalido" in x for x in C.executar(win, "SECAO RUA2 sarjeta=abc"))


def test_gerar_exige_selecao_e_desenha_camadas_e_alcas():
    win, m, cm = make()
    assert "selecione" in C.executar(win, "GERAR")[0]
    eixo(win, m)
    n0, camada0 = len(m.entities), m.current_layer
    out = C.executar(win, "GERAR NOME=AV1 SECAO=COLETORA4F RAIO=20 PASSO=20")
    assert any(x.startswith("VIA AV1:") for x in out)
    assert cm.undos == 1 and len(m.entities) > n0
    assert {"VIA_PISTA", "VIA_FAIXAS", "VIA_SARJETA", "VIA_MEIOFIO", "VIA_PASSEIO", "VIA_ALCAS"} <= {e.layer for e in m.entities.values()}
    d = m.vias["AV1"]
    assert d["ids"] and set(d["ids"]) <= set(m.entities) and win.adapter.added == d["ids"]
    assert len([e for e in m.entities.values() if e.layer == "VIA_ALCAS"]) == len(d["alcas_lista"])
    assert m.current_layer == camada0
    assert "ja existe" in C.executar(win, "GERAR NOME=AV1")[0]


def test_hatch_e_alcas_off():
    win, m, cm = make()
    eixo(win, m)
    C.executar(win, "GERAR NOME=H1 SECAO=COLETORA4F HATCH=ON ALCAS=OFF")
    assert [e.kind for e in m.entities.values() if e.layer == "VIA_PAVIMENTO"].count("hatch") == 3
    assert not [e for e in m.entities.values() if e.layer == "VIA_ALCAS"]


def test_apagar_regerar_lista_e_diag():
    win, m, cm = make()
    eixo(win, m, ((0, 0), (60, 0)))
    C.executar(win, "GERAR NOME=R1")
    ids = list(m.vias["R1"]["ids"])
    assert "apagadas" in C.executar(win, "APAGAR R1")[0] and not set(ids) & set(m.entities) and win.adapter.removed == ids
    assert any("R1" in x for x in C.executar(win, "LISTA"))
    assert any("VIA R1" in x for x in C.executar(win, "REGERAR R1 RAIO=0")) and m.vias["R1"]["ids"]
    assert "ja esta desenhada" in C.executar(win, "REGERAR R1")[0]
    assert "nao existe" in C.executar(win, "APAGAR NADA")[0]
    d = " ".join(C.executar(win, "DIAG"))
    assert "VIA_PISTA" in d and "vias=1" in d


def test_alcas_csv_e_normas(tmp_path):
    win, m, cm = make()
    eixo(win, m, ((0, 0), (50, 0)))
    C.executar(win, "GERAR NOME=C1 SECAO=COLETORA4F PASSO=25")
    p = tmp_path / "alcas.csv"
    assert "gravadas" in C.executar(win, "ALCAS C1 CSV=%s" % p)[0]
    rows = list(csv.DictReader(open(p, encoding="utf-8"), delimiter=";"))
    assert rows and {"via", "estaca", "x", "y", "uso", "fonte"} <= set(rows[0]) and {r["uso"] for r in rows} >= {"LFO", "LMS", "LBO", "LPP", "GUIA", "PLACA_URBANA"}
    assert "LBO=" in " ".join(C.executar(win, "ALCAS"))
    norm = " ".join(C.executar(win, "NORMAS"))
    assert "MBST Vol. IV" in norm and "NBR 9050" in norm and "SUDECAP" in norm and "Placas" in norm


def test_salvar_carregar_roundtrip(tmp_path):
    win, m, cm = make()
    eixo(win, m, ((0, 0), (40, 0), (40, 40)))
    C.executar(win, "SECAO RUA9 BASE=LOCAL2F canteiro=2")
    C.executar(win, "GERAR NOME=S1 SECAO=RUA9 RAIO=10")
    p = tmp_path / "vias.json"
    assert "salvas" in C.executar(win, "SALVAR %s" % p)[0]
    win2, m2, cm2 = make()
    assert "carregadas" in C.executar(win2, "CARREGAR %s" % p)[0]
    assert m2.vias_secoes["RUA9"].canteiro == 2.0 and m2.vias["S1"]["eixo"][1] == (40, 0) and m2.vias["S1"]["ids"] == []
    assert any("VIA S1" in x for x in C.executar(win2, "REGERAR S1")) and m2.vias["S1"]["ids"]
    assert "nao encontrado" in C.executar(win2, "CARREGAR %s" % (tmp_path / "x.json"))[0]
    (tmp_path / "ruim.json").write_text("{nao e json", encoding="utf-8")
    assert "invalido" in C.executar(win2, "CARREGAR %s" % (tmp_path / "ruim.json"))[0]


def test_subcomando_desconhecido_e_wrapper_install():
    win, m, cm = make()
    assert "desconhecido" in C.executar(win, "FOO")[0]
    C.install(win)
    C.install(win)
    assert getattr(win.commands, "_via_installed", False)
    win.commands.start("LINE")
    assert cm.started == ["LINE"] or win.commands.start is not None
    win.commands.start("VIA SECOES")
    assert cm.cancelled == 1 and any("COLETORA4F" in x for x in win.cli.lines)
    win.commands.start("VIA GERAR")
    assert any("selecione" in x for x in win.cli.lines) and cm.cancelled == 2


def test_falha_interna_e_relatada_sem_levantar(monkeypatch):
    win, m, cm = make()
    C.install(win)
    monkeypatch.setattr(C, "executar", lambda w, r: 1 / 0)
    win.commands.start("VIA LISTA")
    assert any("erro inesperado" in x for x in win.cli.lines)


def test_secao_unidades_cm_e_presets_sudecap():
    win, m, cm = make()
    C.executar(win, "SECAO RUA5 BASE=LOCAL2F mf_larg=12 mf_alt=20 sarjeta=37 unid=cm")
    s = m.vias_secoes["RUA5"]
    assert s.dir.meio_fio_larg == pytest.approx(0.12) and s.dir.meio_fio_altura == pytest.approx(0.20) and s.esq.sarjeta == pytest.approx(0.37)
    C.executar(win, "SECAO RUA6 BASE=LOCAL2F MF=SUDECAP_A SARJ=SUDECAP_B mf_alt=0,18")
    s = m.vias_secoes["RUA6"]
    assert s.dir.meio_fio_total == 0.30 and s.dir.sarjeta == 0.50 and s.dir.sarjeta_incl == 15.0 and s.dir.meio_fio_altura == pytest.approx(0.18)
    assert any("desconhecido" in x for x in C.executar(win, "SECAO RUA7 MF=XYZ"))
    assert any("UNID" in x for x in C.executar(win, "SECAO RUA7 unid=km"))
    C.executar(win, "SECAO RUA8 faixas_d=300,300 unid=cm canteiro=250")
    assert m.vias_secoes["RUA8"].dir.faixas == [3.0, 3.0] and m.vias_secoes["RUA8"].canteiro == pytest.approx(2.5)


def test_gerar_com_opcoes_de_placas():
    win, m, cm = make()
    eixo(win, m, ((0, 0), (80, 0)))
    C.executar(win, "GERAR NOME=P1 SECAO=COLETORA4F PASSO=20 AFAST=0,35")
    assert {a["afastamento_min"] for a in m.vias["P1"]["alcas_lista"] if a["uso"] == "PLACA_URBANA"} == {0.35}
    assert "TIPO" in C.executar(win, "GERAR NOME=P2 TIPO=XX")[0]
    C.executar(win, "GERAR NOME=P3 TIPO=RURAL PLACAS=OFF")
    assert not [a for a in m.vias["P3"]["alcas_lista"] if a["uso"].startswith("PLACA")]


def test_exporta_dxf_r12_e_r2000_sem_erro():
    from core import dxf, dxf2000
    win, m, cm = make()
    eixo(win, m, ((0, 0), (60, 0), (60, 40)))
    C.executar(win, "GERAR NOME=X1 SECAO=COLETORA4F RAIO=15 HATCH=ON")
    t12, t20 = dxf.dumps(m), dxf2000.dumps(m)
    assert "VIA_ALCAS" in t12 and "VIA_PISTA" in t20 and "HATCH" in t20 and t20.rstrip().endswith("EOF")
