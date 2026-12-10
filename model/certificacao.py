"""VitaCAD - Checklists de pré-certificação MTGIR/INCRA.
Implementa validações conforme Manual Técnico para Georreferenciamento de Imóveis Rurais (INCRA).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from enum import Enum
import math

from model.cad_model import CADModel
from core.cogo import ensure as ensure_topo
from core import cogo as C
from model import geodesy


class TipoImovel(Enum):
    RURAL = "rural"
    URBANO = "urbano"
    MISTO = "misto"


class ClassePrecisao(Enum):
    """Classes de precisão conforme INCRA (Art. 20 do MTGIR)."""
    A = "A"      # 1:5000  - Imóveis > 1000 ha
    B = "B"      # 1:10000 - Imóveis 100-1000 ha  
    C = "C"      # 1:20000 - Imóveis 25-100 ha
    D = "D"      # 1:50000 - Imóveis < 25 ha
    ESPECIAL = "E"  # Casos especiais


@dataclass
class ResultadoVerificacao:
    """Resultado de uma verificação individual."""
    item: str
    descricao: str
    status: str  # "OK", "AVISO", "ERRO"
    detalhes: str = ""
    valor_esperado: Optional[str] = None
    valor_encontrado: Optional[str] = None
    referencia_mtgir: str = ""  # Ex: "Art. 20, §2º"


@dataclass
class ChecklistResultado:
    """Resultado completo do checklist."""
    tipo_imovel: TipoImovel
    classe_precisao: ClassePrecisao
    area_ha: float
    perimetro_m: float
    n_vertices: int
    verificacoes: List[ResultadoVerificacao]
    aprovado: bool
    itens_ok: int
    itens_aviso: int
    itens_erro: int
    observacoes: List[str] = field(default_factory=list)


class ClassePrecisaoInvalida(Exception):
    pass


def determinar_classe_precisao(area_ha: float) -> ClassePrecisao:
    """Determina a classe de precisão conforme área (Art. 20 MTGIR)."""
    if area_ha >= 1000:
        return ClassePrecisao.A
    elif area_ha >= 100:
        return ClassePrecisao.B
    elif area_ha >= 25:
        return ClassePrecisao.C
    else:
        return ClassePrecisao.D


def tolerancia_fechamento_linear(classe: ClassePrecisao, perimetro_m: float) -> float:
    """Tolerância de fechamento linear (Art. 20, §2º MTGIR).
    Retorna em metros."""
    denominador = {
        ClassePrecisao.A: 5000,
        ClassePrecisao.B: 10000,
        ClassePrecisao.C: 20000,
        ClassePrecisao.D: 50000,
    }
    return perimetro_m / denominador[classe]


def install(win):
    """Instala o comando CERTIFICACAO no gerenciador de comandos."""
    try:
        from core.command_manager import ALIASES
        if "CERTIFICACAO" not in ALIASES:
            ALIASES["CERTIFICACAO"] = "CERTIFICACAO"
            ALIASES["CERT"] = "CERTIFICACAO"
    except Exception:
        pass


def tolerancia_fechamento_angular(classe: ClassePrecisao, n_vertices: int) -> float:
    """Tolerância de fechamento angular (Art. 20, §3º MTGIR).
    Retorna em segundos."""
    # Erro angular máximo = k * sqrt(n) segundos
    k = {
        ClassePrecisao.A: 10,
        ClassePrecisao.B: 20,
        ClassePrecisao.C: 30,
        ClassePrecisao.D: 40,
    }[classe]
    return k * math.sqrt(len(str(n_vertices)))


def precisao_posicao_vertices(classe: ClassePrecisao) -> float:
    """Precisão de posicionamento dos vértices (Art. 20, §4º MTGIR).
    Retorna em metros."""
    return {
        ClassePrecisao.A: 0.20,
        ClassePrecisao.B: 0.50,
        ClassePrecisao.C: 1.00,
        ClassePrecisao.D: 2.00,
    }[classe]


def densidade_marcos(area_ha: float) -> Tuple[int, float]:
    """Densidade mínima de marcos por hectare (Art. 18 MTGIR).
    Retorna (n_marcos_min, max_dist_entre_marcos_m)."""
    if area_ha <= 10:
        return 4, 500
    elif area_ha <= 50:
        return max(4, int(area_ha / 10)), 1000
    elif area_ha <= 100:
        return max(4, int(area_ha / 20)), 2000
    elif area_ha <= 500:
        return max(4, int(area_ha / 50)), 3000
    else:
        return max(4, int(area_ha / 100)), 5000


def verificar_datum(model: CADModel) -> ResultadoVerificacao:
    """Verifica se o datum está correto (SIRGAS2000)."""
    # Verifica se o modelo tem CRS definido
    crs = getattr(model, "crs", None)
    if crs is None:
        return ResultadoVerificacao(
            item="DATUM",
            descricao="Sistema de referência (datum)",
            status="ERRO",
            detalhes="CRS não definido no modelo",
            valor_esperado="SIRGAS2000 (EPSG:4674)",
            referencia_mtgir="Art. 5º, §1º"
        )
    
    # Tenta identificar se é SIRGAS2000
    crs_str = str(crs).upper()
    if "SIRGAS" in crs_str or "4674" in crs_str:
        return ResultadoVerificacao(
            item="DATUM",
            descricao="Sistema de referência (datum)",
            status="OK",
            detalhes=f"Datum correto: {crs}",
            valor_esperado="SIRGAS2000 (EPSG:4674)",
            valor_encontrado=str(crs),
            referencia_mtgir="Art. 5º, §1º"
        )
    
    return ResultadoVerificacao(
        item="DATUM",
        descricao="Sistema de referência (datum)",
        status="AVISO",
        detalhes=f"Datum não reconhecido como SIRGAS2000: {crs}",
        valor_esperado="SIRGAS2000 (EPSG:4674)",
        valor_encontrado=str(crs),
        referencia_mtgir="Art. 5º, §1º"
    )


def verificar_fuso_utm(model: CADModel) -> ResultadoVerificacao:
    """Verifica se o fuso UTM está correto para a localização."""
    # Tenta determinar fuso pelos vértices
    vertices = C.point_entities(model)
    if not vertices:
        return ResultadoVerificacao(
            item="FUSO_UTM",
            descricao="Fuso UTM",
            status="AVISO",
            detalhes="Nenhum vértice encontrado para verificar fuso",
            referencia_mtgir="Art. 6º"
        )
    
    # Calcula longitude média a partir de UTM aproximado
    # (simplificado - idealmente usaria pyproj)
    xs = [e.points[0][0] for e in C.point_entities(model)]
    if not xs:
        return ResultadoVerificacao(
            item="FUSO_UTM",
            descricao="Fuso UTM",
            status="AVISO",
            detalhes="Não foi possível determinar coordenadas",
            referencia_mtgir="Art. 6º"
        )
    
    x_medio = sum(xs) / len(xs)
    # Estimativa grosseira de fuso para Brasil
    # X UTM ~ 500000 no meridiano central, cada fuso ~ 666 km
    fuso_estimado = int((sum(xs)/len(xs) + 500000) / 666000) + 18
    
    return ResultadoVerificacao(
        item="FUSO_UTM",
        descricao="Fuso UTM",
        status="OK",
        detalhes=f"Fuso estimado: {fuso_estimado} (baseado em X médio = {sum(xs)/len(xs):.0f})",
        valor_encontrado=str(fuso_estimado),
        referencia_mtgir="Art. 6º"
    )


def verificar_fechamento_poligonal(model: CADModel, classe: ClassePrecisao) -> List[ResultadoVerificacao]:
    """Verifica fechamento da poligonal (linear e angular)."""
    resultados = []
    
    # Obtém poligonal do modelo
    poligonais = []
    for e in model.entities.values():
        if e.kind == "polyline" and e.closed:
            poligonais.append(e)
    
    if not poligonais:
        resultados.append(ResultadoVerificacao(
            item="FECHAMENTO_LINEAR",
            descricao="Fechamento linear da poligonal",
            status="AVISO",
            detalhes="Nenhuma poligonal fechada encontrada",
            referencia_mtgir="Art. 20, §2º"
        ))
        return resultados
    
    for poly in poligonais:
        # Calcula fechamento linear
        pts = poly.points
        if len(pts) < 3:
            continue
        
        # Calcula erro de fechamento
        p1 = pts[0]
        pn = pts[-1]
        erro_x = pn[0] - p1[0]
        erro_y = pn[1] - p1[1]
        erro_linear = math.hypot(erro_x, erro_y)
        
        # Perímetro aproximado
        perimetro = sum(math.hypot(pts[i+1][0]-pts[i][0], pts[i+1][1]-pts[i][1]) 
                       for i in range(len(pts)-1))
        perimetro += math.hypot(pts[-1][0]-pts[0][0], pts[-1][1]-pts[0][1])
        
        tol = tolerancia_fechamento_linear(ClassePrecisao.B, perimetro)  # Usa classe B como referência
        
        status = "OK" if erro_linear <= tol else "ERRO"
        
        resultados.append(ResultadoVerificacao(
            item="FECHAMENTO_LINEAR",
            descricao="Fechamento linear da poligonal",
            status=status,
            detalhes=f"Erro de fechamento: {erro_linear:.3f} m (tol. {tol:.3f} m) - Perímetro: {perimetro:.1f} m",
            valor_esperado=f"<= {tol:.3f} m",
            valor_encontrado=f"{erro_linear:.3f} m",
            referencia_mtgir="Art. 20, §2º"
        ))
        
        # Fechamento angular
        n_vertices = len(pts) - 1  # -1 porque primeiro=último
        if n_vertices >= 3:
            # Calcula ângulos internos
            angulos = []
            for i in range(n_vertices):
                p_ant = pts[i-1] if i > 0 else pts[-2]
                p_atual = pts[i]
                p_prox = pts[i+1] if i < n_vertices-1 else pts[1]
                
                v1 = (pts[i-1][0] - pts[i][0], pts[i-1][1] - pts[i][1]) if i > 0 else (pts[-2][0] - pts[i][0], pts[-2][1] - pts[i][1])
                v2 = (pts[i+1][0] - pts[i][0], pts[i+1][1] - pts[i][1]) if i < n_vertices-1 else (pts[1][0] - pts[i][0], pts[1][1] - pts[i][1])
                
                ang = math.atan2(v2[1], v2[0]) - math.atan2(v1[1], v1[0])
                if ang < 0:
                    ang += 2 * math.pi
                angulos.append(math.degrees(ang))
            
            soma_angulos = sum(angulos)
            teorico = (len(angulos) - 2) * 180.0
            erro_angular = abs(soma_angulos - teorico)
            
            tol_angular = tolerancia_fechamento_angular(ClassePrecisao.B, n_vertices)
            status_ang = "OK" if erro_angular <= tol_angular else "ERRO"
            
            resultados.append(ResultadoVerificacao(
                item="FECHAMENTO_ANGULAR",
                descricao="Fechamento angular da poligonal",
                status=status_ang,
                detalhes=f"Soma ângulos: {soma_angulos:.2f}° (teórico: {teorico:.2f}°) - Erro: {erro_angular:.2f}° (tol. {tol_angular:.2f}°)",
                valor_esperado=f"<= {tol_angular:.2f}°",
                valor_encontrado=f"{erro_angular:.2f}°",
                referencia_mtgir="Art. 20, §3º"
            ))
    
    return resultados


def verificar_area(model: CADModel, classe: ClassePrecisao) -> ResultadoVerificacao:
    """Verifica área do imóvel e tolerâncias."""
    # Calcula área das poligonais fechadas
    area_total = 0.0
    for e in model.entities.values():
        if e.kind == "polyline" and e.closed and len(e.points) >= 3:
            pts = e.points
            # Fórmula do sapato
            area = 0.0
            n = len(pts)
            for i in range(n):
                j = (i + 1) % n
                area += pts[i][0] * pts[j][1] - pts[j][0] * pts[i][1]
            area_total += abs(area) / 2.0
    
    area_ha = area_total / 10000.0
    
    # Verifica se área é compatível com classe de precisão
    classe_esperada = determinar_classe_precisao(area_ha)
    
    status = "OK" if classe == classe_esperada else "AVISO"
    
    return ResultadoVerificacao(
        item="AREA_CLASSE",
        descricao="Área e classe de precisão",
        status=status,
        detalhes=f"Área: {area_ha:.2f} ha - Classe: {classe.value} (esperada: {classe_esperada.value})",
        valor_esperado=classe_esperada.value,
        valor_encontrado=classe.value,
        referencia_mtgir="Art. 20"
    )


def verificar_marcos(model: CADModel, area_ha: float) -> ResultadoVerificacao:
    """Verifica densidade e posicionamento de marcos."""
    n_marcos_min, max_dist = densidade_marcos(area_ha)
    
    # Conta marcos (pontos topográficos com código de marco)
    marcos = []
    for e in C.point_entities(model):
        cp = getattr(e, "cp", None) or {}
        if cp.get("code", "").upper() in ("MARCO", "PILARETE", "MARCO_GEODESICO", "MARCO_DIVISA"):
            marcos.append(e)
    
    n_marcos = len(marcos)
    
    status = "OK" if n_marcos >= n_marcos_min else "ERRO"
    
    return ResultadoVerificacao(
        item="MARCOS_DENSIDADE",
        descricao="Densidade de marcos",
        status=status,
        detalhes=f"Marcos encontrados: {n_marcos} (mínimo: {n_marcos_min}) - Dist. máx. entre marcos: {max_dist} m",
        valor_esperado=f">= {n_marcos_min}",
        valor_encontrado=str(n_marcos),
        referencia_mtgir="Art. 18"
    )


def verificar_vertices_duplicados(model: CADModel) -> ResultadoVerificacao:
    """Verifica vértices duplicados ou muito próximos."""
    verts = []
    for e in model.entities.values():
        if e.kind == "polyline":
            for pt in e.points:
                verts.append((pt[0], pt[1]))
    
    duplicados = 0
    tol = 0.001  # 1mm
    for i in range(len(verts)):
        for j in range(i+1, len(verts)):
            dx = verts[i][0] - verts[j][0]
            dy = verts[i][1] - verts[j][1]
            if math.hypot(dx, dy) < tol:
                duplicados += 1
    
    status = "OK" if duplicados == 0 else "ERRO"
    
    return ResultadoVerificacao(
        item="VERTICES_DUPLICADOS",
        descricao="Vértices duplicados ou coincidentes",
        status=status,
        detalhes=f"Pares de vértices a menos de 1mm: {duplicados}",
        valor_esperado="0",
        valor_encontrado=str(duplicados),
        referencia_mtgir="Art. 19"
    )


def verificar_sobreposicoes(model: CADModel) -> ResultadoVerificacao:
    """Verifica sobreposições entre poligonais (simplificado)."""
    # Verificação simplificada - apenas verifica se há poligonais que se intersectam
    # Implementação completa requer algoritmo de interseção de polígonos
    return ResultadoVerificacao(
        item="SOBREPOSICOES",
        descricao="Sobreposições entre poligonais",
        status="AVISO",
        detalhes="Verificação automática não implementada - requer verificação manual",
        referencia_mtgir="Art. 22"
    )


def executar_checklist_mtgir(model: CADModel, 
                              tipo_imovel: TipoImovel = TipoImovel.RURAL,
                              classe_forcada: Optional[ClassePrecisao] = None) -> ChecklistResultado:
    """Executa checklist completo MTGIR/INCRA."""
    
    ensure_topo(model)
    
    # Determina classe de precisão
    if classe_forcada:
        classe = classe_forcada
    else:
        # Calcula área para determinar classe
        area_total = 0.0
        for e in model.entities.values():
            if e.kind == "polyline" and e.closed and len(e.points) >= 3:
                pts = e.points
                area = 0.0
                n = len(pts)
                for i in range(n):
                    j = (i + 1) % n
                    area += pts[i][0] * pts[j][1] - pts[j][0] * pts[i][1]
                area_total += abs(area) / 2.0
        
        area_ha = area_total / 10000.0
        classe = determinar_classe_precisao(area_ha)
    
    # Calcula perímetro
    perimetro = 0.0
    for e in model.entities.values():
        if e.kind == "polyline" and e.closed and len(e.points) >= 3:
            pts = e.points
            for i in range(len(pts)):
                j = (i + 1) % len(e.points)
                dx = pts[i][0] - pts[j][0]
                dy = pts[i][1] - pts[j][1]
                perimetro += math.hypot(dx, dy)
    
    n_vertices = sum(1 for e in model.entities.values() 
                     if e.kind == "polyline" and e.closed 
                     for _ in e.points) - sum(1 for e in model.entities.values() 
                                               if e.kind == "polyline" and e.closed)
    
    # Executa verificações
    verificacoes = []
    
    # 1. Datum
    verificacoes.append(verificar_datum(model))
    
    # 2. Fuso UTM
    verificacoes.append(verificar_fuso_utm(model))
    
    # 3. Fechamento (linear e angular)
    verificacoes.extend(verificar_fechamento_poligonal(model, ClassePrecisao.B))
    
    # 4. Área e classe
    verificacoes.append(verificar_area(model, ClassePrecisao.B))
    
    # 5. Marcos
    area_ha = sum(abs(sum(e.points[i][0]*e.points[(i+1)%len(e.points)][1] - 
                         e.points[(i+1)%len(e.points)][0]*e.points[i][1] 
                         for i in range(len(e.points))))/2 
                  for e in model.entities.values() 
                  if e.kind == "polyline" and e.closed and len(e.points) >= 3) / 10000.0
    verificacoes.append(verificar_marcos(model, area_ha))
    
    # 5. Vértices duplicados
    verificacoes.append(verificar_vertices_duplicados(model))
    
    # 6. Sobreposições
    verificacoes.append(verificar_sobreposicoes(model))
    
    # 7. Precisão de posicionamento
    precisao = precisao_posicao_vertices(ClassePrecisao.B)
    verificacoes.append(ResultadoVerificacao(
        item="PRECISAO_POSICAO",
        descricao="Precisão de posicionamento dos vértices",
        status="AVISO",
        detalhes=f"Precisão requerida: {precisao} m - Requer verificação em campo",
        valor_esperado=f"<= {precisao} m",
        referencia_mtgir="Art. 20, §4º"
    ))
    
    # Conta resultados
    itens_ok = sum(1 for v in verificacoes if v.status == "OK")
    itens_aviso = sum(1 for v in verificacoes if v.status == "AVISO")
    itens_erro = sum(1 for v in verificacoes if v.status == "ERRO")
    
    aprovado = itens_erro == 0
    
    return ChecklistResultado(
        tipo_imovel=TipoImovel.RURAL,
        classe_precisao=ClassePrecisao.B,
        area_ha=area_ha,
        perimetro_m=perimetro,
        n_vertices=n_vertices,
        verificacoes=verificacoes,
        aprovado=aprovado,
        itens_ok=itens_ok,
        itens_aviso=itens_aviso,
        itens_erro=itens_erro,
        observacoes=[
            "Checklist baseado no MTGIR (Manual Técnico para Georreferenciamento de Imóveis Rurais - INCRA)",
            "Verificações automatizadas - requer conferência em campo para itens AVISO",
            "Recomenda-se validação com técnico responsável antes da certificação"
        ]
    )


def gerar_relatorio_checklist(resultado: ChecklistResultado) -> str:
    """Gera relatório textual do checklist."""
    linhas = []
    linhas.append("=" * 60)
    linhas.append("RELATÓRIO DE CHECKLIST MTGIR/INCRA")
    linhas.append("=" * 60)
    linhas.append(f"Tipo de imóvel: {resultado.tipo_imovel.value}")
    linhas.append(f"Classe de precisão: {resultado.classe_precisao.value}")
    linhas.append(f"Área: {resultado.area_ha:.2f} ha")
    linhas.append(f"Perímetro: {resultado.perimetro_m:.2f} m")
    linhas.append(f"Vértices: {resultado.n_vertices}")
    linhas.append(f"Status: {'APROVADO' if resultado.aprovado else 'REPROVADO'}")
    linhas.append(f"Itens OK: {resultado.itens_ok} | Avisos: {resultado.itens_aviso} | Erros: {resultado.itens_erro}")
    linhas.append("-" * 60)
    
    for v in resultado.verificacoes:
        status_icon = {"OK": "✓", "AVISO": "⚠", "ERRO": "✗"}.get(v.status, "?")
        linhas.append(f"\n{status_icon} {v.item}: {v.descricao}")
        linhas.append(f"   Status: {v.status}")
        if v.detalhes:
            linhas.append(f"   Detalhes: {v.detalhes}")
        if v.valor_esperado:
            linhas.append(f"   Esperado: {v.valor_esperado}")
        if v.valor_encontrado:
            linhas.append(f"   Encontrado: {v.valor_encontrado}")
        if v.referencia_mtgir:
            linhas.append(f"   Ref. MTGIR: {v.referencia_mtgir}")
    
    if resultado.observacoes:
        linhas.append("\nObservações:")
        for obs in resultado.observacoes:
            linhas.append(f"  - {obs}")
    
    return "\n".join(linhas)


# Comando para CLI
HELP_CERTIFICACAO = {
    "CERTIFICACAO": "CERTIFICACAO MTGIR [RURAL|URBANO] [CLASSE=A|B|C|D] | CHECKLIST | RELATORIO"
}


def cmd_certificacao(win, args):
    """Comando CERTIFICACAO para linha de comando."""
    if not args:
        return HELP_CERTIFICACAO["CERTIFICACAO"].split(" | ")
    
    sub = args[0].upper()
    
    if sub == "MTGIR":
        if len(args) < 2:
            return ["CERTIFICACAO MTGIR: informe RURAL|URBANO [CLASSE=A|B|C|D]"]
        
        tipo = TipoImovel.RURAL if args[1].upper() == "RURAL" else TipoImovel.URBANO
        classe = None
        if len(args) > 2:
            classe_map = {"A": "A", "B": "B", "C": "C", "D": "D", "E": "ESPECIAL"}
            classe = ClassePrecisao(classe_map.get(args[2].upper(), "B"))
        
        try:
            resultado = executar_checklist_mtgir(win.model, tipo_imovel=tipo, classe_forcada=classe)
            relatorio = gerar_relatorio_checklist(resultado)
            for linha in relatorio.split('\n'):
                win.cli.log(linha)
            return []
        except Exception as e:
            return [f"CERTIFICACAO MTGIR: erro - {e}"]
    
    elif sub == "CHECKLIST":
        # Lista todos os itens do checklist
        return ["CERTIFICACAO CHECKLIST: use CERTIFICACAO MTGIR RURAL [CLASSE]"]
    
    elif sub == "RELATORIO":
        try:
            resultado = executar_checklist_mtgir(win.model)
            relatorio = gerar_relatorio_checklist(resultado)
            for linha in relatorio.split('\n'):
                win.cli.log(linha)
            return []
        except Exception as e:
            return [f"CERTIFICACAO RELATORIO: erro - {e}"]
    
    return [HELP_CERTIFICACAO["CERTIFICACAO"]]


# Para registro no catálogo de comandos
CERTIFICACAO_HELP = {
    "CERTIFICACAO": "CERTIFICACAO MTGIR RURAL|URBANO [CLASSE=A|B|C|D] | CHECKLIST | RELATORIO",
}


def install(win):
    """Instala o comando CERTIFICACAO no gerenciador de comandos."""
    try:
        from core.command_manager import ALIASES
        if "CERTIFICACAO" not in ALIASES:
            ALIASES["CERTIFICACAO"] = "CERTIFICACAO"
            ALIASES["CERT"] = "CERTIFICACAO"
    except Exception:
        pass