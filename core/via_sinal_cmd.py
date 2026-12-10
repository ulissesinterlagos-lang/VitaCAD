"""VitaCAD - via_sinal_cmd (Bloco IV-C): comando VIA SINAL.

VIA SINAL <via> [opcoes] | VIA SINAL <via> APAGAR | VIA SINAL LISTA | VIA SINAL AJUDA

Opcoes (todas opcionais, padroes do MBST Vol. IV):
  Longitudinais:
    EIXO=LFO-1|LFO-2|LFO-3|LFO-4|LCO|MFR|NENHUMA (padrao LFO-1)
    LMS=LMS-1|LMS-2|NENHUMA (padrao LMS-2)
    LBO=ON|OFF (padrao ON)
    LFO4=ON|OFF (LFO-4 adicional, padrao OFF)
    LCO=ON|OFF (Linha de continuidade, padrao OFF)
    MFR=ON|OFF (Faixa reversivel, padrao OFF)
    MFR_TIPO=URBANA|TRANSITO_RAPIDO|RODOVIA (padrao URBANA)
    MFE=ON|OFF (Faixa exclusiva, padrao OFF)
    MFE_TIPO=FLUXO|CONTRAFLUXO (padrao FLUXO)
    MFP=ON|OFF (Faixa preferencial, padrao OFF)
    MCI=ON|OFF (Ciclofaixa, padrao OFF)
  
  Transversais:
    LRE=ON|OFF (Linha de retenção, padrao OFF)
    LDP=ON|OFF (Linha de parada, padrao OFF)
    FTP=OFF|FTP-1|FTP-2 (Faixa de travessia, padrao OFF)
    LRV=ON|OFF (Linhas de reducao de velocidade, padrao OFF)
    MCC=ON|OFF (Marcas pass. nivel, padrao OFF)
    MAC=ON|OFF (Parada obrigatoria, padrao OFF)
    MAE=ON|OFF (Escola, padrao OFF)
    MCF=ON|OFF (Ferrovia, padrao OFF)
  
  Canalizacao:
    LCA=ON|OFF (Linha de canalizacao, padrao OFF)
    ZPA=ON|OFF (Zona de preenchimento zebrado, padrao OFF)
  
  Estacionamento:
    LPP=ON|OFF (Limite de estacionamento, padrao OFF)
    MVE=ON|OFF (Marcas de vaga, padrao OFF)
    MER=ON|OFF (Marcas de recuo, padrao OFF)
  
  Setas:
    SETAS=OFF|PEM|MOF|IMC (Setas de pre-selecao/mudança/indicacao, padrao OFF)
    SETAS_TIPO=URBANA|RURAL (padrao URBANA)
  
  Cadencia:
    CAD=traco/espaco (ex.: CAD=3/9, valores do MBST Vol. IV)
    CADLIVRE=ON (libera qualquer traco/espaco, para estudo de engenharia)
    AJUSTAR=ON (reparte espaco para numero inteiro de tracos)

Exemplos:
  VIA SINAL AV1 EIXO=LFO-2 LMS=LMS-2 LBO=ON
  VIA SINAL AV1 LFO4=ON MFR=ON MFR_TIPO=RODOVIA
  VIA SINAL AV1 LRE=ON LDP=ON FTP=FTP-1 SETAS=PEM
  VIA SINAL AV1 CAD=2/4 AJUSTAR=ON
"""
import sys
import traceback

from core import via_cmd as C
from model import via_quant as Q
from model import via_sinal as S

