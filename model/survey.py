"""VitaCAD Topo - azimutes, poligonais, irradiacao, nivelamento (sem Qt)."""
from __future__ import annotations

import math
from dataclasses import dataclass, field


def azimute(p1, p2) -> float:
    """Azimute de Norte (Y) no sentido horario, 0..360."""
    return math.degrees(math.atan2(p2[0] - p1[0], p2[1] - p1[1])) % 360.0


def rumo(az: float):
    az = az % 360.0
    if az <= 90.0:
        return "NE", az
    if az <= 180.0:
        return "SE", 180.0 - az
    if az <= 270.0:
        return "SW", az - 180.0
    return "NW", 360.0 - az


def dms(deg: float) -> str:
    sign = "-" if deg < 0 else ""
    v = abs(deg)
    d = int(v)
    mf = (v - d) * 60.0
    m = int(mf)
    s = (mf - m) * 60.0
    if s >= 59.995:
        s = 0.0
        m += 1
    if m >= 60:
        m = 0
        d += 1
    return sign + str(d) + "d" + str(m).zfill(2) + "'" + f"{s:05.2f}" + chr(34)


def horizontal_distance(slope: float, dz=None, vert_deg=None) -> float:
    if dz is not None:
        return math.sqrt(max(0.0, slope * slope - dz * dz))
    if vert_deg is not None:
        return abs(slope * math.cos(math.radians(vert_deg)))
    return abs(slope)


def polar_point(base, az_deg: float, dist: float):
    a = math.radians(az_deg)
    return base[0] + dist * math.sin(a), base[1] + dist * math.cos(a)


@dataclass
class Leg:
    name: str
    angle_deg: float = 0.0
    dist: float = 0.0
    dz: float = 0.0


@dataclass
class TraverseResult:
    raw: list = field(default_factory=list)
    adjusted: list = field(default_factory=list)
    sides: list = field(default_factory=list)
    azimuths: list = field(default_factory=list)
    perimeter: float = 0.0
    closure: tuple = (0.0, 0.0)
    linear_error: float = 0.0
    precision: float = 0.0
    angular_error: float = 0.0
    method: str = "BOWDITCH"

    def report(self) -> dict:
        return {"perimetro": self.perimeter, "erro_dx": self.closure[0],
                "erro_dy": self.closure[1], "erro_linear": self.linear_error,
                "precisao_1_N": self.precision, "erro_angular": self.angular_error,
                "metodo": self.method, "n_vertices": len(self.raw)}


def bowditch(coords, closure, perimeter):
    if perimeter <= 1e-12 or len(coords) < 2:
        return list(coords)
    acc = 0.0
    out = [coords[0]]
    for i in range(1, len(coords)):
        acc += math.hypot(coords[i][0] - coords[i - 1][0], coords[i][1] - coords[i - 1][1])
        f = acc / perimeter
        out.append((coords[i][0] - closure[0] * f, coords[i][1] - closure[1] * f))
    return out


def traverse_angles(start, start_az, legs, closed=True, known_close=None,
                    adjust=True) -> TraverseResult:
    """Caminhamento: az_vante = az_re + 180 + angulo_horario_na_estacao.

    legs[0].angle_deg e ignorado (start_az ja e o azimute do primeiro lado).
    """
    res = TraverseResult()
    xy = [(float(start[0]), float(start[1]))]
    z = float(start[2]) if len(start) > 2 else 0.0
    zs = [z]
    az = float(start_az) % 360.0
    names = ["EST_0"]
    for i, lg in enumerate(legs):
        if i > 0:
            az = (az + 180.0 + lg.angle_deg) % 360.0
        res.azimuths.append(az)
        res.sides.append(float(lg.dist))
        xy.append(polar_point(xy[-1], az, lg.dist))
        zs.append(zs[-1] + float(lg.dz))
        names.append(lg.name or ("EST_" + str(i + 1)))
    res.perimeter = sum(res.sides)
    res.raw = [(names[i], xy[i][0], xy[i][1], zs[i]) for i in range(len(xy))]
    target = None
    if known_close is not None:
        target = (float(known_close[0]), float(known_close[1]))
    elif closed:
        target = xy[0]
    if target is not None:
        res.closure = (xy[-1][0] - target[0], xy[-1][1] - target[1])
        res.linear_error = math.hypot(*res.closure)
        res.precision = (res.perimeter / res.linear_error) if res.linear_error > 1e-9 else 0.0
        if closed and len(legs) >= 3:
            n = len(xy) - 1
            soma = sum(lg.angle_deg for lg in legs[1:]) + legs[0].angle_deg
            res.angular_error = soma - (n - 2) * 180.0
        res.adjusted = [(names[i], p[0], p[1], zs[i])
                        for i, p in enumerate(bowditch(xy, res.closure, res.perimeter))] if adjust else list(res.raw)
    else:
        res.adjusted = list(res.raw)
    return res


