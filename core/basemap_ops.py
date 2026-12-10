# -*- coding: utf-8 -*-
"""VitaCAD - operacoes puras (sem Qt) do menu/janela "Imagens de mapa".

Camada fina sobre core.basemaps.BasemapConfig: valida entradas, monta o modelo do menu e devolve mensagens.
Nada aqui acessa a rede.
"""
from __future__ import annotations

import math
import os

from core import basemaps as B

EXTS = ("png", "jpg", "jpeg", "webp")
SCHEMES = ("xyz", "tms", "quadkey")
DATUMS = ("SIRGAS2000", "SAD69", "CORREGO_ALEGRE", "WGS84")
NET_WARNING = ("Rede LIGADA: o VitaCAD pode baixar tiles. Respeite os termos de uso e a atribuicao de cada "
               "provedor; fontes restritas exigem confirmacao de licenca.")


def provider_rows(cfg):
    rows = []
    for sid, s in cfg.sources().items():
        rows.append({"id": sid, "name": s.get("name", sid), "restricted": bool(s.get("restricted")),
                     "licensed": sid in cfg.acknowledged, "active": sid == cfg.active,
                     "needs_key": bool(s.get("needs_key")), "has_key": bool(cfg.keys.get(sid)),
                     "custom": sid in cfg.custom, "url": s.get("url", ""), "scheme": s.get("scheme", "xyz"),
                     "ext": s.get("ext", "png"), "attribution": s.get("attribution", ""),
                     "terms_url": s.get("terms_url", ""), "note": s.get("note", ""),
                     "min_zoom": s.get("min_zoom", 0), "max_zoom": s.get("max_zoom", 19)})
    rows.sort(key=lambda r: (r["custom"], r["id"]))
    return rows


def provider_label(row):
    tags = []
    if row["restricted"]:
        tags.append("licenca OK" if row["licensed"] else "restrita")
    if row["needs_key"]:
        tags.append("chave OK" if row["has_key"] else "exige chave")
    if row["custom"]:
        tags.append("sua")
    return row["name"] + ("  [" + ", ".join(tags) + "]" if tags else "")


def menu_model(cfg):
    """Lista de itens do menu (dicts) - a UI so desenha."""
    items = [{"kind": "check", "key": "net", "label": "Permitir download (rede)", "checked": bool(cfg.allow_network)},
             {"kind": "sep"}, {"kind": "title", "label": "Provedor atual"}]
    for r in provider_rows(cfg):
        items.append({"kind": "radio", "key": "provider", "payload": r["id"], "label": provider_label(r),
                      "checked": r["active"]})
    items += [{"kind": "sep"},
              {"kind": "action", "key": "dialog", "label": "Configurar imagens de mapa..."},
              {"kind": "action", "key": "add", "label": "Adicionar provedor..."},
              {"kind": "action", "key": "load", "label": "Carregar imagem na area do desenho"},
              {"kind": "action", "key": "cancel", "label": "Cancelar download"},
              {"kind": "sep"},
              {"kind": "action", "key": "cache", "label": "Abrir pasta de cache"},
              {"kind": "action", "key": "status", "label": "Mostrar status no console"}]
    return items


def set_network(cfg, on):
    cfg.allow_network = bool(on)
    cfg.save()
    return NET_WARNING if cfg.allow_network else "Rede desligada: so o cache local sera usado."


def set_active_provider(cfg, sid, confirm_license=None):
    """Ativa o provedor. Fonte restrita sem licenca: pergunta via confirm_license(row)->bool (nao ativa se recusar)."""
    rows = {r["id"]: r for r in provider_rows(cfg)}
    if sid not in rows:
        return False, "Provedor desconhecido: %s" % sid
    r = rows[sid]
    if r["restricted"] and not r["licensed"]:
        ok = bool(confirm_license(r)) if confirm_license else False
        if not ok:
            return False, "Provedor '%s' e restrito: licenca nao confirmada; mantido '%s'." % (sid, cfg.active)
        cfg.acknowledge(sid)
    cfg.set_active(sid)
    cfg.save()
    return True, "Provedor atual: %s. Atribuicao: %s" % (r["name"], r["attribution"] or "-")


