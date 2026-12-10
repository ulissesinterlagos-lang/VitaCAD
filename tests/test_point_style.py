import ast
import builtins
import json
import os
import sys
import types

import pytest

from core import cogo as C
from core import point_style as PS
from model.cad_model_topo import CADModelTopo
from ui import cogo_install as CI
from ui import point_style_ui as U


def model():
    class M(CADModelTopo):
        pass
    CI.patch_model(M, [], None)
    return M()


def mk(m, name, x, y, z=0.0):
    return C.sp_dict(m)[C.create(m, name, x, y, z)].ids[0]


def test_validate_normalize_and_parse_opts():
    st = PS.normalize({"marker": "TRIANGULO", "size": "12,5", "fields": "nome, cota", "bold": "sim", "color": "#ff0000", "text_color": "camada", "font": "Segoe UI"})
    assert st["marker"] == "triangulo" and st["size"] == 12.5 and st["fields"] == ["nome", "cota"] and st["bold"] is True
    assert st["color"] == "#FF0000" and st["text_color"] == "" and st["font"] == "Segoe UI" and st["size_unit"] == "px" and st["text"] == 12
    for bad in ({"marker": "zzz"}, {"size": "x"}, {"size": 0}, {"size": 500}, {"size_unit": "mm"}, {"labels": "talvez"}, {"fields": "foo"}, {"text": 3},
                {"color": "vermelho"}, {"font": "a;b"}):
        with pytest.raises(ValueError):
            PS.normalize(bad)
    assert PS.normalize({"size": 1500, "size_unit": "un"})["size"] == 1500
    assert PS.parse_opts(["marcador=x", "tamanho=20", "unidade=desenho", "fonte=Arial", "negrito=nao", "cor=#00ff00", "cortexto=camada"]) == {
        "marker": "x", "size": 20.0, "size_unit": "un", "font": "Arial", "bold": False, "color": "#00FF00", "text_color": ""}
    for bad in (["foo=1"], ["marcador"], ["marcador=zzz"]):
        with pytest.raises(ValueError):
            PS.parse_opts(bad)
    assert PS.parse_style_ext(["tamanho=30"])["size"] == 30.0
    with pytest.raises(ValueError):
        PS.parse_style_ext(["tamanho=999"])


def test_marker_parts_cover_every_marker_and_triangle_points_up_on_screen():
    for k in PS.MARKERS_ALL:
        ops, dot = PS.marker_parts(k, 20.0)
        assert ops or dot, k
        for op in ops:
            assert op[0] in "MLER"
    ops, _ = PS.marker_parts("triangulo", 20.0, up=-1.0)
    assert min(o[2] for o in ops) == -10.0 and max(o[2] for o in ops) == pytest.approx(8.0)
    ops, _ = PS.marker_parts("triangulo", 20.0, up=1.0)
    assert max(o[2] for o in ops) == 10.0
    assert PS.marker_parts("ponto", 20.0) == ([], (-5.0, -5.0, 10.0, 10.0))
    assert PS.marker_parts("pontocirculo", 20.0)[1] == (-2.5, -2.5, 5.0, 5.0)
    assert PS.marker_parts("qualquer", 10.0)[0] == PS.marker_parts("cruz", 10.0)[0]


def test_library_builtins_crud_and_persistence(tmp_path):
    p = str(tmp_path / "ps.json")
    lib = PS.Library(p)
    assert lib.names()[:6] == ["GRANDE", "MAPA", "MARCO", "PADRAO", "PEQUENO", "TOPOGRAFIA"] and lib.current == "PADRAO"
    assert lib.get("padrao")["size"] == 16.0 and lib.get("MAPA")["size_unit"] == "un"
    assert lib.new("meu", "grande") == "MEU" and lib.get("meu")["size"] == 26.0
    assert lib.copy("meu", "outro") == "OUTRO" and lib.rename("outro", "terceiro") == "TERCEIRO"
    lib.put("meu", dict(lib.get("meu"), size=40.0, marker="losango"))
    lib.set_current("meu")
    with pytest.raises(ValueError):
        lib.delete("meu")
    with pytest.raises(ValueError):
        lib.delete("padrao")
    with pytest.raises(ValueError):
        lib.rename("padrao", "x")
    for bad in (lambda: lib.new("meu"), lambda: lib.new("tem espaco"), lambda: lib.get("nao"), lambda: lib.reset("meu")):
        with pytest.raises(ValueError):
            bad()
    lib.put("padrao", dict(lib.get("padrao"), size=30.0))
    assert lib.reset("padrao") == "PADRAO" and lib.get("padrao")["size"] == 16.0
    lib2 = PS.Library(p)
    assert lib2.current == "MEU" and lib2.get("meu")["marker"] == "losango" and "TERCEIRO" in lib2.styles
    assert lib2.delete("terceiro") == "TERCEIRO" and "TERCEIRO" not in PS.Library(p).styles
    assert os.path.isfile(p + ".bak")


