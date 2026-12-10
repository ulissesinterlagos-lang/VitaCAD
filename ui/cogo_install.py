# -*- coding: utf-8 -*-
"""VitaCAD - CogoPoints (D1): instalacao. Faz de TODO ponto criado pelo programa (PT, IMPORTPTS, caderneta, assistente, RTK POSIMP, DXF)
uma entidade nativa kind 'point', sem conversao. Aplica remendos em tempo de execucao na classe do modelo, no adaptador de cena e no DXF R12.
Comandos: COGOSTYLE (marcador, tamanho, rotulos) e COGODIAG (relatorio dos ganchos instalados). COGO OFF / COGO ON liga e desliga o desenho
nativo de novos pontos (volta ao comportamento antigo: cruz + texto) sem desinstalar nada.
Redundancia de seguranca: cada gancho e instalado separadamente, em try/except, e relatado; o que falhar fica como estava.
"""
from __future__ import annotations

import math
import shlex
import sys
import traceback

from core import cogo as C
from ui import cogo_extra as X
from ui import cogo_tools as T
from ui import cogo_view as V

NODE = "node"


def _find_grip():
    """Acha a classe Grip real (model/cad_model_ext.py)."""
    import importlib
    for mod in ("model.cad_model_ext", "model.cadmodelext"):
        try:
            return importlib.import_module(mod).Grip
        except Exception:                                       # noqa: BLE001
            pass
    for key, m in list(sys.modules.items()):
        if C.norm(key).endswith("cadmodelext") and hasattr(m, "Grip"):
            return m.Grip
    return None


def _add_mode(st, name, modes):
    """Liga o OSNAP 'node' em colecoes mutaveis (set, list) ou imutaveis (tuple, frozenset)."""
    if hasattr(modes, "add"):
        modes.add(NODE)
    elif hasattr(modes, "append"):
        modes.append(NODE)
    else:
        setattr(st, name, type(modes)(tuple(modes) + (NODE,)))


def _qt():
    from PySide6.QtGui import QBrush, QColor, QFont, QPainterPath, QTransform
    from PySide6.QtWidgets import QGraphicsItem

    class Q:
        Path, Brush, Color, Font, Transform = QPainterPath, QBrush, QColor, QFont, QTransform
        IGNORE_FLAG = QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations
    return Q


class State:
    enabled = True


def _patch(cls, target, make, report, replace=False):
    name = C.find_attr(cls, target)
    if name is None:
        report.append("FALTA %s em %s" % (target, cls.__name__))
        return False
    orig = getattr(cls, name)
    if getattr(orig, "_vc_cogo", False):
        report.append("ja instalado: %s" % name)
        return True
    try:
        new = make(orig)
        new._vc_cogo = True
        new._vc_orig = orig
        setattr(cls, name, new)
        report.append("ok: %s.%s" % (cls.__name__, name))
        return True
    except Exception as exc:                                    # noqa: BLE001
        report.append("FALHA em %s: %s" % (name, exc))
        return False


def _post_ensure(orig):
    def fn(self, *a, **k):
        r = orig(self, *a, **k)
        try:
            C.ensure(self)
        except Exception:                                       # noqa: BLE001
            sys.stderr.write(traceback.format_exc())
        return r
    return fn


def _pre_ensure(orig):
    def fn(self, *a, **k):
        try:
            C.ensure(self)
        except Exception:                                       # noqa: BLE001
            sys.stderr.write(traceback.format_exc())
        return orig(self, *a, **k)
    return fn


