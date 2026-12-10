import types

import pytest

from core import dimstyle_mgr as M
from model import dimstyle_ext as X
from model.cad_model_fase3 import CADModelFase3


class Adapter:
    def __init__(self): self.refreshed, self.selected = [], set()
    def refresh(self, ids): self.refreshed.append(list(ids))


class CM:
    def __init__(self, model):
        self.adapter, self.model, self.undo = Adapter(), model, []
    def push_undo(self): self.undo.append(1)
    def pop_undo(self): self.undo.pop()


@pytest.fixture
def mgr():
    m = CADModelFase3()
    w = types.SimpleNamespace(model=m, commands=CM(m))
    saves = []
    mm = M.ManagerModel(w, saver=lambda book: saves.append(book.current))
    mm.saves = saves
    return mm


def dim(mgr, style=None, v=10.0):
    m = mgr.win.model
    eid = m.dimension("aligned", (0, 0), (v, 0), (5, 3), v)
    if style:
        m.dimstyles.apply_to_entity(m.entities[eid], style)
    return eid


def test_pending_edits_validate_and_preview_without_touching_book(mgr):
    assert mgr.set_field("TOPO_BR", "text_height", "3,5") is None
    assert mgr.is_dirty("topo_br") and mgr.is_dirty() and mgr.book.get("TOPO_BR").text_height == 2.0
    assert mgr.style_for_edit("TOPO_BR").text_height == 3.5
    assert "entre" in mgr.set_field("TOPO_BR", "decimals", 99)
    assert "desconhecido" in mgr.set_field("TOPO_BR", "xx", 1)
    assert mgr.style_for_edit("TOPO_BR").decimals == 2
    assert mgr.set_field("TOPO_BR", "text_height", 2.0) is None                 # voltou ao valor salvo: nao e mais pendente
    assert not mgr.is_dirty()
    mgr.set_field("TOPO_BR", "font", "Tahoma")
    mgr.discard("TOPO_BR")
    assert not mgr.is_dirty() and mgr.style_for_edit("TOPO_BR").font == "Arial"


def test_commit_applies_all_updates_dims_saves_once_undo(mgr):
    a = dim(mgr, "TOPO_BR")
    b = dim(mgr, "PADRAO")
    mgr.set_field("TOPO_BR", "decimals", 3)
    mgr.set_field("TOPO_BR", "arrow_first", "tick")
    mgr.set_field("PADRAO", "text_height", 4)
    res = mgr.commit()
    assert res["estilos"] == ["PADRAO", "TOPO_BR"] and res["cotas"] == 2 and res["aviso"] is None
    m = mgr.win.model
    assert m.dimstyles.get("TOPO_BR").arrow_first == "tick" and m.entities[a].text == "10,000 m" and m.entities[b].height == 4.0
    assert len(mgr.win.commands.undo) == 1 and len(mgr.saves) == 1 and not mgr.is_dirty()
    assert mgr.win.commands.adapter.refreshed and a in mgr.win.commands.adapter.refreshed[-1]
    assert mgr.commit() == {"estilos": [], "cotas": 0, "aviso": None}


def test_commit_without_updating_dims_and_save_error_reported(mgr):
    a = dim(mgr, "TOPO_BR")
    mgr.set_field("TOPO_BR", "decimals", 3)
    before = mgr.win.model.entities[a].text
    mgr._saver = lambda book: (_ for _ in ()).throw(OSError("disco cheio"))
    res = mgr.commit(update_dims=False)
    assert res["cotas"] == 0 and "disco cheio" in res["aviso"] and mgr.win.model.entities[a].text == before
    assert mgr.book.get("TOPO_BR").decimals == 3


def test_commit_all_or_nothing_on_failure(mgr, monkeypatch):
    mgr.set_field("TOPO_BR", "decimals", 3)
    mgr.set_field("PADRAO", "text_height", 4)
    orig = mgr.book.modify
    calls = []

    def flaky(name, /, **ch):
        calls.append(name)
        if len(calls) == 2:
            raise ValueError("falha simulada")
        return orig(name, **ch)
    monkeypatch.setattr(mgr.book, "modify", flaky)
    with pytest.raises(ValueError):
        mgr.commit()
    assert mgr.book.get("TOPO_BR").decimals == 2 and mgr.book.get("PADRAO").text_height == 2.5
    assert mgr.win.commands.undo == [] and mgr.is_dirty()


def test_new_copy_rename_delete_reset(mgr):
    st = mgr.new("Meu", "TOPO_BR")
    assert st.decimal_sep == "," and len(mgr.saves) == 1
    with pytest.raises(ValueError):
        mgr.new("meu")
    assert mgr.win.commands.undo == [1]                                         # a tentativa invalida nao deixa undo
    mgr.copy("Meu", "Meu2")
    a = dim(mgr, "Meu")
    mgr.set_field("Meu", "text_height", 7)
    assert mgr.rename("Meu", "Novo") == 1
    assert mgr.win.model.entities[a].dim_style == "Novo" and mgr.is_dirty("Novo") and not mgr.is_dirty("Meu2")
    mgr.commit()
    assert mgr.win.model.entities[a].height == 7.0
    with pytest.raises(ValueError):
        mgr.delete("Novo")
    assert mgr.delete("Novo", "TOPO_1000") == 1
    assert mgr.win.model.entities[a].dim_style == "TOPO_1000" and mgr.win.model.entities[a].height == 2.0
    mgr.set_field("ARQ_50", "text_height", 9)
    mgr.reset("ARQ_50")
    assert not mgr.is_dirty() and mgr.book.get("ARQ_50").text_height == 0.12
    with pytest.raises(ValueError):
        mgr.reset("Meu2")


def test_set_current_and_options(mgr):
    assert mgr.set_current("topo_br") == "TOPO_BR" and mgr.saves[-1] == "TOPO_BR"
    assert mgr.new_dims_enabled() is True
    mgr.set_new_dims_enabled(False)
    assert mgr.new_dims_enabled() is False
    mgr.settings.set(M.OPT_NEW, "false")
    assert mgr.new_dims_enabled() is False
    mgr.settings.set(M.OPT_NEW, "true")
    assert mgr.new_dims_enabled() is True


def test_apply_all_and_selected(mgr):
    a, b = dim(mgr), dim(mgr, v=20.0)
    mgr.win.model.line((0, 0), (1, 1))
    assert mgr.apply_all("TOPO_BR") == 2
    assert mgr.win.model.entities[a].dim_style == "TOPO_BR"
    mgr.win.commands.adapter.selected = {b}
    assert mgr.apply_selected("ARQ_TICK") == 1 and mgr.win.model.entities[a].dim_style == "TOPO_BR"
    mgr.win.commands.adapter.selected = set()
    n = len(mgr.win.commands.undo)
    assert mgr.apply_selected("ARQ_TICK") == 0 and len(mgr.win.commands.undo) == n


def test_import_export_roundtrip(mgr, tmp_path):
    import json
    p = str(tmp_path / "e.json")
    mgr.new("Meu", "TOPO_BR")
    mgr.export_file(p, ["Meu"])
    assert [s["name"] for s in json.load(open(p))["styles"]] == ["Meu"]
    res, warns = mgr.import_file(p, "rename")                                   # (resultado do merge, avisos)
    assert res == [("Meu_2", "renomeado")] and warns == []
