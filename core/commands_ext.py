"""VitaCAD - comandos de camadas, propriedades, blocos e INSERT."""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF, Qt, Signal

from cad_viewport import cad_pen
from core.command_manager import CommandManager
from model.cad_model_ext import EntityEx

EXT_ALIASES = {
    "LA": "LAYER", "LAYER": "LAYER",
    "PR": "PROPERTIES", "PROPERTIES": "PROPERTIES", "MO": "PROPERTIES", "CH": "PROPERTIES",
    "BLOCKS": "BLOCKS", "BM": "BLOCKS",
    "B": "BLOCK", "BLOCK": "BLOCK", "-BLOCK": "BLOCK",
    "I": "INSERT", "INSERT": "INSERT", "DDINSERT": "INSERT",
    "X": "EXPLODE", "EXPLODE": "EXPLODE",
}
EXT_PROMPTS = {
    ("INSERT", 0): "Enter block name or [?] :",
    ("INSERT", 1): "Specify insertion point:",
    ("INSERT", 2): "Specify scale factor <1>:",
    ("INSERT", 3): "Specify rotation angle <0>:",
    ("BLOCK", 0): "Select objects to block:",
    ("BLOCK", 1): "Enter block name:",
    ("BLOCK", 2): "Specify base point:",
    ("EXPLODE", 0): "Select objects to explode:",
}


