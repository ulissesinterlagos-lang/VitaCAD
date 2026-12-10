"""VitaCAD - BREAK operation (operações puras, sem Qt)."""
from __future__ import annotations

import math
from model import geom


def break_line(line_pts, break_pts):
    """
    Quebra uma linha nas posições dos pontos de quebra.
    
    Args:
        line_pts: [(x1, y1), (x2, y2)] - pontos da linha original
        break_pts: lista de 1 ou 2 pontos [(bx1, by1), (bx2, by2)] - pontos de quebra
        
    Returns:
        lista de novas linhas [(p1, p2), (p3, p4), ...]
        Se 1 ponto: retorna 2 segmentos (divide a linha)
        Se 2 pontos distintos: retorna 2 segmentos (remove trecho do meio)
        Se 2 pontos iguais: retorna 2 segmentos (divide no ponto)
    """
    params = geom.polyline_params(line_pts)
    
    # Projeta pontos de quebra na linha para achar parâmetros
    break_params = []
    for bp in break_pts:
        s = geom.nearest_param(line_pts, params, bp)
        break_params.append(s)
    
    # Remove duplicatas e ordena
    break_params = sorted(set(round(p, 10) for p in break_params))
    
    if not break_params:
        return [line_pts]
    
    # Se dois pontos de quebra distintos -> remove trecho do meio (comportamento BREAK do AutoCAD)
    if len(break_params) == 2 and abs(break_params[1] - break_params[0]) > 1e-10:
        # Retorna apenas os dois segmentos externos
        start = params[0]
        mid1 = break_params[0]
        mid2 = break_params[1]
        end = params[-1]
        segments = []
        if mid1 - start > 1e-10:
            pt_start = geom.point_at(line_pts, params, start)
            pt_mid1 = geom.point_at(line_pts, params, mid1)
            segments.append((pt_start, pt_mid1))
        if end - mid2 > 1e-10:
            pt_mid2 = geom.point_at(line_pts, params, mid2)
            pt_end = geom.point_at(line_pts, params, end)
            segments.append((pt_mid2, pt_end))
        return segments
    
    # Caso geral (1 ponto ou 2 pontos iguais): divide em 2
    segments = []
    all_params = [params[0]] + break_params + [params[-1]]
    
    for i in range(len(all_params) - 1):
        start = all_params[i]
        end = all_params[i + 1]
        if end - start > 1e-10:
            pt_start = geom.point_at(line_pts, params, start)
            pt_end = geom.point_at(line_pts, params, end)
            segments.append((pt_start, pt_end))
    
    return segments


def break_arc(arc_pts, break_pts):
    """
    Quebra um arco (3 pontos: p1, p2, p3) nas posições dos pontos de quebra.
    Retorna lista de arcos (cada um com 3 pontos).
    """
    # Para arco, usa interpolação angular
    data = geom.arc_data(*arc_pts)
    if data is None:
        return [arc_pts]
    
    (cx, cy), r, a1, span = data
    a1_rad = math.radians(a1)
    a_end_rad = math.radians(a1 + span)
    
    # Converte pontos de quebra para ângulos
    break_angles = []
    for bp in break_pts:
        ang = math.atan2(bp[1] - cy, bp[0] - cx)
        # Normaliza para o intervalo do arco
        ang_norm = (ang - a1_rad) % (2 * math.pi)
        if ang_norm <= (span % (2 * math.pi)) + 1e-9:
            break_angles.append(ang)
    
    if not break_angles:
        return [arc_pts]
    
    break_angles = sorted(set(round(a, 10) for a in break_angles))
    
    # Cria segmentos de arco
    segments = []
    all_angles = [a1_rad] + break_angles + [a_end_rad]
    
    for i in range(len(all_angles) - 1):
        a_start = all_angles[i]
        a_end = all_angles[i + 1]
        if a_end - a_start > 1e-10:
            mid_ang = (a_start + a_end) / 2.0
            p1 = (cx + r * math.cos(a_start), cy + r * math.sin(a_start))
            p2 = (cx + r * math.cos(mid_ang), cy + r * math.sin(mid_ang))
            p3 = (cx + r * math.cos(a_end), cy + r * math.sin(a_end))
            segments.append((p1, p2, p3))
    
    return segments


