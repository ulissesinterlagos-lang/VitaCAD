"""VitaCAD Topo - relatorios TXT / CSV / HTML (sem Qt)."""
from __future__ import annotations

from model import survey

NL = chr(10)


def _title(t):
    return t + NL + "=" * max(8, len(t)) + NL


def traverse_report(res, name="POLIGONAL"):
    out = [_title("RELATORIO DE " + name)]
    r = res.report()
    out.append("Metodo de compensacao: " + str(r["metodo"]))
    out.append("Vertices: " + str(r["n_vertices"]))
    out.append("Perimetro: " + f"{r['perimetro']:.3f}" + " m")
    out.append("Erro de fechamento dE: " + f"{r['erro_dx']:.4f}" + " m")
    out.append("Erro de fechamento dN: " + f"{r['erro_dy']:.4f}" + " m")
    out.append("Erro linear: " + f"{r['erro_linear']:.4f}" + " m")
    out.append("Precisao: 1/" + (f"{r['precisao_1_N']:.0f}" if r["precisao_1_N"] else "infinita"))
    out.append("Erro angular: " + survey.dms(r["erro_angular"]))
    out.append("")
    out.append("LADOS E AZIMUTES")
    for i, (d, az) in enumerate(zip(res.sides, res.azimuths)):
        q, ang = survey.rumo(az)
        out.append(f"L{i:02d}-{i + 1:02d}  D={d:12.3f}  Az={survey.dms(az):>16s}  Rumo={survey.dms(ang)} {q}")
    out.append("")
    out.append("COORDENADAS COMPENSADAS")
    out.append("Nome,E,N,Z")
    for nm, x, y, z in res.adjusted:
        out.append(f"{nm},{x:.3f},{y:.3f},{z:.3f}")
    return NL.join(out) + NL


def level_report(res, name="NIVELAMENTO"):
    out = [_title("CADERNETA DE " + name)]
    r = res.report()
    out.append("Soma RE: " + f"{r['soma_re']:.4f}")
    out.append("Soma VANTE: " + f"{r['soma_vante']:.4f}")
    out.append("Desnivel (RE-VANTE): " + f"{r['desnivel']:.4f}")
    out.append("Erro de fechamento: " + f"{r['erro']:.4f}" + " m")
    out.append("")
    out.append("Ponto,Altitude,AI,Tipo,Leitura,Altitude_ajustada")
    adj = {row[0]: row[1] for row in res.adjusted}
    for nm, z, hi, kind, read in res.rows:
        out.append(f"{nm},{z:.4f},{hi:.4f},{kind},{read:.4f},{adj.get(nm, z):.4f}")
    return NL.join(out) + NL


def area_report(pts, names=None, title="AREA"):
    from model.area_ops import area_gauss, centroid, perimeter
    a = abs(area_gauss(pts))
    c = centroid(pts)
    out = [_title("CALCULO DE " + title)]
    out.append("Vertices: " + str(len(pts)))
    out.append("Area: " + f"{a:.3f}" + " m2")
    out.append("Area: " + f"{a / 10000.0:.6f}" + " ha")
    out.append("Perimetro: " + f"{perimeter(pts, True):.3f}" + " m")
    out.append("Centroide: E=" + f"{c[0]:.3f}" + " N=" + f"{c[1]:.3f}")
    out.append("")
    out.append("Vertice,E,N")
    for i, p in enumerate(pts):
        nm = names[i] if names and i < len(names) else ("V" + str(i + 1))
        out.append(f"{nm},{p[0]:.3f},{p[1]:.3f}")
    return NL.join(out) + NL


def division_report(pa, pb, seg, target):
    from model.area_ops import area_gauss
    out = [_title("DIVISAO DE AREA")]
    out.append("Area alvo: " + f"{target:.3f}" + " m2")
    out.append("Area parte A: " + f"{abs(area_gauss(pa)):.3f}" + " m2")
    out.append("Area parte B: " + f"{abs(area_gauss(pb)):.3f}" + " m2")
    if seg:
        import math
        d = math.hypot(seg[1][0] - seg[0][0], seg[1][1] - seg[0][1])
        az = survey.azimute(seg[0], seg[1])
        out.append("Linha divisoria: " + f"{d:.3f}" + " m, azimute " + survey.dms(az))
        out.append("Extremo 1: E=" + f"{seg[0][0]:.3f}" + " N=" + f"{seg[0][1]:.3f}")
        out.append("Extremo 2: E=" + f"{seg[1][0]:.3f}" + " N=" + f"{seg[1][1]:.3f}")
    return NL.join(out) + NL


def volume_report(vol, title="VOLUME"):
    out = [_title("CALCULO DE " + title)]
    out.append("Corte: " + f"{vol.get('corte', 0.0):.3f}" + " m3")
    out.append("Aterro: " + f"{vol.get('aterro', 0.0):.3f}" + " m3")
    out.append("Saldo (corte-aterro): " + f"{vol.get('saldo', 0.0):.3f}" + " m3")
    if "area" in vol:
        out.append("Area da plataforma: " + f"{vol['area']:.3f}" + " m2")
    if "celulas" in vol:
        out.append("Celulas avaliadas: " + str(vol["celulas"]))
    if vol.get("trechos"):
        out.append("")
        out.append("Estaca_ini,Estaca_fim,Dist,Corte_m3,Aterro_m3")
        for s1, s2, d, mc, mf in vol["trechos"]:
            out.append(f"{s1:.2f},{s2:.2f},{d:.2f},{mc:.3f},{mf:.3f}")
    return NL.join(out) + NL


def takeoff_report(t):
    out = [_title("QUANTITATIVOS POR CAMADA")]
    out.append("Camada,Entidades,Comprimento_m,Area_m2,Linhas,Polilinhas,Circulos,Arcos,Textos,Hachuras,Cotas,Blocos")
    for k in sorted(t["por_camada"]):
        r = t["por_camada"][k]
        out.append(",".join([k, str(r["entidades"]), f"{r['comprimento']:.3f}",
                             f"{r['area']:.3f}", str(r["linhas"]), str(r["polilinhas"]),
                             str(r["circulos"]), str(r["arcos"]), str(r["textos"]),
                             str(r["hachuras"]), str(r["cotas"]), str(r["blocos"])]))
    tt = t["total"]
    out.append("TOTAL," + str(tt["entidades"]) + "," + f"{tt['comprimento']:.3f}"
               + "," + f"{tt['area']:.3f}")
    if t["blocos"]:
        out.append("")
        out.append("Bloco,Insercoes")
        for k in sorted(t["blocos"]):
            out.append(k + "," + str(t["blocos"][k]))
    return NL.join(out) + NL


def coordinate_report(rows):
    out = [_title("QUADRO DE COORDENADAS")]
    out.append("Ponto,E,N,Z,Codigo")
    for nm, x, y, z, code in rows:
        out.append(f"{nm},{x:.3f},{y:.3f},{z:.3f},{code}")
    return NL.join(out) + NL


def to_html(text, title="VitaCAD"):
    esc = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    head = ("<!doctype html><meta charset=" + chr(34) + "utf-8" + chr(34) + "><title>"
            + title + "</title><style>body{background:#14181F;color:#D6DCE6;"
            "font-family:Consolas,monospace;font-size:13px;padding:24px}"
            "pre{white-space:pre-wrap}</style>")
    return head + "<pre>" + esc + "</pre>"


def save_text(path, text):
    with open(path, "wb") as fh:
        fh.write(text.encode("utf-8"))
    return len(text)
