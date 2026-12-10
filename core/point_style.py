from __future__ import annotations
import copy
import datetime
import json
import os
import re

from core import cogo as C

MARKERS_ALL = ("cruz", "x", "ponto", "circulo", "quadrado", "cruzcirculo", "cruzquadrado", "xcirculo", "xquadrado",
               "pontocirculo", "pontoquadrado", "triangulo", "losango", "asterisco")
LABELS = ("auto", "sim", "nao")
UNITS = ("px", "un")
FIELDS = C.FIELDS
DEFAULTS = {"marker": "cruzcirculo", "size": 16.0, "size_unit": "px", "labels": "auto", "fields": ["nome", "cota"], "auto_limit": 100,
            "text": 12, "font": "", "bold": False, "color": "", "text_color": ""}
BUILTIN = {
    "PADRAO": {},
    "PEQUENO": {"marker": "cruz", "size": 8.0, "text": 9},
    "TOPOGRAFIA": {"marker": "cruzcirculo", "size": 18.0, "text": 12, "bold": True, "font": "Segoe UI"},
    "GRANDE": {"marker": "cruzcirculo", "size": 26.0, "text": 16, "bold": True},
    "MARCO": {"marker": "triangulo", "size": 20.0, "text": 12, "bold": True, "fields": ["nome", "cota", "cod"]},
    "MAPA": {"marker": "pontocirculo", "size": 1.5, "size_unit": "un", "text": 11},
}
_NAME_RX = re.compile(r"^[\w.+\-]{1,40}$")
_COLOR_RX = re.compile(r"^#[0-9A-Fa-f]{6}$")
KEYS = {"marcador": "marker", "tamanho": "size", "unidade": "size_unit", "rotulos": "labels", "campos": "fields", "limite": "auto_limit",
        "texto": "text", "fonte": "font", "negrito": "bold", "cor": "color", "cortexto": "text_color"}
STATS = {"renders": 0, "last_size": None, "errors": 0, "last_error": ""}

# Mapeamento de marcadores VitaCAD -> AutoCAD PDMODE
# PDMODE valores (soma dos bits):
# 0 = ponto padrao, 1 = sem ponto, 2 = +, 3 = X, 4 = circulo vazio
# 32 = ponto + circulo, 64 = ponto + quadrado, 96 = ponto + losango
MARKER_TO_PDMODE = {
    "cruz": 2,        # +
    "x": 3,           # X
    "ponto": 0,       # ponto padrao
    "circulo": 4,     # circulo vazio
    "quadrado": 64,   # ponto + quadrado (64)
    "cruzcirculo": 35, # + + circulo (2+32=34, mas AutoCAD usa 35 para + com circulo)
    "cruzquadrado": 66, # + + quadrado (2+64)
    "xcirculo": 35,   # X + circulo (3+32)
    "xquadrado": 67,  # X + quadrado (3+64)
    "pontocirculo": 32, # ponto + circulo
    "pontoquadrado": 64, # ponto + quadrado
    "triangulo": 96,  # ponto + losango (AutoCAD nao tem triangulo, usa losango 96)
    "losango": 96,    # ponto + losango
    "asterisco": 99,  # + + X + circulo (aproximacao)
}
# PDSIZE padrao por marcador (em unidades do desenho para PDMODE > 0)
MARKER_DEFAULT_PDSIZE = {
    "cruz": 1.0,
    "x": 1.0,
    "ponto": 0.0,
    "circulo": 1.0,
    "quadrado": 1.0,
    "cruzcirculo": 1.5,
    "cruzquadrado": 1.5,
    "xcirculo": 1.5,
    "xquadrado": 1.5,
    "pontocirculo": 1.0,
    "pontoquadrado": 1.0,
    "triangulo": 1.5,
    "losango": 1.5,
    "asterisco": 1.5,
}


