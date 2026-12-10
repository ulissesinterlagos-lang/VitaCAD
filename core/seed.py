"""VitaCAD - conteudo inicial: planta baixa residencial + biblioteca de blocos."""
from __future__ import annotations

import random

from model.cad_model_ext import BlockDef, EntityEx


def _tpl(kind, pts, radius=0.0, closed=False, layer="0", **kw):
    e = EntityEx(-1, kind, [(float(x), float(y)) for x, y in pts], radius, closed, layer)
    for k, v in kw.items():
        setattr(e, k, v)
    return e


def build_blocks(model):
    model.blocks.clear()
    model.blocks["PILAR_20"] = BlockDef("PILAR_20", (0, 0), [
        _tpl("polyline", [(-10, -10), (10, -10), (10, 10), (-10, 10)], closed=True),
        _tpl("line", [(-10, -10), (10, 10)]),
        _tpl("line", [(-10, 10), (10, -10)]),
    ], "Pilar concreto 20x20 cm")
    model.blocks["PORTA_80"] = BlockDef("PORTA_80", (0, 0), [
        _tpl("line", [(0, 0), (0, 80)]),
        _tpl("arc", [(0, 80), (56.5685, 56.5685), (80, 0)]),
    ], "Porta de giro 80 cm")
    model.blocks["JANELA_120"] = BlockDef("JANELA_120", (0, 0), [
        _tpl("line", [(0, -10), (120, -10)]),
        _tpl("line", [(0, 10), (120, 10)]),
        _tpl("line", [(0, -3), (120, -3)]),
        _tpl("line", [(0, 3), (120, 3)]),
        _tpl("line", [(0, -10), (0, 10)]),
        _tpl("line", [(120, -10), (120, 10)]),
    ], "Janela de correr 120 cm")
    model.blocks["NORTE"] = BlockDef("NORTE", (0, 0), [
        _tpl("circle", [(0, 0)], radius=18),
        _tpl("polyline", [(0, 30), (-8, -4), (0, 4), (8, -4)], closed=True),
        _tpl("text", [(-5, 44)], text="N", height=14),
    ], "Seta de norte")
    model.blocks["LAVATORIO"] = BlockDef("LAVATORIO", (0, 0), [
        _tpl("polyline", [(-22, -18), (22, -18), (22, 18), (-22, 18)], closed=True),
        _tpl("circle", [(0, 0)], radius=13),
        _tpl("circle", [(0, 12)], radius=2.5),
    ], "Lavatorio 44x36 cm")


def seed_project(model, variant: int = 0):
    rng = random.Random(variant)
    model.entities.clear()
    build_blocks(model)
    W = 620 + rng.randint(-60, 140)
    H = 430 + rng.randint(-50, 110)
    t = 20.0
    split = round(W * (0.52 + rng.uniform(-0.06, 0.06)), 1)
    bath = round(H * 0.36, 1)

    def on(layer):
        model.current_layer = layer if layer in model.layers else "0"

    on("PAREDES")
    model.rect((0, 0), (W, H))
    model.rect((t, t), (W - t, H - t))
    model.line((split, t), (split, H - t))
    model.line((split + 12, t), (split + 12, H - t))
    model.line((split + 12, bath), (W - t, bath))
    model.line((split + 12, bath + 12), (W - t, bath + 12))
    on("PILARES")
    xs = [0.0, split, W]
    ys = [0.0, H]
    for x in xs:
        for y in ys:
            model.insert("PILAR_20", (x, y), 1.0, 0.0)
    on("EIXOS")
    for x in xs:
        model.line((x, -60), (x, H + 60))
    for y in ys:
        model.line((-60, y), (W + 60, y))
    on("PORTAS")
    model.insert("PORTA_80", (t + 40, t), 1.0, 0.0)
    model.insert("PORTA_80", (split + 12, bath + 60), 0.9, 90.0)
    on("JANELAS")
    model.insert("JANELA_120", (W * 0.30, H), 1.0, 180.0)
    model.insert("JANELA_120", (W - t, H * 0.62), 1.0, 90.0)
    model.insert("JANELA_120", (W * 0.62, 0), 1.0, 0.0)
    on("HACHURA")
    wc = model.rect((split + 12, bath + 12), (W - t, H - t))
    model.hatch_from(wc, "LINES", model.hatch_angle, model.hatch_spacing)
    model.entities[wc].layer = "CONSTRUCAO"
    on("0")
    model.insert("LAVATORIO", (W - 70, H - 60), 1.0, 0.0)
    on("COTAS")
    model.dimension("horizontal", (0, 0), (W, 0), (W / 2, -95), W)
    model.dimension("vertical", (0, 0), (0, H), (-95, H / 2), H)
    model.dimension("horizontal", (0, H), (split, H), (split / 2, H + 80), split)
    on("TEXTOS")
    model.text((W * 0.18, H * 0.55), "SALA DE ESTAR", model.text_height * 1.4)
    model.text((split + 60, H * 0.72), "WC", model.text_height)
    model.text((split + 60, H * 0.22), "COZINHA", model.text_height)
    model.text((0, -150), "PLANTA BAIXA - PAV. TIPO   ESC 1:50", model.text_height * 1.1)
    on("0")
    model.insert("NORTE", (W + 110, H - 40), 1.2, 0.0)
    model.current_layer = "PAREDES"
    return W, H
