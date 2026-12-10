# -*- coding: utf-8 -*-
"""VitaCAD - estilos de cota (Dimension Style Manager, parte 1: modelo). Sem Qt.

Estende model/dimstyle.py (DimStyle/StyleBook) sem quebrar nada: validacao de campos, operacoes de gerenciador
(novo, copiar, modificar, renomear, excluir, atual, restaurar), formatacao de unidades (separadores, supressao de
zeros, arredondamento, angulos em graus/DMS/grados) e descricao dos campos (FIELDS) para a interface montar o formulario.
Cada cota guarda o nome do estilo em `e.dim_style` (vazio = nunca recebeu estilo).
"""
from __future__ import annotations

import math
import re
from dataclasses import asdict

from model.dimstyle import DEFAULT_STYLES, DimStyle, StyleBook

ARROWS = ("closed", "open", "tick", "dot", "none")
ARROW_LABELS = {"closed": "Seta fechada", "open": "Seta aberta", "tick": "Traco obliquo", "dot": "Ponto", "none": "Nenhum"}
PLACEMENTS = ("above", "centered", "below")
PLACEMENT_LABELS = {"above": "Acima da linha", "centered": "Centralizado", "below": "Abaixo da linha"}
ZERO_SUPPRESS = ("none", "leading", "trailing", "both")
ZERO_LABELS = {"none": "Nenhuma", "leading": "Zeros a esquerda", "trailing": "Zeros a direita", "both": "Ambos"}
ANGLE_UNITS = ("deg", "dms", "grad")
ANGLE_LABELS = {"deg": "Graus decimais", "dms": "Graus, minutos, segundos", "grad": "Grados"}
COMMON_FONTS = ("Arial", "Calibri", "Consolas", "Courier New", "Segoe UI", "Tahoma", "Times New Roman", "Verdana")
NAME_BAD = re.compile(r'[<>/\\":;?*|=,`\x00-\x1f]')
COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
TRUE = {"1", "true", "t", "yes", "y", "sim", "s", "on", "verdadeiro"}
FALSE = {"0", "false", "f", "no", "n", "nao", "off", "falso"}

# (campo, rotulo, grupo, tipo, lo/choices, hi)
FIELDS = [
    ("description", "Descricao", "Geral", "str", 120, None),
    ("layer", "Camada das cotas", "Geral", "layer", 64, None),
    ("scale", "Escala geral", "Geral", "float", 0.001, 10000.0),
    ("line_color", "Cor das linhas", "Linhas e setas", "color", None, None),
    ("ext_offset", "Afastamento da origem", "Linhas e setas", "float", 0.0, 1000.0),
    ("ext_overshoot", "Extensao alem da cota", "Linhas e setas", "float", 0.0, 1000.0),
    ("suppress_ext1", "Ocultar 1a linha de extensao", "Linhas e setas", "bool", None, None),
    ("suppress_ext2", "Ocultar 2a linha de extensao", "Linhas e setas", "bool", None, None),
    ("arrow_first", "Terminador 1", "Linhas e setas", "enum", ARROWS, None),
    ("arrow_second", "Terminador 2", "Linhas e setas", "enum", ARROWS, None),
    ("arrow_leader", "Terminador de raio/diametro", "Linhas e setas", "enum", ARROWS, None),
    ("arrow_angular", "Terminador angular (DAN)", "Linhas e setas", "enum", ARROWS, None),
    ("arrow_continue", "Terminador continua (DCO)", "Linhas e setas", "enum", ARROWS, None),
    ("arrow_baseline", "Terminador base (DBA)", "Linhas e setas", "enum", ARROWS, None),
    ("arrow_ordinate", "Terminador ordenada (DOR)", "Linhas e setas", "enum", ARROWS, None),
    ("arrow_size", "Tamanho do terminador", "Linhas e setas", "float", 0.0, 1000.0),
    ("font", "Fonte", "Texto", "str", 64, None),
    ("text_bold", "Negrito", "Texto", "bool", None, None),
    ("text_italic", "Italico", "Texto", "bool", None, None),
    ("text_color", "Cor do texto", "Texto", "color", None, None),
    ("text_height", "Altura do texto", "Texto", "float", 0.001, 1000.0),
    ("text_placement", "Posicao do texto", "Texto", "enum", PLACEMENTS, None),
    ("gap", "Distancia texto-linha", "Texto", "float", 0.0, 1000.0),
    ("force_text_inside", "Texto sempre entre as setas", "Texto", "bool", None, None),
    ("decimals", "Casas decimais", "Unidades", "int", 0, 8),
    ("unit_scale", "Fator de unidade", "Unidades", "float", 1e-9, 1e6),
    ("rounding", "Arredondar para multiplo de", "Unidades", "float", 0.0, 1000.0),
    ("decimal_sep", "Separador decimal", "Unidades", "sep", None, None),
    ("thousands_sep", "Separador de milhar", "Unidades", "tsep", None, None),
    ("zero_suppress", "Supressao de zeros", "Unidades", "enum", ZERO_SUPPRESS, None),
    ("prefix", "Prefixo", "Unidades", "str", 20, None),
    ("suffix", "Sufixo", "Unidades", "str", 20, None),
    ("angle_unit", "Unidade angular", "Unidades angulares", "enum", ANGLE_UNITS, None),
    ("angle_decimals", "Casas decimais (angulo)", "Unidades angulares", "int", 0, 8),
]
FIELD_INFO = {f[0]: f for f in FIELDS}


