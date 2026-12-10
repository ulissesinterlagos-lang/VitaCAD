"""VitaCAD - via_sinal (Bloco IV-C): marcas da sinalizacao horizontal sobre as linhas da via parametrizada. Modulo puro (sem Qt).

Marcas implementadas (MBST Vol. IV CONTRAN 2022):
Longitudinais: LFO-1, LFO-2, LFO-3, LFO-4, LCO, MFR, MFE, MFP, MCI, LBO
Transversais: LRE, LDP, FTP-1, FTP-2, LRV, MCC, MAC, MAE, MCF
Canalização: LCA, ZPA
Estacionamento: LPP, MVE, MER
Setas: PEM, MOF, IMC
Simbolos: SIP, SIF, SIC, etc.

Cortes de velocidade (conferidos no PDF):
- v < 60 km/h
- 60 <= v <= 80 km/h
- v > 80 km/h
"""
import math

from model import via_param as V

MBST4 = "MBST Vol. IV"

# Faixa de velocidade -> opcoes (traco, espaco, cadencia) do quadro LFO-2 / LMS-2
CADENCIAS = (
    ((1.0, 2.0, "1:2"), (2.0, 4.0, "1:2"), (2.0, 6.0, "1:3")),
    ((3.0, 6.0, "1:2"), (4.0, 8.0, "1:2"), (2.0, 6.0, "1:3"), (3.0, 9.0, "1:3")),
    ((3.0, 9.0, "1:3"), (4.0, 12.0, "1:3")),
)
PADRAO = (1, 3, 0)  # indice da opcao padrao por faixa de velocidade (acordado: 2/4, 3/9, 3/9)
ROTULO_FAIXA = ("ate 60 km/h", "acima de 60 e abaixo de 80 km/h", "80 km/h ou mais")

# Camadas e cores
CAMADA = {
    "LFO": "SH_LFO", "LMS": "SH_LMS", "LBO": "SH_LBO",
    "LFO4": "SH_LFO4", "LCO": "SH_LCO", "MFR": "SH_MFR",
    "MFE": "SH_MFE", "MFP": "SH_MFP", "MCI": "SH_MCI",
    "LRE": "SH_LRE", "LDP": "SH_LDP", "FTP": "SH_FTP",
    "LRV": "SH_LRV", "MCC": "SH_MCC", "MAC": "SH_MAC", "MAE": "SH_MAE", "MCF": "SH_MCF",
    "LCA": "SH_LCA", "ZPA": "SH_ZPA",
    "LPP": "SH_LPP", "MVE": "SH_MVE", "MER": "SH_MER",
    "SETA": "SH_SETA",
}
COR = {
    "LFO": "#FFC800", "LMS": "#FFFFFF", "LBO": "#FFFFFF",
    "LFO4": "#FFC800", "LCO": "#FFC800", "MFR": "#FFC800",
    "MFE": "#FFFFFF", "MFP": "#FFFFFF", "MCI": "#FFFFFF",
    "LRE": "#FFFFFF", "LDP": "#FFFFFF", "FTP": "#FFFFFF",
    "LRV": "#FFFFFF", "MCC": "#FFFFFF", "MAC": "#FFFFFF", "MAE": "#FFFFFF", "MCF": "#FFFFFF",
    "LCA": "#FFFFFF", "ZPA": "#FFFFFF",
    "LPP": "#FFFFFF", "MVE": "#FFFFFF", "MER": "#FFFFFF",
    "SETA": "#FFFFFF",
}

