"""VitaCAD - DIVIDE/MEASURE operations (operações puras, sem Qt)."""
from __future__ import annotations

import math
from model import geom


def divide_entity(entity_pts, entity_kind, segments):
    """
    DIVIDE: divide entidade em N segmentos iguais, coloca pontos nos vértices.
    
    Args:
        entity_pts: pontos da entidade
        entity_kind: "line", "arc", "circle", "polyline"
        segments: número de segmentos (>=2)
        
    Returns:
        lista de pontos de divisão [(x, y), ...]
    """
    if segments < 2:
        return []
    
    if entity_kind == "line":
        p1, p2 = entity_pts
        params = geom.polyline_params(entity_pts)
        total_len = params[-1]
        step = total_len / segments
        
        points = []
        for i in range(1, segments):
            t = i * step
            pt = geom.point_at(entity_pts, params, t)
            points.append(pt)
        return points
    
    elif entity_kind == "arc":
        data = geom.arc_data(*entity_pts)
        if data is None:
            return []
        
        (cx, cy), r, a1, span = data
        a1_rad = math.radians(a1)
        
        points = []
        for i in range(1, segments):
            frac = i / segments
            ang = a1_rad + math.radians(span) * frac
            pt = (cx + r * math.cos(ang), cy + r * math.sin(ang))
            points.append(pt)
        return points
    
    elif entity_kind == "circle":
        (cx, cy), r = entity_pts[0], entity_pts[1] if len(entity_pts) > 1 else 1.0
        # Para circle, entity_pts pode ser [(cx, cy), (raio, 0)] ou só [(cx, cy)]
        if len(entity_pts) >= 2 and isinstance(entity_pts[1], (list, tuple)):
            r = math.hypot(entity_pts[1][0] - cx, entity_pts[1][1] - cy)
        
        points = []
        for i in range(1, segments + 1):  # Circle fecha no último
            ang = 2 * math.pi * i / segments
            pt = (cx + r * math.cos(ang), cy + r * math.sin(ang))
            points.append(pt)
        return points
    
    elif entity_kind == "polyline":
        params = geom.polyline_params(entity_pts)
        total_len = params[-1]
        step = total_len / segments
        
        points = []
        for i in range(1, segments):
            t = i * step
            pt = geom.point_at(entity_pts, params, t)
            points.append(pt)
        return points
    
    return []


def measure_entity(entity_pts, entity_kind, length):
    """
    MEASURE: divide entidade em segmentos de comprimento L, coloca pontos.
    
    Args:
        entity_pts: pontos da entidade
        entity_kind: "line", "arc", "circle", "polyline"
        length: comprimento de cada segmento
        
    Returns:
        lista de pontos de medição [(x, y), ...]
    """
    if length <= 0:
        return []
    
    if entity_kind == "line":
        p1, p2 = entity_pts
        params = geom.polyline_params(entity_pts)
        total_len = params[-1]
        
        num_segments = int(total_len / length)
        if num_segments < 1:
            return []
        
        points = []
        for i in range(1, num_segments + 1):
            t = i * length
            if t >= total_len:
                break
            pt = geom.point_at(entity_pts, params, t)
            points.append(pt)
        return points
    
    elif entity_kind == "arc":
        data = geom.arc_data(*entity_pts)
        if data is None:
            return []
        
        (cx, cy), r, a1, span = data
        a1_rad = math.radians(a1)
        arc_len = r * abs(math.radians(span))
        
        num_segments = int(arc_len / length)
        if num_segments < 1:
            return []
        
        points = []
        for i in range(1, num_segments + 1):
            frac = i * length / arc_len
            if frac >= 1.0:
                break
            ang = a1_rad + math.radians(span) * frac
            pt = (cx + r * math.cos(ang), cy + r * math.sin(ang))
            points.append(pt)
        return points
    
    elif entity_kind == "circle":
        (cx, cy) = entity_pts[0]
        # Extrai raio
        if len(entity_pts) >= 2 and isinstance(entity_pts[1], (list, tuple)):
            r = math.hypot(entity_pts[1][0] - cx, entity_pts[1][1] - cy)
        else:
            r = 1.0  # fallback
        
        circ_len = 2 * math.pi * r
        num_segments = int(circ_len / length)
        if num_segments < 1:
            return []
        
        points = []
        for i in range(1, num_segments + 1):
            frac = i * length / circ_len
            if frac >= 1.0:
                break
            ang = 2 * math.pi * frac
            pt = (cx + r * math.cos(ang), cy + r * math.sin(ang))
            points.append(pt)
        return points
    
    elif entity_kind == "polyline":
        params = geom.polyline_params(entity_pts)
        total_len = params[-1]
        
        num_segments = int(total_len / length)
        if num_segments < 1:
            return []
        
        points = []
        for i in range(1, num_segments + 1):
            t = i * length
            if t >= total_len:
                break
            pt = geom.point_at(entity_pts, params, t)
            points.append(pt)
        return points
    
    return []