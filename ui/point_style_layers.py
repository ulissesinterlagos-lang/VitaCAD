from __future__ import annotations
import sys
import traceback

from core import cogo as C

SUBS = {"LAYER", "LAYERS", "CAMADA", "CAMADAS"}
NAMES = {"POINTSTYLE", "PTSTYLE", "DDPTYPE", "ESTILOPONTO"}


def point_layers(model):
    # {camada: {"ids": [...], "visivel": bool, "congelada": bool, "travada": bool}} das camadas que contem CogoPoints
    out = {}
    for e in C.point_entities(model):
        d = out.get(e.layer)
        if d is None:
            lay = getattr(model, "layers", {}).get(e.layer)
            d = out[e.layer] = {"ids": [], "existe": lay is not None, "visivel": True if lay is None else bool(getattr(lay, "visible", True)),
                                "congelada": False if lay is None else bool(getattr(lay, "frozen", False)),
                                "travada": False if lay is None else bool(getattr(lay, "locked", False))}
        d["ids"].append(e.id)
    return out


def hidden_layers(model):
    return {n: d for n, d in point_layers(model).items() if not d["visivel"] or d["congelada"]}


def drawn_count(win):
    items = getattr(win.adapter, "items", {}) or {}
    pts = C.point_entities(win.model)
    return sum(1 for e in pts if items.get(e.id)), len(pts)


def layer_lines(win):
    out = []
    for n, d in sorted(point_layers(win.model).items()):
        st = []
        if not d["visivel"]:
            st.append("DESLIGADA")
        if d["congelada"]:
            st.append("CONGELADA")
        if d["travada"]:
            st.append("travada")
        out.append("  camada de pontos %s: %d ponto(s)%s" % (n, len(d["ids"]), " [" + ", ".join(st) + "]" if st else " [visivel]"))
    n, total = drawn_count(win)
    out.append("  pontos com simbolo na cena: %d de %d%s" % (n, total, "  <-- NENHUM ponto esta desenhado" if total and not n else ""))
    return out


def warning_lines(win):
    h = hidden_layers(win.model)
    if not h:
        return []
    total = sum(len(d["ids"]) for d in h.values())
    return ["ATENCAO: %d ponto(s) estao em camada desligada/congelada (%s) e por isso NAO sao desenhados. Digite POINTSTYLE LAYER para ligar." % (
        total, ", ".join(sorted(h)))]


def show_layers(win):
    h = hidden_layers(win.model)
    if not h:
        n, total = drawn_count(win)
        return ["POINTSTYLE LAYER: as camadas dos pontos ja estao visiveis (%d de %d ponto(s) desenhados)." % (n, total)]
    ids = []
    for name, d in h.items():
        lay = win.model.layers[name]
        lay.visible, lay.frozen = True, False
        ids += d["ids"]
    try:
        win.adapter.refresh(ids)
    except Exception as exc:
        sys.stderr.write(traceback.format_exc())
        return ["POINTSTYLE LAYER: camadas ligadas, mas a tela nao atualizou (%s); use REGEN." % exc]
    try:
        win.viewport.viewport().update()
    except Exception:
        pass
    n, total = drawn_count(win)
    return ["POINTSTYLE LAYER: camada(s) %s ligada(s); %d de %d ponto(s) desenhados agora." % (", ".join(sorted(h)), n, total)]


# ---------- roteamento direto dos pontos ----------
def _build_one_name(adapter):
    return C.find_attr(type(adapter), "buildone") or "_build_one"


def route_points(win, qt=None):
    # Faz o SceneAdapter desenhar CogoPoints diretamente com core.point_style.render_point, sem depender da cadeia de ganchos
    # (que no seu desenho nao estava chegando ao desenho dos pontos). Os demais tipos seguem o caminho normal.
    ad = win.adapter
    if getattr(ad, "_vc_route_points", False):
        return True
    from core import point_style as PS
    name = _build_one_name(ad)
    cls_fn = getattr(type(ad), name)
    if qt is None:
        from ui import cogo_install as CI
        qt = CI._qt()

    def build_one(e, pen, color):
        if C.is_point(e):
            return PS.render_point(ad, e, pen, color, qt)
        return cls_fn(ad, e, pen, color)
    setattr(ad, name, build_one)
    ad._vc_route_points = True
    return True


def trace(win):
    # Constroi o primeiro ponto passo a passo e diz onde para.
    out = ["  TRACE do primeiro ponto:"]
    ad = win.adapter
    pts = C.point_entities(win.model)
    if not pts:
        return out + ["   (sem pontos)"]
    e = pts[0]
    out.append("   adapter.model e win.model: %s | ponto no modelo do adapter: %s | is_visible: %s" % (
        getattr(ad, "model", None) is win.model, e.id in getattr(ad, "model", win.model).entities, win.model.is_visible(e)))
    n = _build_one_name(ad)
    fn = getattr(type(ad), n, None)
    out.append("   classe %s.%s: modulo=%s | instancia roteada: %s | tipo da entidade=%r" % (
        type(ad).__name__, n, getattr(fn, "__module__", "?"), bool(getattr(ad, "_vc_route_points", False)), getattr(e, "kind", None)))
    try:
        from core import point_style as PS
        from ui import cogo_install as CI
        out.append("   C.is_point=%s | State.enabled=%s" % (C.is_point(e), CI.State.enabled))
        before = PS.STATS["renders"]
        built = getattr(ad, "_build", None)
        items = built(e) if built else None
        out.append("   _build devolveu %s item(ns); chamadas ao desenho de ponto: +%d" % (None if items is None else len(items), PS.STATS["renders"] - before))
        for it in items or []:
            try:
                ad.scene.removeItem(it)
            except Exception:
                pass
    except Exception as exc:
        out.append("   ERRO no trace: %s: %s" % (type(exc).__name__, exc))
        out += ["   " + ln for ln in traceback.format_exc().strip().splitlines()[-3:]]
    return out


def install(win):
    try:
        mgr = getattr(win, "point_style", None)
        if mgr is None:
            return False
        if getattr(mgr, "_layers_installed", False):
            return True
        mgr._layers_installed = True
        o_report, o_diag = mgr.report, mgr.diag
        routed = False
        try:
            routed = route_points(win)
            mgr.refresh_points()
        except Exception:
            sys.stderr.write(traceback.format_exc())

        def report():
            out = o_report()
            return out[:1] + warning_lines(win) + out[1:]

        def diag():
            return o_diag() + layer_lines(win) + trace(win)
        mgr.report, mgr.diag = report, diag
        cm = win.commands
        prev = cm.start

        def start(token, _p=prev):
            parts = str(token or "").split()
            if len(parts) >= 2 and parts[0].upper() in NAMES and parts[1].upper() in SUBS:
                cm.cancel(silent=True)
                for ln in show_layers(win):
                    win.cli.log(ln)
                return
            _p(token)
        cm.start = start
        for ln in warning_lines(win):
            win.cli.log(ln)
        if routed:
            n, total = drawn_count(win)
            win.cli.log("Point Style: desenho direto dos pontos ligado (%d de %d ponto(s) com simbolo na cena)." % (n, total))
        return True
    except Exception:
        try:
            sys.stderr.write(traceback.format_exc())
        except BaseException:
            pass
        print("VitaCAD: diagnostico de camadas do Point Style indisponivel")
        return False
