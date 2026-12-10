"""Vias parametrizadas (estilo corridor) - nucleo geometrico, sem Qt.

O usuario traca o eixo como polilinha; a secao-tipo (faixas, acostamento, estacionamento, sarjeta, meio-fio, passeio, inclinacoes, canteiro) gera linhas, preenchimentos
e ALCAS DE POSICAO onde a sinalizacao se prende, com a referencia da norma em cada alca. Convencoes: deslocamento positivo = lado DIREITO no sentido do tracado;
azimute topografico (graus, de Norte, horario); cotas relativas ao eixo (z=0 no eixo). Todo valor numerico e livre; os valores padrao sao de partida.

Fontes: MBST Vol. I (placas, 3.13) e Vol. IV (marcas), CONTRAN 2022; ABNT NBR 9050; caderno de encargos SUDECAP/PBH (valores de partida).
"""
from __future__ import annotations
import math
from dataclasses import asdict, dataclass, field

MBST1, MBST4, NBR9050, SUDECAP = "MBST Vol. I (2022)", "MBST Vol. IV (2022)", "ABNT NBR 9050", "SUDECAP/PBH"

MARCAS = {  # (minimo, maximo, fonte) em metros
    "LFO-1": (0.10, 0.15, MBST4 + " 4.1.1 p.11"), "LFO-2": (0.10, 0.15, MBST4 + " 4.1.2 p.13"),
    "LFO-3": (0.10, 0.15, MBST4 + " 4.1.3 p.15 (cada linha e a distancia entre elas)"), "LFO-4": (0.10, 0.15, MBST4 + " 4.1.4 p.17"),
    "LMS-1": (0.10, 0.15, MBST4 + " 4.2.1 p.22"), "LMS-2": (0.10, 0.15, MBST4 + " 4.2.2 p.24"), "LBO": (0.10, 0.15, MBST4 + " 4.3 p.26"),
    "LPP": (0.10, 0.20, MBST4 + " 7.1 p.69"), "LRE": (0.30, 0.60, MBST4 + " 5.1 p.38"), "LDP": (0.20, 0.40, MBST4 + " 5.3 p.45"),
    "FTP-1": (0.30, 0.40, MBST4 + " 5.4 p.47 (largura das linhas; distancia 0,30-0,80)"), "FTP-2": (0.40, 0.60, MBST4 + " 5.4 p.47"),
    "MFE": (0.20, 0.30, MBST4 + " 4.5.1 p.31"), "MFP": (0.20, 0.30, MBST4 + " 4.5.2 p.33"), "MCI": (0.20, 0.30, MBST4 + " 4.5.4 p.36"),
}
LBO_RECUO = (0.10, 0.20)
LBO_BARREIRA = {"urbana": 0.30, "rural": 0.50}
MVE_DIST_MEIOFIO = {"auto": 2.20, "comercial": 2.70}
FAIXA_LARG = {"adjacente_guia": (3.00, 3.50), "nao_adjacente": (2.70, 3.50), "rodovia": (3.00, 3.50), "excecao": (2.50, 4.00)}
CICLOFAIXA_MIN = {"unico": 1.50, "duplo": 2.50}
FAIXA_LIVRE_MIN, FAIXA_SERVICO_REC, PASSEIO_INCL_MAX = 1.20, 0.70, 3.0

