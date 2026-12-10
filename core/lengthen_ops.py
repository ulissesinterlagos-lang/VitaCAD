"""VitaCAD - LENGTHEN operation (operações puras, sem Qt)."""
from __future__ import annotations

import math
from model import geom


def lengthen_line(line_pts, mode, value, pick_pt):
    """
    Alongar/encurtar uma linha.
    
    Args:
        line_pts: [(x1, y1), (x2, y2)]
        mode: "delta" (incremento), "percent" (%), "total" (comprimento total), "dynamic" (ponto)
        value: valor numérico (delta, %, ou comprimento total)
        pick_pt: ponto de seleção (define qual extremidade alterar)
        
    Returns:
        novos pontos da linha [(x1, y1), (x2, y2)]
    """
    p1, p2 = line_pts
    length = geom.seg_distance(p1, p1, p2)
    if length < 1e-12:
        return line_pts
    
    # Qual extremidade está mais próxima do pick?
    d1 = math.hypot(pick_pt[0] - p1[0], pick_pt[1] - p1[1])
    d2 = math.hypot(pick_pt[0] - p2[0], pick_pt[1] - p2[1])
    
    if d1 < d2:
        # Altera p2 (mantém p1 fixo)
        fixed, moving = p1, p2
    else:
        # Altera p1 (mantém p2 fixo)
        fixed, moving = p2, p1
    
    # Vetor unitário do fixo para o móvel
    dx = moving[0] - fixed[0]
    dy = moving[1] - fixed[1]
    curr_len = math.hypot(dx, dy)
    
    if curr_len < 1e-12:
        return line_pts
    
    ux, uy = dx / curr_len, dy / curr_len
    
    if mode == "delta":
        new_len = curr_len + value
    elif mode == "percent":
        new_len = curr_len * (1.0 + value / 100.0)
    elif mode == "total":
        new_len = value
    elif mode == "dynamic":
        # Valor é o novo ponto - calcula distância do fixo
        new_len = math.hypot(value[0] - fixed[0], value[1] - fixed[1])
    else:
        return line_pts
    
    if new_len < 1e-12:
        new_len = 1e-12
    
    new_moving = (fixed[0] + ux * new_len, fixed[1] + uy * new_len)
    
    if d1 < d2:
        return [p1, new_moving]
    else:
        return [new_moving, p2]


def lengthen_arc(arc_pts, mode, value, pick_pt):
    """
    Alongar/encurtar um arco (altera o ângulo de span).
    """
    data = geom.arc_data(*arc_pts)
    if data is None:
        return arc_pts
    
    (cx, cy), r, a1, span = data
    a1_rad = math.radians(a1)
    
    # Ponto de interseção do pick com o arco
    pick_ang = math.atan2(pick_pt[1] - cy, pick_pt[0] - cx)
    
    # Qual extremidade (início ou fim) está mais próxima do pick?
    # Normaliza ângulos
    a_end = a1 + span
    a_end_rad = math.radians(a_end)
    
    # Diferença angular do pick para cada extremidade
    d1 = abs((pick_ang - a1_rad + math.pi) % (2 * math.pi) - math.pi)
    d2 = abs((pick_ang - a_end_rad + math.pi) % (2 * math.pi) - math.pi)
    
    if d1 < d2:
        # Altera início (a1)
        fixed_ang = a_end_rad
        if mode == "delta":
            new_span = span + value
        elif mode == "percent":
            new_span = span * (1.0 + value / 100.0)
        elif mode == "total":
            new_span = value
        elif mode == "dynamic":
            # Valor é novo ponto - calcula span até ele
            val_ang = math.atan2(value[1] - cy, value[0] - cx)
            new_span = (val_ang - a_end_rad) % (2 * math.pi)
            if new_span < 0:
                new_span += 2 * math.pi
        else:
            return arc_pts
        
        # Mantém mesmo raio e centro, altera a1
        new_a1_rad = fixed_ang - new_span
        new_a1 = math.degrees(new_a1_rad)
        
        # Reconstrói arco
        p1 = (cx + r * math.cos(new_a1_rad), cy + r * math.sin(new_a1_rad))
        p3 = arc_pts[2]  # ponto final fixo
        # Ponto médio
        mid_ang = new_a1_rad + new_span / 2.0
        p2 = (cx + r * math.cos(mid_ang), cy + r * math.sin(mid_ang))
        return [p1, p2, p3]
    else:
        # Altera fim (span)
        fixed_ang = a1_rad
        if mode == "delta":
            new_span = span + value
        elif mode == "percent":
            new_span = span * (1.0 + value / 100.0)
        elif mode == "total":
            new_span = value
        elif mode == "dynamic":
            val_ang = math.atan2(value[1] - cy, value[0] - cx)
            new_span = (val_ang - fixed_ang) % (2 * math.pi)
        else:
            return arc_pts
        
        # Mantém mesmo a1
        p1 = arc_pts[0]
        # Novo ponto final
        new_end_rad = fixed_ang + new_span
        p3 = (cx + r * math.cos(new_end_rad), cy + r * math.sin(new_end_rad))
        # Ponto médio
        mid_ang = fixed_ang + new_span / 2.0
        p2 = (cx + r * math.cos(mid_ang), cy + r * math.sin(mid_ang))
        return [p1, p2, p3]


def lengthen_polyline(poly_pts, mode, value, pick_pt):
    """
    Alongar/encurtar uma polilinha (apenas última ou primeira extremidade).
    """
    # Para simplificar, alonga apenas o último segmento
    if len(poly_pts) < 2:
        return poly_pts
    
    # Qual extremidade está mais próxima do pick?
    d_first = math.hypot(pick_pt[0] - poly_pts[0][0], pick_pt[1] - poly_pts[0][1])
    d_last = math.hypot(pick_pt[0] - poly_pts[-1][0], pick_pt[1] - poly_pts[-1][1])
    
    if d_first < d_last:
        # Altera primeira extremidade
        # Estende/encurta o primeiro segmento
        seg = (poly_pts[0], poly_pts[1])
        new_seg = lengthen_line(seg, mode, value, pick_pt)
        return [new_seg[0]] + poly_pts[1:]
    else:
        # Altera última extremidade
        seg = (poly_pts[-2], poly_pts[-1])
        new_seg = lengthen_line(seg, mode, value, pick_pt)
        return poly_pts[:-1] + [new_seg[1]]