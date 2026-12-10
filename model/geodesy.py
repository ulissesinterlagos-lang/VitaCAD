"""VitaCAD - geodesia autocontida: UTM, datums, transposicao de fuso, SGL/ENU."""
from __future__ import annotations

import math

DATUMS = {
    "WGS84": (6378137.0, 1.0 / 298.257223563, (0.0, 0.0, 0.0)),
    "SIRGAS2000": (6378137.0, 1.0 / 298.257222101, (0.0, 0.0, 0.0)),
    "SAD69": (6378160.0, 1.0 / 298.25, (-57.0, 1.0, -41.0)),
    "CORREGO_ALEGRE": (6378388.0, 1.0 / 297.0, (-206.0, 172.0, -6.0)),
}
K0 = 0.9996


def zone_from_lon(lon):
    return int((lon + 180.0) / 6.0) + 1


def central_meridian(zone):
    return int(zone) * 6.0 - 183.0


def latlon_to_utm(lat, lon, zone=None, south=True, datum="WGS84"):
    a, f, _sh = DATUMS.get(datum, DATUMS["WGS84"])
    e2 = f * (2.0 - f)
    ep2 = e2 / (1.0 - e2)
    z = int(zone) if zone else zone_from_lon(lon)
    lon0 = math.radians(central_meridian(z))
    phi, lam = math.radians(lat), math.radians(lon)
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
    a, f, _sh = DATUMS.get(datum, DATUMS["WGS84"])
    e2 = f * (2.0 - f)
    ep2 = e2 / (1.0 - e2)
    x = easting - 500000.0
    y = northing - (10000000.0 if south else 0.0)
    e1 = (1 - math.sqrt(1 - e2)) / (1 + math.sqrt(1 - e2))
    mu = (y / K0) / (a * (1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256))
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
    return math.degrees(phi), math.degrees(lam) + central_meridian(zone)


def transpose_zone(points, zone_from, zone_to, south=True, datum="WGS84"):
    """Transposicao de fuso: UTM(z1) -> geodesicas -> UTM(z2)."""
    out = []
    for p in points:
        lat, lon = utm_to_latlon(p[0], p[1], zone_from, south, datum)
        e, n, _z = latlon_to_utm(lat, lon, zone_to, south, datum)
        out.append((e, n))
    return out


def _ecef(lat, lon, h, a, f):
    e2 = f * (2 - f)
    phi, lam = math.radians(lat), math.radians(lon)
    N = a / math.sqrt(1 - e2 * math.sin(phi) ** 2)
    return ((N + h) * math.cos(phi) * math.cos(lam),
            (N + h) * math.cos(phi) * math.sin(lam),
            (N * (1 - e2) + h) * math.sin(phi))


def _from_ecef(X, Y, Z, a, f):
    e2 = f * (2 - f)
    lon = math.atan2(Y, X)
    p = math.hypot(X, Y)
    lat = math.atan2(Z, p * (1 - e2))
    for _ in range(8):
        N = a / math.sqrt(1 - e2 * math.sin(lat) ** 2)
        h = p / math.cos(lat) - N
        lat = math.atan2(Z, p * (1 - e2 * N / (N + h)))
    N = a / math.sqrt(1 - e2 * math.sin(lat) ** 2)
    return math.degrees(lat), math.degrees(lon), p / math.cos(lat) - N


def sgl_to_utm(local_pts, origin_lat, origin_lon, origin_h=0.0, south=True, datum="WGS84"):
    """Sistema Geodesico Local (ENU no plano topografico) -> UTM."""
    a, f, _sh = DATUMS.get(datum, DATUMS["WGS84"])
    X0, Y0, Z0 = _ecef(origin_lat, origin_lon, origin_h, a, f)
    phi, lam = math.radians(origin_lat), math.radians(origin_lon)
    sp, cp = math.sin(phi), math.cos(phi)
    sl, cl = math.sin(lam), math.cos(lam)
    out = []
    for e, n, u in local_pts:
        dX = -sl * e - sp * cl * n + cp * cl * u
        dY = cl * e - sp * sl * n + cp * sl * u
        dZ = cp * n + sp * u
        lat, lon, _h = _from_ecef(X0 + dX, Y0 + dY, Z0 + dZ, a, f)
        E, N, z = latlon_to_utm(lat, lon, None, south, datum)
        out.append((E, N, z))
    return out


def utm_to_sgl(utm_pts, origin_lat, origin_lon, origin_h=0.0, south=True, datum="WGS84", zone=None):
    a, f, _sh = DATUMS.get(datum, DATUMS["WGS84"])
    X0, Y0, Z0 = _ecef(origin_lat, origin_lon, origin_h, a, f)
    phi, lam = math.radians(origin_lat), math.radians(origin_lon)
    sp, cp = math.sin(phi), math.cos(phi)
    sl, cl = math.sin(lam), math.cos(lam)
    out = []
    for p in utm_pts:
        lat, lon = utm_to_latlon(p[0], p[1], zone or zone_from_lon(origin_lon), south, datum)
        X, Y, Z = _ecef(lat, lon, 0.0, a, f)
        dX, dY, dZ = X - X0, Y - Y0, Z - Z0
        out.append((-sl * dX + cl * dY,
                    -sp * cl * dX - sp * sl * dY + cp * dZ,
                    cp * cl * dX + cp * sl * dY + sp * dZ))
    return out


def helmert2d(src, dst):
    n = len(src)
    if n < 2 or n != len(dst):
        return None
    mx = sum(p[0] for p in src) / n
    my = sum(p[1] for p in src) / n
    MX = sum(p[0] for p in dst) / n
    MY = sum(p[1] for p in dst) / n
    na = nb = den = 0.0
    for (x, y), (X, Y) in zip(src, dst):
        dx, dy = x - mx, y - my
        dX, dY = X - MX, Y - MY
        na += dx * dX + dy * dY
        nb += dy * dX - dx * dY
        den += dx * dx + dy * dy
    if den < 1e-12:
        return None
    a, b = na / den, nb / den
    tx, ty = MX - a * mx + b * my, MY - b * mx - a * my
    res = [math.hypot(a * x - b * y + tx - X, b * x + a * y + ty - Y)
           for (x, y), (X, Y) in zip(src, dst)]
    return {"a": a, "b": b, "tx": tx, "ty": ty, "escala": math.hypot(a, b),
            "rotacao_deg": math.degrees(math.atan2(b, a)),
            "residuos": res, "rms": math.sqrt(sum(r * r for r in res) / n)}


def apply_helmert(pts, par):
    a, b, tx, ty = par["a"], par["b"], par["tx"], par["ty"]
    return [(a * x - b * y + tx, b * x + a * y + ty) for x, y in pts]