# Valores de partida SUDECAP/PBH (qualquer valor pode ser digitado no lugar): meio-fio A 30 x 14,2/12 cm e B 40 x 15/12 cm (tabela PBH 18.71);
# sarjeta 50 x 10 cm, tipos A/B/C com declividade transversal 3/15/25 % (caderno de encargos cap. 19.17). A altura EXPOSTA da face nao consta: 0,15 m e valor de trabalho.
PRESETS_MEIO_FIO = {
    "SUDECAP_A": {"meio_fio_larg": 0.12, "meio_fio_base": 0.142, "meio_fio_total": 0.30, "meio_fio_altura": 0.15},
    "SUDECAP_B": {"meio_fio_larg": 0.12, "meio_fio_base": 0.15, "meio_fio_total": 0.40, "meio_fio_altura": 0.15},
}
PRESETS_SARJETA = {
    "SUDECAP_A": {"sarjeta": 0.50, "sarjeta_esp": 0.10, "sarjeta_incl": 3.0},
    "SUDECAP_B": {"sarjeta": 0.50, "sarjeta_esp": 0.10, "sarjeta_incl": 15.0},
    "SUDECAP_C": {"sarjeta": 0.50, "sarjeta_esp": 0.10, "sarjeta_incl": 25.0},
}
PLACA = {  # MBST Vol. I 3.13 pp.17-19
    "urbana": {"afast": 0.30, "afast_curva": 0.40, "alt_borda": (2.0, 2.5), "alt_suspensa": 4.6, "ref": "borda da pista", "fonte": MBST1 + " 3.13 p.18"},
    "rural": {"afast": 1.20, "afast_barreira": 0.80, "alt_borda": (1.2, 1.2), "alt_suspensa": 5.5, "ref": "bordo externo do acostamento (ou da pista)", "fonte": MBST1 + " 3.13 p.19"},
}
PLACA_ANGULO = (93.0, 95.0)
PLACA_DIAM = {"urbana_min": 0.40, "urbana_rec": 0.50, "transito_rapido_rec": 0.75}   # MBST Vol. I 3.7 pp.12-13


def largura_linha(tipo, v_kmh):
    """LFO-1/2, LMS-1/2 e LBO: 0,10 m (v < 80) / 0,15 m (v >= 80) - sinais de comparacao ilegiveis na extracao do PDF, conferir; demais: ponto medio."""
    t = str(tipo).upper()
    if t in ("LFO-1", "LFO-2", "LMS-1", "LMS-2", "LBO"):
        return 0.10 if float(v_kmh) < 80.0 else 0.15
    lo, hi, _ = MARCAS[t]
    return round((lo + hi) / 2.0, 3)


@dataclass
class Lado:
    faixas: list = field(default_factory=lambda: [3.50])
    acostamento: float = 0.0
    estacionamento: float = 0.0
    sarjeta: float = 0.30
    sarjeta_incl: float = 5.0
    meio_fio_larg: float = 0.15
    meio_fio_altura: float = 0.15
    meio_fio_tipo: str = "reto"
    meio_fio_base: float = 0.0
    meio_fio_total: float = 0.0
    sarjeta_esp: float = 0.0
    passeio: float = 2.00
    faixa_servico: float = 0.70
    faixa_acesso: float = 0.0
    passeio_incl: float = 2.0


@dataclass
class Secao:
    nome: str = "LOCAL2F"
    esq: Lado = field(default_factory=Lado)
    dir: Lado = field(default_factory=Lado)
    canteiro: float = 0.0
    abaulamento: float = 2.0
    velocidade: float = 40.0


def secao_de_dict(d):
    d = dict(d)
    esq, dr = d.pop("esq", {}), d.pop("dir", {})
    return Secao(esq=Lado(**esq), dir=Lado(**dr), **d)