def validate(key, v):
    # Valida e converte um campo do estilo. Levanta ValueError com mensagem clara.
    if key == "marker":
        v = str(v).lower().replace("+", "").replace("-", "")
        if v not in MARKERS_ALL:
            raise ValueError("marcador invalido (%s)" % ", ".join(MARKERS_ALL))
    elif key == "size_unit":
        v = str(v).lower()
        v = {"tela": "px", "pixel": "px", "desenho": "un", "unidades": "un", "unidade": "un"}.get(v, v)
        if v not in UNITS:
            raise ValueError("unidade = px (tela) | un (unidades do desenho)")
    elif key == "size":
        try:
            v = float(str(v).replace(",", "."))
        except ValueError:
            raise ValueError("tamanho invalido")
        if not v > 0:
            raise ValueError("tamanho deve ser positivo")
    elif key == "labels":
        v = str(v).lower()
        if v not in LABELS:
            raise ValueError("rotulos = auto|sim|nao")
    elif key == "fields":
        f = [x.strip().lower() for x in (v.split(",") if isinstance(v, str) else v) if str(x).strip()]
        if not f or any(x not in FIELDS for x in f):
            raise ValueError("campos validos: %s" % ",".join(FIELDS))
        v = f
    elif key in ("auto_limit", "text"):
        try:
            v = int(float(str(v).replace(",", ".")))
        except ValueError:
            raise ValueError("%s deve ser inteiro" % {"auto_limit": "limite", "text": "texto"}[key])
        if key == "text" and not 6 <= v <= 60:
            raise ValueError("texto entre 6 e 60 px")
        if key == "auto_limit" and v < 0:
            raise ValueError("limite nao pode ser negativo")
    elif key == "font":
        v = str(v).strip()
        if len(v) > 60 or any(c in v for c in ";\"\n="):
            raise ValueError("nome de fonte invalido")
    elif key == "bold":
        v = v if isinstance(v, bool) else str(v).strip().lower() in ("1", "sim", "s", "on", "true", "yes")
    elif key in ("color", "text_color"):
        v = str(v).strip()
        if v.lower() in ("", "camada", "bylayer", "auto", "-"):
            v = ""
        elif not _COLOR_RX.match(v):
            raise ValueError("cor no formato #RRGGBB (ou 'camada')")
        else:
            v = v.upper()
    else:
        raise ValueError("campo desconhecido: %s" % key)
    return v


def check_size(st):
    if st["size_unit"] == "px" and not 2 <= st["size"] <= 200:
        raise ValueError("tamanho entre 2 e 200 px (ou use unidade=un)")
    return st


def normalize(d=None):
    out = copy.deepcopy(DEFAULTS)
    for k, v in (d or {}).items():
        if k in DEFAULTS:
            out[k] = validate(k, v)
    return check_size(out)


def get_pdmode_pdsize(style_dict):
    """Retorna (pdmode, pdsize) para um estilo de ponto.
    Se o estilo nao tem mapeamento direto, retorna (None, None) para usar padrao do AutoCAD.
    """
    marker = style_dict.get("marker", "cruzcirculo")
    pdmode = MARKER_TO_PDMODE.get(marker)
    if pdmode is None:
        return None, None
    # Se size_unit for "un", usa o size como pdsize
    # Se for "px", usa valor padrao
    if style_dict.get("size_unit") == "un":
        pdsize = float(style_dict.get("size", MARKER_DEFAULT_PDSIZE.get(marker, 1.0)))
    else:
        pdsize = MARKER_DEFAULT_PDSIZE.get(marker, 1.0)
    return pdmode, pdsize


def parse_opts(tokens):
    out = {}
    for t in tokens:
        k, eq, v = str(t).partition("=")
        key = KEYS.get(k.strip().lower())
        if not eq or key is None:
            raise ValueError("opcao desconhecida: %s (use %s)" % (t, ", ".join(KEYS)))
        out[key] = validate(key, v.strip().strip("\"'"))
    return out


def parse_style_ext(tokens):
    out = parse_opts(tokens)
    if "size" in out and out.get("size_unit", None) in (None, "px") and not 2 <= out["size"] <= 200:
        raise ValueError("tamanho entre 2 e 200 px (ou unidade=un)")
    return out


def describe(st):
    return "marcador=%s tamanho=%g%s rotulos=%s campos=%s texto=%dpx fonte=%s%s cor=%s corTexto=%s limite_auto=%d" % (
        st.get("marker"), st.get("size"), "px" if st.get("size_unit", "px") == "px" else " un", st.get("labels"), ",".join(st.get("fields", [])),
        st.get("text"), st.get("font") or "padrao", " negrito" if st.get("bold") else "", st.get("color") or "camada", st.get("text_color") or "camada",
        st.get("auto_limit", 0))