HELP = [
    "VIA SINAL <via> [EIXO=...] [LMS=...] [LBO=ON|OFF] [LFO4=ON|OFF] [LCO=ON|OFF] [MFR=ON|OFF] [MFR_TIPO=...] [MFE=ON|OFF] [MFE_TIPO=...] [MFP=ON|OFF] [MCI=ON|OFF]",
    "                    [LRE=ON|OFF] [LDP=ON|OFF] [FTP=OFF|FTP-1|FTP-2] [LRV=ON|OFF] [MCC=ON|OFF] [MAC=ON|OFF] [MAE=ON|OFF] [MCF=ON|OFF]",
    "                    [LCA=ON|OFF] [ZPA=ON|OFF] [LPP=ON|OFF] [MVE=ON|OFF] [MER=ON|OFF] [SETAS=OFF|PEM|MOF|IMC] [SETAS_TIPO=URBANA|RURAL]",
    "                    [CAD=traco/espaco] [CADLIVRE=ON] [AJUSTAR=ON]",
    "VIA SINAL <via> APAGAR | VIA SINAL LISTA",
    "Cadencia padrao (MBST Vol. IV, quadro da LFO-2/LMS-2): ate 60 km/h 2/4; 60 a 80 km/h 3/9; 80 km/h ou mais 3/9. AJUSTAR=ON reparte o espaco para caber um numero inteiro de tracos.",
]


def _ids(model):
    if not hasattr(model, "via_sinal_ids"):
        model.via_sinal_ids = {}
    return model.via_sinal_ids


def apagar_marcas(win, nome):
    model = win.model
    ids = [i for i in _ids(model).pop(nome, []) if i in model.entities]
    if ids:
        model.erase(ids)
        ad = getattr(win, "adapter", None)
        if ad is not None and hasattr(ad, "remove"):
            ad.remove(ids)
    return len(ids)


def desenhar(win, ms):
    model, ids, old = win.model, [], model_layer(win.model)
    try:
        for m in ms:
            if m.get("pendente") or m.get("zebrado"):
                continue  # Zebrado e marcas pendentes precisam de tratamento especial
            model.current_layer = C._camada(model, S.CAMADA[m["tipo"]], S.COR[m["tipo"]])
            for poly in m["poligonos"]:
                ids.append(model.hatch(poly, "SOLID", 45.0, 5.0))
            # ZPA (zebrado) - usa HATCH com angulo
            if m.get("zebrado"):
                model.current_layer = C._camada(model, S.CAMADA["ZPA"], S.COR["ZPA"])
                for poly in m["poligonos"]:
                    ids.append(model.hatch(poly, "LINES", m.get("angulo", 45.0), m.get("espacamento", 0.50)))
    finally:
        model.current_layer = old
    return ids


def model_layer(model):
    return model.current_layer


def executar(win, rest):
    model = win.model
    vias, secs = C.estado(model)
    pos, kw = C.kv(rest.split())
    if not pos or pos[0].upper() in ("AJUDA", "?", "HELP"):
        return list(HELP)
    if pos[0].upper() == "LISTA":
        out = []
        for n, d in sorted(vias.items()):
            cfg = d.get("sinal")
            vivos = len([i for i in _ids(model).get(n, []) if i in model.entities])
            if cfg:
                chaves_mostrar = ["eixo", "lms", "lbo", "lfo4", "lco", "mfr", "mfe", "mfp", "mci",
                                  "lre", "ldp", "ftp", "lrv", "mcc", "mac", "mae", "mcf",
                                  "lca", "zpa", "lpp", "setas"]
                partes = []
                for k in chaves_mostrar:
                    v = cfg.get(k)
                    if v is True:
                        partes.append(k.upper() + "=ON")
                    elif v is False:
                        partes.append(k.upper() + "=OFF")
                    elif v and v != "OFF":
                        partes.append(k.upper() + "=" + str(v))
                out.append("%-10s %s entidades=%d" % (n, " ".join(partes), vivos))
            else:
                out.append("%-10s sem sinalizacao entidades=%d" % (n, vivos))
        return out or ["Nenhuma via definida."]
    nome = pos[0].upper()
    defn = vias.get(nome)
    if defn is None:
        return ["VIA SINAL: via '%s' nao existe (VIA LISTA)." % nome]
    if any(p.upper() == "APAGAR" for p in pos[1:]):
        win.commands.push_undo()
        n = apagar_marcas(win, nome)
        defn.pop("sinal", None)
        return ["VIA SINAL %s: %d marcas apagadas." % (nome, n)]
    sec = secs.get(defn.get("secao"))
    if sec is None:
        return ["VIA SINAL: a secao '%s' da via nao existe." % defn.get("secao")]
    cfg, erros, avisos = S.configurar(kw, sec)
    if erros:
        return ["ERRO: " + e for e in erros]
    res = Q.gerar_res(defn, sec)
    ms = S.marcas(res, sec, cfg, defn.get("lbo", 0.15))
    win.commands.push_undo()
    apagar_marcas(win, nome)
    ids = desenhar(win, ms)
    _ids(model)[nome] = ids
    defn["sinal"] = cfg
    C._sincronizar(win, ids)
    out = ["AVISO: " + a for a in avisos]
    tot = {}
    for m in ms:
        if not m.get("pendente"):
            tot[m["tipo"]] = tot.get(m["tipo"], 0.0) + m["comprimento"]
    out.append("VIA SINAL %s: %d entidades (%s); velocidade %g km/h, cadencia %s m." % (
        nome, len(ids), ", ".join("%s %.1f m" % kv for kv in sorted(tot.items())) or "nenhuma marca", sec.velocidade,
        "%g/%g" % tuple(cfg["cad"] or S.cadencia_padrao(sec.velocidade))))
    return out


