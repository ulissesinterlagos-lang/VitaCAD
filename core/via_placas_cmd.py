"""VitaCAD - via_placas_cmd (Bloco IV-D): comando VIA PLACA.

VIA PLACA LIST | VIA PLACA BUSCAR <codigo> | VIA PLACA INCLUIR <codigo> <nome> <categoria> [chave=valor ...]
| VIA PLACA APAGAR <codigo> | VIA PLACA POSICIONAR <via> <placa> <estacao> [lado=D|E] [altura=n] [acao=...]
| VIA PLACA INVENTARIO [acao=...] | VIA PLACA AJUDA

Biblioteca de placas de sinalizacao vertical MBST Vol. I-III e VIII (model/via_placas.py).
Os valores sao de partida; confirmar no PDF do MBST antes de uso em projeto real.
"""
from __future__ import annotations

import csv
import math
import sys
import traceback

from core import via_cmd as C
from model import via_placas as P

HELP = [
    "VIA PLACA LIST | VIA PLACA BUSCAR <codigo> | VIA PLACA INCLUIR <codigo> <nome> <categoria> [chave=valor ...]",
    "                    [formato=...] [largura=n] [altura=n] [diametro=n] [lado=n] [fonte=...] [CONFIRMADA=ON]",
    "VIA PLACA APAGAR <codigo>",
    "VIA PLACA POSICIONAR <via> <placa> <estacao> [lado=D|E] [altura=n] [acao=IMPLANTAR|MANTER|RETIRAR|REMANEJAR]",
    "VIA PLACA INVENTARIO [acao=IMPLANTAR|MANTER|RETIRAR|REMANEJAR]",
    "VIA PLACA POSICAO <via> [LIST] [CSV=arq.csv]",
    "VIA PLACA AJUDA",
    "Categorias: REGULAMENTACAO | ADVERTENCIA | INDICACAO | OBRAS",
    "Formatos: RETANGULO | QUADRADO | CIRCULO | TRIANGULO | OCTOGONO | TRIANGULO_INVERTIDO | LOSANGO | LOSANGO_BORDA",
    "Acoes do inventario: IMPLANTAR | MANTER | RETIRAR | REMANEJAR",
    "Valores de partida (nao confirmados no PDF do MBST): confira antes de usar em projeto real.",
]


def _placas_pos(model):
    if not hasattr(model, "via_placas_pos"):
        model.via_placas_pos = {}
    return model.via_placas_pos


def _num(s):
    return float(str(s).strip().replace(",", "."))


def _kv(args):
    pos, kw = [], {}
    for a in args:
        k, eq, v = a.partition("=")
        if eq:
            kw[k.strip().upper()] = v.strip()
        else:
            pos.append(a.strip())
    return pos, kw


def _eixo_selecionado(win):
    """Devolve (eid, pts) da polilinha/linha selecionada como eixo, ou (None, None)."""
    sel = list(getattr(win, "selected", set()) or [])
    if not sel:
        return None, None
    eid = sel[0]
    e = win.model.entities.get(eid)
    if e is None or e.kind not in ("line", "polyline"):
        return None, None
    return eid, [tuple(p) for p in e.points]


def _posicoes_da_via(model, nome_via):
    return _placas_pos(model).get(nome_via, [])


