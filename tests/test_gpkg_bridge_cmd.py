import os
import types

import pytest

from core import gpkg, gpkg_bridge_cmd as C, uid_ops
from model.cad_model_topo import CADModelTopo


class Cli:
    def __init__(self): self.lines = []
    def log(self, s): self.lines.append(s)


class Adapter:
    def __init__(self): self.added, self.removed, self.refreshed = [], [], []
    def add(self, i): self.added.append(i)
    def remove(self, ids): self.removed.append(list(ids))
    def refresh(self, ids=None): self.refreshed.append(list(ids or []))


class CM:
    def __init__(self):
        self.cli, self.adapter, self.started, self.cancelled, self.undo = Cli(), Adapter(), [], 0, []
    def start(self, t): self.started.append(t)
    def cancel(self, silent=False): self.cancelled += 1
    def push_undo(self): self.undo.append(1)
    def pop_undo(self): self.undo.pop()


@pytest.fixture
def win(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    m = CADModelTopo()
    uid_ops.install_stamping(m, lambda: "draw")
    w = types.SimpleNamespace(model=m, commands=CM())
    C.install(w)
    return w


def run(w, text):
    w.commands.start("GPKG " + text)


def txt(w): return "\n".join(w.commands.cli.lines)


def draw(w):
    m = w.model
    m.rect((0, 0), (10, 6))
    m.line((0, 10), (10, 10))
    m.arc((40, 0), (45, 5), (50, 0))
    m.text((1, 1), "Casa", 2.5)
    m.hatch([(0, 0), (4, 0), (4, 4)])


def test_install_idempotent_and_passthrough(win):
    first = win.commands.start
    C.install(win)
    assert win.commands.start is first
    for t in ("LINE", "GPKG", "GPKG INFO x", "gpkg new y 31983", "GPKGX EXPORT"):
        win.commands.start(t)
    assert win.commands.started == ["LINE", "GPKG", "GPKG INFO x", "gpkg new y 31983", "GPKGX EXPORT"] and win.commands.cancelled == 0


def test_export_creates_file_and_reports(win, tmp_path):
    draw(win)
    run(win, "EXPORT obra 31983")
    p = str(tmp_path / "obra.gpkg")
    assert os.path.isfile(p) and win.commands.cancelled == 1
    t = txt(win)
    assert "criado" in t and "vc_parcelas" in t and "hachura 1" in t and "perdas" in t and "EPSG 31983" in t
    with gpkg.GeoPackage.open(p) as g:
        assert g.count("vc_parcelas") == 1 and g.count("vc_limites") == 2 and g.count("vc_textos") == 1 and g.count("vc_vertices") == 4
        assert g.get_meta("default_srs_id") == "31983"
    win.commands.cli.lines.clear()
    run(win, "EXPORT obra.gpkg")
    assert "atualizado" in txt(win) and "atualizadas" in txt(win)
    win.commands.cli.lines.clear()
    run(win, "EXPORT obra 4674")
    assert "usa EPSG 31983" in txt(win)


def test_export_errors(win, tmp_path):
    run(win, "EXPORT vazio")
    assert "vazio" in txt(win) and not os.path.exists(str(tmp_path / "vazio.gpkg"))
    draw(win)
    run(win, "EXPORT")
    assert "faltou" in win.commands.cli.lines[-1]
    run(win, "EXPORT x EPSG:abc")
    assert "EPSG invalido" in win.commands.cli.lines[-1]
    run(win, "EXPORT y 5880")
    assert "desconhecido" in win.commands.cli.lines[-1] and not os.path.exists(str(tmp_path / "y.gpkg"))
    (tmp_path / "ruim.gpkg").write_bytes(b"nao sou sqlite")
    run(win, "EXPORT ruim")
    assert "nao e um banco" in win.commands.cli.lines[-1]


def test_sync_flag_and_no_epsg(win, tmp_path):
    draw(win)
    run(win, "EXPORT a")
    assert "CRS indefinido" in txt(win)
    win.model.erase([i for i, e in win.model.entities.items() if e.kind == "line"])
    run(win, "EXPORT a SYNC")
    with gpkg.GeoPackage.open(str(tmp_path / "a.gpkg")) as g:
        assert g.count("vc_limites") == 1


def test_previa_changes_nothing_and_import_applies_with_undo(win, tmp_path):
    draw(win)
    run(win, "EXPORT a 31983")
    other = CADModelTopo()
    uid_ops.install_stamping(other, lambda: "draw")
    win2 = types.SimpleNamespace(model=other, commands=CM())
    C.install(win2)
    run(win2, "PREVIA a")
    assert "PREVIA" in txt(win2) and "4 a aplicar" in txt(win2) and len(other.entities) == 0 and win2.commands.undo == []
    win2.commands.cli.lines.clear()
    run(win2, "IMPORT a")
    assert len(other.entities) == 4 and win2.commands.undo == [1] and "4 criada(s)" in txt(win2) and "UNDO" in txt(win2)
    assert sorted(win2.commands.adapter.added) == sorted(other.entities)
    assert {e.kind for e in other.entities.values()} == {"polyline", "line", "arc", "text"}
    win2.commands.cli.lines.clear()
    run(win2, "IMPORT a")
    assert "Nada a importar" in txt(win2) and len(win2.commands.undo) == 1
    run(win2, "IMPORT a APPEND")
    assert len(other.entities) == 8 and len(win2.commands.undo) == 2


def test_import_failure_pops_undo_and_missing_file(win, tmp_path, monkeypatch):
    draw(win)
    run(win, "EXPORT a 31983")
    other = CADModelTopo()
    win2 = types.SimpleNamespace(model=other, commands=CM())
    C.install(win2)
    monkeypatch.setattr(C.B, "apply_import", lambda *a, **k: (_ for _ in ()).throw(ValueError("falha simulada")))
    run(win2, "IMPORT a")
    assert "falha simulada" in txt(win2) and win2.commands.undo == []
    run(win2, "IMPORT nao_existe")
    assert "nao encontrado" in win2.commands.cli.lines[-1]
    run(win2, "PREVIA")
    assert "faltou" in win2.commands.cli.lines[-1]
