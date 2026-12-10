import types

from core import via_sinal_diag as D


class It:
    def __init__(self, z=1.0, vis=True, w=10.0):
        self.z, self.vis, self.w = z, vis, w

    def isVisible(self):
        return self.vis

    def zValue(self):
        return self.z

    def sceneBoundingRect(self):
        return types.SimpleNamespace(width=lambda: self.w, height=lambda: 1.0)


def mkwin(ents, items, layers):
    m = types.SimpleNamespace(entities=ents, layers=layers, current_layer="0")
    cm = types.SimpleNamespace(started=[], cancelled=0)
    cm.start = cm.started.append
    cm.cancel = lambda silent=False: setattr(cm, "cancelled", cm.cancelled + 1)
    rebuilt = []
    ad = types.SimpleNamespace(items=items, rebuild=lambda: rebuilt.append(1))
    upd = []
    vp = types.SimpleNamespace(viewport=lambda: types.SimpleNamespace(update=lambda: upd.append(1)))
    lines = []
    win = types.SimpleNamespace(model=m, commands=cm, adapter=ad, viewport=vp, cli=types.SimpleNamespace(log=lines.append))
    return win, cm, lines, rebuilt, upd


def E(layer, kind="hatch", drawz=None):
    return types.SimpleNamespace(kind=kind, layer=layer, drawz=drawz)


def test_diag_reports_model_vs_scene_and_flags():
    ents = {1: E("VIA_PAVIMENTO"), 2: E("VIA_MEIOFIO_HACH"), 3: E("VIA_MEIOFIO_HACH"), 4: E("VIA_SH_LFO", drawz=-10000.0), 5: E("0", "line")}
    items = {1: [It(1.0)], 2: [], 4: [It(-10000.0, vis=False)]}
    layers = {"VIA_PAVIMENTO": types.SimpleNamespace(visible=True, locked=False, frozen=False), "VIA_MEIOFIO_HACH": types.SimpleNamespace(visible=False, locked=False, frozen=False)}
    win, cm, lines, rb, upd = mkwin(ents, items, layers)
    out = D.diagnostico(win)
    t = "\n".join(out)
    assert "entidades=5" in out[0] and "sim (3 ids)" in out[0]
    pav = next(x for x in out if x.startswith("VIA_PAVIMENTO"))
    assert "hachuras=1" in pav and "na_cena=1" in pav and "visiveis=1" in pav and "camada(visivel=True" in pav
    mf = next(x for x in out if x.startswith("VIA_MEIOFIO_HACH"))
    assert "hachuras=2" in mf and "na_cena=0" in mf and "visivel=False" in mf
    sh = next(x for x in out if x.startswith("VIA_SH_LFO"))
    assert "na_cena=1" in sh and "visiveis=0" in sh and "-10000" in sh
    assert "VIA_PAVIMENTO" in t and not any(x.startswith("0 ") for x in out[1:-1])


def test_diag_without_hatches_or_adapter_and_refresh():
    win, cm, lines, rb, upd = mkwin({}, None, {})
    out = D.diagnostico(win)
    assert "NAO ENCONTRADO" in out[0] and out[1] == "Nenhuma hachura no modelo."
    win.model.entities = {1: E("A")}
    assert D.refresh(win)[0].startswith("VIA SINAL REFRESH: cena reconstruida") and rb == [1] and upd == [1]
    win.adapter = types.SimpleNamespace()
    assert "sem rebuild" in D.refresh(win)[0]


def test_install_routes_only_its_commands_and_is_idempotent():
    win, cm, lines, rb, upd = mkwin({1: E("VIA_X")}, {1: [It()]}, {})
    D.install(win)
    D.install(win)
    cm.start("VIA  sinal   diag")
    assert any(l.startswith("VIA SINAL DIAG:") for l in lines) and cm.cancelled == 1 and cm.started == []
    cm.start("via sinal refresh")
    assert rb == [1]
    cm.start("VIA SINAL A1")
    cm.start("LINE")
    assert cm.started == ["VIA SINAL A1", "LINE"]
    win.adapter.rebuild = lambda: 1 / 0
    n = len(lines)
    cm.start("VIA SINAL REFRESH")
    assert "erro" in lines[-1] and len(lines) == n + 1