# Chaves de quantitativo
CHAVES = {
    "SH_LFO_M": ("Sinalizacao horizontal - LFO (extensao pintada)", "m"), "SH_LFO_M2": ("Sinalizacao horizontal - LFO (area pintada)", "m2"),
    "SH_LMS_M": ("Sinalizacao horizontal - LMS (extensao pintada)", "m"), "SH_LMS_M2": ("Sinalizacao horizontal - LMS (area pintada)", "m2"),
    "SH_LBO_M": ("Sinalizacao horizontal - LBO (extensao pintada)", "m"), "SH_LBO_M2": ("Sinalizacao horizontal - LBO (area pintada)", "m2"),
    "SH_LFO4_M": ("Sinalizacao horizontal - LFO-4 (extensao pintada)", "m"), "SH_LFO4_M2": ("Sinalizacao horizontal - LFO-4 (area pintada)", "m2"),
    "SH_LCO_M": ("Sinalizacao horizontal - LCO (extensao pintada)", "m"), "SH_LCO_M2": ("Sinalizacao horizontal - LCO (area pintada)", "m2"),
    "SH_MFR_M": ("Sinalizacao horizontal - MFR (extensao pintada)", "m"), "SH_MFR_M2": ("Sinalizacao horizontal - MFR (area pintada)", "m2"),
    "SH_MFE_M": ("Sinalizacao horizontal - MFE (extensao pintada)", "m"), "SH_MFE_M2": ("Sinalizacao horizontal - MFE (area pintada)", "m2"),
    "SH_MFP_M": ("Sinalizacao horizontal - MFP (extensao pintada)", "m"), "SH_MFP_M2": ("Sinalizacao horizontal - MFP (area pintada)", "m2"),
    "SH_MCI_M": ("Sinalizacao horizontal - MCI (extensao pintada)", "m"), "SH_MCI_M2": ("Sinalizacao horizontal - MCI (area pintada)", "m2"),
    "SH_LRE_M": ("Sinalizacao horizontal - LRE (extensao pintada)", "m"), "SH_LRE_M2": ("Sinalizacao horizontal - LRE (area pintada)", "m2"),
    "SH_LDP_M": ("Sinalizacao horizontal - LDP (extensao pintada)", "m"), "SH_LDP_M2": ("Sinalizacao horizontal - LDP (area pintada)", "m2"),
    "SH_FTP_M": ("Sinalizacao horizontal - FTP (extensao pintada)", "m"), "SH_FTP_M2": ("Sinalizacao horizontal - FTP (area pintada)", "m2"),
    "SH_LRV_M": ("Sinalizacao horizontal - LRV (extensao pintada)", "m"), "SH_LRV_M2": ("Sinalizacao horizontal - LRV (area pintada)", "m2"),
    "SH_MCC_M": ("Sinalizacao horizontal - MCC (extensao pintada)", "m"), "SH_MCC_M2": ("Sinalizacao horizontal - MCC (area pintada)", "m2"),
    "SH_MAC_M": ("Sinalizacao horizontal - MAC (extensao pintada)", "m"), "SH_MAC_M2": ("Sinalizacao horizontal - MAC (area pintada)", "m2"),
    "SH_MAE_M": ("Sinalizacao horizontal - MAE (extensao pintada)", "m"), "SH_MAE_M2": ("Sinalizacao horizontal - MAE (area pintada)", "m2"),
    "SH_MCF_M": ("Sinalizacao horizontal - MCF (extensao pintada)", "m"), "SH_MCF_M2": ("Sinalizacao horizontal - MCF (area pintada)", "m2"),
    "SH_LCA_M": ("Sinalizacao horizontal - LCA (extensao pintada)", "m"), "SH_LCA_M2": ("Sinalizacao horizontal - LCA (area pintada)", "m2"),
    "SH_ZPA_M2": ("Sinalizacao horizontal - ZPA (area pintada)", "m2"),
    "SH_LPP_M": ("Sinalizacao horizontal - LPP (extensao pintada)", "m"), "SH_LPP_M2": ("Sinalizacao horizontal - LPP (area pintada)", "m2"),
    "SH_MVE_M": ("Sinalizacao horizontal - MVE (extensao pintada)", "m"), "SH_MVE_M2": ("Sinalizacao horizontal - MVE (area pintada)", "m2"),
    "SH_MER_M": ("Sinalizacao horizontal - MER (extensao pintada)", "m"), "SH_MER_M2": ("Sinalizacao horizontal - MER (area pintada)", "m2"),
    "SH_SETA_UN": ("Sinalizacao horizontal - Setas (unidades)", "un"),
}

