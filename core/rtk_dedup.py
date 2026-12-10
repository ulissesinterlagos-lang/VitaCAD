# -*- coding: utf-8 -*-
"""VitaCAD - RTK Fase B: filtro de registros duplicados em RINEX de observacao (2.x e 3.x/4.x). Logica pura, sem Qt.

Problema: alguns arquivos trazem a MESMA epoca em dois ou mais registros seguidos (ex.: um com GPS+GLONASS e outro com GPS+GLONASS+Galileo,
com os mesmos satelites repetidos). O filtro junta os registros do mesmo instante em UMA epoca: une os satelites e, quando o mesmo satelite
aparece nos dois, fica o registro com MAIS observacoes preenchidas (empate: o ultimo). O original nunca e alterado; o limpo vai para
<nome>_dedup<ext> na mesma pasta, com um COMMENT no cabecalho. Epocas sem repeticao sao copiadas byte a byte.
No RTK PPK/PPP o filtro roda sozinho antes do rnx2rtkp (dedup=off desliga). Comando avulso: RTK DEDUP <rinex> [saida].
Nao suporta Hatanaka (.crx/.d): avisa e usa o arquivo original.
"""
from __future__ import annotations

import math
import os
import re

DEDUP_SUFFIX = "_dedup"
V3_EPOCH = re.compile(r"^>\s+(\d{4})\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+([\d.]+)\s+(\d)\s*(\d+)")
V3_REBUILD = re.compile(r"^(>\s+\d{4}(?:\s+\d+){4}\s+[\d.]+\s+\d)(\s*\d+)(.*)$", re.S)
COMMENT = "VitaCAD dedup: registros repetidos por epoca mesclados"


class DedupError(Exception):
    pass


def _chunks(s):
    return [s[i:i + 3] for i in range(0, len(s), 3) if s[i:i + 3].strip()]


def _fields(lines, v3):
    n = 0
    for ln in lines:
        body = ln.rstrip("\r\n")
        if v3:
            n += sum(1 for i in range(3, len(body), 16) if body[i:i + 14].strip())
        else:
            n += sum(1 for i in range(0, min(len(body), 80), 16) if body[i:i + 14].strip())
    return n


def read_header(fin):
    lines, ver, ntypes, kind = [], 0.0, 0, ""
    while True:
        ln = fin.readline()
        if not ln:
            raise DedupError("cabecalho sem END OF HEADER")
        lines.append(ln)
        lab = ln[60:].strip() if len(ln) > 60 else ""
        if lab == "CRINEX VERS   / TYPE":
            raise DedupError("arquivo Hatanaka (.crx/.d): descompacte com crx2rnx antes")
        if lab == "RINEX VERSION / TYPE":
            try:
                ver = float(ln[:9])
            except ValueError:
                raise DedupError("versao RINEX ilegivel")
            kind = ln[20:21]
        if lab == "# / TYPES OF OBSERV" and not ntypes:
            try:
                ntypes = int(ln[:6])
            except ValueError:
                raise DedupError("numero de tipos de observacao ilegivel")
        if lab == "END OF HEADER":
            break
        if len(lines) > 5000:
            raise DedupError("cabecalho grande demais")
    if kind and kind != "O":
        raise DedupError("nao e RINEX de observacao")
    if ver < 3 and not ntypes:
        raise DedupError("RINEX 2 sem '# / TYPES OF OBSERV'")
    return lines, ver, ntypes


def _epochs_v2(fin, per_sat):
    while True:
        line = fin.readline()
        if not line:
            return
        if not line.strip():
            yield ("raw", [line])
            continue
        try:
            key = (int(line[1:3]), int(line[4:6]), int(line[7:9]), int(line[10:12]), int(line[13:15]), round(float(line[15:26]), 5))
            flag, nsat = int(line[28:29]), int(line[29:32])
        except ValueError:
            raise DedupError("epoca RINEX 2 nao reconhecida: %r" % line[:40])
        raw, sats = [line], _chunks(line[32:].rstrip("\r\n"))
        for _ in range(max(0, math.ceil(nsat / 12.0) - 1)):
            ln = fin.readline()
            raw.append(ln)
            sats += _chunks(ln[32:].rstrip("\r\n"))
        if flag >= 2:
            for _ in range(nsat):
                raw.append(fin.readline())
            yield ("raw", raw)
            continue
        recs, order, ok = {}, sats[:nsat], True
        for s in order:
            block = [fin.readline() for _ in range(per_sat)]
            raw += block
            if not block[-1]:
                ok = False
                break
            recs[s] = block
        if not ok or len(order) != nsat:
            yield ("raw", raw)
            return
        yield ("epoch", key, order, recs, raw, line)