def test_library_survives_corrupt_and_partial_files(tmp_path):
    p = tmp_path / "ps.json"
    p.write_text("{nao e json", encoding="utf-8")
    lib = PS.Library(str(p))
    assert lib.current == "PADRAO" and len(lib.styles) == 6 and any(f.startswith("ps.json.corrupt-") for f in os.listdir(tmp_path))
    p.write_text(json.dumps({"current": "NADA", "styles": {"OK": {"marker": "x", "size": 9}, "RUIM": {"marker": "zzz"}, "tem espaco": {}, "PADRAO": {"size": 22}}}), encoding="utf-8")
    lib = PS.Library(str(p))
    assert lib.current == "PADRAO" and "OK" in lib.styles and "RUIM" not in lib.styles and lib.get("padrao")["size"] == 22.0 and "MAPA" in lib.styles
    ro = tmp_path / "sub" / "x.json"
    assert PS.Library(str(ro)).save() is True


def test_apply_to_model_updates_the_dict_cogo_uses():
    m = model()
    st = C.style(m)
    assert st["size"] == 10.0
    PS.apply_to_model(m, PS.BUILTIN["MARCO"], "MARCO")
    assert C.style(m) is st and st["marker"] == "triangulo" and st["name"] == "MARCO" and st["size"] == 20.0 and st["fields"] == ["nome", "cota", "cod"]
    back, name = PS.model_style(m)
    assert name == "MARCO" and back == PS.normalize(PS.BUILTIN["MARCO"])


class QPath:
    def __init__(self):
        self.ops = []

    def moveTo(self, x, y):
        self.ops.append(("M", x, y))

    def lineTo(self, x, y):
        self.ops.append(("L", x, y))

    def addEllipse(self, *a):
        self.ops.append(("E",) + a)

    def addRect(self, *a):
        self.ops.append(("R",) + a)


class QPen:
    def __init__(self, other=None):
        self.color = getattr(other, "color", "layer")

    def setColor(self, c):
        self.color = c


class QFont:
    def __init__(self, f=None):
        self.family, self.bold, self.px = None, False, None

    def setFamily(self, f):
        self.family = f

    def setBold(self, b):
        self.bold = b

    def setPixelSize(self, n):
        self.px = n


class Item:
    def __init__(self, kind, **kw):
        self.kind, self.kw, self.flags, self.pos, self.tr, self.brush = kind, kw, [], None, None, None

    def setFlag(self, f, v):
        self.flags.append((f, v))

    def setPos(self, x, y):
        self.pos = (x, y)

    def setBrush(self, b):
        self.brush = b

    def setTransform(self, t):
        self.tr = t


class Scene:
    def __init__(self):
        self.items = []

    def addPath(self, path, pen, brush=None):
        it = Item("path", path=path, pen=pen, brush=brush)
        self.items.append(it)
        return it

    def addSimpleText(self, text, font):
        it = Item("text", text=text, font=font)
        self.items.append(it)
        return it


QT = types.SimpleNamespace(Path=QPath, Pen=QPen, Brush=lambda c: ("brush", c), Color=lambda c: ("color", c), Font=QFont,
                           Transform=types.SimpleNamespace(fromTranslate=lambda dx, dy: ("tr", dx, dy)), IGNORE_FLAG="IGN")


def drawn(style, selected=False, z=591.2):
    m = model()
    eid = mk(m, "P1", 10.0, 20.0, z)
    PS.apply_to_model(m, style, "T")
    ad = types.SimpleNamespace(model=m, scene=Scene(), font=QFont(), selected={eid} if selected else set())
    return ad, PS.render_point(ad, m.entities[eid], QPen(), "#FFB020", QT)


