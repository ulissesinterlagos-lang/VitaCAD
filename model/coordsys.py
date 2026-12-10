"""VitaCAD Topo - UTM <-> geodesicas e Helmert 2D (sem Qt)."""
from __future__ import annotations

import math

DATUMS = {
    "WGS84": (6378137.0, 1.0 / 298.257223563),
    "SIRGAS2000": (6378137.0, 1.0 / 298.257222101),
    "SAD69": (6378160.0, 1.0 / 298.25),
    "CORREGO_ALEGRE": (6378388.0, 1.0 / 297.0),
}
K0 = 0.9996


def zone_from_lon(lon: float) -> int:
    return int((lon + 180.0) / 6.0) + 1


def central_meridian(zone: int) -> float:
    return zone * 6.0 - 183.0


def latlon_to_utm(lat, lon, zone=None, south=True, datum="WGS84"):
    a, f = DATUMS.get(datum, DATUMS["WGS84"])
    e2 = f * (2.0 - f)
    ep2 = e2 / (1.0 - e2)
    z = int(zone) if zone else zone_from_lon(lon)
    lon0 = math.radians(central_meridian(z))
    phi = math.radians(lat)
    lam = math.radians(lon)
    N = a / math.sqrt(1.0 - e2 * math.sin(phi) ** 2)
    T = math.tan(phi) ** 2
    C = ep2 * math.cos(phi) ** 2
    A = math.cos(phi) * (lam - lon0)
    M = a * ((1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256) * phi
             - (3 * e2 / 8 + 3 * e2 ** 2 / 32 + 45 * e2 ** 3 / 1024) * math.sin(2 * phi)
             + (15 * e2 ** 2 / 256 + 45 * e2 ** 3 / 1024) * math.sin(4 * phi)
             - (35 * e2 ** 3 / 3072) * math.sin(6 * phi))
    E = K0 * N * (A + (1 - T + C) * A ** 3 / 6
                  + (5 - 18 * T + T * T + 72 * C - 58 * ep2) * A ** 5 / 120) + 500000.0
    Nn = K0 * (M + N * math.tan(phi) * (A * A / 2
               + (5 - T + 9 * C + 4 * C * C) * A ** 4 / 24
               + (61 - 58 * T + T * T + 600 * C - 330 * ep2) * A ** 6 / 720))
    if south:
        Nn += 10000000.0
    return E, Nn, z


def utm_to_latlon(easting, northing, zone, south=True, datum="WGS84"):
    a, f = DATUMS.get(datum, DATUMS["WGS84"])
    e2 = f * (2.0 - f)
    ep2 = e2 / (1.0 - e2)
    x = easting - 500000.0
    y = northing - (10000000.0 if south else 0.0)
    e1 = (1 - math.sqrt(1 - e2)) / (1 + math.sqrt(1 - e2))
    M = y / K0
    mu = M / (a * (1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256))
    phi1 = (mu + (3 * e1 / 2 - 27 * e1 ** 3 / 32) * math.sin(2 * mu)
            + (21 * e1 ** 2 / 16 - 55 * e1 ** 4 / 32) * math.sin(4 * mu)
            + (151 * e1 ** 3 / 96) * math.sin(6 * mu))
    N1 = a / math.sqrt(1 - e2 * math.sin(phi1) ** 2)
    T1 = math.tan(phi1) ** 2
    C1 = ep2 * math.cos(phi1) ** 2
    R1 = a * (1 - e2) / (1 - e2 * math.sin(phi1) ** 2) ** 1.5
    D = x / (N1 * K0)
    phi = phi1 - (N1 * math.tan(phi1) / R1) * (D * D / 2
           - (5 + 3 * T1 + 10 * C1 - 4 * C1 * C1 - 9 * ep2) * D ** 4 / 24
           + (61 + 90 * T1 + 298 * C1 + 45 * T1 * T1 - 252 * ep2 - 3 * C1 * C1) * D ** 6 / 720)
    lam = (D - (1 + 2 * T1 + C1) * D ** 3 / 6
           + (5 - 2 * C1 + 28 * T1 - 3 * C1 * C1 + 8 * ep2 + 24 * T1 * T1) * D ** 5 / 120) / math.cos(phi1)
    return math.degrees(phi), math.degrees(lam) + central_meridian(int(zone))


def helmert2d(src, dst):
    """4 parametros: X = a*x - b*y + tx ; Y = b*x + a*y + ty (minimos quadrados)."""
    n = len(src)
    if n < 2 or n != len(dst):
        return None
    mx = sum(p[0] for p in src) / n
    my = sum(p[1] for p in src) / n
    MX = sum(p[0] for p in dst) / n
    MY = sum(p[1] for p in dst) / n
    num_a = num_b = den = 0.0
    for (x, y), (X, Y) in zip(src, dst):
        dx, dy = x - mx, y - my
        dX, dY = X - MX, Y - MY
        num_a += dx * dX + dy * dY
        num_b += dy * dX - dx * dY
        den += dx * dx + dy * dy
    if den < 1e-12:
        return None
    a = num_a / den
    b = num_b / den
    tx = MX - a * mx + b * my
    ty = MY - b * mx - a * my
    res = []
    for (x, y), (X, Y) in zip(src, dst):
        px, py = a * x - b * y + tx, b * x + a * y + ty
        res.append(math.hypot(px - X, py - Y))
    return {"a": a, "b": b, "tx": tx, "ty": ty,
            "escala": math.hypot(a, b),
            "rotacao_deg": math.degrees(math.atan2(b, a)),
            "residuos": res, "rms": math.sqrt(sum(r * r for r in res) / n)}


def apply_helmert(pts, par):
    a, b, tx, ty = par["a"], par["b"], par["tx"], par["ty"]
    return [(a * x - b * y + tx, b * x + a * y + ty) for x, y in pts]
