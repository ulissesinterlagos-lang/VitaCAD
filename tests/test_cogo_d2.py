import ast
import builtins
import math
import os
import types

import pytest

from core import cogo as C
from core import cogo_cmd as K
from core import cogo_table as T
from model.cad_model_topo import CADModelTopo
from ui import cogo_install as CI
from ui import cogo_table_ui as U


def fresh(patched=True):
    class M(CADModelTopo):
        pass
    if patched:
        CI.patch_model(M, [], None)
    return M()


def add(m, name, x, y, z=0.0, code="", desc=""):
    return C.sp_dict(m)[C.create(m, name, x, y, z, code, desc)].ids[0]


def sample():
    m = fresh()
    ids = {n: add(m, n, x, y, z, c, d) for n, x, y, z, c, d in (("P2", 10, 20, 590.5, "POSTE", "poste 2"), ("P10", 30, 40, 600.0, "MARCO", "marco"),
                                                              ("A", 5, 5, 0.0, "", ""), ("P1", 1, 2, 601.25, "POSTE", "primeiro"))}
    return m, ids


# ------------------------------------------------------------ tabela, filtro, ordenacao, CSV
def test_rows_filter_sort_and_csv():
    m, ids = sample()
    rs = T.rows(m)
    assert [r["name"] for r in rs] == ["P2", "P10", "A", "P1"] and rs[0]["number"] == 1
    names = lambda rr: [r["name"] for r in rr]
    assert names(T.filter_rows(rs, "poste")) == ["P2", "P1"] and names(T.filter_rows(rs, "cod=MARCO")) == ["P10"]
    assert names(T.filter_rows(rs, "cota>=600")) == ["P10", "P1"] and names(T.filter_rows(rs, "numero=1:2")) == ["P2", "P10"]
    assert names(T.filter_rows(rs, "cod=po*")) == ["P2", "P1"] and names(T.filter_rows(rs, "cod!=POSTE")) == ["P10", "A"]
    assert names(T.filter_rows(rs, 'desc~"marco" cod=MARCO')) == ["P10"] and T.filter_rows(rs, "") == rs
    with pytest.raises(ValueError):
        T.parse_filter("foo=1")
    assert names(T.sort_rows(rs, "nome")) == ["A", "P1", "P2", "P10"] and names(T.sort_rows(rs, "cota", True)) == ["P1", "P10", "P2", "A"]
    assert names(T.sort_rows(rs, "numero")) == ["P2", "P10", "A", "P1"]
    with pytest.raises(ValueError):
        T.sort_rows(rs, "xx")
    C.set_attrs(m, "P2", attrs={"q": 1, "ratio": 8.5}, z_ortho=591.0)
    out = T.to_csv(T.rows(m), ";", ",").splitlines()
    assert out[0].startswith("numero;nome;este;norte;cota;cota_ortometrica;codigo;descricao;grupos;camada;a.q;a.ratio")
    assert out[1].startswith("1;P2;10,0000;20,0000;590,5000;591,0000;POSTE;poste 2;;") and out[1].endswith(";1;8,5000")


def test_write_csv_excel_bom(tmp_path):
    m, _ = sample()
    p = tmp_path / "p.csv"
    assert T.write_csv(str(p), T.rows(m)) == 4 and p.read_bytes().startswith(b"\xef\xbb\xbf")


