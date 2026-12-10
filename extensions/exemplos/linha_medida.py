"""Exemplo: LM - desenha uma linha e escreve o comprimento no ponto medio."""


def register(ext):
    @ext.command("LM", alias="LINHAMED")
    def linha_medida(api):
        # Linha com o comprimento anotado.
        p1 = yield api.getpoint("Primeiro ponto: ")
        if p1 is None:
            return
        p2 = yield api.getpoint("Segundo ponto: ", base=p1)
        if p2 is None:
            return
        api.add_line(p1, p2)
        mid = api.midpoint(p1, p2)
        api.add_text(mid, api.rtos(api.distance(p1, p2), 3), 2.5, layer="TEXTOS")
        api.princ("Comprimento = %s  Azimute(rad) = %s" % (
            api.rtos(api.distance(p1, p2), 3), api.rtos(api.angle(p1, p2), 4)))

    ext.menu_item("Linha com medida (LM)", "LM", "Exemplos")
