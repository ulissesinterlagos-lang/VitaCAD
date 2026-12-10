import os
import sys
import time
ROOT = os.path.dirname(os.path.abspath(__file__))
TAG = "cogo_d3"
NEWFILES = ["core/hnor_grid.py", "core/hnor_cmd.py", "core/cogo_d3.py", "tests/test_cogo_d3.py"]
def _tbl(h):
    return 'w.p(0, "TABLE"); w.p(2, "DIMSTYLE"); w.p(5, w.%s())' % h
def _appid(h):
    return ('w.p(0, "TABLE"); w.p(2, "APPID"); w.p(5, w.%s())\n'
            '    w.p(100, "AcDbSymbolTable"); w.p(70, 2)\n'
            '    for _an in ("ACAD", "VITACAD_COGO"):\n'
            '        w.p(0, "APPID"); w.p(5, w.%s()); w.p(100, "AcDbSymbolTableRecord")\n'
            '        w.p(100, "AcDbRegAppTableRecord"); w.p(2, _an); w.p(70, 0)\n'
            '    w.p(0, "ENDTAB")\n'
            '    ' % (h, h)) + _tbl(h)
EDITS = [
    ("core/dxf2000.py", "_pt(w, 10, x, y, z)", "_pt(w, 10, x); _pt(w, 20, y); _pt(w, 30, z)", "_pt(w, 10, x, y, z)"),
    ("core/dxf2000.py", "AcDbRegAppTableRecord", _tbl("handle"), _appid("handle")),
    ("core/dxf_native.py", "AcDbRegAppTableRecord", _tbl("hn"), _appid("hn")),
    ("core/gpkg_bridge.py", "cogo_d3 as _d3", 'PRIMARY = ("vc_parcelas", "vc_limites", "vc_pontos", "vc_textos")', 'from core import cogo_d3 as _d3\nPRIMARY = ("vc_parcelas", "vc_limites", "vc_pontos", "vc_textos")'),
    ("core/gpkg_bridge.py", "_d3.sync", "    for name in sorted(_survey(model)):\n        sp = _survey(model)[name]", "    _d3.sync(model)\n    for name in sorted(_survey(model)):\n        sp = _survey(model)[name]"),
    ("core/gpkg_bridge.py", "_d3.point_props", '_js({"name": sp.name, "z": float(sp.z), "code": sp.code, "desc": sp.desc})', "_js(_d3.point_props(sp))"),
    ("core/gpkg_bridge.py", "_d3.spec_extra", '"desc": str(extra.get("desc") or "")})', '"desc": str(extra.get("desc") or ""), "cogo": _d3.spec_extra(extra)})'),
    ("core/gpkg_bridge.py", "_d3.same_extra", 'and (not sv["name"] or sv["name"] == name))', 'and (not sv["name"] or sv["name"] == name) and _d3.same_extra(sp, sv))'),
    ("core/gpkg_bridge.py", "_d3.apply_extra", 'model.add_survey_point(name, s["points"][0][0], s["points"][0][1], sv["z"], sv["code"], sv["desc"])',
     'model.add_survey_point(name, s["points"][0][0], s["points"][0][1], sv["z"], sv["code"], sv["desc"])\n            _d3.apply_extra(model, name, sv)'),
    ("core/gpkg_bridge.py", "numero, cota ortometrica", 'so o ponto (nome, cota, codigo) vai para vc_pontos; cruz e rotulos desenhados nao',
     'vc_pontos leva nome, cota, codigo, descricao e, nos CogoPoints, numero, cota ortometrica e atributos; cruz e rotulos desenhados nao'),
    ("main.py", "hnor_cmd.install", 'print("VitaCAD: CogoPoints D2 indisponivel:", exc)',
     'print("VitaCAD: CogoPoints D2 indisponivel:", exc)\n    try:\n        from core import hnor_cmd\n        hnor_cmd.install(win)\n    except Exception as exc:\n        print("VitaCAD: HGEOHNOR indisponivel:", exc)'),
]
def prel(rel):
    return os.path.join(ROOT, rel.replace("/", os.sep))