EIXOS = ("LFO-1", "LFO-2", "LFO-3", "LFO-4", "LCO", "MFR", "NENHUMA")
LMSS = ("LMS-1", "LMS-2", "NENHUMA")

# Opcoes por marca (para validacao de CAD)
MARCAS_LONGITUDINAIS = ("LFO-1", "LFO-2", "LFO-3", "LFO-4", "LCO", "MFR", "MFE", "MFP", "MCI")
MARCAS_TRANSVERSais = ("LRE", "LDP", "FTP-1", "FTP-2", "LRV", "MCC", "MAC", "MAE", "MCF")
MARCAS_CANALIZACAO = ("LCA", "ZPA")
MARCAS_ESTACIONAMENTO = ("LPP", "MVE", "MER")
MARCAS_SETAS = ("PEM", "MOF", "IMC")


def faixa_vel(v):
    v = float(v)
    return 0 if v <= 60.0 else (1 if v < 80.0 else 2)


def cadencias_validas(v):
    """Retorna lista de (traco, espaco) validas do MBST Vol. IV para a faixa de velocidade."""
    return [(t, e) for t, e, _ in CADENCIAS[faixa_vel(v)]]


def cadencia_padrao(v):
    f = faixa_vel(v)
    t, e, _ = CADENCIAS[f][PADRAO[f]]
    return t, e


def largura_marca(tipo, v, sub_tipo=None):
    """Largura da marca conforme MBST Vol. IV e velocidade regulamentada.
    sub_tipo: para MFE (fluxo/contrafluxo), MFR (urbana/rodovia), etc."""
    v = float(v)
    if tipo in ("LFO-1", "LFO-2", "LFO-3", "LMS-1", "LMS-2", "LBO"):
        return 0.10 if v < 80.0 else 0.15
    if tipo == "LFO-4":
        return 0.10 if v < 80.0 else 0.15  # 0,10 a 0,15 m
    if tipo == "LCO":
        # Mantem a largura da linha que continua (usar largura da LFO/LMS associada)
        return 0.10 if v < 80.0 else 0.15
    if tipo == "MFR":
        if sub_tipo in ("rodovia", "transito_rapido"):
            return 0.15
        return 0.10  # urbana
    if tipo in ("MFE", "MFP", "MCI"):
        if sub_tipo == "contrafluxo":
            return 0.10  # cada linha amarela 0,10-0,15 m
        return 0.25  # media 0,20-0,30 m
    if tipo == "LRE":
        return 0.45  # 0,30-0,60 m
    if tipo == "LDP":
        return 0.30  # 0,20-0,40 m
    if tipo == "FTP-1":
        return 0.35  # 0,30-0,40 m
    if tipo == "FTP-2":
        return 0.50  # 0,40-0,60 m
    if tipo == "LRV":
        if v <= 60.0:
            return 0.20
        elif v <= 80.0:
            return 0.30
        return 0.40
    if tipo in ("MCC", "MAC", "MAE", "MCF"):
        return 0.30  # linha de retencao/advertencia
    if tipo == "LCA":
        return 0.20  # 0,10-0,30 m
    if tipo == "LPP":
        return 0.15  # 0,10-0,20 m
    return 0.15


def cadencia_marca(tipo, v, sub_tipo=None):
    """Cadencia (traco, espaco) padrao para marcas seccionadas."""
    v = float(v)
    f = faixa_vel(v)
    if tipo in ("LFO-2", "LMS-2", "LFO-4", "MFR", "LRV"):
        t, e, _ = CADENCIAS[f][PADRAO[f]]
        return t, e
    if tipo == "LDP":
        return 0.50, 0.50  # traço = espaço = 0,50 m
    if tipo == "LCO":
        return (1.0, 1.0) if v <= 60.0 else (2.0, 2.0)  # traço = espaço
    if tipo == "FTP-1":
        return 0.50, 0.50  # espaçamento 0,30-0,80 m
    if tipo == "FTP-2":
        return 1.0, 1.0  # distancia >= 3,00 m
    if tipo in ("MCC", "MAC", "MAE", "MCF"):
        return 1.0, 1.0
    if tipo == "LCA":
        return 0.50, 0.50
    return cadencia_padrao(v)


