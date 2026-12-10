"""VitaCAD - Proveniencia (Onda 1B): registro de origem de importacoes/geracoes. Sem Qt.

Cada registro: {id: 'P0001', ts, action, method, source, sha256, n, app, note}.
O log vive em model.provenance (lista) e e persistido em <arquivo>.vitameta.json.
As entidades guardam em e.origin o id do registro (importacao) ou 'cmd:<COMANDO>' / 'draw'.
"""
from __future__ import annotations

import datetime
import hashlib
import os

APP = "VitaCAD 1.0"


def now() -> str:
    return datetime.datetime.now().isoformat(timespec="seconds")


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    try:
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
    except OSError:
        return ""
    return h.hexdigest()


def log(model) -> list:
    lst = getattr(model, "provenance", None)
    if lst is None:
        lst = []
        model.provenance = lst
    return lst


def next_id(lst) -> str:
    used = {r.get("id") for r in lst}
    i = len(lst) + 1
    while "P%04d" % i in used:
        i += 1
    return "P%04d" % i


def add(model, action, method="", source="", n=0, note="", with_hash=False) -> dict:
    lst = log(model)
    rec = {"id": next_id(lst), "ts": now(), "action": action, "method": method, "source": source or "",
           "sha256": sha256_file(source) if (with_hash and source) else "", "n": int(n), "app": APP,
           "note": note}
    lst.append(rec)
    return rec


def reset(model) -> None:
    model.provenance = []


def find(model, rec_id):
    return next((r for r in log(model) if r.get("id") == rec_id), None)


def describe(rec) -> str:
    if not rec:
        return "-"
    src = os.path.basename(rec.get("source", "")) if rec.get("source") else ""
    parts = [rec.get("id", "?"), rec.get("ts", ""), rec.get("action", "")]
    if rec.get("method"):
        parts.append(rec["method"])
    if src:
        parts.append(src)
    if rec.get("sha256"):
        parts.append("sha256:" + rec["sha256"][:12])
    return " | ".join(p for p in parts if p)
