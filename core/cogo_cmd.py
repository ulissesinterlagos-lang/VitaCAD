from __future__ import annotations
import os
import re
import sys
import traceback

from core import cogo as C
from core import cogo_table as T

NAMES = {"CPOINT", "CPEDIT", "CPLIST", "CPGROUP", "CPCONV", "CPTABLE"}
ARG_NAMES = {"CPOINT", "CPEDIT", "CPLIST", "CPGROUP", "CPCONV", "CPTABLE"}
OPT_RX = re.compile(r"^(z|cota|cod|codigo|desc|descricao|nome|prefixo)\s*=\s*(.*?)$", re.I)
NUM_SPLIT = re.compile(r"[;,\s]+")
# Número puro: dígitos, opcional sinal, opcional ponto decimal; NÃO vírgula nem ponto-e-vírgula
PURE_NUM_RX = re.compile(r"^[+-]?\d+(\.\d+)?$")
HELP = {
    "CPOINT": "CPOINT [Z=cota] [COD=codigo] [DESC=texto] [NOME=exato] [PREFIXO=prefixo] - clique ou digite x,y[,z]; ENTER termina",
    "CPEDIT": "CPEDIT <nome|#numero|SEL> campo=valor ... (nome numero e n z zorto cod desc grupos) | sem argumentos: clique no ponto",
    "CPLIST": "CPLIST [filtro] [ORD=campo[-]] [CSV=arq [SEP=;] [DEC=,]] [MAX=n] [SEL] [ZOOM]  filtros: texto, cod=POSTE, cota>=590, numero=1:50, grupo=A",
    "CPGROUP": "CPGROUP LIST | ADD <grupo> [filtro|SEL] | REMOVE <grupo> [filtro|SEL] | DELETE <grupo> | SEL <grupo> [ZOOM] | SHOW <grupo>",
    "CPCONV": "CPCONV [CHECK] - troca pontos antigos (cruz+texto) por CogoPoints; desfaz com UNDO",
    "CPTABLE": "CPTABLE [filtro] - abre a tabela de pontos (editavel)",
}


def _rect(x, y, w, h):
    try:
        from PySide6.QtCore import QRectF
        return QRectF(x, y, w, h)
    except Exception:
        return (x, y, w, h)


def _selected_points(win):
    sel = set(getattr(win.adapter, "selected", set()) or set())
    return [i for i in sorted(sel) if i in win.model.entities and C.is_point(win.model.entities[i])]


def _ids_for(win, tokens):
    # SEL = pontos selecionados; senao filtro.
    if tokens and tokens[0].upper() == "SEL":
        return _selected_points(win), "selecao"
    if not tokens:
        return _selected_points(win), "selecao"
    text = " ".join(tokens)
    return [r["id"] for r in T.filter_rows(T.rows(win.model), text)], "filtro"


def _fmt_row(r):
    zo = "" if r["z_ortho"] is None else "%.3f" % r["z_ortho"]
    return "%5d %-12s %13.3f %14.3f %9.3f %-8s %-6s %s%s" % (r["number"], r["name"][:12], r["x"], r["y"], r["z"], zo, r["code"][:6], r["desc"][:30],
                                                         (" [" + ",".join(r["groups"]) + "]") if r["groups"] else "")


def _zoom(win, rs):
    rect = T.zoom_rect(rs)
    if rect is None:
        return False
    try:
        win.viewport.zoom_window(_rect(*rect))
        return True
    except Exception:
        return False


