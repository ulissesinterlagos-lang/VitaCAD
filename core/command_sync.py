"""VitaCAD - command_sync: sugestoes, ajuda e menus de todos os comandos do codigo.

Estudo (06_COMANDOS_VITACAD.csv + modulos importados): havia comandos fora da lista suspensa (VIA, DXFCHECK, DXFPONTOS, TEXT, DDIM, DRAWORDER...),
dezenas de nomes sem ajuda (os aliases de outras tabelas nao eram resolvidos por core.help.get_help) e comandos sem item de menu.
Este modulo, instalado por ultimo, faz tudo em tempo de execucao (nenhum arquivo existente e editado):
 1. embrulha core.cmd_suggest.build_catalog: acrescenta nomes/aliases que faltam e preenche descricoes vazias;
 2. embrulha core.help.get_help: resolve aliases para o comando canonico, acrescenta a ajuda nova e a secao "Mais ferramentas" na lista;
 3. cria submenus nos menus Topografia, Dimensor / Legal, CAD avancado e Tools para comandos que nao tinham item.
Comando de diagnostico: SYNCDIAG.
"""
import sys
import traceback
import unicodedata

TABLE_SRC = r"""# canon | aliases | categoria | ajuda ("" = usa a ajuda ja existente do canonico)
HATCH|H,BH|Edicao|HATCH / H / BH - Hachura. Clique dentro de um contorno fechado. Opcoes: SOLID, LINES, ANGLE (angulo), SPACING (espacamento), SELECT. Padroes ANSI/ISO: HPATTERN.
PEDIT|PE,PEDITAR|Edicao|PEDIT / PE - Edita polilinha: juntar (JOIN com tolerancia T), abrir/fechar e demais opcoes do comando.
MULTIPLE|MULT,MULTIPLO|Edicao|MULTIPLE / MULT - Repete o comando seguinte ate Esc. Ex.: MULTIPLE DIST.
MLINE|ML,MULTILINE,MULTILINHA|Edicao|MLINE / ML - Multilinha: cria linhas paralelas por deslocamentos assinados (ex.: -1.5,0,1.5). Painel Topo 2, aba Multilinha/Talude.
TALUDE|TALUDES|Terreno e projeto|TALUDE - Tracos de talude entre crista e pe (espacamento e razao do traco curto). Painel Topo 2, aba Multilinha/Talude.
POLYGON|POL,POLIGONO|Edicao|POLYGON / POL / POLIGONO - Poligono regular: numero de lados, centro e raio (inscrito ou circunscrito) ou por aresta.
BLOCKS|BM|Blocos|BLOCKS / BM - Lista e gerencia os blocos do desenho (aba Blocos).
LENGTHEN|LEN,ALONGAR|Edicao|
BREAK|BR|Edicao|
CHAMFER|CHA,CHANFRO|Edicao|
ARRAY|AR|Edicao|
DIVIDE|DIV,DIVIDIR|Edicao|
MEASURE|MEA,MED,MEDIR|Edicao|
JOIN|J,JUNTAR|Edicao|
AREA|AA,AREACALC|Consulta|
LIST|LI,LS|Consulta|
TEXT|DT|Anotacao|
FILLET|F,CONCORD|Edicao|
STRETCH|S,ESTICAR|Edicao|
SCALE|SC,ESCALAR|Edicao|
MATCHPROP|MA,IGUALAR|Edicao|
ALIGN|AL,ALINHAR|Edicao|
TOPO|TOP|Topografia|TOPO / TOP - Abre o painel Topo (pontos, poligonal, nivelamento, areas, superficie, curvas, coordenadas, quantitativos, relatorios).
PT|PONTO|Topografia|PT / PONTO - Cria ponto topografico: clique na posicao e informe a cota Z (Enter = 0). Pontos novos ja nascem como CogoPoints.
POLIG|POLIGONAL|Topografia|POLIG - Abre a aba Poligonal: caminhamento por angulos e distancias ou por coordenadas, com compensacao e erro de fechamento.
IRRAD|IRRAD|Topografia|IRRAD - Irradiacao: abre a aba Poligonal do painel Topo.
NIVEL|NIVELAMENTO|Topografia|NIVEL / NIVELAMENTO - Aba Nivelamento: nivelamento geometrico (leituras re/vante), erro de fechamento e cotas ajustadas.
NIVELTRIG|NIVELTRIG|Legal e cartorio|NIVELTRIG - Nivelamento trigonometrico (modulo Legal).
PERIM|PERIM|Consulta|PERIM - Perimetro das polilinhas selecionadas.
AZIM|AZIMUTE|Consulta|AZIM / AZIMUTE - Clique em dois pontos: mostra azimute, rumo e distancia horizontal.
DIST3D|DIST3D|Consulta|DIST3D - Clique em dois pontos: distancia horizontal, desnivel (dZ), distancia inclinada e angulo vertical (usa a cota do ponto mais proximo).
DIVAREA|DIVISAO|Topografia|DIVAREA / DIVISAO - Divide uma gleba pela area-alvo: paralela a um lado, por direcao ou passando por um ponto. Aba Areas.
MDT|MDT|Terreno e projeto|MDT - Gera o modelo digital do terreno (TIN) a partir dos pontos com cota. Aba Superficie.
CURVAS|CURVAS|Terreno e projeto|CURVAS - Curvas de nivel do MDT (equidistancia e curva mestra). Aba Superficie.
PERFIL|PERFIL|Terreno e projeto|PERFIL - Perfil do terreno ao longo da polilinha de eixo selecionada. Aba Superficie.
SECAO|SECAO|Terreno e projeto|SECAO - Secoes transversais ao longo do eixo, com areas de corte e aterro. Aba Superficie.
VOLUME|VOLUME|Terreno e projeto|VOLUME - Volume por plataforma ou por secoes. Aba Superficie.
CURVAH|CURVAH|Terreno e projeto|CURVAH - Curva horizontal circular (delta, raio, estaca do PI, corda). Aba Curvas.
CURVAV|CURVAV|Terreno e projeto|CURVAV - Curva vertical parabolica (PIV, cota, rampas, comprimento). Aba Curvas.
UTM|GEO|Topografia|UTM / GEO - Conversao UTM <-> geografica. Aba Coordenadas.
FUSO|FUSO|Topografia|FUSO - Determina o fuso UTM.
HELMERT|HELMERT|Topografia|HELMERT - Transformacao Helmert 2D entre pares de pontos. Aba Coordenadas.
QUANT|QUANTITATIVOS|Topografia|QUANT / QUANTITATIVOS - Quantitativos do desenho por camada. Aba Quantitativos.
MEMORIAL|MEMORIAL|Topografia|MEMORIAL - Memorial descritivo dos pontos. Aba Relatorios.
QUADRO|QUADRO|Topografia|QUADRO - Quadro de coordenadas. Aba Relatorios.
IMPORTPTS|IMPORTPTS|Topografia|IMPORTPTS - Importa pontos de arquivo CSV, TXT, GSI ou DAT.
EXPORTPTS|EXPORTPTS|Topografia|EXPORTPTS - Exporta os pontos topograficos em CSV ou TXT.
CADERNETA|SDR,GTS,JOBXML,LANDXML|Estradas e campo|CADERNETA - Importa caderneta eletronica (SDR33, GTS7, JobXML, LandXML, GSI, CSV) e reduz observacoes polares. Painel Campo / Vias.
DESCARREGAR|SERIAL|Estradas e campo|DESCARREGAR / SERIAL - Descarrega dados do equipamento pela porta serial (ou simulador).
ESPIRAL|CLOTHOID|Estradas e campo|ESPIRAL - Espiral-curva-espiral (raio, Ls, delta, PI, azimute de entrada).
SUPERELEV|SUPERLARGURA|Estradas e campo|SUPERELEV - Superelevacao e superlargura (raio, velocidade, faixas).
INTERSEC|GIRO|Estradas e campo|INTERSEC / GIRO - Concordancias de canto entre dois eixos e caminho de giro do veiculo.
SUAVIZAR|ROTULARCURVAS|Estradas e campo|SUAVIZAR - Suaviza e rotula as curvas de nivel do MDT.
MOSAICO|TILES|Estradas e campo|MOSAICO / TILES - Planeja e posiciona mosaico de imagens (cache local; download so com opt-in).
SIGEF|ONRJOB,FILA|Legal e cartorio|SIGEF - Fila de integracao SIGEF/ONR: gera pacotes, importa respostas do portal. Rede desligada por padrao.
CAMPOVIAS|FASE3|Estradas e campo|CAMPOVIAS / FASE3 - Abre o painel Campo e Vias.
CADAVANCADO|FASE4|CAD avancado|CADAVANCADO / FASE4 - Abre o painel CAD avancado.
BREAKLINE|BREAKLINE|Terreno e projeto|BREAKLINE - Linhas de quebra para o MDT. Painel Topo 2.
DECLIV|DECLIVIDADE|Terreno e projeto|DECLIV - Mapa de declividade por classes. Painel Topo 2.
HIPSO|HIPSOMETRICO|Terreno e projeto|HIPSO - Mapa hipsometrico por faixas de altitude. Painel Topo 2.
INUNDA|INUNDACAO|Terreno e projeto|INUNDA - Mapa de inundacao para uma cota de lamina d'agua. Painel Topo 2.
VOL2MDT|VOLUME2|Terreno e projeto|VOL2MDT - Volume entre dois MDTs ou plataforma. Painel Topo 2.
PLATO|PLATAFORMA|Terreno e projeto|PLATO - Plataforma com caimento e taludes de corte/aterro. Painel Topo 2.
ARRU|ARRUAMENTO,VIAS|Terreno e projeto|ARRU / VIAS - Secoes e nota de servico de terraplenagem ao longo de um eixo. Para gerar a via desenhada (pista, sarjeta, meio-fio, passeio), use VIA.
LOTE|LOTEAMENTO|Terreno e projeto|LOTE - Subdivide uma quadra em lotes (testada e area minimas). Painel Topo 2.
FOLHA|PRANCHA,INCRA|Documentos|FOLHA / PRANCHA / INCRA - Prancha com moldura, malha de coordenadas, norte e situacao. Painel Topo 2.
SITUACAO|CROQUI|Documentos|SITUACAO / CROQUI - Planta de situacao. Painel Topo 2.
RASTER|IMAGEM,GEORREF|Topografia|RASTER / IMAGEM / GEORREF - Insere imagem georreferenciada (world file ou canto + pixel).
LEGAL|DIMENSOR|Legal e cartorio|LEGAL / DIMENSOR - Abre o painel Legal.
LERMEMO|MEMORIALIN,RESTITUI|Legal e cartorio|LERMEMO - Le um memorial descritivo e restitui o poligono.
FECHA|FECHAMENTO|Legal e cartorio|FECHA / FECHAMENTO - Erro de fechamento linear e precisao do poligono.
ROTEIRO|PERIMAZ|Legal e cartorio|ROTEIRO / PERIMAZ - Roteiro perimetrico com azimutes e distancias.
SOBREPOE|GAPS,SOBREPOSICAO|Legal e cartorio|SOBREPOE / GAPS - Sobreposicao e lacunas entre matriculas.
DESMEM|DESMEMBRAMENTO,REMEMB|Legal e cartorio|DESMEM / REMEMB - Desmembramento e remembramento com conferencia contra a matricula mae.
LAUDO|COMPARA|Legal e cartorio|LAUDO / COMPARA - Laudo comparativo entre memoriais ou poligonos.
MEMORIALOUT|MEMORIALOUT|Legal e cartorio|MEMORIALOUT - Gera o memorial descritivo da matricula.
ODSIN|ODSIN|Legal e cartorio|ODSIN - Importa planilha ODS.
ODSOUT|ODSOUT|Legal e cartorio|ODSOUT - Exporta a planilha ODS (SIGEF).
KMLIN|KMLIN|Legal e cartorio|KMLIN - Importa KML/KMZ.
KMLOUT|KMLOUT|Legal e cartorio|KMLOUT - Exporta KML/KMZ.
SIG|CARTORIO|Legal e cartorio|SIG / CARTORIO - SIG cartorial: registra e consulta matriculas.
SGL|SGL|Legal e cartorio|SGL - Sistema geodesico local.
VERTVP|VERTVP|Legal e cartorio|VERTVP - Tipos de vertice (M, V, P) e vertices virtuais.
LOCACAO|STAKEOUT|Legal e cartorio|LOCACAO / STAKEOUT - Locacao de pontos (roteiro de campo).
POLIGENQ|POLIGENQ|Legal e cartorio|POLIGENQ - Poligonal enquadrada (modulo Legal).
SHP|SHPIN,SHPOUT,SHAPEFILE|Dimensor e SIG|SHP / SHPIN / SHPOUT - Importa e exporta Shapefile.
RETIFICA|RETIFICACAO,ENCAIXE|Dimensor e SIG|RETIFICA - Retificacao e encaixe de poligonos.
SIGADV|SIG2,GERENCIAL|Dimensor e SIG|SIGADV - SIG avancado.
ONR|SAEC,RIB|Dimensor e SIG|ONR / SAEC / RIB - Pacote para o ONR (carga manual, certificado necessario).
VISTORIA|STREETVIEW|Dimensor e SIG|VISTORIA - Roteiro de vistoria (link de visualizacao de rua).
CROQUI2|QUADROAREA,SETA|Dimensor e SIG|CROQUI2 - Croqui com quadro de areas e seta de norte.
EXPORTIMG|EXPORTIMG|Dimensor e SIG|EXPORTIMG - Exporta imagem do desenho/mapa.
DIMENSOR2|LEGAL2|Dimensor e SIG|DIMENSOR2 / LEGAL2 - Abre o painel Dimensor 2.
DIMANG|DAN,DIMANGULAR|CAD avancado|DIMANG / DAN - Cota angular.
DIMBASE|DBA,DIMBASELINE|CAD avancado|DIMBASE / DBA - Cota em linha de base.
DIMCONT|DCO,DIMCONTINUE|CAD avancado|DIMCONT / DCO - Cota continua.
DIMORD|DOR,DIMORDINATE|CAD avancado|DIMORD / DOR - Cota ordenada.
DSTYLE|ESTILOSCOTA,ESTILOCOTA,DDIM|CAD avancado|DSTYLE / DDIM - Estilos de cota. DDIM abre o Dimension Style Manager; DSTYLE trabalha por comando: LIST, SHOW, NEW, COPY, MOD, RENAME, DELETE, APPLY, SAVE, LOAD, EXPORT, IMPORT.
HPATTERN|HATCHASSOC,HATCHISL|CAD avancado|HPATTERN - Hachura por padrao (ANSI/ISO), associativa e com ilhas.
LAYOUT|LO,PAPER,PLOT,PSPACE,VPORT,PS,LAYOUTS,PAPERSPACE|CAD avancado|LAYOUT / PAPER / PSPACE - Layouts e espaco papel (viewports, impressao).
MSPACE|MS,MODEL,MODELO|CAD avancado|MSPACE / MS / MODEL - Volta ao espaco modelo.
UNDOHIST|HISTORY,MACRO|CAD avancado|UNDOHIST / HISTORY / MACRO - Historico de comandos desfeitos e macros.
CLOUD|LAS,PC,POINTCLOUD|CAD avancado|CLOUD / LAS / PC - Nuvem de pontos (leitura de LAS/pontos).
DXFNATIVE|DXFDIM,DXF2000,DXFR2000|Arquivo|DXFNATIVE - Exporta/importa DXF R2000 nativo (DXF2000 e DXFR2000 foram substituidos por ele).
DXFIN|OPEN|Arquivo|DXFIN / OPEN - Abre DXF.
DXFOUT|SAVE,SAVEAS|Arquivo|DXFOUT / SAVE / SAVEAS - Salva DXF.
NEW|NOVO,QNEW|Arquivo|NEW / NOVO - Novo desenho.
PRINT|IMPRIMIR,PLOTAR|Arquivo|PRINT / IMPRIMIR / PLOTAR - Imprime ou plota.
DXFCHECK|DXFCHECK|Diagnostico|DXFCHECK arquivo.dxf - Valida a estrutura de um DXF (tabelas, handles, HATCH, APPID) e aponta o erro com a linha.
DXFPONTOS|DXFPONTOS|Diagnostico|DXFPONTOS - Rotulos e simbolo dos CogoPoints no DXF: STATUS, ROTULOS ON/OFF, ALTURA n, PDMODE n, PDSIZE n.
EDIT2DDIAG|EDIT2DDIAG|Diagnostico|EDIT2DDIAG - Diagnostico dos comandos de edicao 2D.
NOMESDIAG|NOMESDIAG|Diagnostico|NOMESDIAG - Diagnostico dos nomes de paineis e menus.
FORMDIAG|FORMDIAG|Diagnostico|FORMDIAG - Diagnostico dos rotulos dos formularios.
FORMFIX|FORMFIX|Diagnostico|FORMFIX - Corrige a largura dos rotulos dos formularios.
COGOSTYLE|COGOSTYLE|CogoPoints|COGOSTYLE - Campos do rotulo dos CogoPoints.
COGODIAG|COGODIAG|CogoPoints|COGODIAG - Diagnostico dos CogoPoints.
COGOPERF|COGOPERF|CogoPoints|COGOPERF - Modo de desempenho seguro dos CogoPoints.
COGOCACHE|COGOCACHE|CogoPoints|COGOCACHE - Cache de desenho dos CogoPoints.
COGOVIEW|COGOVIEW|CogoPoints|COGOVIEW - Visualizacao dos CogoPoints.
COGOMOUSE|COGOMOUSE|CogoPoints|COGOMOUSE - Alterna o modo de mouse dos CogoPoints.
COGOCAMADA|COGOLAYER|CogoPoints|COGOCAMADA / COGOLAYER - Camada dos CogoPoints.
POINTSTYLE|DDPTYPE,PTSTYLE,ESTILOPONTO|CogoPoints|
GEOPACKAGE|GPKG|Arquivo|
BASEMAP|FUNDO,SATELITE|Configuracao|BASEMAP / FUNDO / SATELITE - Imagens de mapa de fundo (confirma licenca do provedor antes de baixar).
MAP|MAPA|Configuracao|MAP / MAPA - Liga/desliga o mapa de fundo.
SPACEMODE|ESPACO|Configuracao|ESPACO / SPACEMODE - Modo da barra de espaco: SMART (padrao), TEXTO (espaco comum) ou ENTER (antigo).
FANTASMA|GHOST|Configuracao|FANTASMA / GHOST - Previa fantasma dos comandos ON/OFF.
SUGESTOES|SUGGEST|Configuracao|SUGESTOES - Liga/desliga a lista de comandos sugeridos ao digitar.
OSNAP|OS,OSMODE|Configuracao|
PROJECTMODE|MODOPROJETO|Configuracao|PROJECTMODE / MODOPROJETO - Modo de projeto (Desenho tecnico, GIS ou Hibrido).
CERTIFICACAO|CERTIFICACAO|Legal e cartorio|CERTIFICACAO - Checklist de pre-certificacao do imovel.
ANUENCIA|ANUENCIA|Documentos|ANUENCIA - Cartas de anuencia dos confrontantes.
TRAFEGO|TRAFEGO|Vias e trafego|TRAFEGO - Engenharia de trafego: SWEPT, SEMAFORO, DVP, DVU, LOS, CAPACIDADE, PLACAS, SICRO, ORCAMENTO, SICROLISTA. Ex.: TRAFEGO LOS fluxo capacidade tipo.
VIA||Vias e trafego|VIA - Gerador de vias: SECOES, SECAO, NORMAS, VALIDAR, GERAR (HATCH=ON hachura pavimento, passeio, sarjeta e meio-fio), REGERAR, APAGAR, LISTA, ALCAS, SALVAR, CARREGAR, DIAG.
DRAWORDER|DR|Selecao e ordem|DRAWORDER / DR - Ordem de desenho: selecione objetos e escolha Above, Under, Front ou Back (Enter = Back).
HATCHTOBACK|HATCHTOBACK|Selecao e ordem|HATCHTOBACK - Envia todas as hachuras para tras.
TEXTTOFRONT|TEXTTOFRONT|Selecao e ordem|TEXTTOFRONT - Traz textos e cotas para frente.
SELFILTER|FILTRO,SELFILT|Selecao e ordem|SELFILTER / FILTRO - Filtro de selecao: mantem so os tipos e camadas marcados. Tambem no botao do painel Propriedades. Ctrl/Shift+clique alterna objetos; janela com Ctrl adiciona, com Shift remove."""

