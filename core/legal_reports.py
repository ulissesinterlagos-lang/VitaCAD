"""VitaCAD LEGAL - relatorios: memorial, roteiro, fechamento, sobreposicao,
laudo comparativo, desmembramento. Sem Qt."""
from __future__ import annotations

import math

from model.legal import az_to_rumo, azimuth, dms

NL = chr(10)


def _t(s):
    return s + NL + "=" * max(8, len(s)) + NL


def _br(v, dec=3):
    return format(float(v), "." + str(dec) + "f").replace(".", ",")


def memorial(parcel, tabular=False, confrontantes=None):
    pts = parcel.perimeter
    if len(pts) < 3:
        return "Perimetro insuficiente."
    conf = confrontantes or parcel.confrontantes or []
    n = len(pts)
    head = ["MEMORIAL DESCRITIVO", "",
            "Matricula: " + (parcel.matricula or "-"),
            "Proprietario: " + (parcel.proprietario or "-"),
            "Municipio/UF: " + (parcel.municipio or "-") + "/" + (parcel.uf or "-"),
            "Datum: " + parcel.datum + "   Fuso: " + str(parcel.zone),
            "Area: " + _br(parcel.area_m2) + " m2 (" + _br(parcel.area_m2 / 10000.0, 6) + " ha)",
            ""]
    if tabular:
        head.append("Vertice | Este (E) | Norte (N) | Azimute | Rumo | Dist (m) | Confrontante")
        for i in range(n):
            j = (i + 1) % n
            az = azimuth(pts[i], pts[j])
            q, ang = az_to_rumo(az)
            d = math.hypot(pts[j][0] - pts[i][0], pts[j][1] - pts[i][1])
            head.append("V" + str(i + 1) + " | " + _br(pts[i][0]) + " | " + _br(pts[i][1])
                        + " | " + dms(az) + " | " + q + " " + dms(ang) + " | " + _br(d)
                        + " | " + (conf[i] if i < len(conf) else ""))
        return NL.join(head) + NL
    head.append("Inicia-se no vertice V1, de coordenadas E=" + _br(pts[0][0])
                + " m e N=" + _br(pts[0][1]) + " m; dai,")
    for i in range(n):
        j = (i + 1) % n
        az = azimuth(pts[i], pts[j])
        q, ang = az_to_rumo(az)
        d = math.hypot(pts[j][0] - pts[i][0], pts[j][1] - pts[i][1])
        seg = ("segue com azimute de " + dms(az) + " (rumo " + q + " " + dms(ang)
               + ") e distancia de " + _br(d) + " m, ate o vertice V" + str(j + 1))
        if i < len(conf) and conf[i]:
            seg += ", confrontando com " + conf[i]
        head.append(seg + ";")
    head.append("")
    head.append("fechando assim o perimetro acima descrito.")
    return NL.join(head) + NL


def roteiro(parcel):
    pts = parcel.perimeter
    out = [_t("TABELA DE ROTEIRO PERIMETRICO"),
           "Vertice,Este_E,Norte_N,Azimute,Rumo,Distancia_m,Confrontante"]
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        az = azimuth(pts[i], pts[j])
        q, ang = az_to_rumo(az)
        d = math.hypot(pts[j][0] - pts[i][0], pts[j][1] - pts[i][1])
        cf = parcel.confrontantes[i] if i < len(parcel.confrontantes) else ""
        out.append("V" + str(i + 1) + "," + format(pts[i][0], ".3f") + ","
                   + format(pts[i][1], ".3f") + "," + dms(az) + "," + q + " " + dms(ang)
                   + "," + format(d, ".3f") + "," + cf)
    out.append("")
    out.append("Area_m2," + format(parcel.area_m2, ".3f"))
    out.append("Perimetro_m," + format(sum(
        math.hypot(pts[(i + 1) % n][0] - pts[i][0], pts[(i + 1) % n][1] - pts[i][1])
        for i in range(n)), ".3f"))
    return NL.join(out) + NL


def closure_report(res, diag, title="DIAGNOSTICO DE FECHAMENTO"):
    out = [_t(title),
           "Veredicto: " + diag["veredicto"],
           "Preset de tolerancia: " + diag["preset"],
           "Vertices: " + str(diag["vertices"]),
           "Perimetro: " + _br(diag["perimetro"]) + " m",
           "Area: " + _br(diag["area_m2"]) + " m2 (" + _br(diag["area_ha"], 6) + " ha)",
           "Erro linear: " + _br(diag["erro_linear"], 4) + " m  [tol "
           + _br(diag["tol"]["linear"], 3) + " m] -> " + ("OK" if diag["ok_linear"] else "EXCEDE"),
           "Erro angular: " + dms(diag["erro_angular"]) + "  [tol "
           + str(diag["tol"]["angular_sec"]) + "s] -> " + ("OK" if diag["ok_angular"] else "EXCEDE"),
           "Precisao: 1/" + (format(diag["precisao_1_N"], ".0f") if diag["precisao_1_N"] else "infinita")
           + "  [min 1/" + str(int(diag["tol"]["precisao"])) + "] -> "
           + ("OK" if diag["ok_precisao"] else "EXCEDE"), ""]
    if diag["avisos"]:
        out.append("AVISOS:")
        out.extend(" - " + a for a in diag["avisos"])
        out.append("")
    out.append("Lado,De,Para,Azimute,Distancia_m,Tipo,Confrontante")
    for i, lg in enumerate(res.legs, start=1):
        out.append(str(i) + "," + str(lg["de"]) + "," + str(lg["para"]) + ","
                   + dms(lg["az"]) + "," + format(lg["dist"], ".3f") + ","
                   + str(lg.get("tipo", "")) + "," + str(lg.get("confront", "")))
    out.append("")
    out.append("Vertice,E,N")
    for nm, x, y in res.points:
        out.append(str(nm) + "," + format(x, ".3f") + "," + format(y, ".3f"))
    return NL.join(out) + NL


