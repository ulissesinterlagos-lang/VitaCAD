"""VitaCAD - complementos de calculo TOPO: nivelamento trigonometrico,
poligonal enquadrada, compensacao por Transito, locacao (stakeout)."""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from model.legal import azimuth, polar


def trig_leveling(station_z, hi, slope_dist, vert_deg, target_h=0.0,
                  curvature=False):
    """Nivelamento trigonometrico. vert_deg = angulo vertical do horizonte."""
    av = math.radians(float(vert_deg))
    dh = abs(float(slope_dist)) * math.cos(av)
    dz = abs(float(slope_dist)) * math.sin(av)
    if curvature and dh > 1e-6:
        dz += 0.0673 * (dh / 1000.0) ** 2
    return station_z + float(hi) + dz - float(target_h), dh, dz


def transito(coords, closure, sums=None):
    """Compensacao por Transito: correcoes proporcionais a |dE| e |dN|."""
    if len(coords) < 2:
        return list(coords)
    dE = [abs(coords[i][0] - coords[i - 1][0]) for i in range(1, len(coords))]
    dN = [abs(coords[i][1] - coords[i - 1][1]) for i in range(1, len(coords))]
    sE, sN = sum(dE), sum(dN)
    if sE < 1e-12 or sN < 1e-12:
        from model.legal import perimeter_of
        per = perimeter_of(coords, closed=False)
        acc = 0.0
        out = [coords[0]]
        for i in range(1, len(coords)):
            acc += math.hypot(coords[i][0] - coords[i - 1][0], coords[i][1] - coords[i - 1][1])
            f = acc / per if per > 0 else 0.0
            out.append((coords[i][0] - closure[0] * f, coords[i][1] - closure[1] * f))
        return out
    aE = aN = 0.0
    out = [coords[0]]
    for i in range(1, len(coords)):
        aE += dE[i - 1]
        aN += dN[i - 1]
        out.append((coords[i][0] - closure[0] * (aE / sE),
                    coords[i][1] - closure[1] * (aN / sN)))
    return out


@dataclass
class FramedTraverse:
    raw: list = field(default_factory=list)
    adjusted: list = field(default_factory=list)
    azimuths: list = field(default_factory=list)
    sides: list = field(default_factory=list)
    perimeter: float = 0.0
    closure: tuple = (0.0, 0.0)
    linear_error: float = 0.0
    precision: float = 0.0
    angular_error: float = 0.0
    angular_correction: float = 0.0
    method: str = "BOWDITCH"


def framed_traverse(start, end, az_start, az_end, legs, method="BOWDITCH"):
    """Poligonal ENQUADRADA: apoia em coordenada e azimute iniciais e finais.

    legs = [(nome, angulo_horario_na_estacao, distancia)] ; o primeiro angulo
    e ignorado (az_start ja define o primeiro lado).
    """
    res = FramedTraverse(method=method.upper())
    xy = [(float(start[0]), float(start[1]))]
    az = float(az_start) % 360.0
    azs = [az]
    for i, (_nm, ang, dist) in enumerate(legs):
        if i > 0:
            az = (az + 180.0 + float(ang)) % 360.0
            azs.append(az)
        xy.append(polar(xy[-1], az, float(dist)))
        res.sides.append(float(dist))
    n_legs = max(1, len(legs))
    az_calc = azs[-1]
    err_ang = ((float(az_end) - az_calc + 180.0) % 360.0) - 180.0
    res.angular_error = err_ang
    res.angular_correction = err_ang / n_legs
    xy2 = [(float(start[0]), float(start[1]))]
    az = float(az_start) % 360.0
    for i, (_nm, _ang, dist) in enumerate(legs):
        if i > 0:
            az = (az + 180.0 + float(_ang)) % 360.0
        az = (az + res.angular_correction * i) % 360.0
        xy2.append(polar(xy2[-1], az, float(dist)))
    res.azimuths = azs
    res.perimeter = sum(res.sides)
    res.raw = [(legs[i][0] if i < len(legs) else "FIM", p[0], p[1])
               for i, p in enumerate(xy2[1:])]
    res.raw.insert(0, ("INICIO", xy2[0][0], xy2[0][1]))
    res.closure = (xy2[-1][0] - float(end[0]), xy2[-1][1] - float(end[1]))
    res.linear_error = math.hypot(*res.closure)
    res.precision = (res.perimeter / res.linear_error) if res.linear_error > 1e-9 else 0.0
    adj = (transito(xy2, res.closure) if res.method == "TRANSITO"
           else _bowditch(xy2, res.closure, res.perimeter))
    res.adjusted = [(res.raw[i][0], adj[i][0], adj[i][1]) for i in range(len(adj))]
    return res


def _bowditch(coords, closure, per):
    if per <= 1e-12:
        return list(coords)
    acc = 0.0
    out = [coords[0]]
    for i in range(1, len(coords)):
        acc += math.hypot(coords[i][0] - coords[i - 1][0], coords[i][1] - coords[i - 1][1])
        f = acc / per
        out.append((coords[i][0] - closure[0] * f, coords[i][1] - closure[1] * f))
    return out


def stakeout(station, orient_az, points):
    """Locacao: angulo horizontal a marcar, distancia, azimute, cota."""
    out = []
    for p in points:
        name = p[0]
        x, y = float(p[1]), float(p[2])
        z = float(p[3]) if len(p) > 3 else 0.0
        az = azimuth((station[0], station[1]), (x, y))
        dh = math.hypot(x - station[0], y - station[1])
        ang = (az - float(orient_az)) % 360.0
        out.append({"ponto": name, "angulo_hz": ang, "azimute": az,
                    "dist_hz": dh, "cota": z})
    return out


def stakeout_ascii(rows, delim=",", decimals=3):
    head = delim.join(["PONTO", "ANG_HZ", "AZIMUTE", "DIST_HZ", "COTA"])
    lines = [head]
    for r in rows:
        lines.append(delim.join([str(r["ponto"]),
                                 format(r["angulo_hz"], "." + str(decimals + 3) + "f"),
                                 format(r["azimute"], "." + str(decimals + 3) + "f"),
                                 format(r["dist_hz"], "." + str(decimals) + "f"),
                                 format(r["cota"], "." + str(decimals) + "f")]))
    return chr(10).join(lines) + chr(10)
