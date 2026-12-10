"""Testes para o comando core/via_placas_cmd (Bloco IV-D - VIA PLACA)."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from types import SimpleNamespace
from core import via_placas_cmd as Cmd
from model import via_placas as P


class _FakeCli:
    def __init__(self):
        self.linhas = []
    def log(self, msg):
        self.linhas.append(str(msg))


class _FakeModel:
    def __init__(self):
        self.entities = {}
        self.vias = {}
        self.vias_secoes = {}
        self.via_placas_pos = {}
    def push_undo(self):
        pass
    def erase(self, ids):
        pass


class _FakeCommands:
    def __init__(self):
        self.start = None
        self._vc_placas_installed = False
    def cancel(self, silent=True):
        pass


class _FakeWin:
    def __init__(self):
        self.model = _FakeModel()
        self.cli = _FakeCli()
        self.selected = set()
        self.adapter = SimpleNamespace(remove=lambda ids: None)
        self.commands = _FakeCommands()


def _instalar(win):
    Cmd.install(win)


def test_help_sem_subcomando():
    """VIA PLACA sem subcomando deve retornar a ajuda."""
    win = _FakeWin()
    _instalar(win)
    out = Cmd.executar(win, "", win.cli.log)
    assert out is not None
    assert any("VIA PLACA LIST" in l for l in out)
    assert any("VIA PLACA AJUDA" in l for l in out)


def test_list_placas():
    """VIA PLACA LIST deve listar placas."""
    win = _FakeWin()
    out = Cmd.executar(win, "LIST", win.cli.log)
    assert out is not None
    texto = "\n".join(out)
    assert "Biblioteca de placas" in texto
    assert "R-1" in texto


def test_buscar_placa_existente():
    """VIA PLACA BUSCAR R-1 deve encontrar."""
    win = _FakeWin()
    out = Cmd.executar(win, "BUSCAR R-1", win.cli.log)
    assert out is not None
    assert any("R-1" in l and "PARE" in l for l in out)


def test_buscar_placa_inexistente():
    """VIA PLACA BUSCAR ZZ-99 deve falhar."""
    win = _FakeWin()
    out = Cmd.executar(win, "BUSCAR ZZ-99", win.cli.log)
    assert out is not None
    assert any("nao encontrada" in l for l in out)


def test_incluir_placa():
    """VIA PLACA INCLUIR deve adicionar placa."""
    win = _FakeWin()
    antes = len(P.PLACAS_BIBLIOTECA)
    out = Cmd.executar(win, "INCLUIR TEST-1 PlacaTeste REGULAMENTACAO FORMATO=RETANGULO LARGURA=0,60 ALTURA=0,40", win.cli.log)
    assert out is not None
    assert any("incluida" in l for l in out)
    assert len(P.PLACAS_BIBLIOTECA) == antes + 1
    P.apagar_placa("TEST-1")


def test_incluir_placa_args_insuficientes():
    """VIA PLACA INCLUIR com poucos argumentos deve falhar."""
    win = _FakeWin()
    out = Cmd.executar(win, "INCLUIR TEST-1", win.cli.log)
    assert out is not None
    assert any("Uso:" in l for l in out)


def test_apagar_placa_inexistente():
    """VIA PLACA APAGAR placa inexistente deve falhar."""
    win = _FakeWin()
    out = Cmd.executar(win, "APAGAR NAO_EXISTE", win.cli.log)
    assert out is not None
    assert any("nao encontrada" in l for l in out)


def test_posicionar_sem_via():
    """VIA PLACA POSICIONAR com via inexistente deve falhar."""
    win = _FakeWin()
    out = Cmd.executar(win, "POSICIONAR VIA99 R-1 10", win.cli.log)
    assert out is not None
    assert any("nao existe" in l for l in out)


def test_posicionar_placa_inexistente():
    """VIA PLACA POSICIONAR com placa inexistente deve falhar."""
    win = _FakeWin()
    win.model.vias["V1"] = {"eixo": [(0, 0), (100, 0)], "tipo": "urbana"}
    out = Cmd.executar(win, "POSICIONAR V1 ZZ-99 10", win.cli.log)
    assert out is not None
    assert any("nao encontrada" in l for l in out)


def test_posicionar_valido():
    """VIA PLACA POSICIONAR valido deve posicionar."""
    win = _FakeWin()
    win.model.vias["V1"] = {"eixo": [(0, 0), (100, 0)], "tipo": "urbana"}
    out = Cmd.executar(win, "POSICIONAR V1 R-1 10 LADO=D", win.cli.log)
    assert out is not None
    assert any("posicionada" in l for l in out)
    ps = win.model.via_placas_pos.get("V1", [])
    assert len(ps) == 1
    assert ps[0].codigo == "R-1"
    assert ps[0].estacao == 10.0


def test_inventario_sem_placas():
    """VIA PLACA INVENTARIO sem placas deve mostrar zero."""
    win = _FakeWin()
    out = Cmd.executar(win, "INVENTARIO", win.cli.log)
    assert out is not None
    assert any("Total: 0" in l for l in out)


def test_subcomando_desconhecido():
    """Subcomando desconhecido deve falhar."""
    win = _FakeWin()
    out = Cmd.executar(win, "FOO", win.cli.log)
    assert out is not None
    assert any("desconhecido" in l for l in out)


def test_nomes_reais_conferidos():
    """Confirma identificadores reais usados pelo modulo."""
    import core.via_placas_cmd as M
    assert hasattr(M, "executar")
    assert hasattr(M, "install")
    assert hasattr(M, "HELP")
