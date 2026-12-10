"""VitaCAD - motor de extensoes (equivalente Python do AutoLISP / acad.lsp). Sem Qt.

As extensoes ficam FORA do programa e sao carregadas a cada inicializacao:
  1) <pasta do programa>/extensions/startup.py   (+ autoload.txt)
  2) pasta do usuario: %APPDATA%/VitaCAD/extensions (Windows) ou ~/.vitacad/extensions
     com startup.py e autoload.txt (um caminho por linha, # = comentario)
  3) pastas listadas em VITACAD_EXT_PATH (separadas por ';' no Windows / ':' no Linux)
APPLOAD carrega um arquivo na hora (opcionalmente adicionando ao autoload).

Uma extensao e um .py com a funcao register(ext):

    def register(ext):
        @ext.command("LINHA2", alias="L2")
        def linha2(api):                       # gerador = comando interativo
            p1 = yield api.getpoint("Primeiro ponto: ")
            if p1 is None: return
            p2 = yield api.getpoint("Segundo ponto: ", base=p1)
            if p2 is None: return
            api.add_line(p1, p2)
            api.princ("Comprimento = %s" % api.rtos(api.distance(p1, p2)))

Nada do programa original e alterado: a extensao so usa a API (api.*).
"""
from __future__ import annotations

import hashlib
import importlib.util
import inspect
import math
import os
import re
import sys
import traceback
from dataclasses import dataclass, field

API_VERSION = 1
_NAME_RX = re.compile(r"^[A-Z][A-Z0-9_]{0,30}$")
SETTABLE_VARS = ("grid", "snap", "ortho", "osnap", "polar", "dynamic_input", "grid_spacing",
                 "snap_spacing", "polar_increment", "pickbox_size", "aperture_size")


class ExtensionError(Exception):
    pass


@dataclass
class Request:
    kind: str                 # point | string | real | int | keyword | entity | select
    prompt: str
    default: object = None
    keywords: tuple = ()
    base: tuple | None = None


@dataclass
class CommandDef:
    name: str
    func: object
    doc: str
    ext: str
    aliases: tuple = ()


@dataclass
class LoadedExt:
    path: str
    name: str
    module: object
    commands: list = field(default_factory=list)
    menu_items: list = field(default_factory=list)
    unload_hooks: list = field(default_factory=list)


class ExtensionContext:
    """Objeto recebido por register(ext)."""

    def __init__(self, host, info):
        self._host, self._info = host, info
        self.name, self.path, self.api_version = info.name, info.path, API_VERSION

    @property
    def api(self):
        return self._host.api

    def command(self, name, alias=()):
        names = (alias,) if isinstance(alias, str) else tuple(alias)

        def deco(func):
            self._host._register_command(self._info, name, func, names)
            return func
        return deco

    def menu_item(self, label, command, path="Extensoes"):
        """Adiciona item de menu que executa um comando (nativo ou de extensao)."""
        self._info.menu_items.append((path, label, str(command).upper()))

    def on_unload(self, fn):
        self._info.unload_hooks.append(fn)

    def log(self, msg):
        self._host.log("[%s] %s" % (self.name, msg))