def secao_para_dict(s):
    """Serializa Secao para dict (compatível com asdict mas mais robusto).
    Aceita tanto objeto Secao quanto dict (já serializado)."""
    if isinstance(s, dict):
        return s
    return {
        "nome": s.nome,
        "esq": {
            "faixas": list(s.esq.faixas),
            "acostamento": s.esq.acostamento,
            "estacionamento": s.esq.estacionamento,
            "sarjeta": s.esq.sarjeta,
            "sarjeta_incl": s.esq.sarjeta_incl,
            "meio_fio_larg": s.esq.meio_fio_larg,
            "meio_fio_altura": s.esq.meio_fio_altura,
            "meio_fio_tipo": s.esq.meio_fio_tipo,
            "meio_fio_base": s.esq.meio_fio_base,
            "meio_fio_total": s.esq.meio_fio_total,
            "sarjeta_esp": s.esq.sarjeta_esp,
            "passeio": s.esq.passeio,
            "faixa_servico": s.esq.faixa_servico,
            "faixa_acesso": s.esq.faixa_acesso,
            "passeio_incl": s.esq.passeio_incl,
        },
        "dir": {
            "faixas": list(s.dir.faixas),
            "acostamento": s.dir.acostamento,
            "estacionamento": s.dir.estacionamento,
            "sarjeta": s.dir.sarjeta,
            "sarjeta_incl": s.dir.sarjeta_incl,
            "meio_fio_larg": s.dir.meio_fio_larg,
            "meio_fio_altura": s.dir.meio_fio_altura,
            "meio_fio_tipo": s.dir.meio_fio_tipo,
            "meio_fio_base": s.dir.meio_fio_base,
            "meio_fio_total": s.dir.meio_fio_total,
            "sarjeta_esp": s.dir.sarjeta_esp,
            "passeio": s.dir.passeio,
            "faixa_servico": s.dir.faixa_servico,
            "faixa_acesso": s.dir.faixa_acesso,
            "passeio_incl": s.dir.passeio_incl,
        },
        "canteiro": s.canteiro,
        "abaulamento": s.abaulamento,
        "velocidade": s.velocidade,
    }


def padroes():
    return {
        "LOCAL2F": Secao("LOCAL2F", Lado(faixas=[3.00], estacionamento=2.20), Lado(faixas=[3.00], estacionamento=2.20), 0.0, 2.0, 30.0),
        "COLETORA4F": Secao("COLETORA4F", Lado(faixas=[3.50, 3.50]), Lado(faixas=[3.50, 3.50]), 0.0, 2.0, 50.0),
        "AVENIDA_CANTEIRO": Secao("AVENIDA_CANTEIRO", Lado(faixas=[3.50, 3.50]), Lado(faixas=[3.50, 3.50]), 3.00, 2.0, 60.0),
    }


def perfil_lado(sec, lado):
    """[(nome, offset>=0, z)] do eixo para fora, lado 'D' ou 'E'."""
    L = sec.dir if lado == "D" else sec.esq
    ab = float(sec.abaulamento) / 100.0
    x0 = float(sec.canteiro) / 2.0
    out = [("EIXO", 0.0, 0.0)]
    if x0 > 0:
        out.append(("CANTEIRO_BORDA", x0, 0.0))
    x, z, n = x0, 0.0, len(L.faixas)
    for i, w in enumerate(L.faixas, 1):
        x += float(w)
        z = -ab * (x - x0)
        out.append(("DIV_FAIXA_%d" % i if i < n else "LIMITE_FAIXAS", x, z))
    for nome, w in (("LIMITE_ACOSTAMENTO", L.acostamento), ("LIMITE_ESTACIONAMENTO", L.estacionamento)):
        if w > 0:
            x += float(w)
            z = -ab * (x - x0)
            out.append((nome, x, z))
    out.append(("BORDA_PAV", x, z))
    x += float(L.sarjeta)
    z -= float(L.sarjeta) * float(L.sarjeta_incl) / 100.0
    out.append(("PE_MEIO_FIO", x, z))
    z += float(L.meio_fio_altura)
    out.append(("GUIA_TOPO_INT", x, z))
    x += float(L.meio_fio_larg)
    out.append(("GUIA_TOPO_EXT", x, z))
    inc, pos = float(L.passeio_incl) / 100.0, 0.0
    livre = max(0.0, float(L.passeio) - float(L.faixa_servico) - float(L.faixa_acesso))
    for nome, w in (("PASSEIO_SERVICO_FIM", L.faixa_servico), ("PASSEIO_LIVRE_FIM", livre), ("PASSEIO_EXT", L.faixa_acesso)):
        if w > 0:
            pos += float(w)
            out.append((nome, x + pos, z + inc * pos))
    return out


def largura_total(sec):
    return max(p[1] for p in perfil_lado(sec, "D")) + max(p[1] for p in perfil_lado(sec, "E"))


