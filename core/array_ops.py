"""VitaCAD - ARRAY operation (operações puras, sem Qt)."""
from __future__ import annotations

import math
import copy
from model import geom


def array_rectangular(entities, base_pt, rows, cols, row_dist, col_dist):
    """
    Cria array retangular de entidades.
    
    Args:
        entities: lista de entidades do modelo
        base_pt: ponto base (x, y) - canto inferior esquerdo do array
        rows: número de linhas (>0)
        cols: número de colunas (>0)
        row_dist: distância entre linhas (Y)
        col_dist: distância entre colunas (X)
        
    Returns:
        lista de novas entidades (cópias)
    """
    if rows <= 0 or cols <= 0:
        return []
    
    new_entities = []
    for r in range(rows):
        for c in range(cols):
            if r == 0 and c == 0:
                continue  # Pula original
            dx = c * col_dist
            dy = r * row_dist
            for e in entities:
                new_e = copy.deepcopy(e)
                new_e.id = None  # Será atribuído pelo modelo
                new_e.points = [(x + dx, y + dy) for x, y in e.points]
                new_entities.append(new_e)
    
    return new_entities


def array_polar(entities, center_pt, count, angle_fill):
    """
    Cria array polar de entidades.
    
    Args:
        entities: lista de entidades do modelo
        center_pt: ponto central (x, y)
        count: número de itens (>=2, inclui original)
        angle_fill: ângulo de preenchimento em graus (360 = círculo completo)
        
    Returns:
        lista de novas entidades (cópias)
    """
    if count <= 1:
        return []
    
    cx, cy = center_pt
    angle_step = math.radians(angle_fill / (count - 1)) if count > 1 else 0
    
    new_entities = []
    for i in range(1, count):
        angle = i * angle_step
        ca, sa = math.cos(angle), math.sin(angle)
        for e in entities:
            new_e = copy.deepcopy(e)
            new_e.id = None
            new_pts = []
            for x, y in e.points:
                # Rotaciona em torno do centro
                dx = x - cx
                dy = y - cy
                rx = dx * ca - dy * sa
                ry = dx * sa + dy * ca
                new_pts.append((cx + rx, cy + ry))
            new_e.points = new_pts
            # Rotaciona atributos de rotação se houver
            if hasattr(e, "rotation") and e.rotation is not None:
                new_e.rotation = (e.rotation + math.degrees(angle)) % 360
            new_entities.append(new_e)
    
    return new_entities


def array_path(entities, path_pts, count, align=True):
    """
    Cria array ao longo de um caminho (polilinha).
    
    Args:
        entities: lista de entidades do modelo
        path_pts: pontos do caminho [(x1, y1), (x2, y2), ...]
        count: número de itens
        align: se True, alinha entidades tangencialmente ao caminho
        
    Returns:
        lista de novas entidades (cópias)
    """
    if count <= 1 or len(path_pts) < 2:
        return []
    
    # Calcula parâmetros do caminho
    params = geom.polyline_params(path_pts)
    total_len = params[-1]
    
    new_entities = []
    for i in range(1, count):
        t = i / (count - 1)
        target = t * total_len
        pt = geom.point_at(path_pts, params, target)
        
        # Calcula ângulo tangente
        angle = 0
        if align and len(path_pts) >= 2:
            # Encontra segmento
            for j in range(len(path_pts) - 1):
                if params[j] <= target <= params[j + 1]:
                    dx = path_pts[j + 1][0] - path_pts[j][0]
                    dy = path_pts[j + 1][1] - path_pts[j][1]
                    angle = math.degrees(math.atan2(dy, dx))
                    break
        
        for e in entities:
            new_e = copy.deepcopy(e)
            new_e.id = None
            
            if align:
                # Translação + rotação
                # Primeiro rotaciona em torno da origem, depois transla
                orig_center = geom.polyline_params(e.points)
                # Simplificado: usa primeiro ponto como referência
                ref_x, ref_y = e.points[0]
                dx = pt[0] - ref_x
                dy = pt[1] - ref_y
                
                ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
                new_pts = []
                for x, y in e.points:
                    rx = (x - ref_x) * ca - (y - ref_y) * sa
                    ry = (x - ref_x) * sa + (y - ref_y) * ca
                    new_pts.append((pt[0] + rx, pt[1] + ry))
                new_e.points = new_pts
                if hasattr(e, "rotation") and e.rotation is not None:
                    new_e.rotation = (e.rotation + angle) % 360
            else:
                # Apenas translação
                ref_x, ref_y = e.points[0]
                dx = pt[0] - ref_x
                dy = pt[1] - ref_y
                new_e.points = [(x + dx, y + dy) for x, y in e.points]
            
            new_entities.append(new_e)
    
    return new_entities