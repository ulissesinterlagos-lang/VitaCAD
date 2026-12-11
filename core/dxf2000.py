"""VitaCAD FASE 3 - DXF R2000 (AC1015) com BLOCK/INSERT/HATCH/LWPOLYLINE nativos.

Cotas sao gravadas explodidas (linha+texto) dentro de bloco anonimo, o que
preserva a aparencia em qualquer leitor sem exigir DIMSTYLE completo.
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
        self.h = 0x100

    def p(self, code, val):
        self.out.append(str(code))
        self.out.append(str(val))

    def handle(self):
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


def _dimstyle(w, name, scale=1.0, txt=2.5, arrow=2.5, gap=0.8,
              exo=1.0, exe=1.5, dli=6.0, dec=2,
              arrow_first=None, arrow_second=None, arrow_leader=None,
              arrow_angular=None, arrow_continue=None, arrow_baseline=None, arrow_ordinate=None):
    """Escreve um registro DIMSTYLE na tabela DIMSTYLE."""
    w.p(0, "DIMSTYLE")
    w.p(105, w.handle())
    w.p(100, "AcDbSymbolTableRecord")
    w.p(100, "AcDbDimStyleTableRecord")
    w.p(2, name)
    w.p(70, 0)
    w.p(40, _f(scale))      # DIMSCALE
    w.p(41, _f(arrow))      # DIMASZ
    w.p(42, _f(exo))        # DIMEXO
    w.p(43, _f(dli))        # DIMDLI
    w.p(44, _f(exe))        # DIMEXE
    w.p(70, 0)
    w.p(71, 0)
    w.p(72, 0)
    w.p(73, 0)
    w.p(74, 0)
    w.p(77, 1)
    w.p(78, int(dec))       # DIMDEC
    w.p(140, _f(txt))       # DIMTXT
    w.p(141, _f(txt))       # DIMTXT
    w.p(144, "1.0")         # DIMTFAC
    w.p(147, _f(gap))       # DIMGAP
    w.p(176, 0)
    w.p(177, 0)
    w.p(178, 0)
    # Terminadores (stored as XDATA)
    from core import cogo as C
    w.p(1001, C.APPID)
    if arrow_first is not None:
        w.p(1000, "arrow_first=%s" % arrow_first)
    if arrow_second is not None:
        w.p(1000, "arrow_second=%s" % arrow_second)
    if arrow_leader is not None:
        w.p(1000, "arrow_leader=%s" % arrow_leader)
    if arrow_angular is not None:
        w.p(1000, "arrow_angular=%s" % arrow_angular)
    if arrow_continue is not None:
        w.p(1000, "arrow_continue=%s" % arrow_continue)
    if arrow_baseline is not None:
        w.p(1000, "arrow_baseline=%s" % arrow_baseline)
    if arrow_ordinate is not None:
        w.p(1000, "arrow_ordinate=%s" % arrow_ordinate)


def _geom_in_block(w, e, owner):
    """Desenha a geometria da cota dentro do bloco anonimo."""
    for pr in dim_mod.primitives(e):
        if pr.kind == "line":
            w.p(0, "LINE"); w.p(5, w.handle()); w.p(330, owner)
            w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbLine")
            _pt(w, 10, pr.points[0][0], pr.points[0][1])
            _pt(w, 11, pr.points[1][0], pr.points[1][1])
        elif pr.kind == "poly":
            w.p(0, "LWPOLYLINE"); w.p(5, w.handle()); w.p(330, owner)
            w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbPolyline")
            w.p(90, len(pr.points)); w.p(70, 1); w.p(43, "0.0")
            for x, y in pr.points:
                w.p(10, _f(x)); w.p(20, _f(y))
        elif pr.kind == "text":
            w.p(0, "TEXT"); w.p(5, w.handle()); w.p(330, owner)
            w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbText")
            _pt(w, 10, pr.points[0][0], pr.points[0][1])
            w.p(40, _f(pr.height)); w.p(1, pr.text); w.p(50, _f(pr.rotation))
            w.p(7, "STANDARD"); w.p(100, "AcDbText")


def _dimension(w, e, owner, blkname, style):
    """Escreve entidade DIMENSION nativa (Aligned/Rotated/Radial/Diametric)."""
    kind = getattr(e, "dim_kind", "aligned")
    from model import geom
    
    if kind in ("aligned", "horizontal", "vertical"):
        p1, p2, q = e.points[0], e.points[1], e.points[2]
        dtype = 1 if kind == "aligned" else 0
        rot = 0.0 if kind != "vertical" else 90.0
        val = (math.hypot(p2[0] - p1[0], p2[1] - p1[1]) if kind == "aligned"
               else (abs(p2[0] - p1[0]) if kind == "horizontal"
                     else abs(p2[1] - p1[1])))
        w.p(0, "DIMENSION"); w.p(5, w.handle()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, e.layer)
        w.p(100, "AcDbDimension")
        w.p(2, blkname)
        _pt(w, 10, q[0], q[1])
        _pt(w, 11, e.points[2][0], e.points[2][1])  # mid point approximation
        w.p(70, 32 + dtype)
        w.p(71, 5)
        w.p(72, 1)
        w.p(41, "1.0")
        w.p(42, _f(val))
        w.p(1, getattr(e, "text", ""))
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
        dx, dy = pk[0] - c[0], pk[1] - c[1]
        L = math.hypot(dx, dy)
        if L < 1e-12:
            return False
        ux, uy = dx / L, dy / L
        on = (c[0] + ux * e.radius, c[1] + uy * e.radius)
        w.p(0, "DIMENSION"); w.p(5, w.handle()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, e.layer)
        w.p(100, "AcDbDimension")
        w.p(2, blkname)
        _pt(w, 10, on[0], on[1])
        w.p(100, "AcDbEntity"); w.p(8, e.layer)
        w.p(100, "AcDbDimension")
        w.p(2, blkname)
        # mid point
        mid_ang = math.atan2(pk[1] - c[1], pk[0] - c[0])
        mid = (c[0] + ux * e.radius * 1.5, c[1] + uy * e.radius * 1.5)
        _pt(w, 11, mid[0], mid[1])
        w.p(70, 32 + (4 if kind == "radius" else 3))
        w.p(71, 5)
        w.p(40, "1.0")
        w.p(42, _f(e.radius if kind == "radius" else 2 * e.radius))
        w.p(1, getattr(e, "text", ""))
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


def dumps(model, style_name="VITACAD", style_kw=None) -> str:
    w = _W()
    layers = getattr(model, "layers", {})
    names = ["0"] + [n for n in layers if n != "0"]
    blocks = getattr(model, "blocks", {})

    # Obtem estilo de cota do modelo (se disponivel)
    dimstyle = None
    if hasattr(model, "dimstyles"):
        from model.dimstyle_ext import StyleBookEx
        if isinstance(model.dimstyles, StyleBookEx):
            dimstyle = model.dimstyles.get(model.dimstyles.current)
    if dimstyle is None:
        # Usar estilo padrao se nao houver estilo no modelo
        from model.dimstyle import DEFAULT_STYLES
        dimstyle = DEFAULT_STYLES.get("PADRAO", None)

    # Separa dimensoes nativas (suportadas) das que precisam ser explodidas
    dims = [e for e in model.entities.values()
            if e.kind == "dimension"
            and getattr(e, "dim_kind", "") in
            ("aligned", "horizontal", "vertical", "radius", "diameter")]
    exploded = [e for e in model.entities.values()
                if e.kind == "dimension" and e not in dims]

    w = _W()
    layers = getattr(model, "layers", {})
    names = ["0"] + [n for n in layers if n != "0"]
    blocks = getattr(model, "blocks", {})

    w.p(0, "SECTION"); w.p(2, "HEADER")
    w.p(9, "$ACADVER"); w.p(1, "AC1015")
    w.p(9, "$INSUNITS"); w.p(70, 6)
    w.p(9, "$DIMSCALE"); w.p(40, "1.0")
    w.p(9, "$DIMSTYLE"); w.p(2, style_name)
    w.p(9, "$HANDSEED"); w.p(5, "FFFF")
    w.p(0, "ENDSEC")

    w.p(0, "SECTION"); w.p(2, "TABLES")
    w.p(0, "TABLE"); w.p(2, "LTYPE"); w.p(5, w.handle())
    w.p(100, "AcDbSymbolTable"); w.p(70, 1)
    w.p(0, "LTYPE"); w.p(5, w.handle()); w.p(100, "AcDbSymbolTableRecord")
    w.p(100, "AcDbLinetypeTableRecord"); w.p(2, "CONTINUOUS"); w.p(70, 0)
    w.p(3, "Solid line"); w.p(72, 65); w.p(73, 0); w.p(40, "0.0")
    w.p(0, "ENDTAB")

    w.p(0, "TABLE"); w.p(2, "LAYER"); w.p(5, w.handle())
    w.p(100, "AcDbSymbolTable"); w.p(70, len(names))
    for n in names:
        lay = layers.get(n)
        w.p(0, "LAYER"); w.p(5, w.handle())
        w.p(100, "AcDbSymbolTableRecord"); w.p(100, "AcDbLayerTableRecord")
        w.p(2, n); w.p(70, 0); w.p(62, 7); w.p(6, "CONTINUOUS"); w.p(390, "F")
        if lay is not None and hasattr(lay, "visible") and not lay.visible:
            w.p(62, -7)
    w.p(0, "ENDTAB")

    w.p(0, "TABLE"); w.p(2, "STYLE"); w.p(5, w.handle())
    w.p(100, "AcDbSymbolTable"); w.p(70, 1)
    w.p(0, "STYLE"); w.p(5, w.handle()); w.p(100, "AcDbSymbolTableRecord")
    w.p(100, "AcDbTextStyleTableRecord"); w.p(2, "STANDARD"); w.p(70, 0)
    w.p(40, "0.0"); w.p(41, "1.0"); w.p(50, "0.0"); w.p(71, 0); w.p(42, "2.5")
    w.p(3, "txt"); w.p(4, "")
    w.p(0, "ENDTAB")

    # DIMSTYLE table
    w.p(0, "TABLE"); w.p(2, "APPID"); w.p(5, w.handle())
    w.p(100, "AcDbSymbolTable"); w.p(70, 2)
    for _an in ("ACAD", "VITACAD_COGO"):
        w.p(0, "APPID"); w.p(5, w.handle()); w.p(100, "AcDbSymbolTableRecord")
        w.p(100, "AcDbRegAppTableRecord"); w.p(2, _an); w.p(70, 0)
    w.p(0, "ENDTAB")
    w.p(0, "TABLE"); w.p(2, "DIMSTYLE"); w.p(5, w.handle())
    w.p(100, "AcDbSymbolTable"); w.p(70, 1)
    w.p(100, "AcDbDimStyleTable"); w.p(71, 1)
    # Passa terminadores do estilo de cota se disponivel
    style_args = dict(style_kw or {})
    if dimstyle is not None:
        for k in ("arrow_first", "arrow_second", "arrow_leader",
                  "arrow_angular", "arrow_continue", "arrow_baseline", "arrow_ordinate"):
            v = getattr(dimstyle, k, None)
            if v is not None:
                style_args[k] = v
    _dimstyle(w, style_name, **style_args)
    w.p(0, "ENDTAB")

    br_ms = w.handle()
    br_ps = w.handle()
    block_handles = {}
    dim_blocks = {}  # eid -> (blkname, handle)

    w.p(0, "TABLE"); w.p(2, "BLOCK_RECORD"); w.p(5, w.handle())
    w.p(100, "AcDbSymbolTable"); w.p(70, 2 + len(blocks) + len(dims))
    w.p(0, "BLOCK_RECORD"); w.p(5, br_ms); w.p(100, "AcDbSymbolTableRecord")
    w.p(100, "AcDbBlockTableRecord"); w.p(2, "*Model_Space")
    w.p(0, "BLOCK_RECORD"); w.p(5, br_ps); w.p(100, "AcDbSymbolTableRecord")
    w.p(100, "AcDbBlockTableRecord"); w.p(2, "*Paper_Space")
    for bn in blocks:
        bh = w.handle()
        block_handles[bn] = bh
        w.p(0, "BLOCK_RECORD"); w.p(5, bh); w.p(100, "AcDbSymbolTableRecord")
        w.p(100, "AcDbBlockTableRecord"); w.p(2, bn)
    for i, e in enumerate(dims, start=1):
        nm = "*D" + str(i)
        dim_blocks[e.id] = (nm, w.handle())
        w.p(0, "BLOCK_RECORD"); w.p(5, dim_blocks[e.id][1])
        w.p(100, "AcDbSymbolTableRecord"); w.p(100, "AcDbBlockTableRecord")
        w.p(2, nm); w.p(70, 1)
    w.p(0, "ENDTAB")

    # Calcula centro do desenho para VPORT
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
                # Para blocos, usa o ponto de inserção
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
    # VPORT table (required by AutoCAD)
    w.p(0, "TABLE"); w.p(2, "VPORT"); w.p(5, w.handle())
    w.p(100, "AcDbSymbolTable"); w.p(70, 1)
    w.p(0, "VPORT"); w.p(5, w.handle())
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
    # Other required fields
    w.p(14, "0.0"); w.p(24, "0.0")
    w.p(15, "0.0"); w.p(25, "0.0")
    w.p(16, "0.0"); w.p(26, "0.0")
    w.p(17, "0.0"); w.p(27, "0.0")
    w.p(43, "0.0"); w.p(44, "0.0"); w.p(45, "0.0")
    w.p(46, "0.0"); w.p(47, "0.0"); w.p(48, "0.0")
    w.p(50, "0.0"); w.p(51, "0.0")
    w.p(71, "0"); w.p(72, "100"); w.p(73, "1"); w.p(74, "3")
    w.p(75, "0"); w.p(76, "0"); w.p(77, "0"); w.p(77, "0")
    w.p(90, "0.0"); w.p(281, "0.0"); w.p(65, "0.0"); w.p(141, "0.0")
    w.p(142, "0.0"); w.p(143, "0.0"); w.p(144, "0.0"); w.p(145, "0.0")
    w.p(146, "0.0"); w.p(150, "0.0"); w.p(151, "0.0"); w.p(160, "0.0")
    w.p(161, "0.0"); w.p(170, "0.0"); w.p(171, "0.0")
    w.p(0, "ENDTAB")

    # VIEW table (required by AutoCAD)
    w.p(0, "TABLE"); w.p(2, "VIEW"); w.p(5, w.handle())
    w.p(100, "AcDbSymbolTable"); w.p(70, 0)
    w.p(0, "ENDTAB")

    # UCS table (required by AutoCAD)
    w.p(0, "TABLE"); w.p(2, "UCS"); w.p(5, w.handle())
    w.p(100, "AcDbSymbolTable"); w.p(70, 0)
    w.p(0, "ENDTAB")

    w.p(0, "ENDSEC")

    w.p(0, "SECTION"); w.p(2, "BLOCKS")
    for tag, owner in (("*Model_Space", br_ms), ("*Paper_Space", br_ps)):
        w.p(0, "BLOCK"); w.p(5, w.handle()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, "0"); w.p(100, "AcDbBlockBegin")
        w.p(2, tag); w.p(70, 0); _pt(w, 10, 0.0, 0.0); w.p(3, tag); w.p(1, "")
        w.p(0, "ENDBLK"); w.p(5, w.handle()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, "0"); w.p(100, "AcDbBlockEnd")
    for bn, bd in blocks.items():
        owner = block_handles[bn]
        w.p(0, "BLOCK"); w.p(5, w.handle()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, "0"); w.p(100, "AcDbBlockBegin")
        w.p(2, bn); w.p(70, 0)
        _pt(w, 10, bd.base_point[0], bd.base_point[1])
        w.p(3, bn); w.p(1, "")
        for t in bd.entities:
            _entity(w, t, owner, blocks, block_handles)
        w.p(0, "ENDBLK"); w.p(5, w.handle()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, "0"); w.p(100, "AcDbBlockEnd")
    # Blocos de cotas (anonimos *D<n>)
    for e in dims:
        nm, owner = dim_blocks[e.id]
        w.p(0, "BLOCK"); w.p(5, w.handle()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbBlockBegin")
        w.p(2, nm); w.p(70, 1); _pt(w, 10, 0.0, 0.0); w.p(3, nm); w.p(1, "")
        _geom_in_block(w, e, owner)
        w.p(0, "ENDBLK"); w.p(5, w.handle()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbBlockEnd")
    w.p(0, "ENDSEC")

    w.p(0, "SECTION"); w.p(2, "ENTITIES")
    for e in model.entities.values():
        if hasattr(model, "is_visible") and not model.is_visible(e):
            continue
        if e.id in dim_blocks:
            # Cota nativa - escreve entidade DIMENSION
            nm, _ = dim_blocks[e.id]
            _dimension(w, e, br_ms, nm, style_name)
        elif e.kind == "dimension":
            # Cota nao suportada nativamente - explode
            for pr in dim_mod.primitives(e):
                if pr.kind == "line":
                    w.p(0, "LINE"); w.p(5, w.handle()); w.p(330, br_ms)
                    w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbLine")
                    _pt(w, 10, pr.points[0][0], pr.points[0][1])
                    _pt(w, 11, pr.points[1][0], pr.points[1][1])
                elif pr.kind == "poly":
                    w.p(0, "LWPOLYLINE"); w.p(5, w.handle()); w.p(330, br_ms)
                    w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbPolyline")
                    w.p(90, len(pr.points)); w.p(70, 1); w.p(43, "0.0")
                    for x, y in pr.points:
                        w.p(10, _f(x)); w.p(20, _f(y))
                elif pr.kind == "text":
                    w.p(0, "TEXT"); w.p(5, w.handle()); w.p(330, br_ms)
                    w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbText")
                    _pt(w, 10, pr.points[0][0], pr.points[0][1])
                    w.p(40, _f(pr.height)); w.p(1, pr.text); w.p(50, _f(pr.rotation))
                    w.p(7, "STANDARD"); w.p(100, "AcDbText")
        else:
            _entity(w, e, br_ms, blocks, block_handles)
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


def _entity(w, e, owner, blocks, block_handles):
    k = e.kind
    if k == "insert" and e.block_name in block_handles:
        w.p(0, "INSERT"); w.p(5, w.handle()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, e.layer)
        w.p(100, "AcDbBlockReference"); w.p(2, e.block_name)
        _pt(w, 10, e.points[0][0], e.points[0][1])
        s = getattr(e, "scale", 1.0) or 1.0
        w.p(41, _f(s)); w.p(42, _f(s)); w.p(43, _f(s))
        w.p(50, _f(getattr(e, "rotation", 0.0)))
        return
    if k == "line":
        (x1, y1), (x2, y2) = e.points[0], e.points[1]
        w.p(0, "LINE"); w.p(5, w.handle()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbLine")
        _pt(w, 10, x1, y1); _pt(w, 11, x2, y2)
        return
    if k == "circle":
        (cx, cy), r = e.points[0], e.radius
        w.p(0, "CIRCLE"); w.p(5, w.handle()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbCircle")
        _pt(w, 10, cx, cy); w.p(40, _f(r))
        return
    if k == "arc":
        data = geom.arc_data(*e.points)
        if data is None:
            return
        (cx, cy), r, a1, span = data
        a0, aend = (a1, a1 + span) if span >= 0 else (a1 + span, a1)
        w.p(0, "ARC"); w.p(5, w.handle()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbCircle")
        _pt(w, 10, cx, cy); w.p(40, _f(r)); w.p(100, "AcDbArc")
        w.p(50, _f(a0 % 360.0)); w.p(51, _f(aend % 360.0))
        return
    if k in ("polyline", "hatch"):
        pts = list(e.points)
        closed = bool(getattr(e, "closed", False)) or k == "hatch"
        w.p(0, "LWPOLYLINE"); w.p(5, w.handle()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbPolyline")
        w.p(90, len(pts)); w.p(70, 1 if closed else 0); w.p(43, "0.0")
        for x, y in pts:
            w.p(10, _f(x)); w.p(20, _f(y))
        if k == "hatch":
            _hatch(w, e, owner)
        return
    if k == "text":
        w.p(0, "TEXT"); w.p(5, w.handle()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbText")
        _pt(w, 10, e.points[0][0], e.points[0][1])
        w.p(40, _f(e.height)); w.p(1, e.text); w.p(50, _f(e.rotation))
        w.p(7, "STANDARD"); w.p(100, "AcDbText")
        return
    if k == "dimension":
        for pr in dim_mod.primitives(e):
            if pr.kind == "line":
                w.p(0, "LINE"); w.p(5, w.handle()); w.p(330, owner)
                w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbLine")
                _pt(w, 10, pr.points[0][0], pr.points[0][1])
                _pt(w, 11, pr.points[1][0], pr.points[1][1])
            elif pr.kind == "poly":
                w.p(0, "LWPOLYLINE"); w.p(5, w.handle()); w.p(330, owner)
                w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbPolyline")
                w.p(90, len(pr.points)); w.p(70, 1); w.p(43, "0.0")
                for x, y in pr.points:
                    w.p(10, _f(x)); w.p(20, _f(y))
            elif pr.kind == "text":
                w.p(0, "TEXT"); w.p(5, w.handle()); w.p(330, owner)
                w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbText")
                _pt(w, 10, pr.points[0][0], pr.points[0][1])
                w.p(40, _f(pr.height)); w.p(1, pr.text); w.p(50, _f(pr.rotation))
                w.p(7, "STANDARD"); w.p(100, "AcDbText")
        return
    if k == "point":
        x, y = e.points[0][0], e.points[0][1]
        cp = getattr(e, "cp", None) or {}
        z = float(cp.get("z") or 0.0)
        w.p(0, "POINT"); w.p(5, w.handle()); w.p(330, owner)
        w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbPoint")
        _pt(w, 10, x, y, z)
        # XDATA com atributos do CogoPoint (mesmo padrão de cogo.dxf_records)
        _xdata_cogopoint(w, e, cp)
        return


def _hatch(w, e, owner):
    solid = getattr(e, "pattern", "LINES") == "SOLID"
    w.p(0, "HATCH"); w.p(5, w.handle()); w.p(330, owner)
    w.p(100, "AcDbEntity"); w.p(8, e.layer); w.p(100, "AcDbHatch")
    _pt(w, 10, 0.0, 0.0)
    w.p(210, "0.0"); w.p(220, "0.0"); w.p(230, "1.0")
    w.p(2, "SOLID" if solid else "ANSI31")
    w.p(70, 1 if solid else 0); w.p(71, 0); w.p(91, 1)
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
    if solid:
        # HATCH solido (edge-based 92=1): NENHUM 47 antes do 98
        # (regra AutoCAD: 75,76,98 abre; com 47 antes do 98 -> "expected group code 98")
        pass
    else:
        # HATCH por padrao
        angle = getattr(e, "hatch_angle", 45.0)
        scale = max(0.1, getattr(e, "hatch_spacing", 5.0))
        import math
        a = math.radians(angle)
        w.p(52, _f(angle))
        w.p(41, _f(scale))
        w.p(77, 0); w.p(78, 1)
        w.p(53, _f(angle))
        w.p(43, "0.0"); w.p(44, "0.0")
        w.p(45, _f(-scale * math.sin(a)))
        w.p(46, _f(scale * math.cos(a)))
        w.p(79, 0)
        # HATCH padrao (edge-based 92=1): NENHUM 47 antes do 98
    # Semente
    cx = sum(p[0] for p in e.points) / len(e.points)
    cy = sum(p[1] for p in e.points) / len(e.points)
    w.p(98, 1); w.p(10, _f(cx)); w.p(20, _f(cy))


def save(path, model):
    with open(path, "wb") as fh:
        fh.write(dumps(model).encode("utf-8"))
    return len(model.entities)


def _apply_dimstyle_terminators(model, name, terminators):
    """Aplica terminadores lidos do DXF ao estilo de cota do modelo."""
    if not hasattr(model, "dimstyles"):
        return
    from model.dimstyle import DimStyle
    from model.dimstyle_ext import StyleBookEx
    if isinstance(model.dimstyles, StyleBookEx):
        st = model.dimstyles.styles.get(name)
        if st is None:
            # Cria o estilo se nao existir
            st = DimStyle(name=name)
            model.dimstyles.styles[name] = st
        # Mapeia valores de bloco DXF para nomes de terminadores VitaCAD
        # Padroes AutoCAD: CLOSED, DOT, ARCHTICK, OBLIQUE, etc.
        # Se vier como handle, ignoramos (muito complexo resolver)
        # Se vier como nome de bloco padrao, usamos direto.
        dxf_to_vita = {
            "CLOSED": "closed",
            "DOT": "dot",
            "ARCHTICK": "archtick",
            "OBLIQUE": "oblique",
            "BOX": "box",
            "DATUM": "datum",
            "INTEGRAL": "integral",
            "NONE": "none",
            "_CLOSED": "closed",
            "_DOT": "dot",
            "_ARCHTICK": "archtick",
            "_OBLIQUE": "oblique",
            "_BOX": "box",
            "_DATUM": "datum",
            "_INTEGRAL": "integral",
            "_NONE": "none",
        }
        for k, val in terminators.items():
            if k in ("arrow_first", "arrow_second", "arrow_leader",
                     "arrow_angular", "arrow_continue", "arrow_baseline", "arrow_ordinate"):
                mapped = dxf_to_vita.get(val.upper(), val.lower())
                setattr(st, k, mapped)


def _pairs(text):
    lines = text.splitlines()
    for i in range(0, len(lines) - 1, 2):
        try:
            code = int(lines[i].strip())
        except ValueError:
            continue
        yield code, lines[i + 1].strip()


def loads(text, model):
    """Le R2000: LWPOLYLINE, LINE, CIRCLE, ARC, TEXT, INSERT, HATCH (contorno)."""
    pairs = list(_pairs(text))
    stats = {"imported": 0, "skipped": 0, "blocks": 0}
    i = 0
    section = ""
    cur_block = None
    # Para parsing de DIMSTYLE
    dimstyle_table = False
    dimstyle_name = ""
    dimstyle_terminators = {}
    while i < len(pairs):
        c, v = pairs[i]
        if c == 0 and v == "SECTION" and i + 1 < len(pairs):
            section = pairs[i + 1][1]
            if section == "TABLES":
                dimstyle_table = False
            i += 2
            continue
        if c == 0 and v == "ENDSEC":
            section = ""
            cur_block = None
            dimstyle_table = False
            i += 1
            continue
        # Parse TABLES section: detecta DIMSTYLE table e processa registros
        if section == "TABLES":
            if c == 0 and v == "TABLE" and i + 1 < len(pairs):
                # Proximo par deve ser (2, "DIMSTYLE")
                next_c, next_v = pairs[i + 1]
                if next_c == 2 and next_v == "DIMSTYLE":
                    dimstyle_table = True
                    # print(f"DEBUG: Found DIMSTYLE table at i={i}")
                else:
                    dimstyle_table = False
                i += 1
                continue
            # Processa registros DIMSTYLE dentro da tabela
            if dimstyle_table:
                # print(f"DEBUG TABLES: i={i}, c={c}, v={v}, dimstyle_name={dimstyle_name}")
                if c == 0 and v == "DIMSTYLE":
                    # Novo registro DIMSTYLE - salva o anterior se houver
                    if dimstyle_name:
                        _apply_dimstyle_terminators(model, dimstyle_name, dimstyle_terminators)
                    # Inicia novo
                    dimstyle_name = ""
                    dimstyle_terminators = {}
                    i += 1
                    continue
                if dimstyle_name == "" and c == 2:
                    # Nome do estilo (group 2)
                    dimstyle_name = v
                    i += 1
                    continue
            # Terminadores padrao DXF (grupos 170-176)
            if c in (170, 171, 172, 173, 174, 175, 176):
                # Mapeia grupo para nome do terminador
                term_map = {
                    170: "arrow_first",
                    171: "arrow_second",
                    172: "arrow_leader",
                    173: "arrow_angular",
                    174: "arrow_continue",
                    175: "arrow_baseline",
                    176: "arrow_ordinate",
                }
                # Valor pode ser handle (string) ou nome de bloco
                # Em R2000, costuma ser nome de bloco padrao (CLOSED, DOT, etc.)
                # ou handle. Para simplificar, guardamos como string.
                # Se for handle numerico, tentamos converter para nome padrao.
                val = v.strip()
                if val:
                    dimstyle_terminators[term_map[c]] = val
                i += 1
                continue
            # XDATA com terminadores (VitaCAD: APPID VITACAD_COGO + 1000=arrow_xxx=valor)
            if c == 1001 and v == "VITACAD_COGO":
                # Proximo deve ser 1000 com valor "arrow_xxx=valor"
                if i + 1 < len(pairs):
                    nc, nv = pairs[i + 1]
                    if nc == 1000 and "=" in nv:
                        k, val = nv.split("=", 1)
                        if k in ("arrow_first", "arrow_second", "arrow_leader",
                                 "arrow_angular", "arrow_continue", "arrow_baseline", "arrow_ordinate"):
                            dimstyle_terminators[k] = val
                i += 2
                continue
            # Fim do registro DIMSTYLE
            if c == 0 and v == "ENDTAB":
                if dimstyle_name:
                    _apply_dimstyle_terminators(model, dimstyle_name, dimstyle_terminators)
                dimstyle_table = False
                dimstyle_name = ""
                dimstyle_terminators = {}
                i += 1
                continue
            i += 1
            continue

        if c == 0 and v == "SECTION" and i + 1 < len(pairs):
            section = pairs[i + 1][1]
            i += 2
            continue
        if c == 0 and v == "ENDSEC":
            section = ""
            cur_block = None
            dimstyle_table = False
            i += 1
            continue
        if c == 0 and section == "BLOCKS" and v == "BLOCK":
            j = i + 1
            nm = ""
            base = (0.0, 0.0)
            bx = by = None
            while j < len(pairs) and pairs[j][0] != 0:
                cc, vv = pairs[j]
                if cc == 2:
                    nm = vv
                elif cc == 10:
                    bx = float(vv)
                elif cc == 20:
                    by = float(vv)
                j += 1
            if nm and not nm.startswith("*"):
                from model.cad_model_ext import BlockDef
                if hasattr(model, "blocks"):
                    model.blocks[nm] = BlockDef(nm, (bx or 0.0, by or 0.0), [])
                    cur_block = nm
                    stats["blocks"] += 1
            else:
                cur_block = None
            i = j
            continue
        if c == 0 and v == "ENDBLK":
            cur_block = None
            i += 1
            continue
        if c == 0 and section in ("ENTITIES", "BLOCKS"):
            kind = v
            j = i + 1
            d = {}
            verts = []
            while j < len(pairs) and pairs[j][0] != 0:
                cc, vv = pairs[j]
                if cc in (10, 20) and kind in ("LWPOLYLINE", "HATCH"):
                    verts.append((cc, vv))
                elif cc not in d:
                    d[cc] = vv
                j += 1
            layer = d.get(8, "0") or "0"
            if layer not in model.layers:
                if hasattr(model, "add_layer"):
                    model.add_layer(layer)
                else:
                    model.layers.append(layer)
            prev = model.current_layer
            model.current_layer = layer
            made = None
            def ff(code, default=0.0):
                try:
                    return float(d.get(code, default))
                except (TypeError, ValueError):
                    return default
            if kind == "LINE":
                made = model.line((ff(10), ff(20)), (ff(11), ff(21)))
            elif kind == "CIRCLE":
                made = model.circle((ff(10), ff(20)), ff(40))
            elif kind == "ARC":
                cx, cy, r = ff(10), ff(20), ff(40)
                a0, a1 = ff(50), ff(51)
                sw = (a1 - a0) % 360.0
                if r > 0 and sw > 1e-9:
                    def pol(a):
                        return (cx + r * math.cos(math.radians(a)),
                                cy + r * math.sin(math.radians(a)))
                    made = model.arc(pol(a0), pol(a0 + sw / 2), pol(a0 + sw))
            elif kind == "TEXT":
                made = model.text((ff(10), ff(20)), d.get(1, ""), ff(40, 2.5), ff(50))
            elif kind in ("LWPOLYLINE", "HATCH"):
                xs, ys, pts = [], [], []
                for cc, vv in verts:
                    if cc == 10:
                        if xs and ys:
                            pts.append((xs.pop(0), ys.pop(0)))
                        xs.append(float(vv))
                    else:
                        ys.append(float(vv))
                if xs and ys:
                    pts.append((xs[0], ys[0]))
                if len(pts) >= 2:
                    closed = bool(int(ff(70)) & 1)
                    if kind == "HATCH":
                        made = model.hatch(pts, "SOLID" if int(ff(70)) == 1 else "LINES")
                    else:
                        made = model.polyline(pts, closed=closed)
            elif kind == "INSERT" and hasattr(model, "insert"):
                nm = d.get(2, "")
                if nm in getattr(model, "blocks", {}):
                    made = model.insert(nm, (ff(10), ff(20)), ff(41, 1.0) or 1.0, ff(50))
            if made is None:
                stats["skipped"] += 1
            else:
                stats["imported"] += 1
                if cur_block and hasattr(model, "blocks"):
                    ent = model.entities.pop(made)
                    ent.points = [(p[0] - model.blocks[cur_block].base_point[0],
                                   p[1] - model.blocks[cur_block].base_point[1])
                                  for p in ent.points]
                    model.blocks[cur_block].entities.append(ent)
            model.current_layer = prev
            i = j
            continue
        i += 1
    return stats


def load(path, model):
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        return loads(fh.read(), model)
