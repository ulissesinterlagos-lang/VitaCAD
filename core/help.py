"""VitaCAD - dicionario centralizado de ajuda (AJUDA/HELP).
Estrutura: cada comando tem modo (ex.: "linha", "polilinha", "dialog") e exemplo de uso.
"""
from __future__ import annotations

from core.cogo_cmd import HELP as COGO_HELP
from core.hgeohnor import HELP_HGEOHNOR

# ============================================================
# 1. ESTRUTURA DE AJUDA COMPLETA (modo + exemplo + descricao)
# ============================================================

# Cada entrada: "COMANDO": {"modo": "...", "exemplo": "...", "descricao": "..."}
# Modos: "linha", "polilinha", "dialog", "selecao", "parametros", "json", "toggle", "arquivo", "dialog_janela"

CORE_HELP: dict[str, dict] = {
    # Desenho
    "LINE": {"modo": "linha", "exemplo": "LINE (clique p1, p2... Enter)", "descricao": "Cria segmentos de linha contíguos."},
    "L": {"modo": "linha", "exemplo": "L (clique p1, p2... Enter)", "descricao": "Alias de LINE."},
    "PLINE": {"modo": "polilinha", "exemplo": "PLINE (clique vértices... Enter/Fechamento)", "descricao": "Cria polilinha com vértices livres."},
    "PL": {"modo": "polilinha", "exemplo": "PL (clique vértices... Enter)", "descricao": "Alias de PLINE."},
    "CIRCLE": {"modo": "linha", "exemplo": "CIRCLE (clique centro, raio ou D=diametro)", "descricao": "Cria círculo por centro e raio."},
    "C": {"modo": "linha", "exemplo": "C (clique centro, raio)", "descricao": "Alias de CIRCLE."},
    "ARC": {"modo": "linha", "exemplo": "ARC (clique p1, p2, p3)", "descricao": "Cria arco por 3 pontos."},
    "A": {"modo": "linha", "exemplo": "A (clique p1, p2, p3)", "descricao": "Alias de ARC."},
    "RECTANG": {"modo": "linha", "exemplo": "RECTANG (clique canto1, canto2)", "descricao": "Cria retângulo por 2 cantos opostos."},
    "REC": {"modo": "linha", "exemplo": "REC (clique canto1, canto2)", "descricao": "Alias de RECTANG."},
    "RECTANGLE": {"modo": "linha", "exemplo": "Ver REC", "descricao": "Alias de RECTANG."},
    "ELLIPSE": {"modo": "linha", "exemplo": "ELLIPSE (não implementado)", "descricao": "Cria elipse (pendente)."},
    "EL": {"modo": "linha", "exemplo": "Ver ELLIPSE", "descricao": "Alias de ELLIPSE."},
    "SPLINE": {"modo": "linha", "exemplo": "SPLINE (não implementado)", "descricao": "Cria spline (pendente)."},
    "SPL": {"modo": "linha", "exemplo": "Ver SPLINE", "descricao": "Alias de SPLINE."},
    "POLYGON": {"modo": "dialog", "exemplo": "POLYGON (lados=6, raio=5, centro=clique)", "descricao": "Polígono regular inscrito/circunscrito/aresta."},
    "POL": {"modo": "dialog", "exemplo": "POL (lados=6, raio=5)", "descricao": "Alias de POLYGON."},
    "DONUT": {"modo": "dialog", "exemplo": "DONUT (raio_interno=2, raio_externo=5)", "descricao": "Anel (donut) por raios internos/externos."},
    "DO": {"modo": "dialog", "exemplo": "Ver DONUT", "descricao": "Alias de DONUT."},
    "POINT": {"modo": "linha", "exemplo": "POINT (clique ponto)", "descricao": "Cria ponto simples (ver CPOINT para inteligente)."},
    "PO": {"modo": "linha", "exemplo": "Ver POINT", "descricao": "Alias de POINT."},
    "MLINE": {"modo": "dialog", "exemplo": "MLINE (estilo=STANDARD, justificativa=0, escala=1)", "descricao": "Multilinha (pendente)."},
    "ML": {"modo": "dialog", "exemplo": "Ver MLINE", "descricao": "Alias de MLINE."},

    # Edição
    "ERASE": {"modo": "selecao", "exemplo": "ERASE (selecione objetos, Enter)", "descricao": "Apaga entidades selecionadas."},
    "E": {"modo": "selecao", "exemplo": "E (selecione objetos, Enter)", "descricao": "Alias de ERASE."},
    "COPY": {"modo": "selecao", "exemplo": "COPY (selecione, Enter, ponto_base, ponto_destino)", "descricao": "Copia objetos."},
    "CO": {"modo": "selecao", "exemplo": "Ver COPY", "descricao": "Alias de COPY."},
    "CP": {"modo": "selecao", "exemplo": "Ver COPY", "descricao": "Alias de COPY."},
    "MOVE": {"modo": "selecao", "exemplo": "MOVE (selecione, Enter, base, destino)", "descricao": "Move objetos."},
    "M": {"modo": "selecao", "exemplo": "Ver MOVE", "descricao": "Alias de MOVE."},
    "ROTATE": {"modo": "selecao", "exemplo": "ROTATE (selecione, Enter, base, angulo)", "descricao": "Rotaciona objetos."},
    "RO": {"modo": "selecao", "exemplo": "Ver ROTATE", "descricao": "Alias de ROTATE."},
    "SCALE": {"modo": "selecao", "exemplo": "SCALE (selecione, Enter, base, fator)", "descricao": "Escala objetos."},
    "SC": {"modo": "selecao", "exemplo": "Ver SCALE", "descricao": "Alias de SCALE."},
    "MIRROR": {"modo": "selecao", "exemplo": "MIRROR (selecione, Enter, p1_espelho, p2_espelho, [S/N_apagar])", "descricao": "Espelha objetos."},
    "MI": {"modo": "selecao", "exemplo": "Ver MIRROR", "descricao": "Alias de MIRROR."},
    "OFFSET": {"modo": "selecao", "exemplo": "OFFSET (distancia, selecione_objeto, lado)", "descricao": "Cópias paralelas."},
    "O": {"modo": "selecao", "exemplo": "Ver OFFSET", "descricao": "Alias de OFFSET."},
    "TRIM": {"modo": "selecao", "exemplo": "TRIM (selecione_bordas, Enter, selecione_objetos)", "descricao": "Aparar objetos."},
    "TR": {"modo": "selecao", "exemplo": "Ver TRIM", "descricao": "Alias de TRIM."},
    "EXTEND": {"modo": "selecao", "exemplo": "EXTEND (bordas_extensao, Enter, objetos)", "descricao": "Estender objetos."},
    "EX": {"modo": "selecao", "exemplo": "Ver EXTEND", "descricao": "Alias de EXTEND."},
    "FILLET": {"modo": "dialog", "exemplo": "FILLET (raio=0.5, selecione_linha1, linha2)", "descricao": "Arredondar (raio 0 = unir no canto)."},
    "F": {"modo": "dialog", "exemplo": "Ver FILLET", "descricao": "Alias de FILLET."},
    "CHAMFER": {"modo": "dialog", "exemplo": "CHAMFER (dist=0.3, selecione_linha1, linha2)", "descricao": "Chanfrar."},
    "CHA": {"modo": "dialog", "exemplo": "Ver CHAMFER", "descricao": "Alias de CHAMFER."},
    "CHANFRO": {"modo": "dialog", "exemplo": "Ver CHAMFER", "descricao": "Alias de CHAMFER."},
    "BREAK": {"modo": "selecao", "exemplo": "BREAK (selecione_objeto, ponto_quebra)", "descricao": "Quebrar objeto em 1 ou 2 pontos."},
    "BR": {"modo": "selecao", "exemplo": "Ver BREAK", "descricao": "Alias de BREAK."},
    "ARRAY": {"modo": "dialog", "exemplo": "ARRAY (tipo=retangular, linhas=3, colunas=4, espacamento=5)", "descricao": "Matriz retangular/polar/caminho."},
    "AR": {"modo": "dialog", "exemplo": "Ver ARRAY", "descricao": "Alias de ARRAY."},
    "LENGTHEN": {"modo": "dialog", "exemplo": "LENGTHEN (delta=2.5 / percent=50 / total=10 / dinamico)", "descricao": "Alongar/encurtar."},
    "LEN": {"modo": "dialog", "exemplo": "Ver LENGTHEN", "descricao": "Alias de LENGTHEN."},
    "ALONGAR": {"modo": "dialog", "exemplo": "Ver LENGTHEN", "descricao": "Alias de LENGTHEN."},
    "DIVIDE": {"modo": "dialog", "exemplo": "DIVIDE (selecione, N=10)", "descricao": "Divide em N segmentos iguais."},
    "DIV": {"modo": "dialog", "exemplo": "Ver DIVIDE", "descricao": "Alias de DIVIDE."},
    "DIVIDIR": {"modo": "dialog", "exemplo": "Ver DIVIDE", "descricao": "Alias de DIVIDE."},
    "MEASURE": {"modo": "dialog", "exemplo": "MEASURE (selecione, L=2.5)", "descricao": "Marcas a cada distância L."},
    "MEA": {"modo": "dialog", "exemplo": "Ver MEASURE", "descricao": "Alias de MEASURE."},
    "MED": {"modo": "dialog", "exemplo": "Ver MEASURE", "descricao": "Alias de MEASURE."},
    "MEDIR": {"modo": "dialog", "exemplo": "Ver MEASURE", "descricao": "Alias de MEASURE."},
    "JOIN": {"modo": "selecao", "exemplo": "JOIN (selecione linhas/arcos/polinhas contíguas)", "descricao": "Une objetos contíguos."},
    "J": {"modo": "selecao", "exemplo": "Ver JOIN", "descricao": "Alias de JOIN."},
    "JUNTAR": {"modo": "selecao", "exemplo": "Ver JOIN", "descricao": "Alias de JOIN."},
    "EXPLODE": {"modo": "selecao", "exemplo": "EXPLODE (selecione blocos/polinhas/cotas)", "descricao": "Explode objetos compostos."},
    "X": {"modo": "selecao", "exemplo": "Ver EXPLODE", "descricao": "Alias de EXPLODE."},
    "STRETCH": {"modo": "selecao", "exemplo": "STRETCH (janela_cruzada, base, deslocamento)", "descricao": "Estica objetos via janela cruzada."},
    "S": {"modo": "selecao", "exemplo": "Ver STRETCH", "descricao": "Alias de STRETCH."},
    "ALIGN": {"modo": "selecao", "exemplo": "ALIGN (selecione, p1_origem, p1_dest, p2_origem, p2_dest)", "descricao": "Alinha objetos por pontos."},
    "AL": {"modo": "selecao", "exemplo": "Ver ALIGN", "descricao": "Alias de ALIGN."},
    "MATCHPROP": {"modo": "selecao", "exemplo": "MATCHPROP (origem, selecione_destinos)", "descricao": "Copia propriedades."},
    "MA": {"modo": "selecao", "exemplo": "Ver MATCHPROP", "descricao": "Alias de MATCHPROP."},
    "CH": {"modo": "selecao", "exemplo": "Ver PROPERTIES", "descricao": "Alias de PROPERTIES (abre painel)."},
    "MO": {"modo": "selecao", "exemplo": "Ver MOVE", "descricao": "Alias de MOVE."},
    "PE": {"modo": "dialog", "exemplo": "PE (selecione polilinha, Enter)", "descricao": "Edita polilinha (PEDIT)."},
    "PEDIT": {"modo": "dialog", "exemplo": "PEDIT (selecione polilinha, Enter)", "descricao": "Edita polilinha: Juntar/Largura/Editar vértice."},
    "MULTIPLE": {"modo": "toggle", "exemplo": "MULTIPLE COMANDO (repete até Esc)", "descricao": "Repete comando até cancelar."},
    "MULT": {"modo": "toggle", "exemplo": "Ver MULTIPLE", "descricao": "Alias de MULTIPLE."},
    "DRAWORDER": {"modo": "selecao", "exemplo": "DRAWORDER (selecionar, frente/tras/frente_tudo/tras_tudo)", "descricao": "Ordem de desenho."},
    "DR": {"modo": "selecao", "exemplo": "Ver DRAWORDER", "descricao": "Alias de DRAWORDER."},
    "HATCHTOBACK": {"modo": "selecao", "exemplo": "HATCHTOBACK (selecionar hachuras)", "descricao": "Envia hachuras para trás."},
    "TEXTTOFRONT": {"modo": "selecao", "exemplo": "TEXTTOFRONT (selecionar textos)", "descricao": "Traz textos para frente."},
    "SELFILTER": {"modo": "dialog", "exemplo": "SELFILTER (camada=LAYER1, tipo=LINE)", "descricao": "Filtro de seleção por propriedades."},

    # Cotas
    "DIMLINEAR": {"modo": "linha", "exemplo": "DIMLINEAR (origem1, origem2, localizacao_linha_cota)", "descricao": "Cota linear."},
    "DLI": {"modo": "linha", "exemplo": "Ver DIMLINEAR", "descricao": "Alias de DIMLINEAR."},
    "DIMALIGNED": {"modo": "linha", "exemplo": "DIMALIGNED (origem1, origem2, localizacao)", "descricao": "Cota alinhada."},
    "DAL": {"modo": "linha", "exemplo": "Ver DIMALIGNED", "descricao": "Alias de DIMALIGNED."},
    "DIMRADIUS": {"modo": "linha", "exemplo": "DIMRADIUS (selecione_arco/circulo, localizacao)", "descricao": "Cota de raio."},
    "DRA": {"modo": "linha", "exemplo": "Ver DIMRADIUS", "descricao": "Alias de DIMRADIUS."},
    "DIMDIAMETER": {"modo": "linha", "exemplo": "DIMDIAMETER (selecione_arco/circulo, localizacao)", "descricao": "Cota de diâmetro."},
    "DDI": {"modo": "linha", "exemplo": "Ver DIMDIAMETER", "descricao": "Alias de DIMDIAMETER."},
    "DIMANGULAR": {"modo": "linha", "exemplo": "DIMANGULAR (selecione arco/linha/vertice, localizacao)", "descricao": "Cota angular."},
    "DAN": {"modo": "linha", "exemplo": "Ver DIMANGULAR", "descricao": "Alias de DIMANGULAR."},
    "DIMCONTINUE": {"modo": "linha", "exemplo": "DIMCONTINUE (selecione cota base)", "descricao": "Cota contínua."},
    "DCO": {"modo": "linha", "exemplo": "Ver DIMCONTINUE", "descricao": "Alias de DIMCONTINUE."},
    "DIMBASELINE": {"modo": "linha", "exemplo": "DIMBASELINE (selecione cota base)", "descricao": "Cota base."},
    "DBA": {"modo": "linha", "exemplo": "Ver DIMBASELINE", "descricao": "Alias de DIMBASELINE."},
    "DIMORDINATE": {"modo": "linha", "exemplo": "DIMORDINATE (ponto, localizacao_linha_cota)", "descricao": "Cota ordenada."},
    "DOR": {"modo": "linha", "exemplo": "Ver DIMORDINATE", "descricao": "Alias de DIMORDINATE."},
    "DIMSTYLE": {"modo": "dialog_janela", "exemplo": "DIMSTYLE (ou DSTYLE / D)", "descricao": "Gerenciador de estilos de cota: Novo/Modificar/Definir atual."},
    "DIMSTYLE": {"modo": "dialog_janela", "exemplo": "DIMSTYLE (ou DSTYLE / D)", "descricao": "Gerenciador de estilos de cota."},
    "DSTYLE": {"modo": "dialog_janela", "exemplo": "DSTYLE [NOVO/MODIFICAR/DEFINIR_ATUAL]", "descricao": "Comando de biblioteca de estilos."},
    "D": {"modo": "dialog_janela", "exemplo": "D (atalho para DIMSTYLE)", "descricao": "Atalho para DIMSTYLE."},
    "DDIM": {"modo": "dialog_janela", "exemplo": "Ver DIMSTYLE", "descricao": "Alias de DIMSTYLE."},
    "DIM": {"modo": "linha", "exemplo": "DIM (detecta tipo automaticamente)", "descricao": "Cota inteligente (detecta tipo)."},

    # Texto
    "TEXT": {"modo": "linha", "exemplo": "TEXT (ponto, altura, rotacao, texto)", "descricao": "Texto de uma linha."},
    "DT": {"modo": "linha", "exemplo": "Ver TEXT", "descricao": "Alias de TEXT."},
    "MTEXT": {"modo": "dialog_janela", "exemplo": "MTEXT (canto1, canto2, altura, texto)", "descricao": "Texto multilinha com editor."},
    "T": {"modo": "dialog_janela", "exemplo": "Ver MTEXT", "descricao": "Alias de MTEXT."},
    "MT": {"modo": "dialog_janela", "exemplo": "Ver MTEXT", "descricao": "Alias de MTEXT."},
    "DTEXT": {"modo": "linha", "exemplo": "Ver TEXT", "descricao": "Alias de TEXT."},
    "QTEXT": {"modo": "toggle", "exemplo": "QTEXT ON/OFF", "descricao": "Texto rápido (simplificado)."},

    # Camadas/Propriedades
    "LAYER": {"modo": "dialog_janela", "exemplo": "LAYER [NOVO/EXCLUIR/PROPRIEDADES/COR/LINETYPE]", "descricao": "Gerenciador de camadas."},
    "LA": {"modo": "dialog_janela", "exemplo": "Ver LAYER", "descricao": "Alias de LAYER."},
    "PROPERTIES": {"modo": "dialog_janela", "exemplo": "PROPERTIES (selecione objetos)", "descricao": "Painel de propriedades."},
    "PR": {"modo": "dialog_janela", "exemplo": "Ver PROPERTIES", "descricao": "Alias de PROPERTIES."},
    "CH": {"modo": "dialog_janela", "exemplo": "Ver PROPERTIES", "descricao": "Alias de PROPERTIES (abre painel)."},
    "MO": {"modo": "dialog_janela", "exemplo": "Ver PROPERTIES", "descricao": "Alias de PROPERTIES (abre painel)."},
    "PR": {"modo": "dialog_janela", "exemplo": "Ver PROPERTIES", "descricao": "Alias de PROPERTIES."},

    # Blocos
    "BLOCK": {"modo": "dialog", "exemplo": "BLOCK (nome, ponto_base, selecione_objetos)", "descricao": "Cria bloco."},
    "B": {"modo": "dialog", "exemplo": "Ver BLOCK", "descricao": "Alias de BLOCK."},
    "INSERT": {"modo": "dialog", "exemplo": "INSERT (nome, ponto, escala, rotacao)", "descricao": "Insere bloco."},
    "I": {"modo": "dialog", "exemplo": "Ver INSERT", "descricao": "Alias de INSERT."},
    "WBLOCK": {"modo": "arquivo", "exemplo": "WBLOCK (arquivo.dxf, selecione_objetos)", "descricao": "Grava bloco em arquivo (pendente)."},
    "W": {"modo": "arquivo", "exemplo": "Ver WBLOCK", "descricao": "Alias de WBLOCK."},
    "EXPLODE": {"modo": "selecao", "exemplo": "EXPLODE (selecione blocos/polinhas/cotas)", "descricao": "Explode blocos/polinhas/cotas."},
    "X": {"modo": "selecao", "exemplo": "Ver EXPLODE", "descricao": "Alias de EXPLODE."},

    # Visualização
    "ZOOM": {"modo": "dialog", "exemplo": "ZOOM [T/Extremos/Anterior/Janela/Dinamico/Escala/Centro]", "descricao": "Controla zoom."},
    "Z": {"modo": "dialog", "exemplo": "Ver ZOOM", "descricao": "Alias de ZOOM."},
    "PAN": {"modo": "linha", "exemplo": "PAN (arraste botão central ou tecla P)", "descricao": "Panorâmica."},
    "P": {"modo": "linha", "exemplo": "Ver PAN", "descricao": "Alias de PAN."},
    "VIEW": {"modo": "dialog_janela", "exemplo": "VIEW (não implementado)", "descricao": "Gerenciar vistas nomeadas (pendente)."},
    "V": {"modo": "dialog_janela", "exemplo": "Ver VIEW", "descricao": "Alias de VIEW."},
    "REDRAW": {"modo": "toggle", "exemplo": "REDRAW", "descricao": "Redesenha tela."},
    "R": {"modo": "toggle", "exemplo": "Ver REDRAW", "descricao": "Alias de REDRAW."},
    "REGEN": {"modo": "toggle", "exemplo": "REGEN", "descricao": "Regenera desenho."},
    "RE": {"modo": "toggle", "exemplo": "Ver REGEN", "descricao": "Alias de REGEN."},
    "REGENALL": {"modo": "toggle", "exemplo": "REGENALL", "descricao": "Regenera todo desenho."},
    "REA": {"modo": "toggle", "exemplo": "Ver REGENALL", "descricao": "Alias de REGENALL."},

    # Consulta
    "DIST": {"modo": "linha", "exemplo": "DIST (ponto1, ponto2)", "descricao": "Distância entre 2 pontos."},
    "DI": {"modo": "linha", "exemplo": "Ver DIST", "descricao": "Alias de DIST."},
    "LIST": {"modo": "selecao", "exemplo": "LIST (selecione objetos)", "descricao": "Lista propriedades detalhadas."},
    "LI": {"modo": "selecao", "exemplo": "Ver LIST", "descricao": "Alias de LIST."},
    "ID": {"modo": "linha", "exemplo": "ID (clique ponto)", "descricao": "Coordenadas do ponto."},
    "AREA": {"modo": "dialog", "exemplo": "AREA [Objeto/Adicionar/Subtrair/Pontos]", "descricao": "Área e perímetro."},
    "AA": {"modo": "dialog", "exemplo": "Ver AREA", "descricao": "Alias de AREA."},
    "PERIMETER": {"modo": "dialog", "exemplo": "PERIMETER", "descricao": "Perímetro (parte de AREA)."},
    "PERIM": {"modo": "dialog", "exemplo": "Ver PERIMETER", "descricao": "Alias de PERIMETER."},

    # Arquivo
    "NEW": {"modo": "arquivo", "exemplo": "NEW (ou NOVO / QNEW)", "descricao": "Novo desenho em branco."},
    "NOVO": {"modo": "arquivo", "exemplo": "Ver NEW", "descricao": "Alias de NEW."},
    "QNEW": {"modo": "arquivo", "exemplo": "Ver NEW", "descricao": "Alias de NEW."},
    "OPEN": {"modo": "arquivo", "exemplo": "OPEN (selecione arquivo.dxf)", "descricao": "Abrir desenho DXF."},
    "SAVE": {"modo": "arquivo", "exemplo": "SAVE / SAVEAS (arquivo.dxf)", "descricao": "Salvar desenho."},
    "SAVEAS": {"modo": "arquivo", "exemplo": "Ver SAVE", "descricao": "Alias de SAVE."},
    "DXFOUT": {"modo": "arquivo", "exemplo": "Ver SAVE", "descricao": "Alias de SAVE."},
    "QSAVE": {"modo": "arquivo", "exemplo": "QSAVE (Ctrl+S - salva com backup .bak)", "descricao": "Salva rápido no arquivo atual."},
    "Q": {"modo": "arquivo", "exemplo": "Ver QSAVE", "descricao": "Alias de QSAVE."},
    "PRINT": {"modo": "dialog_janela", "exemplo": "PRINT / IMPRIMIR / PLOTAR", "descricao": "Imprimir/plotar desenho."},
    "IMPRIMIR": {"modo": "dialog_janela", "exemplo": "Ver PRINT", "descricao": "Alias de PRINT."},
    "PLOTAR": {"modo": "dialog_janela", "exemplo": "Ver PRINT", "descricao": "Alias de PRINT."},
    "PLOT": {"modo": "dialog_janela", "exemplo": "Ver PRINT", "descricao": "Alias de PRINT."},

    # Undo/Redo
    "UNDO": {"modo": "toggle", "exemplo": "UNDO / U", "descricao": "Desfazer última ação."},
    "U": {"modo": "toggle", "exemplo": "Ver UNDO", "descricao": "Alias de UNDO."},
    "REDO": {"modo": "toggle", "exemplo": "REDO / Y", "descricao": "Refazer ação desfeita."},
    "Y": {"modo": "toggle", "exemplo": "Ver REDO", "descricao": "Alias de REDO."},
    "REDO": {"modo": "toggle", "exemplo": "REDO / Y", "descricao": "Refazer última ação desfeita."},

    # Configurações
    "UNITS": {"modo": "dialog_janela", "exemplo": "UNITS (não implementado)", "descricao": "Configurar unidades (pendente)."},
    "UN": {"modo": "dialog_janela", "exemplo": "Ver UNITS", "descricao": "Alias de UNITS."},
    "SETVAR": {"modo": "parametros", "exemplo": "SETVAR variavel=valor", "descricao": "Define variável de sistema (pendente)."},
    "OSNAP": {"modo": "dialog", "exemplo": "OSNAP [END/MID/CEN/NOD/QUA/INT/EXT/INS/NEA/APP]", "descricao": "Configura OSNAP."},
    "OS": {"modo": "dialog", "exemplo": "Ver OSNAP", "descricao": "Alias de OSNAP."},
    "OSMODE": {"modo": "parametros", "exemplo": "OSMODE 123 (bitmask)", "descricao": "OSNAP via bitmask."},
    "SNAP": {"modo": "toggle", "exemplo": "SNAP ON/OFF", "descricao": "Ativa/desativa snap de grade."},
    "SN": {"modo": "toggle", "exemplo": "Ver SNAP", "descricao": "Alias de SNAP."},
    "GRID": {"modo": "toggle", "exemplo": "GRID ON/OFF", "descricao": "Ativa/desativa grade."},
    "GR": {"modo": "toggle", "exemplo": "Ver GRID", "descricao": "Alias de GRID."},
    "ORTHO": {"modo": "toggle", "exemplo": "ORTHO ON/OFF", "descricao": "Ativa/desativa ortogonal."},
    "OR": {"modo": "toggle", "exemplo": "Ver ORTHO", "descricao": "Alias de ORTHO."},
    "POLAR": {"modo": "toggle", "exemplo": "POLAR ON/OFF", "descricao": "Ativa/desativa tracking polar."},
    "POL": {"modo": "toggle", "exemplo": "Ver POLAR", "descricao": "Alias de POLAR."},

    # Coordenadas/Sistemas
    "COORDS": {"modo": "toggle", "exemplo": "COORDS (não implementado)", "descricao": "Exibe coordenadas do cursor (pendente)."},
    "UTM": {"modo": "dialog", "exemplo": "UTM [x,y / lat,lon] [fuso] [datum]", "descricao": "Conversão UTM <-> Geográfico."},
    "FUSO": {"modo": "dialog", "exemplo": "FUSO (longitude)", "descricao": "Detecta fuso UTM automático."},
    "HELMERT": {"modo": "dialog", "exemplo": "HELMERT (não implementado)", "descricao": "Transformação Helmert (pendente)."},
    "SIGEF": {"modo": "dialog", "exemplo": "SIGEF (não implementado)", "descricao": "Cliente SIGEF/INCRA (pendente)."},

    # GeoPackage
    "GPKG": {"modo": "dialog", "exemplo": "GPKG [NEW/INFO/CHECK/CRS/EXPORT/IMPORT/PREVIA/LAYERS]", "descricao": "Gerencia GeoPackage."},
    "GPKG_NEW": {"modo": "dialog", "exemplo": "GPKG NEW arquivo.gpkg", "descricao": "Cria novo GPKG."},
    "GPKG_INFO": {"modo": "dialog", "exemplo": "GPKG INFO arquivo.gpkg", "descricao": "Info do GPKG."},
    "GPKG_CHECK": {"modo": "dialog", "exemplo": "GPKG CHECK arquivo.gpkg", "descricao": "Valida GPKG."},
    "GPKG_CRS": {"modo": "dialog", "exemplo": "GPKG CRS arquivo.gpkg 31983", "descricao": "Define CRS."},
    "GPKG_EXPORT": {"modo": "dialog", "exemplo": "GPKG EXPORT arquivo.gpkg", "descricao": "Exporta DXF->GPKG."},
    "GPKG_IMPORT": {"modo": "dialog", "exemplo": "GPKG IMPORT arquivo.gpkg", "descricao": "Importa GPKG->DXF."},
    "GPKG_PREVIA": {"modo": "dialog", "exemplo": "GPKG PREVIA arquivo.gpkg", "descricao": "Prévia importação."},
    "GPKG_LAYERS": {"modo": "dialog", "exemplo": "GPKG LAYERS arquivo.gpkg", "descricao": "Lista camadas."},

    # RTK/GNSS
    "RTK": {"modo": "dialog", "exemplo": "RTK [SETUP/INFO/FORMATOS/DETECT/CONVERT/PPK/PPP/RESUMO/POSSTATS/MODELOS/CONF/LACUNAS/DEDUP/POSIMP/CANCELAR]", "descricao": "Pipeline GNSS/RTKLIB."},
    "RTK_SETUP": {"modo": "dialog", "exemplo": "RTK SETUP [rover/base] [porta] [baud]", "descricao": "Configura equipamento."},
    "RTK_INFO": {"modo": "dialog", "exemplo": "RTK INFO", "descricao": "Info do equipamento."},
    "RTK_FORMATOS": {"modo": "dialog", "exemplo": "RTK FORMATOS", "descricao": "Formatos suportados."},
    "RTK_DETECT": {"modo": "dialog", "exemplo": "RTK DETECT", "descricao": "Detecta porta/receptor."},
    "RTK_CONVERT": {"modo": "dialog", "exemplo": "RTK CONVERT arquivo.ubx", "descricao": "Converte UBX->RINEX."},
    "RTK_PPK": {"modo": "dialog", "exemplo": "RTK PPK base.obs rover.obs", "descricao": "Pós-processamento PPK."},
    "RTK_PPP": {"modo": "dialog", "exemplo": "RTK PPP rover.obs", "descricao": "Correção PPP."},
    "RTK_RESUMO": {"modo": "dialog", "exemplo": "RTK RESUMO arquivo.pos", "descricao": "Resumo de .pos."},
    "RTK_POSSTATS": {"modo": "dialog", "exemplo": "RTK POSSTATS arquivo.pos", "descricao": "Estatísticas por época."},
    "RTK_MODELOS": {"modo": "dialog", "exemplo": "RTK MODELOS", "descricao": "Modelos de antena/receptor."},
    "RTK_CONF": {"modo": "dialog", "exemplo": "RTK CONF arquivo.conf", "descricao": "Configura processamento."},
    "RTK_LACUNAS": {"modo": "dialog", "exemplo": "RTK LACUNAS arquivo.pos", "descricao": "Detecta lacunas."},
    "RTK_DEDUP": {"modo": "dialog", "exemplo": "RTK DEDUP arquivo.pos", "descricao": "Remove duplicatas."},
    "RTK_POSIMP": {"modo": "dialog", "exemplo": "RTK POSIMP arquivo.pos", "descricao": "Importa .pos como pontos."},
    "RTK_CANCELAR": {"modo": "dialog", "exemplo": "RTK CANCELAR", "descricao": "Cancela processamento."},

    # Topografia
    "TOPO": {"modo": "dialog", "exemplo": "TOPO [PT/POLIG/IRRAD/NIVEL/DIVAREA/MDT/CURVAS/PERFIL/SECAO/VOLUME]", "descricao": "Módulo topografia."},
    "TOPO2": {"modo": "dialog", "exemplo": "TOPO2 [UTM/FUSO/HELMERT/SGL/LEGAL/...]", "descricao": "Topografia avançada."},
    "PT": {"modo": "dialog", "exemplo": "TOPO PT (cadastro de pontos)", "descricao": "Cadastro de pontos topográficos."},
    "POLIG": {"modo": "dialog", "exemplo": "TOPO POLIG (poligonais)", "descricao": "Poligonais."},
    "IRRAD": {"modo": "dialog", "exemplo": "TOPO IRRAD (irradiação)", "descricao": "Irradiação."},
    "NIVEL": {"modo": "dialog", "exemplo": "TOPO NIVEL (nivelamento)", "descricao": "Nivelamento."},
    "DIVAREA": {"modo": "dialog", "exemplo": "DIVAREA (divisão por área)", "descricao": "Divisão de área."},
    "MDT": {"modo": "dialog", "exemplo": "MDT (modelo digital)", "descricao": "MDT/Curvas/Perfil/Seção/Volume."},
    "CURVAS": {"modo": "dialog", "exemplo": "CURVAS (curvas de nível)", "descricao": "Curvas de nível."},
    "PERFIL": {"modo": "dialog", "exemplo": "PERFIL (perfil longitudinal)", "descricao": "Perfil longitudinal."},
    "SECAO": {"modo": "dialog", "exemplo": "SECAO (seções transversais)", "descricao": "Seções transversais."},
    "VOLUME": {"modo": "dialog", "exemplo": "VOLUME (volumes/terraplenagem)", "descricao": "Volumes."},
    "HIPSO": {"modo": "dialog", "exemplo": "HIPSO (hidrografia)", "descricao": "Hidrografia."},
    "INUNDA": {"modo": "dialog", "exemplo": "INUNDA (inundação)", "descricao": "Inundação."},
    "DECLIV": {"modo": "dialog", "exemplo": "DECLIV (declividade)", "descricao": "Declividade."},

    # Legal
    "LEGAL": {"modo": "dialog", "exemplo": "LEGAL [LERMEMO/MEMORIALOUT/ODSIN/ODSOUT/...]", "descricao": "Módulo legal/memorial."},
    "LERMEMO": {"modo": "arquivo", "exemplo": "LERMEMO arquivo.txt", "descricao": "Importa memorial textual."},
    "MEMORIALIN": {"modo": "arquivo", "exemplo": "Ver LERMEMO", "descricao": "Alias de LERMEMO."},
    "MEMORIALOUT": {"modo": "arquivo", "exemplo": "MEMORIALOUT arquivo.txt", "descricao": "Exporta memorial."},
    "ODSIN": {"modo": "arquivo", "exemplo": "ODSIN arquivo.ods", "descricao": "Importa ODS (SIGEF/INCRA)."},
    "ODSOUT": {"modo": "arquivo", "exemplo": "Ver ODSIN", "descricao": "Alias de ODSIN."},
    "KMLIN": {"modo": "arquivo", "exemplo": "KMLIN arquivo.kml", "descricao": "Importa KML."},
    "KMLOUT": {"modo": "arquivo", "exemplo": "Ver KMLIN", "descricao": "Alias de KMLIN."},
    "SHP": {"modo": "arquivo", "exemplo": "SHP IN/OUT arquivo.shp", "descricao": "Importa/exporta Shapefile."},
    "SIG": {"modo": "dialog", "exemplo": "SIG (cartório)", "descricao": "SIG cartorial."},
    "SOBREPOE": {"modo": "dialog", "exemplo": "SOBREPOE (sobreposição)", "descricao": "Sobreposição."},
    "GAPS": {"modo": "dialog", "exemplo": "GAPS (lacunas)", "descricao": "Detecção de lacunas."},
    "LAUDO": {"modo": "dialog", "exemplo": "LAUDO (laudo técnico)", "descricao": "Gera laudo."},
    "COMPARA": {"modo": "dialog", "exemplo": "COMPARA (comparar memoriais)", "descricao": "Comparador de memoriais."},
    "DESMEM": {"modo": "dialog", "exemplo": "DESMEM (desmembramento)", "descricao": "Desmembramento."},
    "FECHAMENTO": {"modo": "dialog", "exemplo": "FECHAMENTO (fechamento poligonal)", "descricao": "Fechamento."},
    "VERTVP": {"modo": "dialog", "exemplo": "VERTVP (vértices VP)", "descricao": "Vértices VP."},
    "LOCACAO": {"modo": "dialog", "exemplo": "LOCACAO (locação)", "descricao": "Locação."},
    "ROTEIRO": {"modo": "dialog", "exemplo": "ROTEIRO (roteiro de obras)", "descricao": "Roteiro."},

    # Fase3/Fase4
    "FASE3": {"modo": "dialog", "exemplo": "FASE3 [ARRU/VIAS/INTERSEC/SUPERELEV/ESPIRAL/MDT/...]", "descricao": "Módulo Campo e Vias."},
    "FASE4": {"modo": "dialog", "exemplo": "FASE4 [LAYOUT/PRINT/DIMSTYLE/BLOCOS]", "descricao": "CAD Avançado."},
    "ARRU": {"modo": "dialog", "exemplo": "ARRU (arruamento)", "descricao": "Arruamento."},
    "VIAS": {"modo": "dialog", "exemplo": "VIAS (vias)", "descricao": "Vias (legado)."},
    "INTERSEC": {"modo": "dialog", "exemplo": "INTERSEC (interseções)", "descricao": "Interseções."},
    "SUPERELEV": {"modo": "dialog", "exemplo": "SUPERELEV (superelevação)", "descricao": "Superelevação."},
    "ESPIRAL": {"modo": "dialog", "exemplo": "ESPIRAL (espirais)", "descricao": "Espirais de transição."},
    "CAMPOVIAS": {"modo": "dialog", "exemplo": "Painel Campo e Vias", "descricao": "Painel Campo e Vias (igual a FASE3)."},
    "CADAVANCADO": {"modo": "dialog", "exemplo": "Painel CAD Avançado", "descricao": "Painel CAD Avançado (igual a FASE4)."},

    # Vias (Bloco IV)
    "VIA": {"modo": "dialog", "exemplo": "VIA [SECOES/SECAO/VALIDAR/NORMAS/GERAR/REGERAR/APAGAR/LISTA/ALCAS/SALVAR/CARREGAR/DIAG/JANELA]", "descricao": "Via parametrizada (corridor)."},
    "VIA_SECOES": {"modo": "dialog", "exemplo": "VIA SECOES", "descricao": "Lista seções-tipo disponíveis."},
    "VIA_SECAO": {"modo": "dialog", "exemplo": "VIA SECAO LOCAL2F FAIXAS=3.5,3.5 ACOST=1.5", "descricao": "Define/edita seção-tipo."},
    "VIA_VALIDAR": {"modo": "dialog", "exemplo": "VIA VALIDAR [nome_secao]", "descricao": "Valida seção contra normas."},
    "VIA_NORMAS": {"modo": "dialog", "exemplo": "VIA NORMAS", "descricao": "Mostra normas de referência."},
    "VIA_GERAR": {"modo": "selecao", "exemplo": "VIA GERAR NOME=AV1 SECAO=COLETORA4F HATCH=ON (selecione eixo)", "descricao": "Gera via a partir de eixo selecionado."},
    "VIA_REGERAR": {"modo": "dialog", "exemplo": "VIA REGERAR AV1 [RAIO= PASSO= LBO= SECAO=]", "descricao": "Regera via existente (não aceita HATCH)."},
    "VIA_APAGAR": {"modo": "dialog", "exemplo": "VIA APAGAR AV1", "descricao": "Apaga via e suas marcas."},
    "VIA_LISTA": {"modo": "dialog", "exemplo": "VIA LISTA", "descricao": "Lista vias definidas."},
    "VIA_ALCAS": {"modo": "dialog", "exemplo": "VIA ALCAS [AV1] [CSV=arquivo.csv]", "descricao": "Exporta alças de posição."},
    "VIA_SALVAR": {"modo": "arquivo", "exemplo": "VIA SALVAR vias.json", "descricao": "Salva definição das vias (JSON sidecar)."},
    "VIA_CARREGAR": {"modo": "arquivo", "exemplo": "VIA CARREGAR vias.json", "descricao": "Carrega definição das vias."},
    "VIA_DIAG": {"modo": "dialog", "exemplo": "VIA DIAG", "descricao": "Diagnóstico de vias."},
    "VIA_JANELA": {"modo": "dialog_janela", "exemplo": "VIA JANELA", "descricao": "Janela de edição de vias."},
    "VIAQUANT": {"modo": "dialog_janela", "exemplo": "VIAQUANT", "descricao": "Janela de quantitativos de vias."},
    "VIA_SINAL": {"modo": "dialog", "exemplo": "VIA SINAL AV1 EIXO=LFO-2 LMS=LMS-2 LBO=ON [CAD=3/9] [AJUSTAR=ON]", "descricao": "Sinalização horizontal (MBST Vol. IV)."},
    "VIA_SINAL_APAGAR": {"modo": "dialog", "exemplo": "VIA SINAL AV1 APAGAR", "descricao": "Apaga marcas de sinalização."},
    "VIA_SINAL_LISTA": {"modo": "dialog", "exemplo": "VIA SINAL LISTA", "descricao": "Lista configuração de sinalização."},
    "VIA_SINAL_AJUDA": {"modo": "dialog", "exemplo": "VIA SINAL AJUDA", "descricao": "Ajuda detalhada VIA SINAL."},
    "VIA_SINAL_DIAG": {"modo": "dialog", "exemplo": "VIA SINAL DIAG", "descricao": "Diagnóstico de hachuras de sinalização."},
    "VIA_SINAL_REFRESH": {"modo": "toggle", "exemplo": "VIA SINAL REFRESH", "descricao": "Reconstrói cena das hachuras."},
    "VIA_PLACA": {"modo": "dialog", "exemplo": "VIA PLACA [LISTA/BUSCAR/INCLUIR/APAGAR/POSICIONAR/POSICAO/INVENTARIO/AJUDA]", "descricao": "Biblioteca de placas MBST Vol. I–III, VIII."},
    "VIAEIXO": {"modo": "linha", "exemplo": "VIAEIXO (clique vértices, Enter finaliza, Esc cancela)", "descricao": "Desenho ponto a ponto do eixo (Bloco IV-B)."},
    "VIA_EIXO": {"modo": "linha", "exemplo": "Ver VIAEIXO", "descricao": "Alias de VIAEIXO."},

    # Tráfego (Bloco IV-F)
    "TRAFEGO": {"modo": "dialog", "exemplo": "TRAFEGO [DVU/DVP/LRV/LOS/SWEPT/SEMAFORO/INTERSECAO_VALIDAR/VEICULOS_LISTA/CAPACIDADE/DIAG/REFRESH]", "descricao": "Engenharia de tráfego (MBST/DNIT/HCM)."},
    "TRAFEGO_DVU": {"modo": "dialog", "exemplo": "TRAFEGO DVU 80 250", "descricao": "Verifica proibição de ultrapassagem (MBST Vol. IV)."},
    "TRAFEGO_DVP": {"modo": "dialog", "exemplo": "TRAFEGO DVP 80 [t_r=2.5] [atrito=auto] [gradiente=0]", "descricao": "Calcula DVP analítico (DNIT/ABNT)."},
    "TRAFEGO_LRV": {"modo": "dialog", "exemplo": "TRAFEGO LRV 80", "descricao": "Largura e cadência da LRV (MBST Vol. IV)."},
    "TRAFEGO_LOS": {"modo": "dialog", "exemplo": "TRAFEGO LOS PISTA_SIMPLES 1000 600 [opcoes]", "descricao": "Nível de serviço (HCM/DNIT)."},
    "TRAFEGO_SWEPT": {"modo": "dialog", "exemplo": "TRAFEGO SWEPT VP \"[[0,0],[20,0],[20,10]]\" [velocidade=20]", "descricao": "Swept path (veículos DNIT IPR 718)."},
    "TRAFEGO_SEMAFORO": {"modo": "dialog", "exemplo": "TRAFEGO SEMAFORO '{\"N-S\":800}' '{\"N-S\":1800}' [ciclo=120]", "descricao": "Ciclo semafórico (Webster/CONTRAN)."},
    "TRAFEGO_INTERSECAO_VALIDAR": {"modo": "dialog", "exemplo": "TRAFEGO INTERSECAO_VALIDAR '{\"tipo\":\"cruzamento\",...}'", "descricao": "Valida geometria interseção (DNIT IPR 718)."},
    "TRAFEGO_VEICULOS_LISTA": {"modo": "dialog", "exemplo": "TRAFEGO VEICULOS_LISTA", "descricao": "Lista veículos de projeto DNIT."},
    "TRAFEGO_CAPACIDADE": {"modo": "dialog", "exemplo": "TRAFEGO CAPACIDADE 2 [largura=3.5] [vel_livre=80] [terreno=plano] [pesados=0.1] [exclusiva=false]", "descricao": "Capacidade por faixa."},
    "TRAFEGO_DIAG": {"modo": "dialog", "exemplo": "TRAFEGO DIAG", "descricao": "Diagnóstico interno."},
    "TRAFEGO_REFRESH": {"modo": "toggle", "exemplo": "TRAFEGO REFRESH", "descricao": "Reconstrói cena."},

    # Persistência Vias (Bloco IV-G)
    "DECISION_LOG": {"modo": "dialog", "exemplo": "DECISION_LOG [NOVO/REGISTRAR/LISTAR/REGRA/TIPO/EXPORTAR/LIMPAR]", "descricao": "Log de decisões por projeto."},
    "BLOCOS": {"modo": "dialog", "exemplo": "BLOCOS [LISTA/CATEGORIA/REGRA/INSERIR/INFO]", "descricao": "Blocos nativos do assistente (28)."},
    "BLOCOS_LISTA": {"modo": "dialog", "exemplo": "BLOCOS LISTA", "descricao": "Lista todos os 28 blocos."},
    "BLOCOS_CATEGORIA": {"modo": "dialog", "exemplo": "BLOCOS CATEGORIA esquadria", "descricao": "Filtra por categoria."},
    "BLOCOS_REGRA": {"modo": "dialog", "exemplo": "BLOCOS REGRA R-022", "descricao": "Blocos vinculados à regra."},
    "BLOCOS_INSERIR": {"modo": "linha", "exemplo": "BLOCOS INSERIR PORTA_80x210 10 20 [rotacao] [parede]", "descricao": "Insere bloco com auditoria."},
    "BLOCOS_INFO": {"modo": "dialog", "exemplo": "BLOCOS INFO PORTA_80x210", "descricao": "Detalhes do bloco."},
    "DSLRENDER": {"modo": "dialog", "exemplo": "DSLRENDER (renderiza DSL UC-001 no canvas)", "descricao": "Teste render DSL."},

    # Bloco V - Assistente
    "ASSISTENTE": {"modo": "dialog", "exemplo": "ASSISTENTE analisar_pedido \"casa 3 quartos\" | verificar_viabilidade 100 10 20 | auditar_ambiente dormitorio 13.5 2.5 | orcar dsl 25", "descricao": "Suíte assistente_cad_suite: ferramenta adicional do Assistente (9 tools)."},

    # CogoPoints
    "COGO": {"modo": "toggle", "exemplo": "COGO ON/OFF", "descricao": "Liga/desliga desenho de CogoPoints."},
    "COGOSTYLE": {"modo": "dialog", "exemplo": "COGOSTYLE (estilo ativo)", "descricao": "Estilo dos pontos."},
    "COGODIAG": {"modo": "dialog", "exemplo": "COGODIAG", "descricao": "Diagnóstico de CogoPoints."},
    "COGOPERF": {"modo": "toggle", "exemplo": "COGOPERF ON/OFF", "descricao": "Modo desempenho."},
    "COGOCACHE": {"modo": "toggle", "exemplo": "COGOCACHE ON/OFF", "descricao": "Cache de desenho."},
    "COGOVIEW": {"modo": "toggle", "exemplo": "COGOVIEW ON/OFF", "descricao": "Visualização."},
    "COGOMOUSE": {"modo": "toggle", "exemplo": "COGOMOUSE ON/OFF", "descricao": "Modo mouse."},
    "COGOCAMADA": {"modo": "dialog", "exemplo": "COGOCAMADA", "descricao": "Camada dos pontos."},
    "COGOLAYER": {"modo": "dialog", "exemplo": "Ver COGOCAMADA", "descricao": "Alias."},
    "CPOINT": {"modo": "linha", "exemplo": "CPOINT [Z=100] [COD=POSTE] [DESC=Poste] [NOME=P] 100,200[,50]", "descricao": "Cria CogoPoint (clique ou coordenadas)."},
    "CPEDIT": {"modo": "linha", "exemplo": "CPEDIT <Nome|#Numero|SEL> campo=valor... | Sem args: clique no ponto", "descricao": "Edita CogoPoint."},
    "CPLIST": {"modo": "dialog", "exemplo": "CPLIST [FILTRO] [ORD=campo] [CSV=arquivo] [SEL] [ZOOM]", "descricao": "Lista CogoPoints (filtra, ordena, CSV, zoom)."},
    "CPGROUP": {"modo": "dialog", "exemplo": "CPGROUP [LIST|ADD|REMOVE|DELETE|SEL|SHOW] [grupo=...]", "descricao": "Grupos de CogoPoints."},
    "CPCONV": {"modo": "dialog", "exemplo": "CPCONV [CHECK]", "descricao": "Converte pontos antigos (cruz+texto) para CogoPoints."},
    "CPTABLE": {"modo": "dialog_janela", "exemplo": "CPTABLE", "descricao": "Tabela editável de CogoPoints."},

    # Point Style
    "POINTSTYLE": {"modo": "dialog_janela", "exemplo": "POINTSTYLE [LIST/SHOW/SET/NEW/COPY/RENAME/DELETE/RESET/MOD/LAYER/DIAG]", "descricao": "Gerenciador de estilos de pontos (menu Format > Point Style)."},
    "PTSTYLE": {"modo": "dialog_janela", "exemplo": "Ver POINTSTYLE", "descricao": "Alias de POINTSTYLE."},
    "DDPTYPE": {"modo": "dialog_janela", "exemplo": "Ver POINTSTYLE", "descricao": "Alias de POINTSTYLE (AutoCAD)."},
    "ESTILOPONTO": {"modo": "dialog_janela", "exemplo": "Ver POINTSTYLE", "descricao": "Alias de POINTSTYLE (PT)."},

    # hgeoHNOR (D3)
    "HGEOHNOR": {"modo": "dialog", "exemplo": "HGEOHNOR [CARREGAR/VALIDAR/APLICAR/CONVERTER/STATUS/LIMPAR]", "descricao": "Altitude ortométrica via hgeoHNOR (IBGE)."},
    "HGEOHNOR_CARREGAR": {"modo": "dialog", "exemplo": "HGEOHNOR CARREGAR pasta_grades", "descricao": "Carrega grades IBGE."},
    "HGEOHNOR_VALIDAR": {"modo": "dialog", "exemplo": "HGEOHNOR VALIDAR", "descricao": "Valida grades."},
    "HGEOHNOR_APLICAR": {"modo": "dialog", "exemplo": "HGEOHNOR APLICAR", "descricao": "Aplica Z ortométrico."},
    "HGEOHNOR_CONVERTER": {"modo": "dialog", "exemplo": "HGEOHNOR CONVERTER", "descricao": "Converte elipsóide->ortométrico."},
    "HGEOHNOR_STATUS": {"modo": "dialog", "exemplo": "HGEOHNOR STATUS", "descricao": "Status das grades."},
    "HGEOHNOR_LIMPAR": {"modo": "dialog", "exemplo": "HGEOHNOR LIMPAR", "descricao": "Limpa grades."},
    "DXFPONTOS": {"modo": "dialog", "exemplo": "DXFPONTOS [ALTURA=2.5]", "descricao": "Exporta CogoPoints como POINT+TEXT no DXF."},
    "DXFCHECK": {"modo": "dialog", "exemplo": "DXFCHECK [arquivo.dxf]", "descricao": "Valida DXF para AutoCAD (R12/R2000/nativo)."},

    # Utilitários
    "HELP": {"modo": "dialog", "exemplo": "HELP / AJUDA / ? [comando]", "descricao": "Mostra ajuda. Com argumento: ajuda específica."},
    "AJUDA": {"modo": "dialog", "exemplo": "Ver HELP", "descricao": "Alias de HELP."},
    "?": {"modo": "dialog", "exemplo": "Ver HELP", "descricao": "Alias de HELP."},
    "AJUDA_LACUNAS": {"modo": "dialog", "exemplo": "AJUDA LACUNAS", "descricao": "Lista comandos sem ajuda registrada."},
    "STATUS": {"modo": "dialog", "exemplo": "STATUS (não implementado)", "descricao": "Status do desenho (pendente)."},
    "QUIT": {"modo": "arquivo", "exemplo": "QUIT / EXIT", "descricao": "Sair do programa."},
    "EXIT": {"modo": "arquivo", "exemplo": "Ver QUIT", "descricao": "Alias de QUIT."},
    "CALC": {"modo": "dialog", "exemplo": "CALC (expressão)", "descricao": "Calculadora (Ctrl+Shift+K)."},
    "APPLOAD": {"modo": "arquivo", "exemplo": "APPLOAD extensao.py", "descricao": "Carrega extensão Python."},
    "AP": {"modo": "arquivo", "exemplo": "Ver APPLOAD", "descricao": "Alias de APPLOAD."},
    "EXTLIST": {"modo": "dialog", "exemplo": "EXTLIST", "descricao": "Lista extensões carregadas."},
    "EXTRELOAD": {"modo": "dialog", "exemplo": "EXTRELOAD", "descricao": "Recarrega extensões."},
    "PAN": {"modo": "toggle", "exemplo": "PAN (mostra/oculta painel de comando)", "descricao": "Painel de comando."},
    "UID": {"modo": "linha", "exemplo": "UID (selecione objeto)", "descricao": "Mostra UID da entidade."},
    "FINDUID": {"modo": "dialog", "exemplo": "FINDUID <uid>", "descricao": "Localiza entidade por UID."},
    "UIDREPORT": {"modo": "dialog", "exemplo": "UIDREPORT", "descricao": "Relatório de UIDs."},
    "PROVLOG": {"modo": "dialog", "exemplo": "PROVLOG", "descricao": "Log de proveniência."},
    "SELORIGIN": {"modo": "dialog", "exemplo": "SELORIGIN <origem>", "descricao": "Seleciona por origem."},
    "NOMESDIAG": {"modo": "dialog", "exemplo": "NOMESDIAG", "descricao": "Diagnóstico nomes dos painéis/menus."},
    "EDIT2DDIAG": {"modo": "dialog", "exemplo": "EDIT2DDIAG", "descricao": "Diagnóstico comandos edição 2D."},
    "FORMDIAG": {"modo": "dialog", "exemplo": "FORMDIAG", "descricao": "Diagnóstico painéis (rótulos/larguras)."},
    "EDIT2D": {"modo": "dialog", "exemplo": "Menu Edição 2D", "descricao": "Acesso ao menu Edição 2D."},
}