def _epochs_v3(fin):
    while True:
        line = fin.readline()
        if not line:
            return
        if not line.startswith(">"):
            yield ("raw", [line])
            continue
        m = V3_EPOCH.match(line)
        if not m:
            raise DedupError("epoca RINEX 3 nao reconhecida: %r" % line[:40])
        key = tuple(int(m.group(i)) for i in range(1, 6)) + (round(float(m.group(6)), 5),)
        flag, nsat = int(m.group(7)), int(m.group(8))
        raw = [line]
        if flag >= 2:
            for _ in range(nsat):
                raw.append(fin.readline())
            yield ("raw", raw)
            continue
        recs, order = {}, []
        for _ in range(nsat):
            ln = fin.readline()
            raw.append(ln)
            if not ln:
                yield ("raw", raw)
                return
            sat = ln[:3]
            if sat not in recs:
                order.append(sat)
            recs[sat] = [ln]
        yield ("epoch", key, order, recs, raw, line)


def _eol(line):
    return "\r\n" if line.endswith("\r\n") else "\n"


def _rebuild(first, order, recs, v3):
    eol = _eol(first)
    out = []
    if v3:
        m = V3_REBUILD.match(first.rstrip("\r\n"))
        if not m:
            raise DedupError("cabecalho de epoca irreconhecivel")
        out.append(m.group(1) + "%3d" % len(order) + m.group(3) + eol)
        for s in order:
            out += [ln if ln.endswith("\n") else ln + eol for ln in recs[s]]
        return out
    body = first.rstrip("\r\n")
    out.append(body[:29] + "%3d" % len(order) + "".join(order[:12]) + eol)
    for i in range(12, len(order), 12):
        out.append(" " * 32 + "".join(order[i:i + 12]) + eol)
    for s in order:
        out += [ln if ln.endswith("\n") else ln + eol for ln in recs[s]]
    return out


def run(src, dst=None):
    """Faz uma passada. Com dst grava o arquivo limpo; sem dst so conta. Devolve estatisticas."""
    st = {"epochs_in": 0, "epochs_out": 0, "merged_epochs": 0, "dup_sats": 0, "new_sats": 0, "version": 0.0}
    with open(src, encoding="latin-1", newline="") as fin:
        hdr, ver, ntypes = read_header(fin)
        v3 = ver >= 3
        st["version"] = ver
        per_sat = 1 if v3 else max(1, math.ceil(ntypes / 5.0))
        it = _epochs_v3(fin) if v3 else _epochs_v2(fin, per_sat)
        fout = open(dst, "w", encoding="latin-1", newline="") if dst else None
        try:
            if fout:
                eol = _eol(hdr[0])
                for ln in hdr[:-1]:
                    fout.write(ln)
                fout.write("%-60s%s%s" % (COMMENT, "COMMENT", eol))
                fout.write(hdr[-1])
            cur = None

            def flush():
                if cur is None:
                    return
                st["epochs_out"] += 1
                if cur["merged"]:
                    st["merged_epochs"] += 1
                if fout:
                    if cur["merged"]:
                        fout.writelines(_rebuild(cur["first"], cur["order"], cur["recs"], v3))
                    else:
                        fout.writelines(cur["raw"])

            for ev in it:
                if ev[0] == "raw":
                    flush()
                    cur = None
                    if fout:
                        fout.writelines(ev[1])
                    continue
                _k, key, order, recs, raw, first = ev
                st["epochs_in"] += 1
                if cur is not None and cur["key"] == key:
                    cur["merged"] = True
                    for s in order:
                        if s in cur["recs"]:
                            st["dup_sats"] += 1
                            if _fields(recs[s], v3) >= _fields(cur["recs"][s], v3):
                                cur["recs"][s] = recs[s]
                        else:
                            st["new_sats"] += 1
                            cur["order"].append(s)
                            cur["recs"][s] = recs[s]
                    continue
                flush()
                cur = {"key": key, "order": list(order), "recs": dict(recs), "raw": raw, "first": first, "merged": False}
            flush()
        finally:
            if fout:
                fout.close()
    return st


