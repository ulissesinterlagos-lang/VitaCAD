"""Testes para o comando core/via_eixo_cmd (Bloco IV-B - VIAEIXO / VIA EIXO)."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from types import SimpleNamespace
from core import via_eixo_cmd as Cmd


class _FakeCursor:
    def __init__(self, x, y):
        self.x_ = x
        self.y_ = y
    def x(self):
        return self.x_
    def y(self):
        return self.y_


class _FakeViewport:
    def __init__(self):
        self.cursor_scene_pos = _FakeCursor(0, 0)
        self.point_clicked = SimpleNamespace(connect=lambda f: None, disconnect=lambda f: None)
        self.coordinates_changed = SimpleNamespace(connect=lambda f: None, disconnect=lambda f: None)
        self.cancel_command = SimpleNamespace(connect=lambda f: None, disconnect=lambda f: None)
        self.viewport = lambda: self


class _FakeState:
    def __init__(self):
        self.pick_only = False
    def begin_command(self, name):
        pass
    def end_command(self):
        pass


class _FakeEntity:
    def __init__(self, eid, kind, points, layer="0"):
        self.id = eid
        self.kind = kind
        self.points = list(points)
        self.layer = layer


class _FakeModel:
    def __init__(self):
        self.entities = {}
        self.layers = ["0"]
        self.current_layer = "0"
        self._next_id = 1
        self._undid = 0
    def add_layer(self, nome, cor):
        if nome not in self.layers:
            self.layers.append(nome)
    def polyline(self, pts, closed=False):
        eid = self._next_id
        self._next_id += 1
        self.entities[eid] = _FakeEntity(eid, "polyline", list(pts))
        return eid
    def line(self, p1, p2):
        eid = self._next_id
        self._next_id += 1
        self.entities[eid] = _FakeEntity(eid, "line", [p1, p2])
        return eid
    def erase(self, ids):
        for i in ids:
            self.entities.pop(i, None)
    def push_undo(self):
        self._undid += 1


class _FakeAdapter:
    def __init__(self, model):
        self.model = model
        self.added = []
        self.removed = []
        self.selection = set()
    def add(self, eid):
        self.added.append(eid)
    def remove(self, eids):
        self.removed.extend(eids)
    def set_selection(self, ids):
        self.selection = set(ids)


class _FakeCli:
    def __init__(self):
        self.linhas = []
    def log(self, msg):
        self.linhas.append(str(msg))


class _FakeCommands:
    def __init__(self, model, state, adapter, cli):
        self.model = model
        self.state = state
        self.adapter = adapter
        self.cli = cli
        self._cmd = None
        self._step = 0
        self._pts = []
        self._sel = set()
        self._via_eixo_installed = False
        self._via_eixo_sess = None
        self._undid = 0
    def cancel(self, silent=True):
        pass
    def start(self, token):
        pass
    def end_command(self):
        self._cmd = None
        self._step = 0
        self._pts = []
        self._sel = set()
    def _finish(self, msg=None):
        self.end_command()
    def push_undo(self):
        self._undid += 1


class _FakeWin:
    def __init__(self):
        self.model = _FakeModel()
        self.state = _FakeState()
        self.viewport = _FakeViewport()
        self.adapter = _FakeAdapter(self.model)
        self.scene = SimpleNamespace()
        self.cli = _FakeCli()
        self.commands = _FakeCommands(self.model, self.state, self.adapter, self.cli)


def test_iniciar_sem_argumentos():
    """VIAEIXO sem argumentos inicia sessao ponto a ponto."""
    win = _FakeWin()
    Cmd.install(win)
    out = Cmd.executar(win, "", win.cli.log)
    assert out == []  # inicia sessao, nao retorna linhas
    sess = win.commands._via_eixo_sess
    assert sess is not None
    assert sess.active is True
    assert win.state.pick_only is True


def test_ajuda():
    """VIAEIXO AJUDA deve retornar ajuda."""
    win = _FakeWin()
    Cmd.install(win)
    out = Cmd.executar(win, "AJUDA", win.cli.log)
    assert out is not None
    texto = "\n".join(out)
    assert "VIAEIXO" in texto
    assert "Enter finaliza" in texto


def test_iniciar_sessao():
    """VIAEIXO inicia sessao ponto a ponto."""
    win = _FakeWin()
    Cmd.install(win)
    out = Cmd.executar(win, "", win.cli.log)
    sess = win.commands._via_eixo_sess
    assert sess is not None
    assert sess.active is True
    assert win.state.pick_only is True


def test_adicionar_pontos():
    """Adicionar pontos ao eixo."""
    win = _FakeWin()
    Cmd.install(win)
    Cmd.executar(win, "", win.cli.log)
    sess = win.commands._via_eixo_sess
    sess.adicionar_ponto(0, 0)
    sess.adicionar_ponto(100, 0)
    sess.adicionar_ponto(100, 50)
    assert len(sess.pts) == 3
    assert sess.pts == [(0.0, 0.0), (100.0, 0.0), (100.0, 50.0)]
    assert win.state.pick_only is True


def test_finalizar_cria_polilinha():
    """Finalizar cria a polilinha no modelo."""
    win = _FakeWin()
    Cmd.install(win)
    Cmd.executar(win, "", win.cli.log)
    sess = win.commands._via_eixo_sess
    sess.adicionar_ponto(0, 0)
    sess.adicionar_ponto(100, 0)
    sess.adicionar_ponto(100, 50)
    sess.finalizar()
    # Apos finalizar, preview limpo e deve existir exatamente 1 polilinha (o eixo)
    polilinhas = [e for e in win.model.entities.values() if e.kind == "polyline"]
    assert len(polilinhas) == 1
    eid = polilinhas[0].id
    assert win.model.entities[eid].layer == "VIA_EIXO"
    # Sessao desativada apos finalizar
    assert sess.active is False
    assert win.state.pick_only is False


def test_finalizar_com_menos_de_2_pontos_falha():
    """Finalizar com menos de 2 pontos nao cria polilinha."""
    win = _FakeWin()
    Cmd.install(win)
    Cmd.executar(win, "", win.cli.log)
    sess = win.commands._via_eixo_sess
    antes = len([e for e in win.model.entities.values() if e.kind == "polyline"])
    sess.adicionar_ponto(0, 0)
    sess.finalizar()
    depois = len([e for e in win.model.entities.values() if e.kind == "polyline"])
    assert depois == antes  # nenhuma polilinha criada
    assert sess.active is False


def test_cancelar_limpa_estado():
    """Cancelar limpa o estado da sessao."""
    win = _FakeWin()
    Cmd.install(win)
    Cmd.executar(win, "", win.cli.log)
    sess = win.commands._via_eixo_sess
    sess.adicionar_ponto(0, 0)
    sess.cancelar()
    assert sess.active is False
    assert win.state.pick_only is False
    assert sess.pts == []


def test_preview_desenha_linha_elastica():
    """O preview desenha linha elastica do ultimo ponto ao cursor."""
    win = _FakeWin()
    Cmd.install(win)
    Cmd.executar(win, "", win.cli.log)
    sess = win.commands._via_eixo_sess
    sess.adicionar_ponto(0, 0)
    win.viewport.cursor_scene_pos = _FakeCursor(50, 30)
    sess._desenhar_preview()
    # Deve ter criado uma linha (preview) entre (0,0) e (50,30)
    linhas = [e for e in win.model.entities.values() if e.kind == "line"]
    assert len(linhas) >= 1


def test_opcao_desconhecida():
    """Opcao desconhecida retorna mensagem de erro."""
    win = _FakeWin()
    out = Cmd.executar(win, "FOO", win.cli.log)
    assert out is not None
    assert any("desconhecida" in l for l in out)


def test_nomes_reais_conferidos():
    """Confirma identificadores reais usados pelo modulo."""
    import core.via_eixo_cmd as M
    assert hasattr(M, "executar")
    assert hasattr(M, "install")
    assert hasattr(M, "HELP")
    assert hasattr(M, "_EixoSession")