def break_circle(circle_pts, radius, break_pts):
    """
    Quebra um círculo em arcos.
    circle_pts: [(cx, cy)]
    """
    cx, cy = circle_pts[0]
    
    break_angles = []
    for bp in break_pts:
        ang = math.atan2(bp[1] - cy, bp[0] - cx)
        break_angles.append(ang)
    
    if not break_angles:
        return [(circle_pts, radius)]
    
    break_angles = sorted(set(round(a, 10) for a in break_angles))
    
    segments = []
    all_angles = break_angles + [break_angles[0] + 2 * math.pi]
    
    for i in range(len(break_angles)):
        a_start = all_angles[i]
        a_end = all_angles[i + 1]
        if a_end - a_start > 1e-10:
            mid_ang = (a_start + a_end) / 2.0
            p1 = (cx + radius * math.cos(a_start), cy + radius * math.sin(a_start))
            p2 = (cx + radius * math.cos(mid_ang), cy + radius * math.sin(mid_ang))
            p3 = (cx + radius * math.cos(a_end), cy + radius * math.sin(a_end))
            segments.append((p1, p2, p3))
    
    return segments


def break_polyline(poly_pts, break_pts, closed):
    """
    Quebra uma polilinha nas posições dos pontos de quebra.
    Retorna lista de polilinhas.
    """
    if not poly_pts or len(poly_pts) < 2:
        return [poly_pts]
    
    params = geom.polyline_params(poly_pts)
    
    # Projeta pontos de quebra na polilinha
    break_params = []
    for bp in break_pts:
        s = geom.nearest_param(poly_pts, params, bp)
        break_params.append(s)
    
    break_params = sorted(set(round(p, 10) for p in break_params))
    
    if not break_params:
        return [poly_pts]
    
    # Para polilinha fechada, precisa tratar o wrap-around
    segments = []
    all_params = [params[0]] + break_params + [params[-1]]
    
    for i in range(len(all_params) - 1):
        start = all_params[i]
        end = all_params[i + 1]
        if end - start > 1e-10:
            pts = []
            # Adiciona pontos originais que caem no intervalo
            for j, p in enumerate(params):
                if start <= p <= end + 1e-9:
                    pts.append(poly_pts[j])
            # Garante que tem os pontos de quebra
            if pts[0] != geom.point_at(poly_pts, params, start):
                pts.insert(0, geom.point_at(poly_pts, params, start))
            if pts[-1] != geom.point_at(poly_pts, params, end):
                pts.append(geom.point_at(poly_pts, params, end))
            if len(pts) >= 2:
                segments.append(pts)
    
    return segments


def break_entity(entity, break_pts):
    """
    Função principal para quebrar uma entidade.
    
    Args:
        entity: entidade do modelo (line, arc, circle, polyline)
        break_pts: lista de 1 ou 2 pontos [(x1, y1), (x2, y2)]
        
    Returns:
        lista de novas entidades (cada uma é dict com kind, points, radius, closed, layer, etc.)
    """
    if len(break_pts) == 0:
        return []
    
    kind = entity.kind
    
    if kind == "line":
        segments = break_line(entity.points, break_pts)
        return [{"kind": "line", "points": seg, "layer": entity.layer} for seg in segments]
    
    elif kind == "arc":
        segments = break_arc(entity.points, break_pts)
        return [{"kind": "arc", "points": seg, "layer": entity.layer} for seg in segments]
    
    elif kind == "circle":
        radius = entity.radius
        segments = break_circle(entity.points, radius, break_pts)
        return [{"kind": "arc", "points": seg[0], "layer": entity.layer} for seg in segments]
    
    elif kind == "polyline":
        closed = entity.closed
        segments = break_polyline(entity.points, break_pts, closed)
        return [{"kind": "polyline", "points": seg, "closed": closed, "layer": entity.layer} for seg in segments]
    
    return []