"""Exemplo: RCENTRO - retangulo a partir do centro, largura e altura."""


def register(ext):
    @ext.command("RCENTRO")
    def rcentro(api):
        # Retangulo pelo centro, com opcao de marcar o centro.
        c = yield api.getpoint("Centro: ")
        if c is None:
            return
        w = yield api.getreal("Largura: ")
        h = yield api.getreal("Altura: ")
        if not w or not h:
            api.princ("Largura e altura devem ser maiores que zero.")
            return
        mark = yield api.getkword("Marcar centro?", ["Sim", "Nao"], default="Nao")
        api.add_rect((c[0] - w / 2, c[1] - h / 2), (c[0] + w / 2, c[1] + h / 2))
        if mark == "Sim":
            api.add_line((c[0] - 1, c[1]), (c[0] + 1, c[1]), layer="CONSTRUCAO")
            api.add_line((c[0], c[1] - 1), (c[0], c[1] + 1), layer="CONSTRUCAO")

    ext.menu_item("Retangulo pelo centro (RCENTRO)", "RCENTRO", "Exemplos")
