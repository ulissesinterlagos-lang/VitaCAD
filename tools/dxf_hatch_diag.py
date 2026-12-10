"""Diagnostico de HATCH em DXF (R2000/nativo) - roda FORA do VitaCAD:  python dxf_hatch_diag.py arquivo.dxf [--detalhe N]

Confere: quantos HATCH existem e em que camadas; se o contorno fecha e nao se cruza; se o dono (330) e o Model Space; a gramatica dos grupos
(regra do 47 medida no AutoCAD: solido com ARESTAS nao pode ter 47; solido com POLILINHA exige 47); LWPOLYLINE/LINE por camada.
DXF R12 (AC1009) nao tem HATCH nem BLOCK_RECORD. Somente leitura; nao garante que o AutoCAD exiba.
"""
import math
import sys
from collections import Counter

PATTERN_ONLY = {"52", "41", "77", "78", "79", "53", "43", "44", "45", "46"}


def read_pairs(text):
    L = text.replace("\r\n", "\n").split("\n")
    if L and L[-1] == "":
        L.pop()
    return [(L[i].strip(), L[i + 1].strip(), i + 1) for i in range(0, len(L) - 1, 2)]


def sections(ps):
    out, i = {}, 0
    while i < len(ps):
        if ps[i][0] == "0" and ps[i][1] == "SECTION" and i + 1 < len(ps):
            name = ps[i + 1][1]
            j = i + 2
            while j < len(ps) and not (ps[j][0] == "0" and ps[j][1] == "ENDSEC"):
                j += 1
            out[name] = ps[i + 2:j]
            i = j
        i += 1
    return out


def split_entities(sec):
    ents, cur = [], None
    for p in sec:
        if p[0] == "0":
            cur = [p]
            ents.append(cur)
        elif cur is not None:
            cur.append(p)
    return ents


def model_space_handle(tables):
    cur = None
    for c, v, _ in tables:
        if c == "0" and v == "BLOCK_RECORD":
            cur = {}
        elif cur is not None and c == "5" and "h" not in cur:
            cur["h"] = v
        elif cur is not None and c == "2" and v.lower() == "*model_space":
            return cur.get("h")
    return None


def f(x):
    try:
        return float(x)
    except ValueError:
        return 0.0


def seg_cross(a, b, c, d):
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < -1e-12 and o(c, d, a) * o(c, d, b) < -1e-12


def self_intersections(pts, cap=2500):
    n = len(pts)
    if n < 4:
        return 0, False
    sampled = n > cap
    if sampled:
        step = n / float(cap)
        pts = [pts[int(i * step)] for i in range(cap)]
        n = len(pts)
    segs = [(pts[i], pts[(i + 1) % n]) for i in range(n)]
    cnt = 0
    for i in range(n):
        a, b = segs[i]
        minx, maxx, miny, maxy = min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1])
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            c, d = segs[j]
            if max(c[0], d[0]) < minx or min(c[0], d[0]) > maxx or max(c[1], d[1]) < miny or min(c[1], d[1]) > maxy:
                continue
            if seg_cross(a, b, c, d):
                cnt += 1
                if cnt >= 50:
                    return cnt, sampled
    return cnt, sampled


def area(pts):
    n = len(pts)
    return sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)) / 2.0


