"""Comando VIA - vias parametrizadas (estilo corridor) sobre o traçado selecionado.

Desenhe/selecione a polilinha do eixo e digite  VIA GERAR  (VIA sozinho lista os subcomandos). Gera, em camadas VIA_*, as linhas da secao, os preenchimentos (HATCH=ON)
e as ALCAS DE POSICAO (VIA_ALCAS) onde a sinalizacao se prende, cada uma com a norma de origem. Padrao do DXFCHECK: embrulha cm.start e so intercepta o token VIA.
"""
from __future__ import annotations
import csv
import json
import os
import sys
import traceback

from model import via_param as V

HELP = [
    "VIA SECOES | VIA SECAO <nome> [chave=valor ...] | VIA NORMAS | VIA VALIDAR [secao]",
    "VIA GERAR [NOME=] [SECAO=] [RAIO=m] [PASSO=m] [LBO=m] [HATCH=ON|OFF] [ALCAS=ON|OFF] [PLACAS=ON|OFF] [TIPO=URBANA|RURAL] [PLACA_LARG=m] [AFAST=m]  (eixo = polilinha selecionada)",
    "VIA REGERAR <nome> | VIA APAGAR <nome> | VIA LISTA | VIA ALCAS [nome] [CSV=arq.csv] | VIA SALVAR <arq.json> | VIA CARREGAR <arq.json> | VIA DIAG",
    "chaves de SECAO: faixas|faixas_d|faixas_e (ex. 3.5,3.5) canteiro acost estac sarjeta sarj_incl sarj_esp mf_larg mf_alt mf_base mf_total passeio servico acesso passeio_incl abaul vel (sufixo _d/_e = so um lado)",
    "UNID=cm|mm converte as chaves de comprimento (ex. mf_larg=12 mf_alt=20 unid=cm); MF=SUDECAP_A|B e SARJ=SUDECAP_A|B|C carregam valores de partida SUDECAP/PBH; qualquer valor pode ser digitado.",
]
CAMADAS = {"PISTA": "#FFFFFF", "FAIXAS": "#FFB020", "SARJETA": "#00D3E0", "MEIOFIO": "#FF3B30", "PASSEIO": "#3DDC84", "CANTEIRO": "#3DDC84",
           "ALCAS": "#2D7FF9", "PAVIMENTO": "#64748B"}
LINHA_CAMADA = {"DIV_FAIXA": "FAIXAS", "LIMITE_FAIXAS": "PISTA", "LIMITE_ACOSTAMENTO": "PISTA", "LIMITE_ESTACIONAMENTO": "PISTA", "BORDA_PAV": "PISTA",
                "PE_MEIO_FIO": "SARJETA", "GUIA_TOPO_EXT": "MEIOFIO", "PASSEIO_SERVICO_FIM": "PASSEIO", "PASSEIO_LIVRE_FIM": "PASSEIO",
                "PASSEIO_EXT": "PASSEIO", "CANTEIRO_BORDA": "CANTEIRO"}
SECAO_KEYS = {
    "FAIXAS": ("faixas", "lista"), "ACOST": ("acostamento", "num"), "ESTAC": ("estacionamento", "num"), "SARJETA": ("sarjeta", "num"),
    "SARJ_INCL": ("sarjeta_incl", "num"), "SARJ_ESP": ("sarjeta_esp", "num"), "MF_LARG": ("meio_fio_larg", "num"), "MF_ALT": ("meio_fio_altura", "num"),
    "MF_BASE": ("meio_fio_base", "num"), "MF_TOTAL": ("meio_fio_total", "num"), "PASSEIO": ("passeio", "num"), "SERVICO": ("faixa_servico", "num"),
    "ACESSO": ("faixa_acesso", "num"), "PASSEIO_INCL": ("passeio_incl", "num"),
}
GLOBAIS = {"CANTEIRO": "canteiro", "ABAUL": "abaulamento", "VEL": "velocidade"}
UNIDADES = {"M": 1.0, "CM": 0.01, "MM": 0.001}
CHAVES_EM_METROS = {"CANTEIRO", "ACOST", "ESTAC", "SARJETA", "SARJ_ESP", "MF_LARG", "MF_ALT", "MF_BASE", "MF_TOTAL", "PASSEIO", "SERVICO", "ACESSO", "FAIXAS"}
PRESET_CHAVES = {"MF": V.PRESETS_MEIO_FIO, "SARJ": V.PRESETS_SARJETA}


