"""Fase 1 - operacoes puras do menu/janela Imagens de mapa (core/basemap_ops.py)."""
import pytest

from core import basemap_ops as O
from core import basemaps as B


@pytest.fixture
def cfg(tmp_path):
    return B.BasemapConfig(str(tmp_path / "b.json"))


def test_network_off_by_default_and_toggle_persists(cfg, tmp_path):
    assert cfg.allow_network is False
    msg = O.set_network(cfg, True)
    assert "LIGADA" in msg and B.BasemapConfig(str(tmp_path / "b.json")).allow_network is True
    assert "desligada" in O.set_network(cfg, False)
    assert B.BasemapConfig(str(tmp_path / "b.json")).allow_network is False


def test_menu_model_structure(cfg):
    m = O.menu_model(cfg)
    assert m[0]["kind"] == "check" and m[0]["key"] == "net" and m[0]["checked"] is False
    radios = [i for i in m if i["kind"] == "radio"]
    assert {r["payload"] for r in radios} >= {"osm", "esri_imagery"}
    assert sum(1 for r in radios if r["checked"]) == 1 and next(r for r in radios if r["checked"])["payload"] == "osm"
    keys = [i["key"] for i in m if i["kind"] == "action"]
    assert keys == ["dialog", "add", "load", "cancel", "cache", "status"]
    cfg.allow_network = True
    assert O.menu_model(cfg)[0]["checked"] is True


def test_provider_labels_mark_restricted_and_licensed(cfg):
    rows = {r["id"]: r for r in O.provider_rows(cfg)}
    g = rows["google_sat"]
    assert g["restricted"] and "restrita" in O.provider_label(g)
    cfg.acknowledge("google_sat")
    rows = {r["id"]: r for r in O.provider_rows(cfg)}
    assert "licenca OK" in O.provider_label(rows["google_sat"])


def test_set_active_provider_free_source(cfg):
    ok, msg = O.set_active_provider(cfg, "esri_imagery")
    assert ok and cfg.active == "esri_imagery" and "Esri" in msg
    ok, msg = O.set_active_provider(cfg, "nao_existe")
    assert not ok and cfg.active == "esri_imagery"


def test_restricted_requires_confirmation(cfg):
    ok, _ = O.set_active_provider(cfg, "google_sat")
    assert not ok and cfg.active == "osm" and "google_sat" not in cfg.acknowledged
    ok, _ = O.set_active_provider(cfg, "google_sat", lambda r: False)
    assert not ok and cfg.active == "osm"
    asked = []
    ok, _ = O.set_active_provider(cfg, "google_sat", lambda r: asked.append(r["id"]) or True)
    assert ok and cfg.active == "google_sat" and "google_sat" in cfg.acknowledged and asked == ["google_sat"]
    asked.clear()
    O.set_active_provider(cfg, "osm")
    ok, _ = O.set_active_provider(cfg, "google_sat", lambda r: asked.append(1) or False)
    assert ok and asked == []


def test_add_provider_ok_and_persisted(cfg, tmp_path):
    ok, msg = O.add_provider(cfg, "Meu_WMTS", "https://x/{z}/{x}/{y}.png", "Meu servidor", "xyz", "png", "eu", 2, 18)
    assert ok, msg
    c2 = B.BasemapConfig(str(tmp_path / "b.json"))
    s = c2.sources()["meu_wmts"]
    assert s["name"] == "Meu servidor" and s["min_zoom"] == 2 and s["restricted"] is True
    row = next(r for r in O.provider_rows(c2) if r["id"] == "meu_wmts")
    assert row["custom"] and "sua" in O.provider_label(row)


