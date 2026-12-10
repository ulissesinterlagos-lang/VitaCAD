"""VitaCAD FASE 2 DIMENSOR - retificacao assistida de matricula e ajuste geometrico."""
from __future__ import annotations

import math

from model.cad_tools import align_transform, apply_transform


def _az(a, b):
    return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 360.0


def _d(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


def _dms(v):
    s = "-" if v < 0 else ""
    v = abs(v)
    d = int(v)
    mf = (v - d) * 60.0
    m = int(mf)
    sec = (mf - m) * 60.0
    return s + str(d) + chr(176) + str(m).zfill(2) + "'" + f"{sec:05.2f}" + chr(34)


def side_table(poly):
    n = len(poly)
    rows = []
    for i in range(n):
        j = (i + 1) % n
        rows.append({"i": i, "de": "V" + str(i + 1), "para": "V" + str(j + 1),
                     "az": _az(poly[i], poly[j]), "dist": _d(poly[i], poly[j])})
    return rows


def compare_perimeters(desc_poly, surv_poly, tol_lin=0.10, tol_ang_deg=0.05):
    """Compara descricao tabular (A) x levantamento (B), lado a lado por indice."""
    A = side_table(desc_poly)
    B = side_table(surv_poly)
    n = max(len(A), len(B))
    rows = []
    worst_d = worst_a = 0.0
    for k in range(n):
        a = A[k] if k < len(A) else None
        b = B[k] if k < len(B) else None
        dd = (b["dist"] - a["dist"]) if (a and b) else None
        da = None
        if a and b:
            da = ((b["az"] - a["az"] + 180.0) % 360.0) - 180.0
            worst_d = max(worst_d, abs(dd))
            worst_a = max(worst_a, abs(da))
        rows.append({"lado": k + 1,
                     "az_desc": a["az"] if a else None,
                     "d_desc": a["dist"] if a else None,
                     "az_lev": b["az"] if b else None,
                     "d_lev": b["dist"] if b else None,
                     "dd": dd, "da": da,
                     "ok": (dd is not None and abs(dd) <= tol_lin and abs(da) <= tol_ang_deg)})
    area_a = _area(desc_poly)
    area_b = _area(surv_poly)
    verdict = "COMPATIVEL" if (worst_d <= tol_lin and worst_a <= tol_ang_deg
                               and len(A) == len(B)) else "DIVERGENTE"
    return {"rows": rows, "worst_dist": worst_d, "worst_ang": worst_a,
            "area_desc": area_a, "area_lev": area_b, "delta_area": area_b - area_a,
            "verdict": verdict, "n_desc": len(A), "n_lev": len(B)}


def _area(pts):
    n = len(pts)
    if n < 3:
        return 0.0
    s = 0.0
    for i in range(n):
        x1, y1 = pts[i][0], pts[i][1]
        x2, y2 = pts[(i + 1) % n][0], pts[(i + 1) % n][1]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2.0


def fit_vertices(desc_poly, surv_poly, tol=0.50, allow_scale=False):
    """Casa vertices homologo por proximidade e calcula transformacao de encaixe."""
    src, dst, pairs = [], [], []
    for i, p in enumerate(desc_poly):
        best, bd = None, 1e18
        for j, q in enumerate(surv_poly):
            d = _d(p, q)
            if d < bd:
                best, bd = j, d
        if best is not None and bd <= tol:
            src.append(p)
            dst.append(surv_poly[best])
            pairs.append((i, best, bd))
    if len(src) < 2:
        return None
    par = align_transform(src, dst, allow_scale)
    if par is None:
        return None
    par["pairs"] = pairs
    par["n_pairs"] = len(pairs)
    return par


def apply_fit(poly, par):
    return apply_transform(poly, par)


def rectification_report(cmp_res, fit=None, title="RETIFICACAO DE MATRICULA"):
    L = [title, "=" * len(title), ""]
    L.append("Veredicto: " + cmp_res["verdict"])
    L.append("Lados descricao: " + str(cmp_res["n_desc"])
             + " | lados levantamento: " + str(cmp_res["n_lev"]))
    L.append("Area descricao: " + f"{cmp_res['area_desc']:.3f}" + " m2")
    L.append("Area levantamento: " + f"{cmp_res['area_lev']:.3f}" + " m2")
    L.append("Diferenca de area: " + f"{cmp_res['delta_area']:.3f}" + " m2")
    L.append("Maior desvio linear: " + f"{cmp_res['worst_dist']:.4f}" + " m")
    L.append("Maior desvio angular: " + _dms(cmp_res["worst_ang"]))
    L.append("")
    L.append("Lado,Az_desc,Dist_desc,Az_lev,Dist_lev,dDist_m,dAng,Situacao")
    for r in cmp_res["rows"]:
        az_a = _dms(r["az_desc"]) if r["az_desc"] is not None else "-"
        az_b = _dms(r["az_lev"]) if r["az_lev"] is not None else "-"
        da = _dms(r["da"]) if r["da"] is not None else "-"
        dd = f"{r['dd']:.4f}" if r["dd"] is not None else "-"
        L.append(str(r["lado"]) + "," + az_a + ","
                 + (f"{r['d_desc']:.3f}" if r["d_desc"] is not None else "-") + ","
                 + az_b + ","
                 + (f"{r['d_lev']:.3f}" if r["d_lev"] is not None else "-") + ","
                 + dd + "," + da + "," + ("OK" if r["ok"] else "DIVERGE"))
    if fit:
        L.append("")
        L.append("AJUSTE GEOMETRICO (encaixe por vertices homologo)")
        L.append("Pares usados: " + str(fit["n_pairs"]))
        L.append("Translacao dX=" + f"{fit['tx']:.4f}" + " dY=" + f"{fit['ty']:.4f}")
        L.append("Rotacao: " + _dms(fit["rotation_deg"]))
        L.append("Escala: " + f"{fit['scale']:.9f}")
        L.append("RMS: " + f"{fit['rms']:.4f}" + " m")
    L.append("")
    L.append("AVISO: parecer preliminar. A retificacao exige analise do oficial "
             + "e observancia do principio da especialidade objetiva.")
    return chr(10).join(L) + chr(10)