def _num(v):
    if isinstance(v, bool):
        raise ValueError("numero esperado")
    if isinstance(v, (int, float)):
        x = float(v)
    else:
        try:
            x = float(str(v).strip().replace(",", "."))
        except ValueError:
            raise ValueError("numero invalido: %r" % (v,))
    if not math.isfinite(x):
        raise ValueError("numero invalido")
    return x


def validate_field(name, value):
    """Valor normalizado do campo ou ValueError com mensagem para o usuario."""
    info = FIELD_INFO.get(name)
    if info is None:
        raise ValueError("campo desconhecido: %s" % name)
    _n, label, _g, kind, lo, hi = info
    if kind == "float":
        x = _num(value)
        if not (lo <= x <= hi):
            raise ValueError("%s: valor entre %g e %g" % (label, lo, hi))
        return x
    if kind == "int":
        x = _num(value)
        if abs(x - round(x)) > 1e-9:
            raise ValueError("%s: numero inteiro" % label)
        if not (lo <= int(round(x)) <= hi):
            raise ValueError("%s: valor entre %d e %d" % (label, lo, hi))
        return int(round(x))
    if kind == "bool":
        if isinstance(value, bool):
            return value
        s = str(value).strip().lower()
        if s in TRUE:
            return True
        if s in FALSE:
            return False
        raise ValueError("%s: sim/nao" % label)
    if kind == "enum":
        s = str(value).strip().lower()
        if s not in lo:
            raise ValueError("%s: use um de %s" % (label, ", ".join(lo)))
        return s
    if kind == "color":
        s = str(value).strip()
        if s.upper() in ("BYLAYER", "BYBLOCK"):
            return s.upper()
        if COLOR_RE.match(s):
            return s.upper()
        raise ValueError("%s: BYLAYER, BYBLOCK ou #RRGGBB" % label)
    if kind == "sep":
        s = str(value)
        if s not in (".", ","):
            raise ValueError("%s: '.' ou ','" % label)
        return s
    if kind == "tsep":
        s = str(value)
        if s not in ("", ".", ",", " ", "'"):
            raise ValueError("%s: vazio, '.', ',', espaco ou apostrofo" % label)
        return s
    s = str(value).strip() if kind in ("layer",) else str(value)
    if kind == "layer" and (not s or NAME_BAD.search(s)):
        raise ValueError("%s: nome de camada invalido" % label)
    if len(s) > lo:
        raise ValueError("%s: no maximo %d caracteres" % (label, lo))
    if kind == "str" and name == "font" and not s.strip():
        raise ValueError("Fonte: informe um nome")
    return s