MENUS = (
    ("topografia", "CogoPoints", (("CPOINT", "Criar ponto..."), ("CPEDIT", "Editar ponto..."), ("CPLIST", "Listar pontos"), ("CPTABLE", "Tabela de pontos..."),
                                  ("CPGROUP", "Grupos de pontos"), ("CPCONV", "Converter pontos antigos"), ("COGODIAG", "Diagnostico dos pontos"),
                                  ("HGEOHNOR", "Altitude ortometrica (hgeoHNOR)"), ("DXFPONTOS", "Rotulos e simbolo no DXF"))),
    ("topografia", "Consulta e levantamento", (("PT", "Ponto topografico"), ("AZIM", "Azimute entre dois pontos"), ("DIST3D", "Distancia 3D"),
                                               ("PERIM", "Perimetro"), ("IRRAD", "Irradiacao"), ("MDT", "Gerar MDT"), ("QUADRO", "Quadro de coordenadas"))),
    ("topografia", "Vias e trafego", (("VIA", "Gerador de vias (ajuda)"), ("TRAFEGO", "Trafego e sinalizacao (ajuda)"))),
    ("dimensor / legal", "Documentos e intercambio", (("ODSIN", "Importar planilha ODS"), ("KMLIN", "Importar KML/KMZ"), ("CERTIFICACAO", "Checklist de certificacao"),
                                                      ("ANUENCIA", "Cartas de anuencia"), ("VERTVP", "Tipos de vertice"), ("POLIGENQ", "Poligonal enquadrada"),
                                                      ("GPKG", "GeoPackage"), ("RTK", "GNSS / RTK"))),
    ("cad avancado", "Selecao e ordem de desenho", (("SELFILTER", "Filtro de selecao..."), ("DRAWORDER", "Ordem de desenho..."), ("HATCHTOBACK", "Hachuras para tras"),
                                                    ("TEXTTOFRONT", "Textos e cotas para frente"))),
    ("cad avancado", "Edicao de polilinha", (("PEDIT", "Editar polilinha"), ("MULTIPLE", "Repetir comando"))),
    ("tools", "Configuracao", (("OSNAP", "Osnap"), ("SUGESTOES", "Sugestoes de comando"), ("ESPACO", "Barra de espaco"), ("FANTASMA", "Previa fantasma"),
                               ("MAP", "Mapa de fundo"), ("BASEMAP", "Imagens de mapa..."), ("PROJECTMODE", "Modo de projeto"))),
    ("tools", "Extensoes e utilitarios", (("APPLOAD", "Carregar extensao..."), ("EXTLIST", "Extensoes carregadas"), ("EXTRELOAD", "Recarregar extensoes"), ("CALC", "Calculadora"))),
    ("tools", "UID e proveniencia", (("UID", "UID da entidade"), ("FINDUID", "Localizar por UID"), ("UIDREPORT", "Relatorio de UID"), ("PROVLOG", "Log de proveniencia"),
                                     ("SELORIGIN", "Selecionar por origem"))),
    ("tools", "Diagnostico", (("DXFCHECK", "Validar DXF"), ("EDIT2DDIAG", "Edicao 2D"), ("NOMESDIAG", "Nomes de paineis e menus"), ("FORMDIAG", "Rotulos de formularios"),
                              ("SYNCDIAG", "Sugestoes, ajuda e menus"))),
)
HIDDEN = {"DXF2000", "DXFR2000"}


