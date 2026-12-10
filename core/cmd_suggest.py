# -*- coding: utf-8 -*-
"""VitaCAD - sugestao de comandos para a linha de comando (estilo AutoCAD). Sem Qt.

O catalogo e montado a partir das tabelas de aliases ja existentes (core/*_commands.py, ui/*) e do registro de
ferramentas dos menus; nada e inventado - so aparecem comandos que o programa realmente executa.
Ordem: nome exato/alias > comeca com > contem > descricao; comandos usados recentemente sobem.
"""
from __future__ import annotations

import re
import unicodedata

NAME_RE = re.compile(r"^[A-Z][A-Z0-9_]{0,23}$")
TOKEN_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]{0,23}$")

BASE_DESC = {
    "LINE": "Linha", "PLINE": "Polilinha", "CIRCLE": "Circulo", "RECTANG": "Retangulo", "ARC": "Arco",
    "HATCH": "Hachura", "ERASE": "Apagar", "MOVE": "Mover", "COPY": "Copiar", "ROTATE": "Girar",
    "DIST": "Distancia (regua)", "MIRROR": "Espelhar", "OFFSET": "Deslocar paralela", "TRIM": "Aparar",
    "EXTEND": "Estender", "ZOOM": "Zoom", "UNDO": "Desfazer", "REDO": "Refazer", "REGEN": "Regenerar",
    "DIMLINEAR": "Cota linear", "DIMALIGNED": "Cota alinhada", "DIMRADIUS": "Cota de raio",
    "DIMDIAMETER": "Cota de diametro", "DXFIN": "Abrir/importar DXF", "DXFOUT": "Salvar/exportar DXF",
    "LIST": "Listar propriedades", "NEW": "Novo desenho", "PRINT": "Imprimir/plotar", "BASEMAP": "Imagens de mapa",
    "MAP": "Mapa de fundo ON/OFF", "SUGESTOES": "Sugestoes de comando ON/OFF", "PSPACE": "Espaco papel", "MSPACE": "Espaco modelo",
}


def strip_accents(s):
    return unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode("ascii")


def _norm(s):
    return strip_accents(s).lower()


def applicable(text):
    """Token a sugerir (maiusculo) ou None: so uma palavra, comecando por letra (nao coordenada/argumento)."""
    t = (text or "").strip()
    if not t or not TOKEN_RE.match(t):
        return None
    return t.upper()


def _valid(name):
    return isinstance(name, str) and bool(NAME_RE.match(name))


def collect_from_modules(modules):
    """Varre {nome: modulo} (so core.*, ui.* e cad_viewport) em busca de tabelas *ALIASES.

    Retorna lista de (nome_tabela, mapping|set). Falhas de atributo sao ignoradas."""
    out = []
    for mname, mod in list(modules.items()):
        if not (mname.startswith("core.") or mname.startswith("ui.") or mname == "cad_viewport"):
            continue
        try:
            attrs = list(vars(mod).items())
        except TypeError:
            continue
        for an, av in attrs:
            if an.endswith("ALIASES") and isinstance(av, (dict, set, frozenset, list, tuple)):
                out.append((mname + "." + an, av))
    return out


def build_catalog(tables, registry=None, base_table=None, hidden=(), extra=None):
    """-> dict nome_canonico -> {name, aliases(set), desc}.

    base_table: mapa alias->canonico (core.command_manager.ALIASES). Demais tabelas: cada chave e um comando;
    chaves que apontam para o mesmo destino viram aliases da que for igual ao destino (ou da primeira)."""
    cat = {}
    hidden = {str(h).upper() for h in hidden}

    def add(name, alias=None, desc=""):
        if not _valid(name) or name in hidden:
            return
        e = cat.setdefault(name, {"name": name, "aliases": set(), "desc": ""})
        if alias and alias != name and _valid(alias) and alias not in hidden:
            e["aliases"].add(alias)
        if desc and not e["desc"]:
            e["desc"] = desc

    if base_table:
        for alias, canon in base_table.items():
            if _valid(str(canon)) and _valid(str(alias)):
                add(str(canon), str(alias), BASE_DESC.get(str(canon), ""))
                if str(canon) in cat:
                    cat[str(canon)]["core"] = True            # comandos CAD basicos sobem na lista
    for _tn, tab in tables:
        if isinstance(tab, dict):
            groups = {}
            for k, v in tab.items():
                if _valid(k):
                    groups.setdefault(str(v), []).append(k)
            for dest, keys in groups.items():
                canon = dest if dest in keys else keys[0]
                for k in keys:
                    add(canon, k if k != canon else None, BASE_DESC.get(canon, ""))
        else:                                   # conjunto de sinonimos (LIST/LI/LS, PRINT/IMPRIMIR/PLOTAR...)
            keys = sorted(k for k in tab if _valid(k))
            if keys:
                canon = next((k for k in keys if k in BASE_DESC), max(keys, key=lambda k: (len(k), k)))
                add(canon, None, BASE_DESC.get(canon, ""))
                for k in keys:
                    if k != canon:
                        add(canon, k)
    for cmd, val in (registry or {}).items():
        label = val[0] if isinstance(val, (tuple, list)) and val else str(val)
        if _valid(cmd) and cmd not in hidden:
            add(cmd, None, label)
            if not cat[cmd]["desc"]:
                cat[cmd]["desc"] = label
    for cmd, desc in (extra or {}).items():
        add(cmd, None, desc)
    # aliases que sao tambem comandos proprios: manter apenas como alias
    for name, e in list(cat.items()):
        e["aliases"].discard(name)
    return cat


def _score(token, e, recent):
    t = token
    name = e["name"]
    best = 999
    if name == t or t in e["aliases"]:
        best = 0
    elif name.startswith(t):
        best = 10 + min(len(name) - len(t), 9)
    elif any(a.startswith(t) for a in e["aliases"]):
        best = 20
    elif t in name:
        best = 40 + name.index(t)
    elif any(t in a for a in e["aliases"]):
        best = 55
    else:
        d = _norm(e["desc"])
        tl = t.lower()
        if d:
            words = re.split(r"[^a-z0-9]+", d)
            if any(w.startswith(tl) for w in words if w):
                best = 70
            elif tl in d:
                best = 80
    if best < 999 and e.get("core"):
        best -= 4
    if best < 999 and (name in recent or any(a in recent for a in e["aliases"])):
        best -= 5
    return best


def suggest(catalog, text, history=(), limit=30):
    """Lista de dicts {name, aliases, desc, score} ordenada. [] se o texto nao for um comando parcial."""
    tok = applicable(text)
    if tok is None:
        return []
    recent = {str(h).strip().split(" ")[0].upper() for h in list(history)[-30:] if str(h).strip()}
    rows = []
    for e in catalog.values():
        s = _score(tok, e, recent)
        if s < 999:
            rows.append((s, len(e["name"]), e["name"], e))
    rows.sort(key=lambda r: (r[0], r[1], r[2]))
    return [{"name": r[3]["name"], "aliases": sorted(r[3]["aliases"], key=lambda a: (len(a), a)), "desc": r[3]["desc"],
             "score": r[0]} for r in rows[:int(limit)]]


def label(item):
    al = ", ".join(item["aliases"][:3])
    return item["name"] + ("  (" + al + ")" if al else "") + ("  -  " + item["desc"] if item["desc"] else "")