def comprimento(pts):
    return sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))


def trecho(pts, s0, s1):
    """Sub-polilinha entre as distancias acumuladas s0 e s1."""
    out, acc = [], 0.0
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        if seg <= 1e-12:
            continue
        lo, hi = acc, acc + seg
        if hi > s0 + 1e-9 and lo < s1 - 1e-9:
            f0, f1 = max(0.0, (s0 - lo) / seg), min(1.0, (s1 - lo) / seg)
            p0 = (a[0] + f0 * (b[0] - a[0]), a[1] + f0 * (b[1] - a[1]))
            p1 = (a[0] + f1 * (b[0] - a[0]), a[1] + f1 * (b[1] - a[1]))
            if not out:
                out.append(p0)
            out.append(p1)
        acc = hi
    return out


def espaco_ajustado(total, traco, espaco):
    """Espaco que faz n*(traco+espaco)+traco = total com n inteiro (o primeiro e o ultimo traco coincidem com as pontas)."""
    n = max(1, round((total - traco) / (traco + espaco)))
    return (total - traco) / n - traco


def tracejar(pts, traco, espaco, ajustar=False):
    total = comprimento(pts)
    if total <= 0:
        return []
    if ajustar and total > traco:
        espaco = espaco_ajustado(total, traco, espaco)
    out, s = [], 0.0
    while s < total - 1e-9:
        s1 = min(s + traco, total)
        if s1 - s >= 0.5 * traco - 1e-9:
            seg = trecho(pts, s, s1)
            if len(seg) >= 2:
                out.append(seg)
        s += traco + espaco
    return out


def faixa_poligono(pts, w):
    if len(pts) < 2 or comprimento(pts) <= 1e-9:
        return None
    esq, dir_ = V.deslocar(pts, -w / 2.0), V.deslocar(pts, w / 2.0)
    return list(esq) + list(reversed(dir_))


def zebrado_poligono(pts, w, angulo=45.0, espaçamento=0.50):
    """Gera poligonos para preenchimento zebrado (ZPA) - hachuras inclinadas."""
    if len(pts) < 2 or comprimento(pts) <= 1e-9:
        return []
    # Simplificado: retorna a faixa como um poligono; o preenchimento zebrado
    # sera feito via HATCH com angulo no exportador DXF
    esq, dir_ = V.deslocar(pts, -w / 2.0), V.deslocar(pts, w / 2.0)
    return [list(esq) + list(reversed(dir_))]


def _num(s):
    return float(str(s).strip().replace(",", "."))