def parse_hatch(ent):
    g = [(c, v) for c, v, _ in ent]
    d = {"layer": None, "owner": None, "name": None, "solid": None, "paths": [], "line": ent[0][2], "problems": [], "rest": []}
    for c, v in g:
        if c == "8" and d["layer"] is None:
            d["layer"] = v
        elif c == "330" and d["owner"] is None:
            d["owner"] = v
        elif c == "2" and d["name"] is None:
            d["name"] = v
        elif c == "70" and d["solid"] is None:
            d["solid"] = v
    i = 0
    while i < len(g) and g[i][0] != "91":
        i += 1
    if i >= len(g):
        d["problems"].append("sem grupo 91 (numero de caminhos)")
        return d
    npaths = int(f(g[i][1]))
    i += 1
    for _ in range(npaths):
        if i >= len(g) or g[i][0] != "92":
            d["problems"].append("esperava o grupo 92 (tipo de caminho)")
            return d
        flag = int(f(g[i][1]))
        i += 1
        pts, gaps, edges = [], [], 0
        if flag & 2:
            if i + 2 < len(g) and g[i][0] == "72":
                hasb, nv = int(f(g[i][1])), int(f(g[i + 2][1]))
                i += 3
                for _ in range(nv):
                    x = f(g[i][1]) if g[i][0] == "10" else 0.0
                    y = f(g[i + 1][1]) if g[i + 1][0] == "20" else 0.0
                    i += 2
                    if hasb and i < len(g) and g[i][0] == "42":
                        i += 1
                    pts.append((x, y))
            else:
                d["problems"].append("caminho de polilinha sem 72/73/93")
                return d
        else:
            if i >= len(g) or g[i][0] != "93":
                d["problems"].append("caminho por arestas sem 93")
                return d
            edges = int(f(g[i][1]))
            i += 1
            prev = None
            for k in range(edges):
                if i >= len(g) or g[i][0] != "72":
                    d["problems"].append("aresta %d sem grupo 72" % (k + 1))
                    return d
                t = int(f(g[i][1]))
                i += 1
                vals = {}
                if t == 1:
                    for _ in range(4):
                        vals[g[i][0]] = f(g[i][1])
                        i += 1
                    a, b = (vals.get("10", 0), vals.get("20", 0)), (vals.get("11", 0), vals.get("21", 0))
                elif t == 2:
                    while i < len(g) and g[i][0] in ("10", "20", "40", "50", "51", "73"):
                        vals[g[i][0]] = f(g[i][1])
                        i += 1
                    cx, cy, r = vals.get("10", 0), vals.get("20", 0), vals.get("40", 0)
                    a0, a1 = math.radians(vals.get("50", 0)), math.radians(vals.get("51", 0))
                    a = (cx + r * math.cos(a0), cy + r * math.sin(a0))
                    b = (cx + r * math.cos(a1), cy + r * math.sin(a1))
                    if vals.get("73", 1) == 0:
                        a, b = b, a
                else:
                    d["problems"].append("aresta tipo %d nao analisada" % t)
                    return d
                if prev is not None:
                    gaps.append(math.hypot(a[0] - prev[0], a[1] - prev[1]))
                pts.append(a)
                prev = b
            if pts and prev is not None:
                gaps.append(math.hypot(pts[0][0] - prev[0], pts[0][1] - prev[1]))
        if i < len(g) and g[i][0] == "97":
            n97 = int(f(g[i][1]))
            i += 1
            for _ in range(n97):
                if i < len(g) and g[i][0] == "330":
                    i += 1
        d["paths"].append({"flag": flag, "edges": edges, "pts": pts, "gaps": gaps})
    d["rest"] = [c for c, _ in g[i:]]
    return d