def patch_model(mcls, report, grip_cls=None):
    def make_add(orig):
        def add_survey_point(self, name, x, y, z=0.0, code="", desc="", marker=None):
            if not State.enabled:
                return orig(self, name, x, y, z, code, desc, marker)
            return C.create(self, name, x, y, z, code, desc)
        return add_survey_point

    def make_distance(orig):
        def distance(self, e, p):
            if C.is_point(e):
                return math.hypot(float(p[0]) - e.points[0][0], float(p[1]) - e.points[0][1])
            return orig(self, e, p)
        return distance

    def make_snap(orig):
        def snap_points(self, e):
            if C.is_point(e):
                yield (NODE, e.points[0][0], e.points[0][1])
                return
            yield from orig(self, e)
        return snap_points

    def make_grips(orig):
        def grips(self, e):
            if C.is_point(e) and grip_cls is not None:
                return [grip_cls("move", -1, tuple(e.points[0]))]
            return orig(self, e)
        return grips

    _patch(mcls, "addsurveypoint", make_add, report)
    _patch(mcls, "distance", make_distance, report)
    _patch(mcls, "snappoints", make_snap, report)
    _patch(mcls, "grips", make_grips, report)
    for t in ("copy", "mirror", "erase", "restore", "translate", "rotate", "explode"):
        _patch(mcls, t, _post_ensure, report)
    for t in ("pointlist", "pointsxyz"):
        _patch(mcls, t, _pre_ensure, report)


def patch_adapter(acls, qt, report):
    """
    Patch de CLASSE em SceneAdapter._build_one para desenhar CogoPoints.
    NOTA: point_style_layers.install() instala route_points no nível de INSTÂNCIA
    (adapter._build_one = fn), que tem precedência sobre este patch de classe.
    O route_points faz a mesma lógica e serve como rede de segurança caso outro
    módulo também sobrescreva _build_one na instância. Manter ambos (0 falhas).
    """
    def make(orig):
        def build_one(self, e, pen, color):
            if C.is_point(e) and State.enabled:
                return C.render_point(self, e, pen, color, qt)
            return orig(self, e, pen, color)
        return build_one
    return _patch(acls, "buildone", make, report)


def patch_dxf(D, report):
    if D is None:
        report.append("DXF: modulo core.dxf indisponivel")
        return
    calls = getattr(D, "_vc_calls", None)
    if calls is None:
        calls = {"dumps": 0, "loads": 0}
        D._vc_calls = calls
    od, ol = getattr(D, "dumps", None), getattr(D, "loads", None)
    if od is not None and not getattr(od, "_vc_cogo", False):
        def dumps(model, _o=od):
            calls["dumps"] += 1
            return C.dxf_inject(_o(model), C.dxf_records(model))
        dumps._vc_cogo = True
        D.dumps = dumps
        report.append("ok: dxf.dumps (POINT + XDATA)")
    if ol is not None and not getattr(ol, "_vc_cogo", False):
        def loads(text, model, _o=ol):
            calls["loads"] += 1
            stats = _o(text, model)
            n = C.apply_dxf_points(model, C.parse_dxf_points(text))
            if n and isinstance(stats, dict):
                stats["imported"] = stats.get("imported", 0) + n
            return stats
        loads._vc_cogo = True
        D.loads = loads
        report.append("ok: dxf.loads (POINT + XDATA)")
    if od is None or ol is None:
        report.append("FALTA em core.dxf: %s" % ", ".join(n for n, f in (("dumps", od), ("loads", ol)) if f is None))


def _cmd_style(win, args):
    st = C.style(win.model)
    if not args:
        return ["Estilo atual: marcador=%s tamanho=%g px rotulos=%s campos=%s texto=%d px limite_auto=%d" % (
            st["marker"], st["size"], st["labels"], ",".join(st["fields"]), st["text"], st["auto_limit"]),
            "Uso: COGOSTYLE [marcador=cruz|x|ponto|circulo|quadrado|cruzcirculo] [tamanho=8] [rotulos=auto|sim|nao] [campos=numero,nome,cota,desc,cod] [texto=11] [limite=100]"]
    try:
        st.update(C.parse_style(args))
    except ValueError as exc:
        return ["COGOSTYLE: %s" % exc]
    ids = [e.id for e in C.point_entities(win.model)]
    try:
        win.adapter.refresh(ids)
    except Exception as exc:                                    # noqa: BLE001
        return ["Estilo gravado, mas a tela nao atualizou (%s); use REGEN." % exc]
    return ["Estilo aplicado a %d ponto(s)." % len(ids)]