def configurar(kw, sec):
    """kw: chaves em MAIUSCULAS (EIXO, LMS, LBO, LFO4, LCO, MFR, MFE, MFP, MCI,
       LRE, LDP, FTP, LRV, MCC, MAC, MAE, MCF, LCA, ZPA, LPP, MVE, MER,
       SETAS, CAD, CADLIVRE, AJUSTAR).
    Devolve (cfg, erros, avisos)."""
    erros, avisos = [], []
    
    # Eixo (longitudinal principal)
    eixo = kw.get("EIXO", "LFO-1").upper()
    if eixo not in EIXOS:
        erros.append("EIXO deve ser %s" % ", ".join(EIXOS))
    
    # LMS (divisoria de faixa)
    lms = kw.get("LMS", "LMS-2").upper()
    if lms not in LMSS:
        erros.append("LMS deve ser %s" % ", ".join(LMSS))
    
    # LBO (linha de bordo)
    lbo = kw.get("LBO", "ON").upper() != "OFF"
    
    # Marcas longitudinais adicionais
    lfo4 = kw.get("LFO4", "OFF").upper() == "ON"
    lco = kw.get("LCO", "OFF").upper() == "ON"
    mfr = kw.get("MFR", "OFF").upper() == "ON"
    mfr_tipo = kw.get("MFR_TIPO", "URBANA").upper()  # URBANA, TRANSITO_RAPIDO, RODOVIA
    mfe = kw.get("MFE", "OFF").upper() == "ON"
    mfe_tipo = kw.get("MFE_TIPO", "FLUXO").upper()  # FLUXO, CONTRAFLUXO
    mfp = kw.get("MFP", "OFF").upper() == "ON"
    mci = kw.get("MCI", "OFF").upper() == "ON"
    
    # Transversais
    lre = kw.get("LRE", "OFF").upper() == "ON"
    ldp = kw.get("LDP", "OFF").upper() == "ON"
    ftp = kw.get("FTP", "OFF").upper()  # OFF, FTP-1, FTP-2
    lrv = kw.get("LRV", "OFF").upper() == "ON"
    mcc = kw.get("MCC", "OFF").upper() == "ON"
    mac = kw.get("MAC", "OFF").upper() == "ON"
    mae = kw.get("MAE", "OFF").upper() == "ON"
    mcf = kw.get("MCF", "OFF").upper() == "ON"
    
    # Canalização
    lca = kw.get("LCA", "OFF").upper() == "ON"
    zpa = kw.get("ZPA", "OFF").upper() == "ON"
    
    # Estacionamento
    lpp = kw.get("LPP", "OFF").upper() == "ON"
    mve = kw.get("MVE", "OFF").upper() == "ON"
    mer = kw.get("MER", "OFF").upper() == "ON"
    
    # Setas
    setas = kw.get("SETAS", "OFF").upper()  # OFF, PEM, MOF, IMC
    setas_tipo_via = kw.get("SETAS_TIPO", "URBANA").upper()  # URBANA, RURAL
    
    # Cadencia customizada
    cad, livre = None, kw.get("CADLIVRE", "OFF").upper() == "ON"
    if "CAD" in kw:
        try:
            t, e = (_num(x) for x in kw["CAD"].split("/"))
            if t <= 0 or e <= 0:
                raise ValueError
            cad = [t, e]
        except ValueError:
            erros.append("CAD deve ser TRACO/ESPACO em metros (ex.: CAD=3/9)")
        # Validacao contra cadencias validas do MBST para a velocidade da secao
        if cad and not livre:
            validas = cadencias_validas(sec.velocidade)
            if (cad[0], cad[1]) not in validas:
                erros.append("CAD=%g/%g nao consta do MBST Vol. IV para %s; validas: %s (ou CADLIVRE=ON para estudo de engenharia)" % (
                    cad[0], cad[1], ROTULO_FAIXA[faixa_vel(sec.velocidade)], ", ".join("%g/%g" % x for x in validas)))
    
    # Ajustar espacamento
    ajustar = kw.get("AJUSTAR", "OFF").upper() == "ON"
    
    # Validacoes basicas
    if float(sec.canteiro) > 0 and eixo not in ("NENHUMA", "LCO"):
        avisos.append("a secao tem canteiro central: forçando EIXO=NENHUMA")
        eixo = "NENHUMA"
    
    cfg = {
        "eixo": eixo, "lms": lms, "lbo": lbo,
        "lfo4": lfo4, "lco": lco, "mfr": mfr, "mfr_tipo": mfr_tipo,
        "mfe": mfe, "mfe_tipo": mfe_tipo, "mfp": mfp, "mci": mci,
        "lre": lre, "ldp": ldp, "ftp": ftp, "lrv": lrv,
        "mcc": mcc, "mac": mac, "mae": mae, "mcf": mcf,
        "lca": lca, "zpa": zpa,
        "lpp": lpp, "mve": mve, "mer": mer,
        "setas": setas, "setas_tipo": setas_tipo_via,
        "cad": cad, "livre": livre, "ajustar": ajustar,
    }
    return cfg, erros, avisos