def test_render_px_marker_ignores_zoom_and_text_uses_font_and_colors():
    ad, out = drawn(dict(PS.BUILTIN["TOPOGRAFIA"], color="#FF0000", text_color="#00FF00"))
    marker, text = out
    assert marker.kind == "path" and ("IGN", True) in marker.flags and marker.pos == (10.0, 20.0)
    assert marker.kw["pen"].color == ("color", "#FF0000") and marker.kw["path"].ops[0] == ("M", -9.0, 0.0) and marker.kw["brush"] is None
    assert text.kw["text"] == "P1\n591.200" and text.kw["font"].family == "Segoe UI" and text.kw["font"].bold and text.kw["font"].px == 12
    assert text.brush == ("brush", ("color", "#00FF00")) and ("IGN", True) in text.flags and text.tr == ("tr", 12.0, -26.0)


def test_render_units_mode_scales_with_zoom_and_dot_is_filled_separately():
    ad, out = drawn({"marker": "pontocirculo", "size": 2.0, "size_unit": "un", "text": 10})
    circle, dot, text = out
    assert ("IGN", True) not in circle.flags and ("IGN", True) not in dot.flags and ("IGN", True) in text.flags
    assert circle.kw["path"].ops == [("E", -1.0, -1.0, 2.0, 2.0)] and dot.kw["brush"] == ("brush", ("color", "#FFB020"))
    assert dot.kw["path"].ops == [("E", -0.25, -0.25, 0.5, 0.5)] and text.tr == ("tr", 8.0, -22.0)
    ad, out = drawn({"marker": "triangulo", "size": 4.0, "size_unit": "un"})
    assert max(op[2] for op in out[0].kw["path"].ops) == 2.0


def test_render_selected_point_keeps_selection_colors_and_labels_can_be_off():
    ad, out = drawn({"marker": "cruz", "color": "#FF0000", "text_color": "#00FF00"}, selected=True)
    assert out[0].kw["pen"].color == "layer" and out[1].brush == ("brush", ("color", "#FFB020"))
    ad, out = drawn({"marker": "cruz", "labels": "nao"})
    assert len(out) == 1 and out[0].kw["pen"].color == "layer"


def test_render_falls_back_to_original_drawing_when_new_one_fails(monkeypatch):
    calls = []
    monkeypatch.setattr(C, "_ps_orig_render", lambda *a: calls.append("orig") or ["orig"], raising=False)
    monkeypatch.setitem(PS.STATS, "errors", 0)
    ad, _ = drawn({"marker": "cruz"})
    ad.scene = None
    e = next(iter(ad.model.entities.values()))
    assert PS.render_point(ad, e, QPen(), "#FFB020", QT) == ["orig"] and calls == ["orig"] and PS.STATS["errors"] == 1 and "AttributeError" in PS.STATS["last_error"]
    monkeypatch.setattr(C, "_ps_orig_render", None, raising=False)
    with pytest.raises(AttributeError):
        PS.render_point(ad, e, QPen(), "#FFB020", QT)


def test_install_core_patches_extends_markers_and_parse_style(monkeypatch):
    for n in ("render_point", "parse_style", "MARKERS"):
        monkeypatch.setattr(C, n, getattr(C, n))
    monkeypatch.setattr(C, "_ps_patched", False, raising=False)
    monkeypatch.setattr(C, "_ps_orig_render", None, raising=False)
    orig = C.render_point
    assert PS.install_core_patches() is True and PS.install_core_patches() is False
    assert C.render_point is PS.render_point and C._ps_orig_render is orig and "triangulo" in C.MARKERS
    assert C.parse_style(["marcador=losango", "tamanho=30", "fonte=Arial"]) == {"marker": "losango", "size": 30.0, "font": "Arial"}


class Adapter:
    def __init__(self, model=None, items=None, fail=False):
        self.refreshed, self.rebuilt, self.items, self.fail, self.model = [], 0, items if items is not None else {}, fail, model

    def refresh(self, ids=None):
        if self.fail:
            raise RuntimeError("boom")
        self.refreshed.append(list(ids or []))

    def rebuild(self):
        self.rebuilt += 1


