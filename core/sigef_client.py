"""VitaCAD FASE 3 - integracao SIGEF/ONR em modo OFFLINE-FIRST.

Nenhuma chamada de rede acontece sem allow_network=True E endpoint configurado
E (quando exigido) certificado. O fluxo padrao e: gerar pacote -> usuario
submete no portal -> importar resposta.
"""
from __future__ import annotations

import json
import os
import time
import uuid
from dataclasses import asdict, dataclass, field

NL = chr(10)


@dataclass
class Job:
    id: str
    kind: str
    target: str
    payload: dict = field(default_factory=dict)
    status: str = "PENDENTE"
    created: float = 0.0
    updated: float = 0.0
    response_path: str = ""
    note: str = ""


class JobQueue:
    def __init__(self):
        self.jobs: dict[str, Job] = {}
        self.path = ""

    def add(self, kind, target, payload, note=""):
        j = Job(id=uuid.uuid4().hex[:12], kind=kind, target=target,
                payload=payload, created=time.time(), updated=time.time(), note=note)
        self.jobs[j.id] = j
        return j

    def mark(self, jid, status, response_path="", note=""):
        j = self.jobs.get(jid)
        if j is None:
            return False
        j.status = status
        j.updated = time.time()
        if response_path:
            j.response_path = response_path
        if note:
            j.note = note
        return True

    def list(self, status=None):
        out = [j for j in self.jobs.values() if status is None or j.status == status]
        return sorted(out, key=lambda j: -j.created)

    def save(self, path):
        data = {"version": 1, "jobs": [asdict(j) for j in self.jobs.values()]}
        with open(path, "wb") as fh:
            fh.write(json.dumps(data, ensure_ascii=False, indent=1).encode("utf-8"))
        self.path = str(path)
        return len(self.jobs)

    def load(self, path, merge=False):
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if not merge:
            self.jobs.clear()
        for d in data.get("jobs", []):
            j = Job(**{k: v for k, v in d.items() if k in Job.__dataclass_fields__})
            self.jobs[j.id] = j
        self.path = str(path)
        return len(self.jobs)

    def report(self):
        L = ["FILA DE INTEGRACAO SIGEF / ONR", "=" * 32, "",
             "ID,Tipo,Alvo,Status,Criado,Resposta"]
        for j in self.list():
            L.append(",".join([j.id, j.kind, j.target, j.status,
                               time.strftime("%Y-%m-%d %H:%M", time.localtime(j.created)),
                               j.response_path or "-"]))
        L.append("")
        L.append("Total: " + str(len(self.jobs)))
        return NL.join(L) + NL


def build_sigef_job(parcel, zone=0):
    from model.sig_advanced import onr_payload
    return {"operacao": "CERTIFICACAO_PARCELA", "portal": "SIGEF/INCRA",
            "pacote": onr_payload(parcel, zone or parcel.zone),
            "instrucoes": "Submeter a planilha .ODS gerada pelo VitaCAD no portal "
                          "SIGEF autenticado; depois importar a resposta."}


def build_onr_job(parcel, zone=0):
    from model.sig_advanced import onr_payload
    return {"operacao": "ENVIO_GEO_RIB_SAEC", "portal": "ONR",
            "pacote": onr_payload(parcel, zone or parcel.zone),
            "instrucoes": "Envio exige certificado digital e credenciamento ONR. "
                          "Use o pacote JSON/XML como carga manual."}


def parse_response(path):
    """Importa resposta do portal: .ods, .csv/.txt, .json, .kml/.kmz, .xml."""
    low = str(path).lower()
    out = {"kind": "", "parcels": [], "raw": ""}
    if low.endswith(".ods"):
        from core.legal_io import read_ods
        sheets = read_ods(path)
        pts = []
        for _n, rows in sheets:
            for row in rows:
                nums = [c for c in row if isinstance(c, float)]
                if len(nums) >= 2 and all(abs(v) > 1000 for v in nums[:2]):
                    pts.append((nums[0], nums[1]))
        out["kind"] = "ODS"
        if len(pts) >= 3:
            out["parcels"].append({"nome": os.path.basename(path), "perimetro": pts})
        return out
    if low.endswith(".json"):
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        out["kind"] = "JSON"
        verts = data.get("vertices") or data.get("parcela", {}).get("vertices", [])
        pts = [(v.get("utm_e", v.get("e", 0.0)), v.get("utm_n", v.get("n", 0.0)))
               for v in verts]
        pts = [p for p in pts if p[0] or p[1]]
        if len(pts) >= 3:
            out["parcels"].append({"nome": data.get("matricula", "JSON"), "perimetro": pts})
        out["raw"] = json.dumps(data, ensure_ascii=False)[:4000]
        return out
    if low.endswith(".kml") or low.endswith(".kmz"):
        from core.legal_io import read_kml
        out["kind"] = "KML"
        for nm, lonlat in read_kml(path):
            out["parcels"].append({"nome": nm, "lonlat": lonlat})
        return out
    from core.legal_io import read_any_text
    txt = read_any_text(path)
    out["kind"] = "TEXTO"
    out["raw"] = txt[:20000]
    try:
        from model.memoparse import parse_memo
        from model.legal import restitute
        start, els, _info = parse_memo(txt)
        if start and els:
            res = restitute(start, els, closed=True)
            out["parcels"].append({"nome": "MEMORIAL",
                                   "perimetro": [(p[1], p[2]) for p in res.points]})
    except Exception:
        pass
    return out


class OnlineClient:
    """Cliente HTTP opcional. Desligado por padrao; exige opt-in explicito."""

    def __init__(self, endpoint="", certfile="", keyfile="", cafile="",
                 allow_network=False, timeout=15.0):
        self.endpoint = endpoint
        self.certfile = certfile
        self.keyfile = keyfile
        self.cafile = cafile
        self.allow_network = bool(allow_network)
        self.timeout = float(timeout)

    def ready(self):
        return bool(self.allow_network and self.endpoint)

    def _ctx(self):
        import ssl
        ctx = ssl.create_default_context(cafile=self.cafile or None)
        if self.certfile:
            ctx.load_cert_chain(self.certfile, self.keyfile or None)
        return ctx

    def request(self, path, data=None, method="GET"):
        if not self.ready():
            raise RuntimeError("cliente online desabilitado: configure endpoint e "
                               "habilite allow_network explicitamente")
        import urllib.request
        url = self.endpoint.rstrip("/") + "/" + str(path).lstrip("/")
        body = None
        headers = {"User-Agent": "VitaCAD/1.0", "Accept": "application/json"}
        if data is not None:
            body = json.dumps(data).encode("utf-8")
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=body, headers=headers, method=method)
        with urllib.request.urlopen(req, timeout=self.timeout, context=self._ctx()) as r:
            return r.read().decode("utf-8", "replace")
