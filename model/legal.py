"""VitaCAD LEGAL - restituicao perimetral (rumo/azimute/deflexao/angulo/curva)
e diagnostico de fechamento. Sem Qt. Autocontido."""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field

DEGCH = chr(176) + chr(186)
APOS = "'" + chr(8217)
NUM = r"\d+(?:[.,]\d+)?"
_RE_DMS = re.compile(r"(\d+)\s*[" + DEGCH + r"]\s*(\d+)?\s*[" + APOS + r"]?\s*(" + NUM + r")?")
_RE_DMS3 = re.compile(r"^(\d+)\s+(\d+)\s+(" + NUM + r")$")
QUADS = ("NE", "SE", "SW", "NW")


def num(text, default=None):
    if text is None:
        return default
    s = str(text).strip().replace(" ", "")
    if not s:
        return default
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".")
    else:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return default


def parse_angle(text):
    if text is None:
        return None
    s = str(text).strip()
    m = _RE_DMS.search(s)
    if m:
        d = float(m.group(1))
        mi = float(m.group(2) or 0.0)
        se = num(m.group(3), 0.0) or 0.0
        return d + mi / 60.0 + se / 3600.0
    m = _RE_DMS3.match(s)
    if m:
        return float(m.group(1)) + float(m.group(2)) / 60.0 + (num(m.group(3), 0.0) or 0.0) / 3600.0
    return num(s)


def dms(deg, dec=2):
    sign = "-" if deg < 0 else ""
    v = abs(float(deg))
    d = int(v)
    mf = (v - d) * 60.0
    mi = int(mf)
    se = (mf - mi) * 60.0
    if se >= 60.0 - 0.5 * 10 ** (-dec):
        se = 0.0
        mi += 1
    if mi >= 60:
        mi = 0
        d += 1
    return (sign + str(d) + chr(176) + str(mi).zfill(2) + "'"
            + format(se, "0" + str(dec + 3) + "." + str(dec) + "f") + chr(34))


def rumo_to_az(quad, ang):
    q = str(quad).upper().replace(" ", "").replace(".", "")
    a = float(ang)
    if q == "NE":
        return a % 360.0
    if q == "SE":
        return (180.0 - a) % 360.0
    if q == "SW":
        return (180.0 + a) % 360.0
    if q == "NW":
        return (360.0 - a) % 360.0
    return a % 360.0


def az_to_rumo(az):
    az = az % 360.0
    if az <= 90.0:
        return "NE", az
    if az <= 180.0:
        return "SE", 180.0 - az
    if az <= 270.0:
        return "SW", az - 180.0
    return "NW", 360.0 - az


def polar(p, az, dist):
    a = math.radians(az)
    return p[0] + dist * math.sin(a), p[1] + dist * math.cos(a)


def azimuth(p1, p2):
    return math.degrees(math.atan2(p2[0] - p1[0], p2[1] - p1[1])) % 360.0


def area_gauss(pts):
    n = len(pts)
    if n < 3:
        return 0.0
    s = 0.0
    for i in range(n):
        x1, y1 = pts[i][0], pts[i][1]
        x2, y2 = pts[(i + 1) % n][0], pts[(i + 1) % n][1]
        s += x1 * y2 - x2 * y1
    return s / 2.0


def perimeter_of(pts, closed=True):
    if len(pts) < 2:
        return 0.0
    seq = list(pts) + ([pts[0]] if closed else [])
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(seq, seq[1:]))


@dataclass
class Element:
    kind: str = "az"
    angle: float = 0.0
    dist: float = 0.0
    quad: str = ""
    side: str = ""
    radius: float = 0.0
    develop: float = 0.0
    coord: tuple | None = None
    vertex: str = ""
    confront: str = ""
    raw: str = ""


@dataclass
class Restitution:
    points: list = field(default_factory=list)
    legs: list = field(default_factory=list)
    arcs: list = field(default_factory=list)
    perimeter: float = 0.0
    area: float = 0.0
    closure: tuple = (0.0, 0.0)
    linear_error: float = 0.0
    precision: float = 0.0
    angular_error: float = 0.0
    internal_sum: float = 0.0
    closed: bool = False
    warnings: list = field(default_factory=list)


def curve_geometry(start, tangent_az, radius, develop, side):
    """Arco circular: retorna (endpoint, nova_tangente, amostras, corda, delta)."""
    R = abs(float(radius))
    L = abs(float(develop))
    if R <= 1e-9 or L <= 1e-9:
        return start, tangent_az, [start], 0.0, 0.0
    sgn = 1.0 if str(side).upper().startswith("D") else -1.0
    delta = math.degrees(L / R) * sgn
    chord = 2.0 * R * math.sin(math.radians(abs(delta) / 2.0))
    chord_az = (tangent_az + delta / 2.0) % 360.0
    end = polar(start, chord_az, chord)
    a0 = math.radians(tangent_az)
    cx = start[0] + sgn * R * math.cos(a0)
    cy = start[1] - sgn * R * math.sin(a0)
    ang0 = math.atan2(start[1] - cy, start[0] - cx)
    steps = max(4, int(abs(delta) / 3.0) + 1)
    pts = []
    for k in range(steps + 1):
        ang = ang0 + sgn * math.radians(abs(delta)) * k / steps
        pts.append((cx + R * math.cos(ang), cy + R * math.sin(ang)))
    return end, (tangent_az + delta) % 360.0, pts, chord, abs(delta)


