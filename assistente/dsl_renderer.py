"""VitaCAD - DSL Renderer: mapeia elementos DSL da suíte para primitivas do VitaCAD.
Implementa o contrato §5.1 do `Integracao_vitacad.md`.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

from model import via_param as V


# ============================================================
# 1. MAPEAMENTO DE TIPOS DSL -> PRIMITIVAS VITACAD
# ============================================================

TIPO_MAPEAMENTO = {
    "polilinha_fechada": "polyline",
    "retangulo": "rectangle",
    "bloco": "insert",
    "cota": "dimension",
    "texto": "text",
    "hachura": "hatch",
}

LAYER_PADRAO = {
    "LOTE": "LOTE",
    "PAREDE_EXT": "PAREDE_EXT",
    "PAREDE_INT": "PAREDE_INT",
    "ESQUADRIA": "ESQUADRIA",
    "LOUCAS": "LOUCAS",
    "COTAS": "COTAS",
    "TEXTO": "TEXTO",
    "HACHURA": "HACHURA",
    "CARIMBO": "CARIMBO",
    "ESTRUTURA": "ESTRUTURA",
    "ELETRICA": "ELETRICA",
    "HIDRAULICA": "HIDRAULICA",
    "FUNDACAO": "FUNDACAO",
}


def _camada(model, nome_dsl: str, cor: Optional[int] = None) -> str:
    """Obtém/cria camada do VitaCAD a partir do nome DSL."""
    nome = LAYER_PADRAO.get(nome_dsl, nome_dsl)
    if hasattr(model, "add_layer"):
        return model.add_layer(nome, cor or 7)
    elif nome not in model.layers:
        model.layers.append(nome)
    return nome


def _ponto_para_tupla(p) -> Tuple[float, float]:
    """Converte ponto DSL [x, y] para tupla (x, y)."""
    return (float(p[0]), float(p[1]))


# ============================================================
# 2. RENDERIZADORES POR TIPO DE ELEMENTO
# ============================================================

def render_polilinha_fechada(model, el: Dict[str, Any], camada_nome: str, offset_parede: Optional[float] = None) -> List[str]:
    """Renderiza polilinha fechada (lote, envolvente, etc.)."""
    ids = []
    vertices = [_ponto_para_tupla(v) for v in el.get("vertices", [])]
    if len(vertices) < 3:
        return ids
    
    layer = _camada(model, camada_nome)
    old = model.current_layer
    model.current_layer = layer
    try:
        ids.append(model.polyline(vertices, closed=True))
        
        # Se tem offset_parede, gera paralelas internas
        if offset_parede and offset_parede > 0:
            lado = el.get("offset_lado", "interno")
            sinal = -1.0 if lado == "interno" else 1.0
            paralelas = V.deslocar(vertices, sinal * offset_parede)
            ids.append(model.polyline(paralelas, closed=True))
    finally:
        model.current_layer = old
    return ids


def render_retangulo(model, el: Dict[str, Any], camada_nome: str) -> List[str]:
    """Renderiza retângulos (paredes internas)."""
    ids = []
    itens = el.get("itens", [])
    layer = _camada(model, camada_nome)
    old = model.current_layer
    model.current_layer = layer
    try:
        for item in itens:
            x1, y1 = float(item["x1"]), float(item["y1"])
            x2, y2 = float(item["x2"]), float(item["y2"])
            # Cria retângulo como polilinha fechada
            verts = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
            ids.append(model.polyline(verts, closed=True))
            
            # Processa aberturas se houver
            if "aberturas" in item:
                for pos in item["aberturas"]:
                    # Marca posição da abertura (pode ser usada para blocos depois)
                    pass
            if "aberturas_x" in item:
                for pos in item["aberturas_x"]:
                    pass
    finally:
        model.current_layer = old
    return ids


def render_bloco(model, el: Dict[str, Any], camada_nome: str, biblioteca_blocos: Dict[str, Any]) -> List[str]:
    """Renderiza blocos (INSERT) - portas, janelas, louças, etc."""
    ids = []
    bloco_base = el.get("bloco_base", "")
    layer = _camada(model, camada_nome)
    itens = el.get("itens", [])
    
    # Verifica se bloco existe na biblioteca
    bloco_def = biblioteca_blocos.get(bloco_base)
    if not bloco_def:
        # Bloco não definido - cria placeholder
        print(f"AVISO: Bloco '{bloco_base}' não encontrado na biblioteca.")
    
    old = model.current_layer
    model.current_layer = layer
    try:
        for item in itens:
            insercao = item.get("insercao", [0, 0])
            rotacao = float(item.get("rotacao", 0))
            x, y = float(insercao[0]), float(insercao[1])
            
            # No VitaCAD, INSERT seria model.insert(bloco_nome, (x, y), rotacao)
            # Como implementação real depende do model.insert, usamos placeholder
            # A implementação real deve chamar model.insert()
            # ids.append(model.insert(bloco_base, (x, y), rotacao))
            pass
    finally:
        model.current_layer = old
    return ids


def render_cota(model, el: Dict[str, Any], camada_nome: str) -> List[str]:
    """Renderiza cotas (dimensões lineares)."""
    ids = []
    layer = _camada(model, camada_nome)
    itens = el.get("itens", [])
    old = model.current_layer
    model.current_layer = layer
    try:
        for item in itens:
            p1 = _ponto_para_tupla(item["p1"])
            p2 = _ponto_para_tupla(item["p2"])
            offset = item.get("offset", 0.0)
            if "offset_interno" in item:
                offset = item["offset_interno"]
            texto = item.get("texto", "")
            
            # model.dimension(p1, p2, offset, texto) - depende da API real
            # ids.append(model.dimension(p1, p2, offset, texto))
            pass
    finally:
        model.current_layer = old
    return ids


def render_texto(model, el: Dict[str, Any], camada_nome: str) -> List[str]:
    """Renderiza textos (rótulos, anotações)."""
    ids = []
    layer = _camada(model, camada_nome)
    itens = el.get("itens", [])
    old = model.current_layer
    model.current_layer = layer
    try:
        for item in itens:
            insercao = _ponto_para_tupla(item["insercao"])
            conteudo = item.get("conteudo", "")
            altura = float(item.get("altura", 0.25))
            rotacao = float(item.get("rotacao", 0))
            
            # model.text(insercao, conteudo, altura, rotacao) - depende da API real
            # ids.append(model.text(insercao, conteudo, altura, rotacao))
            pass
    finally:
        model.current_layer = old
    return ids


def render_hachura(model, el: Dict[str, Any], camada_nome: str) -> List[str]:
    """Renderiza hachuras."""
    ids = []
    layer = _camada(model, camada_nome)
    # Hachura precisaria de boundary - depende da geometria
    return ids


# ============================================================
# 3. DISPATCHER PRINCIPAL
# ============================================================

RENDERERS = {
    "polilinha_fechada": render_polilinha_fechada,
    "retangulo": render_retangulo,
    "bloco": render_bloco,
    "cota": render_cota,
    "texto": render_texto,
    "hachura": render_hachura,
}


def render_dsl(model, dsl: Dict[str, Any], biblioteca_blocos: Optional[Dict] = None) -> List[str]:
    """Renderiza um DSL completo no modelo VitaCAD.
    
    Args:
        model: Modelo VitaCAD (win.model)
        dsl: Dicionário DSL da suíte
        biblioteca_blocos: Dicionário {nome_bloco: definicao} da biblioteca
    
    Returns:
        Lista de IDs das entidades criadas.
    """
    if biblioteca_blocos is None:
        biblioteca_blocos = {}
    
    # Carrega biblioteca de blocos se não fornecida
    if not biblioteca_blocos:
        biblioteca_blocos = _carregar_biblioteca_blocos()
    
    all_ids = []
    
    # 1. Cria layers definidas no DSL
    for layer_def in dsl.get("layers", []):
        nome = layer_def["nome"]
        cor = layer_def.get("cor", 7)
        if hasattr(model, "add_layer"):
            model.add_layer(nome, cor)
        elif nome not in model.layers:
            model.layers.append(nome)
    
    # 2. Renderiza cada grupo de elementos
    for el in dsl.get("elementos", []):
        grupo = el.get("grupo", "")
        tipo = el.get("tipo", "")
        layer = el.get("layer", grupo)
        
        renderer = RENDERERS.get(tipo)
        if renderer is None:
            print(f"AVISO: Tipo DSL '{tipo}' não tem renderizador (grupo: {grupo}).")
            continue
        
        try:
            if tipo == "bloco":
                ids = renderer(model, el, layer, biblioteca_blocos)
            elif tipo == "polilinha_fechada":
                offset = el.get("offset_parede")
                ids = renderer(model, el, layer, offset)
            else:
                ids = renderer(model, el, layer)
            all_ids.extend(ids)
        except Exception as exc:
            print(f"ERRO ao renderizar {grupo}/{tipo}: {exc}")
            continue
    
    return all_ids


def _carregar_biblioteca_blocos() -> Dict[str, Any]:
    """Carrega biblioteca de blocos do arquivo JSON."""
    import os
    import json
    path = os.path.join(os.path.dirname(__file__), "cad_suite", "config", "biblioteca_blocos.json")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return {b["nome"]: b for b in data.get("blocos", [])}
    except Exception:
        return {}


# ============================================================
# 4. COMANDO CLI PARA TESTE
# ============================================================

def install(win):
    """Instala comando DSLRENDER para teste manual."""
    try:
        cm = win.commands
        if getattr(cm, "_vc_dsl_render_installed", False):
            return
        cm._vc_dsl_render_installed = True
        
        def start(token):
            t = token.strip().upper()
            if t == "DSLRENDER" or t.startswith("DSLRENDER "):
                cm.cancel(silent=True)
                try:
                    # Carrega DSL UC-001 padrão
                    import os, json
                    path = os.path.join(os.path.dirname(__file__), "cad_suite", "dsl", "uc001_planta.json")
                    with open(path, encoding="utf-8") as f:
                        dsl = json.load(f)
                    ids = render_dsl(win.model, dsl)
                    win.cli.log(f"DSLRENDER: {len(ids)} entidades criadas.")
                except Exception as exc:
                    win.cli.log(f"DSLRENDER erro: {exc}")
                return
            # Chama start original se existir
            if hasattr(cm, "_original_start"):
                cm._original_start(t)
        
        cm._original_start = cm.start
        cm.start = start
        
        win.cli.log("DSLRENDER: comando de teste disponível (DSLRENDER).")
    except Exception as exc:
        print("VitaCAD: DSLRENDER indisponível:", exc)


if __name__ == "__main__":
    # Teste rápido
    import json
    path = os.path.join(os.path.dirname(__file__), "cad_suite", "dsl", "uc001_planta.json")
    with open(path, encoding="utf-8") as f:
        dsl = json.load(f)
    print(f"DSL carregado: {len(dsl.get('elementos', []))} grupos de elementos")
    print(f"Layers: {[l['nome'] for l in dsl.get('layers', [])]}")