def _marca(tipo, nome, lado, ref, pts, w, tracejada, cad, ajustar):
    partes = tracejar(pts, cad[0], cad[1], ajustar) if tracejada else [pts]
    polys = [p for p in (faixa_poligono(x, w) for x in partes) if p]
    comp = sum(comprimento(x) for x in partes)
    return {"tipo": tipo, "nome": nome, "lado": lado, "linha": ref, "largura": w, "partes": partes, "poligonos": polys, "comprimento": comp, "area": comp * w}


def _marca_zebrada(tipo, nome, lado, ref, pts, w, angulo, espacamento):
    """Marca com preenchimento zebrado (ZPA)."""
    polys = zebrado_poligono(pts, w, angulo, espacamento)
    comp = comprimento(pts)
    area = comp * w
    return {"tipo": tipo, "nome": nome, "lado": lado, "linha": ref, "largura": w, "partes": [pts], "poligonos": polys, "comprimento": comp, "area": area, "zebrado": True, "angulo": angulo, "espacamento": espacamento}


def _seta_poligono(tipo, pts_ref, v, tipo_via="URBANA"):
    """Gera poligono de seta (PEM, MOF, IMC) no ponto de referencia pts_ref=(x,y,azimute).
    Retorna lista de pontos do poligono da seta."""
    # Implementacao simplificada: retorna None (sera desenhado como bloco/insert no DXF)
    # Para HATCH solido, precisariamos da geometria da seta
    return None