# ------------------------------------------------------------ edicao
def test_edit_point_updates_record_and_is_atomic():
    m, ids = sample()
    ok, msg = T.edit_point(m, ids["P2"], name="BASE1", number=50, z="591,25", x=11.5, y="21", code="M", desc="marco de base", z_ortho="592.5", groups="a, b")
    assert ok and "name" in msg
    e = m.entities[ids["P2"]]
    assert e.points[0] == (11.5, 21.0) and e.cp["name"] == "BASE1" and e.cp["number"] == 50 and e.cp["z"] == pytest.approx(591.25)
    rec = C.sp_dict(m)["BASE1"]
    assert "P2" not in C.sp_dict(m) and (rec.x, rec.y, rec.z, rec.code, rec.desc, rec.number) == (11.5, 21.0, 591.25, "M", "marco de base", 50)
    assert e.cp["z_ortho"] == 592.5 and T.groups_of(e.cp) == ["A", "B"]
    before = (e.cp["name"], e.cp["number"], tuple(e.points[0]))
    for bad in ({"name": "A"}, {"name": "tem espaco"}, {"number": 2}, {"number": "x"}, {"z": "abc"}, {"groups": "ok, ruim!"}, {"foo": 1}, {}):
        ok, msg = T.edit_point(m, ids["P2"], **bad)
        assert not ok and msg
    assert (e.cp["name"], e.cp["number"], tuple(e.points[0])) == before
    ok, _ = T.edit_point(m, ids["P2"], name="BASE2", number=0)
    assert not ok and e.cp["name"] == "BASE1"
    assert T.edit_point(m, ids["P2"], z_ortho="")[0] and e.cp["z_ortho"] is None
    assert not T.edit_point(m, 9999, z=1)[0]


def test_edit_point_respects_locked_layer():
    m, ids = sample()
    m.layers[m.entities[ids["A"]].layer].locked = True
    ok, msg = T.edit_point(m, ids["A"], z=5)
    assert not ok and "bloqueada" in msg


# ------------------------------------------------------------ grupos
def test_groups_roundtrip_through_dxf_attrs():
    m, ids = sample()
    assert T.add_to_group(m, [ids["P2"], ids["P1"]], "postes") == 2 and T.add_to_group(m, [ids["P2"]], "POSTES") == 0
    assert T.add_to_group(m, [ids["P2"]], "x1") == 1 and T.group_counts(m) == {"POSTES": 2, "X1": 1}
    assert T.group_ids(m, "postes") == [ids["P2"], ids["P1"]]
    with pytest.raises(ValueError):
        T.add_to_group(m, [ids["P2"]], "ruim grupo")
    txt = C.dxf_inject("0\nSECTION\n2\nENTITIES\n0\nENDSEC\n0\nEOF\n", C.dxf_records(m))
    m2 = fresh()
    C.apply_dxf_points(m2, C.parse_dxf_points(txt))
    assert T.group_counts(m2) == {"POSTES": 2, "X1": 1}
    assert T.remove_from_group(m, [ids["P2"]], "postes") == 1 and T.delete_group(m, "postes") == 1 and T.group_counts(m) == {"X1": 1}


# ------------------------------------------------------------ pontos antigos
def legacy_model():
    m = fresh(patched=False)
    m.add_survey_point("A1", 10.0, 20.0, 590.5)
    m.add_survey_point("A2", 30.0, 40.0, 0.0, "POSTE", "x")
    m.add_survey_point("A10", 50.0, 60.0, 601.0)
    return m


def test_convert_legacy_from_records_and_from_saved_geometry():
    m = legacy_model()
    n0 = len(m.entities)
    assert {d["name"] for d in T.detect_legacy(m)} == {"A1", "A2", "A10"}
    res = T.convert_legacy(m)
    assert res["converted"] == 3 and len(res["removed"]) == n0 and len(C.point_entities(m)) == 3 and len(m.entities) == 3
    rs = {r["name"]: r for r in T.rows(m)}
    assert rs["A1"]["z"] == 590.5 and rs["A2"]["code"] == "POSTE" and [r["number"] for r in T.sort_rows(list(rs.values()), "nome")] == [1, 2, 3]
    assert T.detect_legacy(m) == []
    m = legacy_model()
    m.survey_points.clear()
    found = {d["name"]: d for d in T.detect_legacy(m)}
    assert set(found) == {"A1", "A2", "A10"} and found["A1"]["z"] == 590.5 and found["A10"]["z"] == 601.0 and found["A2"]["z"] == 0.0
    assert (found["A1"]["x"], found["A1"]["y"]) == pytest.approx((10.0, 20.0))
    res = T.convert_legacy(m)
    assert res["converted"] == 3 and res["renamed"] == 0 and {e.kind for e in m.entities.values()} == {"point"}
    assert T.convert_legacy(m)["converted"] == 0