# ============================================================
# 2. MESCLAGEM COM HELPS EXISTENTES
# ============================================================

ALL_HELP = {}

def _merge_help(source: dict, prefix: str = ""):
    for k, v in source.items():
        key = (prefix + k).upper()
        if isinstance(v, dict) and "modo" in v:
            ALL_HELP[key] = v
        elif isinstance(v, str):
            # Formato legado: converte
            ALL_HELP[key] = {"modo": "legado", "exemplo": "", "descricao": v}
        elif isinstance(v, dict):
            for sk, sv in v.items():
                ALL_HELP[(prefix + k + "_" + sk).upper()] = {"modo": "sub", "exemplo": "", "descricao": sv}

# Helps dos módulos existentes
from core.cogo_cmd import HELP as COGO_HELP
from core.hgeohnor import HELP_HGEOHNOR

_merge_help(CORE_HELP, "")
_merge_help(COGO_HELP, "COGO_")
_merge_help(HELP_HGEOHNOR, "HGEOHNOR_")

# Garante que todos em CORE_HELP têm estrutura nova
for k, v in CORE_HELP.items():
    k_up = k.upper()
    if k_up not in ALL_HELP or not isinstance(ALL_HELP.get(k_up), dict) or "modo" not in ALL_HELP[k_up]:
        if isinstance(v, dict) and "modo" in v:
            ALL_HELP[k_up] = v
        elif isinstance(v, str):
            ALL_HELP[k_up] = {"modo": "legado", "exemplo": "", "descricao": v}