def overlap_report(pairs, gaps_res=None):
    out = [_t("ANALISE DE SOBREPOSICAO E LACUNAS")]
    if not pairs:
        out.append("Nenhuma sobreposicao detectada entre os imoveis analisados.")
    for a, b, ov in pairs:
        out.append("")
        out.append(a + "  x  " + b)
        out.append("  Intersecta: " + ("SIM" if ov.intersects else "NAO"))
        out.append("  Area sobreposta: " + _br(ov.area) + " m2 (" + ov.method + ")")
        if ov.step:
            out.append("  Passo: " + _br(ov.step, 4) + " m | erro estimado <= "
                       + _br(ov.err_est) + " m2")
        out.append("  Cruzamentos de divisa: " + str(len(ov.crossings)))
        if ov.contained_a_in_b:
            out.append("  ATENCAO: " + a + " totalmente contido em " + b)
        if ov.contained_b_in_a:
            out.append("  ATENCAO: " + b + " totalmente contido em " + a)
    if gaps_res is not None:
        out.append("")
        out.append("LACUNAS (gaps) no mosaico: " + _br(gaps_res["area"]) + " m2"
                   + "  (passo " + _br(gaps_res.get("step", 0.0), 4) + " m)")
    return NL.join(out) + NL


def subdivision_report(chk, mother_label="MAE", part_labels=None):
    labels = part_labels or ["P" + str(i + 1) for i in range(len(chk["area_partes"]))]
    out = [_t("VERIFICACAO DE DESMEMBRAMENTO / REMEMBRAMENTO"),
           "Veredicto: " + chk["veredicto"],
           "Area da matricula " + mother_label + ": " + _br(chk["area_mae"]) + " m2",
           "Soma das partes: " + _br(chk["soma_partes"]) + " m2",
           "Diferenca: " + _br(chk["delta_area"], 4) + " m2 ("
           + _br(chk["delta_rel"] * 100.0, 5) + " %) -> "
           + ("OK" if chk["ok_area"] else "DIVERGENTE"), ""]
    out.append("Parte,Area_m2")
    for lb, ar in zip(labels, chk["area_partes"]):
        out.append(lb + "," + format(ar, ".3f"))
    out.append("")
    if chk["sobreposicoes_internas"]:
        out.append("SOBREPOSICOES INTERNAS:")
        for i, j, ar, mt in chk["sobreposicoes_internas"]:
            out.append(" " + labels[i] + " x " + labels[j] + " = " + _br(ar) + " m2 (" + mt + ")")
    else:
        out.append("Sem sobreposicoes internas relevantes.")
    out.append("Lacuna nao coberta: " + _br(chk["lacuna"]["area"]) + " m2")
    out.append("Sobra fora da mae: " + _br(chk["sobra"]) + " m2")
    return NL.join(out) + NL


def comparative_report(label_a, pts_a, label_b, pts_b, tol=0.05):
    from model.topology import area, overlap, vertex_coincidence
    aa, ab = area(pts_a), area(pts_b)
    ov = overlap(pts_a, pts_b)
    coin = vertex_coincidence(pts_a, pts_b, tol)
    out = [_t("LAUDO TECNICO COMPARATIVO"),
           "Versao A: " + label_a + "   vertices " + str(len(pts_a)),
           "Versao B: " + label_b + "   vertices " + str(len(pts_b)),
           "Area A: " + _br(aa) + " m2", "Area B: " + _br(ab) + " m2",
           "Diferenca de area: " + _br(ab - aa, 4) + " m2 ("
           + _br(((ab - aa) / aa * 100.0) if aa else 0.0, 5) + " %)",
           "Intersecao: " + _br(ov.area) + " m2 (" + ov.method + ")",
           "Vertices coincidentes (tol " + _br(tol, 3) + " m): " + str(len(coin)), ""]
    n = max(len(pts_a), len(pts_b))
    out.append("Idx,E_A,N_A,E_B,N_B,dE,dN,desvio_m")
    for i in range(n):
        pa = pts_a[i] if i < len(pts_a) else None
        pb = pts_b[i] if i < len(pts_b) else None
        if pa and pb:
            de, dn = pb[0] - pa[0], pb[1] - pa[1]
            out.append(str(i + 1) + "," + format(pa[0], ".3f") + "," + format(pa[1], ".3f")
                       + "," + format(pb[0], ".3f") + "," + format(pb[1], ".3f")
                       + "," + format(de, ".3f") + "," + format(dn, ".3f")
                       + "," + format(math.hypot(de, dn), ".3f"))
        else:
            sa = (format(pa[0], ".3f") + "," + format(pa[1], ".3f")) if pa else "-,-"
            sb = (format(pb[0], ".3f") + "," + format(pb[1], ".3f")) if pb else "-,-"
            out.append(str(i + 1) + "," + sa + "," + sb + ",-,-,-")
    return NL.join(out) + NL
