import types

import pytest

from core import dimstyle_cmd as C
from core import dimstyle_store as S
from model import dimstyle_ext as X
from model.cad_model_ext import CADModelEx as Model


class Cli:
    def __init__(self): self.lines = []
    def log(self, s): self.lines.append(s)


class Adapter:
    def __init__(self): self.refreshed, self.selected = [], set()
    def refresh(self, ids): self.refreshed.append(list(ids))


class CM:
    def __init__(self, model):
        self.cli, self.adapter, self.model = Cli(), Adapter(), model
        self.undo, self.started, self.cancelled = [], [], 0

    def push_undo(self): self.undo.append(self.model.dimstyles.names())
    def pop_undo(self): self.undo.pop()
    def start(self, t): self.started.append(t)
    def cancel(self, silent=False): self.cancelled += 1


@pytest.fixture
def win(tmp_path):
    m = Model()
    m.dimstyles = X.StyleBookEx()
    m.apply_dimstyle = lambda ids=None, name=None: sum(1 for i in (ids if ids is not None else list(m.entities))
                                                        if m.dimstyles.apply_to_entity(m.entities[i], name))
    w = types.SimpleNamespace(model=m, commands=CM(m))
    w.cli = w.commands.cli
    C.install(w, str(tmp_path / "lib.json"))
    return w


def run(w, text):
    w.commands.start("DSTYLE " + text)
    return w.cli.lines


def last(w): return w.cli.lines[-1]


def test_install_idempotent_and_passthrough(win):
    first = win.commands.start
    C.install(win, None)
    assert win.commands.start is first
    win.commands.start("LINE")
    assert win.cli.lines == [] and win.commands.cancelled == 0


def test_list_show_fields(win):
    m = win.model
    eid = m.dimension("aligned", (0, 0), (10, 0), (5, 3), 10.0)
    m.dimstyles.apply_to_entity(m.entities[eid], "TOPO_BR")
    run(win, "LIST")
    txt = "\n".join(win.cli.lines)
    assert "* PADRAO" in txt and "TOPO_BR" in txt and "em uso: 1" in txt
    win.cli.lines.clear()
    run(win, "SHOW topo_br")
    txt = "\n".join(win.cli.lines)
    assert "embutido" in txt and "decimal_sep" in txt and "'" in txt
    win.cli.lines.clear()
    run(win, "FIELDS")
    assert any(l.startswith("arrow_first") and "tick" in l for l in win.cli.lines)
    run(win, "SHOW zzz")
    assert "inexistente" in last(win)


def test_new_mod_set_save_and_undo_stack(win, tmp_path):
    run(win, "NEW Meu TOPO_BR")
    assert "criado" in last(win) and win.model.dimstyles.get("Meu").decimal_sep == ","
    run(win, 'MOD Meu text_height=3,5 arrow_first=tick font="Segoe UI" text_bold=sim')
    st = win.model.dimstyles.get("Meu")
    assert (st.text_height, st.arrow_first, st.font, st.text_bold) == (3.5, "tick", "Segoe UI", True)
    assert "alterado(s)" in last(win)
    n = len(win.commands.undo)
    run(win, "MOD Meu decimals=99")
    assert "entre 0 e 8" in last(win) and len(win.commands.undo) == n          # erro: nao fica entrada de undo
    run(win, "MOD Meu campo=1")
    assert "desconhecido" in last(win)
    run(win, "MOD Meu texto")
    assert "campo=valor" in last(win)
    run(win, "SET meu")
    assert win.model.dimstyles.current == "Meu"
    c = X.StyleBookEx()
    assert S.load_library(c, str(tmp_path / "lib.json"))["status"] == "ok" and c.current == "Meu" and c.get("Meu").font == "Segoe UI"


def test_copy_rename_delete_reset_diff(win):
    m = win.model
    run(win, "COPY TOPO_BR Copia")
    eid = m.dimension("aligned", (0, 0), (10, 0), (5, 3), 10.0)
    m.dimstyles.apply_to_entity(m.entities[eid], "Copia")
    run(win, "RENAME Copia Final")
    assert "1 cota" in last(win) and m.entities[eid].dim_style == "Final"
    run(win, "DELETE Final")
    assert "em uso" in last(win) and m.dimstyles.find("Final")
    run(win, "DELETE Final REPLACE ARQ_50")
    assert "excluido" in last(win) and m.entities[eid].dim_style == "ARQ_50"
    run(win, "DELETE PADRAO")
    assert "nao pode" in last(win)
    run(win, "MOD TOPO_1000 text_height=9")
    run(win, "RESET TOPO_1000")
    assert m.dimstyles.get("TOPO_1000").text_height == 2.0
    run(win, "RESET Inexistente")
    assert "inexistente" in last(win)
    run(win, "DIFF PADRAO TOPO_BR")
    assert any("decimal_sep" in l for l in win.cli.lines[-8:])


def test_apply_all_and_selection(win):
    m = win.model
    a = m.dimension("aligned", (0, 0), (10, 0), (5, 3), 10.0)
    b = m.dimension("aligned", (0, 0), (20, 0), (5, 3), 20.0)
    m.line((0, 0), (1, 1))
    run(win, "APPLY TOPO_BR")
    assert "2 cota" in last(win) and m.entities[a].text == "10,00 m" and m.entities[b].dim_style == "TOPO_BR"
    assert win.commands.adapter.refreshed[-1] == [a, b]
    win.commands.adapter.selected = {a}
    run(win, "APPLY ARQ_TICK SEL")
    assert m.entities[a].dim_style == "ARQ_TICK" and m.entities[b].dim_style == "TOPO_BR"
    win.commands.adapter.selected = set()
    run(win, "APPLY SEL")
    assert "Nenhuma cota" in last(win)


def test_export_import_and_errors(win, tmp_path):
    p = str(tmp_path / "e.json")
    run(win, "NEW Meu")
    run(win, 'EXPORT "%s" Meu' % p)
    assert "Exportado" in last(win)
    run(win, 'IMPORT "%s"' % p)
    assert "Meu_2 (renomeado)" in last(win)
    run(win, 'IMPORT "%s" XYZ' % p)
    assert "modo" in last(win)
    run(win, 'IMPORT "%s"' % (tmp_path / "nao.json"))
    assert "erro" in last(win).lower() or "No such" in last(win) or "nao" in last(win).lower()
    run(win, "SAVE")
    assert "salva" in last(win)
    run(win, "LOAD")
    assert "Biblioteca: ok" in last(win)
    run(win, "BANANA")
    assert "desconhecido" in last(win)
    run(win, "")
    assert last(win).startswith("Uso: DSTYLE")
