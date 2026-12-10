"""VitaCAD LEGAL - SIG cartorial: mosaico registral persistido em JSON."""
from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field

from model.topology import area, bbox, inside, overlap


@dataclass
class Parcel:
    matricula: str = ""
    transcricao: str = ""
    proprietario: str = ""
    logradouro: str = ""
    quadra: str = ""
    lote: str = ""
    codigo_incra: str = ""
    municipio: str = ""
    uf: str = ""
    natureza: str = "URBANO"
    datum: str = "SIRGAS2000"
    zone: int = 0
    area_m2: float = 0.0
    perimeter: list = field(default_factory=list)
    confrontantes: list = field(default_factory=list)
    notes: str = ""
    entity_id: int = 0

    def label(self):
        return self.matricula or self.transcricao or self.codigo_incra or "(sem id)"


class Registry:
    def __init__(self):
        self.parcels: dict[str, Parcel] = {}
        self.path = ""

    def put(self, p: Parcel):
        key = p.label()
        if not p.area_m2 and len(p.perimeter) >= 3:
            p.area_m2 = area(p.perimeter)
        self.parcels[key] = p
        return key

    def remove(self, key):
        return self.parcels.pop(key, None) is not None

    def get(self, key):
        return self.parcels.get(key)

    def keys(self):
        return sorted(self.parcels)

    def search(self, text="", field_name=""):
        q = str(text).strip().upper()
        out = []
        for k in self.keys():
            p = self.parcels[k]
            if not q:
                out.append(p)
                continue
            hay = [p.matricula, p.transcricao, p.proprietario, p.logradouro,
                   p.quadra, p.lote, p.codigo_incra, p.municipio, p.notes]
            if field_name:
                hay = [str(getattr(p, field_name, ""))]
            if any(q in str(h).upper() for h in hay):
                out.append(p)
        return out

    def at_point(self, xy):
        return [p for p in self.parcels.values()
                if len(p.perimeter) >= 3 and inside(xy, p.perimeter)]

    def neighbors(self, key, tol=0.5):
        p = self.parcels.get(key)
        if p is None or len(p.perimeter) < 3:
            return []
        x0, y0, x1, y1 = bbox(p.perimeter)
        out = []
        for k, q in self.parcels.items():
            if k == key or len(q.perimeter) < 3:
                continue
            a0, b0, a1, b1 = bbox(q.perimeter)
            if a1 < x0 - tol or a0 > x1 + tol or b1 < y0 - tol or b0 > y1 + tol:
                continue
            ov = overlap(p.perimeter, q.perimeter)
            if ov.intersects or ov.crossings:
                out.append((k, ov.area, len(ov.crossings)))
        return out

    def stats(self):
        tot = sum(p.area_m2 for p in self.parcels.values())
        urb = sum(1 for p in self.parcels.values() if p.natureza.upper() == "URBANO")
        return {"imoveis": len(self.parcels), "area_total_m2": tot,
                "area_total_ha": tot / 10000.0, "urbanos": urb,
                "rurais": len(self.parcels) - urb}

    def save(self, path):
        data = {"version": 1, "parcels": [asdict(p) for p in self.parcels.values()]}
        tmp = str(path) + ".tmp"
        with open(tmp, "wb") as fh:
            fh.write(json.dumps(data, ensure_ascii=False, indent=1).encode("utf-8"))
        os.replace(tmp, path)
        self.path = str(path)
        return len(self.parcels)

    def load(self, path, merge=False):
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if not merge:
            self.parcels.clear()
        n = 0
        for d in data.get("parcels", []):
            p = Parcel(**{k: v for k, v in d.items() if k in Parcel.__dataclass_fields__})
            self.put(p)
            n += 1
        self.path = str(path)
        return n