# ============================================================
# 3. FUNÇÕES DE AJUDA
# ============================================================

def get_help(command=None):
    """Retorna ajuda para um comando ou lista todos se None.
    Sempre retorna lista de strings (compatibilidade).
    """
    if command is None:
        return list_all_help()
    c = command.upper().strip()
    if c in ALL_HELP:
        entry = ALL_HELP[c]
        if isinstance(entry, dict):
            return [format_help_entry(c, entry)]
        return [str(entry)]
    # Tenta alias
    from core.command_manager import ALIASES
    if c in ALIASES:
        alias = ALIASES[c]
        if alias.upper() in ALL_HELP:
            entry = ALL_HELP[alias.upper()]
            if isinstance(entry, dict):
                return [format_help_entry(alias.upper(), entry)]
            return [str(entry)]
    return [f"Comando '{command}' não encontrado. Digite HELP para lista completa."]


def format_help_entry(cmd: str, entry: dict | str) -> str:
    """Formata entrada de ajuda com modo e exemplo."""
    if isinstance(entry, str):
        # Formato legado: string simples
        return entry
    modo = entry.get("modo", "?")
    exemplo = entry.get("exemplo", "")
    desc = entry.get("descricao", "")
    partes = [f"{cmd} [{modo}]: {desc}"]
    if exemplo:
        partes.append(f"  Exemplo: {exemplo}")
    return "\n".join(partes)


