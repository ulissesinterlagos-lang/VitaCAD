"""VitaCAD - via_quant (Bloco IV-E): quantitativos das vias parametrizadas. Modulo puro (sem Qt).

Fonte: a geometria regenerada de cada via (model.vias) com a secao ATUAL (model.vias_secoes) e os parametros guardados na via
(raio, passo, lbo, placas...). Se a secao foi alterada depois de a via ser desenhada, os numeros refletem a secao atual:
use VIA APAGAR + VIA REGERAR para desenho e quantitativo voltarem a coincidir (o relatorio avisa quando a via nao esta desenhada).
Nada aqui tem preco: precos entram em model/orcamento.py, a partir de uma tabela do usuario.
"""
import csv
import math

CHAVES = {
    "EIXO_M": ("Extensao do eixo", "m"),
    "PAV_M2": ("Pavimento da pista (area entre as bordas de pavimento)", "m2"),
    "SARJETA_M": ("Sarjeta - extensao", "m"),
    "SARJETA_M2": ("Sarjeta - area", "m2"),
    "SARJETA_M3": ("Sarjeta - volume (area x espessura da secao)", "m3"),
    "MEIOFIO_M": ("Meio-fio - extensao (linha GUIA_TOPO_INT)", "m"),
    "PASSEIO_M2": ("Passeio - area", "m2"),
    "CANTEIRO_M2": ("Canteiro central - area", "m2"),
    "LINHA_DIV_FAIXA_M": ("Linhas divisorias de faixa (referencia para a sinalizacao horizontal)", "m"),
    "LINHA_BORDA_PISTA_M": ("Linhas de limite das faixas (referencia para a LBO)", "m"),
    "PLACA_UN": ("Placas - posicoes previstas (tipo de placa a definir)", "un"),
}
ORDEM = list(CHAVES)


def poly_area(pts):
    n = len(pts)
    if n < 3:
        return 0.0
    return abs(sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))) / 2.0


def poly_len(pts):
    return sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))


def gerar_res(defn, sec):
    from model import via_param as V
    return V.gerar(defn["eixo"], sec, defn.get("raio", 0.0), defn.get("passo", 10.0), defn.get("lbo", 0.15), defn.get("alcas", True),
                   defn.get("placas", True), defn.get("tipo", "urbana"), defn.get("placa_larg", 0.50), 1000.0, defn.get("afast"))


def _lado(nome):
    return nome[-1] if nome[-2:] in ("_D", "_E") else ""


def quantificar_res(via, sec, res):
    """Linhas de quantitativo de uma ViaGerada: dicts via, lado ('D','E' ou ''), chave, descricao, unidade, quantidade, nota."""
    rows = []

    def add(chave, lado, q, nota=""):
        d, u = CHAVES[chave]
        rows.append({"via": via, "lado": lado, "chave": chave, "descricao": d, "unidade": u, "quantidade": float(q), "nota": nota})

    add("EIXO_M", "", res.comprimento, "comprimento do eixo ja arredondado pelo raio")
    pav = res.poligonos.get("PAVIMENTO")
    if pav:
        add("PAV_M2", "", poly_area(pav))
    for ln, pts in sorted(res.linhas.items()):
        if ":" not in ln:
            continue
        lado, nome = ln.split(":", 1)
        if nome == "PE_MEIO_FIO":
            add("SARJETA_M", lado, poly_len(pts))
        elif nome == "GUIA_TOPO_INT":
            add("MEIOFIO_M", lado, poly_len(pts))
        elif nome.startswith("DIV_FAIXA"):
            add("LINHA_DIV_FAIXA_M", lado, poly_len(pts), nome)
        elif nome == "LIMITE_FAIXAS":
            add("LINHA_BORDA_PISTA_M", lado, poly_len(pts))
    for pn, pts in sorted(res.poligonos.items()):
        lado = _lado(pn)
        if pn.startswith("SARJETA_"):
            a = poly_area(pts)
            add("SARJETA_M2", lado, a)
            esp = float((sec.dir if lado == "D" else sec.esq).sarjeta_esp)
            if esp > 0:
                add("SARJETA_M3", lado, a * esp, "espessura %.3f m" % esp)
        elif pn.startswith("PASSEIO_"):
            add("PASSEIO_M2", lado, poly_area(pts))
        elif pn == "CANTEIRO":
            add("CANTEIRO_M2", "", poly_area(pts))
    cont = {}
    for a in res.alcas:
        if str(a.get("uso", "")).startswith("PLACA"):
            cont[a.get("lado", "")] = cont.get(a.get("lado", ""), 0) + 1
    for lado, n in sorted(cont.items()):
        add("PLACA_UN", lado, n, "posicoes de placa da norma; o modelo/codigo da placa ainda nao foi escolhido")
    return rows


def quantificar_modelo(model):
    """(linhas, avisos) de todas as vias definidas em model.vias."""
    from core import via_cmd as C
    vias, secs = C.estado(model)
    rows, avisos = [], []
    if not vias:
        avisos.append("Nenhuma via definida (VIA GERAR).")
    for nome, d in sorted(vias.items()):
        sec = secs.get(d.get("secao"))
        if sec is None:
            avisos.append("Via %s: secao '%s' nao existe mais; via ignorada." % (nome, d.get("secao")))
            continue
        try:
            res = gerar_res(d, sec)
        except (ValueError, KeyError, TypeError) as exc:
            avisos.append("Via %s: nao foi possivel recalcular (%s)." % (nome, exc))
            continue
        vivos = [i for i in d.get("ids", []) if i in model.entities]
        if not vivos:
            avisos.append("Via %s: nao esta desenhada (somente definicao); o quantitativo vem da definicao." % nome)
        rows.extend(quantificar_res(nome, sec, res))
    return rows, avisos


def totais(rows):
    """{chave: quantidade total} somando vias e lados."""
    out = {}
    for r in rows:
        out[r["chave"]] = out.get(r["chave"], 0.0) + r["quantidade"]
    return {k: out[k] for k in ORDEM if k in out}


def por_via(rows):
    out = {}
    for r in rows:
        out.setdefault(r["via"], {})
        out[r["via"]][r["chave"]] = out[r["via"]].get(r["chave"], 0.0) + r["quantidade"]
    return out


def escrever_csv(path, rows):
    cols = ["via", "lado", "chave", "descricao", "unidade", "quantidade", "nota"]
    with open(path, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter=";", extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(dict(r, quantidade=("%.4f" % r["quantidade"]).replace(".", ",")))
    return len(rows)


def texto_totais(rows):
    t = totais(rows)
    L = ["Quantitativos de vias (%d via(s))" % len({r["via"] for r in rows})]
    for k, q in t.items():
        d, u = CHAVES[k]
        L.append("  %-20s %12.3f %-3s %s" % (k, q, u, d))
    return L