def test_convert_legacy_unnamed_and_duplicate_names_get_new_names():
    m = legacy_model()
    m.survey_points.clear()
    for e in list(m.entities.values()):
        if e.kind == "text" and e.text == "A2":
            m.entities.pop(e.id)
    add(m, "A1", 99, 99)
    res = T.convert_legacy(m)
    names = sorted(r["name"] for r in T.rows(m))
    assert res["converted"] == 3 and res["renamed"] == 2 and len(set(names)) == 4 and "A1" in names and "A10" in names


def test_zoom_rect_has_minimum_size():
    assert T.zoom_rect([]) is None
    x, y, w, h = T.zoom_rect([{"x": 10.0, "y": 10.0}])
    assert w >= 20.0 and h >= 20.0 and x + w / 2 == pytest.approx(10.0)


# ------------------------------------------------------------ comandos (gerenciador falso com a mesma API do real)
class Sig:
    def __init__(self):
        self.fns = []

    def connect(self, f):
        self.fns.append(f)

    def disconnect(self, f):
        if f not in self.fns:
            raise TypeError("nao conectado")
        self.fns.remove(f)


class Pt:
    def __init__(self, x, y):
        self._x, self._y = float(x), float(y)

    def x(self):
        return self._x

    def y(self):
        return self._y


class Adapter:
    def __init__(self):
        self.selected, self.added, self.removed = set(), [], set()

    def set_selection(self, ids):
        self.selected = set(ids)

    def add(self, i):
        self.added.append(i)

    def remove(self, ids):
        self.removed |= set(ids)

    def refresh(self, ids=None):
        pass


class CM:
    def __init__(self, model):
        self.model, self.adapter = model, Adapter()
        self.cli = types.SimpleNamespace(lines=[], prompts=[], log=None, prompt=None, command_submitted=Sig(), cancel_requested=Sig())
        self.cli.log, self.cli.prompt = self.cli.lines.append, self.cli.prompts.append
        self.state = types.SimpleNamespace(base_point=None, active_command=None)
        self.state.begin_command = lambda n: setattr(self.state, "active_command", n)
        self.state.end_command = lambda: setattr(self.state, "active_command", None)
        self.zooms = []
        self.viewport = types.SimpleNamespace(units_per_pixel=0.1, point_clicked=Sig(), zoom_window=self.zooms.append)
        self._cmd, self._step, self._pts, self._sel = None, 0, [], set()
        self.undo, self.popped, self.original_start = 0, 0, []
        self.viewport.point_clicked.connect(self.on_point)
        self.cli.command_submitted.connect(self.submit)

    def start(self, token):
        self.original_start.append(token)

    def submit(self, text):
        t = (text or "").strip()
        if not t:
            self._confirm_command()
            return
        try:
            x, y = [float(v) for v in t.split(",")]
        except ValueError:
            self.cli.log("coordenada invalida")
            return
        self.on_point(Pt(x, y))

    def on_point(self, p):
        self.cli.log("original on_point")

    def push_undo(self):
        self.undo += 1

    def pop_undo(self):
        self.popped += 1

    def _confirm_command(self):
        pass

    def cancel(self, silent=False):
        self._finish(None if silent else "*Cancel*")

    def _finish(self, msg=None):
        self._cmd, self._step, self._pts, self._sel = None, 0, [], set()
        self.state.end_command()
        if msg:
            self.cli.log(msg)


def make(model=None):
    m = model or fresh()
    cm = CM(m)
    win = types.SimpleNamespace(commands=cm, model=m, adapter=cm.adapter, viewport=cm.viewport, cli=cm.cli, state=cm.state)
    K.install(win)
    return win, cm


def run(win, text):
    n = len(win.cli.lines)
    win.commands.start(text)
    return win.cli.lines[n:]