def parse_table(src=None):
    rows = []
    for ln in (src or TABLE_SRC).strip().splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        p = ln.split("|", 3)
        canon = p[0].strip().upper()
        al = [a.strip().upper() for a in (p[1] if len(p) > 1 else "").split(",") if a.strip() and a.strip().upper() != canon]
        rows.append({"canon": canon, "aliases": al, "cat": p[2].strip() if len(p) > 2 else "", "help": p[3].strip() if len(p) > 3 else ""})
    return rows


ROWS = parse_table()


def short_desc(text):
    t = text.split(" - ", 1)[-1].strip()
    t = t.split(". ")[0].rstrip(".")
    return t[:80]


def norm(s):
    s = unicodedata.normalize("NFKD", str(s).replace("&", "")).encode("ascii", "ignore").decode("ascii")
    return s.strip().lower()


def alias_map():
    m = {}
    for r in ROWS:
        for n in [r["canon"]] + r["aliases"]:
            m.setdefault(n, r)
    return m


# ---------------------------------------------------------------- sugestoes
def wrap_catalog(orig):
    def build_catalog(tables, registry=None, base_table=None, hidden=(), extra=None):
        cat = orig(tables, registry, base_table, hidden=hidden, extra=extra)
        try:
            hid = {str(h).upper() for h in hidden} | HIDDEN
            for r in ROWS:
                names = [n for n in [r["canon"]] + r["aliases"] if n not in hid]
                if not names:
                    continue
                desc = short_desc(r["help"]) if r["help"] else ""
                ents = [e for e in cat.values() if e["name"] in names or any(n in e["aliases"] for n in names)]
                if not ents:
                    ents = [cat.setdefault(names[0], {"name": names[0], "aliases": set(), "desc": ""})]
                falta = [n for n in names if n not in cat and not any(n in e["aliases"] for e in cat.values())]
                ents[0]["aliases"].update(n for n in falta if n != ents[0]["name"])
                for e in ents:
                    if desc and not e.get("desc"):
                        e["desc"] = desc
            try:
                from core import help as H
                for e in cat.values():
                    if not e.get("desc"):
                        for n in [e["name"]] + sorted(e["aliases"]):
                            if n in H.ALL_HELP:
                                e["desc"] = short_desc(H.ALL_HELP[n])
                                break
            except Exception:
                pass
        except Exception:
            traceback.print_exc(file=sys.stderr)
        return cat
    build_catalog._vc_sync = True
    build_catalog.__wrapped__ = orig
    return build_catalog