def validar(sec):
    av = []
    for lado, L in (("D", sec.dir), ("E", sec.esq)):
        n = len(L.faixas)
        for i, w in enumerate(L.faixas, 1):
            adj = (i == n and L.acostamento <= 0 and L.estacionamento <= 0)
            lo, hi = FAIXA_LARG["adjacente_guia" if adj else "nao_adjacente"]
            if w < FAIXA_LARG["excecao"][0] or w > FAIXA_LARG["excecao"][1]:
                av.append(("ERRO", "lado %s faixa %d: %.2f m fora de 2,50-4,00 m (%s 4.2.2 p.25)" % (lado, i, w, MBST4)))
            elif w < lo:
                av.append(("AVISO", "lado %s faixa %d: %.2f m abaixo do minimo %.2f m para faixa %s (%s p.25)" % (lado, i, w, lo, "adjacente a guia" if adj else "nao adjacente", MBST4)))
        if L.passeio > 0:
            livre = L.passeio - L.faixa_servico - L.faixa_acesso
            if livre < FAIXA_LIVRE_MIN:
                av.append(("ERRO", "lado %s: faixa livre %.2f m < %.2f m (%s 6.12)" % (lado, livre, FAIXA_LIVRE_MIN, NBR9050)))
            if L.faixa_servico < FAIXA_SERVICO_REC:
                av.append(("AVISO", "lado %s: faixa de servico %.2f m < %.2f m recomendada em calcadas novas (%s 6.12)" % (lado, L.faixa_servico, FAIXA_SERVICO_REC, NBR9050)))
            if L.passeio_incl > PASSEIO_INCL_MAX:
                av.append(("ERRO", "lado %s: inclinacao transversal do passeio %.1f %% > %.0f %% (%s 6.12.1)" % (lado, L.passeio_incl, PASSEIO_INCL_MAX, NBR9050)))
    if sec.abaulamento <= 0:
        av.append(("AVISO", "abaulamento 0 %: sem escoamento transversal (conferir projeto de drenagem)"))
    if sec.velocidade <= 0:
        av.append(("ERRO", "velocidade regulamentada deve ser positiva"))
    return av


