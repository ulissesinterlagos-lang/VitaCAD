import json
import os

import pytest

from core import dimstyle_store as S
from model import dimstyle_ext as X


def book():
    return X.StyleBookEx()


def test_roundtrip_library(tmp_path):
    p = str(tmp_path / "lib" / "dimstyles.json")
    b = book()
    b.new("Meu", base="TOPO_BR", text_height=3, arrow_first="tick", font="Tahoma")
    b.delete("ARQ_50")
    b.set_current("Meu")
    assert S.save_library(b, p) == p
    c = book()
    rep = S.load_library(c, p)
    assert rep["status"] == "ok" and rep["n"] == len(b.styles) and rep["avisos"] == []
    assert c.current == "Meu" and c.find("ARQ_50") is None
    assert c.get("Meu").font == "Tahoma" and c.get("Meu").arrow_first == "tick" and c.get("Meu").decimal_sep == ","
    assert sorted(c.names()) == sorted(b.names())


def test_missing_file_keeps_defaults(tmp_path):
    b = book()
    rep = S.load_library(b, str(tmp_path / "nada.json"))
    assert rep["status"] == "novo" and b.find("PADRAO") and b.current == "PADRAO"


def test_save_makes_backup_and_is_atomic(tmp_path):
    p = str(tmp_path / "d.json")
    b = book()
    S.save_library(b, p)
    b.new("Dois")
    S.save_library(b, p)
    assert os.path.isfile(p + ".bak") and not os.path.exists(p + ".tmp")
    old = json.load(open(p + ".bak", encoding="utf-8"))
    new = json.load(open(p, encoding="utf-8"))
    assert len(new["styles"]) == len(old["styles"]) + 1 and new["version"] == S.VERSION


@pytest.mark.parametrize("content", ["{nao e json", "[]", '{"styles": 5}', '{"version": 99, "styles": []}'])
def test_corrupt_or_invalid_file_is_quarantined(tmp_path, content):
    p = str(tmp_path / "d.json")
    open(p, "w", encoding="utf-8").write(content)
    b = book()
    n0 = len(b.styles)
    rep = S.load_library(b, p)
    assert rep["status"] == "corrompido" and not os.path.exists(p)
    assert any(f.startswith("d.json.corrupt-") for f in os.listdir(tmp_path))
    assert len(b.styles) == n0 and b.find("PADRAO")


def test_partially_invalid_entries_are_skipped_with_warnings(tmp_path):
    p = str(tmp_path / "d.json")
    data = {"version": 1, "current": "naoexiste", "styles": [
        {"name": "Bom", "text_height": 3}, {"name": "Ruim", "text_height": -5, "decimals": 99},
        {"name": "bom"}, {"text_height": 1}, 7, {"name": "Extra", "campo_novo": 1}]}
    json.dump(data, open(p, "w", encoding="utf-8"))
    b = book()
    rep = S.load_library(b, p)
    names = set(b.names())
    assert rep["status"] == "ok" and names == {"Bom", "Ruim", "Extra", "PADRAO"}
    assert b.get("Ruim").text_height == 2.5 and b.get("Ruim").decimals == 2
    assert b.current == "PADRAO"
    txt = " | ".join(rep["avisos"])
    assert "repetido" in txt and "ignorado" in txt and "campo_novo" in txt and "PADRAO recriado" in txt


def test_empty_valid_list_keeps_defaults(tmp_path):
    p = str(tmp_path / "d.json")
    json.dump({"version": 1, "styles": []}, open(p, "w"))
    b = book()
    rep = S.load_library(b, p)
    assert rep["status"] == "vazio" and len(b.styles) >= 4


def test_export_import_modes(tmp_path):
    p = str(tmp_path / "x.json")
    a = book()
    a.new("Meu", text_height=3)
    a.new("Outro")
    S.export_file(a, p, ["Meu"])
    data = json.load(open(p, encoding="utf-8"))
    assert [s["name"] for s in data["styles"]] == ["Meu"]
    b = book()
    res, w = S.import_file(b, p)
    assert res == [("Meu", "novo")] and b.get("Meu").text_height == 3.0 and b.current == "PADRAO"
    res, _ = S.import_file(b, p, "rename")
    assert res == [("Meu_2", "renomeado")]
    res, _ = S.import_file(b, p, "skip")
    assert res == [("Meu", "ignorado")]
    b.modify("Meu", text_height=9)
    res, _ = S.import_file(b, p, "overwrite")
    assert res == [("Meu", "substituido")] and b.get("Meu").text_height == 3.0
    json.dump({"version": 1, "styles": []}, open(p, "w"))
    with pytest.raises(ValueError):
        S.import_file(b, p)


def test_install_wraps_plain_book_and_loads(tmp_path):
    import types
    from model.dimstyle import StyleBook
    p = str(tmp_path / "d.json")
    src = book()
    src.new("Meu", font="Tahoma")
    src.set_current("Meu")
    S.save_library(src, p)
    logs = []
    win = types.SimpleNamespace(model=types.SimpleNamespace(dimstyles=StyleBook()), cli=types.SimpleNamespace(log=logs.append))
    S.install(win, p)
    assert isinstance(win.model.dimstyles, X.StyleBookEx) and win.model.dimstyles.current == "Meu"
    assert any("carregado" in l for l in logs)
    S.install(types.SimpleNamespace(), p)                                  # janela sem modelo: nao levanta