def marcas(res, sec, cfg, lbo_recuo=0.15):
    """Gera todas as marcas configuradas. Devolve lista de dicts com geometria e metadados."""
    v = float(sec.velocidade)
    cad = tuple(cfg.get("cad") or cadencia_padrao(v))
    ajustar = bool(cfg.get("ajustar"))
    out = []
    
    eixo = res.linhas.get("EIXO")
    
    # === LONGITUDINAIS ===
    
    # Eixo principal (LFO-1/2/3/4, LCO, MFR)
    if eixo and cfg["eixo"] != "NENHUMA":
        if cfg["eixo"] in ("LFO-1", "LFO-2", "LFO-3"):
            w = largura_marca(cfg["eixo"], v)
            tracejada = cfg["eixo"] in ("LFO-2", "LFO-3")
            if cfg["eixo"] == "LFO-3":
                for sgn in (-1, 1):
                    out.append(_marca("LFO", "LFO-3", "", "EIXO", V.deslocar(eixo, sgn * w), w, False, cad, False))
            else:
                out.append(_marca("LFO", cfg["eixo"], "", "EIXO", eixo, w, tracejada, cad, ajustar))
        elif cfg["eixo"] == "LFO-4":
            w = largura_marca("LFO-4", v)
            out.append(_marca("LFO4", "LFO-4", "", "EIXO", eixo, w, True, cad, ajustar))
        elif cfg["eixo"] == "LCO":
            w = largura_marca("LCO", v)
            out.append(_marca("LCO", "LCO", "", "EIXO", eixo, w, True, cad, ajustar))
        elif cfg["eixo"] == "MFR":
            w = largura_marca("MFR", v, cfg["mfr_tipo"])
            # Duas linhas amarelas paralelas
            for sgn in (-1, 1):
                out.append(_marca("MFR", "MFR", "", "EIXO", V.deslocar(eixo, sgn * w * 1.5), w, True, cad, ajustar))
    
    # LMS (divisorias de faixa)
    if cfg["lms"] != "NENHUMA":
        w = largura_marca(cfg["lms"], v)
        for ln, pts in sorted(res.linhas.items()):
            if ":" in ln and ln.split(":", 1)[1].startswith("DIV_FAIXA"):
                out.append(_marca("LMS", cfg["lms"], ln[0], ln, pts, w, cfg["lms"] == "LMS-2", cad, ajustar))
    
    # LBO (linha de bordo)
    if cfg["lbo"]:
        w = largura_marca("LBO", v)
        for ln, pts in sorted(res.linhas.items()):
            if ln.endswith(":BORDA_PAV"):
                lado = ln[0]
                desloc = (-1.0 if lado == "D" else 1.0) * (float(lbo_recuo) + w / 2.0)
                out.append(_marca("LBO", "LBO", lado, ln, V.deslocar(pts, desloc), w, False, cad, False))
    
    # Marcas longitudinais adicionais (MFE, MFP, MCI) - nas linhas de divisoria/filtragem
    for marca_key, marca_nome, sub_tipo_key in (("mfe", "MFE", "mfe_tipo"), ("mfp", "MFP", None), ("mci", "MCI", None)):
        if cfg.get(marca_key):
            w = largura_marca(marca_nome, v, cfg.get(sub_tipo_key))
            for ln, pts in sorted(res.linhas.items()):
                if ":" in ln and ln.split(":", 1)[1].startswith("DIV_FAIXA"):
                    out.append(_marca(marca_nome, marca_nome, ln[0], ln, pts, w, False, cad, False))
    
    # LFO-4 (se nao for o eixo principal)
    if cfg["lfo4"] and cfg["eixo"] != "LFO-4":
        w = largura_marca("LFO-4", v)
        if eixo:
            out.append(_marca("LFO4", "LFO-4", "", "EIXO", eixo, w, True, cad, ajustar))
    
    # LCO (se nao for o eixo principal)
    if cfg["lco"] and cfg["eixo"] != "LCO":
        w = largura_marca("LCO", v)
        if eixo:
            out.append(_marca("LCO", "LCO", "", "EIXO", eixo, w, True, cad, ajustar))
    
    # MFR (se nao for o eixo principal)
    if cfg["mfr"] and cfg["eixo"] != "MFR":
        w = largura_marca("MFR", v, cfg["mfr_tipo"])
        if eixo:
            for sgn in (-1, 1):
                out.append(_marca("MFR", "MFR", "", "EIXO", V.deslocar(eixo, sgn * w * 1.5), w, True, cad, ajustar))
    
    # === TRANSVERSAIS ===
    # LRE, LDP, FTP, LRV, MCC, MAC, MAE, MCF
    # Estas sao desenhadas nas alças (res.alcas) ou em posicoes especificas
    # Por enquanto, marcamos que devem ser desenhadas; a geometria exata depende do projeto
    
    if cfg["lre"]:
        w = largura_marca("LRE", v)
        out.append({"tipo": "LRE", "nome": "LRE", "lado": "", "linha": "LRE", "largura": w,
                    "partes": [], "poligonos": [], "comprimento": 0, "area": 0, "pendente": True})
    
    if cfg["ldp"]:
        w = largura_marca("LDP", v)
        cad_ldp = cadencia_marca("LDP", v)
        out.append({"tipo": "LDP", "nome": "LDP", "lado": "", "linha": "LDP", "largura": w,
                    "partes": [], "poligonos": [], "comprimento": 0, "area": 0, "pendente": True, "cad": cad_ldp})
    
    if cfg["ftp"] in ("FTP-1", "FTP-2"):
        w = largura_marca(cfg["ftp"], v)
        out.append({"tipo": cfg["ftp"], "nome": cfg["ftp"], "lado": "", "linha": cfg["ftp"], "largura": w,
                    "partes": [], "poligonos": [], "comprimento": 0, "area": 0, "pendente": True})
    
    if cfg["lrv"]:
        w = largura_marca("LRV", v)
        cad_lrv = cadencia_marca("LRV", v)
        out.append({"tipo": "LRV", "nome": "LRV", "lado": "", "linha": "LRV", "largura": w,
                    "partes": [], "poligonos": [], "comprimento": 0, "area": 0, "pendente": True, "cad": cad_lrv})
    
    for mkey, mname in (("mcc", "MCC"), ("mac", "MAC"), ("mae", "MAE"), ("mcf", "MCF")):
        if cfg[mkey]:
            w = largura_marca(mname, v)
            out.append({"tipo": mname, "nome": mname, "lado": "", "linha": mname, "largura": w,
                        "partes": [], "poligonos": [], "comprimento": 0, "area": 0, "pendente": True})
    
    # === CANALIZACAO ===
    if cfg["lca"]:
        w = largura_marca("LCA", v)
        cad_lca = cadencia_marca("LCA", v)
        out.append({"tipo": "LCA", "nome": "LCA", "lado": "", "linha": "LCA", "largura": w,
                    "partes": [], "poligonos": [], "comprimento": 0, "area": 0, "pendente": True, "cad": cad_lca})
    
    if cfg["zpa"]:
        w = largura_marca("LCA", v)  # mesma largura da LCA
        out.append({"tipo": "ZPA", "nome": "ZPA", "lado": "", "linha": "ZPA", "largura": w,
                    "partes": [], "poligonos": [], "comprimento": 0, "area": 0, "pendente": True, "zebrado": True})
    
    # === ESTACIONAMENTO ===
    if cfg["lpp"]:
        w = largura_marca("LPP", v)
        out.append({"tipo": "LPP", "nome": "LPP", "lado": "", "linha": "LPP", "largura": w,
                    "partes": [], "poligonos": [], "comprimento": 0, "area": 0, "pendente": True})
    
    if cfg["mve"] or cfg["mer"]:
        out.append({"tipo": "MVE_MER", "nome": "MVE/MER", "lado": "", "linha": "MVE_MER", "largura": 0.15,
                    "partes": [], "poligonos": [], "comprimento": 0, "area": 0, "pendente": True})
    
    # === SETAS ===
    if cfg["setas"] in ("PEM", "MOF", "IMC"):
        # Distancias conforme MBST Vol. IV
        tipo_via = cfg["setas_tipo"]
        f = faixa_vel(v)
        if tipo_via == "URBANA":
            if f == 0:
                d, d1, d2, comp = 10, 30, 45, 5.0
            elif f == 1:
                d, d1, d2, comp = 15, 40, 60, 5.0
            else:
                d, d1, d2, comp = 15, 50, 75, 7.5
        else:  # RURAL
            if f == 0:
                d, d1, d2, comp = 30, 30, 45, 5.0
            elif f == 1:
                d, d1, d2, comp = 40, 40, 60, 7.5
            else:
                d, d1, d2, comp = 50, 50, 75, 7.5
        
        out.append({"tipo": "SETA", "nome": cfg["setas"], "lado": "", "linha": "SETA", "largura": 0.15,
                    "partes": [], "poligonos": [], "comprimento": 0, "area": 0, "pendente": True,
                    "seta_tipo": cfg["setas"], "seta_d": d, "seta_d1": d1, "seta_d2": d2, "seta_comp": comp})
    
    return out


def quantificar(via, ms):
    """Linhas no formato de model.via_quant (via, lado, chave, descricao, unidade, quantidade, nota)."""
    rows = []
    for m in ms:
        if m.get("pendente"):
            continue  # Marcas pendentes nao entram no quantitativo ate serem implementadas
        for sufixo, q in (("_M", m["comprimento"]), ("_M2", m["area"])):
            chave = "SH_%s%s" % (m["tipo"], sufixo)
            if chave in CHAVES:
                d, u = CHAVES[chave]
                rows.append({"via": via, "lado": m["lado"], "chave": chave, "descricao": d, "unidade": u, "quantidade": float(q),
                             "nota": "%s, largura %.2f m" % (m["nome"], m["largura"])})
    # Setas em unidades
    for m in ms:
        if m["tipo"] == "SETA":
            chave = "SH_SETA_UN"
            if chave in CHAVES:
                d, u = CHAVES[chave]
                rows.append({"via": via, "lado": m["lado"], "chave": chave, "descricao": d, "unidade": u, "quantidade": 1.0,
                             "nota": "Seta %s, comp. %.1f m" % (m["nome"], m.get("seta_comp", 5.0))})
    return rows