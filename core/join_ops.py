"""VitaCAD - JOIN operation (operações puras, sem Qt)."""
from __future__ import annotations

import math
from model import geom


def join_collinear_lines(lines, tol=1e-9):
    """
    Junta linhas colineares que se tocam ou se sobrepõem.
    
    Args:
        lines: lista de [(x1, y1), (x2, y2)] - linhas
        tol: tolerância para colinearidade e toque
        
    Returns:
        lista de linhas unidas [(p1, p2), ...]
    """
    if len(lines) < 2:
        return lines
    
    # Agrupa por direção (colinearidade)
    groups = []
    used = [False] * len(lines)
    
    for i, line in enumerate(lines):
        if used[i]:
            continue
        p1, p2 = line
        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]
        length = math.hypot(dx, dy)
        if length < 1e-12:
            used[i] = True
            continue
        ux, uy = dx / length, dy / length
        
        group = [line]
        used[i] = True
        
        for j, other in enumerate(lines):
            if used[j] or i == j:
                continue
            op1, op2 = other
            odx = op2[0] - op1[0]
            ody = op2[1] - op1[1]
            olen = math.hypot(odx, ody)
            if olen < 1e-12:
                used[j] = True
                continue
            oux, ouy = odx / olen, ody / olen
            
            # Verifica colinearidade (produto vetorial ~ 0)
            cross = ux * ouy - uy * oux
            if abs(cross) > tol:
                continue
            
            # Verifica se estão na mesma linha infinita (produto escalar do vetor entre pontos com normal ~ 0)
            # Normal: (-uy, ux)
            vx = op1[0] - p1[0]
            vy = op1[1] - p1[1]
            dot_normal = vx * (-uy) + vy * ux
            if abs(dot_normal) > tol:
                continue
            
            group.append(other)
            used[j] = True
        
        if group:
            groups.append(group)
    
    # Para cada grupo, ordena por projeção na direção e une
    result = []
    for group in groups:
        if not group:
            continue
        
        # Pega direção do grupo
        p1, p2 = group[0]
        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]
        length = math.hypot(dx, dy)
        if length < 1e-12:
            continue
        ux, uy = dx / length, dy / length
        
        # Projeta todos os pontos na direção
        projections = []
        for line in group:
            for pt in line:
                proj = (pt[0] - p1[0]) * ux + (pt[1] - p1[1]) * uy
                projections.append((proj, pt))
        
        projections.sort(key=lambda x: x[0])
        
        # Junta segmentos que se tocam ou sobrepõem
        merged = []
        if projections:
            curr_start = projections[0][1]
            curr_end = projections[0][1]
            for _, pt in projections[1:]:
                # Verifica se pt estende curr_end
                dist = math.hypot(pt[0] - curr_end[0], pt[1] - curr_end[1])
                if dist < tol:
                    curr_end = pt
                else:
                    # Gap - finaliza segmento atual
                    if math.hypot(curr_end[0] - curr_start[0], curr_end[1] - curr_start[1]) > tol:
                        merged.append((curr_start, curr_end))
                    curr_start = pt
                    curr_end = pt
            # Último segmento
            if math.hypot(curr_end[0] - curr_start[0], curr_end[1] - curr_start[1]) > tol:
                merged.append((curr_start, curr_end))
        
        result.extend(merged)
    
    return result


def join_arcs(arcs, tol=1e-9):
    """
    Junta arcos que formam um arco contínuo (mesmo centro, raio, contíguos).
    """
    if len(arcs) < 2:
        return arcs
    
    # Agrupa por centro e raio
    groups = []
    used = [False] * len(arcs)
    
    for i, arc in enumerate(arcs):
        if used[i]:
            continue
        p1, p2, p3 = arc
        data = arc_data(arc)
        if data is None:
            continue
        (cx, cy), r, a1, span = data
        
        group = [arc]
        used[i] = True
        
        for j, other in enumerate(arcs):
            if used[j] or i == j:
                continue
            odata = arc_data(other)
            if odata is None:
                continue
            (ocx, ocy), or_, oa1, ospan = odata
            
            # Mesmo centro e raio
            if math.hypot(cx - ocx, cy - ocy) > tol or abs(r - or_) > tol:
                continue
            
            group.append(other)
            used[j] = True
        
        if group:
            groups.append((group, cx, cy, r))
    
    # Para cada grupo, ordena por ângulo e une contíguos
    result = []
    for group, cx, cy, r in groups:
        # Converte para ângulos
        arcs_angles = []
        for arc in group:
            data = arc_data(arc)
            if data:
                _, _, a1, span = data
                a1_rad = math.radians(a1)
                arcs_angles.append((a1_rad, a1_rad + math.radians(span), arc))
        
        arcs_angles.sort(key=lambda x: x[0])
        
        merged = []
        if arcs_angles:
            curr_start, curr_end, _ = arcs_angles[0]
            for a_start, a_end, arc in arcs_angles[1:]:
                if abs(a_start - curr_end) < tol:
                    # Contíguo
                    curr_end = a_end
                else:
                    # Gap
                    merged.append((curr_start, curr_end))
                    curr_start, curr_end = a_start, a_end
            merged.append((curr_start, curr_end))
        
        # Reconstrói arcos
        for a_start, a_end in merged:
            span = math.degrees((a_end - a_start) % (2 * math.pi))
            a1_deg = math.degrees(a_start)
            # Reconstrói 3 pontos
            p1 = (cx + r * math.cos(a_start), cy + r * math.sin(a_start))
            mid = a_start + math.radians(span / 2)
            p2 = (cx + r * math.cos(mid), cy + r * math.sin(mid))
            p3 = (cx + r * math.cos(a_end), cy + r * math.sin(a_end))
            result.append((p1, p2, p3))
    
    return result