def _num(s):
    return float(str(s).strip().replace(",", "."))


def kv(args):
    pos, kw = [], {}
    for a in args:
        k, eq, v = a.partition("=")
        if eq:
            kw[k.strip().upper()] = v.strip()
        else:
            pos.append(a)
    return pos, kw


def estado(model):
    if not hasattr(model, "vias"):
        model.vias = {}
    if not hasattr(model, "vias_secoes"):
        model.vias_secoes = V.padroes()
    return model.vias, model.vias_secoes


def _convert(k, v, fator):
    base = k[:-2] if k[-2:] in ("_D", "_E") else k
    if fator == 1.0 or base not in CHAVES_EM_METROS:
        return v
    return ",".join(repr(round(_num(x) * fator, 6)) for x in v.split(",") if x.strip())


def aplicar_chaves(sec, kw):
    """Aplica chave=valor a uma Secao; devolve erros. UNID converte comprimentos; MF=/SARJ= aplicam presets e as chaves explicitas valem depois."""
    erros, kw = [], dict(kw)
    fator = 1.0
    try:
        fator = UNIDADES[kw.pop("UNID", "M").upper()]
    except KeyError:
        erros.append("UNID deve ser M, CM ou MM")
    for pk, tab in PRESET_CHAVES.items():
        for suf, lados in (("", ("dir", "esq")), ("_D", ("dir",)), ("_E", ("esq",))):
            nome = kw.pop(pk + suf, None)
            if nome is None:
                continue
            p = tab.get(nome.upper())
            if p is None:
                erros.append("preset %s=%s desconhecido (%s)" % (pk, nome, ", ".join(sorted(tab))))
                continue
            for ld in lados:
                for a, val in p.items():
                    setattr(getattr(sec, ld), a, val)
    for k, v in kw.items():
        try:
            v = _convert(k, v, fator)
            if k in GLOBAIS:
                setattr(sec, GLOBAIS[k], _num(v))
                continue
            base, _, suf = k.rpartition("_")
            nome, lados = k, ("dir", "esq")
            if suf in ("D", "E") and base in SECAO_KEYS:
                nome, lados = base, (("dir",) if suf == "D" else ("esq",))
            if nome not in SECAO_KEYS:
                erros.append("chave desconhecida: %s" % k)
                continue
            attr, tipo = SECAO_KEYS[nome]
            for ld in lados:
                setattr(getattr(sec, ld), attr, [_num(x) for x in v.split(",") if x.strip()] if tipo == "lista" else _num(v))
        except ValueError:
            erros.append("valor invalido em %s=%s" % (k, v))
    return erros


def _eixo_selecionado(win):
    sel = sorted(getattr(win.commands, "_sel", None) or [])
    ents = getattr(win.model, "entities", {})
    for eid in sel:
        e = ents.get(eid)
        if e is not None and e.kind in ("polyline", "line") and len(e.points) >= 2:
            return eid, [tuple(p) for p in e.points]
    return None, None


def _camada(model, nome, cor):
    nm = "VIA_" + nome
    if hasattr(model, "add_layer"):
        model.add_layer(nm, cor)
    elif nm not in model.layers:
        model.layers.append(nm)
    return nm


def _desenhar(win, res, opts):
    model, ids = win.model, []
    old = model.current_layer
    try:
        vistos = set()
        for ln, pts in res.linhas.items():
            if ln == "EIXO":
                continue
            lado, off, _ = res.meta[ln]
            base = ln.split(":", 1)[1]
            cam = LINHA_CAMADA.get("DIV_FAIXA" if base.startswith("DIV_FAIXA") else base)
            chave = (lado, round(off, 4))
            if cam is None or chave in vistos:
                continue
            vistos.add(chave)
            model.current_layer = _camada(model, cam, CAMADAS[cam])
            ids.append(model.polyline(pts, False))
        if opts.get("hatch"):
            model.current_layer = _camada(model, "PAVIMENTO", CAMADAS["PAVIMENTO"])
            for pn, pts in res.poligonos.items():
                if pn in ("PAVIMENTO", "CANTEIRO") or pn.startswith("PASSEIO"):
                    ids.append(model.hatch(pts, "SOLID", 45.0, 5.0))
        if opts.get("alcas", True) and res.alcas:
            model.current_layer = _camada(model, "ALCAS", CAMADAS["ALCAS"])
            a = float(opts.get("cruz", 0.4))
            for al in res.alcas:
                x, y = al["x"], al["y"]
                ids.append(model.polyline([(x - a, y), (x + a, y), (x, y), (x, y + a), (x, y - a)], False))
    finally:
        model.current_layer = old
    return ids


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