def _d(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


def arredondar(pts, raio, passo_ang=5.0):
    """Concordancia circular de raio `raio` em cada vertice interno (reduz o raio se o trecho for curto)."""
    pts = [(float(x), float(y)) for x, y in pts]
    if raio <= 0 or len(pts) < 3:
        return pts
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        A, V, B = pts[i - 1], pts[i], pts[i + 1]
        la, lb = _d(A, V), _d(V, B)
        if la < 1e-9 or lb < 1e-9:
            continue
        u1 = ((A[0] - V[0]) / la, (A[1] - V[1]) / la)
        u2 = ((B[0] - V[0]) / lb, (B[1] - V[1]) / lb)
        th = math.acos(max(-1.0, min(1.0, u1[0] * u2[0] + u1[1] * u2[1])))
        dfl = math.pi - th
        if dfl < 1e-4 or th < 1e-4:
            out.append(V)
            continue
        t = raio * math.tan(dfl / 2.0)
        lim = min(la if i == 1 else 0.5 * la, lb if i == len(pts) - 2 else 0.5 * lb)
        r = raio
        if t > lim:
            r, t = lim / math.tan(dfl / 2.0), lim
        T1 = (V[0] + u1[0] * t, V[1] + u1[1] * t)
        T2 = (V[0] + u2[0] * t, V[1] + u2[1] * t)
        bx, by = u1[0] + u2[0], u1[1] + u2[1]
        bl = math.hypot(bx, by)
        if bl < 1e-12:
            out.append(V)
            continue
        dc = r / math.sin(th / 2.0)
        C = (V[0] + bx / bl * dc, V[1] + by / bl * dc)
        a1, a2 = math.atan2(T1[1] - C[1], T1[0] - C[0]), math.atan2(T2[1] - C[1], T2[0] - C[0])
        da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
        n = max(2, int(math.ceil(abs(math.degrees(da)) / max(0.5, passo_ang))))
        for k in range(n + 1):
            a = a1 + da * k / n
            out.append((C[0] + r * math.cos(a), C[1] + r * math.sin(a)))
    out.append(pts[-1])
    ded = [out[0]]
    for p in out[1:]:
        if _d(ded[-1], p) > 1e-9:
            ded.append(p)
    ded[-1] = pts[-1]
    return ded


def _tang(pts, i):
    a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
    L = _d(a, b) or 1.0
    return ((b[0] - a[0]) / L, (b[1] - a[1]) / L)


def deslocar(pts, d, limite_mitra=4.0):
    """Paralela a distancia d (positivo = direita), juncao em mitra limitada."""
    out, n = [], len(pts)
    for i in range(n):
        if i == 0 or i == n - 1:
            tx, ty = _tang(pts, i)
            out.append((pts[i][0] + ty * d, pts[i][1] - tx * d))
            continue
        a, v, b = pts[i - 1], pts[i], pts[i + 1]
        la, lb = _d(a, v) or 1.0, _d(v, b) or 1.0
        t1, t2 = ((v[0] - a[0]) / la, (v[1] - a[1]) / la), ((b[0] - v[0]) / lb, (b[1] - v[1]) / lb)
        n1, n2 = (t1[1], -t1[0]), (t2[1], -t2[0])
        mx, my = n1[0] + n2[0], n1[1] + n2[1]
        ml = math.hypot(mx, my)
        if ml < 1e-9:
            out.append((v[0] + n1[0] * d, v[1] + n1[1] * d))
            continue
        mx, my = mx / ml, my / ml
        cs = max(mx * n1[0] + my * n1[1], 1.0 / limite_mitra)
        out.append((v[0] + mx * d / cs, v[1] + my * d / cs))
    return out


def estacionar(pts, passo):
    """[(s, x, y, az)] a cada `passo` m mais o fim; az topografico (graus, de Norte)."""
    acc = [0.0]
    for i in range(1, len(pts)):
        acc.append(acc[-1] + _d(pts[i - 1], pts[i]))
    total = acc[-1]
    if total <= 0:
        return []
    ss, s = [], 0.0
    while s < total - 1e-9:
        ss.append(s)
        s += passo
    ss.append(total)
    out, j = [], 0
    for s in ss:
        while j < len(pts) - 2 and acc[j + 1] < s - 1e-12:
            j += 1
        seg = (acc[j + 1] - acc[j]) or 1.0
        f = min(1.0, max(0.0, (s - acc[j]) / seg))
        x, y = pts[j][0] + f * (pts[j + 1][0] - pts[j][0]), pts[j][1] + f * (pts[j + 1][1] - pts[j][1])
        az = (90.0 - math.degrees(math.atan2(pts[j + 1][1] - pts[j][1], pts[j + 1][0] - pts[j][0]))) % 360.0
        out.append((s, x, y, az))
    return out


def _ponto_em(pts, s):
    acc = 0.0
    for i in range(len(pts) - 1):
        L = _d(pts[i], pts[i + 1])
        if acc + L >= s - 1e-12 or i == len(pts) - 2:
            f = 0.0 if L == 0 else min(1.0, max(0.0, (s - acc) / L))
            return (pts[i][0] + f * (pts[i + 1][0] - pts[i][0]), pts[i][1] + f * (pts[i + 1][1] - pts[i][1]))
        acc += L
    return pts[-1]


def raio_local(pts, s, total, d=5.0):
    a, b, c = _ponto_em(pts, max(0.0, s - d)), _ponto_em(pts, s), _ponto_em(pts, min(total, s + d))
    area2 = abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]))
    return float("inf") if area2 < 1e-9 else _d(b, c) * _d(a, c) * _d(a, b) / (2.0 * area2)


