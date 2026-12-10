"""VitaCAD - perfis de exibicao (resolucao/monitor). Logica pura, sem Qt.

Ideia: a interface foi desenhada para ~1920x1040 uteis (monitor de 24"). Em telas menores NAO se
reduz a fonte na mesma proporcao (um 20" 1600x900 tem a mesma densidade de pixels e o mesmo texto
legivel); reduz-se o que ocupa espaco: paddings, paineis, altura da linha de comando, icones e
rotulos das barras. O usuario ajusta tudo em Exibicao > Opcoes e o perfil e salvo POR MONITOR
(chave = largura x altura @ escala do sistema).
"""
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, fields

BASE_W, BASE_H = 1920.0, 1040.0
BASE_FONT = 12
PRESETS = [("Compacto (72%)", 0.72), ("Pequeno (85%)", 0.85), ("Padrao (100%)", 1.0),
           ("Grande (120%)", 1.2), ("Muito grande (140%)", 1.4)]


@dataclass
class Profile:
    ui_scale: float = 1.0        # paddings, margens, bordas, paineis
    font_px: int = 12            # texto
    icon_px: int = 16
    icons_only: bool = False     # botoes de grupo das barras so com icone (nome no tooltip)
    left_w: int = 340
    right_w: int = 286
    cli_h: int = 132
    show_left: bool = True
    show_right: bool = True
    show_cli: bool = True
    maximize: bool = False
    mode: str = "auto"           # 'auto' | 'custom'


def _clamp(v, lo, hi):
    return max(lo, min(hi, v))


def profile_from_scale(s: float, avail_w: float = BASE_W, avail_h: float = BASE_H) -> Profile:
    s = _clamp(float(s), 0.6, 1.6)
    p = Profile()
    p.ui_scale = round(s, 2)
    p.font_px = int(_clamp(round(BASE_FONT * max(0.92, s)), 10, 20))
    p.icon_px = 16 if s < 1.15 else (20 if s < 1.4 else 24)
    p.icons_only = avail_w < 1700 or avail_h < 950
    p.left_w = int(_clamp(round(340 * max(s, 0.72)), 220, 520))
    p.right_w = int(_clamp(round(286 * max(s, 0.72)), 200, 460))
    p.cli_h = int(_clamp(round(132 * max(s, 0.65)), 80, 220))
    p.show_right = avail_w >= 1400
    p.maximize = avail_w < 1700
    return p


def auto_profile(avail_w: float, avail_h: float) -> Profile:
    """avail_* = area util (logica) do monitor, em px, ja descontada a barra de tarefas."""
    s = _clamp(min(avail_w / BASE_W, avail_h / BASE_H), 0.7, 1.4)
    p = profile_from_scale(s, avail_w, avail_h)
    p.mode = "auto"
    return p


def screen_key(w: int, h: int, dpr: float = 1.0) -> str:
    return "%dx%d@%.2f" % (int(w), int(h), float(dpr))


def to_json(p: Profile) -> str:
    return json.dumps(asdict(p))


def from_json(text: str, default: Profile | None = None) -> Profile:
    base = default or Profile()
    try:
        d = json.loads(text)
    except (ValueError, TypeError):
        return base
    kw = {}
    for f in fields(Profile):
        if f.name in d:
            try:
                kw[f.name] = type(getattr(base, f.name))(d[f.name])
            except (ValueError, TypeError):
                pass
    out = Profile(**{**asdict(base), **kw})
    out.ui_scale = _clamp(out.ui_scale, 0.6, 1.6)
    out.font_px = int(_clamp(out.font_px, 8, 24))
    out.icon_px = int(_clamp(out.icon_px, 12, 40))
    return out


_FONT_RX = re.compile(r"(font-size:\s*)(\d+)px")
_PX_RX = re.compile(r"(?<![\d.])(-?)(\d+)px")


def scale_qss(qss: str, ui_scale: float, font_px: int, base_font: int = BASE_FONT) -> str:
    """Reescala os 'Npx' do QSS: font-size pela razao font_px/base_font; demais (>=2px) por ui_scale.
    Valores 0/1px (bordas finas) e fracionarios (letter-spacing) ficam intactos."""
    toks = []

    def fs(m):
        toks.append(max(8, round(int(m.group(2)) * font_px / float(base_font))))
        return "%s\x00%d\x00" % (m.group(1), len(toks) - 1)

    out = _FONT_RX.sub(fs, qss)

    def px(m):
        v = int(m.group(2))
        if v <= 1:
            return m.group(0)
        return "%s%dpx" % (m.group(1), max(2, round(v * ui_scale)))

    out = _PX_RX.sub(px, out)
    return re.sub(r"\x00(\d+)\x00", lambda m: "%dpx" % toks[int(m.group(1))], out)
