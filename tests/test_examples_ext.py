import pathlib

from test_extensions import make

EX = pathlib.Path(__file__).resolve().parent.parent / "extensions"


def test_startup_and_examples_load(tmp_path):
    h, cli, model, mgr, st = make(tmp_path)
    assert h.load_file(str(EX / "startup.py"))
    for f in sorted((EX / "exemplos").glob("*.py")):
        assert h.load_file(str(f)), f
    for c in ("LM", "LINHAMED", "SOMALIN", "RCENTRO"):
        assert h.has_command(c), c


def test_lm_and_somalin_and_rcentro(tmp_path):
    h, cli, model, mgr, st = make(tmp_path)
    for f in (EX / "exemplos").glob("*.py"):
        h.load_file(str(f))
    h.run("LM")
    h.feed_point((0, 0))
    h.feed_point((30, 40))
    kinds = sorted(e.kind for e in model.entities.values())
    assert kinds == ["line", "text"]
    assert any("50.000" in x for x in cli.lines)
    h.run("SOMALIN")
    h.feed_point((0, 0))
    h.feed_text("")
    h.feed_text("")
    assert any("1 objeto(s)" in x and "50.000" in x for x in cli.lines), cli.lines[-4:]
    n0 = len(model.entities)
    h.run("RCENTRO")
    h.feed_point((100, 100))
    h.feed_text("10")
    h.feed_text("6")
    h.feed_text("s")
    assert not h.active
    assert len(model.entities) == n0 + 3, (n0, cli.lines[-4:])