USOS = {
    "EIXO": ("LFO", "linha de divisao de fluxos opostos sobre o eixo", MBST4 + " 4.1 (colocacao: em geral sobre o eixo da pista)"),
    "DIV_FAIXA": ("LMS", "linha de divisao de fluxos de mesmo sentido", MBST4 + " 4.2"),
    "LIMITE_FAIXAS": ("LBO", "linha de bordo (recuada de 0,10-0,20 m do limite da pista de rolamento)", MBST4 + " 4.3 p.27"),
    "BORDA_PAV": ("LPP", "linha de proibicao de estacionar/parar, junto a sarjeta", MBST4 + " 7.1 p.69"),
    "PE_MEIO_FIO": ("GUIA", "referencia do meio-fio (distancias a partir do meio-fio)", MBST4 + " 5.1/5.3/7.2"),
    "PASSEIO_EXT": ("LIMITE_PASSEIO", "limite externo do passeio", NBR9050 + " 6.12"),
}


@dataclass
class ViaGerada:
    eixo: list
    linhas: dict = field(default_factory=dict)
    poligonos: dict = field(default_factory=dict)
    alcas: list = field(default_factory=list)
    avisos: list = field(default_factory=list)
    comprimento: float = 0.0
    meta: dict = field(default_factory=dict)


