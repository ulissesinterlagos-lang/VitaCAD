"""UC-011: extração de quantitativos dos DSLs + orçamento de referência.

⚠️ Preços de RASCUNHO de treino (referência SINAPI/TCPO).
Atualizar com tabela vigente + BDI real antes de qualquer uso.
"""

PRECOS_REF = {
    "alvenaria_m2": 180.00, "laje_vb": 18500.00, "cobertura_m2": 250.00,
    "porta_un": 450.00, "janela_un": 600.00, "ponto_eletrico_un": 180.00,
    "ponto_hidraulico_un": 220.00, "piso_m2": 120.00,
}


def contar_blocos(dsl: dict, prefixo: str) -> int:
    n = 0
    for el in dsl.get("elementos", []):
        nome = el.get("bloco_base", "") or el.get("nome", "")
        if nome.startswith(prefixo):
            itens = el.get("itens", [el])
            n += len(itens)
    return n


def _area_poligono(v):
    a = 0.0
    for i in range(len(v)):
        x1, y1 = v[i]
        x2, y2 = v[(i + 1) % len(v)]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2.0


def _perimetro_poligono(v):
    p = 0.0
    for i in range(len(v)):
        x1, y1 = v[i]
        x2, y2 = v[(i + 1) % len(v)]
        p += ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
    return p


def extrair_quantidades(dsl: dict, pe_direito: float = 2.60) -> dict:
    portas = contar_blocos(dsl, "PORTA")
    janelas = contar_blocos(dsl, "JANELA")
    env = next((e for e in dsl.get("elementos", [])
                if e.get("grupo") == "ENVOLTORIA"), None)
    area_piso = _area_poligono(env["vertices"]) if env else 0.0
    perimetro = _perimetro_poligono(env["vertices"]) if env else 0.0
    area_parede = perimetro * pe_direito
    return {"portas": portas, "janelas": janelas,
            "alvenaria_m2": round(area_parede, 2),
            "piso_m2": round(area_piso, 2)}


def orcamento(qt: dict, bdi_pct: float = 25.0) -> dict:
    direto = (qt["alvenaria_m2"] * PRECOS_REF["alvenaria_m2"]
              + qt["portas"] * PRECOS_REF["porta_un"]
              + qt["janelas"] * PRECOS_REF["janela_un"]
              + qt["piso_m2"] * PRECOS_REF["piso_m2"]
              + PRECOS_REF["laje_vb"]
              + qt["piso_m2"] * PRECOS_REF["cobertura_m2"])
    bdi = direto * bdi_pct / 100.0
    return {"custo_direto": round(direto, 2), "bdi": round(bdi, 2),
            "total": round(direto + bdi, 2),
            "aviso": "preços de rascunho — validar com tabela vigente"}