@pytest.mark.parametrize("kw,frag", [
    (dict(sid="osm", url="https://a/{z}/{x}/{y}"), "reservado"),
    (dict(sid="a b", url="https://a/{z}/{x}/{y}"), "id invalido"),
    (dict(sid="ok", url="ftp://a/{z}/{x}/{y}"), "URL"),
    (dict(sid="ok", url="https://a/semplaceholder"), "{z}"),
    (dict(sid="ok", url="https://a/{z}/{x}/{y}", ext="gif"), "extensao"),
    (dict(sid="ok", url="https://a/{z}/{x}/{y}", min_zoom=10, max_zoom=3), "zoom"),
    (dict(sid="ok", url="https://a/{z}/{x}/{y}", max_zoom=30), "zoom"),
    (dict(sid="ok", url="https://a/{z}/{x}/{y}?k={key}"), "chave"),
    (dict(sid="ok", url="https://a/{z}/{x}/{y}", scheme="wms"), "esquema"),
])
def test_add_provider_rejects(cfg, kw, frag):
    ok, msg = O.add_provider(cfg, **kw)
    assert not ok and frag.lower() in msg.lower()
    assert "ok" not in cfg.custom


def test_add_provider_with_key(cfg):
    ok, _ = O.add_provider(cfg, "keyed", "https://a/{z}/{x}/{y}.png?k={key}", key="ABC")
    assert ok and cfg.keys["keyed"] == "ABC" and cfg.sources()["keyed"]["needs_key"]


def test_remove_provider(cfg):
    O.add_provider(cfg, "tmp1", "https://a/{z}/{x}/{y}.png", key="")
    cfg.acknowledge("tmp1")
    O.set_active_provider(cfg, "tmp1")
    ok, _ = O.remove_provider(cfg, "tmp1")
    assert ok and cfg.active == "osm" and "tmp1" not in cfg.acknowledged and "tmp1" not in cfg.sources()
    ok, msg = O.remove_provider(cfg, "osm")
    assert not ok and "osm" in cfg.sources()


def test_apply_coord_settings(cfg, tmp_path):
    ok, msg, av = O.apply_coord_settings(cfg, "sad69", 22, True, "1,5".replace(",", "."), -2)
    assert ok and cfg.datum == "SAD69" and cfg.zone == 22 and cfg.offset == [1.5, -2.0] and not av
    assert B.BasemapConfig(str(tmp_path / "b.json")).zone == 22
    ok, msg, av = O.apply_coord_settings(cfg, "SIRGAS2000", 30, True, 0, 0)
    assert ok and any("18-25" in a for a in av)
    for bad in [("XYZ", 22, True, 0, 0), ("SIRGAS2000", 0, True, 0, 0), ("SIRGAS2000", 61, True, 0, 0),
                ("SIRGAS2000", 22, True, 9999, 0), ("SIRGAS2000", "x", True, 0, 0), ("SIRGAS2000", 22, True, float("nan"), 0)]:
        before = (cfg.datum, cfg.zone, list(cfg.offset))
        assert O.apply_coord_settings(cfg, *bad)[0] is False
        assert (cfg.datum, cfg.zone, cfg.offset) == before


@pytest.mark.parametrize("txt,exp", [("1", 1.0), ("0,5", 0.5), ("2.5", 2.5), ("0", None), ("abc", None), ("5000", None), ("", None)])
def test_parse_pixel(txt, exp):
    assert O.parse_pixel(txt) == exp


def test_load_command():
    assert O.load_command(1.0) == "CARREGAR 1" and O.load_command(0.5) == "CARREGAR 0.5"


def test_cache_info_limited(cfg, tmp_path):
    cfg.cache_root = str(tmp_path / "cache")
    assert O.cache_info(cfg)[1:] == (0, 0, False)
    cache = cfg.cache_for("osm")
    for i in range(5):
        cache.put(i, 0, 3, b"x" * 10, "png")
    root, n, size, trunc = O.cache_info(cfg)
    assert n == 5 and size == 50 and not trunc
    assert O.cache_info(cfg, limit=3)[3] is True


def test_status_lines(cfg):
    lines = O.status_lines(cfg)
    assert any("desligada" in l for l in lines) and any("EPSG 31983" in l for l in lines)