def add_provider(cfg, sid, url, name="", scheme="xyz", ext="png", attribution="", min_zoom=0, max_zoom=19, key=""):
    try:
        ext = str(ext).lower().lstrip(".")
        if ext not in EXTS:
            raise ValueError("extensao deve ser uma de: " + ", ".join(EXTS))
        min_zoom, max_zoom = int(min_zoom), int(max_zoom)
        if not (0 <= min_zoom <= max_zoom <= 24):
            raise ValueError("zoom invalido (0 <= min <= max <= 24)")
        url = str(url).strip()
        needs_key = "{key}" in url
        if needs_key and not str(key).strip():
            raise ValueError("a URL usa {key}: informe a chave")
        new = cfg.add_source(sid, url, name=(name or "").strip() or None, scheme=scheme, ext=ext,
                             attribution=attribution, min_zoom=min_zoom, max_zoom=max_zoom, needs_key=needs_key)
        if needs_key:
            cfg.keys[new] = str(key).strip()
        cfg.save()
        return True, "Provedor '%s' cadastrado (restrito ate voce confirmar a licenca)." % new
    except (ValueError, TypeError) as exc:
        return False, str(exc)


def remove_provider(cfg, sid):
    if sid not in cfg.custom:
        return False, "So provedores cadastrados por voce podem ser removidos."
    cfg.remove_source(sid)
    cfg.acknowledged.discard(sid)
    cfg.keys.pop(sid, None)
    if cfg.active == sid:
        cfg.active = "osm"
    cfg.save()
    return True, "Provedor '%s' removido." % sid


def apply_coord_settings(cfg, datum, zone, south, off_e, off_n):
    """Valida e grava datum/fuso/hemisferio/deslocamento. Retorna (ok, mensagem, avisos)."""
    avisos = []
    datum = str(datum).upper()
    if datum not in DATUMS:
        return False, "Datum desconhecido: %s" % datum, avisos
    try:
        zone = int(zone)
        off_e, off_n = float(off_e), float(off_n)
    except (TypeError, ValueError):
        return False, "Fuso/deslocamento invalido.", avisos
    if not (1 <= zone <= 60):
        return False, "Fuso deve estar entre 1 e 60.", avisos
    if not (math.isfinite(off_e) and math.isfinite(off_n)) or abs(off_e) > 5000 or abs(off_n) > 5000:
        return False, "Deslocamento manual deve estar entre -5000 e 5000 m.", avisos
    if not (18 <= zone <= 25) and datum in ("SIRGAS2000", "SAD69", "CORREGO_ALEGRE"):
        avisos.append("Fuso %d fora de 18-25 (faixa do Brasil)." % zone)
    if datum == "WGS84":
        avisos.append("Sem EPSG de UTM catalogado para WGS84; o desenho usa a elipsoide WGS84.")
    cfg.datum, cfg.zone, cfg.south, cfg.offset = datum, zone, bool(south), [off_e, off_n]
    cfg.save()
    return True, "Sistema: %s fuso %d%s, deslocamento %.2f/%.2f m." % (datum, zone, "S" if south else "N", off_e, off_n), avisos


def parse_pixel(text, default=1.0):
    try:
        v = float(str(text).replace(",", "."))
    except (TypeError, ValueError):
        return None
    return v if 0.05 <= v <= 1000.0 else None


def load_command(pixel):
    return "CARREGAR %s" % format(float(pixel), "g")


def cache_info(cfg, limit=20000):
    """(pasta, arquivos, bytes, truncado) - varredura limitada para nao travar."""
    root = cfg.cache_root
    n, size, trunc = 0, 0, False
    if os.path.isdir(root):
        for dp, _dn, fn in os.walk(root):
            for f in fn:
                n += 1
                try:
                    size += os.path.getsize(os.path.join(dp, f))
                except OSError:
                    pass
                if n >= limit:
                    trunc = True
                    break
            if trunc:
                break
    return root, n, size, trunc


def status_lines(cfg):
    a = cfg.sources().get(cfg.active, {})
    ep = B.epsg_for(cfg.datum, cfg.zone, cfg.south)
    return ["Provedor: %s (%s)" % (a.get("name", cfg.active), cfg.active),
            "Rede: %s | Licencas: %s" % ("LIGADA" if cfg.allow_network else "desligada", ", ".join(sorted(cfg.acknowledged)) or "-"),
            "Sistema: %s fuso %d%s (EPSG %s) | deslocamento %s" % (cfg.datum, cfg.zone, "S" if cfg.south else "N", ep or "n/d", cfg.offset),
            "Cache: %s" % cfg.cache_root]
