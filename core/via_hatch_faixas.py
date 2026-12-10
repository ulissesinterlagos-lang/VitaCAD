"""VitaCAD - via_hatch_faixas v4: hachura solida de MEIO-FIO e SARJETA no gerador de vias (VIA GERAR ... HATCH=ON).

Causa real do meio-fio sem hachura (lida em model/via_param.py): o poligono se chama MEIO_FIO_<lado> (com sublinhado); as versoes anteriores
procuravam MEIOFIO e nunca achavam. v4 ignora sublinhados na comparacao. Tambem usa model.current_layer (v1-v2 usavam currentlayer e falhavam),
cores com '#' (formato das camadas do VIA) e corrige o via_cmd._sincronizar (viewport e metodo: viewport().update()).
Os ids entram na lista devolvida (VIA APAGAR / REGERAR / desfazer tratam tudo junto). Em falha, a via sai como antes.
"""
import sys
import traceback

# Cores das camadas base do VIA (via_cmd.CAMADAS): MEIOFIO=#FF3B30, SARJETA=#00D3E0
FAIXAS = (("MEIOFIO", "MEIOFIO_HACH", "#FF3B30"), ("SARJETA", "SARJETA_HACH", "#00D3E0"))


def _norm(s):
    return str(s).replace("_", "").lower()


def _find(obj, name):
    for n in dir(obj):
        if _norm(n) == name:
            return n
    return None


def _layer(mod, model, nome, cor):
    fn = getattr(mod, _find(mod, "camada") or "", None)
    if callable(fn):
        try:
            return fn(model, nome, cor)
        except Exception:
            traceback.print_exc(file=sys.stderr)
    nm = "VIA_" + nome
    add = getattr(model, _find(model, "addlayer") or "", None)
    if callable(add) and nm not in getattr(model, "layers", ()):
        try:
            add(nm, cor)
        except TypeError:
            add(nm)
    return nm


def hachurar_faixas(mod, win, res, opts):
    """Cria os HATCH das faixas. Devolve (ids, contagem por faixa)."""
    model = win.model
    attr = _find(model, "currentlayer")
    if attr is None:
        raise AttributeError("modelo sem atributo de camada atual (current_layer)")
    novos, cont = [], {}
    polys = getattr(res, "poligonos", None) or {}
    prev = getattr(model, attr)
    try:
        for pn in sorted(polys):
            chave_pn = _norm(pn).upper()
            for chave, nome, cor in FAIXAS:
                if chave_pn.startswith(chave):
                    pts = [tuple(p) for p in polys[pn]]
                    if len(pts) < 3:
                        continue
                    setattr(model, attr, _layer(mod, model, nome, cor))
                    novos.append(model.hatch(pts, "SOLID", 45.0, 5.0))
                    cont[chave] = cont.get(chave, 0) + 1
    finally:
        setattr(model, attr, prev)
    return novos, cont


def _wrap(mod, orig):
    def desenhar(win, res, opts, *a, **k):
        ids = orig(win, res, opts, *a, **k)
        try:
            ligado = opts.get("hatch") if hasattr(opts, "get") else getattr(opts, "hatch", False)
            if ligado:
                extra, cont = hachurar_faixas(mod, win, res, opts)
                if isinstance(ids, list):
                    ids.extend(extra)
                elif extra:
                    ids = list(ids or []) + extra
                chaves = sorted(str(p) for p in (getattr(res, "poligonos", None) or {}))
                win.cli.log("VIA hachura das faixas: meio-fio %d, sarjeta %d (poligonos: %s)" % (cont.get("MEIOFIO", 0), cont.get("SARJETA", 0), ", ".join(chaves)))
        except Exception:
            traceback.print_exc(file=sys.stderr)
            try:
                win.cli.log("VIA hachura das faixas: falhou (veja o console).")
            except Exception:
                pass
        return ids
    desenhar._viahatch = True
    desenhar.__wrapped__ = orig
    return desenhar


def _sincronizar(win, ids):
    try:
        ad = getattr(win, "adapter", None)
        if ad is not None:
            for i in ids:
                ad.add(i)
        vp = getattr(win, "viewport", None)
        if vp is not None:
            v = vp.viewport() if callable(getattr(vp, "viewport", None)) else getattr(vp, "viewport", None)
            if v is not None and hasattr(v, "update"):
                v.update()
    except Exception:
        sys.stderr.write(traceback.format_exc())


def install(verbose=True):
    import importlib
    done = []
    for mn in ("core.via_cmd", "core.viacmd"):
        mod = sys.modules.get(mn)
        if mod is None:
            try:
                mod = importlib.import_module(mn)
            except Exception:
                continue
        name = _find(mod, "desenhar")
        fn = getattr(mod, name, None) if name else None
        if fn is not None and not getattr(fn, "_viahatch", False):
            setattr(mod, name, _wrap(mod, fn))
            done.append(mn + "." + name)
        sn = _find(mod, "sincronizar")
        sf = getattr(mod, sn, None) if sn else None
        if sf is not None and not getattr(sf, "_viahatch", False):
            _sincronizar._viahatch = True
            setattr(mod, sn, _sincronizar)
            done.append(mn + "." + sn)
    if verbose:
        print("VitaCAD VIA hachura de meio-fio/sarjeta ativa em:", ", ".join(done) if done else "NENHUM desenhar() encontrado")
    return done
