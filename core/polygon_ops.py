"""VitaCAD - POLYGON operation (operações puras, sem Qt)."""
from __future__ import annotations

import math


def polygon_regular(center, num_sides, radius, inscribed=True, rotation=0):
    """
    Cria polígono regular.
    
    Args:
        center: (x, y) centro do polígono
        num_sides: número de lados (>=3)
        radius: raio (circunscrito se inscribed=False, inscrito se True)
        inscribed: se True, radius é raio do círculo inscrito (apótema); 
                   se False, radius é raio do círculo circunscrito
        rotation: rotação inicial em graus
        
    Returns:
        lista de pontos [(x1, y1), (x2, y2), ...] no sentido anti-horário
    """
    if num_sides < 3:
        return []
    
    cx, cy = center
    angle_step = 2 * math.pi / num_sides
    start_angle = math.radians(rotation) - math.pi / 2  # Começa no topo
    
    if inscribed:
        # Raio do círculo inscrito (apótema) -> calcula raio circunscrito
        # apótema = R * cos(pi/n)
        R = radius / math.cos(math.pi / num_sides) if math.cos(math.pi / num_sides) != 0 else radius
    else:
        R = radius
    
    points = []
    for i in range(num_sides):
        ang = start_angle + i * angle_step
        x = cx + R * math.cos(ang)
        y = cy + R * math.sin(ang)
        points.append((x, y))
    
    return points


def polygon_edge(p1, p2, num_sides):
    """
    Cria polígono regular a partir de uma aresta (p1 -> p2).
    O polígono fica do lado esquerdo da aresta (sentido anti-horário).
    """
    if num_sides < 3:
        return []
    
    x1, y1 = p1
    x2, y2 = p2
    
    # Vetor da aresta
    dx = x2 - x1
    dy = y2 - y1
    edge_len = math.hypot(dx, dy)
    
    if edge_len < 1e-12:
        return []
    
    # Ângulo da aresta
    edge_angle = math.atan2(dy, dx)
    
    # Raio circunscrito: lado = 2 * R * sin(pi/n)
    R = edge_len / (2 * math.sin(math.pi / num_sides))
    
    # Centro do polígono: perpendicular à aresta no ponto médio
    mx = (x1 + x2) / 2
    my = (y1 + y2) / 2
    
    # Apótema (distância do centro à aresta)
    apothem = R * math.cos(math.pi / num_sides)
    
    # Normal à esquerda da aresta (sentido anti-horário)
    nx = -dy / edge_len
    ny = dx / edge_len
    
    cx = mx + nx * apothem
    cy = my + ny * apothem
    
    # Rotação inicial: primeiro vértice em p1
    # Ângulo do centro para p1
    start_angle = math.atan2(y1 - cy, x1 - cx)
    
    points = []
    angle_step = 2 * math.pi / num_sides
    for i in range(num_sides):
        ang = start_angle + i * angle_step
        x = cx + R * math.cos(ang)
        y = cy + R * math.sin(ang)
        points.append((x, y))
    
    return points


def polygon_area(points):
    """Calcula área de polígono (shoelace formula)."""
    if len(points) < 3:
        return 0.0
    area = 0.0
    n = len(points)
    for i in range(n):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % n]
        area += x1 * y2 - x2 * y1
    return abs(area) / 2.0


def polygon_perimeter(points):
    """Calcula perímetro de polígono."""
    if len(points) < 2:
        return 0.0
    perim = 0.0
    n = len(points)
    for i in range(n):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % n]
        perim += math.hypot(x2 - x1, y2 - y1)
    return perim