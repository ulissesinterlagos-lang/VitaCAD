"""VitaCAD - via_sinal_persist (Bloco IV-G): hook after_import para reaplicar VIA SINAL.
Instala gancho em win._hooks["after_import"] que reconstrói as marcas de sinalização.
"""
import sys
import traceback


def _hook_reaplicar_sinal(win, path, kind="open"):
    """Gancho executado após importação DXF/GPKG.
    Reaplica VIA SINAL para todas as vias que têm config 'sinal' salva.
    """
    try:
        model = win.model
        adapter = getattr(win, "adapter", None)
        
        if not hasattr(model, "vias") or not hasattr(model, "vias_secoes"):
            return
        
        vias = model.vias
        secs = model.vias_secoes
        
        if not vias:
            return
        
        # Verifica se há vias com sinalização para reaplicar
        vias_com_sinal = [n for n, d in vias.items() if d.get("sinal")]
        if not vias_com_sinal:
            return
        
        # Importa módulos necessários
        from model import via_param as V
        from model import via_sinal as S
        from core import via_cmd as C
        
        reaplicadas = 0
        for nome in vias_com_sinal:
            defn = vias[nome]
            cfg = defn.get("sinal")
            if not cfg:
                continue
            
            sec_dict = secs.get(defn.get("secao"))
            if sec_dict is None:
                win.cli.log(f"AVISO: Via {nome}: secao '{defn.get('secao')}' nao encontrada; sinalizacao nao reaplicada.")
                continue
            
            # Converter dict para objeto Secao
            sec = V.secao_de_dict(sec_dict)
            
            # Verifica se já existem marcas desenhadas (evita duplicação)
            existentes = model.via_sinal_ids.get(nome, []) if hasattr(model, "via_sinal_ids") else []
            existentes_vivas = [i for i in existentes if i in model.entities]
            if existentes_vivas:
                # Já reaplicado ou desenhado manualmente
                continue
            
            # Regenerar geometria da via
            res = V.gerar(
                defn["eixo"], sec,
                defn.get("raio", 0.0), defn.get("passo", 10.0),
                defn.get("lbo", 0.15), defn.get("alcas", True),
                defn.get("placas", True), defn.get("tipo", "urbana"),
                defn.get("placa_larg", 0.50), 1000.0, defn.get("afast")
            )
            
            # Garantir que cfg tem todas as chaves esperadas por S.marcas (defaults do configurar)
            cfg_completo = {
                "eixo": cfg.get("eixo", "LFO-1"),
                "lms": cfg.get("lms", "LMS-2"),
                "lbo": cfg.get("lbo", True),
                "lfo4": cfg.get("lfo4", False),
                "lco": cfg.get("lco", False),
                "mfr": cfg.get("mfr", False),
                "mfr_tipo": cfg.get("mfr_tipo", "URBANA"),
                "mfe": cfg.get("mfe", False),
                "mfe_tipo": cfg.get("mfe_tipo", "FLUXO"),
                "mfp": cfg.get("mfp", False),
                "mci": cfg.get("mci", False),
                "lre": cfg.get("lre", False),
                "ldp": cfg.get("ldp", False),
                "ftp": cfg.get("ftp", "OFF"),
                "lrv": cfg.get("lrv", False),
                "mcc": cfg.get("mcc", False),
                "mac": cfg.get("mac", False),
                "mae": cfg.get("mae", False),
                "mcf": cfg.get("mcf", False),
                "lca": cfg.get("lca", False),
                "zpa": cfg.get("zpa", False),
                "lpp": cfg.get("lpp", False),
                "mve": cfg.get("mve", False),
                "mer": cfg.get("mer", False),
                "setas": cfg.get("setas", "OFF"),
                "setas_tipo": cfg.get("setas_tipo", "URBANA"),
                "cad": cfg.get("cad"),
                "livre": cfg.get("livre", False),
                "ajustar": cfg.get("ajustar", False),
            }
            
            # Gerar marcas
            ms = S.marcas(res, sec, cfg_completo, defn.get("lbo", 0.15))
            
            # Desenhar marcas (cópia da lógica de via_sinal_cmd.desenhar)
            model.push_undo()
            old_layer = model.current_layer
            ids = []
            try:
                for m in ms:
                    if m.get("pendente") or m.get("zebrado"):
                        continue
                    model.current_layer = C._camada(model, S.CAMADA[m["tipo"]], S.COR[m["tipo"]])
                    for poly in m["poligonos"]:
                        ids.append(model.hatch(poly, "SOLID", 45.0, 5.0))
                    # ZPA (zebrado)
                    if m.get("zebrado"):
                        model.current_layer = C._camada(model, S.CAMADA["ZPA"], S.COR["ZPA"])
                        for poly in m["poligonos"]:
                            ids.append(model.hatch(poly, "LINES", m.get("angulo", 45.0), m.get("espacamento", 0.50)))
            finally:
                model.current_layer = old_layer
            
            # Atualizar via_sinal_ids
            if not hasattr(model, "via_sinal_ids"):
                model.via_sinal_ids = {}
            model.via_sinal_ids[nome] = ids
            
            # Sincronizar adaptador
            if adapter and hasattr(adapter, "add"):
                for i in ids:
                    adapter.add(i)
            
            reaplicadas += 1
            win.cli.log(f"VIA SINAL {nome}: {len(ids)} marcas reaplicadas automaticamente (após {kind}).")
        
        if reaplicadas > 0:
            # Atualizar viewport
            vp = getattr(win, "viewport", None)
            if vp:
                v = vp.viewport() if callable(getattr(vp, "viewport", None)) else getattr(vp, "viewport", None)
                if v and hasattr(v, "update"):
                    v.update()
            win.cli.log(f"VIA SINAL: {reaplicadas} via(s) com sinalização reaplicada(s) automaticamente.")
    
    except Exception as exc:
        sys.stderr.write(traceback.format_exc())
        try:
            win.cli.log(f"ERRO no hook VIA SINAL reaplicar: {type(exc).__name__}: {exc}")
        except Exception:
            pass


def install_hooks(win):
    """Instala o gancho after_import para reaplicação automática de VIA SINAL."""
    if not hasattr(win, "_hooks"):
        win._hooks = {}
    
    if "after_import" not in win._hooks:
        win._hooks["after_import"] = []
    
    # Evita duplicação
    if _hook_reaplicar_sinal not in win._hooks["after_import"]:
        win._hooks["after_import"].append(_hook_reaplicar_sinal)
        try:
            win.cli.log("VIA SINAL: hook after_import instalado (reaplicação automática).")
        except Exception:
            pass


def install(win):
    """Ponto de entrada padrão para instalação via main.py."""
    install_hooks(win)


if __name__ == "__main__":
    print("via_sinal_persist: módulo de hook para reaplicação de VIA SINAL após import.")