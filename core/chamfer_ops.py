"""VitaCAD - CHAMFER operation (operações puras, sem Qt)."""
from __future__ import annotations

import math
from model import geom


def chamfer_lines(line1_pts, pick1, line2_pts, pick2, dist1, dist2=None):
    """
    Cria chanfro entre duas linhas.
    
    Args:
        line1_pts: [(x1, y1), (x2, y2)] - primeira linha
        pick1: ponto de seleção na primeira linha
        line2_pts: [(x3, y3), (x4, y4)] - segunda linha
        pick2: ponto de seleção na segunda linha
        dist1: distância do chanfro na primeira linha
        dist2: distância do chanfro na segunda linha (None = igual a dist1)
        
    Returns:
        dict com novas linhas e linha de chanfro
    """
    if dist2 is None:
        dist2 = dist1
    
    # Caso especial: dist1=0 e dist2=0 -> junta no canto (igual a FILLET raio 0)
    if dist1 == 0 and dist2 == 0:
        inter = geom.line_intersect(line1_pts, line2_pts)
        if inter is None:
            return {"error": "paralelas"}
        # Estende/encurta ambas as linhas até a interseção
        corner = inter
        return {
            "line1": (line1_pts[0], corner) if math.hypot(pick1[0] - line1_pts[0][0], pick1[1] - line1_pts[0][1]) > math.hypot(pick1[0] - line1_pts[1][0], pick1[1] - line1_pts[1][1]) else (corner, line1_pts[1]),
            "line2": (line2_pts[0], corner) if math.hypot(pick2[0] - line2_pts[0][0], pick2[1] - line2_pts[0][1]) > math.hypot(pick2[0] - line2_pts[1][0], pick2[1] - line2_pts[1][1]) else (corner, line2_pts[1]),
            "chamfer": None,
            "dist1": 0,
            "dist2": 0
        }
    
    # Acha interseção das linhas
    inter = geom.line_intersect(line1_pts, line2_pts)
    if inter is None:
        return {"error": "paralelas"}
    
    ix, iy = inter
    
    # Para cada linha, encontra o ponto a 'dist' da interseção
    # no sentido do pick point
    def point_at_distance_from_intersection(line_pts, pick, dist, inter_pt):
        p1, p2 = line_pts
        ix, iy = inter_pt
        
        # Vetor da interseção para o pick point
        vx = pick[0] - ix
        vy = pick[1] - iy
        vlen = math.hypot(vx, vy)
        if vlen < 1e-12:
            # Pick muito perto da interseção
            # Usa direção da linha
            dx = p2[0] - p1[0]
            dy = p2[1] - p1[1]
            ln = math.hypot(dx, dy)
            if ln < 1e-12:
                return None
            vx, vy = dx / ln, dy / ln
        else:
            vx, vy = vx / vlen, vy / vlen
        
        # Ponto a 'dist' da interseção na direção do pick
        return (ix + vx * dist, iy + vy * dist)
    
    p1 = point_at_distance_from_intersection(line1_pts, pick1, dist1, inter)
    p2 = point_at_distance_from_intersection(line2_pts, pick2, dist2, inter)
    
    if p1 is None or p2 is None:
        return {"error": "degenerada"}
    
    # Verifica se os pontos estão nos segmentos (não extrapolados)
    def point_on_segment(pt, seg_pts):
        # Para segmento simples (2 pontos), usa geometria direta
        if len(seg_pts) == 2:
            a, b = seg_pts
            ax, ay = a
            bx, by = b
            px, py = pt
            dx, dy = bx - ax, by - ay
            l2 = dx * dx + dy * dy
            if l2 < 1e-18:
                return math.hypot(px - ax, py - ay) < 1e-9
            t = ((px - ax) * dx + (py - ay) * dy) / l2
            return -1e-9 <= t <= 1 + 1e-9
        # Para polilinha, usa nearest_param normalizado
        params = geom.polyline_params(seg_pts)
        total_len = params[-1]
        s = geom.nearest_param(seg_pts, params, pt)
        if total_len < 1e-12:
            return False
        t = s / total_len
        return -1e-9 <= t <= 1 + 1e-9
    
    if not point_on_segment(p1, line1_pts) or not point_on_segment(p2, line2_pts):
        return {"error": "grande"}
    
    # Novas linhas: de extremidade original até ponto de chanfro
    def trim_line(line_pts, pick, chamfer_pt):
        p1, p2 = line_pts
        # Qual extremidade está mais próxima do pick?
        d1 = math.hypot(pick[0] - p1[0], pick[1] - p1[1])
        d2 = math.hypot(pick[0] - p2[0], pick[1] - p2[1])
        
        if d1 < d2:
            # Pick mais próximo de p1 -> mantém de p1 até chamfer_pt
            return (p1, chamfer_pt)
        else:
            # Pick mais próximo de p2 -> mantém de p2 até chamfer_pt
            return (p2, chamfer_pt)
    
    new_line1 = trim_line(line1_pts, pick1, p1)
    new_line2 = trim_line(line2_pts, pick2, p2)
    
    return {
        "line1": new_line1,
        "line2": new_line2,
        "chamfer": (p1, p2),
        "dist1": dist1,
        "dist2": dist2
    }


def chamfer_line_polyline(line_pts, pick_line, poly_pts, pick_poly, dist1, dist2=None):
    """Chanfro entre linha e polilinha (usa o segmento da polilinha mais próximo)."""
    # Acha segmento da polilinha mais próximo do pick
    best_seg = None
    best_dist = float('inf')
    for i in range(len(poly_pts) - 1):
        seg = (poly_pts[i], poly_pts[i + 1])
        d = geom.seg_distance(pick_poly, seg[0], seg[1])
        if d < best_dist:
            best_dist = d
            best_seg = seg
    
    if best_seg is None:
        return {"error": "degenerada"}
    
    return chamfer_lines(line_pts, pick_line, best_seg, pick_poly, dist1, dist2)


def chamfer_polyline_polyline(poly1_pts, pick1, poly2_pts, pick2, dist1, dist2=None):
    """Chanfro entre duas polilinhas (usa segmentos mais próximos)."""
    best_seg1 = None
    best_seg2 = None
    best_dist = float('inf')
    
    for i in range(len(poly1_pts) - 1):
        seg1 = (poly1_pts[i], poly1_pts[i + 1])
        for j in range(len(poly2_pts) - 1):
            seg2 = (poly2_pts[j], poly2_pts[j + 1])
            # Distância entre segmentos (aproximada pelo pick)
            d = geom.seg_distance(pick1, seg1[0], seg1[1]) + geom.seg_distance(pick2, seg2[0], seg2[1])
            if d < best_dist:
                best_dist = d
                best_seg1 = seg1
                best_seg2 = seg2
    
    if best_seg1 is None or best_seg2 is None:
        return {"error": "degenerada"}
    
    return chamfer_lines(best_seg1, pick1, best_seg2, pick2, dist1, dist2)