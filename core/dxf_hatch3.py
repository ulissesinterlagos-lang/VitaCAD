"""VitaCAD - dxf_hatch3: cauda do HATCH solido aceita pelo AutoCAD (resultado de teste real, 08/12/2026).

Regra medida abrindo variantes do mesmo arquivo no AutoCAD:
  - contorno por ARESTAS (92=1, 72=1...) : cauda 75,76,98  -> abre.  Com 47 antes do 98 -> "expected group code 98".
  - contorno por POLILINHA (92=7, 72/73/93): cauda 75,76,47,98 -> abre.  Sem 47 -> "expected group code 47".
  - 52/41/77/78 (padrao vazio) em hachura solida -> "expected group code 98".
Pos-processa o TEXTO do DXF (R2000/nativo): so toca HATCH solido (70=1), idempotente; em falha devolve o original.
install() embrulha dumps (texto) e save (arquivo gravado) dos escritores DXF de core e tambem liga a leitura de HATCH (dxf_hatch_read).
"""
import importlib
import os
import sys

PATTERN_ONLY = ("52", "41", "77", "78")
SKIP_WORDS = ("hatch", "check", "table", "label", "appid", "read", "cmd", "fix")


def _pairs(text):
    nl = "\r\n" if "\r\n" in text else "\n"
    L = text.replace("\r\n", "\n").split("\n")
    trail = bool(L) and L[-1] == ""
    if trail:
        L.pop()
    if len(L) % 2:
        raise ValueError("DXF com numero impar de linhas")
    return [[L[i], L[i + 1]] for i in range(0, len(L), 2)], nl, trail


def _join(ps, nl, trail):
    out = nl.join(x for p in ps for x in p)
    return out + (nl if trail else "")


def _fix_entity(ent):
    codes = [p[0].strip() for p in ent]
    vals = [p[1].strip() for p in ent]
    if "70" not in codes or vals[codes.index("70")] != "1" or "91" not in codes or "76" not in codes or "98" not in codes:
        return ent
    k91 = codes.index("91")
    flags, i, n = [], k91 + 1, len(ent)
    while i < n and codes[i] == "92":
        flags.append(int(float(vals[i])))
        i += 1
        while i < n and codes[i] not in ("92", "75"):
            i += 1
    if not flags:
        return ent
    poly = [bool(f & 2) for f in flags]
    k76 = len(codes) - 1 - codes[::-1].index("76")
    k98 = len(codes) - 1 - codes[::-1].index("98")
    if k98 < k76:
        return ent
    mid = ent[k76 + 1:k98]
    if not any(poly):
        mid = [p for p in mid if p[0].strip() not in PATTERN_ONLY + ("47",)]
    elif all(poly):
        mid = [p for p in mid if p[0].strip() not in PATTERN_ONLY]
        if not any(p[0].strip() == "47" for p in mid):
            mid = [["47", "1.0"]] + mid
    else:
        return ent
    return ent[:k76 + 1] + mid + ent[k98:]


def fix_hatches(text):
    if not isinstance(text, str) or "HATCH" not in text:
        return text
    ps, nl, trail = _pairs(text)
    out, i, changed = [], 0, False
    while i < len(ps):
        if ps[i][0].strip() == "0" and ps[i][1].strip() == "HATCH":
            j = i + 1
            while j < len(ps) and ps[j][0].strip() != "0":
                j += 1
            ent = ps[i:j]
            new = _fix_entity(ent)
            changed = changed or new != ent
            out.extend(new)
            i = j
        else:
            out.append(ps[i])
            i += 1
    return _join(out, nl, trail) if changed else text


def safe(text):
    try:
        return fix_hatches(text)
    except Exception:
        return text


def _fix_file(path):
    try:
        if not isinstance(path, (str, bytes, os.PathLike)) or not os.path.isfile(path):
            return False
        with open(path, "rb") as fh:
            text = fh.read().decode("utf-8")
        out = safe(text)
        if out == text:
            return False
        tmp = str(path) + ".h3tmp"
        with open(tmp, "wb") as fh:
            fh.write(out.encode("utf-8"))
        os.replace(tmp, path)
        return True
    except Exception:
        return False


def _wrap_dumps(fn):
    def wrapped(*a, **k):
        return safe(fn(*a, **k))
    wrapped._hatch3 = True
    wrapped.__wrapped__ = fn
    return wrapped


def _wrap_save(fn):
    def wrapped(*a, **k):
        res = fn(*a, **k)
        _fix_file(a[0] if a else k.get("path"))
        return res
    wrapped._hatch3 = True
    wrapped.__wrapped__ = fn
    return wrapped


def _candidates():
    names = ["core.dxf2000", "core.dxfnative", "core.dxf_native", "core.dxf_2000"]
    for n in sorted(sys.modules):
        if n.startswith("core.") and "dxf" in n and n not in names and not any(w in n.lower() for w in SKIP_WORDS):
            names.append(n)
    return names


def install(verbose=True):
    """Embrulha dumps/save dos escritores DXF e liga a leitura de HATCH; devolve a lista do que embrulhou (e imprime, se verbose)."""
    done = []
    for modname in _candidates():
        mod = sys.modules.get(modname)
        if mod is None:
            try:
                mod = importlib.import_module(modname)
            except Exception:
                continue
        for attr, maker in (("dumps", _wrap_dumps), ("save", _wrap_save)):
            fn = getattr(mod, attr, None)
            if fn is None or not callable(fn) or getattr(fn, "_hatch3", False):
                continue
            setattr(mod, attr, maker(fn))
            done.append("%s.%s" % (modname, attr))
    if verbose:
        print("VitaCAD HATCH3 ativo em:", ", ".join(done) if done else "NENHUM escritor encontrado")
    try:
        from core import dxf_hatch_read
        done += dxf_hatch_read.install(verbose)
    except Exception as exc:
        if verbose:
            print("VitaCAD HATCH (leitura) indisponivel:", exc)
    return done
