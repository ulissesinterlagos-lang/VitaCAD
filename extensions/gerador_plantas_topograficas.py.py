"""Extensão MEMOPLANTA - Gera plantas automáticas dos memoriais (MemorialToolsPro QGIS)."""

import importlib
import io
import math
import os
import re
import subprocess
import sys
import textwrap
import tkinter as tk
from tkinter import filedialog, messagebox

# ==============================================================================
# CONFIGURAÇÕES GERAIS E DEPENDÊNCIAS
# ==============================================================================
ESRI_SAT_URL = (
    "https://server.arcgisonline.com/ArcGIS/rest/services/"
    "World_Imagery/MapServer/tile/{z}/{y}/{x}"
)
ZOOM_SATELITE = 17

DEPENDENCIAS = {
    "ezdxf": "ezdxf",
    "matplotlib": "matplotlib",
    "PIL": "pillow",
    "pyproj": "pyproj",
    "requests": "requests",
}

# Referências globais preenchidas após garantir_dependencias()
ezdxf = None
TextEntityAlignment = None
patches = None
PdfPages = None
plt = None
Image = None
Transformer = None
requests = None
_TO_LATLON = None


def garantir_dependencias():
    """Verifica/instala dependências e importa os módulos no escopo global."""
    global ezdxf, TextEntityAlignment, patches, PdfPages, plt, Image, Transformer, requests, _TO_LATLON
    faltando = []
    for modulo, pacote in DEPENDENCIAS.items():
        try:
            importlib.import_module(modulo)
        except ImportError:
            faltando.append(pacote)
    if faltando:
        root_temp = tk.Tk()
        root_temp.withdraw()
        lista_str = ", ".join(faltando)
        autorizado = messagebox.askyesno(
            "Dependências Ausentes",
            "As seguintes bibliotecas não foram encontradas neste ambiente:\n\n"
            f"{lista_str}\n\n"
            "Deseja instalar automaticamente agora via pip?",
        )
        root_temp.destroy()
        if not autorizado:
            return False
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", *faltando])
        except subprocess.CalledProcessError as exc:
            root_err = tk.Tk()
            root_err.withdraw()
            messagebox.showerror("Erro na Instalação", f"{exc}")
            root_err.destroy()
            return False
    try:
        ezdxf = importlib.import_module("ezdxf")
        TextEntityAlignment = importlib.import_module("ezdxf.enums").TextEntityAlignment
        patches = importlib.import_module("matplotlib.patches")
        PdfPages = importlib.import_module("matplotlib.backends.backend_pdf").PdfPages
        plt = importlib.import_module("matplotlib.pyplot")
        Image = importlib.import_module("PIL.Image")
        Transformer = importlib.import_module("pyproj").Transformer
        requests = importlib.import_module("requests")
        _TO_LATLON = Transformer.from_crs("EPSG:31983", "EPSG:4326", always_xy=True)
    except Exception as exc:
        print(f"Falha ao carregar dependências: {exc}")
        return False
    return True


