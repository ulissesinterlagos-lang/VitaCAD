"""VitaCAD - trafego_diag: diagnóstico do módulo de tráfego (TRAFEGO DIAG) e refresh (TRAFEGO REFRESH).
Instalar por último (embrulho mais externo de cm.start).
"""
import sys
import traceback
from typing import Any, Callable, Optional


def _call(obj: Any, name: str, default=None):
    fn = getattr(obj, name, None)
    if not callable(fn):
        return default
    try:
        return fn()
    except Exception:
        return default


def diagnostico(win) -> list[str]:
    model = win.model
    ad = getattr(win, "adapter", None)
    itens = getattr(ad, "items", None)
    
    out = [
        "TRAFEGO DIAG:",
        f"  Entidades no modelo: {len(model.entities)}",
        f"  Adaptador com itens: {'sim (%d ids)' % len(itens) if isinstance(itens, dict) else 'NÃO ENCONTRADO'}",
        f"  Camada atual: {getattr(model, 'current_layer', '?')}",
    ]
    
    # Verifica entidades relacionadas a tráfego
    trafego_entities = {}
    for eid, e in model.entities.items():
        kind = getattr(e, "kind", None)
        layer = str(getattr(e, "layer", "?"))
        if kind and ("trafego" in layer.lower() or "sweep" in layer.lower() or "semaforo" in layer.lower()):
            trafego_entities.setdefault(layer, []).append((eid, e))
    
    if trafego_entities:
        out.append("  Entidades de tráfego por camada:")
        for lay, lst in sorted(trafego_entities.items()):
            com_item = visiveis = 0
            for eid, e in lst:
                its = itens.get(eid) if isinstance(itens, dict) else None
                if its:
                    com_item += 1
                    if any(_call(it, "isVisible", True) for it in its):
                        visiveis += 1
            out.append(f"    {lay}: {len(lst)} entidades, na_cena={com_item}, visiveis={visiveis}")
    else:
        out.append("  Nenhuma entidade de tráfego detectada nas camadas conhecidas.")
    
    # Verifica módulo trafego carregado
    try:
        import model.trafego as T
        out.append("  model.trafego: CARREGADO")
        out.append(f"    DVU tabelada: {len(T.DVU_M)} velocidades")
        out.append(f"    Veículos DNIT: {len(T.VEICULOS_DNIT)} categorias")
        out.append(f"    Veículos especiais: {len(T.VEICULOS_ESPECIAIS)}")
        out.append(f"    Atrito longitudinal: {len(T.ATRITO_LONGITUDINAL)} pontos tabelados")
    except Exception as e:
        out.append(f"  model.trafego: ERRO AO IMPORTAR ({e})")
    
    # Verifica command_manager
    cm = getattr(win, "commands", None)
    if cm:
        out.append(f"  CommandManager: OK (start={cm.start.__name__ if hasattr(cm.start, '__name__') else 'wrapped'})")
        if hasattr(cm, "_vc_trafego_installed"):
            out.append(f"  TRAFEGO instalado: {cm._vc_trafego_installed}")
        if hasattr(cm, "_vc_trafego_diag_installed"):
            out.append(f"  TRAFEGO DIAG instalado: {cm._vc_trafego_diag_installed}")
    
    out.append("Leitura: use TRAFEGO REFRESH para reconstruir a cena se houver entidades sem itens visuais.")
    return out


def refresh(win) -> list[str]:
    ad = getattr(win, "adapter", None)
    fn = getattr(ad, "rebuild", None)
    if not callable(fn):
        return ["TRAFEGO REFRESH: adaptador sem rebuild()."]
    fn()
    vp = getattr(win, "viewport", None)
    v = _call(vp, "viewport") if vp is not None else None
    if v is not None:
        _call(v, "update")
    return [f"TRAFEGO REFRESH: cena reconstruída a partir do modelo ({len(win.model.entities)} entidades)."]


def install(win):
    try:
        cm = win.commands
        if getattr(cm, "_vc_trafego_diag_installed", False):
            return
        cm._vc_trafego_diag_installed = True
        
        prev = cm.start
        
        def start(token, _p=prev):
            t = " ".join((token or "").strip().upper().split())
            fn = diagnostico if t == "TRAFEGO DIAG" else refresh if t == "TRAFEGO REFRESH" else None
            if fn is None:
                return _p(token)
            cm.cancel(silent=True)
            try:
                lines = fn(win)
            except Exception as exc:
                sys.stderr.write(traceback.format_exc())
                lines = [f"{t}: erro ({type(exc).__name__}: {exc}) - veja o console."]
            for ln in lines:
                win.cli.log(ln)
        
        cm.start = start
        win.cli.log("TRAFEGO DIAG e TRAFEGO REFRESH disponíveis.")
    except Exception as exc:
        sys.stderr.write(traceback.format_exc())
        print("VitaCAD: trafego_diag indisponível:", exc)