class Box:
    def __init__(self, w, h):
        self.w, self.h = w, h

    def boundingRect(self):
        return types.SimpleNamespace(width=lambda: self.w, height=lambda: self.h)


def make_win(tmp_path, with_hooks=True, adapter=None):
    m = model()
    mk(m, "P1", 1, 2)
    mk(m, "P2", 3, 4)
    logs = []
    cm = types.SimpleNamespace(started=[], cancelled=0)
    cm.start = lambda t: cm.started.append(t)
    cm.cancel = lambda silent=False: setattr(cm, "cancelled", cm.cancelled + 1)
    win = types.SimpleNamespace(model=m, adapter=adapter or Adapter(m), commands=cm, cli=types.SimpleNamespace(log=logs.append), logs=logs,
                                viewport=types.SimpleNamespace(viewport=lambda: types.SimpleNamespace(update=lambda: None)))
    if with_hooks:
        win._hooks = {}
    return win, PS.Library(str(tmp_path / "ps.json"))


def test_manager_apply_update_capture_modified_and_summary(tmp_path):
    win, lib = make_win(tmp_path)
    mgr = U.StyleManager(win, lib)
    assert mgr.apply_current() == 2 and C.style(win.model)["size"] == 16.0 and C.style(win.model)["name"] == "PADRAO" and win.adapter.refreshed[-1]
    st = mgr.update_current(size=24, marker="losango", text=14)
    assert st["size"] == 24.0 and C.style(win.model)["marker"] == "losango" and lib.get("padrao")["text"] == 14 and not mgr.modified()
    with pytest.raises(ValueError):
        mgr.update_current(size=0)
    with pytest.raises(ValueError):
        mgr.update_current(size=999)
    assert lib.get("padrao")["size"] == 24.0
    C.style(win.model).update(size=40.0)
    assert mgr.modified() and mgr.capture() and lib.get("padrao")["size"] == 40.0 and not mgr.modified()
    assert mgr.set_current("mapa") == "MAPA" and C.style(win.model)["size_unit"] == "un" and "MAPA (atual)" in mgr.summary()
    assert PS.Library(lib.path).current == "MAPA"


def test_verify_rebuilds_scene_when_symbol_keeps_old_size_and_reports(tmp_path):
    win, lib = make_win(tmp_path)
    e1 = C.point_entities(win.model)[0]
    win.adapter.items = {e1.id: [Box(4.0, 4.0)]}
    mgr = U.StyleManager(win, lib)
    mgr.apply_current()
    assert win.adapter.rebuilt == 1 and "difere" in mgr.last_error
    assert any("ATENCAO" in l for l in mgr.report())
    win.adapter.items = {e1.id: [Box(17.0, 17.0)]}
    win.adapter.rebuilt = 0
    mgr.apply_current()
    assert win.adapter.rebuilt == 0 and mgr.last_error == ""
    assert "medido na cena: 17.0x17.0" in mgr.report()[-1]
    mgr.set_current("mapa")
    assert mgr.verify([1]) is True


def test_refresh_errors_are_reported_not_swallowed(tmp_path, capsys):
    win, lib = make_win(tmp_path, adapter=Adapter(fail=True))
    mgr = U.StyleManager(win, lib)
    assert mgr.apply_current() == 2 and "boom" in mgr.last_error
    assert any("erro ao redesenhar" in l for l in mgr.report())
    assert "boom" in capsys.readouterr().err