def stats_line(name, st):
    return "%s: RINEX %.2f, %d epocas lidas -> %d; %d instante(s) com registros repetidos; %d registro(s) de satelite repetido(s) resolvido(s), %d satelite(s) acrescentado(s)." % (
        name, st["version"], st["epochs_in"], st["epochs_out"], st["merged_epochs"], st["dup_sats"], st["new_sats"])


def clean_path(src):
    base, ext = os.path.splitext(src)
    return base + DEDUP_SUFFIX + ext


def prepare(src, log=print):
    """Devolve o caminho a usar no processamento: o limpo (se havia duplicados) ou o original. Nunca levanta erro."""
    name = os.path.basename(src)
    try:
        out = clean_path(src)
        if os.path.isfile(out) and os.path.getsize(out) > 0 and os.path.getmtime(out) >= os.path.getmtime(src):
            log("dedup %s: reutilizando %s (mais novo que o original)." % (name, os.path.basename(out)))
            return out
        st = run(src)
        if st["merged_epochs"] == 0:
            log("dedup %s: sem registros repetidos (%d epocas)." % (name, st["epochs_in"]))
            return src
        tmp = out + ".tmp"
        st = run(src, tmp)
        os.replace(tmp, out)
        log(stats_line(name, st))
        log("dedup %s: usando %s (original intacto)." % (name, os.path.basename(out)))
        return out
    except Exception as exc:                                    # noqa: BLE001
        log("dedup %s: nao foi possivel limpar (%s); usando o arquivo original." % (name, exc))
        return src


def dedup_command(src, dst=None):
    if not os.path.isfile(src):
        return ["RTK DEDUP: arquivo nao encontrado: %s" % src]
    try:
        st = run(src)
    except DedupError as exc:
        return ["RTK DEDUP: %s" % exc]
    lines = [stats_line(os.path.basename(src), st)]
    if st["merged_epochs"] == 0:
        return lines + ["Nada a limpar: nenhum arquivo foi gravado."]
    out = dst or clean_path(src)
    if os.path.abspath(out) == os.path.abspath(src):
        return lines + ["RTK DEDUP: a saida nao pode ser o proprio arquivo de entrada."]
    run(src, out)
    return lines + ["Gravado: %s (original intacto)." % out]


def _unq(t):
    return t.strip().strip('"')


def _q(p):
    return '"%s"' % p if (" " in p or "\t" in p) else p


def find_sibling_nav(path):
    d, stem = os.path.split(os.path.splitext(path)[0])
    exts = (".nav", ".NAV", ".gnav", ".hnav", ".rnx", ".p", ".n", ".g")
    for e in exts:
        c = os.path.join(d, stem + e)
        if os.path.isfile(c):
            return c
    try:
        for f in os.listdir(d or "."):
            if f.lower().startswith(stem.lower() + ".") and re.search(r"\.\d\d[npgl]$", f.lower()):
                return os.path.join(d, f)
    except OSError:
        pass
    return None


def preprocess_args(sub, args, log=print):
    """Ajusta os argumentos de RTK PPK/PPP: troca rover/base por copias sem repeticao quando necessario."""
    args = list(args)
    low = [a.lower() for a in args]
    if "dedup=off" in low or "dedup=nao" in low:
        log("dedup desligado (dedup=off).")
        return [a for a in args if not a.lower().startswith("dedup=")]
    args = [a for a in args if not a.lower().startswith("dedup=")]
    pos = [i for i, a in enumerate(args) if "=" not in a]
    targets = pos[:2] if sub.upper() == "PPK" else pos[:1]
    rover_idx = pos[0] if pos else None
    for n, i in enumerate(targets):
        src = _unq(args[i])
        if not os.path.isfile(src):
            continue
        new = prepare(src, log)
        if new == src:
            continue
        args[i] = _q(new)
        if i == rover_idx:
            keys = [a.split("=", 1)[0].lower() for a in args if "=" in a]
            if "nav" not in keys:
                nav = find_sibling_nav(src)
                if nav:
                    args.append("nav=" + _q(nav))
                    log("dedup: navegacao do arquivo original mantida (%s)." % os.path.basename(nav))
            if "nome" not in keys:
                modo = next((a.split("=", 1)[1] for a in args if a.lower().startswith("modo=")), "")
                stem = os.path.splitext(os.path.basename(src))[0]
                if modo:
                    args.append("nome=%s_%s" % (stem, modo))
                else:
                    log("dedup: o nome padrao da saida levara o sufixo %s (use nome= para escolher)." % DEDUP_SUFFIX)
    return args