def validate_name(name):
    s = str(name).strip()
    if not s:
        raise ValueError("Nome vazio.")
    if len(s) > 40:
        raise ValueError("Nome com mais de 40 caracteres.")
    if NAME_BAD.search(s):
        raise ValueError('Nome com caractere invalido (< > / \\ " : ; ? * | = , `).')
    return s


def style_to_dict(st):
    return asdict(st)


def style_from_dict(d):
    """(DimStyle, avisos): campos invalidos/ausentes voltam ao padrao com aviso; chaves extras sao ignoradas."""
    warns = []
    base = asdict(DimStyle())
    name = validate_name(d.get("name", ""))
    base["name"] = name
    for k, v in d.items():
        if k == "name":
            continue
        if k not in FIELD_INFO:
            warns.append("%s: campo desconhecido ignorado: %s" % (name, k))
            continue
        try:
            base[k] = validate_field(k, v)
        except ValueError as exc:
            warns.append("%s.%s: %s (usado o padrao)" % (name, k, exc))
    return DimStyle(**base), warns


def _group_int(ip, sep):
    out = []
    while len(ip) > 3:
        out.insert(0, ip[-3:])
        ip = ip[:-3]
    out.insert(0, ip)
    return sep.join(out)


def format_number(st, value):
    v = float(value) * st.unit_scale
    if st.rounding > 0:
        v = round(v / st.rounding) * st.rounding
    txt = format(abs(v), "." + str(int(st.decimals)) + "f")
    neg = v < 0 and any(c in "123456789" for c in txt)
    ip, _dot, fp = txt.partition(".")
    if st.zero_suppress in ("trailing", "both") and fp:
        fp = fp.rstrip("0")
    if st.zero_suppress in ("leading", "both") and ip == "0" and fp:
        ip = ""
    if st.thousands_sep and ip:
        ip = _group_int(ip, st.thousands_sep)
    out = ip + (st.decimal_sep + fp if fp else "")
    return st.prefix + ("-" if neg else "") + (out or "0") + st.suffix


def format_angle(st, deg):
    ad = int(st.angle_decimals)
    if st.angle_unit == "grad":
        return format(float(deg) * 10.0 / 9.0, "." + str(ad) + "f").replace(".", st.decimal_sep) + "g"
    if st.angle_unit == "dms":
        a = abs(float(deg))
        d = int(a)
        m = int((a - d) * 60.0)
        s = round((a - d - m / 60.0) * 3600.0, ad)
        if s >= 60.0:
            s -= 60.0
            m += 1
        if m >= 60:
            m -= 60
            d += 1
        sec = format(s, "0%d.%df" % (3 + ad if ad else 2, ad)).replace(".", st.decimal_sep)
        return ("-" if deg < 0 and (d or m or s) else "") + "%d\u00b0%02d'%s\"" % (d, m, sec)
    return format(float(deg), "." + str(ad) + "f").replace(".", st.decimal_sep) + "\u00b0"