# ---------------------------------------------------------------- ajuda
def _tables_alias():
    out = {}
    try:
        from core import cmd_suggest as S
        for _tn, tab in S.collect_from_modules(sys.modules):
            if isinstance(tab, dict):
                for k, v in tab.items():
                    if isinstance(k, str) and isinstance(v, str):
                        out.setdefault(k.upper(), v.upper())
    except Exception:
        pass
    return out


def _resolve_to_canonical(H, cmd: str) -> str:
    """Resolve um comando/alias para seu comando canônico."""
    cmd = cmd.upper().strip()
    # Se já é um comando canônico (não tem descrição de alias), retorna ele mesmo
    if cmd in H.ALL_HELP:
        entry = H.ALL_HELP[cmd]
        if isinstance(entry, dict) and entry.get("descricao", "").startswith("Alias de "):
            # É um entry de alias, resolve para o canônico
            alias_desc = entry.get("descricao", "")
            if alias_desc.startswith("Alias de "):
                # Remove "Alias de " e limpa pontuação
                canon = alias_desc[9:].strip().rstrip(".。").upper()
                if canon in H.ALL_HELP:
                    return canon
    return cmd.upper().strip()


def wrap_help(H, orig):
    am = alias_map()

    def lookup(c):
        c = c.upper().strip()
        # Resolve para o comando canônico
        canon = _resolve_to_canonical(H, c)
        if canon in H.ALL_HELP:
            return H.ALL_HELP[canon]
        # Fallback: busca no alias_map
        r = am.get(c.upper().strip())
        if r is not None:
            if r["help"]:
                return r["help"]
            for n in [r["canon"]] + r["aliases"]:
                if n in H.ALL_HELP:
                    return H.ALL_HELP[n]
        seen = 0
        t = _tables_alias()
        c_upper = c.upper().strip()
        while c_upper in t and seen < 4:
            c_upper = t[c_upper]
            seen += 1
            if c_upper in H.ALL_HELP:
                return H.ALL_HELP[c_upper]
        return None

    def get_help(command=None):
        if command is not None:
            hit = lookup(command)
            if hit is not None:
                from core.help import format_help_entry
                # Resolve para o comando canônico para exibição
                canon = _resolve_to_canonical(H, command.upper().strip())
                return [format_help_entry(canon, hit)]
            return orig(command)
        out = list(orig(None))
        try:
            shown = set()
            for ln in out:
                s = ln.strip()
                if ":" in s:
                    shown.add(s.split(":", 1)[0].strip().upper())
            cats = {}
            for r in ROWS:
                if r["help"] and r["canon"] not in shown and not any(a in shown for a in r["aliases"]):
                    cats.setdefault(r["cat"] or "Outros", []).append(r)
            if cats:
                out.append("")
                out.append("Mais ferramentas:")
                for cat in sorted(cats):
                    out.append("\n%s:" % cat)
                    for r in cats[cat]:
                        out.append("  %s: %s" % (r["canon"], r["help"]))
        except Exception:
            traceback.print_exc(file=sys.stderr)
        return out
    get_help._vc_sync = True
    get_help.__wrapped__ = orig
    return get_help


