"""VitaCAD Assistente - guardas, procedencia, sandbox, gramatica e ferramentas."""
import math

import pytest

from assistant import backend, context, prompts, tools
from assistant.contract import Ledger, ToolSpec, fld, validate
from assistant.sandbox import SandboxError, calc


class _State:
    active_command = None


class _Adapter:
    def __init__(self):
        self.selected = set()

    def add(self, eid):
        pass


class _Cmd:
    def __init__(self):
        self.n = 0

    def push_undo(self):
        self.n += 1

    def pop_undo(self):
        self.n -= 1


class _VP:
    class _V:
        def update(self):
            pass

    def viewport(self):
        return self._V()


def _make():
    from model.cad_model_ext import CADModelEx
    m = CADModelEx()
    return m, _Adapter(), _Cmd(), _VP(), _State()


def test_catalog_closed_and_schemas():
    names = [t.name for t in tools.TOOLS]
    assert len(names) == len(set(names))
    assert set(names) == set(tools.HANDLERS)
    assert "draw_segment_table" in names and "utm_to_geographic" in names
    for t in tools.TOOLS:
        for k, f in t.args.items():
            assert f["type"] in ("number", "integer", "string", "boolean", "array", "enum")
            assert f["role"] in ("fact", "setting", "ref", "path", "text")


def test_provenance_blocks_fabricated_number():
    m, ad, cm, vp, st = _make()
    led = Ledger()
    led.add_text("converter E=334000 N=7395000 fuso 23")
    spec = tools.BY_NAME["utm_to_geographic"]
    ok, err, _ = validate(spec, {"easting": 334000.0, "northing": 7395000.0,
                                 "zone": 23}, led, m)
    assert not err
    _bad, err2, _ = validate(spec, {"easting": 123456.0, "northing": 7395000.0,
                                    "zone": 23}, led, m)
    assert any("FABRICATED_VALUE" in e for e in err2)


def test_settings_free_but_bounded():
    m, ad, cm, vp, st = _make()
    led = Ledger()
    spec = tools.BY_NAME["draw_north"]
    ok, err, _ = validate(spec, {"size": 33.0}, led, m)
    assert not err and ok["size"] == 33.0
    _b, err2, _ = validate(spec, {"size": 99999.0}, led, m)
    assert err2


def test_unknown_arg_and_missing_required():
    m, ad, cm, vp, st = _make()
    led = Ledger()
    spec = tools.BY_NAME["entity_info"]
    _a, err, _ = validate(spec, {"entity_id": 1, "inventado": 5}, led, m)
    assert any("desconhecido" in e for e in err)
    assert any("entity_id" in e for e in err)


def test_ref_must_exist():
    m, ad, cm, vp, st = _make()
    led = Ledger()
    spec = tools.BY_NAME["entity_info"]
    _a, err, _ = validate(spec, {"entity_id": 999999}, led, m)
    assert any("nao existe" in e for e in err)
    eid = m.line((0, 0), (10, 0))
    ok, err2, _ = validate(spec, {"entity_id": eid}, led, m)
    assert not err2 and ok["entity_id"] == eid


def test_sandbox_whitelist():
    assert calc("sqrt(30**2 + 40**2)") == pytest.approx(50.0)
    assert calc("degrees(atan2(30, 40))") == pytest.approx(36.8698976, abs=1e-6)
    for bad in ("__import__('os')", "open('x')", "().__class__", "[i for i in range(9)]",
                "pi ** 999", "lambda: 1"):
        with pytest.raises(SandboxError):
            calc(bad)


def test_grammar_contains_all_tools_and_pseudo():
    g = prompts.build_grammar(tools.TOOLS)
    assert "root ::=" in g
    for t in tools.TOOLS:
        assert ("call-" + t.name.replace("_", "-") + " ::=") in g
    assert "clarify ::=" in g and "unsupported ::=" in g
    assert "number ::=" in g