def cmd_list(win, args):
    opts, filt = {}, []
    for a in args:
        k, eq, v = a.partition("=")
        if eq and k.upper() in ("ORD", "CSV", "SEP", "DEC", "MAX"):
            opts[k.upper()] = v
        elif a.upper() in ("SEL", "ZOOM"):
            opts[a.upper()] = True
        else:
            filt.append(a)
    try:
        rs = T.filter_rows(T.rows(win.model), " ".join(filt))
        ordv = opts.get("ORD", "numero")
        desc = ordv.endswith("-")
        rs = T.sort_rows(rs, ordv.rstrip("-+") or "numero", desc)
    except ValueError as exc:
        return ["CPLIST: %s" % exc]
    total = len(T.rows(win.model))
    out = []
    if "CSV" in opts:
        path = opts["CSV"]
        if not os.path.splitext(path)[1]:
            path += ".csv"
        try:
            n = T.write_csv(os.path.abspath(path), rs, opts.get("SEP", ";") or ";", opts.get("DEC", ".") or ".")
        except OSError as exc:
            return ["CPLIST: nao foi possivel gravar %s (%s)" % (path, exc)]
        out.append("CPLIST: %d ponto(s) gravado(s) em %s" % (n, os.path.abspath(path)))
    else:
        try:
            mx = max(1, int(opts.get("MAX", 60)))
        except ValueError:
            mx = 60
        if rs:
            out.append("%5s %-12s %13s %14s %9s %-8s %-6s %s" % ("No", "Nome", "E", "N", "Z", "Zorto", "Cod", "Descricao"))
        out += [_fmt_row(r) for r in rs[:mx]]
        if len(rs) > mx:
            out.append("... mostrando %d de %d (use MAX=n ou CSV=arquivo)" % (mx, len(rs)))
        out.append("CPLIST: %d de %d ponto(s)%s" % (len(rs), total, (" | filtro: " + " ".join(filt)) if filt else ""))
    if opts.get("SEL") or opts.get("ZOOM"):
        win.adapter.set_selection({r["id"] for r in rs})
    if opts.get("ZOOM"):
        out.append("ZOOM aplicado." if _zoom(win, rs) else "ZOOM: nada para enquadrar.")
    return out


def _find_target(win, token):
    t = token.strip()
    rs = T.rows(win.model)
    if t.startswith("#"):
        n = T._num(t[1:])
        hit = [r for r in rs if n is not None and r["number"] == int(n)]
    else:
        hit = [r for r in rs if r["name"] == t] or [r for r in rs if r["name"].lower() == t.lower()]
    return hit[0] if hit else None


def _parse_edit(args):
    f = {}
    for a in args:
        k, eq, v = a.partition("=")
        key = T.FIELD_ALIAS.get(k.lower())
        if not eq or key is None or key not in T.EDITABLE:
            raise ValueError("campo invalido: %s (use nome, numero, e, n, cota, zorto, cod, desc, grupos)" % a)
        f[key] = v.strip("\"'")
    return f


def cmd_edit(win, args):
    if not args:
        return None
    try:
        if args[0].upper() == "SEL":
            ids, fields = _selected_points(win), _parse_edit(args[1:])
            if not ids:
                return ["CPEDIT: nenhum ponto selecionado."]
            bad = [k for k in fields if k in ("name", "number", "x", "y")]
            if bad:
                return ["CPEDIT SEL: %s so se aplica a um ponto por vez." % ", ".join(bad)]
        else:
            r = _find_target(win, args[0])
            if r is None:
                return ["CPEDIT: ponto '%s' nao encontrado (use o nome ou #numero)." % args[0]]
            ids, fields = [r["id"]], _parse_edit(args[1:])
            if not fields:
                return [_fmt_row(r), HELP["CPEDIT"]]
    except ValueError as exc:
        return ["CPEDIT: %s" % exc]
    cm = win.commands
    cm.push_undo()
    ok_n, msgs = 0, []
    for i in ids:
        ok, msg = T.edit_point(win.model, i, **fields)
        if ok:
            ok_n += 1
        else:
            msgs.append("CPEDIT: %s" % msg)
    if not ok_n:
        getattr(cm, "pop_undo", lambda: None)()
        return msgs or ["CPEDIT: nada alterado."]
    try:
        win.adapter.refresh(ids)
    except Exception:
        pass
    return msgs + ["CPEDIT: %d ponto(s) alterado(s)." % ok_n]