def restitute(start, elements, start_az=None, sense="CCW", close_to=None,
              names=None, closed=True) -> Restitution:
    """Reconstroi perimetro. kind: az|rumo|defl|int|ext|curve|coord.

    int: az_vante = az_re + 180 + interno (percurso CCW); CW inverte o sinal.
    ext: az_vante = az_re + 180 - externo (CCW).
    defl: az_vante = az_re + deflexao (D positiva, E negativa).
    """
    res = Restitution()
    pt = (float(start[0]), float(start[1]))
    res.points.append(((names[0] if names else "V0"), pt[0], pt[1]))
    az = float(start_az) if start_az is not None else None
    internal = []
    sgn = 1.0 if str(sense).upper() == "CCW" else -1.0
    for i, el in enumerate(elements):
        nm = el.vertex or (names[i + 1] if names and i + 1 < len(names) else "V" + str(i + 1))
        if el.kind == "coord" and el.coord is not None:
            pt = (float(el.coord[0]), float(el.coord[1]))
            res.points.append((nm, pt[0], pt[1]))
            res.warnings.append("Vertice " + nm + " por coordenada (amarração).")
            continue
        if el.kind == "curve":
            if az is None:
                res.warnings.append("Curva sem tangente de entrada; ignorada.")
                continue
            end, az2, samples, chord, delta = curve_geometry(pt, az, el.radius, el.develop, el.side)
            res.arcs.append(samples)
            res.legs.append({"de": res.points[-1][0], "para": nm, "az": az,
                             "dist": chord, "tipo": "CURVA", "raio": el.radius,
                             "desenv": el.develop, "delta": delta, "lado": el.side,
                             "confront": el.confront})
            res.perimeter += abs(float(el.develop))
            pt, az = end, az2
            res.points.append((nm, pt[0], pt[1]))
            continue
        if el.kind == "az":
            az = float(el.angle) % 360.0
        elif el.kind == "rumo":
            az = rumo_to_az(el.quad, el.angle)
        elif el.kind == "defl":
            if az is None:
                res.warnings.append("Deflexao sem azimute anterior; ignorada.")
                continue
            az = (az + (float(el.angle) if str(el.side).upper().startswith("D")
                        else -float(el.angle))) % 360.0
        elif el.kind in ("int", "ext"):
            if az is None:
                res.warnings.append("Angulo sem azimute anterior; ignorado.")
                continue
            if el.kind == "int":
                internal.append(float(el.angle))
                az = (az + 180.0 + sgn * float(el.angle)) % 360.0
            else:
                internal.append(360.0 - float(el.angle))
                az = (az + 180.0 - sgn * float(el.angle)) % 360.0
        if az is None:
            res.warnings.append("Elemento " + str(i + 1) + " sem direcao definida.")
            continue
        d = abs(float(el.dist))
        if d <= 1e-12:
            res.warnings.append("Distancia zero no elemento " + str(i + 1) + ".")
        nxt = polar(pt, az, d)
        res.legs.append({"de": res.points[-1][0], "para": nm, "az": az, "dist": d,
                         "tipo": el.kind.upper(), "confront": el.confront})
        res.perimeter += d
        pt = nxt
        res.points.append((nm, pt[0], pt[1]))
    xy = [(p[1], p[2]) for p in res.points]
    res.closed = bool(closed)
    target = None
    if close_to is not None:
        target = (float(close_to[0]), float(close_to[1]))
    elif closed and len(xy) > 2:
        target = xy[0]
    if target is not None and len(xy) > 1:
        res.closure = (xy[-1][0] - target[0], xy[-1][1] - target[1])
        res.linear_error = math.hypot(*res.closure)
        res.precision = (res.perimeter / res.linear_error) if res.linear_error > 1e-9 else 0.0
    if closed and len(xy) > 2:
        body = xy[:-1] if math.hypot(xy[-1][0] - xy[0][0], xy[-1][1] - xy[0][1]) < 1e-6 else xy
        res.area = abs(area_gauss(body))
        if internal and len(internal) >= 3:
            res.internal_sum = sum(internal)
            res.angular_error = res.internal_sum - (len(internal) - 2) * 180.0
    return res


TOL_PRESETS = {
    "Urbano (conferencia)": {"linear": 0.10, "angular_sec": 60.0, "precisao": 10000.0},
    "Rural artificial": {"linear": 0.50, "angular_sec": 120.0, "precisao": 5000.0},
    "Rural natural": {"linear": 3.00, "angular_sec": 300.0, "precisao": 2000.0},
    "Matricula antiga (rumos)": {"linear": 5.00, "angular_sec": 600.0, "precisao": 500.0},
}


def diagnose(res, preset="Urbano (conferencia)", tol=None):
    t = dict(TOL_PRESETS.get(preset, TOL_PRESETS["Urbano (conferencia)"]))
    if tol:
        t.update(tol)
    ok_lin = res.linear_error <= t["linear"]
    ok_ang = abs(res.angular_error) * 3600.0 <= t["angular_sec"] if res.angular_error else True
    ok_pre = (res.precision == 0.0) or (res.precision >= t["precisao"])
    veredicto = "FECHA" if (ok_lin and ok_ang and ok_pre) else "NAO FECHA"
    return {"preset": preset, "tol": t, "ok_linear": ok_lin, "ok_angular": ok_ang,
            "ok_precisao": ok_pre, "veredicto": veredicto,
            "erro_linear": res.linear_error, "erro_angular": res.angular_error,
            "precisao_1_N": res.precision, "perimetro": res.perimeter,
            "area_m2": res.area, "area_ha": res.area / 10000.0,
            "vertices": len(res.points), "avisos": list(res.warnings)}