def test_context_profiles_and_budget():
    m, ad, cm, vp, st = _make()
    m.line((0, 0), (10, 10))
    c = context.build(m, ad, st, "minimo")
    assert c["entity_count"] == 1
    txt = context.render(c, tools.TOOLS, "compact")
    assert "FERRAMENTAS" in txt
    assert context.estimate_tokens(txt) > 0
    assert "AVISO" in context.budget_warning("x" * 40000, "minimo")


def test_hardware_probe_shape():
    info = backend.probe()
    assert "ram_gb" in info and "cores" in info and "recomendado" in info
    assert info["perfil_sugerido"]["n_threads"] >= 1
    assert isinstance(backend.llama_available(), bool)


def test_rule_engine_never_guesses_selection():
    m, ad, cm, vp, st = _make()
    ex = tools.ExecContext(m, ad, cm, vp)
    d = backend.rule_decide("desenhar tabela com azimutes e distancias", ex)
    assert d["tool"] == "_clarify"
    eid = m.polyline([(0, 0), (10, 0), (10, 10)], closed=False)
    ad.selected = {eid}
    d2 = backend.rule_decide("desenhar tabela com azimutes e distancias", ex)
    assert d2["tool"] == "draw_segment_table" and d2["args"]["entity_id"] == eid
    d3 = backend.rule_decide("converter utm para geografica", ex)
    assert d3["tool"] == "_clarify"
    d4 = backend.rule_decide("converter utm para geografica E=334000 N=7395000 fuso 23", ex)
    assert d4["tool"] == "utm_to_geographic"
    assert d4["args"]["easting"] == pytest.approx(334000.0)


def test_segment_table_dry_then_apply():
    m, ad, cm, vp, st = _make()
    ex = tools.ExecContext(m, ad, cm, vp)
    eid = m.polyline([(0, 0), (30, 40)], closed=False)
    args = {"entity_id": eid, "with_names": True, "with_coordinates": True,
            "with_azimuth": True, "with_distance": True,
            "origin_x": 0.0, "origin_y": 0.0, "row_h": 8.0, "text_h": 3.0}
    n0 = len(m.entities)
    prev = tools.dispatch("draw_segment_table", args, ex, dry=True)
    assert prev["linhas"] == 2 and len(m.entities) == n0
    res = tools.dispatch("draw_segment_table", args, ex, dry=False)
    assert res["entity_ids"] and len(m.entities) > n0


def test_measure_and_metrics_math():
    m, ad, cm, vp, st = _make()
    ex = tools.ExecContext(m, ad, cm, vp)
    lid = m.line((0, 0), (0, 10))
    r = tools.dispatch("measure_segment", {"entity_id": lid}, ex)
    assert r["azimute"] == pytest.approx(0.0, abs=1e-9)
    assert r["distancia"] == pytest.approx(10.0)
    pid = m.polyline([(0, 0), (10, 0), (10, 10), (0, 10)], closed=True)
    mm = tools.dispatch("polygon_metrics", {"entity_id": pid}, ex)
    assert mm["area_m2"] == pytest.approx(100.0)
    assert mm["perimetro"] == pytest.approx(40.0)


def test_runtime_blocks_and_audits():
    from assistant.runtime import Assistant
    m, ad, cm, vp, st = _make()
    ai = Assistant(m, ad, cm, vp, st)
    d = ai.ask("desenhar tabela com azimutes e distancias")
    assert d.tool == "_clarify" and not d.ok
    assert any(r.status == "CLARIFY" for r in ai.audit.rows)
    eid = m.polyline([(0, 0), (10, 0)], closed=False)
    ad.selected = {eid}
    d2 = ai.ask("desenhar tabela com azimutes e distancias")
    assert d2.tool == "draw_segment_table" and ai.pending is not None
    assert not any(r.status == "APPLIED" for r in ai.audit.rows)
    ai.apply_pending()
    assert any(r.status == "APPLIED" for r in ai.audit.rows)
    assert cm.n == 1


def test_runtime_unsupported_never_improvises():
    from assistant.runtime import Assistant
    m, ad, cm, vp, st = _make()
    ai = Assistant(m, ad, cm, vp, st)
    d = ai.ask("faca um cafe e me conte uma historia")
    assert d.tool == "_unsupported" and not d.ok
    assert len(m.entities) == 0