def analyze(text, detail=3):
    rep, bad = [], []
    ps = read_pairs(text)
    if not ps or ps[-1][1] != "EOF":
        bad.append("arquivo sem EOF no fim")
    sec = sections(ps)
    ents = split_entities(sec.get("ENTITIES", []))
    cnt = Counter(e[0][1] for e in ents)
    rep.append("Entidades em ENTITIES: %d  (%s)" % (len(ents), ", ".join("%s=%d" % kv for kv in cnt.most_common(8))))
    lay = Counter()
    for e in ents:
        if e[0][1] in ("HATCH", "LWPOLYLINE", "LINE", "POLYLINE"):
            lay[(e[0][1], next((v for c, v, _ in e if c == "8"), "?"))] += 1
    for (k, la), n in sorted(lay.items(), key=lambda kv: (-kv[1], kv[0])):
        if k == "HATCH" or n >= 5:
            rep.append("  %-10s %-24s %d" % (k, la, n))
    ver = None
    hp = sec.get("HEADER", [])
    for k in range(len(hp) - 1):
        if hp[k][0] == "9" and hp[k][1] == "$ACADVER":
            ver = hp[k + 1][1]
    r12 = ver == "AC1009"
    ms = None if r12 else model_space_handle(sec.get("TABLES", []))
    rep.append("Versao do DXF: %s%s" % (ver or "?", " (R12: nao tem HATCH nem BLOCK_RECORD)" if r12 else ""))
    if not r12:
        rep.append("Handle do *Model_Space (BLOCK_RECORD): %s" % (ms or "NAO ENCONTRADO"))
        if ms is None and sec.get("TABLES"):
            bad.append("BLOCK_RECORD *Model_Space nao encontrado")
    hatches = [parse_hatch(e) for e in ents if e[0][1] == "HATCH"]
    rep.append("HATCH no arquivo: %d" % len(hatches))
    if not hatches:
        bad.append("NENHUM HATCH no arquivo" + (" (R12 nao tem HATCH: exporte em DXF 2000)" if r12 else " - o desenho das hachuras nao chegou ao DXF (escritor/modelo, nao o AutoCAD)"))
    shown = 0
    for h in hatches:
        prob = list(h["problems"])
        rest = h["rest"]
        if h["owner"] is None:
            prob.append("sem grupo 330 (dono)")
        elif ms and h["owner"] != ms:
            prob.append("dono 330=%s difere do Model_Space %s" % (h["owner"], ms))
        if h["solid"] == "1":
            ex = [c for c in rest if c in PATTERN_ONLY]
            if ex:
                prob.append("HATCH solido com grupos de padrao %s" % sorted(set(ex)))
        if "98" not in rest:
            prob.append("falta o grupo 98 (sementes)")
        flags = [p["flag"] for p in h["paths"]]
        if h["solid"] == "1" and flags:
            if all(not (x & 2) for x in flags) and "47" in rest:
                prob.append("solido com contorno por ARESTAS nao pode ter o grupo 47 (AutoCAD: 'expected group code 98')")
            if all(x & 2 for x in flags) and "47" not in rest:
                prob.append("solido com contorno por POLILINHA exige o grupo 47 (AutoCAD: 'expected group code 47')")
        for k, p in enumerate(h["paths"]):
            pts = p["pts"]
            if len(pts) < 3:
                prob.append("caminho %d com menos de 3 vertices" % (k + 1))
                continue
            if not p["flag"] & 2 and p["gaps"] and max(p["gaps"]) > 1e-6:
                prob.append("caminho %d NAO fecha/encadeia (maior folga %.6g)" % (k + 1, max(p["gaps"])))
            nc, smp = self_intersections(pts)
            if nc:
                prob.append("caminho %d se auto-intersecta (%d%s cruzamentos)%s" % (k + 1, nc, "+" if nc >= 50 else "", " [amostrado]" if smp else ""))
            if abs(area(pts)) < 1e-9:
                prob.append("caminho %d com area nula" % (k + 1))
        bad.extend("HATCH linha %d camada %s: %s" % (h["line"], h["layer"], x) for x in prob)
        if shown < detail:
            p0 = h["paths"][0] if h["paths"] else {"pts": [], "edges": 0}
            pts = p0["pts"]
            bb = "(%.3f,%.3f)-(%.3f,%.3f)" % (min(x for x, _ in pts), min(y for _, y in pts), max(x for x, _ in pts), max(y for _, y in pts)) if pts else "-"
            rep.append("  HATCH linha %d camada %s padrao %s solido=%s caminhos=%d vertices=%d arestas=%d bbox=%s dono=%s %s" % (
                h["line"], h["layer"], h["name"], h["solid"], len(h["paths"]), len(pts), p0["edges"], bb, h["owner"], "OK" if not prob else "PROBLEMAS: " + "; ".join(prob)))
            shown += 1
    rep.append("Resumo: %d HATCH, %d achado(s) de problema." % (len(hatches), len(bad)))
    return rep, bad


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    det = int(argv[argv.index("--detalhe") + 1]) if "--detalhe" in argv else 3
    with open(argv[1], "r", encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    rep, bad = analyze(text, det)
    print("\n".join(rep))
    if bad:
        print("\nACHADOS:")
        for b in bad[:40]:
            print(" -", b)
        if len(bad) > 40:
            print(" ... e mais %d" % (len(bad) - 40))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
