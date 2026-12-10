"""VitaCAD - via_sinal_diag: diagnostico das hachuras da via (VIA SINAL DIAG) e redesenho completo (VIA SINAL REFRESH).

VIA SINAL DIAG     por camada VIA_*: quantas hachuras existem no MODELO, quantas tem item na CENA, quantas estao visiveis, z, caixa, estado da camada.
VIA SINAL REFRESH  reconstroi todos os itens da cena a partir do modelo (adapter.rebuild). Nao altera o modelo.
Nao desenha nem apaga nada. Instalar por ultimo (embrulho mais externo).
"""
import math
import sys
import traceback


def _call(obj, name, default=None):
    fn = getattr(obj, name, None)
    if not callable(fn):
        return default
    try:
        return fn()
    except Exception:
        return default


def _flags(model, nome):
    L = getattr(model, "layers", None)
    lay = L.get(nome) if isinstance(L, dict) else None
    return tuple(getattr(lay, a, None) for a in ("visible", "locked", "frozen"))


def diagnostico(win):
    model, ad = win.model, getattr(win, "adapter", None)
    itens = getattr(ad, "items", None)
    out = ["VIA SINAL DIAG: camada atual=%s; entidades=%d; adaptador com itens=%s" % (
        getattr(model, "current_layer", "?"), len(model.entities), "sim (%d ids)" % len(itens) if isinstance(itens, dict) else "NAO ENCONTRADO")]
    por = {}
    for eid, e in model.entities.items():
        if getattr(e, "kind", None) == "hatch":
            por.setdefault(str(getattr(e, "layer", "?")), []).append((eid, e))
    if not por:
        out.append("Nenhuma hachura no modelo.")
    for lay in sorted(por):
        lst = por[lay]
        com_item = visiveis = 0
        zs, dz, larg = [], set(), []
        for eid, e in lst:
            its = itens.get(eid) if isinstance(itens, dict) else None
            if its:
                com_item += 1
                if any(_call(it, "isVisible", True) for it in its):
                    visiveis += 1
                for it in its:
                    z = _call(it, "zValue")
                    if z is not None:
                        zs.append(float(z))
                    r = _call(it, "sceneBoundingRect")
                    if r is not None:
                        w, h = _call(r, "width", 0.0), _call(r, "height", 0.0)
                        larg.append(w if (w is not None and math.isfinite(w)) else float("nan"))
            dz.add(getattr(e, "drawz", None))
        v, lk, fz = _flags(model, lay)
        out.append("%-22s hachuras=%-4d na_cena=%-4d visiveis=%-4d z=%s drawz=%s largura_max=%s camada(visivel=%s travada=%s congelada=%s)" % (
            lay, len(lst), com_item, visiveis,
            ("%g..%g" % (min(zs), max(zs))) if zs else "-", ",".join(sorted(str(x) for x in dz)),
            ("%.3g" % max(larg)) if larg else "-", v, lk, fz))
    out.append("Leitura: hachuras>0 e na_cena=0 -> a cena nao recebeu os itens (tente VIA SINAL REFRESH); na_cena>0 e visiveis=0 -> item oculto; z muito negativo/drawz -> ordem de desenho; camada(visivel=False) -> camada oculta.")
    return out


def refresh(win):
    ad = getattr(win, "adapter", None)
    fn = getattr(ad, "rebuild", None)
    if not callable(fn):
        return ["VIA SINAL REFRESH: adaptador sem rebuild()."]
    fn()
    vp = getattr(win, "viewport", None)
    v = _call(vp, "viewport") if vp is not None else None
    if v is not None:
        _call(v, "update")
    return ["VIA SINAL REFRESH: cena reconstruida a partir do modelo (%d entidades)." % len(win.model.entities)]


def install(win):
    try:
        cm = win.commands
        if getattr(cm, "_vc_sinal_diag", False):
            return
        cm._vc_sinal_diag = True
        prev = cm.start

        def start(token, _p=prev):
            t = " ".join((token or "").strip().upper().split())
            fn = diagnostico if t == "VIA SINAL DIAG" else refresh if t == "VIA SINAL REFRESH" else None
            if fn is None:
                return _p(token)
            cm.cancel(silent=True)
            try:
                lines = fn(win)
            except Exception as exc:
                sys.stderr.write(traceback.format_exc())
                lines = ["%s: erro (%s: %s) - veja o console." % (t, type(exc).__name__, exc)]
            for ln in lines:
                win.cli.log(ln)
        cm.start = start
        win.cli.log("VIA SINAL DIAG e VIA SINAL REFRESH disponiveis.")
    except Exception as exc:
        sys.stderr.write(traceback.format_exc())
        print("VitaCAD: via_sinal_diag indisponivel:", exc)
