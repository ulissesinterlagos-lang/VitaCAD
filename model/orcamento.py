"""VitaCAD - orcamento (Bloco IV-E): tabela de precos DO USUARIO + vinculos item->codigo -> orcamento. Modulo puro (sem Qt).

Regras: o programa NAO traz precos (nada inventado). Voce importa uma tabela (CSV exportado do SICRO, SINAPI ou propria) com
codigo, descricao, unidade e preco, informa a data-base e a UF, e vincula cada item de quantitativo a um codigo.
Conferimos a unidade do item contra a unidade da tabela e avisamos quando diferem (m x m2 x m3 x un).
"""
import csv
import io
import json
import re
import unicodedata

CAMPOS = {
    "codigo": ("codigo", "cod", "codigo do item", "item", "codigo da composicao", "codigo composicao"),
    "descricao": ("descricao", "descricao do item", "descricao da composicao", "servico", "nome"),
    "unidade": ("unidade", "unid", "un", "und", "unidade de medida"),
    "preco": ("preco", "preco unitario", "custo unitario", "custo", "valor", "valor unitario", "preco unit"),
    "data_base": ("data base", "data-base", "database", "referencia", "mes referencia", "data de referencia"),
    "uf": ("uf", "estado"),
    "fonte": ("fonte", "tabela", "origem"),
}
_UN = {"m2": "m2", "m²": "m2", "m3": "m3", "m³": "m3", "m": "m", "ml": "m", "un": "un", "und": "un", "unid": "un", "unidade": "un", "pc": "un", "pç": "un",
       "kg": "kg", "t": "t", "h": "h", "vb": "vb", "cj": "cj"}


def _norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9 ]+", " ", s.lower().replace("_", " ")).strip()


def norm_un(u):
    u = str(u).strip().lower().replace(" ", "")
    return _UN.get(u, u)


def parse_numero(s):
    """'1.234,56', '1234.56', 'R$ 12,30', '12,5' -> float. ValueError se nao for numero."""
    t = re.sub(r"[^\d,.\-]", "", str(s))
    if not t or t in ("-", ".", ","):
        raise ValueError("numero invalido: %r" % (s,))
    if "," in t and "." in t:
        t = t.replace(".", "").replace(",", ".") if t.rfind(",") > t.rfind(".") else t.replace(",", "")
    elif "," in t:
        t = t.replace(",", ".")
    elif t.count(".") > 1:
        t = t.replace(".", "")
    return float(t)


def _decodificar(raw):
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "replace")


def ler_tabela_csv(path, data_base="", uf="", fonte=""):
    """Le um CSV (; , ou tab) e devolve (itens, avisos). itens: {codigo: dict(codigo, descricao, unidade, preco, data_base, uf, fonte)}."""
    with open(path, "rb") as fh:
        texto = _decodificar(fh.read())
    return ler_tabela_texto(texto, data_base, uf, fonte)


def ler_tabela_texto(texto, data_base="", uf="", fonte=""):
    avisos, itens = [], {}
    linhas = texto.splitlines()
    if not linhas:
        return itens, ["arquivo vazio"]
    amostra = "\n".join(linhas[:5])
    delim = max((";", ",", "\t"), key=lambda d: amostra.count(d))
    rd = csv.reader(io.StringIO(texto), delimiter=delim)
    cab, idx = None, {}
    for lin in rd:
        if cab is None:
            norm = [_norm(c) for c in lin]
            for campo, nomes in CAMPOS.items():
                for i, n in enumerate(norm):
                    if n in nomes and campo not in idx and i not in idx.values():
                        idx[campo] = i
            if all(c in idx for c in ("codigo", "descricao", "unidade", "preco")):
                cab = lin
            else:
                idx = {}
            continue
        if not any(c.strip() for c in lin):
            continue
        try:
            cod = lin[idx["codigo"]].strip()
            preco = parse_numero(lin[idx["preco"]])
        except (IndexError, ValueError):
            avisos.append("linha ignorada (codigo/preco invalidos): %s" % delim.join(lin)[:80])
            continue
        if not cod:
            continue
        if preco <= 0:
            avisos.append("%s: preco %.4f nao positivo" % (cod, preco))
        if cod in itens:
            avisos.append("%s: codigo repetido; mantida a primeira ocorrencia" % cod)
            continue
        g = lambda c: lin[idx[c]].strip() if c in idx and idx[c] < len(lin) else ""
        itens[cod] = {"codigo": cod, "descricao": g("descricao"), "unidade": g("unidade"), "preco": preco,
                      "data_base": g("data_base") or data_base, "uf": g("uf") or uf, "fonte": g("fonte") or fonte}
    if cab is None:
        return {}, ["cabecalho nao reconhecido: preciso das colunas codigo, descricao, unidade e preco (nomes aceitos: %s)" % "; ".join(
            "%s=%s" % (k, "/".join(v[:3])) for k, v in CAMPOS.items() if k in ("codigo", "descricao", "unidade", "preco"))]
    if not itens:
        avisos.append("nenhum item valido na tabela")
    return itens, avisos