def marker_parts(kind, size, up=-1.0):
    # (ops do contorno, ellipse do ponto cheio ou None). ops: M/L/E/R como em core.cogo.marker_spec.
    s = float(size) / 2.0
    plus = [("M", -s, 0.0), ("L", s, 0.0), ("M", 0.0, -s), ("L", 0.0, s)]
    cross = [("M", -s, -s), ("L", s, s), ("M", -s, s), ("L", s, -s)]
    circ = [("E", -s, -s, 2 * s, 2 * s)]
    sq = [("R", -s, -s, 2 * s, 2 * s)]
    k = 0.7 * s
    star = plus + [("M", -k, -k), ("L", k, k), ("M", -k, k), ("L", k, -k)]
    base = {"cruz": plus, "x": cross, "circulo": circ, "quadrado": sq, "cruzcirculo": plus + circ, "cruzquadrado": plus + sq,
            "xcirculo": cross + circ, "xquadrado": cross + sq, "asterisco": star}
    if kind == "ponto":
        return [], (-s / 2, -s / 2, s, s)
    if kind == "pontocirculo":
        return circ, (-s / 4, -s / 4, s / 2, s / 2)
    if kind == "pontoquadrado":
        return sq, (-s / 4, -s / 4, s / 2, s / 2)
    if kind == "triangulo":
        return [("M", -s, -up * s * 0.8), ("L", s, -up * s * 0.8), ("L", 0.0, up * s), ("L", -s, -up * s * 0.8)], None
    if kind == "losango":
        return [("M", 0.0, -s), ("L", s, 0.0), ("L", 0.0, s), ("L", -s, 0.0), ("L", 0.0, -s)], None
    return base.get(kind, plus), None


def _pen_with(pen, color, qt):
    P = getattr(qt, "Pen", None)
    if P is None:
        from PySide6.QtGui import QPen as P
    p = P(pen)
    p.setColor(qt.Color(color))
    return p


def _render_point(adapter, e, pen, color, qt):
    STATS["renders"] += 1
    st = C.style(adapter.model)
    STATS["last_size"] = st.get("size")
    px = st.get("size_unit", "px") == "px"
    x, y = float(e.points[0][0]), float(e.points[0][1])
    selected = e.id in (getattr(adapter, "selected", None) or ())
    mcolor = "" if selected else (st.get("color") or "")
    mpen = pen
    if mcolor:
        try:
            mpen = _pen_with(pen, mcolor, qt)
        except Exception:
            mpen = pen
    outline, dot = marker_parts(st.get("marker", "cruz"), st.get("size", 16.0), -1.0 if px else 1.0)
    out = []

    def finish(item):
        if px:
            item.setFlag(qt.IGNORE_FLAG, True)
        item.setPos(x, y)
        out.append(item)
    if outline:
        path = qt.Path()
        for op in outline:
            if op[0] == "M":
                path.moveTo(op[1], op[2])
            elif op[0] == "L":
                path.lineTo(op[1], op[2])
            elif op[0] == "E":
                path.addEllipse(*op[1:])
            else:
                path.addRect(*op[1:])
        finish(adapter.scene.addPath(path, mpen))
    if dot:
        path = qt.Path()
        path.addEllipse(*dot)
        finish(adapter.scene.addPath(path, mpen, qt.Brush(qt.Color(mcolor or color))))
    lines = C.label_lines(adapter.model, e, st)
    if lines:
        font = qt.Font(adapter.font)
        fam = st.get("font") or ""
        if fam and hasattr(font, "setFamily"):
            font.setFamily(fam)
        if st.get("bold") and hasattr(font, "setBold"):
            font.setBold(True)
        font.setPixelSize(int(st["text"]))
        txt = adapter.scene.addSimpleText("\n".join(lines), font)
        txt.setBrush(qt.Brush(qt.Color((not selected and st.get("text_color")) or mcolor or color)))
        txt.setFlag(qt.IGNORE_FLAG, True)
        txt.setPos(x, y)
        off = (float(st["size"]) / 2.0 + 3.0) if px else 8.0
        txt.setTransform(qt.Transform.fromTranslate(off, -(int(st["text"]) * len(lines)) - 2.0))
        out.append(txt)
    return out


def render_point(adapter, e, pen, color, qt):
    # Se algo falhar no desenho novo, volta ao desenho original do CogoPoints (o ponto nunca some).
    try:
        return _render_point(adapter, e, pen, color, qt)
    except Exception as exc:
        STATS["errors"] += 1
        STATS["last_error"] = "%s: %s" % (type(exc).__name__, exc)
        orig = getattr(C, "_ps_orig_render", None)
        if orig is None:
            raise
        return orig(adapter, e, pen, color, qt)