# ---------------------------------------------------------------- menus
def _find_menu(mb, key):
    for a in mb.actions():
        m = a.menu()
        if m is not None and norm(a.text()) == key:
            return m
    return None


def attach_menus(win):
    """Cria os submenus. Devolve a lista 'menu > submenu' criada."""
    mb = win.menuBar()
    run = getattr(win, "_run", None) or win.commands.start
    done = []
    for host_key, title, items in MENUS:
        host = _find_menu(mb, host_key) or _find_menu(mb, "tools")
        if host is None:
            host = mb.addMenu("&Ferramentas")
        if any(a.menu() is not None and norm(a.text()) == norm(title) for a in host.actions()):
            continue
        sub = host.addMenu(title)
        for cmd, label in items:
            act = sub.addAction(label)
            act.setToolTip("Comando: " + cmd)
            act.triggered.connect(lambda checked=False, c=cmd: run(c))
        done.append("%s > %s" % (host_key, title))
    return done


def diag_lines(win):
    from core import cmd_suggest as S
    from core import help as H
    am = alias_map()
    cat = S.build_catalog([], None, None, hidden=(), extra={})
    lines = ["SYNCDIAG: %d comandos na tabela, %d nomes (com aliases)" % (len(ROWS), len(am)),
             "sugestoes: build_catalog %s | ajuda: get_help %s | menus: %s" % ("ok" if getattr(S.build_catalog, "_vc_sync", False) else "NAO instalado",
                                                                              "ok" if getattr(H.get_help, "_vc_sync", False) else "NAO instalado",
                                                                              ", ".join(getattr(win, "_vc_sync_menus", [])) or "nenhum criado")]
    sem = [n for n in sorted(am) if H.get_help(n)[0].startswith("Comando '")]
    lines.append("nomes da tabela sem ajuda: %s" % (", ".join(sem) if sem else "nenhum"))
    lines.append("nomes da tabela fora da lista de sugestoes: %s" % (", ".join(n for n in sorted(am) if n not in cat and n not in HIDDEN and not any(n in e["aliases"] for e in cat.values())) or "nenhum"))
    return lines