def cmd_group(win, args):
    sub = args[0].upper() if args else "LIST"
    rest = args[1:]
    m = win.model
    try:
        if sub == "LIST":
            gc = T.group_counts(m)
            return ["  %-24s %d ponto(s)" % (g, n) for g, n in gc.items()] + ["CPGROUP: %d grupo(s)." % len(gc)] if gc else ["CPGROUP: nenhum grupo. " + HELP["CPGROUP"]]
        if sub in ("ADD", "NEW", "REMOVE", "DEL"):
            if not rest:
                return [HELP["CPGROUP"]]
            g = T.parse_groups([rest[0]])[0]
            ids, src = _ids_for(win, rest[1:])
            if not ids:
                return ["CPGROUP: nenhum ponto na %s." % src]
            win.commands.push_undo()
            n = T.add_to_group(m, ids, g) if sub in ("ADD", "NEW") else T.remove_from_group(m, ids, g)
            return ["CPGROUP %s: %d ponto(s) %s." % (g, n, "adicionado(s)" if sub in ("ADD", "NEW") else "removido(s)")]
        if sub in ("DELETE", "DROP"):
            if not rest:
                return [HELP["CPGROUP"]]
            g = T.parse_groups([rest[0]])[0]
            win.commands.push_undo()
            return ["CPGROUP: grupo %s apagado (%d ponto(s) mantidos)." % (g, T.delete_group(m, g))]
        if sub in ("SEL", "SHOW"):
            if not rest:
                return [HELP["CPGROUP"]]
            g = T.parse_groups([rest[0]])[0]
            if sub == "SHOW":
                return cmd_list(win, ["grupo=" + g])
            ids = T.group_ids(m, g)
            win.adapter.set_selection(set(ids))
            out = ["CPGROUP %s: %d ponto(s) selecionado(s)." % (g, len(ids))]
            if any(a.upper() == "ZOOM" for a in rest[1:]):
                out.append("ZOOM aplicado." if _zoom(win, [r for r in T.rows(m) if r["id"] in set(ids)]) else "ZOOM: grupo vazio.")
            return out
    except ValueError as exc:
        return ["CPGROUP: %s" % exc]
    return [HELP["CPGROUP"]]


def cmd_conv(win, args):
    legacy = T.detect_legacy(win.model)
    if not legacy:
        return ["CPCONV: nenhum ponto antigo (cruz + texto) encontrado."]
    if args and args[0].upper() in ("CHECK", "?"):
        names = [d["name"] or "(sem nome)" for d in legacy]
        return ["CPCONV: %d ponto(s) antigo(s): %s%s" % (len(legacy), ", ".join(names[:12]), " ..." if len(names) > 12 else ""),
                "Rode CPCONV para converter (UNDO desfaz). Textos de nome/cota sao reconhecidos pela posicao; codigo e descricao dos pontos antigos de DXF nao sao recuperaveis."]
    cm = win.commands
    cm.push_undo()
    res = T.convert_legacy(win.model)
    try:
        win.adapter.remove(set(res["removed"]))
        for i in res["created"]:
            win.adapter.add(i)
    except Exception:
        try:
            win.adapter.rebuild()
        except Exception:
            pass
    out = ["CPCONV: %d ponto(s) convertido(s) em CogoPoint (%d entidade(s) antiga(s) removida(s))." % (res["converted"], len(res["removed"]))]
    if res["renamed"]:
        out.append("%d ponto(s) sem nome ou com nome repetido receberam nome P#." % res["renamed"])
    return out


def cmd_table(win, args):
    opener = getattr(win, "cogo_table", None)
    if opener is None:
        return ["CPTABLE: janela da tabela indisponivel (ui.cogo_table_ui nao instalado). Use CPLIST."]
    opener.open(" ".join(args))
    return ["CPTABLE: tabela aberta."]


