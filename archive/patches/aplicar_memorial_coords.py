# -*- coding: utf-8 -*-
"""VitaCAD - patch: leitura robusta de coordenadas no memorial (LerMemo).

Corrige: coordenada inicial "N ... E ..." (N antes de E) e milhar BR (7.930.078,62) nao eram reconhecidas, e a
restituicao saia em 0,0. Passa a aceitar UTM (N/E, E/N, X/Y, Norte/Este/Leste, sufixo, sem rotulo apos "coordenadas")
e geograficas (graus-minutos-segundos com sufixo N/S/E/W/O/L ou sinal, decimais, Lat/Lon, Sul/Oeste), converte
geograficas para UTM (datum/fuso do texto ou da 1a coordenada), confere as coordenadas declaradas de cada vertice
contra azimute/distancia e avisa no log do painel.

Na raiz do projeto (extraia o ZIP antes):
    python aplicar_memorial_coords.py --check | (sem argumento = aplica) | --reverter
Redundancias: ancora exata ou "ja aplicado"; compila antes de gravar; .bak.memorial_coords nunca sobrescrito;
gravacao atomica com retorno ao estado anterior; log em aplicar_memorial_coords.log.
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "memorial_coords"
NEW_FILES = ["model/coordparse.py", "tests/test_coordparse.py", "tests/test_memoparse_br.py"]
# (arquivo, obrigatorio, [(marca_ja_aplicado, ancora_antiga, texto_novo)])
EDITS = [('model/memoparse.py', True, [('_info=None', 'def scan(text):\n', 'def scan(text, datum="SIRGAS2000", zone=None, _info=None):\n'), ('coordparse.find_coordinates', '    for kind, rx in _PATTERNS:\n        for m in rx.finditer(s):\n            hits.append((m.start(), kind, m.groups(), m.group(0)))\n', '    for kind, rx in _PATTERNS:\n        if kind == "coord":                     # substituido por model.coordparse (N/E, geograficas, milhar BR)\n            continue\n        for m in rx.finditer(s):\n            hits.append((m.start(), kind, m.groups(), m.group(0)))\n    try:\n        from model import coordparse\n        coords, cinfo = coordparse.find_coordinates(s, datum, zone)\n        for c in coords:\n            hits.append((c["start"], "coord", (c["e"], c["n"]), c["raw"]))\n        if _info is not None:\n            _info.update(cinfo)\n    except Exception as exc:                    # noqa: BLE001\n        if _info is not None:\n            _info.setdefault("avisos", []).append("coordparse falhou: %s" % exc)\n'), ('def parse_memo(text, datum', 'def parse_memo(text):\n', 'def parse_memo(text, datum="SIRGAS2000", zone=None):\n'), ('cinfo = {}', '    tokens = scan(text)\n    start = None\n    elements = []\n    cur = None\n    info = {"tokens": len(tokens), "confrontantes": [], "curvas": 0}\n', '    cinfo = {}\n    tokens = scan(text, datum, zone, cinfo)\n    start = None\n    elements = []\n    cur = None\n    info = {"tokens": len(tokens), "confrontantes": [], "curvas": 0,\n            "avisos": list(cinfo.get("avisos", [])), "formatos_coord": cinfo.get("formatos", []),\n            "fuso": cinfo.get("zone")}\n'), ('cur.end_coord', '            e, n = num(g[0]), num(g[1])\n            if e is not None and n is not None:\n                if start is None and not elements:\n                    start = (e, n)\n                else:\n', '            e = g[0] if isinstance(g[0], float) else num(g[0])\n            n = g[1] if isinstance(g[1], float) else num(g[1])\n            if e is not None and n is not None:\n                if start is None and not elements:\n                    start = (e, n)\n                elif cur is not None and cur.kind != "coord" and (cur.dist > 1e-9 or cur.kind == "curve"):\n                    cur.end_coord = (e, n)      # coordenada declarada do vertice final do trecho (conferencia)\n                else:\n'), ('_declared_summary(start', '    return start, elements, info\n', '    if start is None:\n        info["sem_inicio"] = True\n        info["avisos"].append("Coordenada inicial NAO encontrada no memorial: E/N iniciais ficam como digitados (0,0 se vazios).")\n    try:\n        extra = _declared_summary(start, elements)\n        info["avisos"].extend(extra.pop("avisos", []))\n        info.update(extra)\n    except Exception as exc:                    # noqa: BLE001\n        info["avisos"].append("Conferencia de coordenadas declaradas falhou: %s" % exc)\n    return start, elements, info\n'), ('def _declared_summary', 'def elements_to_text(elements):\n', 'def _declared_summary(start, elements, tol=0.05):\n    """Compara as coordenadas declaradas por vertice (end_coord) com as calculadas por azimute/distancia."""\n    import math\n    from model.legal import restitute\n    out = {}\n    if start is None:\n        return out\n    idx = [i for i, e in enumerate(elements) if getattr(e, "end_coord", None) is not None]\n    if not idx:\n        return out\n    res = restitute(start, elements, closed=False)\n    if len(res.points) != len(elements) + 1:\n        return {"avisos": []}\n    worst, wname = 0.0, ""\n    for i in idx:\n        nm, x, y = res.points[i + 1]\n        ex, ey = elements[i].end_coord\n        d = math.hypot(x - ex, y - ey)\n        if d > worst:\n            worst, wname = d, nm\n    out["declaradas"] = len(idx)\n    out["desvio_max_m"] = worst\n    out["desvio_vertice"] = wname\n    pts = [tuple(start)] + [tuple(e.end_coord) for e in elements if getattr(e, "end_coord", None) is not None]\n    if len(idx) == len([e for e in elements if e.kind != "coord"]) and len(pts) > 3:\n        if math.hypot(pts[-1][0] - pts[0][0], pts[-1][1] - pts[0][1]) < 1e-6:\n            pts = pts[:-1]\n        a = 0.0\n        for k in range(len(pts)):\n            x1, y1 = pts[k]\n            x2, y2 = pts[(k + 1) % len(pts)]\n            a += x1 * y2 - x2 * y1\n        out["area_declarada"] = abs(a) / 2.0\n    try:\n        out["area_restituida"] = restitute(start, elements, closed=True).area\n    except Exception:                           # noqa: BLE001\n        pass\n    if worst > tol:\n        out["avisos"] = ["Coordenadas declaradas divergem das calculadas por azimute/distancia em ate %.3f m (vertice %s); o desenho usa azimute/distancia." % (worst, wname)]\n    return out\n\n\ndef elements_to_text(elements):\n')]), ('ui/legal_panels.py', False, [('LerMemo aviso', '                             + str(len(info["confrontantes"])) + " confrontantes")\n        self._log(self.mm_info.text())\n', '                             + str(len(info["confrontantes"])) + " confrontantes")\n        self._log(self.mm_info.text())\n        for _aviso in info.get("avisos", []):\n            self._log("LerMemo aviso: " + str(_aviso))\n        if info.get("declaradas"):\n            _ad = info.get("area_declarada")\n            self._log("LerMemo: %d coordenadas declaradas conferidas; desvio max %.3f m (%s); area por az/dist %.2f m2%s" % (\n                info["declaradas"], info["desvio_max_m"], info.get("desvio_vertice", "-"), info.get("area_restituida", 0.0),\n                ("; area pelas coordenadas %.2f m2" % _ad) if _ad is not None else ""))\n')])]


def _p(rel):
    return os.path.join(ROOT, rel.replace("/", os.sep))


def _read(rel):
    p = _p(rel)
    if not os.path.isfile(p):
        return None
    with open(p, encoding="utf-8", newline="") as fh:
        return fh.read()


def log(msg):
    print(msg)
    try:
        with open(_p("aplicar_memorial_coords.log"), "a", encoding="utf-8") as fh:
            fh.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")
    except OSError:
        pass


def plan():
    texts, status, bad = {}, [], False
    for rel in NEW_FILES:
        if not os.path.isfile(_p(rel)):
            log("ERRO: falta %s (extraia o ZIP na raiz do projeto)" % rel)
            return None, None, True
    for rel, required, edits in EDITS:
        base = texts.get(rel)
        if base is None:
            base = _read(rel)
        if base is None:
            log(("ERRO: nao achei %s" if required else "aviso: nao achei %s (edicao opcional ignorada)") % rel)
            bad = bad or required
            continue
        eol = "\r\n" if "\r\n" in base else "\n"
        work = base.replace("\r\n", "\n")
        for mark, old, new in edits:
            if mark in work:
                status.append("%s: '%s' ja aplicado" % (rel, mark.strip()[:30]))
                continue
            if work.count(old) != 1:
                log(("ERRO" if required else "aviso") + ": ancora aparece %d vez(es) em %s: %r" % (work.count(old), rel, old[:70]))
                bad = bad or required
                continue
            work = work.replace(old, new)
            status.append("%s: editado (%s)" % (rel, mark.strip()[:30]))
        texts[rel] = work.replace("\n", eol) if eol == "\r\n" else work
    for rel, tx in texts.items():
        if rel.endswith(".py"):
            try:
                compile(tx, rel, "exec")
            except SyntaxError as exc:
                log("ERRO: sintaxe invalida em %s apos edicao: %s" % (rel, exc))
                bad = True
    return texts, status, bad


def reverter():
    n = 0
    for rel in {e[0] for e in EDITS}:
        p = _p(rel)
        b = p + ".bak." + TAG
        if os.path.isfile(b):
            with open(b, "rb") as fh:
                data = fh.read()
            with open(p, "wb") as fh:
                fh.write(data)
            log("restaurado: " + rel)
            n += 1
    log("Reversao concluida (%d arquivo(s)). Arquivos novos nao foram removidos." % n)
    return 0


def main():
    if "--reverter" in sys.argv:
        return reverter()
    texts, status, bad = plan()
    if bad:
        log("Abortado: nenhuma alteracao foi gravada.")
        return 1
    for s in status:
        log(s)
    changed = {rel: tx for rel, tx in texts.items() if tx != _read(rel)}
    if "--check" in sys.argv:
        log("OK (--check): %s" % (", ".join(sorted(changed)) or "nada a alterar"))
        return 0
    done = []
    try:
        for rel, tx in changed.items():
            p = _p(rel)
            old = open(p, "rb").read()
            bak = p + ".bak." + TAG
            if not os.path.exists(bak):
                with open(bak, "wb") as fh:
                    fh.write(old)
            tmp = p + ".tmp"
            with open(tmp, "w", encoding="utf-8", newline="") as fh:
                fh.write(tx)
            os.replace(tmp, p)
            done.append((p, old))
            log("editado: " + rel)
    except Exception as exc:                    # noqa: BLE001
        log("FALHA ao gravar (%s); restaurando arquivos ja alterados..." % exc)
        for p, old in done:
            with open(p, "wb") as fh:
                fh.write(old)
        return 1
    log("Concluido. Rode: python -m pytest tests -q")
    return 0


if __name__ == "__main__":
    sys.exit(main())