def traverse_from_coords(names, coords, known_close=None, adjust=True) -> TraverseResult:
    res = TraverseResult()
    xy = [(float(c[0]), float(c[1])) for c in coords]
    zs = [float(c[2]) if len(c) > 2 else 0.0 for c in coords]
    for i in range(len(xy) - 1):
        res.sides.append(math.hypot(xy[i + 1][0] - xy[i][0], xy[i + 1][1] - xy[i][1]))
        res.azimuths.append(azimute(xy[i], xy[i + 1]))
    res.perimeter = sum(res.sides)
    res.raw = [(names[i], xy[i][0], xy[i][1], zs[i]) for i in range(len(xy))]
    if known_close is not None:
        res.closure = (xy[-1][0] - float(known_close[0]), xy[-1][1] - float(known_close[1]))
        res.linear_error = math.hypot(*res.closure)
        res.precision = (res.perimeter / res.linear_error) if res.linear_error > 1e-9 else 0.0
        adj = bowditch(xy, res.closure, res.perimeter) if adjust else xy
        res.adjusted = [(names[i], adj[i][0], adj[i][1], zs[i]) for i in range(len(xy))]
    else:
        res.adjusted = list(res.raw)
    return res


def irradiation(station, orient_az, sights):
    """sights = [(nome, angulo_horario, dist, dz)] -> pontos irradiados."""
    out = []
    for nome, ang, dist, dz in sights:
        az = (orient_az + ang) % 360.0
        x, y = polar_point(station, az, dist)
        z0 = station[2] if len(station) > 2 else 0.0
        out.append((nome, x, y, z0 + dz, az))
    return out


@dataclass
class Sight:
    point: str
    bs: float | None = None
    isc: float | None = None
    fs: float | None = None
    dist: float = 0.0


@dataclass
class LevelResult:
    rows: list = field(default_factory=list)
    sum_bs: float = 0.0
    sum_fs: float = 0.0
    error: float = 0.0
    adjusted: list = field(default_factory=list)

    def report(self) -> dict:
        return {"soma_re": self.sum_bs, "soma_vante": self.sum_fs,
                "desnivel": self.sum_bs - self.sum_fs, "erro": self.error,
                "n_estadas": len(self.rows)}


def level_run(start_z, sights, close_z=None, adjust=True) -> LevelResult:
    res = LevelResult()
    z = float(start_z)
    hi = None
    turn = []
    for s in sights:
        if s.bs is not None:
            hi = z + float(s.bs)
            res.sum_bs += float(s.bs)
            res.rows.append((s.point, z, hi, "RE", float(s.bs)))
            turn.append(len(res.rows) - 1)
        elif s.isc is not None and hi is not None:
            z = hi - float(s.isc)
            res.rows.append((s.point, z, hi, "INT", float(s.isc)))
        elif s.fs is not None and hi is not None:
            z = hi - float(s.fs)
            res.sum_fs += float(s.fs)
            res.rows.append((s.point, z, hi, "VANTE", float(s.fs)))
            turn.append(len(res.rows) - 1)
    if close_z is not None:
        res.error = z - float(close_z)
    else:
        res.error = (res.sum_bs - res.sum_fs) - (z - float(start_z))
    res.adjusted = [list(r) for r in res.rows]
    if adjust and abs(res.error) > 1e-12 and turn:
        k = len(turn)
        for j, idx in enumerate(turn, start=1):
            res.adjusted[idx][1] = res.rows[idx][1] - res.error * (j / k)
    return res
