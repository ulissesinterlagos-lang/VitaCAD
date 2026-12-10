"""Exemplo: SOMALIN - soma o comprimento de linhas e polilinhas selecionadas."""


def _len(ent):
    pts = ent["points"]
    total = 0.0
    for a, b in zip(pts, pts[1:]):
        total += ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
    if ent["closed"] and len(pts) > 2:
        a, b = pts[-1], pts[0]
        total += ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
    return total


def register(ext):
    @ext.command("SOMALIN")
    def soma(api):
        # Soma comprimentos dos objetos escolhidos.
        ids = yield api.ssget("Selecione linhas/polilinhas e tecle Enter: ")
        total, n = 0.0, 0
        for i in ids or []:
            e = api.entget(i)
            if e and e["type"] in ("LINE", "POLYLINE", "PLINE"):
                total += _len(e)
                n += 1
        api.princ("%d objeto(s) | comprimento total = %s" % (n, api.rtos(total, 3)))
        if n:
            pos = yield api.getpoint("Ponto para escrever o total (Enter = nao escrever): ")
            if pos is not None:
                api.add_text(pos, "L = " + api.rtos(total, 2), 2.5, layer="TEXTOS")

    ext.menu_item("Somar comprimentos (SOMALIN)", "SOMALIN", "Exemplos")