def executar(win, rest, log):
    """Executa VIA PLACA <subcomando> [opcoes]. Devolve lista de linhas de saida ou None para seguir o fluxo normal."""
    pos, kw = _kv(rest.split())
    sub = pos[0].upper() if pos else ""
    args = pos[1:]
    if not sub:
        return list(HELP)

    model = win.model

    if sub == "LIST":
        out = [P.resumo_biblioteca()]
        out.append("")
        out.append("Codigo  Nome                                              Categoria     Formato    Dimensoes          Fonte")
        out.append("------  ------------------------------------------------  ------------  --------   ------------------   -----------------------")
        for p in sorted(P.PLACAS_BIBLIOTECA.values(), key=lambda x: x.codigo):
            out.append("%-6s  %-48s  %-12s  %-10s  %-18s  %s" % (
                p.codigo, p.nome[:48], p.categoria.title(), p.formato.title(),
                P.dimensoes(p)[:18], p.fonte[:40]))
        out.append("")
        out.append("Total: %d placa(s) | %d nao confirmada(s) no PDF do MBST." % (
            len(P.PLACAS_BIBLIOTECA), len(P.placas_nao_confirmadas())))
        return out

    if sub == "BUSCAR":
        if not args:
            return ["Uso: VIA PLACA BUSCAR <codigo>"]
        placa = P.buscar_placa(args[0])
        if placa is None:
            return ["VIA PLACA: placa '%s' nao encontrada na biblioteca." % args[0]]
        out = [
            "VIA PLACA: %s - %s" % (placa.codigo, placa.nome),
            "  Categoria: %s | Tipo: %s | Formato: %s" % (placa.categoria, placa.tipo, placa.formato),
            "  Dimensoes: %s" % P.dimensoes(placa),
            "  Fonte: %s" % placa.fonte,
            "  Confirmada no PDF: %s" % ("SIM" if placa.confirmado else "NAO - valor de partida"),
        ]
        return out

    if sub == "INCLUIR":
        if len(args) < 3:
            return ["Uso: VIA PLACA INCLUIR <codigo> <nome> <categoria> [chave=valor ...]"]
        codigo, nome, categoria = args[0], args[1], args[2].upper()
        formato = kw.get("FORMATO", "RETANGULO").upper()
        try:
            largura = _num(kw.get("LARGURA", "0"))
            altura = _num(kw.get("ALTURA", "0"))
            diametro = _num(kw.get("DIAMETRO", "0"))
            lado = _num(kw.get("LADO", "0"))
        except ValueError:
            return ["VIA PLACA INCLUIR: valor numerico invalido."]
        fonte = kw.get("FONTE", "")
        confirmado = kw.get("CONFIRMADA", "OFF").upper() == "ON"
        placa = P.Placa(codigo=codigo, nome=nome, categoria=categoria, tipo="",
                        formato=formato, largura=largura, altura=altura,
                        diametro=diametro, lado=lado, fonte=fonte, confirmado=confirmado)
        err = P.incluir_placa(placa)
        if err:
            return ["VIA PLACA INCLUIR: %s" % err]
        return ["VIA PLACA: placa %s incluida na biblioteca (%s)." % (codigo, categoria.title())]

    if sub == "APAGAR":
        if not args:
            return ["Uso: VIA PLACA APAGAR <codigo>"]
        codigo = args[0].upper()
        if codigo not in P.PLACAS_BIBLIOTECA:
            return ["VIA PLACA APAGAR: placa '%s' nao encontrada." % codigo]
        # Verifica se a placa esta posicionada em alguma via
        usadas = [v for v, ps in _placas_pos(model).items() if any(p.codigo.upper() == codigo for p in ps)]
        if usadas:
            return ["VIA PLACA APAGAR: placa %s esta posicionada em %s; remova as posicoes primeiro." % (codigo, ", ".join(usadas))]
        P.apagar_placa(codigo)
        return ["VIA PLACA: placa %s apagada da biblioteca." % codigo]

    if sub == "POSICIONAR":
        if len(args) < 3:
            return ["Uso: VIA PLACA POSICIONAR <via> <placa> <estacao> [lado=D|E] [altura=n] [acao=...]"]
        nome_via, codigo_placa = args[0].upper(), args[1].upper()
        try:
            estacao = _num(args[2])
        except ValueError:
            return ["VIA PLACA POSICIONAR: estacao invalida '%s'." % args[2]]
        vias, _ = C.estado(model)
        if nome_via not in vias:
            return ["VIA PLACA POSICIONAR: via '%s' nao existe (VIA LISTA)." % nome_via]
        placa = P.buscar_placa(codigo_placa)
        if placa is None:
            return ["VIA PLACA POSICIONAR: placa '%s' nao encontrada na biblioteca." % codigo_placa]
        lado = kw.get("LADO", "D").upper()
        if lado not in ("D", "E"):
            return ["VIA PLACA POSICIONAR: lado deve ser D ou E."]
        altura = kw.get("ALTURA")
        altura_inst = _num(altura) if altura else None
        acao = kw.get("ACAO", "IMPLANTAR").upper()
        if acao not in ("IMPLANTAR", "MANTER", "RETIRAR", "REMANEJAR"):
            return ["VIA PLACA POSICIONAR: acao invalida '%s'." % acao]
        # Calcula a posicao da placa com base na estaca do eixo da via
        eixo = vias[nome_via]["eixo"]
        # Encontra o ponto na estaca (distancia acumulada ao longo do eixo)
        pts = [tuple(p) for p in eixo]
        acc = 0.0
        px = py = az = None
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            seg = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
            if acc + seg >= estacao - 1e-9:
                f = (estacao - acc) / seg if seg > 0 else 0.0
                px = a[0] + f * (b[0] - a[0])
                py = a[1] + f * (b[1] - a[1])
                az = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
                az = (90.0 - az) % 360.0  # azimute topografico
                break
            acc += seg
        if px is None:
            return ["VIA PLACA POSICIONAR: estacao %.2f ultrapassa o comprimento do eixo (%.2f m)." % (estacao, acc)]
        # Afastamento lateral conforme tipo de via
        posicao = P.posicao_padrao(vias[nome_via].get("tipo", "urbana"))
        afast = posicao["afast_curva"] if False else posicao["afast"]  # simplificado: afast padrao
        off = afast if lado == "D" else -afast
        t = math.radians(90.0 - az)
        nx, ny = math.cos(t - math.pi / 2), math.sin(t - math.pi / 2)
        x = px + nx * off
        y = py + ny * off
        if altura_inst is None:
            altura_inst = posicao["alt_borda"][0]
        model.push_undo()
        placas_via = _placas_pos(model).setdefault(nome_via, [])
        placas_via.append(P.PlacaPosicionada(
            codigo=codigo_placa, estacao=round(estacao, 3), x=round(x, 4), y=round(y, 4),
            az=round(az, 3), lado=lado, offset=round(off, 4), z=round(vias[nome_via].get("z", 0.0), 4),
            altura_inst=altura_inst, acao=acao,
            fonte="%s (%s)" % (placa.fonte, placa.nome)))
        return ["VIA PLACA: placa %s posicionada na via %s na estacao %.2f m (lado %s, acao=%s)." % (
            codigo_placa, nome_via, estacao, lado, acao)]

    if sub == "POSICAO":
        if not args:
            return ["Uso: VIA PLACA POSICAO <via> [LIST] [CSV=arq.csv]"]
        nome_via = args[0].upper()
        vias, _ = C.estado(model)
        if nome_via not in vias:
            return ["VIA PLACA POSICAO: via '%s' nao existe (VIA LISTA)." % nome_via]
        if len(args) > 1 and args[1].upper() == "LIST":
            ps = _posicoes_da_via(model, nome_via)
            if not ps:
                return ["VIA PLACA POSICAO: nenhuma placa posicionada na via %s." % nome_via]
            out = ["Placas posicionadas na via %s:" % nome_via,
                   "  Estacao   Codigo  Nome                                        Lado  Offset    Altura  Acao"]
            for p in sorted(ps, key=lambda x: x.estacao):
                placa = P.buscar_placa(p.codigo)
                nome_placa = placa.nome if placa else p.codigo
                out.append("  %8.2f  %-6s  %-44s  %-4s  %+8.3f  %6.2f  %s" % (
                    p.estacao, p.codigo, nome_placa[:44], p.lado, p.offset,
                    p.altura_inst or 0.0, p.acao))
            if kw.get("CSV"):
                try:
                    with open(kw["CSV"], "w", newline="", encoding="utf-8") as fh:
                        cols = ["via", "estacao", "codigo", "nome", "lado", "offset", "altura", "acao"]
                        w = csv.DictWriter(fh, fieldnames=cols, delimiter=";", extrasaction="ignore")
                        w.writeheader()
                        for p in sorted(ps, key=lambda x: x.estacao):
                            placa = P.buscar_placa(p.codigo)
                            w.writerow({"via": nome_via, "estacao": p.estacao, "codigo": p.codigo,
                                        "nome": placa.nome if placa else p.codigo, "lado": p.lado,
                                        "offset": p.offset, "altura": p.altura_inst or 0.0, "acao": p.acao})
                    out.append("VIA PLACA POSICAO: %d placas gravadas em %s" % (len(ps), kw["CSV"]))
                except OSError as exc:
                    out.append("VIA PLACA POSICAO: falha ao gravar CSV (%s)" % exc)
            return out
        return ["Uso: VIA PLACA POSICAO <via> LIST [CSV=arq.csv]"]

    if sub == "INVENTARIO":
        acao = kw.get("ACAO")
        if acao and acao.upper() not in ("IMPLANTAR", "MANTER", "RETIRAR", "REMANEJAR"):
            return ["VIA PLACA INVENTARIO: acao invalida '%s'." % acao]
        total = 0
        for nome_via, ps in sorted(_placas_pos(model).items()):
            for p in ps:
                if acao is None or p.acao.upper() == acao.upper():
                    total += 1
        if acao is None:
            out = ["Inventario de placas (todas as vias):"]
            out.append("  Via          Estacao   Codigo  Acao")
            out.append("  ------------ --------- ------- -----------")
            for nome_via in sorted(_placas_pos(model)):
                for p in sorted(_placas_pos(model)[nome_via], key=lambda x: x.estacao):
                    out.append("  %-12s %8.2f  %-6s  %s" % (nome_via, p.estacao, p.codigo, p.acao))
            out.append("Total: %d placa(s) posicionada(s)." % total)
            return out
        # Aplica acao a todas
        model.push_undo()
        n = 0
        for nome_via in _placas_pos(model):
            for p in _placas_pos(model)[nome_via]:
                p.acao = acao.upper()
                n += 1
        return ["VIA PLACA INVENTARIO: acao %s aplicada a %d placa(s)." % (acao.upper(), n)]

    if sub == "AJUDA":
        return list(HELP)

    return ["VIA PLACA: subcomando desconhecido '%s'. VIA PLACA AJUDA para ajuda." % sub]


