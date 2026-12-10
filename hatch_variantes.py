"""Gera variantes do HATCH de um DXF R2000 para descobrir qual cauda o AutoCAD aceita.
Uso:  python hatch_variantes.py hatch_r2000.dxf
Cria var_A.dxf ... var_E.dxf na mesma pasta. Abra cada uma no AutoCAD (comando OPEN) e diga quais abrem SEM a mensagem de erro e COM a hachura.
So o HATCH muda; o resto do arquivo e identico.
"""
import os
import sys

NOTES = {
    "A": "cauda: 75,76, 52,41,77,78 (padrao vazio), 47, 98",
    "B": "cauda: 75,76, 52,41,77,78 (padrao vazio), 98 (sem 47)",
    "C": "cauda: 75,76, 98 (sem 47 e sem dados de padrao)",
    "D": "contorno como POLILINHA (92=7, 72/73/93), cauda 75,76,47,98",
    "E": "contorno como POLILINHA (92=7), cauda 75,76,98 (sem 47)",
}


def pairs_of(text):
    nl = "\r\n" if "\r\n" in text else "\n"
    L = text.replace("\r\n", "\n").split("\n")
    trail = L and L[-1] == ""
    if trail:
        L.pop()
    return [[L[i], L[i + 1]] for i in range(0, len(L) - 1, 2)], nl, trail


def join(ps, nl, trail):
    out = nl.join(x for p in ps for x in p)
    return out + (nl if trail else "")


def tail(var, seed, hascmds):
    t = [["75", "0"], ["76", "1"]]
    if var in ("A", "B"):
        t += [["52", "0.0"], ["41", "1.0"], ["77", "0"], ["78", "0"]]
    if var in ("A", "D"):
        t += [["47", "1.0"]]
    t += [["98", "1"]] + seed
    return t


def rewrite(ps, var):
    out, i = [], 0
    while i < len(ps):
        if ps[i][0].strip() == "0" and ps[i][1].strip() == "HATCH":
            j = i + 1
            while j < len(ps) and ps[j][0].strip() != "0":
                j += 1
            ent = ps[i:j]
            codes = [p[0].strip() for p in ent]
            k91 = codes.index("91")
            head = ent[:k91 + 1]
            edges = [(ent[m + 1:m + 5]) for m, c in enumerate(codes) if c == "72" and ent[m][1].strip() == "1" and m > k91]
            pts = [(e[0][1], e[1][1]) for e in edges]
            k98 = len(codes) - 1 - codes[::-1].index("98")
            seed = [list(p) for p in ent[k98 + 1:k98 + 3]]
            if var in ("D", "E"):
                body = [["92", "7"], ["72", "0"], ["73", "1"], ["93", str(len(pts))]]
                for x, y in pts:
                    body += [["10", x], ["20", y]]
                body += [["97", "0"]]
            else:
                k92 = codes.index("92")
                k97 = len(codes) - 1 - codes[::-1].index("97")
                body = [list(p) for p in ent[k92:k97 + 1]]
            out += [list(p) for p in head] + body + tail(var, seed, True)
            i = j
        else:
            out.append(ps[i])
            i += 1
    return out


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    src = argv[1]
    with open(src, "r", encoding="utf-8", errors="replace", newline="") as fh:
        text = fh.read()
    ps, nl, trail = pairs_of(text)
    if not any(p[1].strip() == "HATCH" for p in ps):
        print("Nenhum HATCH no arquivo.")
        return 1
    d = os.path.dirname(os.path.abspath(src))
    for v in "ABCDE":
        path = os.path.join(d, "var_%s.dxf" % v)
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(join(rewrite([list(p) for p in ps], v), nl, trail))
        print("var_%s.dxf  - %s" % (v, NOTES[v]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