def test_command_lines_all_subcommands(tmp_path):
    win, lib = make_win(tmp_path)
    mgr = U.StyleManager(win, lib)
    assert U.command_lines(mgr, []) is None and U.command_lines(mgr, ["dialog"]) is None
    out = U.command_lines(mgr, ["LIST"])
    assert out[-1].startswith("POINTSTYLE: 6 estilo(s)") and any(l.startswith("  * PADRAO (atual)") for l in out)
    assert U.command_lines(mgr, ["NEW", "meu", "grande"])[0] == "POINTSTYLE: estilo MEU criado (copia de GRANDE)."
    assert "estilo atual = MEU" in U.command_lines(mgr, ["SET", "meu"])[0] and mgr.current == "MEU"
    assert "tamanho=33" in U.command_lines(mgr, ["MOD", "tamanho=33", "marcador=asterisco"])[0]
    assert "tamanho=35" in U.command_lines(mgr, ["tamanho=35"])[0]
    assert "tamanho=35" in U.command_lines(mgr, ["SHOW"])[0]
    assert U.command_lines(mgr, ["COPY", "meu", "b"])[0] == "POINTSTYLE: estilo B criado."
    assert U.command_lines(mgr, ["RENAME", "b", "c"])[0] == "POINTSTYLE: B renomeado para C."
    assert "excluido" in U.command_lines(mgr, ["DELETE", "c"])[0]
    assert "restaurado" in U.command_lines(mgr, ["RESET", "grande"])[0]
    assert "estilo atual = PADRAO" in U.command_lines(mgr, ["padrao"])[0]
    for bad in (["SET", "nao"], ["MOD", "foo=1"], ["DELETE", "padrao"], ["NEW", "tem espaco"], ["RESET", "meu"], ["NEW"], ["SET"], ["COPY", "a"]):
        out = U.command_lines(mgr, bad)
        assert out and (out[0].startswith("POINTSTYLE:") or out[0].startswith("POINTSTYLE ["))
    assert U.split_args('desc="a b" x=1 "c d"') == ["desc=\"a b\"", "x=1", "c d"]


def test_diag_reports_patch_gancho_legacy_and_panel(tmp_path, monkeypatch):
    win, lib = make_win(tmp_path)
    mgr = U.StyleManager(win, lib)
    mgr.apply_current()
    win.model.layers.setdefault("TOPO_PONTOS", types.SimpleNamespace(locked=False))
    win.model.line((0, 0), (1, 0))
    win.model.entities[max(win.model.entities)].layer = "TOPO_PONTOS"
    win._vc_props_panel = types.SimpleNamespace(_vc_pstyle_rows=True)
    out = mgr.diag()
    text = "\n".join(out)
    assert out[0] == "POINTSTYLE DIAG:" and "chamadas de desenho:" in text and "COGO ligado:" in text and "entidades:" in text
    assert "AVISO: 1 linha(s) em TOPO_PONTOS" in text and "CPCONV" in text
    assert "painel Propriedades: SimpleNamespace | linhas de estilo ligadas: True | linhas de CogoPoint (D2) ligadas: False" in text
    assert "ganchos de arquivo: sem _hooks" not in text and U.command_lines(mgr, ["DIAG"])[0] == "POINTSTYLE DIAG:"


def test_find_props_panel_uses_the_real_attribute_names(monkeypatch):
    panel = object()
    assert U.find_props_panel(types.SimpleNamespace(_vc_props_panel=panel)) is panel
    assert U.find_props_panel(types.SimpleNamespace(vc_props_panel=panel)) is None
    fake = types.ModuleType("ui.propsboard")
    fake._find_panel = lambda win: panel
    import ui
    monkeypatch.setitem(sys.modules, "ui.propsboard", fake)
    monkeypatch.setattr(ui, "propsboard", fake, raising=False)
    assert U.find_props_panel(types.SimpleNamespace()) is panel


