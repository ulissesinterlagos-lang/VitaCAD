"""VitaCAD FASE 4 - DXF R2000 com DIMSTYLE e DIMENSION nativos.

Grava tabela DIMSTYLE, blocos anonimos *D<n> e entidades DIMENSION com as
subclasses AcDbAlignedDimension / AcDbRotatedDimension / AcDbRadialDimension /
AcDbDiametricDimension. Cotas angulares/ordenadas saem explodidas (declarado).
"""
from __future__ import annotations

import math

from model import dimension as dim_mod
from model import geom
from model import hatch as hatch_mod

NL = chr(10)


class _W:
    def __init__(self):
        self.out = []
        self.h = 0x300

    def p(self, c, v):
        self.out.append(str(c))
        self.out.append(str(v))

    def hn(self):
        self.h += 1
        return format(self.h, "X")

    def text(self):
        return NL.join(self.out) + NL


def _f(v):
    return f"{float(v):.6f}"


def _pt(w, code, x, y, z=0.0):
    w.p(code, _f(x))
    w.p(code + 10, _f(y))
    w.p(code + 20, _f(z))


def _san(v):
    return str(v).replace("\r", " ").replace("\n", " ")[:200]


def _xdata_cogopoint(w, e, cp):
    """Escreve XDATA do CogoPoint (APPID + 1000/1001) - mesmo padrão de cogo.dxf_records."""
    from core import cogo as C
    w.p(1001, C.APPID)
    w.p(1000, "num=%s" % cp.get("number", 0))
    w.p(1000, "name=%s" % _san(cp.get("name", "")))
    w.p(1000, "code=%s" % _san(cp.get("code", "")))
    w.p(1000, "desc=%s" % _san(cp.get("desc", "")))
    if cp.get("z_ortho") is not None:
        w.p(1000, "zortho=%r" % float(cp["z_ortho"]))
    for k, v in (cp.get("attrs") or {}).items():
        w.p(1000, "a.%s=%s" % (_san(k), _san(v)))


def _write_dimstyle_from_model(w, st):
    """Escreve um DIMSTYLE a partir de um objeto DimStyle do modelo."""
    # Mapeia setas para nomes de blocos AutoCAD
    arrow_map = {"closed": "_CLOSED", "open": "_OPEN", "tick": "_TICK", "dot": "_DOT", "none": "_NONE"}
    def arrow_block(val):
        return arrow_map.get(val, "_CLOSED")

    w.p(0, "DIMSTYLE")
    w.p(105, w.hn())
    w.p(100, "AcDbSymbolTableRecord")
    w.p(100, "AcDbDimStyleTableRecord")
    w.p(2, st.name)
    w.p(70, 0)
    w.p(40, _f(st.scale))
    w.p(41, _f(st.arrow_size))
    w.p(42, _f(st.ext_offset))
    w.p(43, _f(6.0))  # dimscale linear
    w.p(44, _f(st.ext_overshoot))
    w.p(71, 0)
    w.p(72, 0)
    w.p(73, 0)
    w.p(74, 0)
    w.p(77, 1)
    w.p(78, int(st.decimals))
    w.p(140, _f(st.text_height))
    w.p(141, _f(st.text_height))
    w.p(144, "1.0")
    w.p(147, _f(st.gap))
    # Campos estendidos
    w.p(45, _f(st.ext_offset))
    w.p(46, _f(st.ext_overshoot))
    w.p(48, _f(1 if st.text_bold else 0))
    w.p(145, _f(st.ext_offset))
    w.p(146, _f(st.ext_overshoot))
    # Estilo de texto
    w.p(3, st.font)
    w.p(4, "")
    # XDATA com terminadores legiveis
    from core import cogo as C
    w.p(1001, C.APPID)
    w.p(1000, "arrow_first=%s" % st.arrow_first)
    w.p(1000, "arrow_second=%s" % st.arrow_second)
    w.p(1000, "arrow_leader=%s" % st.arrow_leader)
    w.p(1000, "arrow_angular=%s" % st.arrow_angular)
    w.p(1000, "arrow_continue=%s" % st.arrow_continue)
    w.p(1000, "arrow_baseline=%s" % st.arrow_baseline)
    w.p(1000, "arrow_ordinate=%s" % st.arrow_ordinate)

