# -*- coding: utf-8 -*-
"""VitaCAD - RTK Fase C (v2, CogoPoints): comando RTK POSIMP (importar .pos como pontos topograficos). Sem Qt.

RTK POSIMP <arquivo.pos> [q=1] [ratio=3] [sdmax=m] [passo=s] [max=2000] [prefixo=PPK] [fuso=N] [traj=sim|nao] [teste]
Cria um CogoPoint por epoca aceita (numero, nome, X/Y em UTM SIRGAS 2000, altura elipsoidal, atributos livres: Q, ratio, satelites, sigmas,
hora, height_ref) e, se traj=sim, uma polilinha da trajetoria. 'teste' so conta. Tudo vai para um unico passo de desfazer (Ctrl+Z).
Marcador e rotulos seguem o COGOSTYLE (a opcao rotulos= foi aposentada). Erro no meio desfaz tudo.
"""
from __future__ import annotations

import shlex

from core import cogo as C
from core import pos_import as P

USAGE = ("Uso: RTK POSIMP <arquivo.pos> [q=1] [ratio=3] [sdmax=m] [passo=s] [max=2000] [prefixo=PPK] [fuso=N] [traj=sim|nao] [teste]  "
         "(marcador e rotulos: COGOSTYLE)")
LAYER_TRAJ = "PPK_TRAJETORIA"


def _m(obj, *names):
    for n in names:
        f = getattr(obj, n, None)
        if callable(f):
            return f
    return None


def _unq(t):
    return t.strip().strip('"')


def run(win, args):
    if not args or args[0] in ("?", "ajuda"):
        return [USAGE]
    path = _unq(args[0])
    try:
        o = P.parse_options(args[1:])
        rows, meta = P.parse_pos(path)
    except P.PosError as exc:
        return ["RTK POSIMP: %s" % exc]
    kept, info = P.select(rows, o["q"], o["ratio"], o["sdmax"], o["step"], o["maxpts"])
    qtxt = ", ".join("Q=%d %s %d" % (k, P.QNAME.get(k, "?"), v) for k, v in sorted(info["qcount"].items()))
    out = ["%s: %d epocas (%s)." % (meta["file"], len(rows), qtxt),
           "Filtro: Q=%s%s%s -> %d aceita(s)%s." % (",".join(str(q) for q in o["q"]), (", ratio >= %g" % o["ratio"]) if o["ratio"] and 1 in o["q"] else "",
                                                      (", sd <= %g m" % o["sdmax"]) if o["sdmax"] is not None else "", info["passed"],
                                                      (" -> %d apos passo de %g s%s" % (info["kept"], info["step"], " (automatico, max=%d)" % o["maxpts"] if info["capped"] else ""))
                                                      if info["step"] else "")]
    if meta["bad"]:
        out.append("aviso: %d linha(s) ilegivel(is) ignorada(s)." % meta["bad"])
    if meta["tsys"] != "GPST":
        out.append("aviso: sistema de tempo do .pos = %s (os atributos de hora guardam o texto original)." % meta["tsys"])
    if not kept:
        return out + ["Nenhuma epoca passou no filtro; nada foi importado. Relaxe com ratio=0 ou q=1,2."]
    model = win.model
    names = C.sp_dict(model)
    start = P.next_index(names.keys(), o["prefix"])
    plan, zone, south = P.plan_points(kept, o["prefix"], start, o["zone"], meta["file"])
    out.append("UTM SIRGAS 2000 (GRS80), fuso %d%s; pontos %s..%s; E %.3f a %.3f, N %.3f a %.3f." % (
        zone, "S" if south else "N", plan[0]["name"], plan[-1]["name"], min(p["x"] for p in plan), max(p["x"] for p in plan),
        min(p["y"] for p in plan), max(p["y"] for p in plan)))
    if o["test"]:
        return out + ["Modo teste: nada foi criado."]
    add_pt = _m(model, "add_survey_point", "addsurveypoint")
    if add_pt is None:
        return out + ["RTK POSIMP: o modelo nao tem add_survey_point; importacao cancelada."]
    push = _m(win.commands, "push_undo", "pushundo")
    pop = _m(win.commands, "pop_undo", "popundo")
    if push:
        push()
    created, traj_id = [], None
    try:
        for p in plan:
            add_pt(p["name"], p["x"], p["y"], p["z"], "PPK", meta["file"])
            if not C.set_attrs(model, p["name"], attrs=p["attrs"]):                 # modo antigo (COGO OFF): atributos no registro
                names[p["name"]].attrs = dict(p["attrs"])
            created.append(p["name"])
        if o["traj"] and len(plan) >= 2:
            addl = _m(model, "add_layer", "addlayer")
            if addl and LAYER_TRAJ not in getattr(model, "layers", {}):
                addl(LAYER_TRAJ, "#00D3E0", "CONTINUOUS", 0.18)
            draw = _m(model, "draw_polyline_on", "drawpolylineon")
            pts = [(p["x"], p["y"]) for p in plan]
            if draw:
                traj_id = draw(LAYER_TRAJ if LAYER_TRAJ in getattr(model, "layers", {}) else getattr(model, "current_layer", 0), pts, False)
            else:
                traj_id = model.polyline(pts, closed=False)
    except Exception as exc:                                    # noqa: BLE001
        rm = _m(model, "remove_survey_point", "removesurveypoint")
        for n in created:
            if rm:
                rm(n)
        if pop:
            pop()
        return out + ["RTK POSIMP: falha ao criar os pontos (%s); nada foi alterado." % exc]
    try:
        win.adapter.sync()
        view = getattr(win, "viewport", None)
        ze = _m(view, "zoom_extents", "zoomextents") if view is not None else None
        if ze:
            ze()
        after = _m(win, "after_model_change", "aftermodelchange")
        if after:
            after()
    except Exception as exc:                                    # noqa: BLE001
        out.append("aviso: atualizacao da tela falhou (%s); use REGEN." % exc)
    out.append("%d CogoPoint(s) criado(s)%s. Desfazer: Ctrl+Z." % (len(created), (" e trajetoria (polilinha de %d vertices na camada %s)" % (len(plan), LAYER_TRAJ)) if traj_id is not None else ""))
    out.append("PENDENTE: altura elipsoidal (height_ref) - converter para altitude ortometrica/normal com o hgeoHNOR.")
    out.append("Atributos (Q, ratio, sigmas, hora) ficam no ponto e aparecem no quadro de propriedades; DXF R12 grava em XDATA.")
    return out


def install(win):
    cm = win.commands
    prev = cm.start

    def start(token, _p=prev):
        text = (token or "").strip()
        try:
            parts = shlex.split(text, posix=False)
        except ValueError:
            parts = text.split()
        if len(parts) > 1 and parts[0].upper() == "RTK" and parts[1].upper() in ("POSIMP", "POSPTS"):
            cm.cancel(silent=True)
            try:
                lines = run(win, parts[2:])
            except Exception as exc:                            # noqa: BLE001
                lines = ["RTK POSIMP: erro inesperado (%s)." % exc]
            for ln in lines:
                win.cli.log(ln)
            return
        _p(token)

    cm.start = start
    return True