class StyleBookEx(StyleBook):
    def __init__(self):
        super().__init__()
        self._builtin = {k: DimStyle(**asdict(v)) for k, v in DEFAULT_STYLES.items()}

    @classmethod
    def from_book(cls, book):
        new = cls()
        new.styles = {k: DimStyle(**{f: getattr(v, f) for f in DimStyle.__dataclass_fields__ if hasattr(v, f)})
                      for k, v in book.styles.items()}
        new.current = book.current
        return new

    # ---- consulta
    def find(self, name):
        n = str(name).strip().upper()
        for k in self.styles:
            if k.upper() == n:
                return k
        return None

    def _need(self, name):
        k = self.find(name)
        if k is None:
            raise ValueError("Estilo inexistente: %s" % name)
        return k

    def is_builtin(self, name):
        k = self.find(name)
        return k is not None and k in self._builtin

    def get(self, name=None):
        k = self.find(name) if name else self.find(self.current)
        return self.styles[k] if k else self.styles.get("PADRAO") or next(iter(self.styles.values()))

    def usage(self, entities):
        out = {}
        for e in entities:
            if getattr(e, "kind", "") == "dimension":
                k = getattr(e, "dim_style", "") or ""
                out[k] = out.get(k, 0) + 1
        return out

    def diff(self, a, b):
        sa, sb = self.get(self._need(a)), self.get(self._need(b))
        return [(f[0], getattr(sa, f[0]), getattr(sb, f[0])) for f in FIELDS if getattr(sa, f[0]) != getattr(sb, f[0])]

    # ---- operacoes
    def new(self, name, base=None, **changes):
        name = validate_name(name)
        if self.find(name):
            raise ValueError("Ja existe um estilo com esse nome: %s" % name)
        src = self.get(self._need(base)) if base else self.get()
        data = asdict(src)
        data["name"] = name
        for k, v in changes.items():
            data[k] = validate_field(k, v)
        self.styles[name] = DimStyle(**data)
        return self.styles[name]

    def duplicate(self, src, new_name):
        return self.new(new_name, base=src)

    def modify(self, target, /, **changes):
        k = self._need(target)
        if "name" in changes:
            raise ValueError("Para mudar o nome use renomear.")
        clean = {f: validate_field(f, v) for f, v in changes.items()}
        cur = self.styles[k]
        changed = [f for f, v in clean.items() if getattr(cur, f) != v]
        for f in changed:
            setattr(cur, f, clean[f])
        return changed

    def set_current(self, name):
        self.current = self._need(name)
        return self.current

    def rename(self, old, new, entities=()):
        k = self._need(old)
        if k == "PADRAO":
            raise ValueError("O estilo PADRAO nao pode ser renomeado.")
        new = validate_name(new)
        other = self.find(new)
        if other and other != k:
            raise ValueError("Ja existe um estilo com esse nome: %s" % new)
        st = self.styles.pop(k)
        st.name = new
        self.styles[new] = st
        if self.current == k:
            self.current = new
        n = 0
        for e in entities:
            if getattr(e, "kind", "") == "dimension" and getattr(e, "dim_style", "") == k:
                e.dim_style = new
                n += 1
        return n

    def delete(self, name, entities=(), replace_with=None):
        k = self._need(name)
        if k == "PADRAO":
            raise ValueError("O estilo PADRAO nao pode ser excluido.")
        if k == self.current:
            raise ValueError("O estilo atual nao pode ser excluido: torne outro atual antes.")
        ents = list(entities)
        used = [e for e in ents if getattr(e, "kind", "") == "dimension" and getattr(e, "dim_style", "") == k]
        if used:
            if replace_with is None:
                raise ValueError("Estilo em uso por %d cota(s): informe o estilo substituto." % len(used))
            r = self._need(replace_with)
            if r == k:
                raise ValueError("O substituto deve ser outro estilo.")
            for e in used:
                e.dim_style = r
        del self.styles[k]
        return len(used)

    def reset_to_builtin(self, name):
        k = self._need(name)
        if k not in self._builtin:
            raise ValueError("%s nao e um estilo embutido." % k)
        self.styles[k] = DimStyle(**asdict(self._builtin[k]))
        return self.styles[k]

    def merge(self, styles, mode="rename"):
        """Junta estilos importados. mode: rename (padrao) | skip | overwrite. Retorna lista de (nome_final, acao)."""
        out = []
        for st in styles:
            exist = self.find(st.name)
            if exist is None:
                self.styles[st.name] = st
                out.append((st.name, "novo"))
            elif mode == "skip":
                out.append((exist, "ignorado"))
            elif mode == "overwrite":
                st.name = exist
                self.styles[exist] = st
                out.append((exist, "substituido"))
            else:
                i = 2
                while self.find("%s_%d" % (st.name, i)):
                    i += 1
                st.name = "%s_%d" % (st.name, i)
                self.styles[st.name] = st
                out.append((st.name, "renomeado"))
        return out

    # ---- formatacao / aplicacao
    def format_value(self, value, name=None):
        return format_number(self.get(name), value)

    def format_angle(self, deg, name=None):
        return format_angle(self.get(name), deg)

    def apply_to_entity(self, e, name=None):
        ok = super().apply_to_entity(e, name)
        if ok:
            e.dim_style = self.get(name).name
        return ok