def install(win):
    try:
        from core import cmd_suggest as S
        from core import help as H
        if not getattr(S.build_catalog, "_vc_sync", False):
            S.build_catalog = wrap_catalog(S.build_catalog)
        if not getattr(H.get_help, "_vc_sync", False):
            H.get_help = wrap_help(H, H.get_help)
        for r in ROWS:
            if r["help"]:
                if r["canon"] == "POLYGON" or r["canon"] not in H.ALL_HELP:
                    H.ALL_HELP[r["canon"]] = r["help"]
        if not getattr(win, "_vc_sync_menus", None):
            win._vc_sync_menus = attach_menus(win)
        cm = win.commands
        if not getattr(cm, "_vc_sync_diag", False):
            cm._vc_sync_diag = True
            prev = cm.start

            def start(token, _p=prev):
                if (token or "").strip().upper() == "SYNCDIAG":
                    cm.cancel(silent=True)
                    for ln in diag_lines(win):
                        win.cli.log(ln)
                    return
                _p(token)
            cm.start = start
        win.cli.log("Sugestoes, ajuda e menus sincronizados com %d comandos. Menus novos: %s. SYNCDIAG mostra o detalhe." % (len(ROWS), "; ".join(win._vc_sync_menus) or "nenhum"))
    except Exception as exc:
        try:
            sys.stderr.write(traceback.format_exc())
        except BaseException:
            pass
        print("VitaCAD: command_sync indisponivel:", exc)