class CommandManagerEx(CommandManager):
    request_layers = Signal()
    request_properties = Signal()
    request_blocks = Signal()

    def __init__(self, state, model, adapter, scene, viewport, cli):
        super().__init__(state, model, adapter, scene, viewport, cli)
        self.grips = None
        self._blk = None
        self._blk_pos = None
        self._blk_scale = 1.0
        self._blk_rot = 0.0

    def _ext_prompt(self):
        self.cli.prompt(EXT_PROMPTS.get((self._cmd, self._step), "Specify point:"))

    def start(self, token):
        name = EXT_ALIASES.get((token or "").strip().upper())
        if name is None:
            super().start(token)
            return
        if name == "LAYER":
            self.request_layers.emit()
            return
        if name == "PROPERTIES":
            self.request_properties.emit()
            return
        if name == "BLOCKS":
            self.request_blocks.emit()
            return
        self.cancel(silent=True)
        self._cmd, self._step, self._pts, self._sel = name, 0, [], set()
        self._blk, self._blk_pos, self._blk_scale, self._blk_rot = None, None, 1.0, 0.0
        self.state.begin_command(name)
        self.cli.log(f"Command: {name}")
        self._ext_prompt()

    def start_insert(self, block_name):
        self.start("INSERT")
        if block_name in self.model.blocks:
            self._blk = block_name
            self._step = 1
            self.cli.log(f"Block: {block_name}")
            self._ext_prompt()

    def _finish(self, msg=None):
        self._blk, self._blk_pos = None, None
        self._blk_scale, self._blk_rot = 1.0, 0.0
        super()._finish(msg)

    def submit(self, text):
        t = (text or "").strip()
        cmd = self._cmd
        if cmd not in ("INSERT", "BLOCK", "EXPLODE"):
            super().submit(text)
            return
        if not t:
            self._confirm_command()
            return
        if cmd in ("BLOCK", "EXPLODE") and self._step == 0:
            if t.upper() in ("ALL", "TODOS"):
                self._sel = {i for i, e in self.model.entities.items() if self.model.is_editable(e)}
                self.adapter.set_selection(self._sel)
                self.cli.log(f"{len(self._sel)} found")
            else:
                self.cli.log("Select objects: (clique, janela ou ALL)")
            return
        if cmd == "BLOCK" and self._step == 1:
            name = t.upper().replace(" ", "_")
            if name in self.model.blocks:
                self.cli.log("Ja existe um bloco com esse nome.")
                return
            self._blk = name
            self._step = 2
            self._ext_prompt()
            return
        if cmd == "INSERT":
            if self._step == 0:
                if t in ("?", "LIST"):
                    self.cli.log("Defined blocks: " + (", ".join(sorted(self.model.blocks)) or "(nenhum)"))
                    return
                match = next((n for n in self.model.blocks if n.upper() == t.upper()), None)
                if match is None:
                    self.cli.log(f'Block "{t}" not found. Digite ? para listar.')
                    return
                self._blk = match
                self._step = 1
                self._ext_prompt()
                return
            if self._step in (2, 3):
                try:
                    v = float(t)
                except ValueError:
                    self.cli.log("Valor numerico invalido.")
                    return
                if self._step == 2:
                    if v <= 0:
                        self.cli.log("Escala deve ser maior que zero.")
                        return
                    self._blk_scale = v
                    self._step = 3
                    self._ext_prompt()
                else:
                    self._blk_rot = v
                    self._create_insert()
                return
        super().submit(t)

    def on_point(self, p):
        p = QPointF(p)
        cmd, step = self._cmd, self._step
        tol = 6.0 * self.viewport.units_per_pixel
        if cmd in ("BLOCK", "EXPLODE") and step == 0:
            eid = self.model.pick((p.x(), p.y()), tol)
            if eid is None:
                self.cli.log("0 found")
                return
            self._sel.symmetric_difference_update({eid})
            self.adapter.set_selection(self._sel)
            self.cli.log(f"{len(self._sel)} selected")
            return
        if cmd == "BLOCK" and step == 2:
            self.push_undo()
            name = self.model.define_block(self._blk, self._sel, (p.x(), p.y()),
                                           f"{len(self._sel)} objeto(s)")
            if name is None:
                self.pop_undo()
                self.cli.log("Nao foi possivel criar o bloco.")
            else:
                self.adapter.sync()
                self.cli.log(f"Block {name} definido.")
                self.request_blocks.emit()
            self._finish()
            return
        if cmd == "INSERT":
            if step == 1:
                self._blk_pos = (p.x(), p.y())
                self.state.base_point = p
                self._step = 2
                self._ext_prompt()
                return
            if step == 2:
                d = math.hypot(p.x() - self._blk_pos[0], p.y() - self._blk_pos[1])
                self._blk_scale = max(0.01, d / 50.0)
                self._step = 3
                self._ext_prompt()
                return
            if step == 3:
                self._blk_rot = math.degrees(math.atan2(p.y() - self._blk_pos[1],
                                                        p.x() - self._blk_pos[0]))
                self._create_insert()
                return
        super().on_point(p)

    def _create_insert(self):
        self.push_undo()
        eid = self.model.insert(self._blk, self._blk_pos, self._blk_scale, self._blk_rot)
        if eid is None:
            self.pop_undo()
            self.cli.log("Bloco invalido.")
        else:
            self.adapter.add(eid)
            self.cli.log(f"INSERT {self._blk}  scale={self._blk_scale:.3f}  rot={self._blk_rot:.2f}")
        self._finish()

    def _confirm_command(self):
        cmd = self._cmd
        if cmd in ("BLOCK", "EXPLODE") and self._step == 0:
            if not self._sel:
                self.cli.log("Nothing selected.")
                return
            if cmd == "EXPLODE":
                self.push_undo()
                total = 0
                for eid in list(self._sel):
                    total += len(self.model.explode(eid))
                if total == 0:
                    self.pop_undo()
                    self.cli.log("Nenhuma referencia de bloco na selecao.")
                else:
                    self.adapter.sync()
                self._finish(f"{total} objeto(s) explodido(s)" if total else None)
                return
            self._step = 1
            self._ext_prompt()
            return
        if cmd == "INSERT":
            if self._step == 2:
                self._blk_scale = 1.0
                self._step = 3
                self._ext_prompt()
                return
            if self._step == 3:
                self._blk_rot = 0.0
                self._create_insert()
                return
            self._finish()
            return
        if cmd == "BLOCK":
            self._finish()
            return
        super()._confirm_command()

    def on_selection(self, rect, crossing):
        if self._cmd in ("BLOCK", "EXPLODE") and self._step == 0:
            ids = self.model.select((rect.left(), rect.top(), rect.right(), rect.bottom()), crossing)
            self._sel.update(ids)
            self.adapter.set_selection(self._sel)
            self.cli.log(f"{len(ids)} found ({'crossing' if crossing else 'window'})")
            return
        super().on_selection(rect, crossing)

    def _update_preview(self):
        super()._update_preview()
        if self._cmd != "INSERT" or not self._blk or self._step < 1:
            return
        cur = self.viewport.cursor_scene_pos
        pos = self._blk_pos if self._step >= 2 and self._blk_pos else (cur.x(), cur.y())
        tmp = EntityEx(-999, "insert", [pos], block_name=self._blk,
                       scale=self._blk_scale, rotation=self._blk_rot)
        pen = cad_pen("#FFB020", 1, Qt.PenStyle.DashLine)
        for sub in self.model.resolve(tmp):
            for a, b in self.model.segments(sub):
                it = self.scene.addLine(a[0], a[1], b[0], b[1], pen)
                it.setZValue(3.0)
                self._preview.append(it)
