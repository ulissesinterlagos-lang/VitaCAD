"""DXFCHECK - validador estrutural de DXF (somente leitura) com as regras que o AutoCAD real ja aplicou.

Nao substitui abrir no AutoCAD. `DXFCHECK arquivo.dxf` imprime achados com o numero da linha; `check_text(texto)` devolve [(gravidade, linha, mensagem)].
"""
from __future__ import annotations
import os
import sys
import traceback

TABLES9 = ["VPORT", "LTYPE", "LAYER", "STYLE", "VIEW", "UCS", "APPID", "DIMSTYLE", "BLOCK_RECORD"]
REFCODES = ("330", "340", "350", "390")


def _pairs(text):
    lines = text.replace("\r\n", "\n").split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    n = len(lines) - (len(lines) % 2)
    return [(lines[i].strip(), lines[i + 1].strip(), i + 1) for i in range(0, n, 2)], len(lines) % 2 == 1


def _hex(v):
    try:
        return int(v, 16)
    except ValueError:
        return None


def check_text(text):
    out = []

    def add(sev, line, msg):
        out.append((sev, line, msg))

    ps, odd = _pairs(text)
    if odd:
        add("ERRO", 0, "numero impar de linhas: par codigo/valor incompleto")
    for c, v, ln in ps:
        if not c.lstrip("-").isdigit():
            add("ERRO", ln, "codigo de grupo invalido: %r" % c)
            return out
    if not ps or (ps[0][0], ps[0][1]) != ("0", "SECTION"):
        add("ERRO", 1, "o arquivo deve comecar por 0/SECTION")
    if not ps or (ps[-1][0], ps[-1][1]) != ("0", "EOF"):
        add("ERRO", ps[-1][2] if ps else 0, "o arquivo deve terminar em 0/EOF")
    ver = next((v for i, (c, v, ln) in enumerate(ps) if c == "1" and i and ps[i - 1][1] == "$ACADVER"), None)
    r2000 = ver is not None and ver >= "AC1015"
    if ver is None:
        add("AVISO", 0, "sem $ACADVER no cabecalho")
    sections, i = {}, 0
    while i < len(ps) - 1:
        if (ps[i][0], ps[i][1]) == ("0", "SECTION") and ps[i + 1][0] == "2":
            j = next((x for x in range(i + 2, len(ps)) if (ps[x][0], ps[x][1]) == ("0", "ENDSEC")), None)
            if j is None:
                add("ERRO", ps[i][2], "secao %s sem ENDSEC" % ps[i + 1][1])
                break
            sections[ps[i + 1][1]] = (i, j)
            i = j
        i += 1
    for need in ("HEADER", "TABLES", "ENTITIES") + (("BLOCKS", "OBJECTS") if r2000 else ()):
        if need not in sections:
            add("ERRO", 0, "secao %s ausente" % need)
    tables, layers, appids, layer_recs = {}, set(), set(), []
    if "TABLES" in sections:
        a, b = sections["TABLES"]
        i = a + 2
        while i < b:
            if (ps[i][0], ps[i][1]) != ("0", "TABLE"):
                add("ERRO", ps[i][2], "esperava 0/TABLE dentro de TABLES")
                break
            name = ps[i + 1][1].upper()
            j = next((x for x in range(i + 2, b + 1) if (ps[x][0], ps[x][1]) == ("0", "ENDTAB")), None)
            if j is None:
                add("ERRO", ps[i][2], "tabela %s sem ENDTAB" % name)
                break
            if name in tables:
                add("ERRO", ps[i][2], "tabela %s duplicada" % name)
            recs = [x for x in range(i + 2, j) if ps[x][0] == "0"]
            first = recs[0] if recs else j
            hdr70 = next((int(ps[x][1]) for x in range(i + 2, first) if ps[x][0] == "70" and ps[x][1].lstrip("-").isdigit()), None)
            tables[name] = (i, j, len(recs), hdr70)
            if r2000 and not any(ps[x][0] == "5" for x in range(i + 2, first)):
                add("ERRO", ps[i][2], "tabela %s sem handle (grupo 5)" % name)
            if hdr70 is not None and name != "DIMSTYLE" and hdr70 != len(recs):
                add("AVISO", ps[i][2], "tabela %s declara %d registro(s) mas tem %d" % (name, hdr70, len(recs)))
            for n_, x in enumerate(recs):
                end = recs[n_ + 1] if n_ + 1 < len(recs) else j
                k = next((y for y in range(x + 1, end) if ps[y][0] == "2"), None)
                nm = ps[k][1] if k is not None else None
                if name == "LAYER" and nm is not None:
                    layers.add(nm)
                    layer_recs.append((x, nm, next((y for y in range(x + 1, end) if ps[y][0] == "390"), None)))
                if name == "APPID" and nm is not None:
                    appids.add(nm)
            i = j + 1
    if r2000:
        miss = [t for t in TABLES9 if t not in tables]
        for t in miss:
            add("ERRO", 0, "Missing SymbolTable:%s (o AutoCAD descarta o desenho)" % t)
        got = [t for t in tables if t in TABLES9]
        if not miss and got != TABLES9:
            add("AVISO", 0, "tabelas fora da ordem do AutoCAD: %s" % ", ".join(got))
        for x, nm, h390 in layer_recs:
            if h390 is None:
                add("ERRO", ps[x][2], "LAYER %s sem grupo 390 (PlotStyleName)" % nm)
    seed, handles = None, []
    for k, (c, v, ln) in enumerate(ps):
        if c in ("5", "105"):
            if k and ps[k - 1][1] == "$HANDSEED":
                seed = _hex(v)
            else:
                handles.append((v.upper(), ln))
    seen, dup = set(), set()
    for h, ln in handles:
        if h in seen and h not in dup:
            dup.add(h)
            add("ERRO", ln, "handle duplicado: %s" % h)
        seen.add(h)
    if r2000:
        mx = max([_hex(h) or 0 for h, _ in handles] + [0])
        if seed is not None and seed <= mx:
            add("ERRO", 0, "$HANDSEED (%X) deve ser maior que o maior handle (%X)" % (seed, mx))
        for c, v, ln in ps:
            if c in REFCODES and v not in ("0", "") and v.upper() not in seen:
                add("ERRO", ln, "grupo %s aponta para o handle %s, que nao existe" % (c, v))
    used = {}
    for c, v, ln in ps:
        if c == "1001":
            used.setdefault(v, ln)
    for nm, ln in used.items():
        if nm not in appids:
            add("ERRO", ln, "Invalid application name in 1001 group: %s nao esta na tabela APPID" % nm)
    if "ENTITIES" in sections:
        a, b = sections["ENTITIES"]
        for k in range(a + 2, b):
            if ps[k][0] == "8" and layers and ps[k][1] not in layers:
                add("AVISO", ps[k][2], "camada %s usada mas ausente da tabela LAYER" % ps[k][1])
    return out


