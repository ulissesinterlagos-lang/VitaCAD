"""llm_safety: sem Qt, travas do backend e reentrancia do assistente."""
import threading

from assistant import backend, llm_safety, prompts, runtime, tools
from model.cad_model_ext import CADModelEx as Model

llm_safety.register()


class _Llm:
    def __init__(self):
        self.kw = None

    def create_completion(self, **kw):
        self.kw = kw
        return {"choices": [{"text": '{"tool": "drawing_stats", "args": {}}'}]}


def test_decide_ok_and_records_time():
    be = backend.LlamaBackend()
    be.llm = _Llm()
    call, err = be.decide("s", "u", tools.TOOLS)
    assert err is None and call["tool"] == "drawing_stats" and be.last_seconds >= 0


def test_decide_refuses_while_previous_attempt_is_finishing():
    be = backend.LlamaBackend()
    be.llm = _Llm()
    lock = be.__dict__.setdefault("_infer_lock", threading.Lock())
    lock.acquire()
    try:
        call, err = be.decide("s", "u", tools.TOOLS)
    finally:
        lock.release()
    assert call is None and "finalizando" in err


def test_ask_does_not_reenter():
    m = Model()

    class _A:
        selected = set()

        def add(self, e):
            pass

    class _C:
        def push_undo(self):
            pass

        def pop_undo(self):
            pass

    class _S:
        active_command = None

    a = runtime.Assistant(m, _A(), _C(), object(), _S())
    a._busy = True
    d = a.ask("estatistica do desenho")
    assert not d.ok and "Aguarde" in d.message
    a._busy = False
    assert a.ask("estatistica do desenho").ok and a._busy is False


def test_cancel_exception_maps_to_message(monkeypatch):
    be = backend.LlamaBackend()
    be.llm = _Llm()

    def boom(fn, title="", cancel=None):
        raise llm_safety.Cancelled()

    monkeypatch.setattr(llm_safety, "run_in_thread", boom)
    call, err = be.decide("s", "u", tools.TOOLS)
    assert call is None and err == "cancelado pelo usuario"
    assert be.profile["use_grammar"] in (True, False)


def test_validator_still_catches_underscore_rules():
    assert llm_safety.validate_gbnf(prompts.build_grammar(tools.TOOLS)) == []
    assert llm_safety.validate_gbnf('root ::= a_b\na_b ::= "x"\n')
