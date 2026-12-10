import pytest

from model import orcamento as O

TAB = ("Codigo;Descricao;Unidade;Preco Unitario;Data-Base;UF\n"
       "A1;Pavimento CBUQ;m2;R$ 1.234,56;10/2026;MG\n"
       "A2;Meio-fio de concreto;m;45,50;10/2026;MG\n"
       "A3;Placa;un;310,00;10/2026;MG\n"
       "A1;duplicado;m2;1,00;10/2026;MG\n"
       "A4;Zerado;m;0;10/2026;MG\n"
       ";sem codigo;m;3,00;;\n"
       "A5;Preco ruim;m;abc;;\n")


def test_parse_numero():
    assert O.parse_numero("R$ 1.234,56") == 1234.56 and O.parse_numero("12,5") == 12.5 and O.parse_numero("1234.56") == 1234.56
    assert O.parse_numero("1,234.50") == 1234.5 and O.parse_numero("1.234.567") == 1234567.0 and O.parse_numero("-3,2") == -3.2
    for bad in ("", "abc", "-"):
        with pytest.raises(ValueError):
            O.parse_numero(bad)


def test_ler_tabela_with_warnings_and_defaults():
    it, av = O.ler_tabela_texto(TAB, fonte="SICRO")
    assert set(it) == {"A1", "A2", "A3", "A4"} and it["A1"]["preco"] == 1234.56 and it["A1"]["descricao"] == "Pavimento CBUQ"
    assert it["A1"]["fonte"] == "SICRO" and it["A1"]["uf"] == "MG" and it["A2"]["data_base"] == "10/2026"
    j = " | ".join(av)
    assert "repetido" in j and "nao positivo" in j and "invalidos" in j
    it2, av2 = O.ler_tabela_texto("a;b\n1;2\n")
    assert it2 == {} and "cabecalho" in av2[0]
    it3, _ = O.ler_tabela_texto("item,descricao do item,unid,custo unitario\nX,Teste,m,\"3,5\"\n", data_base="01/2026", uf="SP")
    assert it3["X"]["preco"] == 3.5 and it3["X"]["data_base"] == "01/2026" and it3["X"]["uf"] == "SP"


def test_ler_tabela_cp1252_file(tmp_path):
    p = tmp_path / "t.csv"
    p.write_bytes("Código;Descrição;Unidade;Preço\nB1;Sinalização horizontal;m²;12,00\n".encode("cp1252"))
    it, av = O.ler_tabela_csv(str(p))
    assert it["B1"]["descricao"] == "Sinalização horizontal" and it["B1"]["unidade"] == "m²" and it["B1"]["preco"] == 12.0 and not av


CH = {"PAV_M2": ("Pavimento", "m2"), "MEIOFIO_M": ("Meio-fio", "m"), "PLACA_UN": ("Placas", "un"), "SARJETA_M2": ("Sarjeta", "m2")}


def test_calcular_links_pending_units_factor_and_bdi():
    it, _ = O.ler_tabela_texto(TAB)
    tot = {"PAV_M2": 1400.0, "MEIOFIO_M": 200.0, "PLACA_UN": 10.0, "SARJETA_M2": 60.0}
    vin = {"PAV_M2": {"codigo": "A1", "fator": 1.0}, "MEIOFIO_M": {"codigo": "A2"}, "PLACA_UN": {"codigo": "ZZ"}}
    o = O.calcular(tot, CH, it, vin, bdi=25.0)
    assert o["subtotal"] == pytest.approx(1400 * 1234.56 + 200 * 45.5) and o["total"] == pytest.approx(o["subtotal"] * 1.25)
    assert o["pendentes"] == ["PLACA_UN", "SARJETA_M2"] and o["bases"] == [("", "10/2026", "MG")]
    assert any("nao existe na tabela" in l["aviso"] for l in o["linhas"]) and any(l["aviso"] == "sem vinculo" for l in o["linhas"])
    vin2 = {"SARJETA_M2": {"codigo": "A2"}}
    o2 = O.calcular({"SARJETA_M2": 60.0}, CH, it, vin2)
    assert "difere" in o2["linhas"][0]["aviso"] and o2["avisos"]
    vin3 = {"SARJETA_M2": {"codigo": "A2", "fator": 0.15}}
    o3 = O.calcular({"SARJETA_M2": 60.0}, CH, it, vin3)
    assert not o3["linhas"][0]["aviso"] and o3["subtotal"] == pytest.approx(60 * 0.15 * 45.5)


def test_json_roundtrip_and_csv(tmp_path):
    it, _ = O.ler_tabela_texto(TAB)
    est = {"itens": it, "vinculos": {"PAV_M2": {"codigo": "A1", "fator": 1.0}}, "bdi": 20.0}
    p = tmp_path / "pasta com espaco"
    p.mkdir()
    O.salvar_json(str(p / "o.json"), est)
    back = O.carregar_json(str(p / "o.json"))
    assert back == est
    o = O.calcular({"PAV_M2": 10.0}, CH, it, est["vinculos"], 20.0)
    n = O.escrever_csv(str(p / "o.csv"), o)
    txt = (p / "o.csv").read_text(encoding="utf-8-sig")
    assert n == 1 and "Total com BDI" in txt and "14.814,7200" not in txt and "14814,7200" in txt.replace(".", "") 
    class M: pass
    m = M()
    assert O.obter_estado(m) is m.orcamento_vias and O.obter_estado(m)["bdi"] == 0.0