def check_file(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    if raw[:3] == b"\xef\xbb\xbf":
        raw = raw[3:]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        text = raw.decode("cp1252", errors="replace")
    return check_text(text)


def report(path, limit=25):
    res = check_file(path)
    errs = [r for r in res if r[0] == "ERRO"]
    lines = ["DXFCHECK %s: %d erro(s), %d aviso(s)" % (os.path.basename(path), len(errs), len(res) - len(errs))]
    for sev, ln, msg in sorted(res, key=lambda r: (r[0] != "ERRO", r[1]))[:limit]:
        lines.append("  %s%s: %s" % (sev, " linha %d" % ln if ln else "", msg))
    if len(res) > limit:
        lines.append("  ... e mais %d achado(s)." % (len(res) - limit))
    if not errs:
        lines.append("  Nenhum erro estrutural conhecido (ainda nao e garantia de abrir no AutoCAD).")
    return lines


def install_command(win):
    try:
        cm = win.commands
        if getattr(cm, "_dxfcheck_installed", False):
            return
        cm._dxfcheck_installed = True
        o_start = cm.start
        try:
            from core import space_rules as R
            R.ARG_COMMANDS.update({"DXFCHECK"})
        except Exception:
            pass

        def start(token):
            head, _, rest = (token or "").strip().partition(" ")
            if head.upper() != "DXFCHECK":
                o_start(token)
                return
            path = rest.strip().strip('"')
            try:
                if not path:
                    lines = ["Uso: DXFCHECK <arquivo.dxf>  (valida a estrutura do DXF: APPID, tabelas, handles, LAYER/390)"]
                elif not os.path.isfile(path):
                    lines = ["DXFCHECK: arquivo nao encontrado: %s" % path]
                else:
                    lines = report(path)
            except Exception as exc:
                sys.stderr.write(traceback.format_exc())
                lines = ["DXFCHECK: erro inesperado (%s: %s)" % (type(exc).__name__, exc)]
            cm.cancel(silent=True)
            for ln in lines:
                win.cli.log(ln)
        cm.start = start
    except Exception:
        sys.stderr.write(traceback.format_exc())