def calcular(totais, chaves, itens, vinculos, bdi=0.0):
    """Orcamento. totais {chave: qtd}; chaves {chave: (descricao, unidade)}; itens da tabela; vinculos {chave: {'codigo','fator'}}.
    Devolve dict: linhas, pendentes, subtotal, bdi, total, bases (data-base/UF/fonte usadas), avisos."""
    linhas, pend, avisos, bases = [], [], [], set()
    sub = 0.0
    for chave, qtd in totais.items():
        desc, un = chaves.get(chave, (chave, ""))
        v = vinculos.get(chave)
        if not v or not str(v.get("codigo", "")).strip():
            pend.append(chave)
            linhas.append({"chave": chave, "descricao": desc, "un_item": un, "qtd_item": qtd, "codigo": "", "fator": 1.0, "qtd": 0.0, "desc_tab": "",
                           "un_tab": "", "preco": 0.0, "total": 0.0, "aviso": "sem vinculo"})
            continue
        cod = str(v["codigo"]).strip()
        fator = float(v.get("fator", 1.0) or 1.0)
        it = itens.get(cod)
        if it is None:
            pend.append(chave)
            linhas.append({"chave": chave, "descricao": desc, "un_item": un, "qtd_item": qtd, "codigo": cod, "fator": fator, "qtd": 0.0, "desc_tab": "",
                           "un_tab": "", "preco": 0.0, "total": 0.0, "aviso": "codigo %s nao existe na tabela de precos" % cod})
            continue
        aviso = ""
        if fator == 1.0 and norm_un(un) != norm_un(it["unidade"]):
            aviso = "unidade do item (%s) difere da tabela (%s): informe o fator de conversao" % (un, it["unidade"])
            avisos.append("%s: %s" % (chave, aviso))
        q = qtd * fator
        tot = q * it["preco"]
        sub += tot
        bases.add((it["fonte"], it["data_base"], it["uf"]))
        linhas.append({"chave": chave, "descricao": desc, "un_item": un, "qtd_item": qtd, "codigo": cod, "fator": fator, "qtd": q, "desc_tab": it["descricao"],
                       "un_tab": it["unidade"], "preco": it["preco"], "total": tot, "aviso": aviso})
    bdi = float(bdi or 0.0)
    return {"linhas": linhas, "pendentes": pend, "subtotal": sub, "bdi": bdi, "total": sub * (1.0 + bdi / 100.0), "bases": sorted(bases), "avisos": avisos}


def escrever_csv(path, orc):
    cols = [("chave", "Item"), ("descricao", "Descricao do item"), ("un_item", "Un. item"), ("qtd_item", "Qtd. medida"), ("codigo", "Codigo"), ("fator", "Fator"),
            ("qtd", "Qtd. orcada"), ("desc_tab", "Descricao da tabela"), ("un_tab", "Un. tabela"), ("preco", "Preco unitario"), ("total", "Total"), ("aviso", "Aviso")]
    f = lambda x: ("%.4f" % x).replace(".", ",") if isinstance(x, float) else x
    with open(path, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow([c[1] for c in cols])
        for ln in orc["linhas"]:
            w.writerow([f(ln[c[0]]) for c in cols])
        w.writerow([])
        w.writerow(["Subtotal", f(orc["subtotal"])])
        w.writerow(["BDI (%)", f(orc["bdi"])])
        w.writerow(["Total com BDI", f(orc["total"])])
        for b in orc["bases"]:
            w.writerow(["Base de precos", " | ".join(x for x in b if x)])
    return len(orc["linhas"])


def estado_para_json(estado):
    return {"versao": 1, "itens": list(estado["itens"].values()), "vinculos": estado["vinculos"], "bdi": estado["bdi"]}


def estado_de_json(d):
    itens = {i["codigo"]: {"codigo": i["codigo"], "descricao": i.get("descricao", ""), "unidade": i.get("unidade", ""), "preco": float(i["preco"]),
                           "data_base": i.get("data_base", ""), "uf": i.get("uf", ""), "fonte": i.get("fonte", "")} for i in d.get("itens", [])}
    return {"itens": itens, "vinculos": {k: {"codigo": str(v.get("codigo", "")), "fator": float(v.get("fator", 1.0))} for k, v in d.get("vinculos", {}).items()},
            "bdi": float(d.get("bdi", 0.0))}


def novo_estado():
    return {"itens": {}, "vinculos": {}, "bdi": 0.0}


def obter_estado(model):
    if not hasattr(model, "orcamento_vias"):
        model.orcamento_vias = novo_estado()
    return model.orcamento_vias


def salvar_json(path, estado):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(estado_para_json(estado), fh, ensure_ascii=False, indent=1)


def carregar_json(path):
    with open(path, encoding="utf-8") as fh:
        return estado_de_json(json.load(fh))
