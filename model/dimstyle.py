"""VitaCAD FASE 3 - estilos de cota nomeados (DIMSTYLE)."""
from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass
class DimStyle:
    name: str = "PADRAO"
    text_height: float = 2.5
    arrow_size: float = 2.5
    ext_offset: float = 1.0
    ext_overshoot: float = 1.5
    gap: float = 0.8
    decimals: int = 2
    prefix: str = ""
    suffix: str = ""
    unit_scale: float = 1.0
    layer: str = "COTAS"
    force_text_inside: bool = False
    scale: float = 1.0
    # --- parte 1 do Dimension Style Manager (model/dimstyle_ext.py valida e descreve estes campos)
    description: str = ""
    font: str = "Arial"
    text_bold: bool = False
    text_italic: bool = False
    text_color: str = "BYLAYER"
    text_placement: str = "above"
    line_color: str = "BYLAYER"
    arrow_first: str = "closed"
    arrow_second: str = "closed"
    arrow_leader: str = "closed"
    arrow_angular: str = "closed"
    arrow_continue: str = "closed"
    arrow_baseline: str = "closed"
    arrow_ordinate: str = "closed"
    suppress_ext1: bool = False
    suppress_ext2: bool = False
    decimal_sep: str = "."
    thousands_sep: str = ""
    rounding: float = 0.0
    zero_suppress: str = "none"
    angle_unit: str = "deg"
    angle_decimals: int = 1


DEFAULT_STYLES = {
    "PADRAO": DimStyle(),
    "TOPO_1000": DimStyle(name="TOPO_1000", text_height=2.0, arrow_size=2.0, ext_offset=1.0, ext_overshoot=1.5,
                          gap=0.6, decimals=3, suffix=" m", unit_scale=1.0, layer="COTAS",
                          force_text_inside=False, scale=1.0, description="",
                          font="Arial", text_bold=False, text_italic=False, text_color="BYLAYER",
                          text_placement="above", line_color="BYLAYER",
                          arrow_first="closed", arrow_second="closed", arrow_leader="closed",
                          arrow_angular="closed", arrow_continue="closed", arrow_baseline="closed", arrow_ordinate="closed",
                          suppress_ext1=False, suppress_ext2=False, decimal_sep=".", thousands_sep="",
                          rounding=0.0, zero_suppress="none", angle_unit="deg", angle_decimals=1),
    "ARQ_50": DimStyle(name="ARQ_50", text_height=0.12, arrow_size=0.10, ext_offset=0.05, ext_overshoot=0.08,
                       gap=0.04, decimals=2, suffix=" m", unit_scale=1.0, layer="COTAS",
                       force_text_inside=False, scale=1.0, description="",
                       font="Arial", text_bold=False, text_italic=False, text_color="BYLAYER",
                       text_placement="above", line_color="BYLAYER",
                       arrow_first="closed", arrow_second="closed", arrow_leader="closed",
                       arrow_angular="closed", arrow_continue="closed", arrow_baseline="closed", arrow_ordinate="closed",
                       suppress_ext1=False, suppress_ext2=False, decimal_sep=".", thousands_sep="",
                       rounding=0.0, zero_suppress="none", angle_unit="deg", angle_decimals=1),
    "MECANICA": DimStyle(name="MECANICA", text_height=3.5, arrow_size=3.0, ext_offset=1.2, ext_overshoot=2.0,
                         gap=1.0, decimals=1, suffix=" mm", unit_scale=1.0, layer="COTAS",
                         force_text_inside=True, scale=1.0, description="",
                         font="Arial", text_bold=False, text_italic=False, text_color="BYLAYER",
                         text_placement="above", line_color="BYLAYER",
                         arrow_first="closed", arrow_second="closed", arrow_leader="closed",
                         arrow_angular="closed", arrow_continue="closed", arrow_baseline="closed", arrow_ordinate="closed",
                         suppress_ext1=False, suppress_ext2=False, decimal_sep=".", thousands_sep="",
                         rounding=0.0, zero_suppress="none", angle_unit="deg", angle_decimals=1),
    "TOPO_BR": DimStyle(name="TOPO_BR", text_height=2.0, arrow_size=2.0, gap=0.6, decimals=2, suffix=" m",
                        decimal_sep=",", thousands_sep=".", description="Topografia - formato brasileiro"),
    "ARQ_TICK": DimStyle(name="ARQ_TICK", text_height=0.12, arrow_size=0.10, ext_offset=0.05, ext_overshoot=0.08,
                         gap=0.04, decimals=2, suffix=" m", decimal_sep=",", arrow_first="tick", arrow_second="tick",
                         text_placement="centered", description="Arquitetura - tracos obliquos",
                         arrow_angular="tick", arrow_continue="tick", arrow_baseline="tick", arrow_ordinate="tick"),
}


class StyleBook:
    def __init__(self):
        self.styles = {k: DimStyle(**asdict(v)) for k, v in DEFAULT_STYLES.items()}
        self.current = "PADRAO"

    def add(self, st: DimStyle):
        self.styles[st.name] = st
        return st.name

    def get(self, name=None):
        return self.styles.get(name or self.current) or self.styles["PADRAO"]

    def remove(self, name):
        if name in ("PADRAO", self.current):
            return False
        return self.styles.pop(name, None) is not None

    def names(self):
        return sorted(self.styles)

    def format_value(self, value, name=None):
        s = self.get(name)
        v = float(value) * s.unit_scale
        return s.prefix + format(v, "." + str(int(s.decimals)) + "f") + s.suffix

    def apply_to_entity(self, e, name=None):
        s = self.get(name)
        if getattr(e, "kind", "") != "dimension":
            return False
        e.height = s.text_height * s.scale
        if e.dim_kind in ("aligned", "horizontal", "vertical") and len(e.points) >= 2:
            import math
            p1, p2 = e.points[0], e.points[1]
            if e.dim_kind == "aligned":
                val = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
            elif e.dim_kind == "horizontal":
                val = abs(p2[0] - p1[0])
            else:
                val = abs(p2[1] - p1[1])
            e.text = self.format_value(val, s.name)
        elif e.dim_kind in ("radius", "diameter"):
            v = e.radius * (2.0 if e.dim_kind == "diameter" else 1.0)
            e.text = ("D" if e.dim_kind == "diameter" else "R") + self.format_value(v, s.name)
        e.layer = s.layer if s.layer else e.layer
        return True