def _wrap_quant():
    if getattr(Q.quantificar_modelo, "_vc_sinal", False):
        return
    orig = Q.quantificar_modelo
    Q.CHAVES.update(S.CHAVES)
    Q.ORDEM[:] = list(Q.CHAVES)

    def quantificar_modelo(model):
        rows, avisos = orig(model)
        vias, secs = C.estado(model)
        for nome, d in sorted(vias.items()):
            cfg, sec = d.get("sinal"), secs.get(d.get("secao"))
            if cfg and sec is not None:
                try:
                    rows.extend(S.quantificar(nome, S.marcas(Q.gerar_res(d, sec), sec, cfg, d.get("lbo", 0.15))))
                except (ValueError, KeyError, TypeError) as exc:
                    avisos.append("Via %s: sinalizacao horizontal nao calculada (%s)." % (nome, exc))
        return rows, avisos
    quantificar_modelo._vc_sinal = True
    Q.quantificar_modelo = quantificar_modelo


def install(win):
    try:
        cm = win.commands
        if getattr(cm, "_vc_sinal_installed", False):
            return
        cm._vc_sinal_installed = True
        _wrap_quant()
        prev = cm.start

        def start(token, _p=prev):
            t = " ".join((token or "").strip().upper().split())
            if t == "VIA SINAL" or t.startswith("VIA SINAL "):
                cm.cancel(silent=True)
                try:
                    lines = executar(win, t[len("VIA SINAL"):])
                except Exception as exc:
                    sys.stderr.write(traceback.format_exc())
                    lines = ["VIA SINAL: erro inesperado (%s: %s)" % (type(exc).__name__, exc)]
                for ln in lines:
                    win.cli.log(ln)
                return
            _p(token)
            if t.startswith("VIA APAGAR "):
                nome = t.split()[2]
                try:
                    apagar_marcas(win, nome)
                except Exception:
                    sys.stderr.write(traceback.format_exc())
        cm.start = start
        try:
            from core import help as H
            H.ALL_HELP["VIA SINAL"] = " ".join(HELP[:1]) + " - marcas da sinalizacao horizontal (MBST Vol. IV)."
        except Exception:
            pass
        win.cli.log("VIA SINAL: marcas da sinalizacao horizontal (VIA SINAL AJUDA).")
    except Exception as exc:
        try:
            sys.stderr.write(traceback.format_exc())
        except BaseException:
            pass
        print("VitaCAD: VIA SINAL indisponivel:", exc)