def _gerar(win, nome, defn, log):
    sec = estado(win.model)[1].get(defn["secao"])
    if sec is None:
        log("VIA: secao '%s' nao existe (VIA SECOES)." % defn["secao"])
        return None
    res = V.gerar(defn["eixo"], sec, defn.get("raio", 0.0), defn.get("passo", 10.0), defn.get("lbo", 0.15), defn.get("alcas", True),
                  defn.get("placas", True), defn.get("tipo", "urbana"), defn.get("placa_larg", 0.50), 1000.0, defn.get("afast"))
    win.commands.push_undo()
    ids = _desenhar(win, res, defn)
    _sincronizar(win, ids)
    defn["ids"], defn["alcas_lista"], defn["comprimento"] = ids, res.alcas, res.comprimento
    for av in res.avisos:
        log("AVISO: " + av)
    log("VIA %s: %.2f m, secao %s (largura total %.2f m), %d entidades, %d alcas." % (nome, res.comprimento, sec.nome, V.largura_total(sec), len(ids), len(res.alcas)))
    return res


def executar(win, rest):
    """Interpreta 'VIA <rest>' e devolve as linhas de resposta (testavel sem Qt)."""
    out = []
    log = out.append
    model = win.model
    vias, secs = estado(model)
    pos, kw = kv(rest.split())
    sub = pos[0].upper() if pos else ""
    args = pos[1:]
    if not sub:
        return list(HELP)
    if sub == "SECOES":
        for n, s in sorted(secs.items()):
            log("%-18s D=%s E=%s canteiro=%.2f abaul=%.1f%% vel=%.0f largura=%.2f m" % (n, s.dir.faixas, s.esq.faixas, s.canteiro, s.abaulamento, s.velocidade, V.largura_total(s)))
    elif sub == "SECAO":
        if not args:
            return ["Uso: VIA SECAO <nome> [BASE=outra] [chave=valor ...]"]
        nome = args[0].upper()
        base = secs.get(kw.pop("BASE", "").upper()) or secs.get(nome) or secs["LOCAL2F"]
        sec = V.secao_de_dict(V.secao_para_dict(base))
        sec.nome = nome
        for e in aplicar_chaves(sec, kw):
            log("ERRO: " + e)
        secs[nome] = sec
        log("Secao %s: largura total %.2f m." % (nome, V.largura_total(sec)))
        for sev, m in V.validar(sec):
            log("%s: %s" % (sev, m))
    elif sub == "VALIDAR":
        nome = args[0].upper() if args else "LOCAL2F"
        sec = secs.get(nome)
        if sec is None:
            return ["VIA: secao '%s' nao existe." % nome]
        res = V.validar(sec)
        if res:
            out.extend("%s: %s" % x for x in res)
        else:
            log("Secao %s: nenhum achado contra as faixas conhecidas (MBST Vol. I/IV, NBR 9050)." % nome)
    elif sub == "NORMAS":
        log("Larguras das marcas (m): minimo-maximo | fonte")
        for k, (lo, hi, f) in sorted(V.MARCAS.items()):
            log("  %-6s %.2f-%.2f | %s" % (k, lo, hi, f))
        log("LFO-1/2, LMS-1/2, LBO: 0,10 m (v<80) / 0,15 m (v>=80) - sinais do quadro ilegiveis na extracao; conferir.")
        log("LBO a %.2f-%.2f m do limite da pista; barreira fisica: >= %.2f m (urbana) / %.2f m (rural). MVE: %.2f m (auto) / %.2f m (comercial) do meio-fio." % (
            V.LBO_RECUO[0], V.LBO_RECUO[1], V.LBO_BARREIRA["urbana"], V.LBO_BARREIRA["rural"], V.MVE_DIST_MEIOFIO["auto"], V.MVE_DIST_MEIOFIO["comercial"]))
        log("Placas (MBST Vol. I 3.13): urbana - afastamento >= 0,30 m (0,40 m em curva), borda inferior 2,0-2,5 m, suspensa >= 4,6 m; rural - >= 1,20 m do bordo externo (0,80 m de defensa), altura 1,2 m, suspensa >= 5,5 m; angulo 93-95 graus ao fluxo.")
        log("Valores de partida SUDECAP/PBH: meio-fio A 30 x 14,2/12 cm, B 40 x 15/12 cm; sarjeta 50 x 10 cm (A 3 %, B 15 %, C 25 %). A altura exposta da face nao consta: 0,15 m e valor de trabalho.")
        log("NBR 9050: faixa livre >= 1,20 m, inclinacao transversal <= 3 %, servico >= 0,70 m (calcadas novas).")
    elif sub in ("GERAR", "REGERAR"):
        if sub == "GERAR":
            eid, pts = _eixo_selecionado(win)
            if pts is None:
                return ["VIA GERAR: selecione a polilinha (ou linha) do eixo e repita."]
            nome = (kw.get("NOME") or "VIA%d" % (len(vias) + 1)).upper()
            try:
                defn = {"eixo": pts, "secao": (kw.get("SECAO") or "LOCAL2F").upper(), "raio": _num(kw.get("RAIO", "0")), "passo": _num(kw.get("PASSO", "10")),
                        "lbo": _num(kw.get("LBO", "0.15")), "hatch": kw.get("HATCH", "OFF").upper() == "ON", "alcas": kw.get("ALCAS", "ON").upper() != "OFF",
                        "eixo_id": eid, "placas": kw.get("PLACAS", "ON").upper() != "OFF", "tipo": kw.get("TIPO", "URBANA").lower(),
                        "placa_larg": _num(kw.get("PLACA_LARG", "0.50"))}
                if kw.get("AFAST"):
                    defn["afast"] = _num(kw["AFAST"])
            except ValueError:
                return ["VIA GERAR: valor numerico invalido."]
            if defn["tipo"] not in V.PLACA:
                return ["VIA GERAR: TIPO deve ser URBANA ou RURAL."]
            if nome in vias:
                return ["VIA GERAR: ja existe a via %s (VIA APAGAR %s ou NOME=outro)." % (nome, nome)]
        else:
            nome = args[0].upper() if args else ""
            defn = vias.get(nome)
            if defn is None:
                return ["VIA REGERAR: via '%s' nao existe (VIA LISTA)." % nome]
            if defn.get("ids"):
                return ["VIA REGERAR: a via %s ja esta desenhada (VIA APAGAR %s antes)." % (nome, nome)]
            try:
                for k, v in kw.items():
                    if k in ("RAIO", "PASSO", "LBO", "PLACA_LARG", "AFAST"):
                        defn[k.lower()] = _num(v)
                    elif k == "SECAO":
                        defn["secao"] = v.upper()
            except ValueError:
                return ["VIA REGERAR: valor numerico invalido."]
        if _gerar(win, nome, defn, log) is not None:
            vias[nome] = defn
    elif sub == "APAGAR":
        nome = args[0].upper() if args else ""
        defn = vias.get(nome)
        if defn is None:
            return ["VIA APAGAR: via '%s' nao existe." % nome]
        ids = [i for i in defn.get("ids", []) if i in model.entities]
        win.commands.push_undo()
        if ids:
            model.erase(ids)
            ad = getattr(win, "adapter", None)
            if ad is not None and hasattr(ad, "remove"):
                ad.remove(ids)
        defn["ids"] = []
        log("VIA %s: %d entidades apagadas (a definicao fica; VIA REGERAR %s redesenha)." % (nome, len(ids), nome))
    elif sub == "LISTA":
        if not vias:
            log("Nenhuma via definida.")
        for n, d in sorted(vias.items()):
            vivos = len([i for i in d.get("ids", []) if i in model.entities])
            log("%-10s secao=%s raio=%.1f passo=%.1f eixo=%d pts entidades=%d" % (n, d["secao"], d.get("raio", 0), d.get("passo", 10), len(d["eixo"]), vivos))
    elif sub == "ALCAS":
        nomes = [args[0].upper()] if args else sorted(vias)
        linhas = [dict(a, via=n) for n in nomes for a in vias.get(n, {}).get("alcas_lista", [])]
        if kw.get("CSV"):
            try:
                with open(kw["CSV"], "w", newline="", encoding="utf-8") as fh:
                    cols = ["via", "estaca", "x", "y", "az", "lado", "ref", "offset", "z", "uso", "descricao", "fonte"]
                    w = csv.DictWriter(fh, fieldnames=cols, delimiter=";", extrasaction="ignore")
                    w.writeheader()
                    w.writerows(linhas)
                log("VIA ALCAS: %d alcas gravadas em %s" % (len(linhas), kw["CSV"]))
            except OSError as exc:
                log("VIA ALCAS: falha ao gravar (%s)" % exc)
        else:
            cnt = {}
            for a in linhas:
                cnt[a["uso"]] = cnt.get(a["uso"], 0) + 1
            log("VIA ALCAS: %d alcas - %s" % (len(linhas), ", ".join("%s=%d" % kv_ for kv_ in sorted(cnt.items())) or "nenhuma"))
    elif sub == "SALVAR":
        if not args:
            return ["Uso: VIA SALVAR arquivo.json"]
        dados = {"versao": 1, "secoes": {n: V.secao_para_dict(s) for n, s in secs.items()},
                 "vias": {n: {k: v for k, v in d.items() if k not in ("ids", "alcas_lista")} for n, d in vias.items()}}
        try:
            with open(args[0], "w", encoding="utf-8") as fh:
                json.dump(dados, fh, ensure_ascii=False, indent=1)
            log("VIA: %d secao(oes) e %d via(s) salvas em %s" % (len(secs), len(vias), args[0]))
        except OSError as exc:
            log("VIA SALVAR: falha (%s)" % exc)
    elif sub == "CARREGAR":
        if not args or not os.path.isfile(args[0]):
            return ["VIA CARREGAR: arquivo nao encontrado."]
        try:
            with open(args[0], encoding="utf-8") as fh:
                d = json.load(fh)
            for n, s in d.get("secoes", {}).items():
                secs[n] = V.secao_de_dict(s)
            for n, v in d.get("vias", {}).items():
                v["eixo"] = [tuple(p) for p in v["eixo"]]
                v["ids"] = []
                vias[n] = v
            log("VIA: %d secao(oes), %d via(s) carregadas (use VIA REGERAR <nome> para desenhar)." % (len(d.get("secoes", {})), len(d.get("vias", {}))))
        except (OSError, ValueError, KeyError, TypeError) as exc:
            log("VIA CARREGAR: arquivo invalido (%s)" % exc)
    elif sub == "DIAG":
        log("VIA DIAG: vias=%d secoes=%d camadas VIA_*=%s" % (len(vias), len(secs), ", ".join(sorted(n for n in model.layers if str(n).startswith("VIA_"))) or "-"))
        log("VIA DIAG: eixo selecionado=%s" % ("sim" if _eixo_selecionado(win)[1] else "nao"))
    else:
        return ["VIA: subcomando '%s' desconhecido." % sub] + list(HELP)
    return out


def install(win):
    """Instala o comando VIA (idempotente; falha so vai para stderr)."""
    try:
        cm = win.commands
        if getattr(cm, "_via_installed", False):
            return
        cm._via_installed = True
        ostart = cm.start
        try:
            from core import space_rules as R
            R.ARGCOMMANDS.update({"VIA"})
        except Exception:
            pass

        def start(token):
            head, _, rest = (token or "").strip().partition(" ")
            if head.upper() != "VIA":
                ostart(token)
                return
            try:
                lines = executar(win, rest)
            except Exception as exc:
                sys.stderr.write(traceback.format_exc())
                lines = ["VIA erro inesperado: %s: %s" % (type(exc).__name__, exc)]
            cm.cancel(silent=True)
            for ln in lines:
                win.cli.log(ln)
        cm.start = start
    except Exception:
        sys.stderr.write(traceback.format_exc())
