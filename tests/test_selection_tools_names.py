import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def read(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.is_file() else None


def test_names_used_by_selection_tools_exist_in_real_sources():
    cm = read("core/command_manager.py")
    if cm is None:
        import pytest
        pytest.skip("fontes reais nao encontradas")
    for n in ("def start", "def submit", "def on_point", "def on_selection", "def _confirm_command", "def _finish", "def cancel",
              "def _push_undo", "def pop_undo", "self._cmd", "self._sel", "self._step", "self._pts", "SELECT_CMDS"):
        assert n in cm, n
    ad = read("adapters/scene_adapter.py")
    for n in ("def _build", "def set_selection", "on_selection_changed", "self.selected", "def rebuild"):
        assert n in ad, n
    vp = read("cad_viewport.py")
    for n in ("point_clicked", "selection_requested", "units_per_pixel"):
        assert n in vp, n
    assert any("command_submitted" in f.read_text(encoding="utf-8", errors="ignore") for f in (ROOT / "ui").glob("*.py"))
