"""VitaCAD - agrupamento da interface por conjuntos funcionais. Sem Qt.

Regra: cada ferramenta aparece UMA vez, na sua versao mais recente. Comandos
substituidos por versoes novas ficam em SUPERSEDED (continuam funcionando se digitados
na linha de comando, mas saem de menus e barras).
"""
from __future__ import annotations

OLD_MENUS = {"Topografia", "Legal", "Topo 2", "Legal 2", "Fase 3", "Fase 4"}
OLD_TOOLBARS = {"Topo", "Legal", "Topo2", "Legal2", "Fase3", "Fase4"}

SUPERSEDED = {"DXF2000": "DXFNATIVE"}

GROUPS = [
    {"key": "topo", "menu": "&Topografia", "bar": "Topografia",
     "sections": [
         ("Levantamento", ["TOPO", "POLIG", "NIVEL", "CADERNETA", "DESCARREGAR", "LOCACAO",
                           "NIVELTRIG", "RASTER", "MOSAICO"]),
         ("Coordenadas", ["UTM", "HELMERT", "FUSO", "SGL"]),
         ("Terreno / MDT", ["CURVAS", "SUAVIZAR", "BREAKLINE", "DECLIV", "HIPSO", "INUNDA",
                            "PERFIL", "SECAO", "VOLUME", "VOL2MDT", "PLATO", "CLOUD"]),
         ("Projeto viario", ["CURVAH", "CURVAV", "ESPIRAL", "SUPERELEV", "INTERSEC", "ARRU",
                             "TALUDE"]),
         ("Areas e lotes", ["AREA", "DIVAREA", "LOTE", "QUANT", "FOLHA", "SITUACAO"]),
     ],
     "extras": [("Importar caderneta...", "IMPORTPTS", "open"),
                ("Exportar pontos...", "EXPORTPTS", "save"),
                ("Inserir imagem georreferenciada...", "@raster", "open")],
     "panels": [("Painel Topo", "Ctrl+4", "_show_topo"), ("Painel Topo 2", "Ctrl+6", "_show_topo2"),
                ("Painel Campo / Vias", "Ctrl+8", "_show_f3")]},
    {"key": "legal", "menu": "&Dimensor / Legal", "bar": "Dimensor / Legal",
     "sections": [
         ("Restituicao", ["LERMEMO", "FECHA", "ROTEIRO", "PERIMAZ"]),
         ("Analise", ["SOBREPOE", "DESMEM", "LAUDO", "RETIFICA", "VISTORIA"]),
         ("SIG e intercambio", ["SIG", "SIGADV", "SHPIN", "KMLOUT", "EXPORTIMG", "CROQUI2"]),
         ("Documentos", ["MEMORIAL", "MEMORIALOUT", "ODSOUT", "ONR", "SIGEF"]),
     ],
     "extras": [],
     "panels": [("Painel Legal", "Ctrl+5", "_show_legal"), ("Painel Dimensor", "Ctrl+7", "_show_dim2")]},
    {"key": "cad", "menu": "CAD A&vancado", "bar": "CAD avancado",
     "sections": [
         ("Edicao", ["MLINE", "FILLET", "ALIGN", "STRETCH", "SC", "MA"]),
         ("Cotas", ["DAN", "DCO", "DBA", "DOR", "DIMSTYLE"]),
         ("Anotacao", ["MTEXT", "TABLE", "HPATTERN"]),
         ("Layout e arquivo", ["LAYOUT", "PLOT", "UNDOHIST", "DXFNATIVE"]),
     ],
     "extras": [],
     "panels": [("Painel CAD avancado", "Ctrl+9", "_show_f4")]},
]


def assigned_commands():
    out = []
    for g in GROUPS:
        for _title, cmds in g["sections"]:
            out += cmds
    return out


def build_layout(registry):
    """registry: {cmd: (label, icon)} -> grupos com secoes resolvidas.

    Comandos do registro fora dos grupos vao para 'Outros' do primeiro grupo (nada se
    perde). Comandos substituidos sao omitidos.
    """
    hidden = set(SUPERSEDED)
    used = set()
    result = []
    for g in GROUPS:
        secs = []
        for title, cmds in g["sections"]:
            items = []
            for c in cmds:
                if c in hidden or c not in registry or c in used:
                    continue
                used.add(c)
                label, ic = registry[c]
                items.append((c, label, ic))
            if items:
                secs.append((title, items))
        result.append({"key": g["key"], "menu": g["menu"], "bar": g["bar"], "sections": secs,
                       "extras": list(g["extras"]), "panels": list(g["panels"])})
    leftover = [(c, registry[c][0], registry[c][1]) for c in registry
                if c not in used and c not in hidden]
    if leftover:
        result[0]["sections"].append(("Outros", leftover))
    return result