def _cmd_diag(win, report, dxf):
    out = ["COGODIAG: ganchos"] + ["  " + r for r in report]
    out += C.diag_lines(win.model)
    out.append("desenho nativo: %s" % ("ligado" if State.enabled else "DESLIGADO (COGO ON liga)"))
    if dxf is not None:
        c = getattr(dxf, "_vc_calls", None) or {}
        out.append("DXF: chamadas dumps=%s loads=%s" % (c.get("dumps"), c.get("loads")))
    try:
        st = win.state
        n = C.find_attr(st, "osnapmodes")
        out.append("OSNAP modos: %s" % (sorted(getattr(st, n)) if n else "?"))
    except Exception:                                           # noqa: BLE001
        pass
    return out


def install(win, qt=None, dxf_module="auto", grip_cls="auto"):
    report = []
    model = win.model
    try:
        if grip_cls == "auto":
            try:
                grip_cls = _find_grip()
                if grip_cls is None:
                    raise ImportError("Grip")
            except Exception:                                   # noqa: BLE001
                grip_cls = None
                report.append("aviso: classe Grip indisponivel (pontos sem alca)")
        patch_model(type(model), report, grip_cls)
        patch_adapter(type(win.adapter), qt or _qt(), report)
        D = dxf_module
        if D == "auto":
            try:
                from core import dxf as D
            except Exception:                                   # noqa: BLE001
                D = None
        patch_dxf(D, report)
        # (chamadas extras ja feitas no laco acima)
        for _fn, _args in ((X.patch_dxf_read, (report,)),
                           (X.patch_viewport, (win, report, qt if hasattr(qt, "CACHE_BACKGROUND") else None))):
            try:
                _fn(*_args)
            except Exception as exc:                            # noqa: BLE001
                report.append("FALHA em %s: %s" % (_fn.__name__, exc))
        try:
            st = win.state
            n = C.find_attr(st, "osnapmodes")
            modes = getattr(st, n)
            if NODE not in modes:
                _add_mode(st, n, modes)
                report.append("ok: OSNAP node ligado")
        except Exception as exc:                                # noqa: BLE001
            report.append("aviso OSNAP: %s" % exc)
        fixes = C.ensure(model)
        try:
            V.patch_view_limits(win, report)
        except Exception as exc:                                # noqa: BLE001
            report.append("FALHA em patch_view_limits: %s" % exc)
        cm = win.commands
        prev = cm.start

        def start(token, _p=prev):
            text = (token or "").strip()
            try:
                parts = shlex.split(text, posix=False)
            except ValueError:
                parts = text.split()
            cmd = parts[0].upper() if parts else ""
            if cmd in ("PAN", "P"):
                return T.pan_start(win)
            lines = None
            if cmd == "COGOSTYLE":
                lines = _cmd_style(win, parts[1:])
            elif cmd == "COGODIAG":
                lines = _cmd_diag(win, report, D)
            elif cmd == "COGOPERF":
                lines = T.perf_safe(win)
            elif cmd == "COGOCACHE":
                lines = T.cache_lines(win, parts[1:])
            elif cmd == "COGOVIEW":
                lines = V.view_lines(win)
            elif cmd == "COGOMOUSE":
                lines = V.mouse_toggle(win)
            elif cmd in ("COGOCAMADA", "COGOLAYER"):
                lines = X.layer_lines(win, parts[1:])
            elif cmd == "COGO" and len(parts) == 2 and parts[1].upper() in ("ON", "OFF"):
                State.enabled = parts[1].upper() == "ON"
                lines = ["CogoPoints: desenho nativo %s para novos pontos." % ("LIGADO" if State.enabled else "DESLIGADO (cruz + texto)")]
            if lines is None:
                return _p(token)
            cm.cancel(silent=True)
            for ln in lines:
                win.cli.log(ln)
        cm.start = start
        win._vc_cogo_report = report
        bad = [r for r in report if r.startswith(("FALTA", "FALHA"))]
        win.cli.log("CogoPoints ativo (%d gancho(s) ok%s). Comandos: COGOSTYLE, COGODIAG." % (
            sum(1 for r in report if r.startswith("ok")), ", %d com problema - rode COGODIAG" % len(bad) if bad else ""))
        return True
    except Exception:                                           # noqa: BLE001
        sys.stderr.write("VitaCAD cogo:\n" + traceback.format_exc())
        try:
            win.cli.log("CogoPoints: falha ao instalar (veja o console); pontos seguem no modo antigo.")
        except Exception:                                       # noqa: BLE001
            pass
        return False