def _dimstyle(w, name, scale=1.0, txt=2.5, arrow=2.5, gap=0.8,
              exo=1.0, exe=1.5, dli=6.0, dec=2,
              arrow_first=None, arrow_second=None, arrow_leader=None,
              arrow_angular=None, arrow_continue=None, arrow_baseline=None, arrow_ordinate=None,
              line_color="BYLAYER", text_color="BYLAYER", text_bold=False, text_italic=False,
              font="Arial", text_placement="above", ext_offset=1.0, ext_overshoot=1.5,
              suppress_ext1=False, suppress_ext2=False, decimals=2, unit_scale=1.0,
              prefix="", suffix="", angle_unit="deg", angle_decimals=0, zero_suppress="none",
              decimal_sep=".", thousands_sep="", rounding=0.0, force_text_inside=False,
              layer="COTAS", description=""):
    # Fallback para compatibilidade: cria DimStyle temporario
    from model.dimstyle import DimStyle
    st = DimStyle(
        name=name, scale=scale, arrow_size=arrow, text_height=txt, gap=gap,
        ext_offset=exo, ext_overshoot=exe, decimals=dec,
        arrow_first=arrow_first or "closed", arrow_second=arrow_second or "closed",
        arrow_leader=arrow_leader or "closed", arrow_angular=arrow_angular or "closed",
        arrow_continue=arrow_continue or "closed", arrow_baseline=arrow_baseline or "closed",
        arrow_ordinate=arrow_ordinate or "closed",
        text_bold=text_bold, font=font, text_placement=text_placement,
        suppress_ext1=suppress_ext1, suppress_ext2=suppress_ext2,
        layer=line_color, description=description
    )
    _write_dimstyle_from_model(w, st)


def _geom_in_block(w, e, owner):
    """Desenha a geometria da cota dentro do bloco anonimo."""
    for pr in dim_mod.primitives(e):
        if pr.kind == "line":
            w.p(0, "LINE"); w.p(5, w.hn()); w.p(330, owner)
            w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbLine")
            _pt(w, 10, pr.points[0][0], pr.points[0][1])
            _pt(w, 11, pr.points[1][0], pr.points[1][1])
        elif pr.kind == "poly":
            w.p(0, "LWPOLYLINE"); w.p(5, w.hn()); w.p(330, owner)
            w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbPolyline")
            w.p(90, len(pr.points)); w.p(70, 1); w.p(43, "0.0")
            for x, y in pr.points:
                w.p(10, _f(x)); w.p(20, _f(y))
        elif pr.kind == "text":
            w.p(0, "TEXT"); w.p(5, w.hn()); w.p(330, owner)
            w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbText")
            _pt(w, 10, pr.points[0][0], pr.points[0][1])
            w.p(40, _f(pr.height)); w.p(1, pr.text); w.p(50, _f(pr.rotation))
            w.p(7, "STANDARD"); w.p(100, "AcDbText")


def _text_mid(e):
    for pr in dim_mod.primitives(e):
        if pr.kind == "text":
            return pr.points[0], pr.text
    p = e.points[-1] if e.points else (0.0, 0.0)
    return p, getattr(e, "text", "")