HANDLERS = {"CPLIST": cmd_list, "CPEDIT": cmd_edit, "CPGROUP": cmd_group, "CPCONV": cmd_conv, "CPTABLE": cmd_table}


class PointSession:
    def __init__(self, cm, win):
        self.cm, self.win = cm, win
        self.opts, self.n = {"z": 0.0, "code": "", "desc": "", "prefix": "", "exact_name": ""}, 0

    def prompt(self):
        o = self.opts
        self.cm.cli.prompt("Specify point (clique ou x,y[,z]) or [Z=cota COD=codigo DESC=texto NOME=exato PREFIXO=prefixo] <Z=%s COD=%s>:" % ("%g" % o["z"], o["code"] or "-"))

    def begin(self):
        cm = self.cm
        cm._cmd, cm._step, cm._pts, cm._sel = "CPOINT", 0, [], set()
        cm.state.begin_command("CPOINT")
        cm.cli.log("Command: CPOINT")
        self.prompt()

    def _next_name(self):
        sp = C.sp_dict(self.win.model)
        used = set(sp) | {str(p.cp.get("name")) for p in C.point_entities(self.win.model)}
        # Se NOME=exato foi dado, usa o nome exato (sem auto-numeração se disponível)
        exact = self.opts.get("exact_name", "")
        if exact:
            if exact in used:
                # Nome já existe: avisa e auto-numera o nome exato
                self.cm.cli.log("CPOINT: nome '%s' ja existe; auto-numerando." % exact)
                i = 1
                while "%s%d" % (exact, i) in used:
                    i += 1
                return "%s%d" % (exact, i)
            else:
                return exact
        # Senão usa PREFIXO com auto-numeração
        pre = self.opts.get("prefix", "")
        if not pre:
            return ""
        i = 1
        if pre not in used:
            return pre
        while "%s%d" % (pre, i) in used:
            i += 1
        return "%s%d" % (pre, i)

    def create(self, x, y, z=None):
        m, cm = self.win.model, self.cm
        cm.push_undo()
        try:
            name = C.create(m, self._next_name(), x, y, self.opts["z"] if z is None else z, self.opts["code"], self.opts["desc"])
        except Exception as exc:
            getattr(cm, "pop_undo", lambda: None)()
            cm.cli.log("CPOINT: falha ao criar o ponto (%s)." % exc)
            return
        for i in C.sp_dict(m)[name].ids:
            self.win.adapter.add(i)
        e = m.entities[C.sp_dict(m)[name].ids[0]]
        self.n += 1
        cm.cli.log("CPOINT %s (#%d) E=%.3f N=%.3f Z=%.3f" % (name, e.cp["number"], x, y, e.cp["z"]))
        self.prompt()

    def on_point(self, p):
        self.create(float(p.x()), float(p.y()))
        return True

    def submit(self, text):
        t = (text or "").strip()
        if not t:
            self.confirm()
            return True
        # Divide a linha em tokens (respeita aspas) e processa cada um
        tokens = T.split_args(t)
        # Acumula tokens numéricos para coordenadas separadas por espaço
        num_buffer = []
        # Coordenadas completas encontradas (de token único com separador ou par de números)
        coord_pairs = []  # lista de (x, y, z_or_None)
        i = 0
        while i < len(tokens):
            tok = tokens[i]
            m = OPT_RX.match(tok)
            if m:
                # Se temos números no buffer, forma par de coordenadas
                if len(num_buffer) >= 2:
                    nums = [T._num(x) for x in num_buffer[:3]]  # max 3
                    if all(n is not None for n in nums[:2]):
                        coord_pairs.append((nums[0], nums[1], nums[2] if len(nums) == 3 else None))
                    num_buffer.clear()
                k, v = m.group(1).lower(), m.group(2).strip()
                # Detecta se o valor original tinha aspas
                had_quotes = (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'"))
                v = v.strip("\"'")
                # Se valor não tinha aspas e próximo token não parece opção/coordenada, consome tokens até achar uma opção ou coordenada
                if not had_quotes and k in ("desc", "descricao", "cod", "codigo", "nome", "prefixo"):
                    j = i + 1
                    parts = []
                    while j < len(tokens):
                        next_tok = tokens[j]
                        next_opt = OPT_RX.match(next_tok)
                        next_num = PURE_NUM_RX.match(next_tok)
                        if next_opt or (next_num is not None and not next_tok.startswith("@")):
                            break
                        parts.append(next_tok)
                        j += 1
                    if parts:
                        v = v + " " + " ".join(parts)
                        i = j - 1
                if k in ("z", "cota"):
                    n = T._num(v)
                    if n is None:
                        self.cm.cli.log("CPOINT: cota invalida.")
                    else:
                        self.opts["z"] = n
                elif k in ("cod", "codigo"):
                    self.opts["code"] = v[:200]
                elif k in ("desc", "descricao"):
                    self.opts["desc"] = v[:200]
                elif k in ("nome",):
                    # NOME=exato: usa o nome exato sem auto-numeração
                    if v and not T._NAME_RX.match(v):
                        self.cm.cli.log("CPOINT: nome invalido.")
                    else:
                        self.opts["exact_name"] = v
                elif k in ("prefixo",):
                    # PREFIXO=prefixo: usa como prefixo com auto-numeração
                    if v and not T._NAME_RX.match(v):
                        self.cm.cli.log("CPOINT: prefixo invalido.")
                    else:
                        self.opts["prefix"] = v
                i += 1
                continue
            # Não é opção: verifica se é número PURO (parte de coordenadas) - sem vírgula/semicolon
            if PURE_NUM_RX.match(tok) and not tok.startswith("@"):
                num_buffer.append(tok)
                i += 1
                continue
            # Token não é número puro nem opção: forma par do buffer se houver
            if len(num_buffer) >= 2:
                nums = [T._num(x) for x in num_buffer[:3]]
                if all(n is not None for n in nums[:2]):
                    coord_pairs.append((nums[0], nums[1], nums[2] if len(nums) == 3 else None))
                num_buffer.clear()
            # Tenta split interno (ex: "511000,7926000" ou "511000;7926000")
            parts = [x for x in NUM_SPLIT.split(tok) if x]
            nums = [T._num(x) for x in parts]
            if 2 <= len(parts) <= 3 and all(n is not None for n in nums) and not tok.startswith("@"):
                coord_pairs.append((nums[0], nums[1], nums[2] if len(nums) == 3 else None))
                i += 1
                continue
            # Token não reconhecido - retorna False para o handler externo processar
            return False
        # Fim do loop: processa buffer residual
        if len(num_buffer) >= 2:
            nums = [T._num(x) for x in num_buffer[:3]]
            if all(n is not None for n in nums[:2]):
                coord_pairs.append((nums[0], nums[1], nums[2] if len(nums) == 3 else None))
        # Cria todos os pontos coletados com as opções atuais
        for x, y, z in coord_pairs:
            self.create(x, y, z)
        self.prompt()
        return True

    def confirm(self):
        self.cm._finish("CPOINT: %d ponto(s) criado(s)." % self.n)


class PickSession:
    def __init__(self, cm, win):
        self.cm, self.win = cm, win

    def begin(self):
        cm = self.cm
        cm._cmd, cm._step, cm._pts, cm._sel = "CPEDIT", 0, [], set()
        cm.state.begin_command("CPEDIT")
        cm.cli.log("Command: CPEDIT")
        cm.cli.prompt("Select point to edit (clique no ponto):")
        try:
            from core import area_fillet_cmd as A
            A.set_pick(cm, True)
        except Exception:
            pass

    def on_point(self, p):
        m = self.win.model
        tol = 6.0 * self.win.viewport.units_per_pixel
        eid = m.pick((float(p.x()), float(p.y())), tol)
        e = m.entities.get(eid) if eid is not None else None
        if e is None or not C.is_point(e):
            self.cm.cli.log("Selecione um CogoPoint.")
            return True
        r = T.row_of(e)
        self.win.adapter.set_selection({e.id})
        # Mostra o painel Propriedades (dock esquerdo, aba Propriedades)
        try:
            dock = getattr(self.win, "dock_left", None)
            tabs = getattr(self.win, "tabs", None)
            if dock is not None and tabs is not None:
                dock.show()
                tabs.setCurrentWidget(self.win.props_panel)
        except Exception:
            pass
        self.cm.cli.log(_fmt_row(r))
        self.cm.cli.log("Edite com: CPEDIT %s campo=valor ... (ou no quadro de Propriedades)." % r["name"])
        self.cm._finish()
        return True

    def submit(self, text):
        t = (text or "").strip()
        if not t:
            self.confirm()
            return True
        self.cm._finish()
        self.cm.start("CPEDIT " + t)
        return True

    def confirm(self):
        self.cm._finish()


def register_names():
    try:
        from core import space_rules as R
        R.ARG_COMMANDS.update(ARG_NAMES)
    except Exception:
        pass


def install(win):
    try:
        cm = win.commands
        if getattr(cm, "_cogo_cmd_installed", False):
            return
        cm._cogo_cmd_installed, cm._cg = True, None
        o_start, o_submit, o_point = cm.start, cm.submit, cm.on_point
        o_confirm, o_finish = cm._confirm_command, cm._finish
        register_names()

        def start(token):
            parts = T.split_args(token)
            head = parts[0].upper() if parts else ""
            if head not in NAMES:
                o_start(token)
                return
            args = parts[1:]
            if head == "CPOINT":
                cm.cancel(silent=True)
                cm._cg = None
                cm._cmd = None
                cm._step = 0
                s = cm._cg = PointSession(cm, win)
                s.begin()
                for a in args:
                    s.submit(a)
                return
            if head == "CPEDIT" and not args:
                cm.cancel(silent=True)
                s = cm._cg = PickSession(cm, win)
                s.begin()
                return
            try:
                lines = HANDLERS[head](win, args)
            except Exception as exc:
                sys.stderr.write(traceback.format_exc())
                lines = ["%s: erro inesperado (%s: %s); veja o console." % (head, type(exc).__name__, exc)]
            if lines is None:
                lines = [HELP[head]]
            cm.cancel(silent=True)
            for ln in lines:
                win.cli.log(ln)

        def active():
            return cm._cg if cm._cmd in ("CPOINT", "CPEDIT") and cm._cg is not None else None

        def submit(text):
            s = active()
            if s is not None and s.submit(text):
                return
            o_submit(text)

        def on_point(p):
            s = active()
            if s is not None and s.on_point(p):
                return
            o_point(p)

        def confirm_cmd():
            s = active()
            if s is not None:
                s.confirm()
                return
            o_confirm()

        def finish(msg=None):
            cm._cg = None
            cm._cmd = None
            cm._step = 0
            try:
                from core import area_fillet_cmd as A
                A.set_pick(cm, False)
            except Exception:
                pass
            o_finish(msg)
        vp, cli = win.viewport, win.cli
        for sig, old, new in ((vp.point_clicked, o_point, on_point), (cli.command_submitted, o_submit, submit)):
            try:
                sig.disconnect(old)
            except (TypeError, RuntimeError):
                pass
            sig.connect(new)
        cm.start, cm.submit, cm.on_point, cm._confirm_command, cm._finish = start, submit, on_point, confirm_cmd, finish
    except Exception as exc:
        try:
            sys.stderr.write(traceback.format_exc())
        except BaseException:
            pass
        print("VitaCAD: comandos CPOINT/CPEDIT/CPLIST/CPGROUP/CPCONV indisponiveis:", exc)