def test_cplist_filter_sort_csv_select_zoom(tmp_path):
    m, ids = sample()
    win, cm = make(m)
    out = run(win, "CPLIST cod=POSTE ORD=nome")
    assert out[-1] == "CPLIST: 2 de 4 ponto(s) | filtro: cod=POSTE" and "P1" in out[1] and "P2" in out[2]
    out = run(win, "CPLIST ORD=cota- MAX=1")
    assert "mostrando 1 de 4" in out[-2] and "P1" in out[1]
    out = run(win, "CPLIST cota>=600 SEL ZOOM")
    assert cm.adapter.selected == {ids["P10"], ids["P1"]} and len(cm.zooms) == 1 and out[-1] == "ZOOM aplicado."
    p = tmp_path / "saida"
    out = run(win, "CPLIST CSV=%s DEC=," % p)
    assert "4 ponto(s) gravado(s)" in out[0] and (tmp_path / "saida.csv").read_text(encoding="utf-8-sig").splitlines()[1].startswith("1;P2;10,0000")
    assert run(win, "CPLIST foo=1")[0].startswith("CPLIST: campo desconhecido")
    assert run(win, "CPLIST ORD=zz")[0].startswith("CPLIST: campo de ordenacao")
    assert cm._cmd is None


def test_cpedit_by_name_number_selection_and_errors():
    m, ids = sample()
    win, cm = make(m)
    out = run(win, 'CPEDIT P2 nome=BASE1 cota=591,5 desc="marco de base" cod=M grupos=A,B')
    assert out == ["CPEDIT: 1 ponto(s) alterado(s)."] and cm.undo == 1
    e = m.entities[ids["P2"]]
    assert (e.cp["name"], e.cp["z"], e.cp["desc"], e.cp["code"]) == ("BASE1", 591.5, "marco de base", "M") and T.groups_of(e.cp) == ["A", "B"]
    assert run(win, "CPEDIT #2 cota=1")[0] == "CPEDIT: 1 ponto(s) alterado(s)." and m.entities[ids["P10"]].cp["z"] == 1.0
    assert run(win, "CPEDIT BASE1")[1].startswith("CPEDIT <nome|#numero|SEL>")
    assert "nao encontrado" in run(win, "CPEDIT ZZZ cota=1")[0] and "campo invalido" in run(win, "CPEDIT P1 foo=1")[0]
    out = run(win, "CPEDIT P1 nome=A")
    assert "ja existe" in out[0] and cm.popped == 1
    cm.adapter.set_selection({ids["P1"], ids["A"]})
    assert run(win, "CPEDIT SEL cod=X")[-1] == "CPEDIT: 2 ponto(s) alterado(s)." and m.entities[ids["A"]].cp["code"] == "X"
    assert "so se aplica a um ponto" in run(win, "CPEDIT SEL nome=Q")[0]
    cm.adapter.set_selection(set())
    assert "nenhum ponto selecionado" in run(win, "CPEDIT SEL cod=X")[0]


def test_cpedit_without_arguments_picks_a_point_and_clears_pick_state():
    m, ids = sample()
    win, cm = make(m)
    run(win, "CPEDIT")
    assert cm._cmd == "CPEDIT" and "Select point to edit" in cm.cli.prompts[-1]
    cm.viewport.point_clicked.fns[-1](Pt(500, 500))
    assert "Selecione um CogoPoint" in cm.cli.lines[-1] and cm._cmd == "CPEDIT"
    cm.viewport.point_clicked.fns[-1](Pt(10.0, 20.0))
    assert cm.adapter.selected == {ids["P2"]} and cm._cmd is None and "CPEDIT P2 campo=valor" in cm.cli.lines[-1]
    assert cm.state.pick_only is False