def _dimension(w, e, owner, blkname, style):
    kind = getattr(e, "dim_kind", "aligned")
    mid, txt = _text_mid(e)
    if kind in ("aligned", "horizontal", "vertical"):
        p1, p2, q = e.points[0], e.points[1], e.points[2]
        dtype = 1 if kind == "aligned" else 0
        rot = 0.0 if kind != "vertical" else 90.0
        val = (math.hypot(p2[0] - p1[0], p2[1] - p1[1]) if kind == "aligned"
               else (abs(p2[0] - p1[0]) if kind == "horizontal"
                     else abs(p2[1] - p1[1])))
        w.p(0, "DIMENSION"); w.p(5, w.hn()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, e.layer)
        w.p(100, "AcDbDimension")
        w.p(2, blkname)
        _pt(w, 10, q[0], q[1])
        _pt(w, 11, mid[0], mid[1])
        w.p(70, 32 + dtype)
        w.p(71, 5)
        w.p(72, 1)
        w.p(41, "1.0")
        w.p(42, _f(val))
        w.p(1, txt)
        w.p(3, style)
        if dtype == 1:
            w.p(100, "AcDbAlignedDimension")
        else:
            w.p(100, "AcDbRotatedDimension")
        _pt(w, 12, p1[0], p1[1])
        _pt(w, 13, p2[0], p2[1])
        _pt(w, 14, q[0], q[1])
        if dtype == 0:
            w.p(50, _f(rot))
        return True
    if kind in ("radius", "diameter") and len(e.points) >= 2:
        c, pk = e.points[0], e.points[1]
        ux, uy = geom_unit(pk[0] - c[0], pk[1] - c[1])
        on = (c[0] + ux * e.radius, c[1] + uy * e.radius)
        w.p(0, "DIMENSION"); w.p(5, w.hn()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, e.layer)
        w.p(100, "AcDbDimension")
        w.p(2, blkname)
        _pt(w, 10, on[0], on[1])
        _pt(w, 11, mid[0], mid[1])
        w.p(70, 32 + (4 if kind == "radius" else 3))
        w.p(71, 5)
        w.p(40, "1.0")
        w.p(42, _f(e.radius if kind == "radius" else 2 * e.radius))
        w.p(1, txt)
        w.p(3, style)
        if kind == "radius":
            w.p(100, "AcDbRadialDimension")
            _pt(w, 15, c[0], c[1])
            w.p(40, _f(e.radius))
        else:
            w.p(100, "AcDbDiametricDimension")
            _pt(w, 15, c[0] - ux * e.radius, c[1] - uy * e.radius)
            w.p(40, _f(2 * e.radius))
        return True
    return False


def geom_unit(dx, dy):
    L = math.hypot(dx, dy)
    return (dx / L, dy / L) if L > 1e-12 else (1.0, 0.0)


def _get_point_style_pdmode_pdsize(model):
    """Obtem PDMODE/PDSIZE do estilo de ponto atual do modelo."""
    try:
        from core.point_style import get_pdmode_pdsize, load_library
        lib = load_library()
        if lib.current in lib.styles:
            current_style = lib.styles[lib.current]
            return get_pdmode_pdsize(current_style)
    except Exception:
        pass
    return None, None