def log(msg):
    print(msg)
    try:
        with open(os.path.join(ROOT, "aplicar_%s.log" % TAG), "a", encoding="utf-8") as fh:
            fh.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")
    except OSError:
        pass
def read(rel):
    p = prel(rel)
    if not os.path.isfile(p):
        return None
    with open(p, "rb") as fh:
        raw = fh.read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    text = raw[3:].decode("utf-8") if bom else raw.decode("utf-8")
    return bom, ("\r\n" if "\r\n" in text else "\n"), text.replace("\r\n", "\n")
def plan():
    for rel in NEWFILES:
        if not os.path.isfile(prel(rel)):
            log("ERRO falta %s (extraia o ZIP na raiz do projeto)." % rel)
            return None, None, True
    texts, status, bad = {}, [], False
    for rel, mark, old, new in EDITS:
        if rel not in texts:
            r = read(rel)
            if r is None:
                log("ERRO nao achei %s (raiz errada?)." % rel)
                return None, None, True
            texts[rel] = r
        bom, eol, work = texts[rel]
        if mark in work:
            status.append("%s: ja aplicado (%s)" % (rel, mark))
            continue
        n = work.count(old)
        if n != 1:
            log("ERRO ancora aparece %d vez(es) em %s (esperava 1): %r%s" % (
                n, rel, old[:70], "  -> aplique antes o CogoPoints D2 (aplicar_cogo_d2.py)" if rel == "main.py" else ""))
            bad = True
            continue
        texts[rel] = (bom, eol, work.replace(old, new))
        status.append("%s: editado (%s)" % (rel, mark))
    for rel, (bom, eol, tx) in texts.items():
        if rel.endswith(".py"):
            try:
                compile(tx, rel, "exec")
            except SyntaxError as exc:
                log("ERRO sintaxe invalida em %s apos edicao: %s" % (rel, exc))
                bad = True
    return texts, status, bad
def encode(bom, eol, tx):
    data = (tx.replace("\n", eol) if eol == "\r\n" else tx).encode("utf-8")
    return (b"\xef\xbb\xbf" + data) if bom else data
def reverter():
    n = 0
    for rel in sorted({e[0] for e in EDITS}):
        b = prel(rel) + ".bak." + TAG
        if os.path.isfile(b):
            with open(b, "rb") as fh:
                data = fh.read()
            with open(prel(rel), "wb") as fh:
                fh.write(data)
            log("restaurado " + rel)
            n += 1
    log("Reversao concluida: %d arquivo(s). Os arquivos novos continuam (inativos sem as edicoes)." % n)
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
    changed = {}
    for rel, v in texts.items():
        with open(prel(rel), "rb") as fh:
            if encode(*v) != fh.read():
                changed[rel] = v
    if "--check" in sys.argv:
        log("OK --check: %s" % (", ".join(sorted(changed)) or "nada a alterar"))
        return 0
    done = []
    try:
        for rel, v in changed.items():
            p = prel(rel)
            with open(p, "rb") as fh:
                old = fh.read()
            if not os.path.exists(p + ".bak." + TAG):
                with open(p + ".bak." + TAG, "wb") as fh:
                    fh.write(old)
            tmp = p + ".tmp"
            with open(tmp, "wb") as fh:
                fh.write(encode(*v))
            os.replace(tmp, p)
            done.append((p, old))
            log("gravado " + rel)
    except Exception as exc:
        log("FALHA ao gravar (%s); restaurando arquivos ja alterados..." % exc)
        for p, old in done:
            with open(p, "wb") as fh:
                fh.write(old)
        return 1
    log("Concluido. Rode: python -m pytest tests -q")
    return 0
if __name__ == "__main__":
    sys.exit(main())