# ==============================================================================
# 1. PARSER DO MEMORIAL DESCRITIVO
# ==============================================================================
def parse_memorial(filepath):
    with open(filepath, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()
    lines = [line.strip() for line in text.splitlines()]
    full_text = "\n".join(lines)

    titulo_planta = "PLANTA TOPOGRÁFICA PLANIMÉTRICA"
    if lines:
        primeira_linha = lines[0].upper()
        if "UNIFICAÇÃO" in primeira_linha:
            titulo_planta = "PLANTA PARA UNIFICAÇÃO DE IMÓVEIS"
        elif "RETIFICAÇÃO" in primeira_linha:
            titulo_planta = "PLANTA PARA RETIFICAÇÃO DE ÁREA"
        elif "USUCAPIÃO" in primeira_linha:
            titulo_planta = "PLANTA PARA USUCAPIÃO"
        elif "DESMEMBRAMENTO" in primeira_linha:
            titulo_planta = "PLANTA PARA DESMEMBRAMENTO"

    def extrair_campo(padroes):
        for padrao in padroes:
            m = re.search(padrao, full_text, re.IGNORECASE)
            if m:
                val = m.group(1).strip()
                if val:
                    return val
        return ""

    dados = {
        "arquivo": os.path.basename(filepath),
        "titulo": titulo_planta,
        "imovel": extrair_campo([r"IMÓVEL(?:\s+UNIFICADO)?:\s*(.+)"]),
        "proprietario": extrair_campo([r"PROPRIETÁRIO\(A\):\s*(.+)"]),
        "cpf_cnpj": extrair_campo([r"CPF/CNPJ:\s*(.+)"]),
        "matricula": extrair_campo([r"MATRÍCULA(?:/REGISTRO)?:\s*(.+)"]),
        "cns": extrair_campo([r"CNS(?:/CARTÓRIO)?:\s*(.+)"]),
        "municipio": extrair_campo([r"MUNICÍPIO/UF:\s*(.+)"]),
        "comarca": extrair_campo([r"COMARCA:\s*(.+)"]),
        "area_registro": extrair_campo([r"ÁREA CONSTANTE DO REGISTRO:\s*([\d.,]+)\s*m²"]),
        "area_apurada": extrair_campo([r"ÁREA APURADA(?:\s+DA\s+UNIFICAÇÃO)?:\s*([\d.,]+)\s*m²"]),
        "perimetro": extrair_campo([r"PERÍMETRO APURADO:\s*([\d.,]+)\s*m"]),
        "sistema": extrair_campo([r"SISTEMA GEODÉSICO:\s*(.+)"]) or "SIRGAS2000 / UTM 23S",
        "rt_nome": extrair_campo([r"RESPONSÁVEL TÉCNICO:\s*(.+)"]),
        "rt_qualif": extrair_campo([r"QUALIFICAÇÃO:\s*(.+)"]),
        "rt_crea": extrair_campo([r"CREA-MG:\s*(.+)", r"CREA(?:/CAU)?:\s*(.+)"]),
        "rt_art": extrair_campo([r"ART/RRT:\s*(.+)"]),
        "data": "",
        "vertices": [],
        "segmentos": [],
        "texto_resumo": "",
    }

    if dados["rt_nome"].upper() == "UILSSES PEREIRA SILVA":
        dados["rt_nome"] = "ULISSES PEREIRA SILVA"

    m_data = re.search(r"([A-ZÀ-Ú\s]+/[A-Z]{2}),\s*(\d{2}/\d{2}/\d{4})", full_text)
    dados["data"] = m_data.group(2) if m_data else "08/12/2026"

    bloco_vertices = re.search(
        r"QUADRO DE VÉRTICES\s*\n(.*?)(?:\n\s*\n|QUADRO DE CONFRONTAÇÕES|FELIXLÂNDIA)",
        full_text,
        re.DOTALL | re.IGNORECASE,
    )
    if bloco_vertices:
        for v_line in bloco_vertices.group(1).splitlines():
            partes = [p.strip() for p in v_line.split("|")]
            if (
                len(partes) >= 3
                and re.match(r"^[A-Z0-9\-]+$", partes[0])
                and partes[0].upper() != "VÉRTICE"
            ):
                try:
                    nome_v = partes[0]
                    e_val = float(partes[1].replace(",", "."))
                    n_val = float(partes[2].replace(",", "."))
                    alt_val = partes[3] if len(partes) > 3 else ""
                    dados["vertices"].append(
                        {"id": nome_v, "E": e_val, "N": n_val, "alt": alt_val}
                    )
                except ValueError:
                    pass

    padrao_seg = re.compile(
        r"(?:Do vértice|deste)\s*(?:([A-Z0-9\-]+),.*?)?segue confrontando com\s*(.+?),\s*"
        r"com azimute\s*([^\s]+)\s*e distância\s*([\d.,]+)\s*m,\s*até o vértice\s*([A-Z0-9\-]+)",
        re.IGNORECASE | re.DOTALL,
    )
    for i, m in enumerate(padrao_seg.finditer(full_text)):
        v_ini = (
            m.group(1)
            if m.group(1)
            else (dados["vertices"][i]["id"] if i < len(dados["vertices"]) else f"V{i + 1}")
        )
        confrontante = re.sub(r"\s+", " ", m.group(2)).strip()
        azimute = m.group(3).strip()
        distancia = float(m.group(4).replace(",", "."))
        v_fim = m.group(5).strip()
        dados["segmentos"].append(
            {
                "de": v_ini,
                "para": v_fim,
                "confrontante": confrontante,
                "azimute": azimute,
                "distancia": distancia,
            }
        )

    if not dados["vertices"]:
        padrao_v_texto = re.finditer(
            r"vértice\s+([A-Z0-9\-]+),\s*(?:de\s+)?coordenadas\s+E(?:STE\s*\(m\))?\s*"
            r"([\d.]+)\s*m?\s*e\s*N(?:ORTE\s*\(m\))?\s*([\d.]+)",
            full_text,
            re.IGNORECASE,
        )
        vistos = set()
        for m in padrao_v_texto:
            vid = m.group(1)
            if vid not in vistos:
                vistos.add(vid)
                dados["vertices"].append(
                    {"id": vid, "E": float(m.group(2)), "N": float(m.group(3)), "alt": ""}
                )

    resumo_linhas = [
        f"Imóvel: {dados['imovel']}",
        f"Município: {dados['municipio']} - Comarca: {dados['comarca']}",
        f"Área Apurada: {dados['area_apurada']} m² | Perímetro: {dados['perimetro']} m",
        "",
        "Confrontações e Medidas:",
    ]
    for seg in dados["segmentos"]:
        conf_curto = seg["confrontante"].split(" - ")[0].strip()
        if conf_curto == "???":
            conf_curto = "Confrontante não identificado"
        resumo_linhas.append(
            f"• {seg['de']}->{seg['para']}: {seg['distancia']:.2f} m ({conf_curto})"
        )
    dados["texto_resumo"] = "\n".join(resumo_linhas)
    return dados


# ==============================================================================
# 2. GEOMETRIA, RÓTULOS, ESCALA E SATÉLITE
# ==============================================================================
def formatar_rotulo_confrontante(confrontante_raw, comp_segmento_mm):
    conf_limpo = confrontante_raw.split(" - ")[0].strip()
    if conf_limpo == "???":
        conf_limpo = "CONFRONTANTE NÃO IDENTIFICADO"
    if comp_segmento_mm < 14:
        largura_chars, fontsize = 14, 4.6
    elif comp_segmento_mm < 24:
        largura_chars, fontsize = 18, 5.0
    else:
        largura_chars, fontsize = 24, 5.4
    nome_quebrado = textwrap.fill(conf_limpo, width=largura_chars, break_long_words=True)
    inscr_match = re.search(r"INSCRIÇÃO MUNICIPAL\s*([\d.\-]+)", confrontante_raw)
    if inscr_match:
        return f"{nome_quebrado}\nINSC: {inscr_match.group(1)}", fontsize
    return nome_quebrado, fontsize


def calcular_transformacao_desenho(vertices, box_x, box_y, box_w, box_h, margem_pct=0.28):
    es = [v["E"] for v in vertices]
    ns = [v["N"] for v in vertices]
    min_e, max_e = min(es), max(es)
    min_n, max_n = min(ns), max(ns)
    dx = max(max_e - min_e, 1.0)
    dy = max(max_n - min_n, 1.0)
    usable_w = box_w * (1.0 - 2 * margem_pct)
    usable_h = box_h * (1.0 - 2 * margem_pct)
    scale = min(usable_w / dx, usable_h / dy)
    cx_real = (min_e + max_e) / 2.0
    cy_real = (min_n + max_n) / 2.0
    cx_paper = box_x + box_w / 2.0
    cy_paper = box_y + box_h / 2.0

    def to_paper(e, n):
        px = cx_paper + (e - cx_real) * scale
        py = cy_paper + (n - cy_real) * scale
        return px, py

    escala_num = int(round((1000.0 / scale) / 25.0) * 25)
    if escala_num < 50:
        escala_num = 50
    return to_paper, scale, f"1:{escala_num}"


def orientacao_poligono(pts):
    area = 0.0
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        area += pts[i][0] * pts[j][1]
        area -= pts[j][0] * pts[i][1]
    return area


def _latlon_to_tile(lat, lon, zoom):
    lat_rad = math.radians(lat)
    n = 2.0 ** zoom
    xtile = (lon + 180.0) / 360.0 * n
    ytile = (1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n
    return xtile, ytile


def _tile_to_latlon(xtile, ytile, zoom):
    n = 2.0 ** zoom
    lon = xtile / n * 360.0 - 180.0
    lat_rad = math.atan(math.sinh(math.pi * (1.0 - 2.0 * ytile / n)))
    lat = math.degrees(lat_rad)
    return lat, lon


def baixar_mosaico_satelite(vertices, zoom=ZOOM_SATELITE, raio_tiles=1):
    if not vertices or _TO_LATLON is None:
        return None, None
    es = [v["E"] for v in vertices]
    ns = [v["N"] for v in vertices]
    cx_e = sum(es) / len(es)
    cy_n = sum(ns) / len(ns)
    lon_c, lat_c = _TO_LATLON.transform(cx_e, cy_n)
    x_f, y_f = _latlon_to_tile(lat_c, lon_c, zoom)
    x_center, y_center = int(math.floor(x_f)), int(math.floor(y_f))
    xs = range(x_center - raio_tiles, x_center + raio_tiles + 1)
    ys = range(y_center - raio_tiles, y_center + raio_tiles + 1)
    tile_px = 256
    mosaico = Image.new("RGB", (len(xs) * tile_px, len(ys) * tile_px))
    headers = {"User-Agent": "Mozilla/5.0 (TopografiaPlantaGenerator/1.0)"}
    algum_ok = False
    for iy, ty in enumerate(ys):
        for ix, tx in enumerate(xs):
            url = ESRI_SAT_URL.format(z=zoom, y=ty, x=tx)
            try:
                resp = requests.get(url, headers=headers, timeout=8)
                if resp.status_code == 200:
                    tile_img = Image.open(io.BytesIO(resp.content)).convert("RGB")
                    mosaico.paste(tile_img, (ix * tile_px, iy * tile_px))
                    algum_ok = True
            except Exception:
                pass
    if not algum_ok:
        return None, None
    lat_max, lon_min = _tile_to_latlon(min(xs), min(ys), zoom)
    lat_min, lon_max = _tile_to_latlon(max(xs) + 1, max(ys) + 1, zoom)
    return mosaico, (lon_min, lat_min, lon_max, lat_max)


def desenhar_localizacao_satelite(ax, vertices, croqui_x, croqui_y, croqui_w, croqui_h, zoom=ZOOM_SATELITE):
    mosaico, bbox = baixar_mosaico_satelite(vertices, zoom=zoom, raio_tiles=1)
    if mosaico is None or bbox is None or _TO_LATLON is None:
        return False
    lon_min, lat_min, lon_max, lat_max = bbox
    pts_ll = [_TO_LATLON.transform(v["E"], v["N"]) for v in vertices]
    lons = [p[0] for p in pts_ll]
    lats = [p[1] for p in pts_ll]
    pad_lon = max((max(lons) - min(lons)) * 2.5, 0.0012)
    pad_lat = max((max(lats) - min(lats)) * 2.5, 0.0012)
    v_lon0 = max(lon_min, (min(lons) + max(lons)) / 2 - pad_lon)
    v_lon1 = min(lon_max, (min(lons) + max(lons)) / 2 + pad_lon)
    v_lat0 = max(lat_min, (min(lats) + max(lats)) / 2 - pad_lat)
    v_lat1 = min(lat_max, (min(lats) + max(lats)) / 2 + pad_lat)
    w_img, h_img = mosaico.size
    px0 = int(((v_lon0 - lon_min) / (lon_max - lon_min)) * w_img)
    px1 = int(((v_lon1 - lon_min) / (lon_max - lon_min)) * w_img)
    py0 = int(((lat_max - v_lat1) / (lat_max - lat_min)) * h_img)
    py1 = int(((lat_max - v_lat0) / (lat_max - lat_min)) * h_img)
    crop = mosaico.crop((max(0, px0), max(0, py0), min(w_img, px1), min(h_img, py1)))
    ax.imshow(crop, extent=[croqui_x, croqui_x + croqui_w, croqui_y, croqui_y + croqui_h],
              aspect="auto", zorder=2)
    pts_box = []
    for lon, lat in pts_ll:
        bx = croqui_x + ((lon - v_lon0) / (v_lon1 - v_lon0)) * croqui_w
        by = croqui_y + ((lat - v_lat0) / (v_lat1 - v_lat0)) * croqui_h
        pts_box.append((bx, by))
    poly = patches.Polygon(pts_box, closed=True, facecolor="#FF4D4D", alpha=0.35,
                           edgecolor="#FFFF00", linewidth=1.4, zorder=4)
    ax.add_patch(poly)
    return True


def desenhar_localizacao_esquematico(ax, vertices, segmentos, croqui_x, croqui_y, croqui_w, croqui_h):
    pts_real = [(v["E"], v["N"]) for v in vertices]
    cx_r = sum(p[0] for p in pts_real) / len(pts_real)
    cy_r = sum(p[1] for p in pts_real) / len(pts_real)
    ruas = []
    for i, seg in enumerate(segmentos):
        conf = seg["confrontante"].upper()
        if any(k in conf for k in ["RUA", "AVENIDA", "AV.", "TRAVESSA", "ESTRADA", "VIA"]):
            ruas.append((pts_real[i], pts_real[(i + 1) % len(pts_real)],
                         seg["confrontante"].split(" - ")[0].strip()))
    to_loc, _, _ = calcular_transformacao_desenho(vertices, croqui_x, croqui_y, croqui_w, croqui_h, margem_pct=0.35)
    pts_loc = [to_loc(p[0], p[1]) for p in pts_real]
    xs_l = [p[0] for p in pts_loc]
    ys_l = [p[1] for p in pts_loc]
    ax.add_patch(patches.Rectangle((min(xs_l) - 8, min(ys_l) - 6),
                                   (max(xs_l) - min(xs_l)) + 16, (max(ys_l) - min(ys_l)) + 12,
                                   linewidth=0.6, edgecolor="#888888", facecolor="#EFEFEF", zorder=2))
    ax.add_patch(patches.Polygon(pts_loc, closed=True, facecolor="#FADBD8",
                                 edgecolor="#C0392B", linewidth=1.3, zorder=4))
    c_loc = to_loc(cx_r, cy_r)
    for p1_r, p2_r, nome_rua in ruas:
        p1_l = to_loc(p1_r[0], p1_r[1])
        p2_l = to_loc(p2_r[0], p2_r[1])
        vx, vy = p2_l[0] - p1_l[0], p2_l[1] - p1_l[1]
        comp = math.hypot(vx, vy) or 1.0
        nx, ny = -vy / comp, vx / comp
        mx, my = (p1_l[0] + p2_l[0]) / 2, (p1_l[1] + p2_l[1]) / 2
        if (mx - c_loc[0]) * nx + (my - c_loc[1]) * ny < 0:
            nx, ny = -nx, -ny
        ax.plot([p1_l[0] + nx * 4 - vx * 0.6, p2_l[0] + nx * 4 + vx * 0.6],
                [p1_l[1] + ny * 4 - vy * 0.6, p2_l[1] + ny * 4 + vy * 0.6],
                color="#CCCCCC", lw=6, zorder=2)
        ang_rua = math.degrees(math.atan2(vy, vx))
        if ang_rua > 90 or ang_rua < -90:
            ang_rua += 180
        ax.text(mx + nx * 4, my + ny * 4, nome_rua, fontsize=4.8, fontweight="bold",
                color="#333333", ha="center", va="center", rotation=ang_rua, zorder=5)


# ==============================================================================
# FOLHAS COMPLEMENTARES - ANUÊNCIAS
# ==============================================================================
def dados_anuencia_segmento(seg):
    bruto = re.sub(r"\s+", " ", str(seg.get("confrontante", ""))).strip()
    partes = [p.strip() for p in bruto.split(" - ") if p.strip()]
    nome = partes[0] if partes else ""
    desconhecido = (not nome or nome == "???" or
                    "NÃO IDENTIFICADO" in nome.upper() or "NAO IDENTIFICADO" in nome.upper())
    if desconhecido:
        nome_exibicao = nome if ("N°" in nome.upper() or "Nº" in nome.upper()) else "CONFRONTANTE NÃO IDENTIFICADO"
    else:
        nome_exibicao = nome
    cpf_match = re.search(r"\b(?:CPF/CNPJ|CPF|CNPJ)\s*:?\s*([0-9./-]+|\?+)", bruto, re.I)
    cpf_cnpj = cpf_match.group(1) if cpf_match else ""
    if cpf_cnpj and "?" in cpf_cnpj:
        cpf_cnpj = ""
    inscr_match = re.search(r"INSCRIÇÃO MUNICIPAL\s*:?\s*([A-Z0-9./-]+)", bruto, re.I)
    inscricao = inscr_match.group(1) if inscr_match else ""
    municipio_match = re.search(r"MUNICÍPIO\s+DE\s+(.+?)(?:\s+-\s+CNPJ|$)", bruto, re.I)
    municipio = municipio_match.group(1).strip() if municipio_match else ""
    via_publica = bool(re.search(r"\b(RUA|AVENIDA|AV\.|TRAVESSA|ESTRADA|RODOVIA|PRAÇA)\b", nome, re.I))
    if via_publica and municipio:
        nome_exibicao = f"{nome_exibicao} - MUNICÍPIO DE {municipio}"
    identificacao = nome_exibicao
    if inscricao:
        identificacao += f" | INSC. MUNICIPAL: {inscricao}"
    if cpf_cnpj:
        identificacao += f" | CPF/CNPJ INDICADO: {cpf_cnpj}"
    return {
        "nome": nome_exibicao, "bruto": bruto, "cpf_cnpj": cpf_cnpj,
        "inscricao": inscricao, "municipio": municipio, "via_publica": via_publica,
        "identificacao": identificacao, "desconhecido": desconhecido,
    }


def gerar_pdf_anuencias(dados, pdf):
    segmentos = dados.get("segmentos", [])
    por_folha = 4
    grupos = [segmentos[i:i + por_folha] for i in range(0, len(segmentos), por_folha)]
    if not grupos:
        grupos = [[]]
    total_folhas = len(grupos)
    for pagina, grupo in enumerate(grupos, start=1):
        fig = plt.figure(figsize=(16.535, 11.693), dpi=300)
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, 420)
        ax.set_ylim(0, 297)
        ax.axis("off")
        ax.add_patch(patches.Rectangle((15, 7), 398, 283, fill=False, linewidth=1.2, edgecolor="#222222"))
        ax.add_patch(patches.Rectangle((15, 258), 398, 32, facecolor="#1F2421", edgecolor="#222222", linewidth=0.8))
        ax.text(214, 278, "ANUÊNCIAS DOS CONFRONTANTES", color="#D9822B", fontsize=13,
                fontweight="bold", ha="center", va="center")
        ax.text(214, 267.5, dados.get("imovel", ""), color="white", fontsize=8.0,
                fontweight="bold", ha="center", va="center")
        ax.text(20, 250.5,
                f"{dados.get('municipio', '')} | COMARCA: {dados.get('comarca', '')} | "
                f"ÁREA APURADA: {dados.get('area_apurada', '')} m²",
                fontsize=7.0, color="#333333", va="center")
        ax.text(400, 250.5, f"FOLHA DE ANUÊNCIAS {pagina:02d}/{total_folhas:02d}",
                fontsize=6.5, fontweight="bold", ha="right", va="center")
        ax.plot([20, 408], [246.5, 246.5], color="#777777", linewidth=0.6)
        if not grupo:
            ax.text(214, 180, "NÃO HÁ SEGMENTOS DE CONFRONTAÇÃO IDENTIFICADOS NO MEMORIAL.",
                    fontsize=9, fontweight="bold", ha="center", va="center")
        else:
            card_x, card_w, card_h, gap = 20, 388, 54.5, 3.0
            top = 243.5
            for idx, seg in enumerate(grupo):
                numero = (pagina - 1) * por_folha + idx + 1
                y = top - card_h - idx * (card_h + gap)
                info = dados_anuencia_segmento(seg)
                ax.add_patch(patches.Rectangle((card_x, y), card_w, card_h,
                                               fill=False, linewidth=0.8, edgecolor="#333333"))
                ax.add_patch(patches.Rectangle((card_x, y + card_h - 8.5), card_w, 8.5,
                                               facecolor="#F0F1F0", edgecolor="#333333", linewidth=0.5))
                titulo = f"ANUÊNCIA Nº {numero:02d} - {info['nome']}"
                ax.text(card_x + 4, y + card_h - 4.25, titulo[:115], fontsize=6.6,
                        fontweight="bold", va="center", color="#1F2421")
                inscr = f" | INSC. MUNICIPAL: {info['inscricao']}" if info["inscricao"] else ""
                ax.text(card_x + 4, y + card_h - 12.5,
                        f"DIVISA: {seg.get('de', '')} - {seg.get('para', '')} | "
                        f"EXTENSÃO: {seg.get('distancia', 0):.2f} m | AZIMUTE: {seg.get('azimute', '')}{inscr}",
                        fontsize=5.7, va="center", color="#333333")
                declaracao = ("DECLARAÇÃO: Declaro, na qualidade de confrontante, que anuo com a representação "
                              "da divisa acima identificada na planta e no memorial descritivo apresentados.")
                linhas = textwrap.wrap(declaracao, width=130)
                for linha_i, linha in enumerate(linhas[:2]):
                    ax.text(card_x + 4, y + card_h - 19 - linha_i * 4.0, linha,
                            fontsize=5.8, va="center", color="#222222")
                ax.text(card_x + 4, y + 22, "NOME LEGÍVEL / RAZÃO SOCIAL:", fontsize=5.5, fontweight="bold", va="center")
                ax.plot([card_x + 63, card_x + 250], [y + 21.5, y + 21.5], color="#555555", linewidth=0.45)
                ax.text(card_x + 255, y + 22, "CPF/CNPJ:", fontsize=5.5, fontweight="bold", va="center")
                ax.plot([card_x + 283, card_x + card_w - 4], [y + 21.5, y + 21.5], color="#555555", linewidth=0.45)
                ax.text(card_x + 4, y + 14.5, "RG / ÓRGÃO EXPEDIDOR:", fontsize=5.5, fontweight="bold", va="center")
                ax.plot([card_x + 54, card_x + 180], [y + 14, y + 14], color="#555555", linewidth=0.45)
                ax.text(card_x + 185, y + 14.5, "QUALIDADE / REPRESENTAÇÃO:", fontsize=5.5, fontweight="bold", va="center")
                ax.plot([card_x + 247, card_x + card_w - 4], [y + 14, y + 14], color="#555555", linewidth=0.45)
                ax.plot([card_x + 4, card_x + 286], [y + 6.5, y + 6.5], color="#333333", linewidth=0.55)
                ax.text(card_x + 145, y + 2.6, "ASSINATURA DO CONFRONTANTE / REPRESENTANTE LEGAL",
                        fontsize=5.0, ha="center", va="center")
                ax.text(card_x + 295, y + 8.0, "DATA:", fontsize=5.5, fontweight="bold", va="center")
                ax.plot([card_x + 315, card_x + card_w - 4], [y + 7.5, y + 7.5], color="#555555", linewidth=0.45)
        ax.text(20, 11.5,
                "A assinatura refere-se exclusivamente ao trecho de divisa indicado nesta ficha. "
                "A qualificação e a forma de apresentação devem observar a orientação do Registro de Imóveis competente.",
                fontsize=5.4, color="#444444", va="center")
        ax.text(400, 11.5, f"RESP. TÉCNICO: {dados.get('rt_nome', '')} | CREA-MG: {dados.get('rt_crea', '')}",
                fontsize=5.2, ha="right", color="#444444", va="center")
        pdf.savefig(fig)
        plt.close(fig)


# ==============================================================================
# 3. GERADOR DE PDF (PRANCHA A3)
# ==============================================================================
def gerar_pdf(dados, output_pdf):
    fig_w, fig_h = 16.535, 11.693
    fig = plt.figure(figsize=(fig_w, fig_h), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 420)
    ax.set_ylim(0, 297)
    ax.axis("off")
    COR_BORDA = "#222222"
    COR_CABECALHO_ESCURO = "#1F2421"
    COR_DESTAQUE = "#D9822B"
    COR_LOTE_FILL = "#DCE6D5"
    COR_CINZA_CLARO = "#F4F5F4"
    X0, Y0 = 15, 7
    W, H = 420 - 15 - 7, 297 - 14

    def retangulo(x, y, w, h, lw=0.8, ec=COR_BORDA, fc="none", zorder=1):
        r = patches.Rectangle((x, y), w, h, linewidth=lw, edgecolor=ec, facecolor=fc, zorder=zorder)
        ax.add_patch(r)

    retangulo(X0, Y0, W, H, lw=1.5)
    Y_CARIMBO = Y0 + 36
    X_COL_ESQ = X0 + 78
    X_COL_DIR = X0 + W - 92
    W_CENTRO = X_COL_DIR - X_COL_ESQ
    ax.plot([X0, X0 + W], [Y_CARIMBO, Y_CARIMBO], color=COR_BORDA, lw=1.2)
    ax.plot([X_COL_ESQ, X_COL_ESQ], [Y_CARIMBO, Y0 + H], color=COR_BORDA, lw=1.0)
    ax.plot([X_COL_DIR, X_COL_DIR], [Y_CARIMBO, Y0 + H], color=COR_BORDA, lw=1.0)

    H_LOGO = 46
    Y_LOGO = Y0 + H - H_LOGO
    retangulo(X0, Y_LOGO, 78, H_LOGO, lw=1.0, fc=COR_CABECALHO_ESCURO)
    ax.text(X0 + 39, Y_LOGO + 33, "TOPOGRAFIA & ENGENHARIA", color=COR_DESTAQUE,
            fontsize=10.5, fontweight="bold", ha="center", va="center")
    ax.text(X0 + 39, Y_LOGO + 25, "Levantamento Planimétrico Cadastral", color="white",
            fontsize=7.5, ha="center", va="center")
    ax.plot([X0 + 8, X0 + 70], [Y_LOGO + 19, Y_LOGO + 19], color="#555555", lw=0.6)
    ax.text(X0 + 6, Y_LOGO + 13, f"RT: {dados['rt_nome']}", color="white", fontsize=6.8, fontweight="bold")
    ax.text(X0 + 6, Y_LOGO + 8, f"{dados['rt_qualif']} | CREA-MG: {dados['rt_crea']}",
            color="#DDDDDD", fontsize=6.3)
    ax.text(X0 + 6, Y_LOGO + 3, f"Município: {dados['municipio']}", color="#DDDDDD", fontsize=6.3)

    H_LOC = 82
    Y_LOC = Y_LOGO - H_LOC
    retangulo(X0, Y_LOC, 78, H_LOC, lw=0.8)
    retangulo(X0, Y_LOC + H_LOC - 7, 78, 7, lw=0.8, fc=COR_CINZA_CLARO)
    ax.text(X0 + 39, Y_LOC + H_LOC - 3.5, "LOCALIZAÇÃO", fontsize=7.5, fontweight="bold",
            ha="center", va="center")
    croqui_x, croqui_y, croqui_w, croqui_h = X0 + 4, Y_LOC + 16, 70, 56
    retangulo(croqui_x, croqui_y, croqui_w, croqui_h, lw=0.5, ec="#AAAAAA", fc="#FAFAFA")
    ok_sat = desenhar_localizacao_satelite(ax, dados["vertices"], croqui_x, croqui_y, croqui_w, croqui_h)
    if not ok_sat:
        desenhar_localizacao_esquematico(ax, dados["vertices"], dados["segmentos"],
                                         croqui_x, croqui_y, croqui_w, croqui_h)
    retangulo(croqui_x, croqui_y, croqui_w, croqui_h, lw=0.6, ec=COR_BORDA, fc="none", zorder=6)
    fonte_loc = "SATÉLITE (ESRI / SIRGAS2000)" if ok_sat else "CROQUI ESQUEMÁTICO"
    ax.text(X0 + 3, Y_LOC + 11, f"IMÓVEL: {dados['imovel'][:38]}", fontsize=5.8, fontweight="bold")
    ax.text(X0 + 3, Y_LOC + 6.5, f"MUNICÍPIO: {dados['municipio']}", fontsize=5.8)
    ax.text(X0 + 3, Y_LOC + 2, f"FONTE: {fonte_loc}", fontsize=5.5)

    H_LEG = 52
    Y_LEG = Y_LOC - H_LEG
    retangulo(X0, Y_LEG, 78, H_LEG, lw=0.8)
    retangulo(X0, Y_LEG + H_LEG - 7, 78, 7, lw=0.8, fc=COR_CINZA_CLARO)
    ax.text(X0 + 39, Y_LEG + H_LEG - 3.5, "LEGENDA", fontsize=7.5, fontweight="bold",
            ha="center", va="center")
    ax.scatter([X0 + 8], [Y_LEG + 37], s=28, facecolor="white", edgecolor="black", linewidth=1.1, zorder=5)
    ax.text(X0 + 14, Y_LEG + 37, "Vértice de divisa levantado (M-XXX)", fontsize=6.2, va="center")
    retangulo(X0 + 5, Y_LEG + 26, 6, 4.5, lw=0.8, ec="black", fc=COR_LOTE_FILL)
    ax.text(X0 + 14, Y_LEG + 28.2, f"Área levantada ({dados['area_apurada']} m²)", fontsize=6.2, va="center")
    ax.plot([X0 + 5, X0 + 11], [Y_LEG + 19.5, Y_LEG + 19.5], color="black", lw=1.5)
    ax.text(X0 + 14, Y_LEG + 19.5, "Perímetro do imóvel objeto", fontsize=6.2, va="center")
    ax.plot([X0 + 5, X0 + 11], [Y_LEG + 11, Y_LEG + 11], color="#777777", lw=0.8, ls="--")
    ax.text(X0 + 14, Y_LEG + 11, "Limites de imóveis confrontantes", fontsize=6.2, va="center")

    Y_NOTAS = Y_CARIMBO
    H_NOTAS = Y_LEG - Y_CARIMBO
    retangulo(X0, Y_NOTAS, 78, H_NOTAS, lw=0.8)
    retangulo(X0, Y_NOTAS + H_NOTAS - 7, 78, 7, lw=0.8, fc=COR_CINZA_CLARO)
    ax.text(X0 + 39, Y_NOTAS + H_NOTAS - 3.5, "NOTAS TÉCNICAS", fontsize=7.5, fontweight="bold",
            ha="center", va="center")
    notas = [
        "1. Medidas e confrontações conforme levantamento",
        "   topográfico e memorial descritivo.",
        f"2. Sistema Geodésico: {dados['sistema']}.",
        "3. Coordenadas planas em metros (UTM).",
        "4. Todas as distâncias estão expressas em metros.",
        "5. Verificar escala gráfica e numérica no carimbo.",
    ]
    for idx, linha_n in enumerate(notas):
        ax.text(X0 + 3, Y_NOTAS + H_NOTAS - 12 - idx * 6.5, linha_n, fontsize=5.8, va="top")

    W_DIR = 92
    H_QAREA = 44
    Y_QAREA = Y0 + H - H_QAREA
    retangulo(X_COL_DIR, Y_QAREA, W_DIR, H_QAREA, lw=0.8)
    retangulo(X_COL_DIR, Y_QAREA + H_QAREA - 7, W_DIR, 7, lw=0.8, fc=COR_CINZA_CLARO)
    ax.text(X_COL_DIR + W_DIR / 2, Y_QAREA + H_QAREA - 3.5, "QUADRO DE ÁREAS",
            fontsize=7.5, fontweight="bold", ha="center", va="center")
    cols_qa = [X_COL_DIR, X_COL_DIR + 54, X_COL_DIR + 76, X_COL_DIR + W_DIR]
    rows_qa = [Y_QAREA + H_QAREA - 7 - i * 7.4 for i in range(6)]
    for y_r in rows_qa:
        ax.plot([X_COL_DIR, X_COL_DIR + W_DIR], [y_r, y_r], color=COR_BORDA, lw=0.5)
    for x_c in cols_qa[1:-1]:
        ax.plot([x_c, x_c], [rows_qa[-1], rows_qa[0]], color=COR_BORDA, lw=0.5)
    for j, h_txt in enumerate(["DESCRIÇÃO", "ÁREA (m²)", "%"]):
        xm = (cols_qa[j] + cols_qa[j + 1]) / 2
        ax.text(xm, rows_qa[0] - 3.7, h_txt, fontsize=6.0, fontweight="bold", ha="center", va="center")
    linhas_qa = [
        ("ÁREA CONSTANTE REGISTRO", dados["area_registro"] or "-", "-"),
        ("ÁREA APURADA LEVANTAMENTO", dados["area_apurada"], "100,00"),
        ("PERÍMETRO APURADO (m)", dados["perimetro"], "-"),
        ("ÁREA TOTAL OBJETO", dados["area_apurada"], "100,00"),
    ]
    for i, (desc, val, pct) in enumerate(linhas_qa):
        ym = rows_qa[i + 1] - 3.7
        fontw = "bold" if i == 3 else "normal"
        ax.text(cols_qa[0] + 2, ym, desc, fontsize=5.6, fontweight=fontw, va="center")
        ax.text((cols_qa[1] + cols_qa[2]) / 2, ym, val, fontsize=5.8, fontweight=fontw,
                ha="center", va="center")
        ax.text((cols_qa[2] + cols_qa[3]) / 2, ym, pct, fontsize=5.8, fontweight=fontw,
                ha="center", va="center")

    n_verts = len(dados["vertices"])
    row_h_coord = min(6.2, 82.0 / max(n_verts + 1, 5))
    H_QCOORD = 8 + (n_verts + 1) * row_h_coord + 2
    Y_QCOORD = Y_QAREA - H_QCOORD
    retangulo(X_COL_DIR, Y_QCOORD, W_DIR, H_QCOORD, lw=0.8)
    retangulo(X_COL_DIR, Y_QCOORD + H_QCOORD - 7, W_DIR, 7, lw=0.8, fc=COR_CINZA_CLARO)
    ax.text(X_COL_DIR + W_DIR / 2, Y_QCOORD + H_QCOORD - 3.5,
            f"QUADRO DE COORDENADAS ({dados['sistema'][:11]})",
            fontsize=7.0, fontweight="bold", ha="center", va="center")
    cols_qc = [X_COL_DIR, X_COL_DIR + 18, X_COL_DIR + 46, X_COL_DIR + 72, X_COL_DIR + W_DIR]
    y_top_qc = Y_QCOORD + H_QCOORD - 7
    for j, h_txt in enumerate(["VÉRTICE", "NORTE (m)", "ESTE (m)", "TIPO"]):
        xm = (cols_qc[j] + cols_qc[j + 1]) / 2
        ax.text(xm, y_top_qc - row_h_coord / 2, h_txt, fontsize=5.8, fontweight="bold",
                ha="center", va="center")
    ax.plot([X_COL_DIR, X_COL_DIR + W_DIR], [y_top_qc - row_h_coord, y_top_qc - row_h_coord],
            color=COR_BORDA, lw=0.6)
    for idx, v in enumerate(dados["vertices"]):
        y_line = y_top_qc - (idx + 1) * row_h_coord
        ym = y_line - row_h_coord / 2
        ax.plot([X_COL_DIR, X_COL_DIR + W_DIR], [y_line - row_h_coord, y_line - row_h_coord],
                color="#CCCCCC", lw=0.4)
        ax.text((cols_qc[0] + cols_qc[1]) / 2, ym, v["id"], fontsize=5.7, fontweight="bold",
                ha="center", va="center")
        ax.text((cols_qc[1] + cols_qc[2]) / 2, ym, f"{v['N']:.3f}", fontsize=5.7,
                ha="center", va="center")
        ax.text((cols_qc[2] + cols_qc[3]) / 2, ym, f"{v['E']:.3f}", fontsize=5.7,
                ha="center", va="center")
        ax.text((cols_qc[3] + cols_qc[4]) / 2, ym, "Vértice", fontsize=5.5, ha="center", va="center")
    for x_c in cols_qc[1:-1]:
        ax.plot([x_c, x_c], [y_top_qc - (n_verts + 1) * row_h_coord, y_top_qc],
                color=COR_BORDA, lw=0.5)

    Y_MEM = Y_CARIMBO
    H_MEM = Y_QCOORD - Y_CARIMBO
    retangulo(X_COL_DIR, Y_MEM, W_DIR, H_MEM, lw=0.8)
    retangulo(X_COL_DIR, Y_MEM + H_MEM - 7, W_DIR, 7, lw=0.8, fc=COR_CINZA_CLARO)
    ax.text(X_COL_DIR + W_DIR / 2, Y_MEM + H_MEM - 3.5, "SÍNTESE DO MEMORIAL DESCRITIVO",
            fontsize=7.2, fontweight="bold", ha="center", va="center")
    y_txt = Y_MEM + H_MEM - 10
    for paragrafo in dados["texto_resumo"].splitlines():
        if not paragrafo.strip():
            y_txt -= 2.5
            continue
        for lw_str in textwrap.wrap(paragrafo, width=48):
            if y_txt > Y_MEM + 3:
                ax.text(X_COL_DIR + 2.5, y_txt, lw_str, fontsize=5.3, va="top", color="#222222")
                y_txt -= 3.6

    Y_TITULO = Y0 + H - 24
    ax.text(X_COL_ESQ + W_CENTRO / 2 + 8, Y0 + H - 8, dados["titulo"], fontsize=14,
            fontweight="bold", ha="center", va="center", color="#111111")
    ax.text(X_COL_ESQ + W_CENTRO / 2 + 8, Y0 + H - 15, dados["imovel"], fontsize=9.5,
            fontweight="bold", ha="center", va="center", color="#333333")
    ax.text(X_COL_ESQ + W_CENTRO / 2 + 8, Y0 + H - 20.5,
            f"MUNICÍPIO DE {dados['municipio']} - COMARCA DE {dados['comarca']}",
            fontsize=8.0, ha="center", va="center", color="#444444")
    nx_c, ny_c = X_COL_ESQ + 14, Y0 + H - 14
    ax.annotate("", xy=(nx_c, ny_c + 9), xytext=(nx_c, ny_c - 7),
                arrowprops=dict(arrowstyle="-|>", lw=1.5, color="black"))
    ax.plot([nx_c - 6, nx_c + 6], [ny_c, ny_c], color="black", lw=0.8)
    ax.plot([nx_c - 4, nx_c + 4], [ny_c - 4, ny_c + 4], color="black", lw=0.5)
    ax.plot([nx_c - 4, nx_c + 4], [ny_c + 4, ny_c - 4], color="black", lw=0.5)
    ax.add_patch(patches.Circle((nx_c, ny_c), 3.2, facecolor="white", edgecolor="black", lw=0.8, zorder=4))
    ax.text(nx_c, ny_c + 11, "N", fontsize=9, fontweight="bold", ha="center", va="center")

    DRAW_X = X_COL_ESQ + 6
    DRAW_Y = Y_CARIMBO + 6
    DRAW_W = W_CENTRO - 12
    DRAW_H = (Y_TITULO - 4) - DRAW_Y
    to_paper, _, escala_str = calcular_transformacao_desenho(
        dados["vertices"], DRAW_X, DRAW_Y, DRAW_W, DRAW_H, margem_pct=0.28)
    pts_paper = [to_paper(v["E"], v["N"]) for v in dados["vertices"]]
    orient = orientacao_poligono(pts_paper)
    ax.add_patch(patches.Polygon(pts_paper, closed=True, facecolor=COR_LOTE_FILL,
                                 edgecolor="#111111", linewidth=1.6, zorder=3))
    cx_p = sum(p[0] for p in pts_paper) / len(pts_paper)
    cy_p = sum(p[1] for p in pts_paper) / len(pts_paper)
    lote_curto = dados["imovel"].split(",")[0].strip()
    ax.text(cx_p, cy_p + 3.5, lote_curto, fontsize=10, fontweight="bold",
            ha="center", va="center", zorder=6)
    ax.text(cx_p, cy_p - 3.5, f"{dados['area_apurada']} m²", fontsize=11, fontweight="bold",
            ha="center", va="center", zorder=6)
    n_pts = len(pts_paper)
    for i in range(n_pts):
        p_curr = pts_paper[i]
        p_next = pts_paper[(i + 1) % n_pts]
        vx, vy = p_next[0] - p_curr[0], p_next[1] - p_curr[1]
        comp = math.hypot(vx, vy) or 1.0
        ux, uy = vx / comp, vy / comp
        nx, ny = (-uy, ux) if orient < 0 else (uy, -ux)
        ax.plot([p_curr[0], p_curr[0] + nx * 8], [p_curr[1], p_curr[1] + ny * 8],
                color="#777777", lw=0.6, ls="--", zorder=2)
        mx, my = (p_curr[0] + p_next[0]) / 2.0, (p_curr[1] + p_next[1]) / 2.0
        ang = math.degrees(math.atan2(vy, vx))
        if ang > 90 or ang < -90:
            ang += 180
        if i < len(dados["segmentos"]):
            seg_info = dados["segmentos"][i]
            ax.text(mx + nx * 2.8, my + ny * 2.8, f"{seg_info['distancia']:.2f} m",
                    fontsize=6.5, fontweight="bold", ha="center", va="center",
                    rotation=ang, color="#111111", zorder=7)
            label_conf, fs_conf = formatar_rotulo_confrontante(seg_info["confrontante"], comp)
            offset_conf = 10.5 if comp < 16 else 9.2
            ax.text(mx + nx * offset_conf, my + ny * offset_conf, label_conf,
                    fontsize=fs_conf, fontweight="bold", ha="center", va="center",
                    rotation=ang, linespacing=1.15, color="#222222", zorder=8,
                    bbox=dict(boxstyle="round,pad=0.22", facecolor="white",
                              edgecolor="#CCCCCC", lw=0.35, alpha=0.88))
    for i, v in enumerate(dados["vertices"]):
        px, py = pts_paper[i]
        ax.scatter([px], [py], s=36, facecolor="white", edgecolor="black", linewidth=1.2, zorder=9)
        dx_c, dy_c = px - cx_p, py - cy_p
        dist_c = math.hypot(dx_c, dy_c) or 1.0
        rx, ry = dx_c / dist_c, dy_c / dist_c
        lbl_x = px + rx * 7.5
        lbl_y = py + ry * 7.5
        ha_align = "left" if rx >= 0 else "right"
        ax.text(lbl_x, lbl_y + 1.8, v["id"], fontsize=7.5, fontweight="bold",
                ha=ha_align, va="bottom", zorder=10)
        ax.text(lbl_x, lbl_y + 1.2, f"N: {v['N']:.3f}\nE: {v['E']:.3f}", fontsize=5.0,
                ha=ha_align, va="top", color="#222222", zorder=10,
                bbox=dict(boxstyle="square,pad=0.1", facecolor="white",
                          edgecolor="#CCCCCC", lw=0.4, alpha=0.90))

    c_splits = [X0, X0 + 82, X0 + 164, X0 + 256, X0 + 348, X0 + W]
    for xc in c_splits[1:-1]:
        ax.plot([xc, xc], [Y0, Y_CARIMBO], color=COR_BORDA, lw=1.0)
    ax.text(c_splits[0] + 41, Y_CARIMBO - 4, "PROPRIETÁRIO(A)", fontsize=6.8, fontweight="bold", ha="center")
    ax.plot([c_splits[0] + 10, c_splits[1] - 10], [Y0 + 13, Y0 + 13], color="black", lw=0.6)
    ax.text(c_splits[0] + 41, Y0 + 9.5, dados["proprietario"], fontsize=6.5, fontweight="bold", ha="center")
    ax.text(c_splits[0] + 41, Y0 + 5.0, f"CPF/CNPJ: {dados['cpf_cnpj']}", fontsize=6.0, ha="center")
    ax.text(c_splits[1] + 41, Y_CARIMBO - 4, "RESPONSÁVEL TÉCNICO", fontsize=6.8, fontweight="bold", ha="center")
    ax.plot([c_splits[1] + 10, c_splits[2] - 10], [Y0 + 13, Y0 + 13], color="black", lw=0.6)
    ax.text(c_splits[1] + 41, Y0 + 9.5, dados["rt_nome"], fontsize=6.5, fontweight="bold", ha="center")
    ax.text(c_splits[1] + 41, Y0 + 5.0, f"{dados['rt_qualif']} - CREA-MG: {dados['rt_crea']}",
            fontsize=5.8, ha="center")
    ax.text(c_splits[2] + 46, Y_CARIMBO - 4, "OBSERVAÇÕES", fontsize=6.8, fontweight="bold", ha="center")
    obs_txt = ("Esta planta é parte integrante do levantamento\n"
               "topográfico e do memorial descritivo,\n"
               f"referente ao imóvel: {dados['imovel'][:32]}.\n"
               f"ART/RRT: {dados['rt_art'] or 'Conforme anotação técnica.'}\n"
               "ANUÊNCIAS: folhas anexas.")
    ax.text(c_splits[2] + 46, Y_CARIMBO - 10, obs_txt, fontsize=5.6, ha="center", va="top")
    ax.text(c_splits[3] + 46, Y_CARIMBO - 4, "DADOS DO LEVANTAMENTO", fontsize=6.8, fontweight="bold", ha="center")
    dados_lev = [
        ("Levantamento:", "Planimétrico Cadastral"),
        ("Sistema Geodésico:", dados["sistema"][:22]),
        ("Comarca / UF:", f"{dados['comarca']} - MG"),
        ("Área Apurada:", f"{dados['area_apurada']} m²"),
        ("Perímetro Apurado:", f"{dados['perimetro']} m"),
    ]
    for idx, (k_l, v_l) in enumerate(dados_lev):
        y_dl = Y_CARIMBO - 8.5 - idx * 5.2
        ax.plot([c_splits[3], c_splits[4]], [y_dl + 2.2, y_dl + 2.2], color="#CCCCCC", lw=0.4)
        ax.text(c_splits[3] + 2, y_dl, k_l, fontsize=5.5, fontweight="bold", va="center")
        ax.text(c_splits[3] + 42, y_dl, v_l, fontsize=5.5, va="center")
    y_e1 = Y_CARIMBO - 12
    y_e2 = Y_CARIMBO - 24
    ax.plot([c_splits[4], c_splits[5]], [y_e1, y_e1], color=COR_BORDA, lw=0.8)
    ax.plot([c_splits[4], c_splits[5]], [y_e2, y_e2], color=COR_BORDA, lw=0.8)
    xm_end = (c_splits[4] + c_splits[5]) / 2
    ax.text(xm_end, Y_CARIMBO - 3.5, "ESCALA:", fontsize=5.8, fontweight="bold", ha="center")
    ax.text(xm_end, Y_CARIMBO - 9.0, escala_str, fontsize=7.5, fontweight="bold", ha="center")
    ax.text(xm_end, y_e1 - 3.5, "DATA:", fontsize=5.8, fontweight="bold", ha="center")
    ax.text(xm_end, y_e1 - 9.0, dados["data"], fontsize=7.0, fontweight="bold", ha="center")
    ax.text(xm_end, y_e2 - 3.5, "FOLHA:", fontsize=5.8, fontweight="bold", ha="center")
    ax.text(xm_end, y_e2 - 9.0,
            f"01 / {1 + max(1, math.ceil(len(dados.get('segmentos', [])) / 4)):02d}",
            fontsize=7.5, fontweight="bold", ha="center")

    with PdfPages(output_pdf) as pdf:
        pdf.savefig(fig)
        plt.close(fig)
        gerar_pdf_anuencias(dados, pdf)


# ==============================================================================
# 4. DXF GEORREFERENCIADO + PRANCHAS A3 EM PAPERSPACE
# ==============================================================================
def _hex_rgb(cor):
    cor = cor.lstrip("#")
    return tuple(int(cor[i:i + 2], 16) for i in (0, 2, 4))


def _pt_mm(tamanho_pt):
    return float(tamanho_pt) * 25.4 / 72.0


def _ps_linha(layout, p1, p2, layer, color=7, lineweight=25, linetype="CONTINUOUS"):
    layout.add_line(p1, p2, dxfattribs={"layer": layer, "color": color,
                                        "lineweight": lineweight, "linetype": linetype})


def _ps_retangulo(layout, x, y, w, h, layer="10_PRANCHA_MOLDURA", lw=25,
                  color=7, preenchimento=None, layer_fill="14_PRANCHA_PREENCHIMENTOS"):
    pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    if preenchimento:
        hatch = layout.add_hatch(dxfattribs={"layer": layer_fill, "color": color})
        hatch.set_solid_fill(color=color, rgb=_hex_rgb(preenchimento))
        hatch.paths.add_polyline_path(pts, is_closed=True)
    layout.add_lwpolyline(pts, close=True, dxfattribs={"layer": layer, "color": color, "lineweight": lw})


def _ps_text(layout, texto, x, y, fontsize_pt=6.0, layer="11_PRANCHA_TEXTOS",
             align=None, rotation=0.0, color=7, bold=False, rgb=None):
    texto = " " if texto is None else str(texto)
    if not texto:
        return None
    attrs = {"layer": layer, "height": _pt_mm(fontsize_pt),
             "style": "ARIAL_BOLD" if bold else "ARIAL",
             "rotation": rotation, "color": color}
    if rgb is not None:
        attrs["true_color"] = ezdxf.colors.rgb2int(_hex_rgb(rgb) if isinstance(rgb, str) else rgb)
    ent = layout.add_text(texto, dxfattribs=attrs)
    ent.set_placement((x, y), align=align or TextEntityAlignment.LEFT)
    return ent


def _ps_mtext(layout, texto, x, y, fontsize_pt=6.0, width=80,
              layer="11_PRANCHA_TEXTOS", rotation=0.0, color=7,
              attachment=5, rgb=None):
    texto = " " if texto is None else str(texto)
    if not texto:
        return None
    attrs = {"layer": layer, "char_height": _pt_mm(fontsize_pt),
             "width": max(float(width), 1.0), "style": "ARIAL",
             "rotation": rotation, "attachment_point": attachment, "color": color}
    if rgb is not None:
        attrs["true_color"] = ezdxf.colors.rgb2int(_hex_rgb(rgb) if isinstance(rgb, str) else rgb)
    ent = layout.add_mtext(texto, dxfattribs=attrs)
    ent.set_location((x, y), rotation=rotation, attachment_point=attachment)
    return ent


def _ps_poligono(layout, pontos, layer, fill_rgb=None, line_color=7, lineweight=40):
    if len(pontos) < 3:
        return
    if fill_rgb:
        hatch = layout.add_hatch(dxfattribs={"layer": layer, "color": line_color})
        hatch.set_solid_fill(color=line_color, rgb=fill_rgb)
        hatch.paths.add_polyline_path(pontos, is_closed=True)
    layout.add_lwpolyline(pontos, close=True,
                          dxfattribs={"layer": layer, "color": line_color, "lineweight": lineweight})


def _ps_configurar_a3(layout, nome="ISO_A3"):
    layout.page_setup(size=(420, 297), margins=(0, 0, 0, 0), units="mm",
                      rotation=0, scale=(1, 1), name=nome, device="DWG To PDF.pc3")
    layout.set_plot_type(5)


def _ps_desenhar_croqui(layout, dados, x, y, w, h):
    _ps_retangulo(layout, x, y, w, h, layer="10_PRANCHA_MOLDURA", lw=10,
                  color=8, preenchimento="#FAFAFA")
    vertices = dados.get("vertices", [])
    if len(vertices) < 3:
        _ps_text(layout, "SEM GEOMETRIA", x + w / 2, y + h / 2, 5.0,
                 align=TextEntityAlignment.MIDDLE_CENTER)
        return
    to_loc, _, _ = calcular_transformacao_desenho(vertices, x + 3, y + 3, w - 6, h - 6, margem_pct=0.28)
    pts = [to_loc(v["E"], v["N"]) for v in vertices]
    centro = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
    for i, seg in enumerate(dados.get("segmentos", [])):
        conf = str(seg.get("confrontante", "")).upper()
        if any(k in conf for k in ("RUA", "AVENIDA", "AV.", "TRAVESSA", "ESTRADA", "RODOVIA")):
            p1 = pts[i % len(pts)]
            p2 = pts[(i + 1) % len(pts)]
            vx, vy = p2[0] - p1[0], p2[1] - p1[1]
            comp = math.hypot(vx, vy) or 1.0
            nx, ny = -vy / comp, vx / comp
            mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
            if (mx - centro[0]) * nx + (my - centro[1]) * ny < 0:
                nx, ny = -nx, -ny
            _ps_linha(layout, (p1[0] + nx * 3, p1[1] + ny * 3),
                      (p2[0] + nx * 3, p2[1] + ny * 3),
                      "13_PRANCHA_MAPA", color=9, lineweight=80)
    _ps_poligono(layout, pts, "13_PRANCHA_MAPA", fill_rgb=_hex_rgb("#FADBD8"),
                 line_color=1, lineweight=25)
    _ps_text(layout, "IMÓVEL", centro[0], centro[1], 5.2,
             layer="11_PRANCHA_TEXTOS", align=TextEntityAlignment.MIDDLE_CENTER, bold=True)


def _ps_desenhar_mapa_principal(layout, dados, desenho):
    vertices = dados.get("vertices", [])
    if len(vertices) < 3:
        return
    to_paper, escala_mm_m, escala_str = calcular_transformacao_desenho(
        vertices, desenho[0], desenho[1], desenho[2], desenho[3], margem_pct=0.28)
    pts = [to_paper(v["E"], v["N"]) for v in vertices]
    orient = orientacao_poligono(pts)
    _ps_poligono(layout, pts, "13_PRANCHA_MAPA", fill_rgb=_hex_rgb("#DCE6D5"),
                 line_color=7, lineweight=50)
    cx_p = sum(p[0] for p in pts) / len(pts)
    cy_p = sum(p[1] for p in pts) / len(pts)
    lote_curto = dados.get("imovel", "").split(",")[0].strip()
    _ps_text(layout, lote_curto, cx_p, cy_p + 3.5, 10.0,
             layer="11_PRANCHA_TEXTOS", align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    _ps_text(layout, f"{dados.get('area_apurada', '')} m²", cx_p, cy_p - 3.5, 11.0,
             layer="11_PRANCHA_TEXTOS", align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    n_pts = len(pts)
    for i in range(n_pts):
        p1, p2 = pts[i], pts[(i + 1) % n_pts]
        vx, vy = p2[0] - p1[0], p2[1] - p1[1]
        comp = math.hypot(vx, vy) or 1.0
        nx, ny = (-vy / comp, vx / comp) if orient < 0 else (vy / comp, -vx / comp)
        _ps_linha(layout, p1, (p1[0] + nx * 8, p1[1] + ny * 8),
                  "13_PRANCHA_MAPA", color=8, lineweight=10, linetype="DASHED")
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        ang = math.degrees(math.atan2(vy, vx))
        if ang > 90 or ang < -90:
            ang += 180
        if i < len(dados.get("segmentos", [])):
            seg = dados["segmentos"][i]
            _ps_text(layout, f"{seg['distancia']:.2f} m", mx + nx * 2.8, my + ny * 2.8,
                     6.5, layer="11_PRANCHA_TEXTOS", align=TextEntityAlignment.MIDDLE_CENTER,
                     rotation=ang, bold=True)
            rotulo, fs = formatar_rotulo_confrontante(seg.get("confrontante", ""), comp)
            largura = max(comp * 0.90, 19.0)
            _ps_mtext(layout, rotulo, mx + nx * (10.5 if comp < 16 else 9.2),
                      my + ny * (10.5 if comp < 16 else 9.2), fs,
                      width=largura, layer="11_PRANCHA_TEXTOS", rotation=ang, attachment=5)
    for i, v in enumerate(vertices):
        px, py = pts[i]
        layout.add_circle((px, py), radius=1.05,
                          dxfattribs={"layer": "13_PRANCHA_MAPA", "color": 7, "lineweight": 25})
        dx_c, dy_c = px - cx_p, py - cy_p
        dist_c = math.hypot(dx_c, dy_c) or 1.0
        rx, ry = dx_c / dist_c, dy_c / dist_c
        lbl_x, lbl_y = px + rx * 7.5, py + ry * 7.5
        ha = TextEntityAlignment.LEFT if rx >= 0 else TextEntityAlignment.RIGHT
        bx = lbl_x if rx >= 0 else lbl_x - 24
        _ps_retangulo(layout, bx, lbl_y - 3.2, 24, 8.8, layer="10_PRANCHA_MOLDURA",
                      lw=5, color=8, preenchimento="#FFFFFF")
        _ps_text(layout, v["id"], lbl_x, lbl_y + 2.7, 7.5,
                 layer="11_PRANCHA_TEXTOS", align=ha, bold=True)
        _ps_text(layout, f"N: {v['N']:.3f}", lbl_x, lbl_y + 0.35, 4.4,
                 layer="11_PRANCHA_TEXTOS", align=ha)
        _ps_text(layout, f"E: {v['E']:.3f}", lbl_x, lbl_y - 1.35, 4.4,
                 layer="11_PRANCHA_TEXTOS", align=ha)
    return escala_mm_m, escala_str


def _ps_desenhar_prancha(layout, dados):
    COR_BORDA = 7
    X0, Y0, W, H = 15, 7, 398, 283
    Y_CARIMBO = Y0 + 36
    X_COL_ESQ = X0 + 78
    X_COL_DIR = X0 + W - 92
    W_DIR = 92
    W_CENTRO = X_COL_DIR - X_COL_ESQ
    _ps_retangulo(layout, X0, Y0, W, H, layer="10_PRANCHA_MOLDURA", lw=50, color=COR_BORDA)
    _ps_linha(layout, (X0, Y_CARIMBO), (X0 + W, Y_CARIMBO), "10_PRANCHA_MOLDURA", lineweight=35)
    _ps_linha(layout, (X_COL_ESQ, Y_CARIMBO), (X_COL_ESQ, Y0 + H), "10_PRANCHA_MOLDURA", lineweight=25)
    _ps_linha(layout, (X_COL_DIR, Y_CARIMBO), (X_COL_DIR, Y0 + H), "10_PRANCHA_MOLDURA", lineweight=25)
    H_LOGO = 46
    Y_LOGO = Y0 + H - H_LOGO
    _ps_retangulo(layout, X0, Y_LOGO, 78, H_LOGO, layer="10_PRANCHA_MOLDURA",
                  lw=25, color=7, preenchimento="#1F2421")
    _ps_text(layout, "TOPOGRAFIA & ENGENHARIA", X0 + 39, Y_LOGO + 33, 10.5,
             color=30, rgb="#D9822B", align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    _ps_text(layout, "Levantamento Planimétrico Cadastral", X0 + 39, Y_LOGO + 25, 7.5,
             color=7, rgb="#FFFFFF", align=TextEntityAlignment.MIDDLE_CENTER)
    _ps_linha(layout, (X0 + 8, Y_LOGO + 19), (X0 + 70, Y_LOGO + 19),
              "10_PRANCHA_MOLDURA", color=8, lineweight=10)
    _ps_text(layout, f"RT: {dados.get('rt_nome', '')}", X0 + 6, Y_LOGO + 13, 6.8,
             color=7, rgb="#FFFFFF", bold=True)
    _ps_text(layout, f"{dados.get('rt_qualif', '')} | CREA-MG: {dados.get('rt_crea', '')}",
             X0 + 6, Y_LOGO + 8, 6.3, color=8, rgb="#DDDDDD")
    _ps_text(layout, f"Município: {dados.get('municipio', '')}", X0 + 6, Y_LOGO + 3, 6.3,
             color=8, rgb="#DDDDDD")
    H_LOC = 82
    Y_LOC = Y_LOGO - H_LOC
    _ps_retangulo(layout, X0, Y_LOC, 78, H_LOC, layer="10_PRANCHA_MOLDURA", lw=25)
    _ps_retangulo(layout, X0, Y_LOC + H_LOC - 7, 78, 7, layer="10_PRANCHA_MOLDURA",
                  lw=10, preenchimento="#F4F5F4")
    _ps_text(layout, "LOCALIZAÇÃO", X0 + 39, Y_LOC + H_LOC - 3.5, 7.5,
             align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    croqui_x, croqui_y, croqui_w, croqui_h = X0 + 4, Y_LOC + 16, 70, 56
    _ps_desenhar_croqui(layout, dados, croqui_x, croqui_y, croqui_w, croqui_h)
    _ps_text(layout, f"IMÓVEL: {dados.get('imovel', '')[:38]}", X0 + 3, Y_LOC + 11, 5.8, bold=True)
    _ps_text(layout, f"MUNICÍPIO: {dados.get('municipio', '')}", X0 + 3, Y_LOC + 6.5, 5.8)
    _ps_text(layout, "FONTE: CROQUI ESQUEMÁTICO", X0 + 3, Y_LOC + 2, 5.5)
    H_LEG = 52
    Y_LEG = Y_LOC - H_LEG
    _ps_retangulo(layout, X0, Y_LEG, 78, H_LEG, layer="10_PRANCHA_MOLDURA", lw=25)
    _ps_retangulo(layout, X0, Y_LEG + H_LEG - 7, 78, 7, layer="10_PRANCHA_MOLDURA",
                  lw=10, preenchimento="#F4F5F4")
    _ps_text(layout, "LEGENDA", X0 + 39, Y_LEG + H_LEG - 3.5, 7.5,
             align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    layout.add_circle((X0 + 8, Y_LEG + 37), radius=1.0,
                      dxfattribs={"layer": "13_PRANCHA_MAPA", "color": 7, "lineweight": 15})
    _ps_text(layout, "Vértice de divisa levantado (M-XXX)", X0 + 14, Y_LEG + 37, 6.2)
    _ps_retangulo(layout, X0 + 5, Y_LEG + 26, 6, 4.5, layer="13_PRANCHA_MAPA",
                  lw=10, color=7, preenchimento="#DCE6D5")
    _ps_text(layout, f"Área levantada ({dados.get('area_apurada', '')} m²)", X0 + 14, Y_LEG + 28.2, 6.2)
    _ps_linha(layout, (X0 + 5, Y_LEG + 19.5), (X0 + 11, Y_LEG + 19.5),
              "13_PRANCHA_MAPA", lineweight=35)
    _ps_text(layout, "Perímetro do imóvel objeto", X0 + 14, Y_LEG + 19.5, 6.2)
    _ps_linha(layout, (X0 + 5, Y_LEG + 11), (X0 + 11, Y_LEG + 11),
              "13_PRANCHA_MAPA", color=8, lineweight=10, linetype="DASHED")
    _ps_text(layout, "Limites de imóveis confrontantes", X0 + 14, Y_LEG + 11, 6.2)
    Y_NOTAS = Y_CARIMBO
    H_NOTAS = Y_LEG - Y_CARIMBO
    _ps_retangulo(layout, X0, Y_NOTAS, 78, H_NOTAS, layer="10_PRANCHA_MOLDURA", lw=25)
    _ps_retangulo(layout, X0, Y_NOTAS + H_NOTAS - 7, 78, 7, layer="10_PRANCHA_MOLDURA",
                  lw=10, preenchimento="#F4F5F4")
    _ps_text(layout, "NOTAS TÉCNICAS", X0 + 39, Y_NOTAS + H_NOTAS - 3.5, 7.5,
             align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    notas = ["1. Medidas e confrontações conforme levantamento",
             "   topográfico e memorial descritivo.",
             f"2. Sistema Geodésico: {dados.get('sistema', '')}.",
             "3. Coordenadas planas em metros (UTM).",
             "4. Todas as distâncias estão expressas em metros.",
             "5. Verificar escala gráfica e numérica no carimbo."]
    for idx, linha in enumerate(notas):
        _ps_text(layout, linha, X0 + 3, Y_NOTAS + H_NOTAS - 12 - idx * 6.5, 5.8)
    H_QAREA = 44
    Y_QAREA = Y0 + H - H_QAREA
    _ps_retangulo(layout, X_COL_DIR, Y_QAREA, W_DIR, H_QAREA, layer="10_PRANCHA_MOLDURA", lw=25)
    _ps_retangulo(layout, X_COL_DIR, Y_QAREA + H_QAREA - 7, W_DIR, 7,
                  layer="10_PRANCHA_MOLDURA", lw=10, preenchimento="#F4F5F4")
    _ps_text(layout, "QUADRO DE ÁREAS", X_COL_DIR + W_DIR / 2, Y_QAREA + H_QAREA - 3.5,
             7.5, align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    cols_qa = [X_COL_DIR, X_COL_DIR + 54, X_COL_DIR + 76, X_COL_DIR + W_DIR]
    rows_qa = [Y_QAREA + H_QAREA - 7 - i * 7.4 for i in range(6)]
    for yy in rows_qa:
        _ps_linha(layout, (X_COL_DIR, yy), (X_COL_DIR + W_DIR, yy),
                  "12_PRANCHA_TABELAS", color=8, lineweight=8)
    for xx in cols_qa[1:-1]:
        _ps_linha(layout, (xx, rows_qa[-1]), (xx, rows_qa[0]),
                  "12_PRANCHA_TABELAS", color=8, lineweight=8)
    for j, texto in enumerate(("DESCRIÇÃO", "ÁREA (m²)", "%")):
        _ps_text(layout, texto, (cols_qa[j] + cols_qa[j + 1]) / 2, rows_qa[0] - 3.7,
                 6.0, layer="12_PRANCHA_TABELAS", align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    linhas_qa = [
        ("ÁREA CONSTANTE REGISTRO", dados.get("area_registro", "") or "-", "-"),
        ("ÁREA APURADA LEVANTAMENTO", dados.get("area_apurada", ""), "100,00"),
        ("PERÍMETRO APURADO (m)", dados.get("perimetro", ""), "-"),
        ("ÁREA TOTAL OBJETO", dados.get("area_apurada", ""), "100,00"),
    ]
    for i, (desc, val, pct) in enumerate(linhas_qa):
        yy = rows_qa[i + 1] - 3.7
        _ps_text(layout, desc, cols_qa[0] + 2, yy, 5.6,
                 layer="12_PRANCHA_TABELAS", bold=(i == 3))
        _ps_text(layout, val, (cols_qa[1] + cols_qa[2]) / 2, yy, 5.8,
                 layer="12_PRANCHA_TABELAS", align=TextEntityAlignment.MIDDLE_CENTER, bold=(i == 3))
        _ps_text(layout, pct, (cols_qa[2] + cols_qa[3]) / 2, yy, 5.8,
                 layer="12_PRANCHA_TABELAS", align=TextEntityAlignment.MIDDLE_CENTER, bold=(i == 3))
    n_verts = len(dados.get("vertices", []))
    row_h_coord = min(6.2, 82.0 / max(n_verts + 1, 5))
    H_QCOORD = 8 + (n_verts + 1) * row_h_coord + 2
    Y_QCOORD = Y_QAREA - H_QCOORD
    _ps_retangulo(layout, X_COL_DIR, Y_QCOORD, W_DIR, H_QCOORD,
                  layer="10_PRANCHA_MOLDURA", lw=25)
    _ps_retangulo(layout, X_COL_DIR, Y_QCOORD + H_QCOORD - 7, W_DIR, 7,
                  layer="10_PRANCHA_MOLDURA", lw=10, preenchimento="#F4F5F4")
    _ps_text(layout, f"QUADRO DE COORDENADAS ({dados.get('sistema', '')[:11]})",
             X_COL_DIR + W_DIR / 2, Y_QCOORD + H_QCOORD - 3.5, 7.0,
             align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    cols_qc = [X_COL_DIR, X_COL_DIR + 18, X_COL_DIR + 46, X_COL_DIR + 72, X_COL_DIR + W_DIR]
    y_top_qc = Y_QCOORD + H_QCOORD - 7
    for j, texto in enumerate(("VÉRTICE", "NORTE (m)", "ESTE (m)", "TIPO")):
        _ps_text(layout, texto, (cols_qc[j] + cols_qc[j + 1]) / 2,
                 y_top_qc - row_h_coord / 2, 5.8, layer="12_PRANCHA_TABELAS",
                 align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    _ps_linha(layout, (X_COL_DIR, y_top_qc - row_h_coord),
              (X_COL_DIR + W_DIR, y_top_qc - row_h_coord),
              "12_PRANCHA_TABELAS", color=8, lineweight=10)
    for idx, v in enumerate(dados.get("vertices", [])):
        yy = y_top_qc - (idx + 1) * row_h_coord
        ym = yy - row_h_coord / 2
        _ps_linha(layout, (X_COL_DIR, yy - row_h_coord), (X_COL_DIR + W_DIR, yy - row_h_coord),
                  "12_PRANCHA_TABELAS", color=8, lineweight=5)
        vals = (v["id"], f"{v['N']:.3f}", f"{v['E']:.3f}", "Vértice")
        for j, val in enumerate(vals):
            _ps_text(layout, val, (cols_qc[j] + cols_qc[j + 1]) / 2, ym,
                     5.7 if j < 3 else 5.5, layer="12_PRANCHA_TABELAS",
                     align=TextEntityAlignment.MIDDLE_CENTER, bold=(j == 0))
    for xx in cols_qc[1:-1]:
        _ps_linha(layout, (xx, y_top_qc - (n_verts + 1) * row_h_coord),
                  (xx, y_top_qc), "12_PRANCHA_TABELAS", color=8, lineweight=8)
    Y_MEM = Y_CARIMBO
    H_MEM = Y_QCOORD - Y_CARIMBO
    _ps_retangulo(layout, X_COL_DIR, Y_MEM, W_DIR, H_MEM,
                  layer="10_PRANCHA_MOLDURA", lw=25)
    _ps_retangulo(layout, X_COL_DIR, Y_MEM + H_MEM - 7, W_DIR, 7,
                  layer="10_PRANCHA_MOLDURA", lw=10, preenchimento="#F4F5F4")
    _ps_text(layout, "SÍNTESE DO MEMORIAL DESCRITIVO", X_COL_DIR + W_DIR / 2,
             Y_MEM + H_MEM - 3.5, 7.2, align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    y_txt = Y_MEM + H_MEM - 10
    for paragrafo in dados.get("texto_resumo", "").splitlines():
        if not paragrafo.strip():
            y_txt -= 2.5
            continue
        for linha in textwrap.wrap(paragrafo, width=48):
            if y_txt > Y_MEM + 3:
                _ps_text(layout, linha, X_COL_DIR + 2.5, y_txt, 5.3, color=7)
                y_txt -= 3.6
    Y_TITULO = Y0 + H - 24
    _ps_text(layout, dados.get("titulo", ""), X_COL_ESQ + W_CENTRO / 2 + 8,
             Y0 + H - 8, 14.0, align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    _ps_text(layout, dados.get("imovel", ""), X_COL_ESQ + W_CENTRO / 2 + 8,
             Y0 + H - 15, 9.5, align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    _ps_text(layout, f"MUNICÍPIO DE {dados.get('municipio', '')} - COMARCA DE {dados.get('comarca', '')}",
             X_COL_ESQ + W_CENTRO / 2 + 8, Y0 + H - 20.5, 8.0,
             align=TextEntityAlignment.MIDDLE_CENTER)
    nx_c, ny_c = X_COL_ESQ + 14, Y0 + H - 14
    _ps_linha(layout, (nx_c, ny_c - 7), (nx_c, ny_c + 9),
              "11_PRANCHA_TEXTOS", lineweight=20)
    _ps_linha(layout, (nx_c - 6, ny_c), (nx_c + 6, ny_c),
              "11_PRANCHA_TEXTOS", lineweight=10)
    layout.add_circle((nx_c, ny_c), radius=3.2,
                      dxfattribs={"layer": "11_PRANCHA_TEXTOS", "color": 7, "lineweight": 10})
    _ps_text(layout, "N", nx_c, ny_c + 11, 9.0,
             align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    _ps_poligono(layout, [(nx_c, ny_c + 8.5), (nx_c - 1.7, ny_c + 4.5), (nx_c + 1.7, ny_c + 4.5)],
                 "11_PRANCHA_TEXTOS", fill_rgb=_hex_rgb("#111111"), line_color=7, lineweight=10)
    DRAW_X = X_COL_ESQ + 6
    DRAW_Y = Y_CARIMBO + 6
    DRAW_W = W_CENTRO - 12
    DRAW_H = (Y_TITULO - 4) - DRAW_Y
    escala_mm_m, escala_str = _ps_desenhar_mapa_principal(
        layout, dados, (DRAW_X, DRAW_Y, DRAW_W, DRAW_H)) or (0.0, "N/D")
    c_splits = [X0, X0 + 82, X0 + 164, X0 + 256, X0 + 348, X0 + W]
    for xx in c_splits[1:-1]:
        _ps_linha(layout, (xx, Y0), (xx, Y_CARIMBO), "10_PRANCHA_MOLDURA", lineweight=25)
    _ps_text(layout, "PROPRIETÁRIO(A)", c_splits[0] + 41, Y_CARIMBO - 4, 6.8,
             align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    _ps_linha(layout, (c_splits[0] + 10, Y0 + 13), (c_splits[1] - 10, Y0 + 13),
              "10_PRANCHA_MOLDURA", lineweight=10)
    _ps_text(layout, dados.get("proprietario", ""), c_splits[0] + 41, Y0 + 9.5, 6.5,
             align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    _ps_text(layout, f"CPF/CNPJ: {dados.get('cpf_cnpj', '')}", c_splits[0] + 41, Y0 + 5, 6.0,
             align=TextEntityAlignment.MIDDLE_CENTER)
    _ps_text(layout, "RESPONSÁVEL TÉCNICO", c_splits[1] + 41, Y_CARIMBO - 4, 6.8,
             align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    _ps_linha(layout, (c_splits[1] + 10, Y0 + 13), (c_splits[2] - 10, Y0 + 13),
              "10_PRANCHA_MOLDURA", lineweight=10)
    _ps_text(layout, dados.get("rt_nome", ""), c_splits[1] + 41, Y0 + 9.5, 6.5,
             align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    _ps_text(layout, f"{dados.get('rt_qualif', '')} - CREA-MG: {dados.get('rt_crea', '')}",
             c_splits[1] + 41, Y0 + 5, 5.8, align=TextEntityAlignment.MIDDLE_CENTER)
    _ps_text(layout, "OBSERVAÇÕES", c_splits[2] + 46, Y_CARIMBO - 4, 6.8,
             align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    obs = ("Esta planta é parte integrante do levantamento topográfico e do memorial descritivo, "
           f"referente ao imóvel: {dados.get('imovel', '')[:32]}. "
           f"ART/RRT: {dados.get('rt_art', '') or 'Conforme anotação técnica.'} "
           "ANUÊNCIAS: folhas anexas.")
    _ps_mtext(layout, textwrap.fill(obs, width=67), c_splits[2] + 3, Y_CARIMBO - 9,
              5.2, width=86, layer="11_PRANCHA_TEXTOS", attachment=1)
    _ps_text(layout, "DADOS DO LEVANTAMENTO", c_splits[3] + 46, Y_CARIMBO - 4, 6.8,
             align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    dados_lev = [
        ("Levantamento:", "Planimétrico Cadastral"),
        ("Sistema Geodésico:", dados.get("sistema", "")[:22]),
        ("Comarca / UF:", f"{dados.get('comarca', '')} - MG"),
        ("Área Apurada:", f"{dados.get('area_apurada', '')} m²"),
        ("Perímetro Apurado:", f"{dados.get('perimetro', '')} m"),
    ]
    for idx, (k_l, v_l) in enumerate(dados_lev):
        yy = Y_CARIMBO - 8.5 - idx * 5.2
        _ps_linha(layout, (c_splits[3], yy + 2.2), (c_splits[4], yy + 2.2),
                  "12_PRANCHA_TABELAS", color=8, lineweight=5)
        _ps_text(layout, k_l, c_splits[3] + 2, yy, 5.5, bold=True)
        _ps_text(layout, v_l, c_splits[3] + 42, yy, 5.5)
    y_e1, y_e2 = Y_CARIMBO - 12, Y_CARIMBO - 24
    _ps_linha(layout, (c_splits[4], y_e1), (c_splits[5], y_e1),
              "10_PRANCHA_MOLDURA", lineweight=15)
    _ps_linha(layout, (c_splits[4], y_e2), (c_splits[5], y_e2),
              "10_PRANCHA_MOLDURA", lineweight=15)
    xm_end = (c_splits[4] + c_splits[5]) / 2
    _ps_text(layout, "ESCALA:", xm_end, Y_CARIMBO - 3.5, 5.8,
             align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    _ps_text(layout, escala_str, xm_end, Y_CARIMBO - 9.0, 7.5,
             align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    _ps_text(layout, "DATA:", xm_end, y_e1 - 3.5, 5.8,
             align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    _ps_text(layout, dados.get("data", ""), xm_end, y_e1 - 9.0, 7.0,
             align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    _ps_text(layout, "FOLHA:", xm_end, y_e2 - 3.5, 5.8,
             align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    total_folhas = 1 + max(1, math.ceil(len(dados.get("segmentos", [])) / 4))
    _ps_text(layout, f"01 / {total_folhas:02d}", xm_end, y_e2 - 9.0, 7.5,
             align=TextEntityAlignment.MIDDLE_CENTER, bold=True)


def _ps_desenhar_folha_anuencias(layout, dados, grupo, pagina, total, inicio_numero):
    _ps_retangulo(layout, 15, 7, 398, 283, layer="15_ANUENCIAS_MOLDURA", lw=50)
    _ps_retangulo(layout, 15, 258, 398, 32, layer="15_ANUENCIAS_MOLDURA",
                  lw=25, preenchimento="#1F2421")
    _ps_text(layout, "ANUÊNCIAS DOS CONFRONTANTES", 214, 278, 13.0,
             layer="15_ANUENCIAS_TEXTOS", color=30, rgb="#D9822B",
             align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    _ps_text(layout, dados.get("imovel", ""), 214, 267.5, 8.0,
             layer="15_ANUENCIAS_TEXTOS", color=7, rgb="#FFFFFF",
             align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    _ps_text(layout,
             f"{dados.get('municipio', '')} | COMARCA: {dados.get('comarca', '')} | "
             f"ÁREA APURADA: {dados.get('area_apurada', '')} m²",
             20, 250.5, 7.0, layer="15_ANUENCIAS_TEXTOS")
    _ps_text(layout, f"FOLHA DE ANUÊNCIAS {pagina:02d}/{total:02d}", 400, 250.5, 6.5,
             layer="15_ANUENCIAS_TEXTOS", align=TextEntityAlignment.RIGHT, bold=True)
    _ps_linha(layout, (20, 246.5), (408, 246.5), "15_ANUENCIAS_MOLDURA", color=8, lineweight=10)
    if not grupo:
        _ps_text(layout, "NÃO HÁ SEGMENTOS DE CONFRONTAÇÃO IDENTIFICADOS NO MEMORIAL.",
                 214, 180, 9.0, layer="15_ANUENCIAS_TEXTOS",
                 align=TextEntityAlignment.MIDDLE_CENTER, bold=True)
    else:
        card_x, card_w, card_h, gap = 20, 388, 54.5, 3.0
        top = 243.5
        for idx, seg in enumerate(grupo):
            numero = inicio_numero + idx
            y = top - card_h - idx * (card_h + gap)
            info = dados_anuencia_segmento(seg)
            _ps_retangulo(layout, card_x, y, card_w, card_h,
                          layer="15_ANUENCIAS_MOLDURA", lw=20)
            _ps_retangulo(layout, card_x, y + card_h - 8.5, card_w, 8.5,
                          layer="15_ANUENCIAS_MOLDURA", lw=10, preenchimento="#F0F1F0")
            titulo = f"ANUÊNCIA Nº {numero:02d} - {info['nome']}"
            _ps_text(layout, titulo[:115], card_x + 4, y + card_h - 4.25, 6.6,
                     layer="15_ANUENCIAS_TEXTOS", bold=True)
            inscr = f" | INSC. MUNICIPAL: {info['inscricao']}" if info["inscricao"] else ""
            linha_divisa = (
                f"DIVISA: {seg.get('de', '')} - {seg.get('para', '')} | "
                f"EXTENSÃO: {seg.get('distancia', 0):.2f} m | AZIMUTE: {seg.get('azimute', '')}{inscr}")
            _ps_text(layout, linha_divisa, card_x + 4, y + card_h - 12.5, 5.7,
                     layer="15_ANUENCIAS_TEXTOS")
            declaracao = ("DECLARAÇÃO: Declaro, na qualidade de confrontante, que anuo com a representação "
                          "da divisa acima identificada na planta e no memorial descritivo apresentados.")
            _ps_mtext(layout, textwrap.fill(declaracao, width=130), card_x + 4, y + card_h - 17.0,
                      5.8, width=375, layer="15_ANUENCIAS_TEXTOS", attachment=1)
            _ps_text(layout, "NOME LEGÍVEL / RAZÃO SOCIAL:", card_x + 4, y + 22, 5.5,
                     layer="15_ANUENCIAS_TEXTOS", bold=True)
            _ps_linha(layout, (card_x + 63, y + 21.5), (card_x + 250, y + 21.5),
                      "15_ANUENCIAS_MOLDURA", color=8, lineweight=5)
            _ps_text(layout, "CPF/CNPJ:", card_x + 255, y + 22, 5.5,
                     layer="15_ANUENCIAS_TEXTOS", bold=True)
            _ps_linha(layout, (card_x + 283, y + 21.5), (card_x + card_w - 4, y + 21.5),
                      "15_ANUENCIAS_MOLDURA", color=8, lineweight=5)
            _ps_text(layout, "RG / ÓRGÃO EXPEDIDOR:", card_x + 4, y + 14.5, 5.5,
                     layer="15_ANUENCIAS_TEXTOS", bold=True)
            _ps_linha(layout, (card_x + 54, y + 14), (card_x + 180, y + 14),
                      "15_ANUENCIAS_MOLDURA", color=8, lineweight=5)
            _ps_text(layout, "QUALIDADE / REPRESENTAÇÃO:", card_x + 185, y + 14.5, 5.5,
                     layer="15_ANUENCIAS_TEXTOS", bold=True)
            _ps_linha(layout, (card_x + 247, y + 14), (card_x + card_w - 4, y + 14),
                      "15_ANUENCIAS_MOLDURA", color=8, lineweight=5)
            _ps_linha(layout, (card_x + 4, y + 6.5), (card_x + 286, y + 6.5),
                      "15_ANUENCIAS_MOLDURA", color=7, lineweight=10)
            _ps_text(layout, "ASSINATURA DO CONFRONTANTE / REPRESENTANTE LEGAL",
                     card_x + 145, y + 2.6, 5.0, layer="15_ANUENCIAS_TEXTOS",
                     align=TextEntityAlignment.MIDDLE_CENTER)
            _ps_text(layout, "DATA:", card_x + 295, y + 8, 5.5,
                     layer="15_ANUENCIAS_TEXTOS", bold=True)
            _ps_linha(layout, (card_x + 315, y + 7.5), (card_x + card_w - 4, y + 7.5),
                      "15_ANUENCIAS_MOLDURA", color=8, lineweight=5)
    nota = ("A assinatura refere-se exclusivamente ao trecho de divisa indicado nesta ficha. "
            "A qualificação e a forma de apresentação devem observar a orientação do Registro de Imóveis competente.")
    _ps_text(layout, textwrap.fill(nota, width=150), 20, 11.5, 5.4,
             layer="15_ANUENCIAS_TEXTOS", color=8)
    _ps_text(layout, f"RESP. TÉCNICO: {dados.get('rt_nome', '')} | CREA-MG: {dados.get('rt_crea', '')}",
             400, 11.5, 5.2, layer="15_ANUENCIAS_TEXTOS", color=8,
             align=TextEntityAlignment.RIGHT)


def gerar_dxf(dados, output_dxf):
    doc = ezdxf.new("R2010", setup=True)
    doc.header["$INSUNITS"] = 6
    doc.header["$MEASUREMENT"] = 1
    layers = [
        ("01_GEO_PERIMETRO", 7, "CONTINUOUS"),
        ("02_GEO_HACHURA", 82, "CONTINUOUS"),
        ("03_GEO_VERTICES", 1, "CONTINUOUS"),
        ("04_GEO_ROTULOS", 3, "CONTINUOUS"),
        ("05_GEO_COTAS", 2, "CONTINUOUS"),
        ("06_GEO_CONFRONTANTES", 4, "CONTINUOUS"),
        ("10_PRANCHA_MOLDURA", 7, "CONTINUOUS"),
        ("11_PRANCHA_TEXTOS", 7, "CONTINUOUS"),
        ("12_PRANCHA_TABELAS", 5, "CONTINUOUS"),
        ("13_PRANCHA_MAPA", 7, "CONTINUOUS"),
        ("14_PRANCHA_PREENCHIMENTOS", 8, "CONTINUOUS"),
        ("15_ANUENCIAS_MOLDURA", 7, "CONTINUOUS"),
        ("15_ANUENCIAS_TEXTOS", 7, "CONTINUOUS"),
    ]
    for name, color, ltype in layers:
        if name not in doc.layers:
            doc.layers.add(name, color=color,
                           linetype=ltype if ltype in doc.linetypes else "CONTINUOUS")
    if "ARIAL" not in doc.styles:
        doc.styles.new("ARIAL", dxfattribs={"font": "arial.ttf"})
    if "ARIAL_BOLD" not in doc.styles:
        doc.styles.new("ARIAL_BOLD", dxfattribs={"font": "arialbd.ttf"})
    msp = doc.modelspace()
    vertices = dados.get("vertices", [])
    pts_real = [(v["E"], v["N"]) for v in vertices]
    if len(pts_real) >= 3:
        entidade_perimetro = msp.add_lwpolyline(
            pts_real, close=True,
            dxfattribs={"layer": "01_GEO_PERIMETRO", "color": 7, "const_width": 0.05})
        hatch = msp.add_hatch(color=82, dxfattribs={"layer": "02_GEO_HACHURA"})
        hatch.set_solid_fill(color=82, rgb=_hex_rgb("#DCE6D5"))
        hatch.paths.add_polyline_path(pts_real, is_closed=True)
        es = [v["E"] for v in vertices]
        ns = [v["N"] for v in vertices]
        cx = (min(es) + max(es)) / 2.0
        cy = (min(ns) + max(ns)) / 2.0
        _, escala_mm_m, _ = calcular_transformacao_desenho(vertices, 99, 49, 216, 213, margem_pct=0.28)
        escala_mm_m = escala_mm_m or 1.0
        for i, v in enumerate(vertices):
            px, py = v["E"], v["N"]
            p_next = pts_real[(i + 1) % len(pts_real)]
            msp.add_circle((px, py), radius=0.18,
                           dxfattribs={"layer": "03_GEO_VERTICES", "color": 1})
            dx_c, dy_c = px - cx, py - cy
            dc = math.hypot(dx_c, dy_c) or 1.0
            rx, ry = dx_c / dc, dy_c / dc
            h_id = _pt_mm(7.5) / escala_mm_m
            h_coord = _pt_mm(5.0) / escala_mm_m
            msp.add_text(v["id"], dxfattribs={"layer": "04_GEO_ROTULOS", "style": "ARIAL", "height": h_id}) \
                .set_placement((px + rx * 1.8, py + ry * 1.8), align=TextEntityAlignment.LEFT)
            msp.add_mtext(f"N: {v['N']:.3f}\nE: {v['E']:.3f}",
                          dxfattribs={"layer": "04_GEO_ROTULOS", "style": "ARIAL",
                                      "char_height": h_coord, "width": max(h_coord * 12, 1.0)}) \
                .set_location((px + rx * 1.8, py + ry * 1.8 - h_id * 0.3))
            if i < len(dados.get("segmentos", [])):
                seg = dados["segmentos"][i]
                mx, my = (px + p_next[0]) / 2, (py + p_next[1]) / 2
                vx, vy = p_next[0] - px, p_next[1] - py
                ang = math.degrees(math.atan2(vy, vx))
                if ang > 90 or ang < -90:
                    ang += 180
                nx, ny = (-vy / (math.hypot(vx, vy) or 1.0), vx / (math.hypot(vx, vy) or 1.0))
                if orientacao_poligono(pts_real) > 0:
                    nx, ny = -nx, -ny
                h_dist = _pt_mm(6.5) / escala_mm_m
                msp.add_text(f"{seg['distancia']:.2f} m",
                             dxfattribs={"layer": "05_GEO_COTAS", "style": "ARIAL",
                                         "height": h_dist, "rotation": ang}) \
                    .set_placement((mx + nx * 0.8, my + ny * 0.8), align=TextEntityAlignment.MIDDLE_CENTER)
                conf, fs_conf = formatar_rotulo_confrontante(seg.get("confrontante", ""),
                                                             math.hypot(vx, vy) * escala_mm_m)
                h_conf = _pt_mm(fs_conf) / escala_mm_m
                msp.add_mtext(conf, dxfattribs={
                    "layer": "06_GEO_CONFRONTANTES", "style": "ARIAL",
                    "char_height": h_conf, "width": max(math.hypot(vx, vy) * 0.75, 2.5),
                    "rotation": ang,
                }).set_location((mx + nx * 2.0, my + ny * 2.0))
        try:
            if "GEORREFERENCIAMENTO" not in doc.appids:
                doc.appids.new("GEORREFERENCIAMENTO")
            entidade_perimetro.set_xdata("GEORREFERENCIAMENTO", [
                (1000, "EPSG:31983"),
                (1000, "SIRGAS2000 / UTM zona 23S"),
                (1000, "Unidades do Modelspace: metros"),
            ])
        except Exception:
            pass
    try:
        doc.layouts.rename("Layout1", "PRANCHA_A3")
    except Exception:
        if "PRANCHA_A3" not in doc.layouts.names():
            doc.layouts.new("PRANCHA_A3")
    layout_principal = doc.layouts.get("PRANCHA_A3")
    _ps_configurar_a3(layout_principal)
    _ps_desenhar_prancha(layout_principal, dados)
    segmentos = dados.get("segmentos", [])
    por_folha = 4
    grupos = [segmentos[i:i + por_folha] for i in range(0, len(segmentos), por_folha)]
    if not grupos:
        grupos = [[]]
    total = len(grupos)
    for pagina, grupo in enumerate(grupos, start=1):
        nome_layout = f"ANUENCIAS_{pagina:02d}"
        layout = doc.layouts.new(nome_layout)
        _ps_configurar_a3(layout)
        _ps_desenhar_folha_anuencias(layout, dados, grupo, pagina, total,
                                     (pagina - 1) * por_folha + 1)
    try:
        doc.layouts.set_active_layout("PRANCHA_A3")
        doc.header["$TILEMODE"] = 0
    except Exception:
        pass
    doc.saveas(output_dxf)


# ==============================================================================
# 5. REGISTRO DA EXTENSÃO - COMANDO MEMOPlanta
# ==============================================================================
def register(ext):
    """Registra o comando MEMOPLANTA no sistema de extensões."""

    @ext.command("MEMOPLANTA")
    def memoplanta(api):
        """Abre janela para gerar plantas automáticas a partir de memoriais."""

        # Garante dependências antes de abrir a janela
        if not garantir_dependencias():
            try:
                api.princ("Dependências não instaladas. Comando cancelado.")
            except Exception:
                pass
            return

        # ---- Janela personalizada ----
        root = tk.Tk()
        root.title("MemorialToolsPro QGIS")
        root.geometry("560x360")
        root.resizable(False, False)
        root.configure(bg="#F4F5F4")

        # Variáveis de estado
        arquivos_lista = []
        destino_path = tk.StringVar(value="")

        # ---- Mensagem no topo, centralizada ----
        tk.Label(
            root,
            text="Gera plantas automáticas dos memoriais\ndo MemorialToolsPro QGIS",
            font=("Arial", 13, "bold"),
            fg="#1F2421",
            bg="#F4F5F4",
            pady=18,
        ).pack(fill=tk.X)

        # ---- Seleção do(s) arquivo(s) de memorial ----
        frame_arq = tk.LabelFrame(
            root, text="Arquivo(s) de Memorial Descritivo",
            font=("Arial", 9, "bold"), bg="#F4F5F4", padx=10, pady=8
        )
        frame_arq.pack(fill=tk.X, padx=18, pady=(0, 6))

        lbl_arq = tk.Label(
            frame_arq, text="Nenhum arquivo selecionado",
            fg="#555555", bg="#FFFFFF", anchor="w",
            wraplength=380, justify=tk.LEFT, relief=tk.SUNKEN, padx=6, pady=4
        )
        lbl_arq.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))

        def escolher_arquivos():
            nonlocal arquivos_lista
            selecionados = filedialog.askopenfilenames(
                title="Selecione o(s) Memorial(is) Descritivo(s)",
                filetypes=[("Arquivos de Texto", "*.txt"), ("Todos os arquivos", "*.*")],
            )
            if selecionados:
                arquivos_lista = list(selecionados)
                nomes = [os.path.basename(a) for a in arquivos_lista]
                if len(nomes) <= 2:
                    lbl_arq.config(text="\n".join(nomes), fg="#1F2421")
                else:
                    lbl_arq.config(text=f"{len(nomes)} arquivo(s) selecionado(s)", fg="#1F2421")

        btn_arq = tk.Button(
            frame_arq, text="Escolher...", command=escolher_arquivos,
            bg="#D9822B", fg="white", font=("Arial", 9, "bold"),
            relief=tk.FLAT, padx=10, cursor="hand2"
        )
        btn_arq.pack(side=tk.RIGHT)

        # ---- Seleção da pasta de destino ----
        frame_dest = tk.LabelFrame(
            root, text="Pasta de Destino dos Arquivos Gerados",
            font=("Arial", 9, "bold"), bg="#F4F5F4", padx=10, pady=8
        )
        frame_dest.pack(fill=tk.X, padx=18, pady=(0, 10))

        lbl_dest = tk.Label(
            frame_dest, text="(Padrão: mesma pasta do memorial)",
            fg="#555555", bg="#FFFFFF", anchor="w",
            wraplength=380, justify=tk.LEFT, relief=tk.SUNKEN, padx=6, pady=4
        )
        lbl_dest.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))

        def escolher_destino():
            d = filedialog.askdirectory(title="Selecione a pasta de destino")
            if d:
                destino_path.set(d)
                lbl_dest.config(text=d, fg="#1F2421")

        btn_dest = tk.Button(
            frame_dest, text="Escolher...", command=escolher_destino,
            bg="#D9822B", fg="white", font=("Arial", 9, "bold"),
            relief=tk.FLAT, padx=10, cursor="hand2"
        )
        btn_dest.pack(side=tk.RIGHT)

        # ---- Botão de processamento ----
        def processar():
            if not arquivos_lista:
                messagebox.showwarning("Atenção", "Selecione ao menos um arquivo de memorial.")
                return
            destino = destino_path.get()
            if not destino:
                destino = os.path.dirname(arquivos_lista[0])

            btn_gerar.config(state=tk.DISABLED, text="Processando...")
            root.update()

            gerados = []
            for arq in arquivos_lista:
                try:
                    dados = parse_memorial(arq)
                    base_nome = os.path.splitext(os.path.basename(arq))[0]
                    out_pdf = os.path.join(destino, f"{base_nome}_PLANTA.pdf")
                    out_dxf = os.path.join(destino, f"{base_nome}_PLANTA.dxf")
                    gerar_pdf(dados, out_pdf)
                    gerar_dxf(dados, out_dxf)
                    gerados.append(f"• {base_nome} -> PDF e DXF gerados.")
                except Exception as e:
                    gerados.append(f"• {os.path.basename(arq)} -> ERRO: {e}")

            resumo = "\n".join(gerados)
            try:
                api.princ(f"MEMOPLANTA: {len(gerados)} arquivo(s) processado(s).")
            except Exception:
                pass
            messagebox.showinfo(
                "Processamento Concluído",
                f"Arquivos salvos em:\n{destino}\n\n{resumo}",
            )
            root.destroy()

        btn_gerar = tk.Button(
            root, text="GERAR PLANTAS", command=processar,
            font=("Arial", 11, "bold"), bg="#1F2421", fg="#D9822B",
            relief=tk.FLAT, padx=24, pady=8, cursor="hand2"
        )
        btn_gerar.pack(pady=(6, 10))

        # ---- Rodapé ----
        tk.Label(
            root, text="MemorialToolsPro QGIS • Extensão MEMOPLANTA",
            font=("Arial", 8), fg="#888888", bg="#F4F5F4"
        ).pack(side=tk.BOTTOM, pady=(0, 6))

        root.mainloop()

    # Registro no menu da extensão
    ext.menu_item(
        "Gerar Plantas de Memoriais (MEMOPLANTA)",
        "MEMOPLANTA",
        "MemorialToolsPro",
    )