def list_all_help() -> list[str]:
    """Lista todos os comandos agrupados por categoria."""
    # Categorias baseadas no modo
    cats = {}
    for cmd, entry in sorted(ALL_HELP.items()):
        if not isinstance(entry, dict):
            continue
        modo = entry.get("modo", "?")
        if modo not in cats:
            cats[modo] = []
        cats[modo].append(cmd)
    
    ordem_modos = ["linha", "polilinha", "dialog", "dialog_janela", "selecao", "parametros", "json", "toggle", "arquivo", "legado", "sub", "toggle"]
    
    out = ["Comandos VitaCAD (total: %d):" % len(ALL_HELP)]
    for modo in ordem_modos:
        if modo in cats:
            out.append(f"\n[{modo.upper()}] ({len(cats[modo])} comandos):")
            for c in sorted(cats[modo]):
                entry = ALL_HELP[c]
                desc = entry.get("descricao", "") if isinstance(entry, dict) else str(entry)
                ex = entry.get("exemplo", "") if isinstance(entry, dict) else ""
                out.append(f"  {c:<25s} - {desc[:80]}")
                if ex:
                    out.append(f"     Ex: {ex}")
    return out


def get_lacunas() -> list[str]:
    """Retorna comandos sem ajuda completa (modo 'legado' ou sem exemplo)."""
    lacunas = []
    for cmd, entry in sorted(ALL_HELP.items()):
        if not isinstance(entry, dict):
            lacunas.append(f"{cmd}: sem estrutura de ajuda")
            continue
        if entry.get("modo") == "legado":
            lacunas.append(f"{cmd}: modo legado (string simples)")
        elif not entry.get("exemplo"):
            lacunas.append(f"{cmd}: sem exemplo")
        elif not entry.get("descricao"):
            lacunas.append(f"{cmd}: sem descrição")
    return lacunas