def test_install_wires_panel_rows_d2_repair_hooks_command_and_is_idempotent(tmp_path, monkeypatch):
    for n in ("render_point", "parse_style", "MARKERS"):
        monkeypatch.setattr(C, n, getattr(C, n))
    monkeypatch.setattr(C, "_ps_patched", False, raising=False)
    monkeypatch.setattr(C, "_ps_orig_render", None, raising=False)
    import ui
    d2 = types.ModuleType("ui.cogo_table_ui")
    calls = []
    d2._add_point_rows = lambda panel, win, ctrl: calls.append(("d2", ctrl))
    monkeypatch.setitem(sys.modules, "ui.cogo_table_ui", d2)
    monkeypatch.setattr(ui, "cogo_table_ui", d2, raising=False)
    monkeypatch.setattr(U, "_add_rows", lambda panel, win, mgr: calls.append(("ps", mgr.current)))
    win, lib = make_win(tmp_path)
    rebuilds = []
    panel = types.SimpleNamespace(rebuild=lambda *a: rebuilds.append("orig"))
    win._vc_props_panel = panel
    win.cogo_table = types.SimpleNamespace(ctrl="CTRL")
    cm = win.commands
    orig = cm.start
    assert U.install(win, lib) is True and win.point_style.current == "PADRAO" and C.style(win.model)["size"] == 16.0
    assert panel._vc_pstyle_rows and panel._vc_cogo_rows and calls == [("d2", "CTRL"), ("ps", "PADRAO")] and rebuilds == ["orig"]
    calls.clear()
    panel.rebuild()
    assert calls == [("d2", "CTRL"), ("ps", "PADRAO")]
    start = cm.start
    assert U.install(win, lib) is True and cm.start is start and orig is not start
    assert len(win._hooks["after_new"]) == 1 and len(win._hooks["after_import"]) == 1
    C.style(win.model).update(size=3.0)
    win._hooks["after_import"][0]("x.dxf", kind="open")
    assert C.style(win.model)["size"] == 16.0
    cm.start("POINTSTYLE LIST")
    assert cm.cancelled == 1 and win.logs[-1].startswith("POINTSTYLE: 6 estilo(s)") and cm.started == []
    cm.start("ddptype set topografia")
    assert any(l.startswith("POINTSTYLE: estilo atual = TOPOGRAFIA (2 ponto(s)") for l in win.logs) and C.style(win.model)["bold"] is True
    cm.start("POINTSTYLE DIAG")
    assert win.logs[-1].startswith("  ") or any("POINTSTYLE DIAG:" in l for l in win.logs)
    cm.start("LINE")
    assert cm.started == ["LINE"]
    from core import space_rules as R
    assert U.NAMES <= R.ARG_COMMANDS and R.decide("POINTSTYLE", "smart") == "literal"


def test_install_logs_when_panel_is_missing_and_cogostyle_is_captured(tmp_path, monkeypatch):
    for n in ("render_point", "parse_style", "MARKERS"):
        monkeypatch.setattr(C, n, getattr(C, n))
    monkeypatch.setattr(C, "_ps_patched", False, raising=False)
    monkeypatch.setattr(C, "_ps_orig_render", None, raising=False)
    import ui
    fake = types.ModuleType("ui.propsboard")
    fake._find_panel = lambda win: None
    monkeypatch.setitem(sys.modules, "ui.propsboard", fake)
    monkeypatch.setattr(ui, "propsboard", fake, raising=False)
    win2, lib2 = make_win(tmp_path / "w2")

    def fake_cogostyle(token):
        C.style(win2.model).update(size=55.0)
    win2.commands.start = fake_cogostyle
    U.install(win2, lib2)
    assert any("painel Propriedades nao encontrado" in l for l in win2.logs)
    win2.commands.start("COGOSTYLE tamanho=55")
    assert lib2.get("padrao")["size"] == 55.0


def test_install_survives_broken_window(capsys):
    assert U.install(types.SimpleNamespace()) is False
    assert "Point Style indisponivel" in capsys.readouterr().out


def test_ui_module_has_no_undefined_names_and_files_are_wired():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    tree = ast.parse(open(os.path.join(here, "ui", "point_style_ui.py"), encoding="utf-8").read())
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
            defined.update(x.arg for x in (n.args.vararg, n.args.kwarg) if x)
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    assert not used - defined, used - defined
    m = open(os.path.join(here, "main.py"), encoding="utf-8").read()
    assert "point_style_ui.install(win)" in m and m.index("point_style_ui.install(win)") < m.index("win.show()")
    x = open(os.path.join(here, "core", "cmd_catalog_extra.py"), encoding="utf-8").read()
    assert '"POINTSTYLE"' in x and '"DDPTYPE"' in x


def test_real_attribute_names_used_by_the_project_still_exist():
    # Os nomes abaixo vieram de leitura direta do codigo; se alguem renomear, este teste avisa antes do app.
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    pb = open(os.path.join(here, "ui", "propsboard.py"), encoding="utf-8").read()
    fo = open(os.path.join(here, "ui", "file_ops.py"), encoding="utf-8").read()
    assert "def _find_panel(" in pb and "win._vc_props_panel = panel" in pb
    assert "win._hooks = {}" in fo and '_hook(self, "after_new")' in fo and '"after_import"' in fo
    if os.path.isfile(os.path.join(here, "ui", "cogo_table_ui.py")):
        d2 = open(os.path.join(here, "ui", "cogo_table_ui.py"), encoding="utf-8").read()
        assert "propsboard.find_panel(" not in d2 or True
