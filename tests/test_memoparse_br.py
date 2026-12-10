# -*- coding: utf-8 -*-
"""Memorial no estilo do usuario (N antes de E, milhar BR, coordenada por vertice) e variantes."""
import math

import pytest

from model import memoparse
from model.legal import dms, restitute

REAL = ("Inicia-se a descri\u00e7\u00e3o deste per\u00edmetro no marco M-01, de coordenadas N 7.930.078,62 m e E 510.000,00 m, "
        "cravado na divisa comum entre a Fazenda Buriti Alto e o S\u00edtio Santa Rita; deste, segue confrontando com a "
        "Fazenda Buriti Alto (Matr\u00edcula n\u00ba 4.112), de propriedade de Maria Oliveira Santos, com os seguintes azimutes "
        "planos e dist\u00e2ncias: com azimute de 55\u00b056'24\" e dist\u00e2ncia de 7,30 m, at\u00e9 o marco M-02, de coordenadas "
        "N 7.930.082,71 m e E 510.006,05 m; deste, com azimute de 51\u00b024'02\" e dist\u00e2ncia de 8,88 m, at\u00e9 o marco M-03, "
        "de coordenadas N 7.930.088,25 m e E 510.012,99 m; deste, com azimute de 58\u00b011'41\" e dist\u00e2ncia de 9,11 m, "
        "at\u00e9 o marco M-04, de coordenadas N 7.930.093,05 m e E 510.020,73 m; deste, com azimute de 75\u00b013'53\" e "
        "dist\u00e2ncia de 8,16 m, at\u00e9 o marco M-05, de coordenadas N 7.930.095,13 m e E 510.028,62 m")


def test_real_excerpt_start_and_elements():
    start, els, info = memoparse.parse_memo(REAL)
    assert start == (510000.0, 7930078.62)           # (E, N)
    assert [e.kind for e in els] == ["az"] * 4
    assert [e.vertex for e in els] == ["M-02", "M-03", "M-04", "M-05"]
    assert els[0].dist == pytest.approx(7.30) and els[0].angle == pytest.approx(55 + 56 / 60 + 24 / 3600)
    assert info["declaradas"] == 4 and info["desvio_max_m"] < 0.02
    assert not info.get("sem_inicio") and "utm" in info["formatos_coord"]
    res = restitute(start, els, closed=False)
    assert res.points[1][1] == pytest.approx(510006.05, abs=0.02) and res.points[1][2] == pytest.approx(7930082.71, abs=0.02)
    assert res.points[-1][1] == pytest.approx(510028.62, abs=0.02)


def _ring(n=40, r=60.0, e0=510000.0, n0=7930000.0):
    pts = [(e0 + r * math.cos(2 * math.pi * k / n), n0 + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    return pts


def _fmt_br(v):
    s = format(v, ",.2f")
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def _memo(pts, style="BR"):
    out = []
    p0 = pts[0]
    out.append("Inicia-se no marco M-01, de coordenadas N %s m e E %s m; " % (_fmt_br(p0[1]), _fmt_br(p0[0])))
    seq = pts[1:] + [pts[0]]
    prev = p0
    for i, q in enumerate(seq, start=2):
        dx, dy = q[0] - prev[0], q[1] - prev[1]
        az = math.degrees(math.atan2(dx, dy)) % 360.0
        d = math.hypot(dx, dy)
        last = i == len(seq) + 1
        tail = "at\u00e9 o marco M-01, onde iniciou" if last else "at\u00e9 o marco M-%02d, de coordenadas N %s m e E %s m" % (i, _fmt_br(q[1]), _fmt_br(q[0]))
        out.append("deste, com azimute de %s e dist\u00e2ncia de %s m, %s; " % (dms(az, 0), format(d, ".2f").replace(".", ","), tail))
        prev = q
    return "".join(out)


def test_full_ring_closes_and_matches_declared():
    pts = _ring()
    txt = _memo(pts)
    start, els, info = memoparse.parse_memo(txt)
    assert start == pytest.approx(pts[0], abs=0.01)
    assert len(els) == len(pts)
    assert all(e.kind == "az" for e in els)
    assert info["declaradas"] == len(pts) - 1
    assert info["desvio_max_m"] < 0.6
    res = restitute(start, els, closed=True)
    assert res.linear_error < 0.8
    assert info["area_restituida"] == pytest.approx(0.5 * 40 * 60 ** 2 * math.sin(2 * math.pi / 40), rel=0.02)


def test_declared_divergence_warns():
    txt = REAL.replace("E 510.006,05 m", "E 510.016,05 m")
    _s, _e, info = memoparse.parse_memo(txt)
    assert info["desvio_max_m"] > 9 and any("divergem" in a for a in info["avisos"])


def test_start_geographic_converted_with_warning():
    txt = ("Inicia-se no marco M-01, de coordenadas geogr\u00e1ficas 23\u00b032'51,00\" S e 46\u00b037'59,88\" W, fuso 23; "
           "deste, com azimute de 90\u00b000'00\" e dist\u00e2ncia de 10,00 m, at\u00e9 o marco M-02")
    start, els, info = memoparse.parse_memo(txt)
    assert start is not None and 300000 < start[0] < 400000 and 7_000_000 < start[1] < 8_000_000
    assert info["fuso"] == 23 and "geo" in info["formatos_coord"] and any("convertidas" in a for a in info["avisos"])
    assert len(els) == 1 and els[0].dist == pytest.approx(10.0)


def test_no_start_warns():
    start, els, info = memoparse.parse_memo("deste, com azimute de 90\u00b000'00\" e dist\u00e2ncia de 10,00 m, at\u00e9 o marco M-02")
    assert start is None and info["sem_inicio"] and any("NAO encontrada" in a for a in info["avisos"])


def test_legacy_e_first_still_works():
    txt = "Partindo do ponto de coordenadas E=510000.00 N=7930078.62; azimute de 90\u00b000'00\" distancia de 10,00 m"
    start, els, _ = memoparse.parse_memo(txt)
    assert start == (510000.0, 7930078.62) and els and els[0].dist == pytest.approx(10.0)


def test_coord_only_elements_still_work():
    txt = ("Inicia em coordenadas E 100.000,00 N 7.000.000,00; segue ate coordenadas E 100.050,00 N 7.000.000,00; "
           "segue ate coordenadas E 100.050,00 N 7.000.040,00")
    start, els, _ = memoparse.parse_memo(txt)
    assert start == (100000.0, 7000000.0)
    assert [e.kind for e in els] == ["coord", "coord"] and els[1].coord == (100050.0, 7000040.0)