def test_cpgroup_flows():
    m, ids = sample()
    win, cm = make(m)
    assert "nenhum grupo" in run(win, "CPGROUP")[0]
    assert "nenhum ponto na selecao" in run(win, "CPGROUP ADD postes")[0]
    assert run(win, "CPGROUP ADD postes cod=POSTE")[0] == "CPGROUP POSTES: 2 ponto(s) adicionado(s)."
    cm.adapter.set_selection({ids["A"]})
    assert run(win, "CPGROUP ADD outros SEL")[0].endswith("1 ponto(s) adicionado(s).") and cm.undo == 2
    assert run(win, "CPGROUP LIST")[-1] == "CPGROUP: 2 grupo(s)."
    out = run(win, "CPGROUP SEL postes ZOOM")
    assert cm.adapter.selected == {ids["P2"], ids["P1"]} and out[-1] == "ZOOM aplicado." and len(cm.zooms) == 1
    assert run(win, "CPGROUP SHOW postes")[-1].startswith("CPLIST: 2 de 4")
    assert run(win, "CPGROUP REMOVE postes numero=1")[0] == "CPGROUP POSTES: 1 ponto(s) removido(s)."
    assert "apagado" in run(win, "CPGROUP DELETE postes")[0] and T.group_counts(m) == {"OUTROS": 1}
    assert "grupo invalido" in run(win, "CPGROUP ADD ruim! cod=X")[0]
    assert run(win, "CPGROUP XYZ")[0].startswith("CPGROUP LIST |")


def test_cpconv_check_convert_and_report():
    m = legacy_model()
    m.survey_points.clear()
    win, cm = make(m)
    assert "3 ponto(s) antigo(s): A1, A2, A10" in run(win, "CPCONV CHECK")[0]
    out = run(win, "CPCONV")
    assert out[0].startswith("CPCONV: 3 ponto(s) convertido(s)") and cm.undo == 1 and len(cm.adapter.removed) > 0 and len(cm.adapter.added) == 3
    assert "nenhum ponto antigo" in run(win, "CPCONV")[0] and cm.undo == 1


def test_cpoint_session_clicks_options_and_typed_coordinates():
    win, cm = make(fresh())
    # Usa PREFIXO= para comportamento de prefixo com auto-numeração
    run(win, "CPOINT z=590 cod=POSTE prefixo=PT")
    assert cm._cmd == "CPOINT" and win.state.active_command == "CPOINT" and "<Z=590 COD=POSTE>" in cm.cli.prompts[-1]
    cm.viewport.point_clicked.fns[-1](Pt(1.0, 2.0))
    cm.cli.command_submitted.fns[-1]("10,20,5.5")
    cm.cli.command_submitted.fns[-1]("desc=marco novo")
    cm.cli.command_submitted.fns[-1]("30 40")
    rs = {r["name"]: r for r in T.rows(win.model)}
    assert set(rs) == {"PT", "PT1", "PT2"} and rs["PT"]["z"] == 590.0 and rs["PT1"]["z"] == 5.5 and rs["PT1"]["code"] == "POSTE"
    assert rs["PT2"]["desc"] == "marco novo" and rs["PT2"]["z"] == 590.0 and cm.undo == 3 and len(cm.adapter.added) >= 3
    cm.cli.command_submitted.fns[-1]("lixo")
    assert cm.cli.lines[-1] == "coordenada invalida" and cm._cmd == "CPOINT"
    cm.cli.command_submitted.fns[-1]("z=abc")
    assert "cota invalida" in cm.cli.lines[-1]
    cm.cli.command_submitted.fns[-1]("")
    assert cm._cmd is None and cm.cli.lines[-1] == "CPOINT: 3 ponto(s) criado(s)."
    run(win, "CPOINT")
    cm.viewport.point_clicked.fns[-1](Pt(7, 7))
    assert "P1" in {r["name"] for r in T.rows(win.model)}
    cm.cancel()
    assert cm.cli.lines[-1] == "*Cancel*"


def test_install_idempotent_passthrough_and_space_rules():
    win, cm = make(fresh())
    before = (cm.start, cm.on_point)
    K.install(win)
    assert (cm.start, cm.on_point) == before and len(cm.viewport.point_clicked.fns) == 1 and cm.on_point in cm.viewport.point_clicked.fns
    cm.start("LINE")
    assert cm.original_start == ["LINE"]
    cm.viewport.point_clicked.fns[-1](Pt(1, 1))
    assert cm.cli.lines[-1] == "original on_point"
    from core import space_rules as R
    assert K.ARG_NAMES <= R.ARG_COMMANDS and R.decide("CPLIST", "smart") == "literal"
    assert "indisponivel" in run(win, "CPTABLE")[0]