def get_help_cmd(cmd_manager):
    """Registra comando HELP/AJUDA/? no gerenciador."""
    from core.command_manager import ALIASES

    def help_cmd(parts):
        if not parts:
            out = get_help()
            for line in out:
                cmd_manager.win.cli.log(line)
            return
        cmd = parts[0].upper()
        out = get_help(cmd)
        for line in out:
            cmd_manager.win.cli.log(line)

    for alias in ("HELP", "AJUDA", "?"):
        if alias not in ALIASES:
            ALIASES[alias] = "HELP"
    return help_cmd


def install_help(win):
    """Instala ajuda no VitaCAD."""
    cm = win.commands
    if getattr(cm, "_help_installed", False):
        return
    cm._help_installed = True
    cm.ALL_HELP = ALL_HELP
    prev = cm.start
    def start(token, _p=prev):
        t = token.strip()
        if t.upper().startswith("HELP ") or t.upper().startswith("AJUDA ") or t == "HELP" or t == "AJUDA" or t == "?":
            cm.cancel(silent=True)
            parts = t.split(None, 1)
            cmd = parts[1] if len(parts) > 1 else None
            out = get_help(cmd)
            for ln in out:
                win.cli.log(ln)
            return
        if t.upper().startswith("AJUDA LACUNAS"):
            cm.cancel(silent=True)
            for ln in get_lacunas():
                win.cli.log(ln)
            return
        return prev(token)
    cm.start = start
    win.cli.log("HELP/AJUDA/? e AJUDA LACUNAS disponíveis.")