def arc_data(arc_pts):
    """Extrai dados do arco: (centro, raio, angulo_inicial, span)."""
    if len(arc_pts) != 3:
        return None
    p1, p2, p3 = arc_pts
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    
    # Centro por interseção de bissetrizes
    d = 2 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
    if abs(d) < 1e-12:
        return None
    
    s1 = x1 * x1 + y1 * y1
    s2 = x2 * x2 + y2 * y2
    s3 = x3 * x3 + y3 * y3
    
    cx = (s1 * (y2 - y3) + s2 * (y3 - y1) + s3 * (y1 - y2)) / d
    cy = (s1 * (x3 - x2) + s2 * (x1 - x3) + s3 * (x2 - x1)) / d
    r = math.hypot(x1 - cx, y1 - cy)
    
    a1 = math.degrees(math.atan2(y1 - cy, x1 - cx))
    a2 = math.degrees(math.atan2(y2 - cy, x2 - cx))
    a3 = math.degrees(math.atan2(y3 - cy, x3 - cx))
    
    span_ccw = (a3 - a1) % 360
    t2 = (a2 - a1) % 360
    if span_ccw <= 1e-9:
        span = 360
    elif 0 < t2 < span_ccw:
        span = span_ccw
    else:
        span = span_ccw - 360
    
    return (cx, cy), r, a1, span


def join_polylines(polylines, tol=1e-9):
    """
    Junta polilinhas que se tocam nas extremidades.
    """
    if len(polylines) < 2:
        return polylines
    
    result = []
    used = [False] * len(polylines)
    
    for i, poly in enumerate(polylines):
        if used[i] or len(poly) < 2:
            continue
        
        chain = [poly]
        used[i] = True
        
        # Tenta estender para frente
        while True:
            last_pt = chain[-1][-1]
            found = False
            for j, other in enumerate(polylines):
                if used[j]:
                    continue
                # Verifica se other[0] toca last_pt
                if math.hypot(other[0][0] - last_pt[0], other[0][1] - last_pt[1]) < tol:
                    chain.append(other)
                    used[j] = True
                    found = True
                    break
                # Verifica se other[-1] toca last_pt (inverte)
                if math.hypot(other[-1][0] - last_pt[0], other[-1][1] - last_pt[1]) < tol:
                    chain.append(other[::-1])
                    used[j] = True
                    found = True
                    break
            if not found:
                break
        
        # Tenta estender para trás
        while True:
            first_pt = chain[0][0]
            found = False
            for j, other in enumerate(polylines):
                if used[j]:
                    continue
                # Verifica se other[-1] toca first_pt
                if math.hypot(other[-1][0] - first_pt[0], other[-1][1] - first_pt[1]) < tol:
                    chain.insert(0, other)
                    used[j] = True
                    found = True
                    break
                # Verifica se other[0] toca first_pt (inverte)
                if math.hypot(other[0][0] - first_pt[0], other[0][1] - first_pt[1]) < tol:
                    chain.insert(0, other[::-1])
                    used[j] = True
                    found = True
                    break
            if not found:
                break
        
        # Fundir chain
        if len(chain) == 1:
            result.append(chain[0])
        else:
            merged = list(chain[0])
            for other in chain[1:]:
                # Remove ponto duplicado
                if math.hypot(merged[-1][0] - other[0][0], merged[-1][1] - other[0][1]) < tol:
                    merged.extend(other[1:])
                else:
                    merged.extend(other)
            result.append(merged)
    
    # Adiciona polilinhas não usadas
    for i, poly in enumerate(polylines):
        if not used[i]:
            result.append(poly)
    
    return result