def gerar(eixo, sec, raio=0.0, passo=10.0, lbo_recuo=0.15, alcas=True, placas=True, tipo_via="urbana", placa_larg=0.50, curva_r_max=1000.0, afast_placa=None):
    pts = arredondar(eixo, float(raio)) if raio and raio > 0 else [(float(x), float(y)) for x, y in eixo]
    if len(pts) < 2:
        raise ValueError("o eixo precisa de pelo menos 2 pontos")
    res = ViaGerada(eixo=pts)
    res.comprimento = sum(_d(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    res.avisos = [m for _, m in validar(sec)]
    perf = {"D": perfil_lado(sec, "D"), "E": perfil_lado(sec, "E")}
    linhas = {}
    for lado, sgn in (("D", 1.0), ("E", -1.0)):
        for nome, off, z in perf[lado]:
            if nome == "EIXO":
                continue
            linhas["%s:%s" % (lado, nome)] = deslocar(pts, sgn * off)
            res.meta["%s:%s" % (lado, nome)] = (lado, off, z)
    linhas["EIXO"] = list(pts)
    res.linhas = linhas
    maxoff = max(max(p[1] for p in perf["D"]), max(p[1] for p in perf["E"]))
    if raio and raio > 0 and maxoff >= raio:
        res.avisos.append("o raio do eixo (%.2f m) e menor que a largura lateral maxima (%.2f m): as paralelas internas podem se cruzar" % (raio, maxoff))

    def lin(lado, nome):
        return linhas.get("%s:%s" % (lado, nome))

    def poly(a, b):
        return list(a) + list(reversed(b)) if a and b else None
    p = poly(lin("E", "BORDA_PAV"), lin("D", "BORDA_PAV"))
    if p:
        res.poligonos["PAVIMENTO"] = p
    for lado in ("D", "E"):
        for nome, a, b in (("SARJETA", "BORDA_PAV", "PE_MEIO_FIO"), ("MEIO_FIO", "GUIA_TOPO_INT", "GUIA_TOPO_EXT")):
            p = poly(lin(lado, a), lin(lado, b))
            if p:
                res.poligonos["%s_%s" % (nome, lado)] = p
        ext = next((n for n in ("PASSEIO_EXT", "PASSEIO_LIVRE_FIM", "PASSEIO_SERVICO_FIM") if lin(lado, n)), None)
        if ext:
            res.poligonos["PASSEIO_%s" % lado] = poly(lin(lado, "GUIA_TOPO_EXT"), lin(lado, ext))
    if sec.canteiro > 0:
        res.poligonos["CANTEIRO"] = poly(lin("E", "CANTEIRO_BORDA"), lin("D", "CANTEIRO_BORDA"))
    if alcas:
        for est, x, y, az in estacionar(pts, float(passo)):
            for lado, sgn in (("D", 1.0), ("E", -1.0)):
                for nome, off, z in perf[lado]:
                    base = "DIV_FAIXA" if nome.startswith("DIV_FAIXA") else nome
                    if (nome == "EIXO" and lado == "E") or base not in USOS:
                        continue
                    uso, desc, fonte = USOS[base]
                    o = sgn * (max(0.0, off - float(lbo_recuo)) if uso == "LBO" else off)
                    res.alcas.append(_alca(est, x, y, az, o, "C" if nome == "EIXO" else lado, nome, uso, desc, fonte, z))
                    if uso == "GUIA":
                        for k, dist in MVE_DIST_MEIOFIO.items():
                            res.alcas.append(_alca(est, x, y, az, sgn * (off - dist), lado, nome, "MVE_" + k.upper(),
                                                   "linha de fechamento da marca delimitadora de parada a %.2f m do meio-fio" % dist, MBST4 + " 7.2 p.71", z))
        if placas and tipo_via in PLACA:
            _alcas_placas(res, pts, sec, perf, passo, tipo_via, float(placa_larg), float(curva_r_max), afast_placa)
    return res


def _alcas_placas(res, pts, sec, perf, passo, tipo_via, larg, curva_r, afast_fixo):
    pl = PLACA[tipo_via]
    for lado, sgn, L in (("D", 1.0, sec.dir), ("E", -1.0, sec.esq)):
        ref = "PE_MEIO_FIO" if tipo_via == "urbana" else ("LIMITE_ACOSTAMENTO" if L.acostamento > 0 else "BORDA_PAV")
        base = next((p for p in perf[lado] if p[0] == ref), None) or next(p for p in perf[lado] if p[0] == "BORDA_PAV")
        if tipo_via == "urbana" and L.passeio > 0:
            serv_fim = base[1] + L.meio_fio_larg + L.faixa_servico
            for af in {(afast_fixo if afast_fixo is not None else pl["afast"]), pl["afast_curva"]}:
                if base[1] + af + larg > serv_fim + 1e-9:
                    res.avisos.append("lado %s: placa de %.2f m com afastamento %.2f m invade a faixa livre da calcada (a faixa de servico termina a %.2f m do meio-fio; NBR 9050)" % (lado, larg, af, serv_fim - base[1]))
                    break
        for est, x, y, az in estacionar(pts, float(passo)):
            curva = raio_local(pts, est, res.comprimento) < curva_r
            af = pl["afast_curva"] if (curva and tipo_via == "urbana") else pl["afast"]
            if afast_fixo is not None:
                af = float(afast_fixo)
            extra = {"afastamento_min": af, "altura_borda_inf": pl["alt_borda"], "altura_suspensa_min": pl["alt_suspensa"], "em_curva": bool(curva),
                     "angulo_placa": PLACA_ANGULO, "referencia": pl["ref"]}
            desc = "borda lateral da placa (afastamento minimo %.2f m da %s; borda inferior a %.1f-%.1f m do solo; angulo %d-%d graus ao fluxo)" % (
                af, pl["ref"], pl["alt_borda"][0], pl["alt_borda"][1], PLACA_ANGULO[0], PLACA_ANGULO[1])
            res.alcas.append(_alca(est, x, y, az, sgn * (base[1] + af), lado, ref, "PLACA_" + tipo_via.upper(), desc, pl["fonte"], base[2], extra))


def _alca(est, x, y, az, off, lado, nome, uso, desc, fonte, z, extra=None):
    t = math.radians(90.0 - az)
    nx, ny = math.cos(t - math.pi / 2), math.sin(t - math.pi / 2)   # normal a direita do sentido
    d = {"estaca": round(est, 3), "x": round(x + nx * off, 4), "y": round(y + ny * off, 4), "az": round(az, 3), "lado": lado, "ref": nome,
         "offset": round(off, 4), "z": round(z, 4), "uso": uso, "descricao": desc, "fonte": fonte}
    if extra:
        d.update(extra)
    return d