def test_install_survives_broken_window(capsys):
    K.install(types.SimpleNamespace())
    assert "indisponiveis" in capsys.readouterr().out


# ------------------------------------------------------------ controlador da tabela e janela
def ctrl_win():
    m, ids = sample()
    win, cm = make(m)
    return win, cm, ids, U.TableController(win)


def test_controller_filter_sort_edit_select_zoom_group_csv(tmp_path):
    win, cm, ids, c = ctrl_win()
    assert [r["name"] for r in c.refresh()] == ["P2", "P10", "A", "P1"] and c.total == 4
    assert [r["name"] for r in c.sort_by("name")] == ["A", "P1", "P2", "P10"] and [r["name"] for r in c.sort_by("name")] == ["P10", "P2", "P1", "A"]
    assert [r["name"] for r in c.set_filter("cod=POSTE")] == ["P2", "P1"] and not c.error
    c.set_filter("foo=1")
    assert c.error.startswith("campo desconhecido") and len(c.rows) == 4
    c.set_filter("")
    assert c.cell_text(c.rows[0], "z") == c.cell_text(c.rows[0], "z") and c.cell_text({"z_ortho": None}, "z_ortho") == ""
    ok, msg = c.edit(ids["P2"], "z", "595.5")
    assert ok and cm.undo == 1 and m_z(win, ids["P2"]) == 595.5
    ok, msg = c.edit(ids["P2"], "name", "P1")
    assert not ok and cm.popped == 1 and c.edit(ids["P2"], "layer", "x")[0] is False
    c.select([ids["A"]])
    assert cm.adapter.selected == {ids["A"]} and c.zoom([ids["A"]]) is True and len(cm.zooms) == 1
    assert c.group([ids["A"], ids["P1"]], "g1")[0] and c.group([ids["P1"]], "g1", remove=True)[1].startswith("1 ponto(s) removido(s)")
    assert c.group([ids["A"]], "ruim!")[0] is False
    path, n = c.export_csv(str(tmp_path / "t"))
    assert path.endswith(".csv") and n == 4 and os.path.getsize(path) > 50
    assert c.convert_legacy() == 0


def m_z(win, eid):
    return win.model.entities[eid].cp["z"]


def test_controller_converts_legacy_points():
    m = legacy_model()
    m.survey_points.clear()
    win, cm = make(m)
    c = U.TableController(win)
    assert c.convert_legacy() == 3 and cm.undo == 1 and len(c.rows) == 3


def test_ui_module_has_no_undefined_names_and_install_sets_opener():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    tree = ast.parse(open(os.path.join(here, "ui", "cogo_table_ui.py"), encoding="utf-8").read())
    defined = set(dir(builtins))
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            defined.add(n.name)
        if isinstance(n, ast.FunctionDef):
            a = n.args
            defined.update(x.arg for x in a.args + a.kwonlyargs + a.posonlyargs)
            defined.update(x.arg for x in (a.vararg, a.kwarg) if x)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            defined.update((x.asname or x.name).split(".")[0] for x in n.names)
        elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
            defined.add(n.id)
        elif isinstance(n, ast.ExceptHandler) and n.name:
            defined.add(n.name)
        elif isinstance(n, ast.Lambda):
            defined.update(x.arg for x in n.args.args)
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    assert not used - defined, used - defined
    win, cm = make(fresh())
    assert U.install(win) is True and win.cogo_table.ctrl is not None
    assert U.install(win) is True


def test_patch_files_are_wired():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    m = open(os.path.join(here, "main.py"), encoding="utf-8").read()
    assert "cogo_cmd.install(win)" in m and "cogo_table_ui.install(win)" in m and m.index("cogo_cmd.install(win)") < m.index("win.show()")
    x = open(os.path.join(here, "core", "cmd_catalog_extra.py"), encoding="utf-8").read()
    for k in K.NAMES:
        assert '"%s"' % k in x