def dumps(model, style_name="VITACAD", style_kw=None) -> str:
    w = _W()
    layers = getattr(model, "layers", {})
    names = ["0"] + [n for n in layers if n != "0"]
    blocks = getattr(model, "blocks", {})
    dims = [e for e in model.entities.values()
            if e.kind == "dimension"
            and getattr(e, "dim_kind", "") in
            ("aligned", "horizontal", "vertical", "radius", "diameter")]
    exploded = [e for e in model.entities.values()
                if e.kind == "dimension" and e not in dims]

    # Obtem estilo de cota do modelo (se disponivel)
    dimstyle = None
    if hasattr(model, "dimstyles"):
        from model.dimstyle_ext import StyleBookEx
        if isinstance(model.dimstyles, StyleBookEx):
            dimstyle = model.dimstyles.get(model.dimstyles.current)

    w.p(0, "SECTION"); w.p(2, "HEADER")
    w.p(9, "$ACADVER"); w.p(1, "AC1015")
    w.p(9, "$INSUNITS"); w.p(70, 6)
    w.p(9, "$DIMSCALE"); w.p(40, "1.0")
    w.p(9, "$DIMSTYLE"); w.p(2, style_name)
    w.p(9, "$HANDSEED"); w.p(5, "FFFFF")
    # $PDMODE e $PDSIZE do estilo de ponto (se disponivel)
    pdmode, pdsize = _get_point_style_pdmode_pdsize(model)
    if pdmode is not None:
        w.p(9, "$PDMODE"); w.p(70, str(int(pdmode)))
    if pdsize is not None:
        w.p(9, "$PDSIZE"); w.p(40, "%.6f" % float(pdsize))
    w.p(0, "ENDSEC")

    w.p(0, "SECTION"); w.p(2, "TABLES")

    # Calcula centro do desenho para VPORT (precisa vir ANTES das tabelas)
    def _calc_vport_center(model):
        min_x = min_y = float('inf')
        max_x = max_y = float('-inf')
        for e in model.entities.values():
            if e.kind == "line":
                for x, y in e.points:
                    min_x = min(min_x, x); max_x = max(max_x, x)
                    min_y = min(min_y, y); max_y = max(max_y, y)
            elif e.kind == "circle":
                cx, cy = e.points[0]; r = e.radius
                min_x = min(min_x, cx - r); max_x = max(max_x, cx + r)
                min_y = min(min_y, cy - r); max_y = max(max_y, cy + r)
            elif e.kind == "arc":
                data = geom.arc_data(*e.points)
                if data:
                    (cx, cy), r, a1, span = data
                    a1_rad = math.radians(a1); a2_rad = a1_rad + math.radians(span)
                    min_x = min(min_x, cx - r, cx + r * math.cos(a1_rad), cx + r * math.cos(a2_rad))
                    max_x = max(max_x, cx - r, cx + r * math.cos(a1_rad), cx + r * math.cos(a2_rad))
                    min_y = min(min_y, cy - r, cy + r * math.sin(a1_rad), cy + r * math.sin(a2_rad))
                    max_y = max(max_y, cy - r, cy + r * math.sin(a1_rad), cy + r * math.sin(a2_rad))
            elif e.kind in ("polyline", "hatch"):
                for x, y in e.points:
                    min_x = min(min_x, x); max_x = max(max_x, x)
                    min_y = min(min_y, y); max_y = max(max_y, y)
            elif e.kind == "point":
                x, y = e.points[0]
                min_x = min(min_x, x); max_x = max(max_x, x)
                min_y = min(min_y, y); max_y = max(max_y, y)
            elif e.kind == "text":
                x, y = e.points[0]
                min_x = min(min_x, x); max_x = max(max_x, x)
                min_y = min(min_y, y); max_y = max(max_y, y)
            elif e.kind == "insert":
                x, y = e.points[0]
                min_x = min(min_x, x); max_x = max(max_x, x)
                min_y = min(min_y, y); max_y = max(max_y, y)
        if min_x == float('inf'):
            return 0.0, 0.0, 1.0, 1.0
        height = max_y - min_y
        width = max_x - min_x
        # Adiciona 10% de margem para garantir que a view height seja > altura do desenho
        view_height = max(1.0, height * 1.1)
        view_width = max(1.0, width * 1.1)
        return (min_x + max_x) / 2.0, (min_y + max_y) / 2.0, view_height, view_width

    vport_cx, vport_cy, vport_height, vport_width = _calc_vport_center(model)

    # VPORT table (required by AutoCAD) - deve ser a PRIMEIRA tabela
    w.p(0, "TABLE"); w.p(2, "VPORT"); w.p(5, w.hn())
    w.p(100, "AcDbSymbolTable"); w.p(70, 1)
    w.p(0, "VPORT"); w.p(5, w.hn())
    w.p(100, "AcDbSymbolTableRecord"); w.p(100, "AcDbViewportTableRecord")
    w.p(2, "*ACTIVE"); w.p(70, 0)
    # Lower left corner of viewport in NDC (always 0,0 for *ACTIVE)
    w.p(10, "0.0"); w.p(20, "0.0")
    # Upper right corner of viewport in NDC (always 1,1 for *ACTIVE)
    w.p(11, "1.0"); w.p(21, "1.0")
    # Center point in WCS
    w.p(12, _f(vport_cx)); w.p(22, _f(vport_cy))
    # Target point in WCS (same as center for plan view)
    w.p(13, _f(vport_cx)); w.p(23, _f(vport_cy))
    # View height, width, lens length
    w.p(40, _f(vport_height)); w.p(41, _f(vport_width)); w.p(42, "50.0")
    # View direction (0,0,1 for plan view)
    w.p(43, "0.0"); w.p(44, "0.0"); w.p(45, "1.0")
    # Target point in WCS (0,0,0 for plan view)
    w.p(46, "0.0"); w.p(47, "0.0"); w.p(48, "0.0")
    # Snap base point
    w.p(50, "0.0"); w.p(51, "0.0")
    w.p(71, "0"); w.p(72, "100"); w.p(73, "1"); w.p(74, "3")
    w.p(75, "0"); w.p(76, "0"); w.p(77, "0"); w.p(77, "0")
    w.p(90, "0.0"); w.p(281, "0.0"); w.p(65, "0.0"); w.p(141, "0.0")
    w.p(142, "0.0"); w.p(143, "0.0"); w.p(144, "0.0"); w.p(145, "0.0")
    w.p(146, "0.0"); w.p(150, "0.0"); w.p(151, "0.0"); w.p(160, "0.0")
    w.p(161, "0.0"); w.p(170, "0.0"); w.p(171, "0.0")
    w.p(0, "ENDTAB")

    # LTYPE table
    w.p(0, "TABLE"); w.p(2, "LTYPE"); w.p(5, w.hn())
    w.p(100, "AcDbSymbolTable"); w.p(70, 1)
    w.p(0, "LTYPE"); w.p(5, w.hn()); w.p(100, "AcDbSymbolTableRecord")
    w.p(100, "AcDbLinetypeTableRecord"); w.p(2, "CONTINUOUS"); w.p(70, 0)
    w.p(3, "Solid line"); w.p(72, 65); w.p(73, 0); w.p(40, "0.0")
    w.p(0, "ENDTAB")

    # LAYER table
    w.p(0, "TABLE"); w.p(2, "LAYER"); w.p(5, w.hn())
    w.p(100, "AcDbSymbolTable"); w.p(70, len(names))
    for n in names:
        lay = layers.get(n)
        w.p(0, "LAYER"); w.p(5, w.hn()); w.p(100, "AcDbSymbolTableRecord")
        w.p(100, "AcDbLayerTableRecord"); w.p(2, n); w.p(70, 0); w.p(390, "F")
        w.p(62, 7 if (lay is None or getattr(lay, "visible", True)) else -7)
        w.p(6, "CONTINUOUS")
    w.p(0, "ENDTAB")

    # STYLE table
    w.p(0, "TABLE"); w.p(2, "STYLE"); w.p(5, w.hn())
    w.p(100, "AcDbSymbolTable"); w.p(70, 1)
    w.p(0, "STYLE"); w.p(5, w.hn()); w.p(100, "AcDbSymbolTableRecord")
    w.p(100, "AcDbTextStyleTableRecord"); w.p(2, "STANDARD"); w.p(70, 0)
    w.p(40, "0.0"); w.p(41, "1.0"); w.p(50, "0.0"); w.p(71, 0)
    w.p(42, "2.5"); w.p(3, "txt"); w.p(4, "")
    w.p(0, "ENDTAB")

    # VIEW table (required by AutoCAD)
    w.p(0, "TABLE"); w.p(2, "VIEW"); w.p(5, w.hn())
    w.p(100, "AcDbSymbolTable"); w.p(70, 0)
    w.p(0, "ENDTAB")

    # UCS table (required by AutoCAD)
    w.p(0, "TABLE"); w.p(2, "UCS"); w.p(5, w.hn())
    w.p(100, "AcDbSymbolTable"); w.p(70, 0)
    w.p(0, "ENDTAB")

    # APPID table
    w.p(0, "TABLE"); w.p(2, "APPID"); w.p(5, w.hn())
    w.p(100, "AcDbSymbolTable"); w.p(70, 2)
    for _an in ("ACAD", "VITACAD_COGO"):
        w.p(0, "APPID"); w.p(5, w.hn()); w.p(100, "AcDbSymbolTableRecord")
        w.p(100, "AcDbRegAppTableRecord"); w.p(2, _an); w.p(70, 0)
    w.p(0, "ENDTAB")

    # DIMSTYLE table
    w.p(0, "TABLE"); w.p(2, "DIMSTYLE"); w.p(5, w.hn())
    # Escreve todos os estilos de cota do modelo (se disponivel)
    if hasattr(model, "dimstyles"):
        from model.dimstyle_ext import StyleBookEx
        if isinstance(model.dimstyles, StyleBookEx):
            all_styles = list(model.dimstyles.styles.values())
            # Garante que o estilo atual (style_name) esteja incluido
            style_names = {st.name for st in all_styles}
            extra_styles = []
            if style_name not in style_names:
                # Cria estilo temporario com o nome solicitado
                from model.dimstyle import DimStyle
                extra_styles.append(DimStyle(name=style_name))
            total_styles = len(all_styles) + len(extra_styles)
            w.p(100, "AcDbSymbolTable"); w.p(70, total_styles)
            w.p(100, "AcDbDimStyleTable"); w.p(71, total_styles)
            for st in all_styles:
                _write_dimstyle_from_model(w, st)
            for st in extra_styles:
                _write_dimstyle_from_model(w, st)
        else:
            # Fallback: apenas estilo atual
            w.p(100, "AcDbSymbolTable"); w.p(70, 1)
            w.p(100, "AcDbDimStyleTable")
            style_args = dict(style_kw or {})
            if dimstyle is not None:
                for k in ("arrow_first", "arrow_second", "arrow_leader",
                          "arrow_angular", "arrow_continue", "arrow_baseline", "arrow_ordinate"):
                    v = getattr(dimstyle, k, None)
                    if v is not None:
                        style_args[k] = v
            _dimstyle(w, style_name, **style_args)
    else:
        # Fallback: apenas estilo atual
        w.p(100, "AcDbSymbolTable"); w.p(70, 1)
        w.p(100, "AcDbDimStyleTable"); w.p(71, 1)
        style_args = dict(style_kw or {})
        if dimstyle is not None:
            for k in ("arrow_first", "arrow_second", "arrow_leader",
                      "arrow_angular", "arrow_continue", "arrow_baseline", "arrow_ordinate"):
                v = getattr(dimstyle, k, None)
                if v is not None:
                    style_args[k] = v
        _dimstyle(w, style_name, **style_args)
    w.p(0, "ENDTAB")

    br_ms, br_ps = w.hn(), w.hn()
    bh = {}
    dh = {}
    w.p(0, "TABLE"); w.p(2, "BLOCK_RECORD"); w.p(5, w.hn())
    w.p(100, "AcDbSymbolTable"); w.p(70, 2 + len(blocks) + len(dims))
    for tag, hnd in (("*Model_Space", br_ms), ("*Paper_Space", br_ps)):
        w.p(0, "BLOCK_RECORD"); w.p(5, hnd)
        w.p(100, "AcDbSymbolTableRecord"); w.p(100, "AcDbBlockTableRecord")
        w.p(2, tag)
    for bn in blocks:
        bh[bn] = w.hn()
        w.p(0, "BLOCK_RECORD"); w.p(5, bh[bn])
        w.p(100, "AcDbSymbolTableRecord"); w.p(100, "AcDbBlockTableRecord")
        w.p(2, bn)
    for i, e in enumerate(dims, start=1):
        nm = "*D" + str(i)
        dh[e.id] = (nm, w.hn())
        w.p(0, "BLOCK_RECORD"); w.p(5, dh[e.id][1])
        w.p(100, "AcDbSymbolTableRecord"); w.p(100, "AcDbBlockTableRecord")
        w.p(2, nm); w.p(70, 1)
    w.p(0, "ENDTAB")

    w.p(0, "ENDSEC")

    w.p(0, "SECTION"); w.p(2, "BLOCKS")
    for tag, owner in (("*Model_Space", br_ms), ("*Paper_Space", br_ps)):
        w.p(0, "BLOCK"); w.p(5, w.hn()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, "0"); w.p(100, "AcDbBlockBegin")
        w.p(2, tag); w.p(70, 0); _pt(w, 10, 0.0, 0.0); w.p(3, tag); w.p(1, "")
        w.p(0, "ENDBLK"); w.p(5, w.hn()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, "0"); w.p(100, "AcDbBlockEnd")
    for bn, bd in blocks.items():
        owner = bh[bn]
        w.p(0, "BLOCK"); w.p(5, w.hn()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, "0"); w.p(100, "AcDbBlockBegin")
        w.p(2, bn); w.p(70, 0)
        _pt(w, 10, bd.base_point[0], bd.base_point[1]); w.p(3, bn); w.p(1, "")
        for t in bd.entities:
            _plain(w, t, owner, bh)
        w.p(0, "ENDBLK"); w.p(5, w.hn()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, "0"); w.p(100, "AcDbBlockEnd")
    for e in dims:
        nm, owner = dh[e.id]
        w.p(0, "BLOCK"); w.p(5, w.hn()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbBlockBegin")
        w.p(2, nm); w.p(70, 1); _pt(w, 10, 0.0, 0.0); w.p(3, nm); w.p(1, "")
        _geom_in_block(w, e, owner)
        w.p(0, "ENDBLK"); w.p(5, w.hn()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbBlockEnd")
    w.p(0, "ENDSEC")

    w.p(0, "SECTION"); w.p(2, "ENTITIES")
    for e in model.entities.values():
        if hasattr(model, "is_visible") and not model.is_visible(e):
            continue
        if e.id in dh:
            _dimension(w, e, br_ms, dh[e.id][0], style_name)
        else:
            _plain(w, e, br_ms, bh)
    w.p(0, "ENDSEC")
    w.p(0, "SECTION"); w.p(2, "OBJECTS")
    w.p(0, "DICTIONARY"); w.p(5, "C"); w.p(330, "0"); w.p(100, "AcDbDictionary"); w.p(281, 1)
    w.p(3, "ACAD_GROUP"); w.p(350, "D"); w.p(3, "ACAD_PLOTSTYLENAME"); w.p(350, "E")
    w.p(0, "DICTIONARY"); w.p(5, "D"); w.p(102, "{ACAD_REACTORS"); w.p(330, "C"); w.p(102, "}")
    w.p(330, "C"); w.p(100, "AcDbDictionary"); w.p(281, 1)
    w.p(0, "ACDBDICTIONARYWDFLT"); w.p(5, "E"); w.p(102, "{ACAD_REACTORS"); w.p(330, "C"); w.p(102, "}")
    w.p(330, "C"); w.p(100, "AcDbDictionary"); w.p(281, 1); w.p(3, "Normal"); w.p(350, "F")
    w.p(100, "AcDbDictionaryWithDefault"); w.p(340, "F")
    w.p(0, "ACDBPLACEHOLDER"); w.p(5, "F"); w.p(102, "{ACAD_REACTORS"); w.p(330, "E"); w.p(102, "}"); w.p(330, "E")
    w.p(0, "ENDSEC")
    w.p(0, "EOF")
    return w.text()


def _plain(w, e, owner, bh):
    k = e.kind
    if k == "insert" and getattr(e, "block_name", "") in bh:
        w.p(0, "INSERT"); w.p(5, w.hn()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbBlockReference")
        w.p(2, e.block_name); _pt(w, 10, e.points[0][0], e.points[0][1])
        s = getattr(e, "scale", 1.0) or 1.0
        w.p(41, _f(s)); w.p(42, _f(s)); w.p(43, _f(s))
        w.p(50, _f(getattr(e, "rotation", 0.0)))
        return
    if k == "line" and len(e.points) >= 2:
        w.p(0, "LINE"); w.p(5, w.hn()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbLine")
        _pt(w, 10, e.points[0][0], e.points[0][1])
        _pt(w, 11, e.points[1][0], e.points[1][1])
        return
    if k == "circle":
        w.p(0, "CIRCLE"); w.p(5, w.hn()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbCircle")
        _pt(w, 10, e.points[0][0], e.points[0][1]); w.p(40, _f(e.radius))
        return
    if k == "arc":
        data = geom.arc_data(*e.points)
        if data is None:
            return
        (cx, cy), r, a1, span = data
        a0, aend = (a1, a1 + span) if span >= 0 else (a1 + span, a1)
        w.p(0, "ARC"); w.p(5, w.hn()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbCircle")
        _pt(w, 10, cx, cy); w.p(40, _f(r)); w.p(100, "AcDbArc")
        w.p(50, _f(a0 % 360.0)); w.p(51, _f(aend % 360.0))
        return
    if k in ("polyline", "hatch"):
        closed = bool(getattr(e, "closed", False)) or k == "hatch"
        w.p(0, "LWPOLYLINE"); w.p(5, w.hn()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbPolyline")
        w.p(90, len(e.points)); w.p(70, 1 if closed else 0); w.p(43, "0.0")
        for x, y in e.points:
            w.p(10, _f(x)); w.p(20, _f(y))
        if k == "hatch" and getattr(e, "pattern", "LINES") == "SOLID":
            _hatch(w, e, owner)
        return
    if k == "text":
        w.p(0, "TEXT"); w.p(5, w.hn()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbText")
        _pt(w, 10, e.points[0][0], e.points[0][1])
        w.p(40, _f(e.height)); w.p(1, e.text); w.p(50, _f(e.rotation))
        w.p(7, "STANDARD"); w.p(100, "AcDbText")
        return
    if k == "dimension":
        _geom_in_block(w, e, owner)
        return
    if k == "point":
        x, y = e.points[0][0], e.points[0][1]
        cp = getattr(e, "cp", None) or {}
        z = float(cp.get("z") or 0.0)
        w.p(0, "POINT"); w.p(5, w.hn()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbPoint")
        _pt(w, 10, x, y, z)
        # XDATA com atributos do CogoPoint (mesmo padrão de cogo.dxf_records)
        _xdata_cogopoint(w, e, cp)
        return


def _hatch(w, e, owner):
    w.p(0, "HATCH"); w.p(5, w.hn()); w.p(330, owner)
    w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbHatch")
    _pt(w, 10, 0.0, 0.0)
    w.p(210, "0.0"); w.p(220, "0.0"); w.p(230, "1.0")
    w.p(2, "SOLID"); w.p(70, 1); w.p(71, 0); w.p(91, 1)
    # Contorno por arestas (edge-based): 92=1 (externo), 93=n arestas, 72=1 antes de cada aresta
    w.p(92, 1)
    pts = list(e.points) + [e.points[0]]
    n_edges = len(pts) - 1
    w.p(93, n_edges)
    for a, b in zip(pts, pts[1:]):
        w.p(72, 1)
        w.p(10, _f(a[0])); w.p(20, _f(a[1]))
        w.p(11, _f(b[0])); w.p(21, _f(b[1]))
    # 97=0 para contorno por arestas (sem objetos de origem)
    w.p(97, 0)
    w.p(75, 0); w.p(76, 1)
    # HATCH solido (edge-based 92=1): NENHUM 47 antes do 98
    # (regra AutoCAD: 75,76,98 abre; com 47 antes do 98 -> "expected group code 98")
    cx = sum(p[0] for p in e.points) / len(e.points)
    cy = sum(p[1] for p in e.points) / len(e.points)
    w.p(98, 1); w.p(10, _f(cx)); w.p(20, _f(cy))


def save(path, model, style_name="VITACAD", style_kw=None):
    with open(path, "wb") as fh:
        fh.write(dumps(model, style_name, style_kw).encode("utf-8"))
    return len(model.entities)


def _pairs(text):
    lines = text.splitlines()
    for i in range(0, len(lines) - 1, 2):
        try:
            code = int(lines[i].strip())
        except ValueError:
            continue
        yield code, lines[i + 1].strip()


def loads(text, model):
    """Le DIMSTYLE + DIMENSION nativos e reconstroi cotas do modelo."""
    pairs = list(_pairs(text))
    stats = {"dimstyles": [], "dimensions": 0, "imported": 0, "skipped": 0}
    i = 0
    section = ""
    while i < len(pairs):
        c, v = pairs[i]
        if c == 0 and v == "SECTION" and i + 1 < len(pairs):
            section = pairs[i + 1][1]
            i += 2
            continue
        if c == 0 and v == "ENDSEC":
            section = ""
            i += 1
            continue
        if c == 0 and section == "TABLES" and v == "DIMSTYLE":
            j = i + 1
            while j < len(pairs) and pairs[j][0] != 0:
                if pairs[j][0] == 2:
                    stats["dimstyles"].append(pairs[j][1])
                j += 1
            i = j
            continue
        if c == 0 and section == "ENTITIES" and v == "DIMENSION":
            j = i + 1
            d = {}
            while j < len(pairs) and pairs[j][0] != 0:
                cc, vv = pairs[j]
                if cc not in d:
                    d[cc] = vv
                j += 1

            def ff(code, default=0.0):
                try:
                    return float(d.get(code, default))
                except (TypeError, ValueError):
                    return default

            layer = d.get(8, "0") or "0"
            if layer not in model.layers:
                if hasattr(model, "add_layer"):
                    model.add_layer(layer)
                else:
                    model.layers.append(layer)
            prev = model.current_layer
            model.current_layer = layer
            typ = int(ff(70)) & 0x07
            made = None
            if typ in (0, 1):
                p1 = (ff(12), ff(22))
                p2 = (ff(13), ff(23))
                q = (ff(14), ff(24))
                if typ == 1:
                    kind = "aligned"
                    val = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
                else:
                    rot = ff(50) % 180.0
                    kind = "vertical" if 45.0 < rot < 135.0 else "horizontal"
                    val = abs(p2[1] - p1[1]) if kind == "vertical" else abs(p2[0] - p1[0])
                made = model.dimension(kind, p1, p2, q, val)
            elif typ in (3, 4):
                c = (ff(15), ff(25))
                on = (ff(10), ff(20))
                r = ff(40) or math.hypot(on[0] - c[0], on[1] - c[1])
                if typ == 3:
                    r = r / 2.0
                made = model.dimension_radial(c, on, r, diameter=(typ == 3))
            if made is None:
                stats["skipped"] += 1
            else:
                stats["dimensions"] += 1
                stats["imported"] += 1
            model.current_layer = prev
            i = j
            continue
        i += 1
    return stats


def load_dimensions(path, model):
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        return loads(fh.read(), model)