def _install_start(win):
    cm = win.commands
    if getattr(cm, "_vc_placas_installed", False):
        return
    cm._vc_placas_installed = True
    prev = cm.start

    def start(token, _p=prev):
        t = " ".join((token or "").strip().upper().split())
        if not t.startswith("VIA PLACA"):
            return _p(token)
        partes = t.split(" ", 2)
        resto = partes[2] if len(partes) > 2 else ""
        cm.cancel(silent=True)
        try:
            from ui import cli as _cli  # nao usada direta, so para log
            out = executar(win, resto, win.cli.log)
            if out is None:
                return
            for ln in out:
                win.cli.log(ln)
        except Exception:
            traceback.print_exc(file=sys.stderr)
            win.cli.log("VIA PLACA: erro (veja o console).")
    cm.start = start

    try:
        from core import help as H
        H.ALL_HELP["VIAPLACA"] = "\n".join(HELP)
        H.ALL_HELP["VIA PLACA"] = "\n".join(HELP)
    except Exception:
        pass
    try:
        from core import command_sync as K
        if not any(r["canon"] == "VIAPLACA" for r in K.ROWS):
            K.ROWS.append({"canon": "VIAPLACA", "aliases": ["VIA PLACA"], "cat": "Vias e trafego",
                           "help": "VIA PLACA - Biblioteca e posicionamento de placas MBST (LIST, BUSCAR, INCLUIR, APAGAR, POSICIONAR, POSICAO, INVENTARIO, AJUDA)."})
    except Exception:
        pass
    try:
        from core import space_rules as R
        R.ARG_COMMANDS.update({"VIAPLACA", "VIA PLACA"})
    except Exception:
        pass
    win.cli.log("VIA PLACA: biblioteca e posicionamento de placas MBST (VIA PLACA AJUDA).")


def install(win):
    try:
        _install_start(win)
    except Exception as exc:
        try:
            sys.stderr.write(traceback.format_exc())
        except BaseException:
            pass
        print("VitaCAD: VIA PLACA indisponivel:", exc)