class API:
    """Funcoes disponiveis as extensoes (analogas as do AutoLISP)."""

    def __init__(self, host):
        self._h = host

    # ---- entrada interativa (usar com 'yield') ---------------------------
    def getpoint(self, prompt="Specify point: ", base=None, default=None):
        return Request("point", prompt, default, base=_pt(base) if base is not None else None)

    def getstring(self, prompt="Enter text: ", default=None):
        return Request("string", prompt, default)

    def getreal(self, prompt="Enter number: ", default=None):
        return Request("real", prompt, default)

    def getint(self, prompt="Enter integer: ", default=None):
        return Request("int", prompt, default)

    def getkword(self, prompt, keywords, default=None):
        return Request("keyword", prompt, default, tuple(str(k) for k in keywords))

    def entsel(self, prompt="Select object: "):
        return Request("entity", prompt)

    def ssget(self, prompt="Select objects: "):
        return Request("select", prompt)

    # ---- saida ------------------------------------------------------------
    def princ(self, msg=""):
        self._h.log(str(msg))

    prompt = princ

    def alert(self, msg):
        self._h.alert(str(msg))

    # ---- desenho ----------------------------------------------------------
    def add_line(self, p1, p2, layer=None):
        return self._h._draw(layer, lambda m: m.line(_pt(p1), _pt(p2)))

    def add_circle(self, center, radius, layer=None):
        return self._h._draw(layer, lambda m: m.circle(_pt(center), float(radius)))

    def add_polyline(self, pts, closed=False, layer=None):
        return self._h._draw(layer, lambda m: m.polyline([_pt(p) for p in pts], bool(closed)))

    def add_rect(self, p1, p2, layer=None):
        return self._h._draw(layer, lambda m: m.rect(_pt(p1), _pt(p2)))

    def add_arc(self, p1, p2, p3, layer=None):
        return self._h._draw(layer, lambda m: m.arc(_pt(p1), _pt(p2), _pt(p3)))

    def add_text(self, pos, text, height=None, rotation_deg=0.0, layer=None):
        def f(m):
            if height is None:
                return m.text(_pt(pos), str(text))
            return m.text(_pt(pos), str(text), float(height), float(rotation_deg))
        return self._h._draw(layer, f)

    def erase(self, ids):
        self._h.model.erase(list(ids))
        self._h.changed()

    def move(self, ids, dx, dy):
        self._h.model.translate(list(ids), float(dx), float(dy))
        self._h.changed()

    def copy(self, ids, dx, dy):
        r = self._h.model.copy(list(ids), float(dx), float(dy))
        self._h.changed()
        return r

    def rotate(self, ids, base, deg):
        self._h.model.rotate(list(ids), _pt(base), float(deg))
        self._h.changed()

    def set_layer(self, ids, layer):
        self._h._ensure_layer(layer)
        for i in ids:
            if i in self._h.model.entities:
                self._h.model.entities[i].layer = layer
        self._h.changed()

    # ---- consulta ---------------------------------------------------------
    def entget(self, eid):
        e = self._h.model.entities.get(eid)
        if e is None:
            return None
        return {"id": e.id, "type": e.kind.upper(), "layer": e.layer,
                "points": [tuple(p) for p in e.points], "radius": e.radius,
                "closed": e.closed, "text": e.text, "height": e.height,
                "rotation": e.rotation}

    def entities(self, kind=None, layer=None):
        out = []
        for e in self._h.model.entities.values():
            if kind and e.kind.upper() != str(kind).upper():
                continue
            if layer and e.layer != layer:
                continue
            out.append(e.id)
        return out

    def entlast(self):
        ids = list(self._h.model.entities)
        return ids[-1] if ids else None

    def layers(self):
        m = self._h.model
        return list(getattr(m, "layer_names", None) or m.layers)

    @property
    def current_layer(self):
        return self._h.model.current_layer

    @current_layer.setter
    def current_layer(self, name):
        self._h._ensure_layer(name)
        self._h.model.current_layer = name

    def getvar(self, name):
        n = str(name).lower()
        if n not in SETTABLE_VARS:
            raise ExtensionError("variavel desconhecida: " + str(name))
        return getattr(self._h.state, n)

    def setvar(self, name, value):
        n = str(name).lower()
        if n not in SETTABLE_VARS:
            raise ExtensionError("variavel nao permitida: " + str(name))
        setattr(self._h.state, n, value)

    # ---- comandos nativos / vista -------------------------------------------
    def command(self, name):
        """Inicia um comando nativo (ex.: api.command('ZOOM')) apos o fim da extensao."""
        self._h._deferred.append(str(name))

    def regen(self):
        self._h.changed()

    # ---- matematica (nomes do AutoLISP) -------------------------------------
    @staticmethod
    def distance(p1, p2):
        return math.hypot(p2[0] - p1[0], p2[1] - p1[1])

    @staticmethod
    def angle(p1, p2):
        return math.atan2(p2[1] - p1[1], p2[0] - p1[0]) % (2 * math.pi)

    @staticmethod
    def polar(p, ang, dist):
        return (p[0] + dist * math.cos(ang), p[1] + dist * math.sin(ang))

    @staticmethod
    def midpoint(p1, p2):
        return ((p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0)

    @staticmethod
    def inters(a1, a2, b1, b2, on_segments=True):
        d = (a2[0] - a1[0]) * (b2[1] - b1[1]) - (a2[1] - a1[1]) * (b2[0] - b1[0])
        if abs(d) < 1e-12:
            return None
        t = ((b1[0] - a1[0]) * (b2[1] - b1[1]) - (b1[1] - a1[1]) * (b2[0] - b1[0])) / d
        u = ((b1[0] - a1[0]) * (a2[1] - a1[1]) - (b1[1] - a1[1]) * (a2[0] - a1[0])) / d
        if on_segments and not (-1e-12 <= t <= 1 + 1e-12 and -1e-12 <= u <= 1 + 1e-12):
            return None
        return (a1[0] + t * (a2[0] - a1[0]), a1[1] + t * (a2[1] - a1[1]))

    @staticmethod
    def rtos(x, precision=4):
        return ("%.*f" % (int(precision), float(x)))

    @staticmethod
    def angtos(rad, precision=2):
        return ("%.*f" % (int(precision), math.degrees(rad) % 360.0))

    @staticmethod
    def deg2rad(d):
        return math.radians(d)

    @staticmethod
    def rad2deg(r):
        return math.degrees(r)


def _pt(p):
    return (float(p[0]), float(p[1]))


def _num(text):
    return float(str(text).strip().replace(",", "."))


class ExtensionHost:
    """Carrega extensoes e conduz comandos-gerador de forma interativa."""

    def __init__(self, model, state=None, cli=None, refresh=None, manager=None,
                 builtin_names=(), app_dir=None, user_dir=None, alert=None, hooks=None):
        self.model, self.state, self.cli = model, state, cli
        self._refresh = refresh
        self.manager = manager
        self.builtin = {str(n).upper() for n in builtin_names}
        self.app_dir = app_dir
        self.user_dir = user_dir if user_dir is not None else default_user_dir()
        self._alert = alert
        self.hooks = hooks or {}
        self.api = API(self)
        self.commands = {}
        self.aliases = {}
        self.loaded = {}
        self.pending = None
        self._run = None
        self._deferred = []
        self._sel = []
        self.last_point = None

    def log(self, msg):
        if self.cli is not None:
            self.cli.log(str(msg))

    def alert(self, msg):
        if self._alert:
            self._alert(msg)
        else:
            self.log(msg)

    def changed(self):
        if self._refresh:
            self._refresh()

    @property
    def active(self):
        return self._run is not None

    def _ensure_layer(self, name):
        m = self.model
        names = list(getattr(m, "layer_names", None) or m.layers)
        if name not in names and hasattr(m, "add_layer"):
            m.add_layer(name)

    def _draw(self, layer, fn):
        m = self.model
        prev = m.current_layer
        try:
            if layer:
                self._ensure_layer(layer)
                m.current_layer = layer
            eid = fn(m)
        finally:
            m.current_layer = prev
        self.changed()
        return eid

    def has_command(self, token):
        t = str(token or "").strip().upper()
        return t in self.commands or t in self.aliases

    def _register_command(self, info, name, func, aliases):
        n = str(name).strip().upper()
        if not _NAME_RX.match(n):
            raise ExtensionError("nome de comando invalido: %r (use A-Z, 0-9, _)" % name)
        if n in self.builtin:
            raise ExtensionError("'%s' e um comando nativo; escolha outro nome" % n)
        if n in self.commands and self.commands[n].ext != info.name:
            raise ExtensionError("'%s' ja definido por '%s'" % (n, self.commands[n].ext))
        al = []
        for a in aliases:
            a = str(a).strip().upper()
            if not _NAME_RX.match(a) or a in self.builtin or a in self.commands:
                raise ExtensionError("alias invalido ou em uso: " + a)
            al.append(a)
        self.commands[n] = CommandDef(n, func, (inspect.getdoc(func) or "").strip(), info.name, tuple(al))
        for a in al:
            self.aliases[a] = n
        info.commands.append(n)

    def load_file(self, path):
        path = os.path.abspath(path)
        if path in self.loaded:
            self.unload(path)
        if not os.path.isfile(path):
            self.log("Extensao nao encontrada: " + path)
            return False
        name = os.path.splitext(os.path.basename(path))[0]
        mod_name = "vitacad_ext_%s_%s" % (re.sub(r"\W", "_", name), hashlib.md5(path.encode()).hexdigest()[:6])
        info = LoadedExt(path, name, None)
        try:
            spec = importlib.util.spec_from_file_location(mod_name, path)
            mod = importlib.util.module_from_spec(spec)
            sys.modules[mod_name] = mod
            info.module = mod
            spec.loader.exec_module(mod)
            reg = getattr(mod, "register", None)
            if reg is None:
                raise ExtensionError("a extensao precisa definir register(ext)")
            self.loaded[path] = info
            reg(ExtensionContext(self, info))
        except Exception as exc:
            self._drop(path, info)
            self.log("Falha ao carregar %s: %s" % (name, exc))
            self.log(traceback.format_exc(limit=3).rstrip())
            return False
        self.log("Extensao carregada: %s (%s)" % (name, ", ".join(info.commands) or "sem comandos"))
        return True

    def _drop(self, path, info=None):
        info = info or self.loaded.get(path)
        self.loaded.pop(path, None)
        if info is None:
            return
        for n in info.commands:
            cd = self.commands.pop(n, None)
            if cd:
                for a in cd.aliases:
                    self.aliases.pop(a, None)
        for hook in info.unload_hooks:
            try:
                hook()
            except Exception:
                pass
        if info.module is not None:
            sys.modules.pop(info.module.__name__, None)

    def unload(self, path_or_name):
        key = str(path_or_name)
        for p, info in list(self.loaded.items()):
            if p == os.path.abspath(key) or info.name == key:
                self._drop(p, info)
                self.log("Extensao descarregada: " + info.name)
                return True
        return False

    def reload_all(self):
        paths = list(self.loaded)
        for p in paths:
            self.load_file(p)
        return len(paths)

    def search_dirs(self):
        dirs = []
        if self.app_dir:
            dirs.append(os.path.join(self.app_dir, "extensions"))
        if self.user_dir:
            dirs.append(self.user_dir)
        for d in os.environ.get("VITACAD_EXT_PATH", "").split(os.pathsep):
            if d.strip():
                dirs.append(d.strip())
        seen, out = set(), []
        for d in dirs:
            a = os.path.abspath(d)
            if a not in seen:
                seen.add(a)
                out.append(a)
        return out

    def load_startup(self):
        n = 0
        for d in self.search_dirs():
            try:
                os.makedirs(d, exist_ok=True)
            except OSError:
                continue
            files = []
            sp = os.path.join(d, "startup.py")
            if os.path.isfile(sp):
                files.append(sp)
            files += self.read_autoload(d)
            for f in files:
                if os.path.isfile(f) and self.load_file(f):
                    n += 1
        return n

    @staticmethod
    def read_autoload(d):
        lst = os.path.join(d, "autoload.txt")
        out = []
        if os.path.isfile(lst):
            with open(lst, encoding="utf-8") as fh:
                for ln in fh:
                    s = ln.strip()
                    if s and not s.startswith("#"):
                        out.append(s if os.path.isabs(s) else os.path.join(d, s))
        return out

    def add_autoload(self, path):
        d = self.user_dir
        os.makedirs(d, exist_ok=True)
        lst = os.path.join(d, "autoload.txt")
        path = os.path.abspath(path)
        cur = self.read_autoload(d)
        if path in [os.path.abspath(c) for c in cur]:
            return False
        with open(lst, "a", encoding="utf-8") as fh:
            fh.write(path + "\n")
        return True

    def remove_autoload(self, path):
        d = self.user_dir
        lst = os.path.join(d, "autoload.txt")
        if not os.path.isfile(lst):
            return False
        path = os.path.abspath(path)
        with open(lst, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
        keep = []
        for ln in lines:
            s = ln.strip()
            if s and not s.startswith("#"):
                full = s if os.path.isabs(s) else os.path.join(d, s)
                if os.path.abspath(full) == path:
                    continue
            keep.append(ln)
        with open(lst, "w", encoding="utf-8") as fh:
            fh.write("\n".join(keep) + ("\n" if keep else ""))
        return len(keep) != len(lines)

    def menu_items(self):
        out = []
        for info in self.loaded.values():
            out += [(p, l, c, info.name) for (p, l, c) in info.menu_items]
        return out

    def describe(self):
        lines = []
        for p, info in self.loaded.items():
            lines.append("%s  [%s]" % (info.name, p))
            for n in info.commands:
                cd = self.commands[n]
                al = (" (alias: " + ", ".join(cd.aliases) + ")") if cd.aliases else ""
                lines.append("   %s%s  %s" % (n, al, cd.doc.splitlines()[0] if cd.doc else ""))
        return lines

    def run(self, token):
        t = str(token).strip().upper()
        t = self.aliases.get(t, t)
        cd = self.commands.get(t)
        if cd is None:
            self.log("Comando de extensao desconhecido: " + str(token))
            return False
        if self._run is not None:
            self.log("Ja existe um comando de extensao em andamento (Esc para cancelar).")
            return False
        self.log("Command: " + cd.name)
        if self.manager is not None and hasattr(self.manager, "begin_macro"):
            try:
                self.manager.begin_macro(cd.name)
            except Exception:
                pass
        if self.hooks.get("begin"):
            self.hooks["begin"](cd.name)
        try:
            res = cd.func(self.api)
        except Exception:
            self._error(cd.name)
            return False
        if inspect.isgenerator(res):
            self._run = (cd, res)
            self._advance(None)
        else:
            self._finish()
        return True

    def _error(self, name):
        self.log("Erro na extensao %s:" % name)
        self.log(traceback.format_exc(limit=4).rstrip())
        self._finish(error=True)

    def _advance(self, value):
        cd, gen = self._run
        try:
            req = gen.send(value)
        except StopIteration:
            self._finish()
            return
        except Exception:
            self._error(cd.name)
            return
        if not isinstance(req, Request):
            self.log("A extensao deve fazer 'yield api.get...()'; recebido: %r" % (req,))
            gen.close()
            self._finish(error=True)
            return
        self.pending = req
        self._sel = []
        if req.base is not None and self.state is not None:
            try:
                self.state.base_point = _qpt(req.base)
            except Exception:
                pass
        self._prompt()

    def _prompt(self):
        r = self.pending
        extra = ""
        if r.kind == "keyword":
            extra = " [" + "/".join(r.keywords) + "]"
        if r.default is not None and r.kind != "point":
            extra += " <%s>" % (r.default,)
        if self.cli is not None:
            self.cli.prompt(r.prompt + extra)

    def _finish(self, error=False):
        self._run, self.pending = None, None
        if self.manager is not None and hasattr(self.manager, "end_macro"):
            try:
                self.manager.end_macro()
            except Exception:
                pass
        if self.state is not None:
            try:
                self.state.base_point = None
            except Exception:
                pass
        if self.hooks.get("end"):
            self.hooks["end"]()
        self.changed()
        deferred, self._deferred = self._deferred, []
        if self.cli is not None:
            self.cli.prompt("Command:")
        for d in deferred:
            if self.manager is not None:
                self.manager.start(d)

    def cancel(self):
        if self._run is None:
            return
        try:
            self._run[1].close()
        except Exception:
            pass
        self.log("*Cancel*")
        self._finish()

    def _resume(self, value):
        self.pending = None
        self._advance(value)

    def feed_text(self, text):
        r = self.pending
        if r is None:
            return
        t = (text or "").strip()
        k = r.kind
        if k == "select":
            if t == "":
                ids, self._sel = self._sel, []
                self._resume(ids)
            else:
                self.log("Clique nos objetos e pressione Enter.")
            return
        if t == "":
            return self._resume(r.default)
        try:
            if k == "string":
                return self._resume(t)
            if k == "real":
                return self._resume(_num(t))
            if k == "int":
                return self._resume(int(round(_num(t))))
            if k == "keyword":
                up = t.upper()
                for kw in r.keywords:
                    if kw.upper() == up:
                        return self._resume(kw)
                hits = [kw for kw in r.keywords if kw.upper().startswith(up)]
                if len(hits) == 1:
                    return self._resume(hits[0])
                raise ValueError("opcao invalida")
            if k == "point":
                p = self._parse_point(t, r.base)
                self.last_point = p
                return self._resume(p)
            if k == "entity":
                raise ValueError("clique em um objeto")
        except ValueError as exc:
            self.log("Entrada invalida: %s" % exc)
            self._prompt()

    def _parse_point(self, t, base):
        rel = t.startswith("@")
        s = t[1:] if rel else t
        ref = base or self.last_point or (0.0, 0.0)
        if "<" in s:
            d, a = s.split("<", 1)
            dist, ang = _num(d), math.radians(_num(a))
            dx, dy = dist * math.cos(ang), dist * math.sin(ang)
            return (ref[0] + dx, ref[1] + dy) if rel else (dx, dy)
        parts = [x for x in re.split(r"[,;\s]+", s.strip()) if x]
        if len(parts) != 2:
            raise ValueError("ponto deve ser x,y")
        x, y = _num(parts[0]), _num(parts[1])
        return (ref[0] + x, ref[1] + y) if rel else (x, y)

    def feed_point(self, p):
        r = self.pending
        if r is None:
            return
        pt = (float(p[0]), float(p[1]))
        if r.kind == "point":
            self.last_point = pt
            return self._resume(pt)
        if r.kind in ("entity", "select"):
            tol = 6.0
            vp = getattr(self.manager, "viewport", None)
            if vp is not None and hasattr(vp, "units_per_pixel"):
                tol = 6.0 * vp.units_per_pixel
            eid = self.model.pick(pt, tol)
            if eid is None:
                self.log("0 found")
                return
            if r.kind == "entity":
                return self._resume(eid)
            if eid in self._sel:
                self._sel.remove(eid)
            else:
                self._sel.append(eid)
            self.log("%d selecionado(s)" % len(self._sel))
            return
        self.log("Digite o valor no teclado.")


def _qpt(p):
    try:
        from PySide6.QtCore import QPointF
        return QPointF(float(p[0]), float(p[1]))
    except Exception:
        return p


def default_user_dir():
    if os.name == "nt":
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
        return os.path.join(base, "VitaCAD", "extensions")
    return os.path.join(os.path.expanduser("~"), ".vitacad", "extensions")
