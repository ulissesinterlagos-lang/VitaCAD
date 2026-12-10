"""VitaCAD FASE 2 - gabaritos de secao tipo, notas de servico e arruamento."""
from __future__ import annotations

import math

from model.terrain import cross_section, section_areas


def template_points(template, design_z=0.0):
    """template = [(offset, delta_z_ou_rampa)] ; retorna [(offset, z_projeto)]."""
    return [(float(o), design_z + float(dz)) for o, dz in template]


def road_template(lane_width=3.5, lanes=2, cross_slope_pct=-2.0,
                  shoulder=1.0, shoulder_slope_pct=-4.0,
                  cut_ratio=1.0, fill_ratio=1.5, max_talude=8.0):
    """Gabarito simetrico: pista + acostamento + talude (offset, z)."""
    half = lane_width * lanes / 2.0
    zs = half * cross_slope_pct / 100.0
    pts = [(0.0, 0.0), (half, zs)]
    sh = half + shoulder
    pts.append((sh, zs + shoulder * shoulder_slope_pct / 100.0))
    pts.append((sh + max_talude, zs + shoulder * shoulder_slope_pct / 100.0 + max_talude / cut_ratio))
    left = [(-o, z) for o, z in reversed(pts[1:])]
    return left + pts


def design_elevation(template, offset):
    pts = sorted(template)
    if offset <= pts[0][0]:
        return pts[0][1]
    if offset >= pts[-1][0]:
        return pts[-1][1]
    for (o1, z1), (o2, z2) in zip(pts, pts[1:]):
        if o1 <= offset <= o2 and abs(o2 - o1) > 1e-12:
            f = (offset - o1) / (o2 - o1)
            return z1 + f * (z2 - z1)
    return 0.0


def section_volumes(samples, template, grade_z):
    """Integra corte/aterro contra o gabarito (nao apenas cota constante)."""
    cut = fill = 0.0
    for (o1, z1), (o2, z2) in zip(samples, samples[1:]):
        w = o2 - o1
        if w <= 0:
            continue
        d1 = z1 - (grade_z + design_elevation(template, o1))
        d2 = z2 - (grade_z + design_elevation(template, o2))
        if d1 * d2 >= 0:
            ar = (abs(d1) + abs(d2)) / 2.0 * w
            if d1 >= 0:
                cut += ar
            else:
                fill += ar
        else:
            f = d1 / (d1 - d2)
            a1 = abs(d1) / 2.0 * w * f
            a2 = abs(d2) / 2.0 * w * (1 - f)
            if d1 > 0:
                cut += a1
                fill += a2
            else:
                fill += a1
                cut += a2
    return cut, fill


def road_earthwork(tin, axis, step=20.0, width=20.0, grade_start=100.0,
                   grade_pct=0.0, template=None):
    template = template or road_template()
    rows = []
    acc = 0.0
    for i in range(len(axis) - 1):
        a, b = axis[i], axis[i + 1]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 1e-9:
            continue
        az = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        n = max(1, int(L / step))
        for k in range(n + 1):
            f = k / n
            cx, cy = a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1])
            st = acc + f * L
            samples = cross_section(tin, (cx, cy), az, width, max(0.5, width / 20.0))
            if len(samples) < 2:
                continue
            gz = grade_start + grade_pct / 100.0 * st
            cut, fill = section_volumes(samples, template, gz)
            rows.append({"estaca": st, "x": cx, "y": cy, "greide": gz,
                         "corte_m2": cut, "aterro_m2": fill, "samples": samples})
        acc += L
    rows.sort(key=lambda r: r["estaca"])
    vc = vf = 0.0
    trechos = []
    for r1, r2 in zip(rows, rows[1:]):
        d = r2["estaca"] - r1["estaca"]
        if d <= 0:
            continue
        mc = (r1["corte_m2"] + r2["corte_m2"]) / 2.0 * d
        mf = (r1["aterro_m2"] + r2["aterro_m2"]) / 2.0 * d
        vc += mc
        vf += mf
        trechos.append((r1["estaca"], r2["estaca"], d, mc, mf))
    return {"secoes": rows, "trechos": trechos, "corte": vc, "aterro": vf,
            "saldo": vc - vf, "template": template}


def service_note(res, title="NOTA DE SERVICO - TERRAPLANAGEM"):
    L = [title, "=" * len(title), ""]
    L.append("Estaca,Greide,Corte_m2,Aterro_m2")
    for r in res["secoes"]:
        L.append(f"{r['estaca']:.2f},{r['greide']:.3f},{r['corte_m2']:.3f},{r['aterro_m2']:.3f}")
    L.append("")
    L.append("Trecho_ini,Trecho_fim,Dist,Corte_m3,Aterro_m3")
    for s1, s2, d, mc, mf in res["trechos"]:
        L.append(f"{s1:.2f},{s2:.2f},{d:.2f},{mc:.3f},{mf:.3f}")
    L.append("")
    L.append(f"TOTAL CORTE  = {res['corte']:.3f} m3")
    L.append(f"TOTAL ATERRO = {res['aterro']:.3f} m3")
    L.append(f"SALDO        = {res['saldo']:.3f} m3")
    return chr(10).join(L) + chr(10)