def install_core_patches():
    # Troca, em tempo de execucao, as funcoes de core.cogo que desenham e validam o estilo (sem editar cogo.py).
    if getattr(C, "_ps_patched", False):
        return False
    C._ps_orig_render = C.render_point
    C.MARKERS = MARKERS_ALL
    C.parse_style = parse_style_ext
    C.render_point = render_point
    C._ps_patched = True
    return True


def valid_name(n):
    return bool(_NAME_RX.match(str(n)))


def default_path():
    return os.path.join(os.path.expanduser("~"), ".vitacad", "pointstyles.json")


class Library:
    def __init__(self, path=None):
        self.path = path or default_path()
        self.styles = {n: normalize(d) for n, d in BUILTIN.items()}
        self.current = "PADRAO"
        self.load()

    def names(self):
        return sorted(self.styles, key=lambda n: (n not in BUILTIN, n))

    def get(self, name):
        return copy.deepcopy(self.styles[self._key(name)])

    def _key(self, name):
        n = str(name).strip().upper()
        if n not in self.styles:
            raise ValueError("estilo '%s' nao existe" % name)
        return n

    def _new_key(self, name):
        n = str(name).strip().upper()
        if not valid_name(n):
            raise ValueError("nome invalido (sem espacos, ate 40 caracteres)")
        if n in self.styles:
            raise ValueError("ja existe o estilo %s" % n)
        return n

    def put(self, name, style):
        k = self._key(name)
        self.styles[k] = normalize(style)
        self.save()

    def new(self, name, base=None):
        k = self._new_key(name)
        self.styles[k] = self.get(base) if base else normalize({})
        self.save()
        return k

    def copy(self, src, dst):
        return self.new(dst, src)

    def rename(self, old, new):
        o = self._key(old)
        if o in BUILTIN:
            raise ValueError("estilos embutidos nao podem ser renomeados (use COPY)")
        n = self._new_key(new)
        self.styles[n] = self.styles.pop(o)
        if self.current == o:
            self.current = n
        self.save()
        return n

    def delete(self, name):
        k = self._key(name)
        if k in BUILTIN:
            raise ValueError("estilos embutidos nao podem ser excluidos (use RESET)")
        if k == self.current:
            raise ValueError("o estilo atual nao pode ser excluido; torne outro atual antes")
        del self.styles[k]
        self.save()
        return k

    def reset(self, name):
        k = self._key(name)
        if k not in BUILTIN:
            raise ValueError("so estilos embutidos podem ser restaurados")
        self.styles[k] = normalize(BUILTIN[k])
        self.save()
        return k

    def set_current(self, name):
        self.current = self._key(name)
        self.save()
        return self.current

    def save(self):
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            data = {"version": 1, "current": self.current, "styles": self.styles}
            tmp = self.path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(data, fh, ensure_ascii=False, indent=2)
            if os.path.isfile(self.path):
                try:
                    import shutil
                    shutil.copy2(self.path, self.path + ".bak")
                except OSError:
                    pass
            os.replace(tmp, self.path)
            return True
        except OSError:
            return False

    def load(self):
        if not os.path.isfile(self.path):
            return False
        try:
            with open(self.path, encoding="utf-8") as fh:
                data = json.load(fh)
            styles = {}
            for n, d in (data.get("styles") or {}).items():
                if valid_name(n):
                    try:
                        styles[n.upper()] = normalize(d)
                    except ValueError:
                        continue
            for n, d in BUILTIN.items():
                styles.setdefault(n, normalize(d))
            self.styles = styles
            cur = str(data.get("current") or "PADRAO").upper()
            self.current = cur if cur in styles else "PADRAO"
            return True
        except (OSError, ValueError, AttributeError, TypeError):
            try:
                os.replace(self.path, self.path + ".corrupt-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
            except OSError:
                pass
            return False


def apply_to_model(model, style, name=""):
    st = C.style(model)
    st.clear()
    st.update(copy.deepcopy(normalize(style)))
    st["name"] = str(name)
    return st


def model_style(model):
    st = dict(C.style(model))
    name = st.pop("name", "")
    return normalize({k: v for k, v in st.items() if k in DEFAULTS}), name
