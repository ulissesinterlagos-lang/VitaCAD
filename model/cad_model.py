"""VitaCAD - Model geometrico puro (NAO importa Qt)."""
from __future__ import annotations

import copy
import itertools
import math
from dataclasses import dataclass, field

from model import dimension as dim_mod
from model import geom
from model import hatch as hatch_mod

Point = tuple[float, float]


@dataclass
class Entity:
    id: int
    kind: str
    points: list[Point] = field(default_factory=list)
    radius: float = 0.0
    closed: bool = False
    layer: str = "0"
    pattern: str = "LINES"
    hatch_angle: float = 45.0
    hatch_spacing: float = 5.0
    text: str = ""
    height: float = 5.0
    rotation: float = 0.0
    dim_kind: str = "aligned"


class CADModel:
    def __init__(self) -> None:
        self._ids = itertools.count(1)
        self.entities: dict[int, Entity] = {}
        self.layers: list[str] = ["0", "CONSTRUCAO"]
        self.current_layer: str = "0"

    def _add(self, kind, pts, radius=0.0, closed=False) -> int:
        eid = next(self._ids)
        self.entities[eid] = Entity(eid, kind, [(float(x), float(y)) for x, y in pts],
                                    float(radius), closed, self.current_layer)
        return eid

    def line(self, p1, p2):
        return self._add("line", [p1, p2])

    def circle(self, c, r):
        return self._add("circle", [c], r)

    def polyline(self, pts, closed=False):
        return self._add("polyline", pts, closed=closed)

    def rect(self, p1, p2):
        x1, y1 = p1
        x2, y2 = p2
        return self.polyline([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], closed=True)

    def arc(self, p1, p2, p3):
        return self._add("arc", [p1, p2, p3])

    def arc_points(self, e, n=32):
        return geom.arc_samples(e.points[0], e.points[1], e.points[2], n)

    def text(self, pos, string, height=5.0, rotation=0.0):
        eid = self._add("text", [pos])
        e = self.entities[eid]
        e.text, e.height, e.rotation = str(string), float(height), float(rotation)
        return eid

    def hatch(self, boundary, pattern="LINES", angle=45.0, spacing=5.0):
        eid = self._add("hatch", boundary, closed=True)
        e = self.entities[eid]
        e.pattern, e.hatch_angle, e.hatch_spacing = pattern, float(angle), float(spacing)
        return eid

    def hatch_from(self, boundary_id, pattern="LINES", angle=45.0, spacing=5.0):
        e = self.entities.get(boundary_id)
        if e is None:
            return None
        if e.kind == "circle":
            pts = hatch_mod.circle_polygon(e.points[0], e.radius)
        elif e.kind == "polyline" and e.closed and len(e.points) >= 3:
            pts = list(e.points)
        else:
            return None
        return self.hatch(pts, pattern, angle, spacing)

    def dimension(self, kind, p1, p2, q, value):
        eid = self._add("dimension", [p1, p2, q])
        e = self.entities[eid]
        e.dim_kind = kind
        e.height = max(1.0, abs(value) * 0.05)
        e.text = f"{value:.2f}"
        return eid

    def dimension_radial(self, center, pick, radius, diameter=False):
        eid = self._add("dimension", [center, pick], radius=radius)
        e = self.entities[eid]
        e.dim_kind = "diameter" if diameter else "radius"
        e.height = max(1.0, radius * 0.12)
        e.text = f"D{2 * radius:.2f}" if diameter else f"R{radius:.2f}"
        return eid

    def erase(self, ids):
        for i in list(ids):
            self.entities.pop(i, None)

    def translate(self, ids, dx, dy):
        for i in ids:
            e = self.entities.get(i)
            if e:
                e.points = [(x + dx, y + dy) for x, y in e.points]

    def rotate(self, ids, base, deg):
        a = math.radians(deg)
        ca, sa = math.cos(a), math.sin(a)
        bx, by = base
        for i in ids:
            e = self.entities.get(i)
            if e:
                e.points = [(bx + (x - bx) * ca - (y - by) * sa,
                             by + (x - bx) * sa + (y - by) * ca) for x, y in e.points]

    def copy(self, ids, dx, dy):
        new = []
        for i in ids:
            e = self.entities.get(i)
            if e:
                n = copy.deepcopy(e)
                n.id = next(self._ids)
                n.points = [(x + dx, y + dy) for x, y in e.points]
                self.entities[n.id] = n
                new.append(n.id)
        return new

    def mirror(self, ids, p1, p2, erase_source=False):
        new = []
        for i in ids:
            e = self.entities.get(i)
            if not e:
                continue
            n = copy.deepcopy(e)
            n.id = next(self._ids)
            n.points = [geom.reflect_point(pt, p1, p2) for pt in e.points]
            if e.kind == "text":
                n.rotation = -e.rotation
            self.entities[n.id] = n
            new.append(n.id)
        if erase_source:
            self.erase(ids)
        return new

    def offset(self, ids, dist, side):
        new = []
        for i in ids:
            e = self.entities.get(i)
            if not e:
                continue
            if e.kind == "circle":
                cx, cy = e.points[0]
                dc = math.hypot(side[0] - cx, side[1] - cy)
                nr = e.radius + dist if dc > e.radius else e.radius - dist
                if nr > 1e-9:
                    n = copy.deepcopy(e)
                    n.id = next(self._ids)
                    n.radius = nr
                    self.entities[n.id] = n
                    new.append(n.id)
            elif e.kind == "line":
                a, b = e.points
                nrm = geom.seg_normal(a, b, side)
                if nrm == (0.0, 0.0):
                    continue
                n = copy.deepcopy(e)
                n.id = next(self._ids)
                n.points = [(a[0] + nrm[0] * dist, a[1] + nrm[1] * dist),
                            (b[0] + nrm[0] * dist, b[1] + nrm[1] * dist)]
                self.entities[n.id] = n
                new.append(n.id)
            elif e.kind in ("polyline", "arc"):
                pts = e.points if e.kind == "polyline" else self.arc_points(e)
                np = self._offset_polyline(pts, dist, side, e.closed)
                if np:
                    n = copy.deepcopy(e)
                    n.id = next(self._ids)
                    n.kind, n.points = "polyline", np
                    self.entities[n.id] = n
                    new.append(n.id)
        return new

    def _offset_polyline(self, pts, dist, side, closed):
        segs = list(zip(pts, pts[1:]))
        if closed and len(pts) > 2:
            segs.append((pts[-1], pts[0]))
        if not segs:
            return None
        lines = []
        for a, b in segs:
            nrm = geom.seg_normal(a, b, side)
            if nrm == (0.0, 0.0):
                return None
            lines.append(((a[0] + nrm[0] * dist, a[1] + nrm[1] * dist),
                          (b[0] + nrm[0] * dist, b[1] + nrm[1] * dist)))
        if closed:
            m = len(lines)
            return [geom.line_intersect(lines[i], lines[(i + 1) % m]) or lines[i][1]
                    for i in range(m)]
        out = [lines[0][0]]
        for i in range(len(lines) - 1):
            out.append(geom.line_intersect(lines[i], lines[i + 1]) or lines[i][1])
        out.append(lines[-1][1])
        return out

    def _as_polyline_points(self, e):
        if e.kind in ("line", "polyline"):
            return list(e.points)
        if e.kind == "arc":
            return self.arc_points(e)
        return []

    def trim(self, picked_id, click, cutting_ids) -> bool:
        e = self.entities.get(picked_id)
        if not e:
            return False
        pts = self._as_polyline_points(e)
        if len(pts) < 2:
            return False
        params = geom.polyline_params(pts)
        total = params[-1]
        if total <= 1e-9:
            return False
        cuts = []
        for cid in cutting_ids:
            ce = self.entities.get(cid)
            if not ce or cid == picked_id:
                continue
            for ca, cb in self.segments(ce):
                for i in range(len(pts) - 1):
                    hit = geom.seg_intersect(pts[i], pts[i + 1], ca, cb)
                    if hit:
                        _, t, _u = hit
                        cuts.append(params[i] + t * (params[i + 1] - params[i]))
        cuts = sorted({round(c, 9) for c in cuts if 1e-9 < c < total - 1e-9})
        if not cuts:
            return False
        s_click = geom.nearest_param(pts, params, click)
        bounds = [0.0] + cuts + [total]
        idx = 0
        for i in range(len(bounds) - 1):
            if bounds[i] <= s_click <= bounds[i + 1]:
                idx = i
                break
        lo, hi = bounds[idx], bounds[idx + 1]
        pieces = []
        if lo > 1e-9:
            pieces.append(self._sub_polyline(pts, params, 0.0, lo))
        if hi < total - 1e-9:
            pieces.append(self._sub_polyline(pts, params, hi, total))
        self.erase([picked_id])
        for pc in pieces:
            if len(pc) >= 2:
                self._add("line" if len(pc) == 2 else "polyline", pc)
        return True

    def _sub_polyline(self, pts, params, s0, s1):
        out = [geom.point_at(pts, params, s0)]
        out += [pts[i] for i in range(len(pts)) if s0 < params[i] < s1]
        out.append(geom.point_at(pts, params, s1))
        cleaned = [out[0]]
        for p in out[1:]:
            if math.hypot(p[0] - cleaned[-1][0], p[1] - cleaned[-1][1]) > 1e-9:
                cleaned.append(p)
        return cleaned

    def extend(self, picked_id, click, boundary_ids) -> bool:
        e = self.entities.get(picked_id)
        if not e or e.kind not in ("line", "polyline"):
            return False
        pts = list(e.points)
        if len(pts) < 2:
            return False
        d0 = math.hypot(click[0] - pts[0][0], click[1] - pts[0][1])
        d1 = math.hypot(click[0] - pts[-1][0], click[1] - pts[-1][1])
        if d0 <= d1:
            t = self._ray_nearest(pts[0], (pts[0][0] - pts[1][0], pts[0][1] - pts[1][1]), boundary_ids)
            if t is None:
                return False
            pts[0] = t
        else:
            t = self._ray_nearest(pts[-1], (pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]), boundary_ids)
            if t is None:
                return False
            pts[-1] = t
        e.points = pts
        return True

    def _ray_nearest(self, origin, direction, boundary_ids):
        ox, oy = origin
        dx, dy = direction
        L = math.hypot(dx, dy)
        if L < 1e-12:
            return None
        dx, dy = dx / L, dy / L
        far = (ox + dx * 1e9, oy + dy * 1e9)
        best, best_t = None, float("inf")
        for bid in boundary_ids:
            be = self.entities.get(bid)
            if not be:
                continue
            for ba, bb in self.segments(be):
                hit = geom.seg_intersect(origin, far, ba, bb)
                if hit:
                    pt, t, _u = hit
                    if 1e-9 < t < best_t:
                        best_t, best = t, pt
        return best

    def contains(self, e, p) -> bool:
        if e.kind == "circle":
            cx, cy = e.points[0]
            return math.hypot(p[0] - cx, p[1] - cy) <= e.radius
        if e.kind == "polyline" and e.closed and len(e.points) >= 3:
            return hatch_mod.point_in_polygon(p, e.points)
        return False

    def boundary_at(self, p):
        best, best_area = None, float("inf")
        for eid, e in self.entities.items():
            if e.kind == "hatch" or not self.contains(e, p):
                continue
            x1, y1, x2, y2 = self.bbox(e)
            area = max(1e-12, (x2 - x1) * (y2 - y1))
            if area < best_area:
                best, best_area = eid, area
        return best

    def bbox(self, e):
        if e.kind == "circle":
            (cx, cy), r = e.points[0], e.radius
            return cx - r, cy - r, cx + r, cy + r
        if e.kind == "text":
            x, y = e.points[0]
            w = 0.62 * e.height * max(1, len(e.text))
            return x, y - e.height, x + w, y
        if e.kind == "arc":
            pts = self.arc_points(e)
        elif e.kind == "dimension":
            pts = []
            for pr in dim_mod.primitives(e):
                pts.extend(pr.points)
            pts = pts or list(e.points)
        else:
            pts = e.points
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        return min(xs), min(ys), max(xs), max(ys)

    def bounds(self):
        if not self.entities:
            return None
        b = [self.bbox(e) for e in self.entities.values()]
        return min(v[0] for v in b), min(v[1] for v in b), max(v[2] for v in b), max(v[3] for v in b)

    def select(self, rect, crossing=False):
        x1, y1, x2, y2 = rect
        x1, x2 = sorted((x1, x2))
        y1, y2 = sorted((y1, y2))
        out = []
        for eid, e in self.entities.items():
            bx1, by1, bx2, by2 = self.bbox(e)
            if crossing:
                if not (bx2 < x1 or bx1 > x2 or by2 < y1 or by1 > y2):
                    out.append(eid)
            elif bx1 >= x1 and bx2 <= x2 and by1 >= y1 and by2 <= y2:
                out.append(eid)
        return out

    def segments(self, e):
        if e.kind == "line":
            yield e.points[0], e.points[1]
        elif e.kind == "polyline":
            pts = e.points
            yield from zip(pts, pts[1:])
            if e.closed and len(pts) > 2:
                yield pts[-1], pts[0]
        elif e.kind == "arc":
            pts = self.arc_points(e)
            yield from zip(pts, pts[1:])
        elif e.kind == "hatch":
            pts = e.points
            yield from zip(pts, pts[1:] + pts[:1])
        elif e.kind == "dimension":
            for pr in dim_mod.primitives(e):
                if pr.kind == "line":
                    yield pr.points[0], pr.points[1]

    def distance(self, e, p):
        if e.kind == "circle":
            cx, cy = e.points[0]
            return abs(math.hypot(p[0] - cx, p[1] - cy) - e.radius)
        if e.kind == "text":
            x1, y1, x2, y2 = self.bbox(e)
            if x1 <= p[0] <= x2 and y1 <= p[1] <= y2:
                return 0.0
            c = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
            return min(geom.seg_distance(p, a, b) for a, b in zip(c, c[1:] + c[:1]))
        return min((geom.seg_distance(p, a, b) for a, b in self.segments(e)), default=1e18)

    def pick(self, p, tol):
        best, bd = None, tol
        for eid, e in self.entities.items():
            d = self.distance(e, p)
            if d <= bd:
                best, bd = eid, d
        return best

    def snap_points(self, e):
        if e.kind == "circle":
            cx, cy = e.points[0]
            r = e.radius
            yield "center", (cx, cy)
            for q in ((cx + r, cy), (cx - r, cy), (cx, cy + r), (cx, cy - r)):
                yield "quadrant", q
            return
        if e.kind == "arc":
            pts = self.arc_points(e)
            yield "endpoint", pts[0]
            yield "endpoint", pts[-1]
            for a, b in zip(pts, pts[1:]):
                yield "midpoint", ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
            return
        if e.kind in ("text", "dimension"):
            for pt in e.points:
                yield "endpoint", pt
            return
        for a, b in self.segments(e):
            yield "endpoint", a
            yield "endpoint", b
            yield "midpoint", ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)

    def snapshot(self):
        return copy.deepcopy(self.entities)

    def restore(self, snap):
        self.entities = copy.deepcopy(snap)
